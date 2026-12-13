"""Generate a single-pass gslides mutate batch JSON for the 10-slide PVAMU ELEG 6380 Oral Defense."""

from __future__ import annotations

import json
from pathlib import Path

# 720 x 405 PT standard Google Slides widescreen canvas
PV_PURPLE = "#3B1764"
PV_PURPLE_MID = "#522385"
PV_GOLD = "#F2A900"
PV_GOLD_SOFT = "#FFF7E0"
BG_LIGHT = "#FAF9FC"
CARD_BG = "#FFFFFF"
CARD_ALT = "#F3EFF9"
BORDER_LAV = "#D8CFEA"
TEXT_DARK = "#1F1A29"
TEXT_MUTED = "#5A5268"
WHITE = "#FFFFFF"
TEAL_ACCENT = "#1D706A"
RED_ACCENT = "#B8292F"
SUB_LIGHT = "#E8DFF5"
KPI_BG = "#4B227A"

FONT = "Roboto"
TOTAL = 10


def add_header_footer(ops: list[dict], slide_id: str, title: str, tag: str, num: int) -> None:
    ops.append({"op": "set-background", "slide": slide_id, "color": BG_LIGHT})
    # Top purple accent bar
    ops.append({"op": "add-shape", "slide": slide_id, "shape_type": "RECTANGLE", "x": 0, "y": 0, "width": 720, "height": 5, "background_color": PV_PURPLE})
    # Section pill
    ops.append({
        "op": "add-textbox", "slide": slide_id, "text": tag.upper(),
        "x": 24, "y": 11, "width": 165, "height": 16,
        "font_size": 7.5, "bold": True, "color": PV_PURPLE_MID, "background_color": CARD_ALT,
        "font_family": FONT, "alignment": "center", "content_alignment": "MIDDLE",
    })
    # Title
    ops.append({
        "op": "add-textbox", "slide": slide_id, "text": title,
        "x": 24, "y": 29, "width": 672, "height": 26,
        "font_size": 17, "bold": True, "color": PV_PURPLE, "background_color": "transparent",
        "font_family": FONT, "alignment": "left", "content_alignment": "MIDDLE",
    })
    # Gold accent rule
    ops.append({"op": "add-shape", "slide": slide_id, "shape_type": "RECTANGLE", "x": 24, "y": 56, "width": 672, "height": 2, "background_color": PV_GOLD})
    # Footer rule + text
    ops.append({"op": "add-shape", "slide": slide_id, "shape_type": "RECTANGLE", "x": 24, "y": 382, "width": 672, "height": 1, "background_color": BORDER_LAV})
    ops.append({
        "op": "add-textbox", "slide": slide_id,
        "text": "ELEG 6380 · Intro to Bioinformatics · Fall 2026  |  Prairie View A&M University  |  Kathy Nguyen",
        "x": 24, "y": 385, "width": 560, "height": 16,
        "font_size": 7.5, "color": TEXT_MUTED, "font_family": FONT,
    })
    ops.append({
        "op": "add-textbox", "slide": slide_id,
        "text": f"{num} / {TOTAL}",
        "x": 620, "y": 385, "width": 76, "height": 16,
        "font_size": 7.5, "bold": True, "color": PV_PURPLE, "background_color": "transparent",
        "font_family": FONT, "alignment": "right",
    })


def add_card(
    ops: list[dict], slide_id: str, x: float, y: float, w: float, h: float,
    title: str | None = None, body: str | None = None,
    bg: str = CARD_BG, accent: str | None = PV_PURPLE, body_size: float = 9.5, line_spacing: int = 125
) -> None:
    ops.append({
        "op": "add-shape", "slide": slide_id, "shape_type": "ROUND_RECTANGLE",
        "x": x, "y": y, "width": w, "height": h, "background_color": bg,
    })
    if accent:
        ops.append({
            "op": "add-shape", "slide": slide_id, "shape_type": "RECTANGLE",
            "x": x + 6, "y": y + 1, "width": w - 12, "height": 3, "background_color": accent,
        })
    if title:
        ops.append({
            "op": "add-textbox", "slide": slide_id, "text": title,
            "x": x + 10, "y": y + 7, "width": w - 20, "height": 20,
            "font_size": 10.5, "bold": True, "color": PV_PURPLE, "background_color": "transparent",
            "font_family": FONT, "content_alignment": "TOP",
        })
    if body:
        by = y + (27 if title else 8)
        bh = h - (33 if title else 14)
        ops.append({
            "op": "add-textbox", "slide": slide_id, "text": body,
            "x": x + 10, "y": by, "width": w - 20, "height": bh,
            "font_size": body_size, "color": TEXT_DARK, "background_color": "transparent",
            "font_family": FONT, "line_spacing": line_spacing, "content_alignment": "TOP",
        })


