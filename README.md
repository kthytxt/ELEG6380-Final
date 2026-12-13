# Integrating Genetic Variants and Osteoblast Gene Expression to Investigate Bone Fragility

**Course:** ELEG 6380 · Introduction to Bioinformatics · Fall 2026 (Prairie View A&M University)  
**Author:** Kathy Nguyen  

## Overview

This repository completes the Week 10 Midterm Research Proposal by integrating genome-wide significant Bone Mineral Density (BMD) GWAS loci (**NHGRI-EBI GWAS Catalog `GCST006979`**, $N = 426{,}824$) with primary human osteoblast microarray expression (**NCBI GEO `GSE156508`**, `GPL16686`, $n = 6$ osteoporotic fracture vs. $n = 6$ osteoarthritis normal-BMD controls) under a deterministic `Snakemake` workflow (`SEED = 42`).

## Repository Structure

```text
Lab11/
├── config/config.yaml                    # Accessions, GSM sample groups, thresholds, SEED = 42
├── scripts/
│   ├── 00_make_workflow_figure.py        # 300-DPI Figure 1 workflow diagram
│   ├── 01_acquire_and_verify.py          # GEO/GWAS download, GPL16686 mapping, Python asserts
│   ├── 02_qc_and_deg.py                  # QC, PCA, clustering, OLS/t-test + BH FDR, Figures 2-3
│   ├── 03_gwas_integration_and_gsea.py   # GCST006979 overlap, GSEApy prerank/ORA, Figures 4-5
│   ├── 04_build_presentation.py          # Generates local editable PPTX backup
│   └── 05_build_gslides_batch.py         # Google Slides batch builder
├── workflow/Snakefile                    # End-to-end Snakemake DAG
├── results/
│   ├── figures/                          # 300-DPI PNG figures
│   └── tables/                           # Verified CSV result tables
├── reports/                              # Week 12 Milestone HTML, defense outline, PPTX
├── Final_Report.qmd                      # Main Final Report source
├── Final_Report.pdf                      # <=10-page main body Final Report PDF (Typst)
├── environment.yml                       # Pinned Conda environment
├── requirements.txt                      # Pinned pip requirements
└── .gitignore                            # Excludes data/raw/ and Snakemake caches
```

## Quickstart & Exact Reproduction Commands

```bash
# 1. Create and activate pinned environment
conda env create -f environment.yml
conda activate eleg6380-final

# 2. Run the full end-to-end pipeline (downloads, QC, DEG, GWAS, GSEApy, figures & reports)
snakemake --snakefile workflow/Snakefile --cores 1
```

Or run the modular Python scripts sequentially using relative paths:

```bash
python scripts/00_make_workflow_figure.py
python scripts/01_acquire_and_verify.py --config config/config.yaml
python scripts/02_qc_and_deg.py --config config/config.yaml
python scripts/03_gwas_integration_and_gsea.py --config config/config.yaml
quarto render Final_Report.qmd --to typst
```
