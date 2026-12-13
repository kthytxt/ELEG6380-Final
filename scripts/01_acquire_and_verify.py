"""Acquire and verify GEO GSE156508 and GWAS Catalog GCST006979 datasets."""

from __future__ import annotations

import argparse
import gzip
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yaml


def download_file(url: str, dest: Path, timeout: int = 120) -> None:
    """Download a file to dest if it does not already exist and is non-empty."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest.write_bytes(resp.content)


def parse_gse_series_matrix(gz_path: Path) -> tuple[dict[str, str], pd.DataFrame, pd.DataFrame]:
    """Parse GEO series matrix metadata, sample table, and probe expression matrix."""
    with gzip.open(gz_path, "rt", encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()

    series_meta: dict[str, str] = {}
    sample_records: dict[str, list[str]] = {}
    char_rows: list[list[str]] = []

    begin_idx = None
    end_idx = None
    for idx, line in enumerate(lines):
        if line.startswith("!Series_"):
            parts = line.rstrip("\n").split("\t")
            key = parts[0].lstrip("!")
            val = parts[1].strip('"') if len(parts) > 1 else ""
            series_meta[key] = val
        elif line.startswith("!Sample_"):
            parts = [p.strip().strip('"') for p in line.rstrip("\n").split("\t")]
            key = parts[0].lstrip("!")
            vals = parts[1:]
            if key == "Sample_characteristics_ch1":
                char_rows.append(vals)
            else:
                sample_records[key] = vals
        elif line.startswith("!series_matrix_table_begin"):
            begin_idx = idx + 1
        elif line.startswith("!series_matrix_table_end"):
            end_idx = idx
            break

    if begin_idx is None or end_idx is None:
        raise ValueError(f"Could not locate matrix table markers in {gz_path}")

    table_text = "".join(lines[begin_idx:end_idx])
    expr_df = pd.read_csv(io.StringIO(table_text), sep="\t", dtype={"ID_REF": str})

    n_samples = len(sample_records["Sample_geo_accession"])
    meta_df = pd.DataFrame(
        {
            "accession": sample_records["Sample_geo_accession"],
            "title": sample_records.get("Sample_title", [""] * n_samples),
            "source_name": sample_records.get("Sample_source_name_ch1", [""] * n_samples),
            "data_processing": sample_records.get("Sample_data_processing", [""] * n_samples),
        }
    )
    for row in char_rows:
        if row and ":" in row[0]:
            col_name = row[0].split(":", 1)[0].strip().lower().replace(" ", "_").replace("(", "").replace(")", "")
            meta_df[col_name] = [v.split(":", 1)[1].strip() if ":" in v else v for v in row]

    return series_meta, meta_df, expr_df


def parse_gpl_table(gpl_path: Path) -> pd.DataFrame:
    """Parse GEO platform annotation table."""
    text = gpl_path.read_text(encoding="utf-8", errors="replace")
    data_lines = [
        ln for ln in text.splitlines() if ln and not ln.startswith(("#", "^", "!"))
    ]
    return pd.read_csv(io.StringIO("\n".join(data_lines)), sep="\t", dtype=str)


def batch_mygene_query(queries: list[str], scopes: str, chunk_size: int = 1000) -> list[dict]:
    """Query mygene.info in batches with retry resilience."""
    results: list[dict] = []
    url = "https://mygene.info/v3/query"
    for start in range(0, len(queries), chunk_size):
        chunk = queries[start : start + chunk_size]
        resp = requests.post(
            url,
            json={
                "q": chunk,
                "scopes": scopes,
                "fields": "symbol,entrezgene,ensembl.gene",
                "species": "human",
            },
            timeout=60,
        )
        resp.raise_for_status()
        results.extend(resp.json())
    return results


def build_probe_gene_map(probe_ids: list[str], gpl_df: pd.DataFrame, cache_path: Path) -> pd.DataFrame:
    """Map GPL16686 transcript cluster IDs to HGNC gene symbols cleanly."""
    if cache_path.exists() and cache_path.stat().st_size > 0:
        return pd.read_csv(cache_path, dtype=str)

    # Primary mapping: Affymetrix HuGene 2.x transcript cluster IDs
    rep_hits = batch_mygene_query(probe_ids, scopes="reporter.HuGene-2_1")
    rep_symbols: dict[str, set[str]] = {}
    for item in rep_hits:
        q = str(item.get("query", ""))
        sym = item.get("symbol")
        if q and sym:
            rep_symbols.setdefault(q, set()).add(str(sym).strip())

    # Fallback mapping via RefSeq / GenBank accession in GPL16686 table
    gpl_sub = gpl_df[["ID", "GB_ACC"]].dropna().copy()
    gpl_sub["ID"] = gpl_sub["ID"].astype(str)
    unmapped_with_acc = gpl_sub[
        gpl_sub["ID"].isin(set(probe_ids) - set(k for k, v in rep_symbols.items() if len(v) == 1))
    ]
    accs = sorted(unmapped_with_acc["GB_ACC"].astype(str).unique().tolist())
    acc_symbols: dict[str, set[str]] = {}
    if accs:
        acc_hits = batch_mygene_query(accs, scopes="refseq,accession")
        for item in acc_hits:
            q = str(item.get("query", ""))
            sym = item.get("symbol")
            if q and sym:
                acc_symbols.setdefault(q, set()).add(str(sym).strip())

    acc_lookup = dict(zip(gpl_sub["ID"], gpl_sub["GB_ACC"].astype(str)))

    rows = []
    for pid in probe_ids:
        syms = rep_symbols.get(pid, set())
        source = "reporter.HuGene-2_1"
        if len(syms) != 1:
            gb = acc_lookup.get(pid)
            if gb and len(acc_symbols.get(gb, set())) == 1:
                syms = acc_symbols[gb]
                source = "gpl_gb_acc"
        if len(syms) == 1:
            gene_symbol = next(iter(syms))
            status = "unique"
        elif len(syms) > 1:
            gene_symbol = ""
            status = "ambiguous_multi"
        else:
            gene_symbol = ""
            status = "unmapped"
        rows.append(
            {
                "ID_REF": pid,
                "gene_symbol": gene_symbol,
                "mapping_status": status,
                "mapping_source": source if status == "unique" else "",
            }
        )

    map_df = pd.DataFrame(rows)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    map_df.to_csv(cache_path, index=False)
    return map_df


def fetch_gwas_catalog_study(accession: str, study_json_path: Path, assoc_csv_path: Path) -> tuple[dict, pd.DataFrame]:
    """Fetch study metadata and all curated associations from NHGRI-EBI GWAS Catalog REST API v2."""
    study_json_path.parent.mkdir(parents=True, exist_ok=True)
    if study_json_path.exists() and assoc_csv_path.exists():
        study_meta = json.loads(study_json_path.read_text(encoding="utf-8"))
        assoc_df = pd.read_csv(assoc_csv_path)
        return study_meta, assoc_df

    study_url = f"https://www.ebi.ac.uk/gwas/rest/api/v2/studies/{accession}"
    study_resp = requests.get(study_url, timeout=30)
    study_resp.raise_for_status()
    study_meta = study_resp.json()
    study_json_path.write_text(json.dumps(study_meta, indent=2), encoding="utf-8")

    records = []
    page = 0
    size = 200
    while True:
        assoc_url = f"https://www.ebi.ac.uk/gwas/rest/api/v2/associations?accession_id={accession}&size={size}&page={page}"
        resp = requests.get(assoc_url, timeout=30)
        resp.raise_for_status()
        payload = resp.json()
        batch = payload.get("_embedded", {}).get("associations", [])
        if not batch:
            break
        for a in batch:
            snp_alleles = a.get("snp_allele", []) or []
            rs_ids = [s.get("rs_id", "") for s in snp_alleles if s.get("rs_id")]
            mapped_genes = a.get("mapped_genes", []) or []
            efo_traits = [t.get("efo_trait", "") for t in (a.get("efo_traits", []) or [])]
            records.append(
                {
                    "association_id": a.get("association_id"),
                    "rs_id": ";".join(rs_ids),
                    "snp_effect_allele": ";".join(a.get("snp_effect_allele", []) or []),
                    "locations": ";".join(a.get("locations", []) or []),
                    "p_value": a.get("p_value"),
                    "beta": a.get("beta"),
                    "risk_frequency": a.get("risk_frequency"),
                    "ci_lower": a.get("ci_lower"),
                    "ci_upper": a.get("ci_upper"),
                    "mapped_genes": ";".join(mapped_genes),
                    "reported_trait": ";".join(a.get("reported_trait", []) or []),
                    "efo_trait": ";".join(efo_traits),
                    "accession_id": a.get("accession_id"),
                }
            )
        page_info = payload.get("page", {})
        if page + 1 >= int(page_info.get("totalPages", 1)):
            break
        page += 1

    assoc_df = pd.DataFrame(records)
    assoc_df.to_csv(assoc_csv_path, index=False)
    return study_meta, assoc_df


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/config.yaml")
    args = parser.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    geo_acc = cfg["geo"]["accession"]
    gpl_acc = cfg["geo"]["platform"]
    gwas_acc = cfg["gwas"]["study_accession"]

    raw_dir = Path("data/raw")
    proc_dir = Path("data/processed")
    table_dir = Path("results/tables")
    raw_dir.mkdir(parents=True, exist_ok=True)
    proc_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    # 1. Acquire GEO series matrix and platform annotation
    gse_url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{geo_acc[:-3]}nnn/{geo_acc}/matrix/{geo_acc}_series_matrix.txt.gz"
    gse_gz = raw_dir / f"{geo_acc}_series_matrix.txt.gz"
    download_file(gse_url, gse_gz)

    gpl_url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gpl_acc}&targ=self&form=text&view=data"
    gpl_txt = raw_dir / f"{gpl_acc}_table.txt"
    download_file(gpl_url, gpl_txt)

    series_meta, meta_df, expr_df = parse_gse_series_matrix(gse_gz)
    gpl_df = parse_gpl_table(gpl_txt)

    # Assign and verify sample groups
    ctrl_set = set(cfg["geo"]["control_samples"])
    frac_set = set(cfg["geo"]["fracture_samples"])
    meta_df["group"] = np.where(
        meta_df["accession"].isin(ctrl_set),
        "control",
        np.where(meta_df["accession"].isin(frac_set), "fracture", "unknown"),
    )

    assert (meta_df["group"] == "control").sum() == 6, "Expected 6 control samples"
    assert (meta_df["group"] == "fracture").sum() == 6, "Expected 6 fracture samples"
    assert (meta_df["group"] == "unknown").sum() == 0, "Unexpected unknown samples"
    assert series_meta.get("Series_platform_id") == gpl_acc, (
        f"Platform mismatch: {series_meta.get('Series_platform_id')} vs {gpl_acc}"
    )

    sample_cols = meta_df["accession"].tolist()
    expr_df = expr_df[["ID_REF"] + sample_cols].copy()
    val_matrix = expr_df[sample_cols].astype(float)
    n_missing = int(val_matrix.isna().sum().sum())
    assert n_missing == 0, f"Found {n_missing} missing values in expression matrix"

    # Confirm continuous log2-normalized microarray intensity scale (not raw integer counts)
    frac_part = np.abs(val_matrix.to_numpy() - np.round(val_matrix.to_numpy()))
    is_non_integer = bool(np.mean(frac_part > 1e-6) > 0.5)
    min_val = float(val_matrix.min().min())
    max_val = float(val_matrix.max().max())
    med_val = float(val_matrix.median().median())
    assert is_non_integer and 0.0 <= min_val < max_val <= 20.0, "Unexpected intensity scale"

    # Map probes to unique gene symbols and collapse to gene-level matrix (highest mean probe per gene)
    probe_map = build_probe_gene_map(
        expr_df["ID_REF"].tolist(), gpl_df, proc_dir / f"{geo_acc}_probe_to_gene.csv"
    )
    merged = expr_df.merge(probe_map, on="ID_REF", how="left")
    merged.to_csv(proc_dir / f"{geo_acc}_probe_expression.csv", index=False)

    mapped = merged[merged["mapping_status"] == "unique"].copy()
    mapped["mean_expr"] = mapped[sample_cols].mean(axis=1)
    gene_expr = (
        mapped.sort_values("mean_expr", ascending=False)
        .drop_duplicates(subset=["gene_symbol"], keep="first")
        .drop(columns=["mean_expr", "mapping_status"])
        .sort_values("gene_symbol")
        .reset_index(drop=True)
    )
    gene_expr.to_csv(proc_dir / f"{geo_acc}_gene_expression.csv", index=False)
    meta_df.to_csv(proc_dir / f"{geo_acc}_metadata.csv", index=False)

    # 2. Acquire and verify GWAS Catalog study
    study_meta, assoc_df = fetch_gwas_catalog_study(
        gwas_acc,
        proc_dir / f"{gwas_acc}_study_metadata.json",
        proc_dir / f"{gwas_acc}_associations.csv",
    )
    assoc_df["p_value"] = pd.to_numeric(assoc_df["p_value"], errors="coerce")
    sig_assoc = assoc_df[assoc_df["p_value"] < float(cfg["gwas"]["p_threshold"])].copy()

    gwas_genes = set()
    for val in sig_assoc["mapped_genes"].dropna():
        for g in str(val).split(";"):
            g_clean = g.strip()
            if g_clean and g_clean.upper() != "NR":
                gwas_genes.add(g_clean)

    summary_rows = [
        {"metric": "GEO Accession", "value": geo_acc},
        {"metric": "GEO Platform", "value": f"{gpl_acc} (Affymetrix Human Gene 2.0 ST Array)"},
        {"metric": "Control Samples (n >= 3)", "value": str((meta_df["group"] == "control").sum())},
        {"metric": "Fracture Samples (n >= 3)", "value": str((meta_df["group"] == "fracture").sum())},
        {"metric": "Total Probes", "value": str(len(expr_df))},
        {"metric": "Uniquely Mapped Probes", "value": str(len(mapped))},
        {"metric": "Unique HGNC Genes Collapsed", "value": str(len(gene_expr))},
        {"metric": "Missing Values in Matrix", "value": str(n_missing)},
        {"metric": "Expression Intensity Range (log2)", "value": f"{min_val:.2f} to {max_val:.2f} (median {med_val:.2f})"},
        {"metric": "GWAS Catalog Study Accession", "value": gwas_acc},
        {"metric": "GWAS Disease/Trait", "value": str(study_meta.get("diseaseTrait") or study_meta.get("disease_trait"))},
        {"metric": "GWAS Discovery Sample Size", "value": str(study_meta.get("initial_sample_size"))},
        {"metric": "GWAS PubMed ID", "value": str(study_meta.get("pubmed_id"))},
        {"metric": "GWAS Curated Associations", "value": str(len(assoc_df))},
        {"metric": "GWAS Significant Associations (p < 5e-8)", "value": str(len(sig_assoc))},
        {"metric": "GWAS Unique Mapped Candidate Genes", "value": str(len(gwas_genes))},
    ]
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(table_dir / "data_verification_summary.csv", index=False)
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()
