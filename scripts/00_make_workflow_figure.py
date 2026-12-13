"""Generate a publication-grade 300-DPI workflow diagram for Figure 1 of Final_Report.pdf."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_box(ax, x, y, w, h, title, body, header_col, fill_col="#FFFFFF", border_col="#3B1764"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        linewidth=1.4, edgecolor=border_col, facecolor=fill_col, zorder=2,
    )
    ax.add_patch(box)
    hdr = FancyBboxPatch(
        (x, y + h - 0.50), w, 0.50,
        boxstyle="round,pad=0.02,rounding_size=0.10",
        linewidth=0, facecolor=header_col, zorder=3,
    )
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="center", color="white", fontsize=8.6, fontweight="bold", zorder=4)
    ax.text(x + w / 2, y + (h - 0.50) / 2, body, ha="center", va="center", color="#1F1A29", fontsize=7.8, linespacing=1.35, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, color="#F2A900"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4.5",
        linewidth=2.0, color=color, zorder=5,
    )
    ax.add_patch(arr)


def main() -> None:
    fig, ax = plt.subplots(figsize=(13.2, 4.4), dpi=300)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    fig.patch.set_facecolor("#FAF9FC")

    # Inputs (left column)
    draw_box(
        ax, 0.2, 2.35, 2.65, 1.75,
        "Input A: GEO GSE156508",
        "GPL16686 HuGene 2.0 ST\n6 Fracture vs. 6 Control OB\n48,226 probes (log2 scale)",
        header_col="#3B1764", fill_col="#FFFFFF", border_col="#3B1764",
    )
    draw_box(
        ax, 0.2, 0.25, 2.65, 1.75,
        "Input B: GWAS GCST006979",
        "Heel BMD (Morris 2019)\nN = 426,824 UK Biobank\n1,103 loci (p < 5e-8)",
        header_col="#522385", fill_col="#FFFFFF", border_col="#522385",
    )

    # Stage 1: Verification & Mapping
    draw_box(
        ax, 3.35, 1.15, 2.65, 2.15,
        "01: Verify & Map",
        "Python assert checks\n0 missing values verified\nmygene.info + GB_ACC\n-> 24,408 HGNC genes\n-> 1,146 GWAS (907 assayed)",
        header_col="#3B1764", fill_col="#F3EFF9", border_col="#3B1764",
    )

    # Stage 2: Module 1 (DEG + QC)
    draw_box(
        ax, 6.50, 2.35, 2.75, 1.75,
        "02: Module 1 (Expression)",
        "QC boxplots, PCA & clustering\nOLS / t-test + Welch check\nBH FDR -> 1,364 nominal DEGs\nExport signed t-stat (.rnk)",
        header_col="#3B1764", fill_col="#FFFFFF", border_col="#3B1764",
    )

    # Stage 3: Module 2 (GWAS + GSEApy)
    draw_box(
        ax, 6.50, 0.25, 2.75, 1.75,
        "03: Module 2 (Integration)",
        "Fisher's exact overlap tests\nMann-Whitney |t-stat| test\nGSEApy Prerank (4,107 sets)\nEnrichr ORA (64 shared genes)",
        header_col="#1D706A", fill_col="#FFFFFF", border_col="#1D706A",
    )

    # Stage 4: Outputs & Snakemake
    draw_box(
        ax, 9.75, 1.15, 3.20, 2.15,
        "04: Reproducible Outputs",
        "Snakemake 5-rule DAG\n(SEED=42, environment.yml)\nFigures 1-4 & Summary Tables\nFinal_Report.pdf (<=10 pp)\n20-Slide Oral Defense Deck",
        header_col="#3B1764", fill_col="#FFF7E0", border_col="#F2A900",
    )

    draw_arrow(ax, 2.90, 3.22, 3.30, 2.50)
    draw_arrow(ax, 2.90, 1.12, 3.30, 1.90)
    draw_arrow(ax, 6.05, 2.55, 6.45, 3.20)
    draw_arrow(ax, 6.05, 1.90, 6.45, 1.15)
    draw_arrow(ax, 7.87, 2.30, 7.87, 2.05, color="#1D706A")
    draw_arrow(ax, 9.30, 3.20, 9.70, 2.55)
    draw_arrow(ax, 9.30, 1.15, 9.70, 1.90)

    out_path = Path("results/figures/fig0_workflow_diagram.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