def add_table(
    ops: list[dict], slide_id: str, table_id: str, x: float, y: float, w: float, h: float,
    headers: list[str], rows: list[list[str]], font_size: float = 8.2
) -> None:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    ops.append({
        "op": "add-table", "slide": slide_id, "id": table_id,
        "rows": n_rows, "cols": n_cols, "x": x, "y": y, "width": w, "height": h,
    })
    for c, h_txt in enumerate(headers):
        ops.append({
            "op": "set-table-cell", "table": table_id, "row": 0, "col": c,
            "text": h_txt, "color": WHITE, "bold": True, "font_size": font_size,
            "font_family": FONT, "background_color": PV_PURPLE,
        })
    for r_idx, row in enumerate(rows, start=1):
        bg = CARD_BG if r_idx % 2 == 1 else CARD_ALT
        for c, val in enumerate(row):
            ops.append({
                "op": "set-table-cell", "table": table_id, "row": r_idx, "col": c,
                "text": val, "color": TEXT_DARK, "bold": (c == 0), "font_size": font_size,
                "font_family": FONT, "background_color": bg,
            })


def main() -> None:
    ops: list[dict] = []

    # =========================================================================
    # SLIDE 1 (p): Title Slide
    # =========================================================================
    ops.extend([
        {"op": "delete-element", "element": "i0"},
        {"op": "delete-element", "element": "i1"},
        {"op": "set-background", "slide": "p", "color": PV_PURPLE},
        {"op": "add-shape", "slide": "p", "shape_type": "RECTANGLE", "x": 0, "y": 0, "width": 720, "height": 8, "background_color": PV_GOLD},
        {"op": "add-shape", "slide": "p", "shape_type": "RECTANGLE", "x": 0, "y": 8, "width": 14, "height": 397, "background_color": PV_PURPLE_MID},
        {
            "op": "add-textbox", "slide": "p",
            "text": "ELEG 6380 · INTRO TO BIOINFORMATICS · FALL 2026 · ORAL DEFENSE",
            "x": 44, "y": 44, "width": 410, "height": 22,
            "font_size": 9, "bold": True, "color": PV_PURPLE, "background_color": PV_GOLD,
            "font_family": FONT, "alignment": "center", "content_alignment": "MIDDLE",
        },
        {
            "op": "add-textbox", "slide": "p",
            "text": "Integrating Genetic Variants and Osteoblast\nGene Expression to Investigate Bone Fragility",
            "x": 44, "y": 82, "width": 635, "height": 95,
            "font_size": 27, "bold": True, "color": WHITE, "background_color": "transparent",
            "font_family": FONT, "line_spacing": 112,
        },
        {
            "op": "add-textbox", "slide": "p",
            "text": "A Reproducible Snakemake & Quarto Pipeline Linking BMD GWAS Loci (GCST006979) to Primary Human Osteoblast Transcriptomes (GSE156508)",
            "x": 44, "y": 182, "width": 620, "height": 42,
            "font_size": 11.5, "color": SUB_LIGHT, "background_color": "transparent",
            "font_family": FONT, "line_spacing": 120,
        },
        {"op": "add-shape", "slide": "p", "shape_type": "RECTANGLE", "x": 44, "y": 234, "width": 220, "height": 3, "background_color": PV_GOLD},
        {
            "op": "add-textbox", "slide": "p",
            "text": "Kathy Nguyen  |  Prairie View A&M University",
            "x": 44, "y": 244, "width": 520, "height": 22,
            "font_size": 12.5, "bold": True, "color": WHITE, "font_family": FONT,
        },
        {
            "op": "add-textbox", "slide": "p",
            "text": "Department of Electrical & Computer Engineering · Instructor: Seungchan Kim, Ph.D. · December 2026",
            "x": 44, "y": 266, "width": 600, "height": 20,
            "font_size": 10, "color": PV_GOLD, "font_family": FONT,
        },
    ])

    kpis = [
        ("GEO GSE156508", "6 Fracture vs. 6 Control\n24,408 Mapped Genes"),
        ("GWAS GCST006979", "Heel BMD (N = 426,824)\n1,103 Loci · 1,146 Genes"),
        ("Cross-Cohort Overlap", "64 Shared Genes (p < 0.05)\nOR = 2.25 at |log2FC| >= 0.5"),
        ("Reproducibility", "Snakemake 5-Rule DAG\nQuarto Standalone HTML"),
    ]
    for i, (kt, kb) in enumerate(kpis):
        kx = 44 + i * 161
        ops.append({"op": "add-shape", "slide": "p", "shape_type": "ROUND_RECTANGLE", "x": kx, "y": 310, "width": 150, "height": 68, "background_color": KPI_BG})
        ops.append({"op": "add-shape", "slide": "p", "shape_type": "RECTANGLE", "x": kx + 6, "y": 311, "width": 138, "height": 2.5, "background_color": PV_GOLD})
        ops.append({
            "op": "add-textbox", "slide": "p", "text": kt,
            "x": kx + 8, "y": 317, "width": 134, "height": 18,
            "font_size": 9.5, "bold": True, "color": PV_GOLD, "font_family": FONT,
        })
        ops.append({
            "op": "add-textbox", "slide": "p", "text": kb,
            "x": kx + 8, "y": 336, "width": 134, "height": 36,
            "font_size": 8.5, "color": WHITE, "font_family": FONT, "line_spacing": 115,
        })
    ops.append({
        "op": "set-notes", "slide": "p",
        "text": "Good morning/afternoon Dr. Kim and classmates. Today I am presenting my ELEG 6380 Fall 2026 final project: Integrating Genetic Variants and Osteoblast Gene Expression to Investigate Bone Fragility. My workflow connects BMD GWAS loci from GCST006979 with primary human osteoblast transcriptomes from GEO GSE156508 inside a reproducible Snakemake and Quarto pipeline.",
    })

    # =========================================================================
    # SLIDE 2: Biological Motivation & Hypothesis
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_2"})
    add_header_footer(ops, "SLIDE_2", "Biological Motivation, Hypothesis & Candidate Genes", "1 · Motivation & Hypothesis", 2)
    add_card(
        ops, "SLIDE_2", 24, 66, 326, 240,
        "Clinical Context & Mechanistic Gap",
        "• Osteoporotic Bone Fragility: Weakened bone microarchitecture and low BMD drive high-morbidity fractures.\n"
        "• Role of Osteoblasts: Osteoblasts form and mineralize new bone matrix; impaired osteoblast function lowers bone strength.\n"
        "• GWAS-to-Function Gap: GWAS has mapped >1,000 BMD loci (Zhu et al., 2021), yet SNP hits rarely prove transcriptional dysregulation inside human osteoblasts.\n"
        "• Integrative Rationale: Intersecting BMD risk loci with fracture osteoblast DEGs prioritizes high-confidence mechanisms.",
        bg=CARD_BG, accent=PV_PURPLE, body_size=9.5, line_spacing=125,
    )
    add_card(
        ops, "SLIDE_2", 366, 66, 330, 240,
        "Falsifiable Hypothesis & Named Candidates",
        "• Primary Hypothesis: Genes mapped to genome-wide significant BMD variants in GCST006979 will significantly overlap with genes altered in fracture osteoblasts (GSE156508), enriched in bone formation, mineralization, and remodeling pathways.\n"
        "• Null Hypothesis (H0): GWAS candidate genes show no greater overlap or test-statistic magnitude than non-GWAS genes.\n"
        "• A Priori Candidates: RUNX2, LRP5, CARM1, DNMT3A, TNFRSF11B, and SOST.",
        bg=CARD_ALT, accent=PV_GOLD, body_size=9.5, line_spacing=125,
    )
    add_card(
        ops, "SLIDE_2", 24, 318, 672, 54,
        None,
        "Peer-Reviewed Foundation: Panach et al. (2020, Sci. Rep., GSE156508) · Morris et al. (2019, Nat. Genet., GCST006979) · Sabik et al. (2020, Cell Rep.) · Zhu et al. (2021, Bone Res.).",
        bg=PV_GOLD_SOFT, accent=PV_GOLD, body_size=9.0, line_spacing=120,
    )
    ops.append({
        "op": "set-notes", "slide": "SLIDE_2",
        "text": "Slide 2 frames the biological question and states our falsifiable hypothesis alongside named candidate genes (RUNX2, LRP5, CARM1, TNFRSF11B, SOST) per midterm proposal feedback.",
    })

    # =========================================================================
    # SLIDE 3: Verified Public Datasets & Assay Check
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_3"})
    add_header_footer(ops, "SLIDE_3", "Verified Public Datasets & Programmatic QC Checks", "2 · Dataset Verification", 3)
    add_table(
        ops, "SLIDE_3", "TABLE_3", 24, 66, 672, 178,
        ["Verification Metric", "GSE156508 (Expression Module)", "GCST006979 (GWAS Module)"],
        [
            ["Accession & Source", "NCBI GEO: GSE156508 (Panach et al., 2020)", "NHGRI-EBI GWAS Catalog: GCST006979 (PMID: 30598549)"],
            ["Platform / Trait", "GPL16686: Affymetrix HuGene 2.0 ST Array", "Heel bone mineral density (Morris et al., 2019)"],
            ["Cohort & Replicates", "6 Control (GSM4732740–45) vs. 6 Fracture (GSM4732746–51)", "426,824 British ancestry individuals (UK Biobank)"],
            ["Feature / Locus Scale", "48,226 probes -> 27,637 unique -> 24,408 HGNC genes", "1,103 sig. associations (p < 5e-8) -> 1,146 genes"],
            ["Integrity & Universe", "0 missing values; continuous log2 (0.42–13.26, med 3.00)", "907 GWAS candidate genes in GSE156508 universe"],
        ],
        font_size=8.2,
    )
    add_card(
        ops, "SLIDE_3", 24, 256, 328, 118,
        "Assay Verification Fix (Midterm Feedback)",
        "• Continuous Microarray Intensities: GEO header verified GPL16686 TAC global-scaled log2 intensities—not integer RNA-seq counts.\n"
        "• Correct Statistical Test: Replaced PyDESeq2 with gene-wise OLS linear model / Student's t-test (+ Welch sensitivity) and BH FDR.",
        bg=CARD_BG, accent=PV_PURPLE, body_size=8.8, line_spacing=120,
    )
    add_card(
        ops, "SLIDE_3", 368, 256, 328, 118,
        "Programmatic Verification Script",
        "• Automated Assertions: scripts/01_acquire_and_verify.py checks n = 6 vs. 6 groups, GPL16686 ID, zero NaNs, and continuous log2 scale.\n"
        "• Probe Annotation: Mapped via mygene.info (reporter.HuGene-2_1 + GPL16686 GB_ACC fallback) to 24,408 unique HGNC symbols.",
        bg=CARD_ALT, accent=PV_GOLD, body_size=8.8, line_spacing=120,
    )
    ops.append({
        "op": "set-notes", "slide": "SLIDE_3",
        "text": "Slide 3 summarizes programmatic dataset verification. GSE156508 uses GPL16686 Affymetrix HuGene 2.0 ST continuous log2 intensities (0.42 to 13.26, 0 missing values), confirming OLS/t-test + BH FDR is appropriate instead of PyDESeq2. GCST006979 adds 1,103 genome-wide significant heel BMD loci mapping to 1,146 genes (907 in our expression universe).",
    })

    # =========================================================================
    # SLIDE 4: Reproducible Snakemake Pipeline Architecture
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_4"})
    add_header_footer(ops, "SLIDE_4", "End-to-End Reproducible Snakemake Pipeline Architecture", "3 · Pipeline & Automation", 4)

    dag_nodes = [
        ("1. Config & Inputs", "config/config.yaml\nGSE156508 (GEO)\nGCST006979 (GWAS)", PV_PURPLE_MID),
        ("2. Acquire & Verify", "01_acquire_and_verify.py\nProbe->Gene (24,408)\nSample & Scale Checks", PV_PURPLE),
        ("3. QC & DEG", "02_qc_and_deg.py\nPCA, Clustering, OLS/t\nBH FDR & .rnk Export", PV_PURPLE),
        ("4. Integrate & GSEA", "03_gwas_integration\nFisher, Mann-Whitney\nGSEApy Prerank + ORA", TEAL_ACCENT),
        ("5. Quarto & Slides", "week12 / final_report.qmd\n--embed-resources HTML\nOral Defense Deck", PV_PURPLE),
    ]
    bw, gw, sx, ty, bh = 120, 18, 24, 78, 122
    for i, (nt, nb, nc) in enumerate(dag_nodes):
        bx = sx + i * (bw + gw)
        ops.append({"op": "add-shape", "slide": "SLIDE_4", "shape_type": "ROUND_RECTANGLE", "x": bx, "y": ty, "width": bw, "height": bh, "background_color": CARD_BG, "id": f"DAG_{i}"})
        ops.append({"op": "style-shape", "element": f"DAG_{i}", "outline_color": nc, "outline_weight": 1.5})
        ops.append({
            "op": "add-textbox", "slide": "SLIDE_4", "text": nt,
            "x": bx, "y": ty, "width": bw, "height": 26,
            "font_size": 8.5, "bold": True, "color": WHITE, "background_color": nc,
            "font_family": FONT, "alignment": "center", "content_alignment": "MIDDLE",
        })
        ops.append({
            "op": "add-textbox", "slide": "SLIDE_4", "text": nb,
            "x": bx + 5, "y": ty + 32, "width": bw - 10, "height": bh - 36,
            "font_size": 8.2, "color": TEXT_DARK, "background_color": "transparent",
            "font_family": FONT, "alignment": "center", "line_spacing": 125,
        })
        if i < len(dag_nodes) - 1:
            ops.append({
                "op": "add-line", "slide": "SLIDE_4", "line_category": "STRAIGHT",
                "x": bx + bw + 2, "y": ty + bh / 2, "width": gw - 4, "height": 0,
                "end_arrow": "FILL_ARROW", "line_weight": 2.2, "color": PV_GOLD,
            })

    eng_cards = [
        ("FAIR & Push-Button Execution", "snakemake --snakefile workflow/Snakefile --cores 1\nReproduces downloads, 13 CSV tables, 5 high-DPI figures, and Quarto HTMLs deterministically."),
        ("Parameterized Configuration", "All GEO/GWAS accessions, GSM sample groups, p/FDR thresholds, GSEApy libraries, and seeds live in config/config.yaml."),
        ("Self-Contained Quarto Reports", "Both Week 12 Milestone and Week 15 Final HTML reports embed Mermaid diagrams, figures, and the 5-column AI Audit Log."),
    ]
    for i, (et, eb) in enumerate(eng_cards):
        ex = 24 + i * 228
        add_card(ops, "SLIDE_4", ex, 222, 216, 148, et, eb, bg=CARD_ALT if i == 1 else CARD_BG, accent=PV_GOLD if i == 1 else PV_PURPLE, body_size=9.0, line_spacing=125)
    ops.append({
        "op": "set-notes", "slide": "SLIDE_4",
        "text": "Slide 4 illustrates our 5-rule Snakemake DAG. All thresholds and accessions live in config/config.yaml, and Snakemake deterministically reproduces every table, figure, and standalone Quarto HTML report.",
    })

    # =========================================================================
    # SLIDE 5: Module 1 — QC, PCA & Clustering (fig1 + fig2 inserted after batch)
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_5"})
    add_header_footer(ops, "SLIDE_5", "Module 1: Quality Control, PCA & Sample Clustering (GSE156508)", "4 · Expression QC", 5)
    add_card(ops, "SLIDE_5", 24, 64, 408, 174, None, None, bg=CARD_BG, accent=None)
    add_card(
        ops, "SLIDE_5", 24, 246, 408, 128,
        "Quality Control & Exploratory Findings",
        "• Consistent Normalization: All 12 arrays show tight medians (3.84–3.92) and IQRs (2.74–3.02) with 0 missing values—all samples retained.\n"
        "• High Concordance: Pairwise Pearson correlations span r = 0.961–0.985.\n"
        "• PCA Structure: PC1 (19.0%) and PC2 (13.6%) reflect donor variance with partial group separation.",
        bg=CARD_ALT, accent=PV_PURPLE, body_size=8.6, line_spacing=120,
    )
    add_card(ops, "SLIDE_5", 444, 64, 252, 310, None, None, bg=CARD_BG, accent=None)
    ops.append({
        "op": "set-notes", "slide": "SLIDE_5",
        "text": "Slide 5 shows Module 1 QC. All 12 arrays exhibit nearly identical log2 intensity distributions (medians 3.84–3.92) and high sample-to-sample correlation (r = 0.961–0.985), confirming no technical outliers.",
    })

    # =========================================================================
    # SLIDE 6: Module 1 — DEGs & Contingency (fig3 inserted after batch)
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_6"})
    add_header_footer(ops, "SLIDE_6", "Module 1: Continuous-Expression DEGs & Contingency Activation", "5 · Differential Expression", 6)
    add_card(ops, "SLIDE_6", 24, 64, 456, 192, None, None, bg=CARD_BG, accent=None)
    add_card(
        ops, "SLIDE_6", 490, 64, 206, 192,
        "DEG & Contingency Summary",
        "• Genes Tested: 24,408 HGNC genes (OLS/t-test + BH FDR).\n"
        "• FDR < 0.05 / 0.10: 0 genes (n = 6/group power limit).\n"
        "• Nominal p < 0.05: 1,364 DEGs (228 with |log2FC| >= 0.5).\n"
        "• Contingency Plan: Activated effect-size + GSEApy prerank reporting.",
        bg=CARD_ALT, accent=PV_GOLD, body_size=8.6, line_spacing=120,
    )
    add_table(
        ops, "SLIDE_6", "TABLE_6", 24, 264, 672, 112,
        ["Gene", "Role / Selection", "log2FC (Frac - Ctrl)", "t-stat", "Nominal p", "BH FDR"],
        [
            ["TIAM1", "Top nominal hit (#1)", "-0.772", "-7.040", "3.5e-5", "0.471"],
            ["PTGER4", "Top nominal hit (#2, bone remodeling)", "+1.218", "+6.969", "3.9e-5", "0.471"],
            ["SLC4A8", "Top nominal hit (#3)", "-0.390", "-6.553", "6.5e-5", "0.525"],
            ["CARM1", "A priori candidate (Panach et al., 2020)", "-0.265", "-2.952", "0.0145", "0.893"],
            ["LRP5", "A priori candidate (Wnt BMD co-receptor)", "-0.243", "-2.151", "0.0570", "0.895"],
        ],
        font_size=7.8,
    )
    ops.append({
        "op": "set-notes", "slide": "SLIDE_6",
        "text": "Slide 6 summarizes differential expression. At n = 6 per group, 0 genes pass BH FDR < 0.05, activating our contingency plan. Among 1,364 nominal hits, PTGER4 (+1.218 log2FC, p = 3.9e-5) and CARM1 (p = 0.0145, matching Panach et al. 2020) stand out.",
    })

    # =========================================================================
    # SLIDE 7: Multi-Omic Integration (fig4 inserted after batch)
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_7"})
    add_header_footer(ops, "SLIDE_7", "Multi-Omic Integration: GCST006979 BMD Genes in Osteoblasts", "6 · GWAS-DEG Integration", 7)
    add_card(ops, "SLIDE_7", 24, 64, 462, 188, None, None, bg=CARD_BG, accent=None)
    add_card(
        ops, "SLIDE_7", 496, 64, 200, 188,
        "Cross-Cohort Enrichment",
        "• Nominal p < 0.05: 64 shared genes / 1,364 DEGs (OR = 1.30, Fisher p = 0.0327).\n"
        "• p < 0.05 & |log2FC| >= 0.5: 18 shared genes / 228 DEGs (OR = 2.25, Fisher p = 0.00226).\n"
        "• Threshold-Free Test: GWAS |t-stat| median 0.826 vs. 0.744 (Mann–Whitney p = 0.0141).",
        bg=CARD_ALT, accent=TEAL_ACCENT, body_size=8.6, line_spacing=120,
    )
    add_table(
        ops, "SLIDE_7", "TABLE_7", 24, 260, 672, 114,
        ["Overlap Gene", "OB log2FC", "OB p-val", "Lead GWAS SNP", "Min GWAS p", "Bone / Osteoblast Biology"],
        [
            ["THRB", "+0.500", "0.00267", "rs11712061", "6.0e-13", "Thyroid hormone receptor regulating bone turnover"],
            ["TCIRG1", "-0.392", "0.00365", "rs36027301", "2.0e-12", "Osteopetrosis proton-pump subunit; remodeling"],
            ["FOXC1", "+0.632", "0.00814", "rs2745599", "2.0e-12", "Mesenchymal / osteoblast progenitor differentiation"],
            ["ADAMTSL1", "-1.440", "0.01015", "rs35264941", "6.0e-17", "Secreted extracellular matrix glycoprotein"],
            ["BMPR1B", "+0.382", "0.02344", "rs13136820", "3.0e-10", "BMP receptor driving ossification & mineralization"],
        ],
        font_size=7.8,
    )
    ops.append({
        "op": "set-notes", "slide": "SLIDE_7",
        "text": "Slide 7 shows our central integrative finding: BMD GWAS candidate genes are significantly enriched among fracture-altered osteoblast genes (OR = 1.30 at p < 0.05; OR = 2.25 at |log2FC| >= 0.5, p = 0.00226) and show higher absolute t-statistics overall (Mann-Whitney p = 0.0141).",
    })

    # =========================================================================
    # SLIDE 8: Pathway Enrichment — GSEApy Prerank & ORA (fig5 inserted after batch)
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_8"})
    add_header_footer(ops, "SLIDE_8", "Pathway Enrichment: GSEApy Prerank & Overlapping-Gene ORA", "7 · Pathway Enrichment", 8)
    add_card(ops, "SLIDE_8", 24, 62, 672, 206, None, None, bg=CARD_BG, accent=None)
    add_card(
        ops, "SLIDE_8", 24, 276, 328, 100,
        "Overlap ORA (64 Shared Genes) -> Skeletal Core",
        "• Endochondral Bone Morphogenesis: FOXC1, BMPR1B (p = 6.52e-4, OR = 64.3).\n"
        "• Bone Mineralization & Ossification: TENT5A, BMPR1B (p = 0.0066–0.0076).\n"
        "• Osteoblast Differentiation & Cell Growth: BMPR1B, SMAD3, BCL2.",
        bg=CARD_ALT, accent=TEAL_ACCENT, body_size=8.4, line_spacing=118,
    )
    add_card(
        ops, "SLIDE_8", 368, 276, 328, 100,
        "GSEApy Prerank (24,408 Genes, 472 FDR < 0.25)",
        "• Upregulated (NES > +2.15, FDR < 0.005): Propanoate & sterol metabolism, tRNA aminoacylation, ribonucleoprotein biogenesis, histone H2A acetylation.\n"
        "• Downregulated (NES < -2.22, FDR < 0.005): Mitotic spindle assembly checkpoint.",
        bg=CARD_BG, accent=PV_PURPLE, body_size=8.4, line_spacing=118,
    )
    ops.append({
        "op": "set-notes", "slide": "SLIDE_8",
        "text": "Slide 8 shows GSEApy enrichment. Overlap ORA of the 64 shared genes directly highlights Endochondral Bone Morphogenesis, Bone Mineralization, Ossification, and Osteoblast Differentiation, while full-rank GSEApy prerank captures metabolic, translational, and mitotic checkpoint shifts.",
    })

    # =========================================================================
    # SLIDE 9: Limitations & Lecture 13 Scope
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_9"})
    add_header_footer(ops, "SLIDE_9", "Limitations, Power Analysis & Lecture 13 Methodological Scope", "8 · Limitations & Rigor", 9)
    lim_cards = [
        ("1. Sample Size (n = 6/group) & Exploratory DEGs", "With 24,408 tests across 12 arrays, BH FDR yielded 0 single-gene hits. We prioritized threshold-free rank statistics (GSEApy prerank, Mann–Whitney |t-stat|) and pre-specified effect-size filters.", PV_PURPLE),
        ("2. Why No Supervised ML Classifier (Lecture 13)", "In Module 4 (p >> n), Elastic Net / Random Forest nested CV requires larger cohorts (n ~ 60–300), and survival analysis requires (T_i, delta_i). At n = 12, statistical testing + GSEA avoids CV overfitting.", PV_GOLD),
        ("3. Separate Cohorts & OA Control Baseline", "GCST006979 assays heel BMD in 426,824 UK Biobank adults, whereas GSE156508 profiles hip-replacement osteoblasts with osteoarthritis controls—shared remodeling signals may attenuate differences.", TEAL_ACCENT),
        ("4. Variant-to-Gene Mapping Uncertainty", "GWAS Catalog mapped_genes reflect genomic proximity rather than osteoblast 3D chromatin loops or eQTLs. Overlaps represent convergent candidate evidence rather than direct cis-eQTL causality.", RED_ACCENT),
    ]
    coords9 = [(24, 68), (368, 68), (24, 224), (368, 224)]
    for (lt, lb, lc), (lx, ly) in zip(lim_cards, coords9):
        add_card(ops, "SLIDE_9", lx, ly, 328, 144, lt, lb, bg=CARD_BG, accent=lc, body_size=9.0, line_spacing=122)
    ops.append({
        "op": "set-notes", "slide": "SLIDE_9",
        "text": "Slide 9 explains key limitations and connects to Lecture 13: at n = 12 with 24,408 genes, nested CV ML classifiers would suffer extreme split variance, so we properly relied on univariate linear testing and GSEApy prerank while avoiding causal cis-eQTL overclaims.",
    })

    # =========================================================================
    # SLIDE 10: Conclusions, Deliverables & Q&A
    # =========================================================================
    ops.append({"op": "add-slide", "layout": "BLANK", "id": "SLIDE_10"})
    add_header_footer(ops, "SLIDE_10", "Conclusions, Course Deliverables & References", "9 · Summary & Q&A", 10)
    add_card(
        ops, "SLIDE_10", 24, 66, 336, 240,
        "Scientific & Engineering Conclusions",
        "• Hypothesis Supported at Pathway Level: BMD GWAS genes (GCST006979) are significantly enriched among fracture osteoblast DEGs (OR = 2.25 at |log2FC| >= 0.5, p = 0.00226; Mann–Whitney p = 0.0141).\n"
        "• Prioritized Skeletal Candidates: THRB, TCIRG1, FOXC1, BMPR1B, ADAMTSL1, and CARM1 bridge genetic BMD risk and osteoblast expression.\n"
        "• Core Bone Pathways Confirmed: Endochondral Bone Morphogenesis, Bone Mineralization, Ossification, and Osteoblast Differentiation.\n"
        "• Reproducible Delivery: End-to-end Snakemake + Quarto standalone HTML.",
        bg=CARD_BG, accent=PV_PURPLE, body_size=8.8, line_spacing=120,
    )
    add_card(
        ops, "SLIDE_10", 376, 66, 320, 240,
        "Completed Deliverables & References",
        "• Automation & Scripts: workflow/Snakefile, config/config.yaml, scripts/01–03.\n"
        "• Quarto Standalone HTML: reports/week12_milestone.html & reports/final_report.html (+ .qmd sources & 5-column AI Audit Log).\n"
        "• References: Morris et al. (2019, Nat. Genet., GCST006979) · Panach et al. (2020, Sci. Rep., GSE156508) · Sabik et al. (2020, Cell Rep.) · Zhu et al. (2021, Bone Res.) · Subramanian et al. (2005, PNAS) · Benjamini & Hochberg (1995).",
        bg=CARD_ALT, accent=PV_GOLD, body_size=8.8, line_spacing=120,
    )
    ops.append({
        "op": "add-textbox", "slide": "SLIDE_10",
        "text": "Thank You!  Questions & Discussion  ·  ELEG 6380 Fall 2026  ·  Prairie View A&M University",
        "x": 24, "y": 318, "width": 672, "height": 52,
        "font_size": 12.5, "bold": True, "color": PV_GOLD, "background_color": PV_PURPLE,
        "font_family": FONT, "alignment": "center", "content_alignment": "MIDDLE",
    })
    ops.append({
        "op": "set-notes", "slide": "SLIDE_10",
        "text": "To conclude, integrating GCST006979 BMD GWAS loci with GSE156508 osteoblast expression demonstrates significant cross-cohort enrichment and prioritizes bone morphogenesis and mineralization pathways. Thank you, and I welcome your questions.",
    })

    out = Path("/Users/kthy/.gemini/antigravity/brain/28339733-d52d-4f21-9e02-960ba5e5e9c8/scratch/gslides_batch.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"Wrote {len(ops)} batch operations to {out}")


if __name__ == "__main__":
    main()
