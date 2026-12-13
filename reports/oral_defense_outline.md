# Week 15 Oral Defense Presentation Outline (ELEG 6380)

**Title:** Integrating Genetic Variants and Osteoblast Gene Expression to Investigate Bone Fragility  
**Presenter:** Kathy Nguyen  

---

## Slide-by-Slide Plan (8–10 Slides, ~8–10 Minutes)

1. **Title & Biological Question**
   - Bone fragility = impaired osteoblast bone formation/mineralization + genetic susceptibility.
   - Gap: GWAS finds >1,000 BMD loci, but which loci show active transcriptional shifts in human osteoblasts from fracture patients?
   - Hypothesis + upfront candidate genes (`RUNX2`, `LRP5`, `CARM1`, `BMPR1B`, `FOXC1`).

2. **Study Design & Verified Public Datasets**
   - **Expression (`GSE156508`)**: `GPL16686` Affymetrix HuGene 2.0 ST microarray, 6 fracture (`GSM4732746`–`GSM4732751`) vs. 6 osteoarthritis normal-BMD control (`GSM4732740`–`GSM4732745`) primary femoral-head osteoblasts; 24,408 mapped genes, 0 missing values, log2 scale (`0.42–13.26`).
   - **GWAS (`GCST006979`)**: Morris et al. (2019), Heel BMD ($N = 426{,}824$), 1,103 associations ($p < 5 \times 10^{-8}$) $\rightarrow$ 1,146 candidate genes (907 in expression universe).

3. **Pipeline Architecture (Snakemake DAG)**
   - Show the 5-rule Snakemake workflow (`acquire_and_verify` $\rightarrow$ `qc_and_deg` $\rightarrow$ `integrate_and_gsea` $\rightarrow$ Quarto HTML reports).
   - Emphasize methodological fix from proposal feedback: OLS/$t$-test + BH FDR on continuous log2 microarray intensities (not `PyDESeq2`).

4. **Module 1: Quality Control & Sample Structure (`fig1`, `fig2`)**
   - Uniform sample medians (`3.84–3.92`) and high pairwise correlations (`r = 0.961–0.985`); no outliers excluded.
   - PCA (`PC1 19.0%`, `PC2 13.6%`) reflects primary donor variability.

5. **Module 1: Differential Expression & Contingency Activation (`fig3`)**
   - 0 genes at `FDR < 0.05` ($n=6$ per group) $\rightarrow$ pre-planned contingency activated (effect sizes, nominal $p < 0.05$, and full-rank GSEA).
   - Top nominal hits: `TIAM1` ($\log_2\text{FC} = -0.772$, $p = 3.5 \times 10^{-5}$), `PTGER4` ($+1.218$, $p = 3.9 \times 10^{-5}$), plus `CARM1` ($-0.265$, $p = 0.0145$, matching Panach et al. 2020).

6. **Module 2 Integration: GWAS Loci Enriched Among Osteoblast DEGs (`fig4`)**
   - Nominal $p < 0.05$: **64 overlapping genes** ($\text{OR} = 1.30$, Fisher $p = 0.0327$).
   - Nominal $p < 0.05$ & $|\log_2\text{FC}| \ge 0.5$: **18 overlapping genes** ($\text{OR} = 2.25$, Fisher $p = 0.00226$).
   - Threshold-free Mann–Whitney test on $|t\text{-stat}|$: GWAS genes > non-GWAS genes ($p = 0.0141$).
   - Highlighted genes: `THRB`, `TCIRG1`, `FOXC1`, `BMPR1B`, `ADAMTSL1`, `TBX4`.

7. **Pathway Enrichment (`GSEApy` Prerank & Overlap ORA) (`fig5`)**
   - Overlap ORA hits skeletal core pathways directly: **Endochondral Bone Morphogenesis** (`FOXC1`, `BMPR1B`, $p = 6.52 \times 10^{-4}$), **Positive Regulation of Bone Mineralization** (`TENT5A`, `BMPR1B`, $p = 0.00658$), **Ossification**, and **Osteoblast Differentiation**.
   - Prerank across all 24,408 genes highlights metabolic, tRNA/ribosomal translation, H2A acetylation, and mitotic checkpoint shifts.

8. **Limitations, Lecture 13 Connection & Conclusions**
   - Why $n=12, p=24{,}408$ precludes high-dimensional supervised ML classification (avoiding $p \gg n$ overfitting from Lecture 13) and favors statistical testing + `GSEApy` prerank.
   - Separate cohorts (UK Biobank heel BMD vs. hip-replacement osteoblasts) & proximity-based SNP-to-gene mapping $\rightarrow$ convergent candidate mechanisms, not direct *cis*-eQTL causality.
   - Reproducible end-to-end Snakemake + Quarto HTML delivery.

---

## Likely Q&A Talking Points

- **Why didn't you use `PyDESeq2`?** `GSE156508` is an Affymetrix HuGene 2.0 ST microarray (`GPL16686`) with TAC global-scaled $\log_2$ continuous intensities (`0.42–13.26`), not discrete RNA-seq integer counts.
- **Why were 0 genes significant at `FDR < 0.05`, and how do you justify the conclusions?** At $n=6$ per group across 24,408 tests, Bonferroni/BH FDR has low power for moderate fold changes. Rather than cherry-picking, we used threshold-free tests (Mann–Whitney $|t\text{-stat}|$, $p = 0.0141$; `GSEApy` prerank across all 24,408 genes) and pre-specified effect-size + nominal overlap enrichment ($\text{OR} = 2.25$, $p = 0.00226$).
- **Why didn't you train an Elastic Net / Random Forest classifier (Module 4)?** With only $n=12$ samples and $p=24{,}408$ features, 5-fold CV folds hold only 2–3 test samples and 9–10 training samples—too small for stable nested CV hyperparameter tuning or survival modeling without severe variance.
