"""Integrate GCST006979 BMD GWAS candidate genes with GSE156508 osteoblast DEGs and run GSEApy."""

from __future__ import annotations

import argparse
from pathlib import Path

import gseapy as gp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import yaml


def summarize_gwas_genes(assoc_df: pd.DataFrame, p_thresh: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter GWAS associations by p-value and aggregate variant evidence per mapped gene."""
    df = assoc_df.copy()
    df["p_value"] = pd.to_numeric(df["p_value"], errors="coerce")
    df = df[df["p_value"].notna() & (df["p_value"] < p_thresh)].copy()

    # Extract chromosome and numeric beta magnitude when available
    df["chrom"] = df["locations"].fillna("").astype(str).str.split(":").str[0].str.replace("chr", "", regex=False)
    df["beta_num"] = pd.to_numeric(
        df["beta"].fillna("").astype(str).str.extract(r"([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)")[0],
        errors="coerce",
    )

    exploded_rows = []
    for _, row in df.iterrows():
        genes_raw = str(row.get("mapped_genes", "") or "")
        for g in genes_raw.split(";"):
            gene = g.strip()
            if gene and gene.upper() not in {"NR", "INTERGENIC", "NAN"}:
                exploded_rows.append(
                    {
                        "gene_symbol": gene,
                        "rs_id": row.get("rs_id", ""),
                        "chrom": row.get("chrom", ""),
                        "p_value": float(row["p_value"]),
                        "beta_num": float(row["beta_num"]) if pd.notna(row["beta_num"]) else np.nan,
                        "beta_text": row.get("beta", ""),
                        "locations": row.get("locations", ""),
                    }
                )

    exp_df = pd.DataFrame(exploded_rows)
    if exp_df.empty:
        return df, pd.DataFrame(columns=["gene_symbol", "n_gwas_variants", "min_gwas_p", "lead_rs_id", "max_abs_beta"])

    gene_summary = (
        exp_df.sort_values("p_value", ascending=True)
        .groupby("gene_symbol", as_index=False)
        .agg(
            n_gwas_variants=("rs_id", "count"),
            min_gwas_p=("p_value", "min"),
            lead_rs_id=("rs_id", "first"),
            lead_location=("locations", "first"),
            lead_beta=("beta_text", "first"),
            max_abs_beta=("beta_num", lambda s: float(np.nanmax(np.abs(s))) if s.notna().any() else np.nan),
        )
        .sort_values("min_gwas_p", ascending=True)
        .reset_index(drop=True)
    )
    return df, gene_summary


def run_fisher_enrichment(universe: set[str], gwas_set: set[str], deg_set: set[str], label: str) -> dict:
    """Test over-representation of GWAS candidate genes among DEGs via Fisher's exact test."""
    g_in = gwas_set & universe
    d_in = deg_set & universe
    both = g_in & d_in
    a = len(both)
    b = len(d_in - g_in)
    c = len(g_in - d_in)
    d = len(universe - (g_in | d_in))
    odds_ratio, p_val = stats.fisher_exact([[a, b], [c, d]], alternative="greater")
    return {
        "deg_definition": label,
        "universe_genes": len(universe),
        "gwas_genes_in_universe": len(g_in),
        "deg_count": len(d_in),
        "overlap_count": a,
        "odds_ratio": float(odds_ratio),
        "fisher_p_greater": float(p_val),
    }


def make_gwas_and_overlap_figure(
    sig_assoc: pd.DataFrame,
    integrated_df: pd.DataFrame,
    overlap_df: pd.DataFrame,
    out_path: Path,
) -> None:
    """Create summary visualization of GCST006979 loci and GWAS-DEG integration."""
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.5), dpi=300)

    # Panel A: Top chromosomes / variant counts in GCST006979
    chrom_order = [str(i) for i in range(1, 23)] + ["X"]
    chrom_counts = sig_assoc["chrom"].value_counts().reindex(chrom_order, fill_value=0)
    axes[0].bar(chrom_counts.index, chrom_counts.values, color="#4c51bf", alpha=0.85)
    axes[0].set_xlabel("Chromosome", fontsize=10)
    axes[0].set_ylabel("Significant BMD Variants (p < 5e-8)", fontsize=10)
    axes[0].set_title("A. GCST006979 Heel BMD GWAS Loci by Chromosome", fontsize=11, fontweight="bold")
    axes[0].tick_params(axis="x", labelsize=8)
    axes[0].grid(axis="y", linestyle="--", alpha=0.3)

    # Panel B: Osteoblast DEG log2FC vs -log10(p) highlighting GWAS BMD genes
    non_gwas = integrated_df[~integrated_df["in_gwas_bmd"]]
    gwas_only = integrated_df[integrated_df["in_gwas_bmd"] & (integrated_df["p_value"] >= 0.05)]
    overlap = overlap_df.copy()

    axes[1].scatter(
        non_gwas["log2_fc"],
        -np.log10(np.clip(non_gwas["p_value"], 1e-300, 1.0)),
        c="#cbd5e0",
        s=10,
        alpha=0.5,
        label="Non-GWAS Genes",
    )
    axes[1].scatter(
        gwas_only["log2_fc"],
        -np.log10(np.clip(gwas_only["p_value"], 1e-300, 1.0)),
        c="#3182ce",
        s=18,
        alpha=0.75,
        label="BMD GWAS Gene (p >= 0.05)",
    )
    axes[1].scatter(
        overlap["log2_fc"],
        -np.log10(np.clip(overlap["p_value"], 1e-300, 1.0)),
        c="#c53030",
        s=42,
        alpha=0.95,
        edgecolors="white",
        linewidth=0.6,
        label=f"GWAS & Osteoblast DEG (n={len(overlap)})",
    )
    axes[1].axhline(-np.log10(0.05), color="#4a5568", linestyle="--", linewidth=0.9)
    axes[1].axvline(0, color="#718096", linestyle=":", linewidth=0.8)

    label_offsets = {
        "THRB": (6, 4),
        "TCIRG1": (-48, 4),
        "SGIP1": (-38, 4),
        "ADAMTSL1": (-16, -12),
        "FOXC1": (6, 3),
        "GALNT1": (6, -6),
        "TBX4": (-38, 8),
        "AGMO": (-38, -8),
        "UBE3D": (6, -10),
        "CRB1": (-34, -4),
    }
    for _, row in overlap[overlap["gene_symbol"].isin(label_offsets)].iterrows():
        sym = row["gene_symbol"]
        dx, dy = label_offsets[sym]
        axes[1].annotate(
            sym,
            (row["log2_fc"], -np.log10(max(row["p_value"], 1e-300))),
            textcoords="offset points",
            xytext=(dx, dy),
            fontsize=7.6,
            fontweight="bold",
            color="#1a202c",
            arrowprops={"arrowstyle": "-", "color": "#718096", "lw": 0.6},
        )

    axes[1].set_xlabel("Osteoblast log2 Fold Change (Fracture - Control)", fontsize=10)
    axes[1].set_ylabel("-log10(Osteoblast DEG p-value)", fontsize=10)
    axes[1].set_title("B. Integration: BMD GWAS Genes in Osteoblasts", fontsize=11, fontweight="bold")
    axes[1].legend(frameon=False, fontsize=8, loc="upper left")
    axes[1].grid(linestyle="--", alpha=0.3)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_gseapy_figure(prerank_df: pd.DataFrame, ora_df: pd.DataFrame, out_path: Path) -> None:
    """Plot top GSEApy prerank pathways and overlapping-gene ORA results."""
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8), dpi=300)

    # Panel A: Top prerank terms by |NES|
    if not prerank_df.empty:
        sub = prerank_df.sort_values("FDR q-val", ascending=True).head(15).copy()
        clean = (
            sub["Term"]
            .astype(str)
            .str.replace("GO_Biological_Process_2023__", "[GO-BP] ", regex=False)
            .str.replace("Reactome_2022__", "[Reactome] ", regex=False)
            .str.replace("KEGG_2021_Human__", "[KEGG] ", regex=False)
            .str.replace(r" \(GO:\d+\)$", "", regex=True)
            .str.replace(r" R-HSA-\d+$", "", regex=True)
            .str.slice(0, 46)
        )
        sub["short_term"] = clean
        sub = sub.sort_values("NES", ascending=True)
        bar_cols = ["#c53030" if v > 0 else "#2b6cb0" for v in sub["NES"]]
        axes[0].barh(sub["short_term"], sub["NES"], color=bar_cols, alpha=0.85)
        axes[0].axvline(0, color="black", linewidth=0.8)
        axes[0].set_xlabel("Normalized Enrichment Score (NES)", fontsize=10)
        axes[0].set_title("A. GSEApy Prerank Top Pathways (Fracture vs. Control)", fontsize=11, fontweight="bold")
        axes[0].tick_params(axis="y", labelsize=8)
        axes[0].grid(axis="x", linestyle="--", alpha=0.3)
    else:
        axes[0].text(0.5, 0.5, "No GSEApy prerank terms returned", ha="center", va="center")

    # Panel B: ORA on overlapping GWAS + Osteoblast candidate genes
    if not ora_df.empty:
        sub_o = ora_df.sort_values(["Adjusted P-value", "P-value"], ascending=True).head(12).copy()
        sub_o["short_term"] = sub_o["Term"].astype(str).str.replace(r" \(GO:\d+\)$", "", regex=True).str.slice(0, 48)
        sub_o["neg_log10_p"] = -np.log10(np.clip(sub_o["P-value"].astype(float), 1e-300, 1.0))
        sub_o = sub_o.sort_values("neg_log10_p", ascending=True)
        axes[1].barh(sub_o["short_term"], sub_o["neg_log10_p"], color="#2f855a", alpha=0.85)
        axes[1].axvline(-np.log10(0.05), color="#4a5568", linestyle="--", linewidth=0.9, label="p = 0.05")
        axes[1].set_xlabel("-log10(P-value)", fontsize=10)
        axes[1].set_title("B. Enrichment of GWAS & Osteoblast Overlap Genes", fontsize=11, fontweight="bold")
        axes[1].tick_params(axis="y", labelsize=8)
        axes[1].grid(axis="x", linestyle="--", alpha=0.3)
        axes[1].legend(frameon=False, loc="lower right")
    else:
        axes[1].text(0.5, 0.5, "No ORA terms returned", ha="center", va="center")

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/config.yaml")
    args = parser.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    gwas_acc = cfg["gwas"]["study_accession"]
    p_thresh = float(cfg["gwas"]["p_threshold"])
    seed = int(cfg["analysis"]["seed"])

    proc_dir = Path("data/processed")
    table_dir = Path("results/tables")
    fig_dir = Path("results/figures")

    deg_df = pd.read_csv(table_dir / "deg_full_results.csv")
    assoc_df = pd.read_csv(proc_dir / f"{gwas_acc}_associations.csv")

    sig_assoc, gwas_gene_df = summarize_gwas_genes(assoc_df, p_thresh=p_thresh)
    gwas_gene_df.to_csv(table_dir / "gwas_candidate_genes.csv", index=False)

    # Merge GWAS candidate genes with osteoblast DEG results
    integrated_df = deg_df.merge(gwas_gene_df, on="gene_symbol", how="left")
    integrated_df["in_gwas_bmd"] = integrated_df["min_gwas_p"].notna()
    integrated_df.to_csv(table_dir / "integrated_gene_table.csv", index=False)

    universe = set(deg_df["gene_symbol"].dropna())
    gwas_set = set(gwas_gene_df["gene_symbol"].dropna())

    enrich_rows = [
        run_fisher_enrichment(
            universe,
            gwas_set,
            set(deg_df.loc[deg_df["fdr_bh"] < 0.05, "gene_symbol"]),
            "FDR < 0.05",
        ),
        run_fisher_enrichment(
            universe,
            gwas_set,
            set(deg_df.loc[deg_df["fdr_bh"] < 0.10, "gene_symbol"]),
            "FDR < 0.10",
        ),
        run_fisher_enrichment(
            universe,
            gwas_set,
            set(deg_df.loc[deg_df["p_value"] < 0.05, "gene_symbol"]),
            "Nominal p < 0.05",
        ),
        run_fisher_enrichment(
            universe,
            gwas_set,
            set(deg_df.loc[(deg_df["p_value"] < 0.05) & (deg_df["log2_fc"].abs() >= 0.5), "gene_symbol"]),
            "Nominal p < 0.05 & |log2FC| >= 0.5",
        ),
    ]
    enrich_summary = pd.DataFrame(enrich_rows)
    enrich_summary.to_csv(table_dir / "gwas_deg_enrichment_summary.csv", index=False)

    # Continuous comparison: |t_stat| of GWAS BMD genes vs non-GWAS genes
    t_gwas = integrated_df.loc[integrated_df["in_gwas_bmd"], "t_stat"].abs()
    t_non = integrated_df.loc[~integrated_df["in_gwas_bmd"], "t_stat"].abs()
    mw_u, mw_p = stats.mannwhitneyu(t_gwas, t_non, alternative="greater")

    overlap_df = (
        integrated_df[integrated_df["in_gwas_bmd"] & (integrated_df["p_value"] < 0.05)]
        .sort_values("p_value", ascending=True)
        .reset_index(drop=True)
    )
    overlap_df.to_csv(table_dir / "integrated_overlap_genes.csv", index=False)

    # Run GSEApy Prerank on full t-statistic ranked list
    gene_sets = cfg["analysis"]["gsea_gene_sets"]
    rnk = deg_df[["gene_symbol", "t_stat"]].dropna().sort_values("t_stat", ascending=False)
    pre_res = gp.prerank(
        rnk=rnk,
        gene_sets=gene_sets,
        min_size=15,
        max_size=500,
        permutation_num=500,
        outdir=None,
        seed=seed,
        verbose=False,
    )
    prerank_df = pre_res.res2d.copy()
    prerank_df.to_csv(table_dir / "gseapy_prerank_results.csv", index=False)

    # Run GSEApy Enrichr ORA on overlapping GWAS + nominal osteoblast DEG genes
    overlap_genes_list = overlap_df["gene_symbol"].dropna().unique().tolist()
    ora_df = pd.DataFrame()
    if len(overlap_genes_list) >= 3:
        enr = gp.enrichr(
            gene_list=overlap_genes_list,
            gene_sets=gene_sets,
            organism="human",
            outdir=None,
            no_plot=True,
        )
        ora_df = enr.results.copy()
    ora_df.to_csv(table_dir / "gseapy_ora_overlap_results.csv", index=False)

    make_gwas_and_overlap_figure(
        sig_assoc,
        integrated_df,
        overlap_df,
        fig_dir / "fig4_gwas_summary_and_overlap.png",
    )
    make_gseapy_figure(
        prerank_df,
        ora_df,
        fig_dir / "fig5_gseapy_enrichment.png",
    )

    print("GWAS-DEG Overlap Summary:")
    print(enrich_summary.to_string(index=False))
    print(f"\nMann-Whitney |t_stat| (GWAS vs non-GWAS): median {t_gwas.median():.3f} vs {t_non.median():.3f}, p={mw_p:.4g}")
    print(f"\nOverlapping GWAS + nominal osteoblast DEG genes ({len(overlap_df)}):")
    print(overlap_df[["gene_symbol", "log2_fc", "t_stat", "p_value", "fdr_bh", "min_gwas_p", "lead_rs_id"]].head(20).to_string(index=False))
    print(f"\nGSEApy prerank total terms: {len(prerank_df)}, FDR < 0.25: {(prerank_df['FDR q-val'] < 0.25).sum()}")
    print(prerank_df[["Name", "Term", "NES", "NOM p-val", "FDR q-val"]].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
