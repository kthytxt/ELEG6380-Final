"""Perform GSE156508 quality control, PCA, clustering, and continuous-expression DEG analysis."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
import yaml


CANDIDATE_GENES = [
    "RUNX2",
    "SP7",
    "LRP5",
    "SOST",
    "TNFRSF11B",
    "COL1A1",
    "ALPL",
    "BGLAP",
    "CARM1",
    "DNMT3A",
]

PALETTE = {"control": "#2b6cb0", "fracture": "#c53030"}


def compute_deg_table(expr_df: pd.DataFrame, meta_df: pd.DataFrame) -> pd.DataFrame:
    """Fit gene-wise OLS linear models and Welch t-tests on log2 normalized microarray intensities."""
    ctrl_cols = meta_df.loc[meta_df["group"] == "control", "accession"].tolist()
    frac_cols = meta_df.loc[meta_df["group"] == "fracture", "accession"].tolist()
    sample_cols = ctrl_cols + frac_cols

    x_design = sm.add_constant(np.array([0.0] * len(ctrl_cols) + [1.0] * len(frac_cols)))
    y_mat = expr_df[sample_cols].to_numpy(dtype=float)

    ctrl_mat = expr_df[ctrl_cols].to_numpy(dtype=float)
    frac_mat = expr_df[frac_cols].to_numpy(dtype=float)

    mean_ctrl = ctrl_mat.mean(axis=1)
    mean_frac = frac_mat.mean(axis=1)
    log2_fc = mean_frac - mean_ctrl

    sd_ctrl = ctrl_mat.std(axis=1, ddof=1)
    sd_frac = frac_mat.std(axis=1, ddof=1)
    pooled_sd = np.sqrt(((len(ctrl_cols) - 1) * sd_ctrl**2 + (len(frac_cols) - 1) * sd_frac**2) / (len(sample_cols) - 2))
    cohens_d = np.where(pooled_sd > 0, log2_fc / pooled_sd, 0.0)

    # Vectorized OLS (equivalent to Student's two-sample t-test on 2 groups)
    n = len(sample_cols)
    df_resid = n - 2
    se_diff = pooled_sd * np.sqrt(1.0 / len(ctrl_cols) + 1.0 / len(frac_cols))
    t_ols = np.where(se_diff > 0, log2_fc / se_diff, 0.0)
    p_ols = 2.0 * stats.t.sf(np.abs(t_ols), df=df_resid)

    # Welch t-test sensitivity check
    t_welch, p_welch = stats.ttest_ind(frac_mat, ctrl_mat, axis=1, equal_var=False)
    t_welch = np.nan_to_num(t_welch, nan=0.0)
    p_welch = np.nan_to_num(p_welch, nan=1.0)

    # Verify one gene explicitly with statsmodels OLS
    test_fit = sm.OLS(y_mat[0], x_design).fit()
    assert np.isclose(test_fit.tvalues[1], t_ols[0], atol=1e-6), "OLS t-stat mismatch"

    _, fdr_ols, _, _ = multipletests(p_ols, method="fdr_bh")
    _, fdr_welch, _, _ = multipletests(p_welch, method="fdr_bh")

    deg_df = pd.DataFrame(
        {
            "gene_symbol": expr_df["gene_symbol"],
            "ID_REF": expr_df["ID_REF"],
            "mean_control": mean_ctrl,
            "mean_fracture": mean_frac,
            "log2_fc": log2_fc,
            "cohens_d": cohens_d,
            "se": se_diff,
            "t_stat": t_ols,
            "p_value": p_ols,
            "fdr_bh": fdr_ols,
            "t_welch": t_welch,
            "p_welch": p_welch,
            "fdr_welch": fdr_welch,
        }
    ).sort_values("p_value", ascending=True).reset_index(drop=True)
    return deg_df


def make_qc_and_pca_figure(
    expr_df: pd.DataFrame, meta_df: pd.DataFrame, pca_df: pd.DataFrame, var_exp: np.ndarray, out_path: Path
) -> None:
    """Plot sample log2 intensity distributions and PCA projection."""
    sample_cols = meta_df["accession"].tolist()
    group_map = dict(zip(meta_df["accession"], meta_df["group"]))

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), dpi=300)

    # Panel A: Sample intensity boxplots
    box_data = [expr_df[s].to_numpy() for s in sample_cols]
    bp = axes[0].boxplot(box_data, patch_artist=True, showfliers=False, medianprops={"color": "#111111", "linewidth": 1.4})
    for patch, s in zip(bp["boxes"], sample_cols):
        patch.set_facecolor(PALETTE[group_map[s]])
        patch.set_alpha(0.75)
    axes[0].set_xticks(range(1, len(sample_cols) + 1))
    axes[0].set_xticklabels(sample_cols, rotation=45, ha="right", fontsize=8.5)
    axes[0].set_ylabel("Normalized log2 Intensity", fontsize=10)
    axes[0].set_title("A. Per-Sample Expression Distributions (GSE156508)", fontsize=11, fontweight="bold")
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    for grp, col in PALETTE.items():
        axes[0].plot([], [], color=col, linewidth=8, alpha=0.75, label=f"{grp} (n=6)")
    axes[0].set_ylim(0.0, 11.4)
    axes[0].legend(frameon=False, loc="upper right", ncol=2)

    # Panel B: PCA plot
    for grp, sub in pca_df.groupby("group"):
        axes[1].scatter(
            sub["PC1"],
            sub["PC2"],
            c=PALETTE[grp],
            s=85,
            alpha=0.9,
            edgecolors="white",
            linewidth=0.9,
            label=f"{grp} (n=6)",
        )
    for _, row in pca_df.iterrows():
        axes[1].annotate(
            row["accession"].replace("GSM4732", "GSM.."),
            (row["PC1"], row["PC2"]),
            textcoords="offset points",
            xytext=(5, 4),
            fontsize=7.5,
            color="#333333",
        )
    axes[1].axhline(0, color="#aaaaaa", linestyle="--", linewidth=0.8)
    axes[1].axvline(0, color="#aaaaaa", linestyle="--", linewidth=0.8)
    axes[1].set_xlabel(f"PC1 ({var_exp[0]*100:.1f}% variance)", fontsize=10)
    axes[1].set_ylabel(f"PC2 ({var_exp[1]*100:.1f}% variance)", fontsize=10)
    axes[1].set_title("B. Principal Component Analysis (All Mapped Genes)", fontsize=11, fontweight="bold")
    axes[1].legend(frameon=False, loc="best")
    axes[1].grid(linestyle="--", alpha=0.35)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_sample_clustering_figure(corr_df: pd.DataFrame, meta_df: pd.DataFrame, out_path: Path) -> None:
    """Plot hierarchical clustering of sample-to-sample Pearson correlations."""
    group_series = meta_df.set_index("accession")["group"]
    row_colors = group_series.map(PALETTE)
    g = sns.clustermap(
        corr_df,
        cmap="mako",
        vmin=corr_df.min().min() - 0.005,
        vmax=1.0,
        row_colors=row_colors,
        col_colors=row_colors,
        figsize=(7.8, 7.2),
        annot=True,
        fmt=".3f",
        annot_kws={"size": 7},
        linewidths=0.4,
        cbar_kws={"label": "Pearson r"},
    )
    g.fig.suptitle("Sample-to-Sample Hierarchical Clustering (GSE156508)", y=1.06, fontsize=12, fontweight="bold")
    for grp, col in PALETTE.items():
        g.ax_col_dendrogram.bar(0, 0, color=col, label=grp, linewidth=0)
    g.ax_col_dendrogram.legend(loc="center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.12))
    g.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(g.fig)


def make_volcano_and_heatmap(
    deg_df: pd.DataFrame, expr_df: pd.DataFrame, meta_df: pd.DataFrame, out_path: Path
) -> None:
    """Plot volcano plot of fracture vs. control DEGs alongside a top-30 gene z-score heatmap."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.15]})

    # Panel A: Volcano
    neg_log10_p = -np.log10(np.clip(deg_df["p_value"], 1e-300, 1.0))
    fc = deg_df["log2_fc"]
    fdr = deg_df["fdr_bh"]

    colors = np.where(
        (fdr < 0.05) & (fc > 0),
        "#c53030",
        np.where(
            (fdr < 0.05) & (fc < 0),
            "#2b6cb0",
            np.where(deg_df["p_value"] < 0.05, "#dd6b20", "#a0aec0"),
        ),
    )
    axes[0].scatter(fc, neg_log10_p, c=colors, s=11, alpha=0.65, edgecolors="none")
    axes[0].axhline(-np.log10(0.05), color="#4a5568", linestyle="--", linewidth=0.9, label="Nominal p = 0.05")
    axes[0].axvline(0, color="#718096", linestyle=":", linewidth=0.8)

    # Annotate top non-overlapping hits + candidate osteoblast genes
    top_to_label = ["TIAM1", "PTGER4", "SLC4A8", "PTPN6", "TASP1", "TBC1D30", "MET"]
    cand_hits = deg_df[deg_df["gene_symbol"].isin(CANDIDATE_GENES) & (deg_df["p_value"] < 0.10)]["gene_symbol"].tolist()
    label_set = set(top_to_label + cand_hits)
    label_rows = deg_df[deg_df["gene_symbol"].isin(label_set)]
    offsets = {
        "TIAM1": (5, 2),
        "PTGER4": (-44, 2),
        "SLC4A8": (5, 2),
        "PTPN6": (-40, 4),
        "TASP1": (5, 2),
        "TBC1D30": (5, -8),
        "MET": (-28, -4),
        "CARM1": (5, 3),
        "LRP5": (-32, 3),
    }
    for _, row in label_rows.iterrows():
        sym = row["gene_symbol"]
        dx, dy = offsets.get(sym, (4, 3))
        axes[0].annotate(
            sym,
            (row["log2_fc"], -np.log10(max(row["p_value"], 1e-300))),
            textcoords="offset points",
            xytext=(dx, dy),
            fontsize=7.6,
            fontweight="bold" if sym in CANDIDATE_GENES else "normal",
            color="#1a202c",
            arrowprops={"arrowstyle": "-", "color": "#718096", "lw": 0.6} if sym in {"CARM1", "LRP5", "PTPN6"} else None,
        )

    axes[0].set_xlabel("log2 Fold Change (Fracture - Control)", fontsize=10)
    axes[0].set_ylabel("-log10(p-value)", fontsize=10)
    axes[0].set_title("A. Differential Expression Volcano Plot", fontsize=11, fontweight="bold")
    axes[0].grid(linestyle="--", alpha=0.3)

    # Custom legend
    for lbl, c in [
        ("FDR < 0.05 (Up)", "#c53030"),
        ("FDR < 0.05 (Down)", "#2b6cb0"),
        ("Nominal p < 0.05", "#dd6b20"),
        ("Not Significant", "#a0aec0"),
    ]:
        axes[0].scatter([], [], c=c, s=28, label=lbl)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")

    # Panel B: Top 30 DE genes row-z-score heatmap
    top30 = deg_df.head(30)["gene_symbol"].tolist()
    sample_cols = (
        meta_df.loc[meta_df["group"] == "control", "accession"].tolist()
        + meta_df.loc[meta_df["group"] == "fracture", "accession"].tolist()
    )
    sub = expr_df.set_index("gene_symbol").loc[top30, sample_cols]
    sub_z = sub.sub(sub.mean(axis=1), axis=0).div(sub.std(axis=1, ddof=1).replace(0, 1), axis=0)
    sns.heatmap(
        sub_z,
        ax=axes[1],
        cmap="RdBu_r",
        center=0,
        vmin=-2.2,
        vmax=2.2,
        yticklabels=True,
        xticklabels=True,
        cbar_kws={"label": "Row Z-score"},
    )
    axes[1].axvline(6, color="black", linewidth=1.6)
    axes[1].set_title("B. Top 30 Osteoblast DEGs (Control | Fracture)", fontsize=11, fontweight="bold")
    axes[1].tick_params(axis="y", labelsize=7.2)
    axes[1].tick_params(axis="x", labelsize=7.5, rotation=45)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/config.yaml")
    args = parser.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    geo_acc = cfg["geo"]["accession"]

    proc_dir = Path("data/processed")
    table_dir = Path("results/tables")
    fig_dir = Path("results/figures")
    table_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    meta_df = pd.read_csv(proc_dir / f"{geo_acc}_metadata.csv")
    expr_df = pd.read_csv(proc_dir / f"{geo_acc}_gene_expression.csv")
    sample_cols = meta_df["accession"].tolist()

    # 1. Sample QC table
    qc_rows = []
    for _, m in meta_df.iterrows():
        vals = expr_df[m["accession"]].to_numpy(dtype=float)
        qc_rows.append(
            {
                "accession": m["accession"],
                "title": m["title"],
                "group": m["group"],
                "mean": float(np.mean(vals)),
                "median": float(np.median(vals)),
                "sd": float(np.std(vals, ddof=1)),
                "iqr": float(np.percentile(vals, 75) - np.percentile(vals, 25)),
                "min": float(np.min(vals)),
                "max": float(np.max(vals)),
            }
        )
    qc_df = pd.DataFrame(qc_rows)
    qc_df.to_csv(table_dir / "qc_sample_summary.csv", index=False)

    # 2. Sample correlation and PCA
    corr_df = expr_df[sample_cols].corr(method="pearson")
    corr_df.to_csv(table_dir / "sample_correlation.csv")

    mat_t = expr_df[sample_cols].to_numpy(dtype=float).T
    mat_scaled = StandardScaler().fit_transform(mat_t)
    pca = PCA(n_components=min(6, len(sample_cols)), random_state=int(cfg["analysis"]["seed"]))
    coords = pca.fit_transform(mat_scaled)
    pca_df = pd.DataFrame(
        {
            "accession": sample_cols,
            "group": meta_df["group"].tolist(),
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "PC3": coords[:, 2],
        }
    )
    pca_df.to_csv(table_dir / "pca_coordinates.csv", index=False)

    # 3. Differential expression analysis
    deg_df = compute_deg_table(expr_df, meta_df)
    deg_df.to_csv(table_dir / "deg_full_results.csv", index=False)

    # GSEApy prerank input
    rnk_df = deg_df[["gene_symbol", "t_stat"]].sort_values("t_stat", ascending=False)
    rnk_df.to_csv(table_dir / "gseapy_prerank_input.rnk", sep="\t", header=False, index=False)

    # Named candidate osteoblast/BMD genes summary
    cand_df = deg_df[deg_df["gene_symbol"].isin(CANDIDATE_GENES)].sort_values("p_value")
    cand_df.to_csv(table_dir / "candidate_genes_deg.csv", index=False)

    # 4. Figures
    make_qc_and_pca_figure(expr_df, meta_df, pca_df, pca.explained_variance_ratio_, fig_dir / "fig1_qc_distributions_pca.png")
    make_sample_clustering_figure(corr_df, meta_df, fig_dir / "fig2_sample_clustering_heatmap.png")
    make_volcano_and_heatmap(deg_df, expr_df, meta_df, fig_dir / "fig3_volcano_and_top_deg_heatmap.png")

    n_fdr05 = int((deg_df["fdr_bh"] < 0.05).sum())
    n_fdr10 = int((deg_df["fdr_bh"] < 0.10).sum())
    n_nom05 = int((deg_df["p_value"] < 0.05).sum())
    print(f"Unique genes tested: {len(deg_df)}")
    print(f"FDR < 0.05: {n_fdr05} | FDR < 0.10: {n_fdr10} | Nominal p < 0.05: {n_nom05}")
    print("\nTop 10 DEGs by p-value:")
    print(deg_df[["gene_symbol", "log2_fc", "t_stat", "p_value", "fdr_bh"]].head(10).to_string(index=False))
    print("\nCandidate Osteoblast/BMD Genes:")
    print(cand_df[["gene_symbol", "log2_fc", "t_stat", "p_value", "fdr_bh"]].to_string(index=False))


if __name__ == "__main__":
    main()
