"""Build an editable, PVAMU-branded PPTX presentation for the ELEG 6380 Oral Defense."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


# Prairie View A&M University & ELEG 6380 Official Palette
PV_PURPLE = RGBColor(0x3B, 0x17, 0x64)      # Deep PVAMU Purple
PV_PURPLE_MID = RGBColor(0x52, 0x23, 0x85)  # Accent Purple
PV_GOLD = RGBColor(0xF2, 0xA9, 0x00)        # Official PVAMU Gold
PV_GOLD_SOFT = RGBColor(0xFF, 0xF7, 0xE0)   # Soft Gold Callout Fill
BG_LIGHT = RGBColor(0xFA, 0xF9, 0xFC)       # Subtle Off-White Canvas
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
CARD_ALT = RGBColor(0xF3, 0xEF, 0xF9)       # Soft Lavender Card
BORDER_LAV = RGBColor(0xD8, 0xCF, 0xEA)
TEXT_DARK = RGBColor(0x1F, 0x1A, 0x29)
TEXT_MUTED = RGBColor(0x5A, 0x52, 0x68)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_ACCENT = RGBColor(0x1D, 0x70, 0x6A)
RED_ACCENT = RGBColor(0xB8, 0x29, 0x2F)

FONT_FAMILY = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header_footer(slide, title: str, section_tag: str, slide_num: int, total_slides: int) -> None:
    set_slide_bg(slide, BG_LIGHT)

    # Top thin purple bar
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.10))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = PV_PURPLE
    top_bar.line.fill.background()

    # Section tag pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(0.20), Inches(2.55), Inches(0.28))
    pill.fill.solid()
    pill.fill.fore_color.rgb = CARD_ALT
    pill.line.color.rgb = BORDER_LAV
    pill.line.width = Pt(0.75)
    tf_p = pill.text_frame
    tf_p.margin_left = Inches(0.08)
    tf_p.margin_right = Inches(0.08)
    tf_p.margin_top = Inches(0.02)
    tf_p.margin_bottom = Inches(0.02)
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf_p.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = section_tag.upper()
    r.font.name = FONT_FAMILY
    r.font.size = Pt(9.5)
    r.font.bold = True
    r.font.color.rgb = PV_PURPLE_MID

    # Slide title
    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.50), Inches(12.4), Inches(0.48))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    p_t = tf.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title
    r_t.font.name = FONT_FAMILY
    r_t.font.size = Pt(23)
    r_t.font.bold = True
    r_t.font.color.rgb = PV_PURPLE

    # Gold accent rule
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(1.00), Inches(12.43), Inches(0.035))
    rule.fill.solid()
    rule.fill.fore_color.rgb = PV_GOLD
    rule.line.fill.background()

    # Footer divider + text
    f_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.06), Inches(12.43), Inches(0.012))
    f_line.fill.solid()
    f_line.fill.fore_color.rgb = BORDER_LAV
    f_line.line.fill.background()

    fb_left = slide.shapes.add_textbox(Inches(0.45), Inches(7.10), Inches(10.0), Inches(0.30))
    tf_fl = fb_left.text_frame
    tf_fl.margin_left = tf_fl.margin_top = 0
    pf = tf_fl.paragraphs[0]
    rf = pf.add_run()
    rf.text = "ELEG 6380 · Intro to Bioinformatics · Fall 2026  |  Prairie View A&M University  |  Kathy Nguyen"
    rf.font.name = FONT_FAMILY
    rf.font.size = Pt(9.5)
    rf.font.color.rgb = TEXT_MUTED

    fb_right = slide.shapes.add_textbox(Inches(11.6), Inches(7.10), Inches(1.28), Inches(0.30))
    tf_fr = fb_right.text_frame
    tf_fr.margin_right = tf_fr.margin_top = 0
    pfr = tf_fr.paragraphs[0]
    pfr.alignment = PP_ALIGN.RIGHT
    rfr = pfr.add_run()
    rfr.text = f"{slide_num} / {total_slides}"
    rfr.font.name = FONT_FAMILY
    rfr.font.size = Pt(9.5)
    rfr.font.bold = True
    rfr.font.color.rgb = PV_PURPLE


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str | None = None,
    fill_color: RGBColor = CARD_BG,
    border_color: RGBColor = BORDER_LAV,
    accent_top: RGBColor | None = None,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.0)

    if accent_top is not None:
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left + 0.08), Inches(top + 0.02), Inches(width - 0.16), Inches(0.055)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_top
        bar.line.fill.background()

    if title:
        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.36), Inches(0.36))
        tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.name = FONT_FAMILY
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = PV_PURPLE
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_size: float = 12.0,
    space_after: float = 6.0,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if lead:
            r1 = p.add_run()
            r1.text = f"• {lead}: " if body else f"• {lead}"
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = TEXT_DARK
        if body:
            r2 = p.add_run()
            r2.text = body if lead else f"• {body}"
            r2.font.name = FONT_FAMILY
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = TEXT_DARK


def add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float, center_h: bool = True) -> None:
    with Image.open(img_path) as im:
        px_w, px_h = im.size
    ratio = px_w / px_h
    w = max_w
    h = w / ratio
    if h > max_h:
        h = max_h
        w = h * ratio
    x = left + (max_w - w) / 2.0 if center_h else left
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(top), width=Inches(w), height=Inches(h))


def style_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_size: float = 10.5,
) -> None:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = PV_PURPLE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.04)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_FAMILY
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Data rows
    for r_idx, row_vals in enumerate(rows, start=1):
        bg = CARD_BG if r_idx % 2 == 1 else CARD_ALT
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_FAMILY
            r.font.size = Pt(font_size)
            r.font.bold = c_idx == 0
            r.font.color.rgb = TEXT_DARK


def set_notes(slide, notes_text: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes_text


def build_presentation(out_path: Path, fig_dir: Path) -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    total = 10

    # =========================================================================
    # SLIDE 1: Official PVAMU Title Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, PV_PURPLE)

    # Gold top/side accents
    s1_gold = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.14))
    s1_gold.fill.solid()
    s1_gold.fill.fore_color.rgb = PV_GOLD
    s1_gold.line.fill.background()

    side_panel = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.14), Inches(0.28), Inches(7.36))
    side_panel.fill.solid()
    side_panel.fill.fore_color.rgb = PV_PURPLE_MID
    side_panel.line.fill.background()

    # Course badge pill
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(0.90), Inches(6.6), Inches(0.42))
    badge.fill.solid()
    badge.fill.fore_color.rgb = PV_GOLD
    badge.line.fill.background()
    tf_b = badge.text_frame
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    pb = tf_b.paragraphs[0]
    rb = pb.add_run()
    rb.text = "ELEG 6380 · INTRO TO BIOINFORMATICS · FALL 2026 · ORAL DEFENSE"
    rb.font.name = FONT_FAMILY
    rb.font.size = Pt(11.5)
    rb.font.bold = True
    rb.font.color.rgb = PV_PURPLE

    # Title
    t_box = s1.shapes.add_textbox(Inches(0.85), Inches(1.65), Inches(11.6), Inches(1.9))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.line_spacing = 1.12
    rt = pt.add_run()
    rt.text = "Integrating Genetic Variants and Osteoblast\nGene Expression to Investigate Bone Fragility"
    rt.font.name = FONT_FAMILY
    rt.font.size = Pt(38)
    rt.font.bold = True
    rt.font.color.rgb = WHITE

    # Subtitle
    sub_box = s1.shapes.add_textbox(Inches(0.85), Inches(3.65), Inches(11.2), Inches(0.80))
    tf_s = sub_box.text_frame
    tf_s.word_wrap = True
    ps = tf_s.paragraphs[0]
    rs = ps.add_run()
    rs.text = "A Reproducible Snakemake & Quarto Pipeline Linking BMD GWAS Loci (GCST006979) to Primary Human Osteoblast Transcriptomes (GSE156508)"
    rs.font.name = FONT_FAMILY
    rs.font.size = Pt(16.5)
    rs.font.color.rgb = RGBColor(0xE8, 0xDF, 0xF5)

    # Gold divider
    div1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(4.58), Inches(4.2), Inches(0.05))
    div1.fill.solid()
    div1.fill.fore_color.rgb = PV_GOLD
    div1.line.fill.background()

    # Author & Institution block
    auth_box = s1.shapes.add_textbox(Inches(0.85), Inches(4.80), Inches(11.5), Inches(0.85))
    tf_a = auth_box.text_frame
    tf_a.word_wrap = True
    pa1 = tf_a.paragraphs[0]
    ra1 = pa1.add_run()
    ra1.text = "Kathy Nguyen  |  Prairie View A&M University"
    ra1.font.name = FONT_FAMILY
    ra1.font.size = Pt(17)
    ra1.font.bold = True
    ra1.font.color.rgb = WHITE
    pa2 = tf_a.add_paragraph()
    ra2 = pa2.add_run()
    ra2.text = "Department of Electrical & Computer Engineering · Instructor: Seungchan Kim, Ph.D. · December 2026"
    ra2.font.name = FONT_FAMILY
    ra2.font.size = Pt(13)
    ra2.font.color.rgb = PV_GOLD

    # 4 Bottom KPI Pills
    kpis = [
        ("GEO GSE156508", "6 Fracture vs. 6 Control\n24,408 Mapped Genes"),
        ("GWAS GCST006979", "Heel BMD (N = 426,824)\n1,103 Loci · 1,146 Genes"),
        ("Cross-Cohort Overlap", "64 Shared Genes (p < 0.05)\nOR = 2.25 at |log2FC| >= 0.5"),
        ("Reproducibility", "Snakemake 5-Rule DAG\nQuarto Standalone HTML"),
    ]
    for i, (k_title, k_sub) in enumerate(kpis):
        kx = 0.85 + i * 2.98
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(kx), Inches(5.85), Inches(2.78), Inches(1.10))
        card.adjustments[0] = 0.08
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(0x4B, 0x22, 0x7A)
        card.line.color.rgb = PV_GOLD
        card.line.width = Pt(1.0)
        tf_k = card.text_frame
        tf_k.word_wrap = True
        tf_k.margin_left = Inches(0.14)
        tf_k.margin_top = Inches(0.10)
        pk1 = tf_k.paragraphs[0]
        rk1 = pk1.add_run()
        rk1.text = k_title
        rk1.font.name = FONT_FAMILY
        rk1.font.size = Pt(12.5)
        rk1.font.bold = True
        rk1.font.color.rgb = PV_GOLD
        pk2 = tf_k.add_paragraph()
        pk2.space_before = Pt(3)
        rk2 = pk2.add_run()
        rk2.text = k_sub
        rk2.font.name = FONT_FAMILY
        rk2.font.size = Pt(10.5)
        rk2.font.color.rgb = WHITE

    set_notes(
        s1,
        "Good morning/afternoon Dr. Kim and classmates. Today I am presenting my ELEG 6380 Fall 2026 final project: "
        "'Integrating Genetic Variants and Osteoblast Gene Expression to Investigate Bone Fragility.' "
        "My workflow connects large-scale bone mineral density GWAS loci from GCST006979 with primary human osteoblast "
        "transcriptomes from GEO GSE156508 inside a reproducible Snakemake and Quarto pipeline."
    )

    # =========================================================================
    # SLIDE 2: Biological Motivation & Falsifiable Hypothesis
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Biological Motivation, Hypothesis & Candidate Genes", "1 · Motivation & Hypothesis", 2, total)

    add_card(s2, 0.45, 1.22, 6.05, 4.45, "Clinical Context & Mechanistic Gap", CARD_BG, BORDER_LAV, PV_PURPLE)
    add_bullets(
        s2, 0.65, 1.72, 5.65, 3.80,
        [
            ("Osteoporotic Bone Fragility", "Weakened skeletal microarchitecture and low bone mineral density (BMD) drive high-morbidity fractures."),
            ("Role of Osteoblasts", "Osteoblasts synthesize and mineralize new bone matrix; impaired osteoblast function reduces bone strength."),
            ("GWAS-to-Function Gap", "GWAS has identified >1,000 BMD-associated loci (Zhu et al., 2021), yet statistical SNP hits rarely prove which genes are transcriptionally altered in human bone-forming cells."),
            ("Integrative Rationale", "Comparing genetic BMD risk loci against fracture osteoblast transcriptomes prioritizes high-confidence candidate mechanisms (Sabik et al., 2020; Panach et al., 2020)."),
        ],
        font_size=13.0,
        space_after=10.0,
    )

    add_card(s2, 6.75, 1.22, 6.13, 4.45, "Falsifiable Hypothesis & Named Candidates", CARD_ALT, BORDER_LAV, PV_GOLD)
    add_bullets(
        s2, 6.95, 1.72, 5.73, 3.80,
        [
            ("Primary Hypothesis", "Genes mapped to genome-wide significant BMD variants in GCST006979 will significantly overlap with genes altered in osteoporotic fracture osteoblasts (GSE156508), enriched in bone formation, mineralization, and remodeling pathways."),
            ("Null Hypothesis (H0)", "BMD GWAS candidate genes show no greater overlap or test-statistic magnitude in fracture osteoblasts than non-GWAS background genes."),
            ("A Priori Candidate Genes", "RUNX2 (osteoblast master TF), LRP5 (Wnt BMD co-receptor), CARM1 & DNMT3A (Panach et al., 2020), TNFRSF11B (OPG), and SOST (sclerostin)."),
        ],
        font_size=13.0,
        space_after=10.0,
    )

    add_card(s2, 0.45, 5.85, 12.43, 1.00, None, PV_GOLD_SOFT, PV_GOLD)
    add_bullets(
        s2, 0.65, 5.98, 12.05, 0.78,
        [
            ("Peer-Reviewed Foundation", "Panach et al. (2020, Sci. Rep.) [GSE156508] · Morris et al. (2019, Nat. Genet.) [GCST006979] · Sabik et al. (2020, Cell Rep.) · Zhu et al. (2021, Bone Res.)."),
        ],
        font_size=12.0,
        space_after=2.0,
    )

    set_notes(
        s2,
        "Slide 2 frames the biological question. Osteoporotic fractures occur when bone formation by osteoblasts fails to keep pace with resorption. "
        "While GWAS studies have mapped over a thousand BMD loci, connecting those variants to genes actively dysregulated inside human osteoblasts remains difficult. "
        "Addressing midterm feedback, we explicitly state our falsifiable hypothesis and name specific candidate genes upfront—including RUNX2, LRP5, CARM1, TNFRSF11B, and SOST."
    )

    # =========================================================================
    # SLIDE 3: Verified Public Datasets & Assay Check
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "Verified Public Datasets & Programmatic QC Checks", "2 · Dataset Verification", 3, total)

    headers3 = ["Verification Metric", "GSE156508 (Expression Module)", "GCST006979 (GWAS Module)"]
    rows3 = [
        ["Repository & Accession", "NCBI GEO: GSE156508 (Panach et al., 2020)", "NHGRI-EBI GWAS Catalog: GCST006979 (PMID: 30598549)"],
        ["Platform / Trait", "GPL16686: Affymetrix HuGene 2.0 ST Array", "Heel bone mineral density (Morris et al., 2019)"],
        ["Sample Size & Groups", "6 Control (GSM4732740–45) vs. 6 Fracture (GSM4732746–51)", "426,824 British ancestry individuals (UK Biobank)"],
        ["Feature / Variant Scale", "48,226 probes -> 27,637 unique -> 24,408 HGNC genes", "1,103 genome-wide sig. loci (p < 5e-8) -> 1,146 genes"],
        ["Integrity & Universe", "0 missing values; continuous log2 (0.42–13.26, med 3.00)", "907 GWAS candidate genes present in GSE156508 universe"],
    ]
    style_table(s3, 0.45, 1.22, 12.43, 3.35, headers3, rows3, col_widths=[2.63, 4.90, 4.90], font_size=11.5)

    add_card(s3, 0.45, 4.78, 6.08, 2.10, "Assay Verification Fix (Midterm Feedback)", CARD_BG, BORDER_LAV, PV_PURPLE)
    add_bullets(
        s3, 0.65, 5.24, 5.68, 1.55,
        [
            ("Continuous Microarray Intensities", "GEO matrix header verified GPL16686 TAC global-scaled log2 intensities—not raw integer RNA-seq counts."),
            ("Correct Statistical Test", "Replaced PyDESeq2 with gene-wise OLS linear model / Student's t-test (+ Welch check) and Benjamini–Hochberg FDR."),
        ],
        font_size=11.5,
        space_after=6.0,
    )

    add_card(s3, 6.80, 4.78, 6.08, 2.10, "Programmatic Verification Script", CARD_ALT, BORDER_LAV, PV_GOLD)
    add_bullets(
        s3, 7.00, 5.24, 5.68, 1.55,
        [
            ("Automated Assertions", "scripts/01_acquire_and_verify.py validates n = 6 vs. 6 groups, GPL16686 ID, zero NaNs, and log2 scale."),
            ("Probe Annotation Resolution", "Mapped Affymetrix transcript clusters via mygene.info (reporter.HuGene-2_1 + GPL16686 GB_ACC fallback) to 24,408 unique genes."),
        ],
        font_size=11.5,
        space_after=6.0,
    )

    set_notes(
        s3,
        "Slide 3 summarizes our programmatic dataset verification in scripts/01_acquire_and_verify.py. "
        "Two important technical details emerged when inspecting the actual GEO files: first, GSE156508 uses GPL16686 (Affymetrix HuGene 2.0 ST) "
        "with TAC-normalized log2 intensities ranging from 0.42 to 13.26 and zero missing values—confirming we must use a continuous-expression linear model / t-test "
        "rather than PyDESeq2. Second, GCST006979 provides 1,103 genome-wide significant heel BMD loci mapping to 1,146 candidate genes, 907 of which are assayed in GSE156508."
    )

    # =========================================================================
    # SLIDE 4: Reproducible Snakemake Pipeline Architecture (Editable Native DAG)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "End-to-End Reproducible Snakemake Pipeline Architecture", "3 · Pipeline & Automation", 4, total)

    # Editable native flowchart boxes
    dag_nodes = [
        ("1. Config & Inputs", "config/config.yaml\nGSE156508 (GEO)\nGCST006979 (GWAS)", PV_PURPLE_MID),
        ("2. Acquire & Verify", "01_acquire_and_verify.py\nProbe->Gene (24,408)\nSample & Scale Checks", PV_PURPLE),
        ("3. QC & DEG", "02_qc_and_deg.py\nPCA, Clustering, OLS/t\nBH FDR & .rnk Export", PV_PURPLE),
        ("4. Integrate & GSEA", "03_gwas_integration\nFisher, Mann-Whitney\nGSEApy Prerank + ORA", TEAL_ACCENT),
        ("5. Quarto Reports", "week12_milestone.qmd\nfinal_report.qmd\n--embed-resources HTML", PV_PURPLE),
    ]
    box_w = 2.22
    gap_w = 0.33
    start_x = 0.45
    top_y = 1.45
    box_h = 2.25

    for idx, (n_title, n_body, n_col) in enumerate(dag_nodes):
        bx = start_x + idx * (box_w + gap_w)
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bx), Inches(top_y), Inches(box_w), Inches(box_h))
        card.adjustments[0] = 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = n_col
        card.line.width = Pt(1.75)

        hdr = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(top_y), Inches(box_w), Inches(0.48))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = n_col
        hdr.line.fill.background()
        tf_h = hdr.text_frame
        tf_h.vertical_anchor = MSO_ANCHOR.MIDDLE
        ph = tf_h.paragraphs[0]
        ph.alignment = PP_ALIGN.CENTER
        rh = ph.add_run()
        rh.text = n_title
        rh.font.name = FONT_FAMILY
        rh.font.size = Pt(11.5)
        rh.font.bold = True
        rh.font.color.rgb = WHITE

        tb_b = s4.shapes.add_textbox(Inches(bx + 0.10), Inches(top_y + 0.58), Inches(box_w - 0.20), Inches(box_h - 0.66))
        tf_nb = tb_b.text_frame
        tf_nb.word_wrap = True
        pnb = tf_nb.paragraphs[0]
        pnb.alignment = PP_ALIGN.CENTER
        pnb.line_spacing = 1.25
        rnb = pnb.add_run()
        rnb.text = n_body
        rnb.font.name = FONT_FAMILY
        rnb.font.size = Pt(11.0)
        rnb.font.color.rgb = TEXT_DARK

        if idx < len(dag_nodes) - 1:
            arr = s4.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(bx + box_w + 0.04),
                Inches(top_y + box_h / 2 - 0.16),
                Inches(gap_w - 0.08),
                Inches(0.32),
            )
            arr.fill.solid()
            arr.fill.fore_color.rgb = PV_GOLD
            arr.line.fill.background()

    # Bottom 3 engineering cards
    eng_cards = [
        ("FAIR & Push-Button Execution", "snakemake --snakefile workflow/Snakefile --cores 1\nReproduces downloads, tables, 300-DPI figures, and HTML reports deterministically; dry-run confirms full DAG up-to-date."),
        ("Parameterized Configuration", "All GEO/GWAS accessions, GSM sample lists, p-value/FDR cutoffs, GSEApy gene-set libraries, and random seeds live in config/config.yaml."),
        ("Self-Contained Quarto Reporting", "Both Week 12 Milestone and Week 15 Final reports embed Mermaid diagrams, figures, and the mandatory 5-column AI Audit Log."),
    ]
    for i, (ec_t, ec_b) in enumerate(eng_cards):
        ex = 0.45 + i * 4.21
        add_card(s4, ex, 4.10, 4.01, 2.72, ec_t, CARD_ALT if i == 1 else CARD_BG, BORDER_LAV, PV_GOLD if i == 1 else PV_PURPLE)
        tb_e = s4.shapes.add_textbox(Inches(ex + 0.18), Inches(4.62), Inches(3.65), Inches(2.05))
        tf_e = tb_e.text_frame
        tf_e.word_wrap = True
        pe = tf_e.paragraphs[0]
        pe.line_spacing = 1.22
        re = pe.add_run()
        re.text = ec_b
        re.font.name = FONT_FAMILY
        re.font.size = Pt(12.0)
        re.font.color.rgb = TEXT_DARK

    set_notes(
        s4,
        "Slide 4 shows the end-to-end Snakemake DAG uniting all five computational stages. "
        "Every threshold, accession, and random seed is centralized in config/config.yaml, and running Snakemake regenerates all 13 CSV tables, "
        "5 high-resolution figures, and both standalone Quarto HTML reports."
    )

    # =========================================================================
    # SLIDE 5: Module 1 — QC, PCA & Sample Clustering
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "Module 1: Quality Control, PCA & Sample Clustering (GSE156508)", "4 · Expression QC", 5, total)

    add_card(s5, 0.45, 1.18, 7.55, 3.25, None, CARD_BG, BORDER_LAV)
    add_picture_fit(s5, fig_dir / "fig1_qc_distributions_pca.png", 0.55, 1.26, 7.35, 3.08)

    add_card(s5, 0.45, 4.58, 7.55, 2.30, "Quality Control & Exploratory Findings", CARD_ALT, BORDER_LAV, PV_PURPLE)
    add_bullets(
        s5, 0.65, 5.04, 7.15, 1.75,
        [
            ("Consistent Normalization", "All 12 arrays show tight medians (3.84–3.92) and IQRs (2.74–3.02) with 0 missing values—all samples retained."),
            ("High Global Concordance", "Pairwise sample Pearson correlations span r = 0.961–0.985 across primary human osteoblast cultures."),
            ("PCA Structure", "PC1 (19.0%) and PC2 (13.6%) reflect inter-donor biological variance with partial fracture separation, motivating gene-level linear modeling + GSEA."),
        ],
        font_size=11.5,
        space_after=5.0,
    )

    add_card(s5, 8.18, 1.18, 4.70, 5.70, None, CARD_BG, BORDER_LAV)
    add_picture_fit(s5, fig_dir / "fig2_sample_clustering_heatmap.png", 8.28, 1.48, 4.50, 5.15)

    set_notes(
        s5,
        "Slide 5 presents Module 1 quality control for GSE156508. In Panel A on the top left, sample log2 distributions are virtually identical across all 12 arrays, "
        "confirming clean normalization and no gross outliers. On the right, hierarchical clustering shows high transcriptome-wide correlation (r = 0.961 to 0.985), "
        "while PCA shows donor heterogeneity alongside partial separation, which we expect in primary human surgical osteoblasts."
    )

    # =========================================================================
    # SLIDE 6: Module 1 — Differential Expression & Contingency Activation
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "Module 1: Continuous-Expression DEGs & Contingency Activation", "5 · Differential Expression", 6, total)

    add_card(s6, 0.45, 1.18, 8.45, 3.56, None, CARD_BG, BORDER_LAV)
    add_picture_fit(s6, fig_dir / "fig3_volcano_and_top_deg_heatmap.png", 0.52, 1.24, 8.31, 3.44)

    add_card(s6, 9.08, 1.18, 3.80, 3.56, "DEG Summary & Contingency", CARD_ALT, BORDER_LAV, PV_GOLD)
    add_bullets(
        s6, 9.24, 1.66, 3.48, 2.98,
        [
            ("Genes Tested", "24,408 unique HGNC genes (OLS/t-test + BH FDR)."),
            ("FDR < 0.05 / 0.10", "0 genes (reflects n = 6/group power limit)."),
            ("Nominal p < 0.05", "1,364 DEGs (228 with |log2FC| >= 0.5)."),
            ("Contingency Plan", "Activated pre-planned effect-size + GSEApy prerank reporting, flagging single genes as exploratory."),
        ],
        font_size=11.5,
        space_after=7.0,
    )

    headers6 = ["Gene", "Role / Selection", "log2FC (Frac - Ctrl)", "t-stat", "Nominal p", "BH FDR"]
    rows6 = [
        ["TIAM1", "Top nominal hit (#1)", "-0.772", "-7.040", "3.5e-5", "0.471"],
        ["PTGER4", "Top nominal hit (#2, bone remodeling)", "+1.218", "+6.969", "3.9e-5", "0.471"],
        ["SLC4A8", "Top nominal hit (#3)", "-0.390", "-6.553", "6.5e-5", "0.525"],
        ["CARM1", "A priori candidate (Panach et al., 2020)", "-0.265", "-2.952", "0.0145", "0.893"],
        ["LRP5", "A priori candidate (Wnt BMD co-receptor)", "-0.243", "-2.151", "0.0570", "0.895"],
    ]
    style_table(s6, 0.45, 4.90, 12.43, 2.00, headers6, rows6, col_widths=[1.45, 3.98, 1.95, 1.65, 1.70, 1.70], font_size=10.5)

    set_notes(
        s6,
        "Slide 6 shows differential expression between fracture and control osteoblasts. Zero individual genes passed BH FDR < 0.05 at n = 6 per group—precisely the "
        "power challenge we anticipated in our midterm contingency plan. However, 1,364 genes reached nominal p < 0.05, led by TIAM1 and PTGER4 (+1.218 log2FC, a prostaglandin "
        "receptor key to bone remodeling). Importantly, CARM1—one of the key genes highlighted by Panach et al. 2020—was nominally downregulated (p = 0.0145), and LRP5 was borderline (p = 0.057)."
    )

    # =========================================================================
    # SLIDE 7: Module 2 Integration — BMD GWAS Genes in Osteoblasts
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "Multi-Omic Integration: GCST006979 BMD Genes in Osteoblasts", "6 · GWAS-DEG Integration", 7, total)

    add_card(s7, 0.45, 1.18, 8.55, 3.45, None, CARD_BG, BORDER_LAV)
    add_picture_fit(s7, fig_dir / "fig4_gwas_summary_and_overlap.png", 0.52, 1.24, 8.41, 3.33)

    add_card(s7, 9.18, 1.18, 3.70, 3.45, "Cross-Cohort Enrichment", CARD_ALT, BORDER_LAV, TEAL_ACCENT)
    add_bullets(
        s7, 9.34, 1.66, 3.38, 2.88,
        [
            ("Nominal p < 0.05", "64 shared genes out of 1,364 DEGs (OR = 1.30, Fisher p = 0.0327)."),
            ("p < 0.05 & |log2FC| >= 0.5", "18 shared genes out of 228 DEGs (OR = 2.25, Fisher p = 0.00226)."),
            ("Threshold-Free Test", "GWAS genes have higher |t-stat| than non-GWAS genes (median 0.826 vs. 0.744, Mann–Whitney p = 0.0141)."),
        ],
        font_size=11.5,
        space_after=8.0,
    )

    headers7 = ["Overlapping Gene", "OB log2FC", "OB p-value", "Lead GWAS SNP", "Min GWAS p", "Bone / Osteoblast Biology"]
    rows7 = [
        ["THRB", "+0.500", "0.00267", "rs11712061", "6.0e-13", "Thyroid hormone receptor regulating bone turnover"],
        ["TCIRG1", "-0.392", "0.00365", "rs36027301", "2.0e-12", "Osteopetrosis proton-pump subunit; remodeling"],
        ["FOXC1", "+0.632", "0.00814", "rs2745599", "2.0e-12", "Mesenchymal / osteoblast progenitor differentiation"],
        ["ADAMTSL1", "-1.440", "0.01015", "rs35264941", "6.0e-17", "Secreted extracellular matrix glycoprotein"],
        ["BMPR1B", "+0.382", "0.02344", "rs13136820", "3.0e-10", "BMP receptor driving ossification & mineralization"],
    ]
    style_table(s7, 0.45, 4.80, 12.43, 2.08, headers7, rows7, col_widths=[1.75, 1.35, 1.40, 1.65, 1.45, 4.83], font_size=10.5)

    set_notes(
        s7,
        "Slide 7 delivers our central integrative result. When we intersect the 907 GCST006979 BMD GWAS candidate genes against osteoblast differential expression, "
        "we find statistically significant enrichment: 64 overlapping genes at nominal p < 0.05 (OR = 1.30, p = 0.0327), and a more than twofold enrichment (OR = 2.25, p = 0.00226) "
        "when requiring |log2FC| >= 0.5. Crucially, even without any p-value threshold, GWAS candidate genes exhibit higher absolute t-statistics overall (Mann–Whitney p = 0.0141). "
        "Top shared genes include THRB, TCIRG1, FOXC1, ADAMTSL1, and BMPR1B."
    )

    # =========================================================================
    # SLIDE 8: Pathway Enrichment — GSEApy Prerank & Overlap ORA
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "Pathway Enrichment: GSEApy Prerank & Overlapping-Gene ORA", "7 · Pathway Enrichment", 8, total)

    add_card(s8, 0.45, 1.16, 12.43, 3.82, None, CARD_BG, BORDER_LAV)
    add_picture_fit(s8, fig_dir / "fig5_gseapy_enrichment.png", 0.55, 1.22, 12.23, 3.70)

    add_card(s8, 0.45, 5.12, 6.08, 1.80, "Overlap ORA (64 Shared Genes) -> Skeletal Core", CARD_ALT, BORDER_LAV, TEAL_ACCENT)
    add_bullets(
        s8, 0.62, 5.54, 5.74, 1.32,
        [
            ("Endochondral Bone Morphogenesis", "FOXC1, BMPR1B (p = 6.52e-4, OR = 64.3)."),
            ("Bone Mineralization & Ossification", "TENT5A, BMPR1B (p = 0.0066–0.0076, OR = 16.5–17.8)."),
            ("Osteoblast Differentiation & Cell Growth", "TENT5A, BMPR1B; SMAD3, BCL2, ARHGEF11 (p = 0.0060–0.0087)."),
        ],
        font_size=11.0,
        space_after=4.0,
    )

    add_card(s8, 6.80, 5.12, 6.08, 1.80, "GSEApy Prerank (All 24,408 Genes, 472 FDR < 0.25)", CARD_BG, BORDER_LAV, PV_PURPLE)
    add_bullets(
        s8, 6.97, 5.54, 5.74, 1.32,
        [
            ("Upregulated (NES > +2.15, FDR < 0.005)", "Propanoate & sterol metabolism, tRNA aminoacylation, ribonucleoprotein biogenesis, histone H2A acetylation."),
            ("Downregulated (NES < -2.22, FDR < 0.005)", "Mitotic spindle assembly checkpoint & metaphase/anaphase transition."),
        ],
        font_size=11.0,
        space_after=4.0,
    )

    set_notes(
        s8,
        "Slide 8 shows both arms of our GSEApy pathway analysis. On the right panel (ORA of the 64 overlapping GWAS and osteoblast genes), "
        "the top enriched biological processes directly confirm our hypothesis: Endochondral Bone Morphogenesis (FOXC1, BMPR1B), "
        "Positive Regulation of Bone Mineralization, Ossification, and Osteoblast Differentiation. On the left panel, threshold-free GSEApy prerank across all 24,408 genes "
        "identifies broad metabolic, translational, chromatin-acetylation, and mitotic checkpoint shifts in fracture osteoblasts."
    )

    # =========================================================================
    # SLIDE 9: Feasibility, Limitations & Lecture 13 Methodological Rigor
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "Limitations, Power Analysis & Lecture 13 Methodological Scope", "8 · Limitations & Rigor", 9, total)

    lim_cards = [
        (
            "1. Sample Size (n = 6/group) & Exploratory DEGs",
            "With 24,408 tests across 12 samples, BH FDR yielded 0 single-gene hits. Rather than overclaiming individual probes, we relied on threshold-free rank statistics (GSEApy prerank, Mann–Whitney |t-stat|) and pre-specified effect-size filters.",
            PV_PURPLE,
        ),
        (
            "2. Why No Supervised ML Classifier (Lecture 13)",
            "In Module 4 (p >> n), Elastic Net / Random Forest nested CV requires larger cohorts (n ~ 60–300) and survival analysis requires time-to-event data (T_i, delta_i). At n = 12, statistical testing + GSEA avoids high-variance CV overfitting.",
            PV_GOLD,
        ),
        (
            "3. Separate Cohorts & OA Control Baseline",
            "GCST006979 assays heel BMD in 426,824 UK Biobank adults, while GSE156508 profiles femoral-head osteoblasts from hip replacement patients where controls have osteoarthritis—so shared joint-remodeling signals may attenuate differences.",
            TEAL_ACCENT,
        ),
        (
            "4. Variant-to-Gene Mapping Uncertainty",
            "GWAS Catalog mapped_genes reflect genomic proximity rather than functional 3D chromatin loops or osteoblast eQTLs. Overlapping genes represent convergent candidate mechanisms, not proven direct cis-eQTL causality.",
            RED_ACCENT,
        ),
    ]
    coords9 = [(0.45, 1.25), (6.80, 1.25), (0.45, 4.15), (6.80, 4.15)]
    for (lt, lb, lcol), (lx, ly) in zip(lim_cards, coords9):
        add_card(s9, lx, ly, 6.08, 2.68, lt, CARD_BG, BORDER_LAV, lcol)
        tb = s9.shapes.add_textbox(Inches(lx + 0.20), Inches(ly + 0.62), Inches(5.68), Inches(1.92))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.line_spacing = 1.24
        r = p.add_run()
        r.text = lb
        r.font.name = FONT_FAMILY
        r.font.size = Pt(13.0)
        r.font.color.rgb = TEXT_DARK

    set_notes(
        s9,
        "Slide 9 addresses key limitations and connects directly to Lecture 13 on high-dimensional ML rigor. "
        "Because n = 12 with 24,408 features is far below the sample size needed for zero-leakage nested CV classification, and GSE156508 has no censored survival follow-up, "
        "we intentionally avoided underpowered ML classifiers and used univariate linear models paired with threshold-free GSEApy prerank and Mann–Whitney enrichment. "
        "We also interpret GWAS-DEG overlaps strictly as convergent candidate evidence given separate cohorts and proximity-based SNP mapping."
    )

    # =========================================================================
    # SLIDE 10: Conclusions, Course Deliverables & Q&A
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "Conclusions, Course Deliverables & References", "9 · Summary & Q&A", 10, total)

    add_card(s10, 0.45, 1.22, 6.25, 4.45, "Scientific & Engineering Conclusions", CARD_BG, BORDER_LAV, PV_PURPLE)
    add_bullets(
        s10, 0.65, 1.72, 5.85, 3.85,
        [
            ("Hypothesis Supported at Pathway/Gene-Set Level", "BMD GWAS genes (GCST006979) are significantly enriched among fracture-altered osteoblast genes (OR = 2.25 at |log2FC| >= 0.5, p = 0.00226; Mann–Whitney p = 0.0141)."),
            ("Prioritized Skeletal Candidates", "THRB, TCIRG1, FOXC1, BMPR1B, ADAMTSL1, and CARM1 bridge genetic BMD susceptibility and osteoblast activity."),
            ("Core Bone Pathways Confirmed", "Overlapping genes enrich Endochondral Bone Morphogenesis, Bone Mineralization, Ossification, and Osteoblast Differentiation."),
            ("Fully Reproducible Delivery", "End-to-end Snakemake DAG + standalone Quarto HTML reports with 5-column AI Audit Log."),
        ],
        font_size=12.5,
        space_after=8.0,
    )

    add_card(s10, 6.95, 1.22, 5.93, 4.45, "Completed Deliverables & References", CARD_ALT, BORDER_LAV, PV_GOLD)
    add_bullets(
        s10, 7.15, 1.72, 5.53, 3.85,
        [
            ("Scripts & Automation", "workflow/Snakefile, config/config.yaml, scripts/01–03 (verified runnable)."),
            ("Reports (Quarto --embed-resources)", "reports/week12_milestone.html & reports/final_report.html (+ .qmd sources & 5-column AI Audit Log)."),
            ("Key References", "Morris et al. (2019, Nat. Genet., GCST006979) · Panach et al. (2020, Sci. Rep., GSE156508) · Sabik et al. (2020, Cell Rep.) · Zhu et al. (2021, Bone Res.) · Subramanian et al. (2005, PNAS) · Benjamini & Hochberg (1995)."),
        ],
        font_size=12.0,
        space_after=9.0,
    )

    qa_banner = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(5.88), Inches(12.43), Inches(0.98))
    qa_banner.adjustments[0] = 0.08
    qa_banner.fill.solid()
    qa_banner.fill.fore_color.rgb = PV_PURPLE
    qa_banner.line.color.rgb = PV_GOLD
    qa_banner.line.width = Pt(1.5)
    tf_q = qa_banner.text_frame
    tf_q.vertical_anchor = MSO_ANCHOR.MIDDLE
    pq = tf_q.paragraphs[0]
    pq.alignment = PP_ALIGN.CENTER
    rq = pq.add_run()
    rq.text = "Thank You!  Questions & Discussion  ·  ELEG 6380 Fall 2026  ·  Prairie View A&M University"
    rq.font.name = FONT_FAMILY
    rq.font.size = Pt(17)
    rq.font.bold = True
    rq.font.color.rgb = PV_GOLD

    set_notes(
        s10,
        "To conclude, integrating GCST006979 BMD GWAS loci with GSE156508 osteoblast expression demonstrates significant cross-cohort enrichment "
        "and highlights bone morphogenesis and mineralization genes including FOXC1, BMPR1B, THRB, TCIRG1, and CARM1. "
        "Everything is packaged in a reproducible Snakemake workflow and standalone Quarto HTML reports. Thank you, and I welcome your questions."
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Saved presentation: {out_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_presentation(
        Path("reports/ELEG6380_Final_Oral_Defense_Kathy_Nguyen.pptx"),
        Path("results/figures"),
    )
