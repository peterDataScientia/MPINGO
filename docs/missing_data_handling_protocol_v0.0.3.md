# Missing Data Handling Protocol v0.0.3

Status: Proposed, pending methodological approval. No filtering executed.
Release: DepMap Public 26Q3. Cohort: 25 provisionally eligible TNBC cell lines.

## Evidence
QC audit run 52121560949; library identity run 52103154314 (attempt 4).
Both published CRISPR matrices have identical missingness masks: 15,056/460,850 cohort cells missing (3.267%). There are 18,434 gene headers. QC-aware metadata retains 79/80 sequences, all 25 models and all 36 screens. Library groups remain 11 Avana+KY, 13 Avana-only and 1 KY-only. HCC38 retains both libraries despite one failed Avana sequence. Missingness is associated with library representation; causation and guide coverage are not established.

## Proposed rules
| Observed models | Genes | Treatment |
|---|---:|---|
| 25/25 | 17203 | Tier I: primary complete-case analysis |
| 24/25 | 582 | Tier II: extended sensitivity analysis |
| 23/25 | 1 | Tier II: extended sensitivity analysis |
| 12/25 | 144 | Tier III: separate exploratory library-stratified analysis |
| 0/25 | 504 | Tier IV: not estimable in TNBC; retain in audit inventory |

Primary analysis requires 25/25 observed models (17,203 genes). Extended sensitivity adds 583 genes with 23–24 observations (17,786 total). The 92% boundary is retained only for sensitivity analysis, not as a universal validated cutoff. No imputation, zero substitution or inference of nonessentiality from missing values. Preserve all 18,434 gene identifiers and both original matrices.

## Estimation and sensitivity
For each gene, use paired observed model-level effect and dependency values; report observed n, missing n, median effect, median dependency probability and dispersion (IQR). Any subsequent dependency prevalence uses observed n as denominator, with missing counts explicit. Dependency cutoffs require separate approval. Compare complete-case (25/25), >=24/25 and >=23/25 gene sets (17,203; 17,785; 17,786). For 144 genes with 12 observations, report library-specific support and do not treat results as representative of all TNBC. KY-only group has one model, so no reliable within-group dispersion or generalizable group inference. Do not remove HCC70 or HCC38 solely for missingness. Reference lines MDA-MB-231 and MDA-MB-468 have 17,930 shared observed genes; report their evidence separately. Flag common essential status rather than automatically excluding genes.

## Implementation and validation (pending)
Verify input checksums, release, unique identifiers, paired missingness, exact coverage counts and model membership. Fail on unexpected coverage categories or mismatched masks. Produce gene-level audit table with coverage, missing model IDs, QC-aware library support, common essential flag, reference-line availability, analysis tier and exclusion reason. Produce sensitivity summary and provenance manifest with source run IDs, input hashes and code commit. Assert all 18,434 genes accounted for and original matrices unchanged. Do not overwrite source data. No dependency ranking until protocol approval.

## Limitations
Published scores are not recomputed from raw screens. Sequence metadata QC is not a replacement for score-level QC. Library-associated missingness may be confounded by model and processing differences. Missingness mechanism remains unresolved. Thresholds are provisional and require approval before implementation.

Sources: https://github.com/peterDataScientia/MPINGO/actions/runs/52121560949 and https://github.com/peterDataScientia/MPINGO/actions/runs/52103154314 .

## Literature-supported rationale and version 0.0.2 amendments
The 26Q3 quarterly release notes report improved library correction and removal of TKOv3/Brunello-only genes [1]. Chronos models multiple technical sources of CRISPR fitness-score bias [2]. Neither source establishes the cause of our 504 universally missing genes or prescribes a 92% threshold. The observed coverage histogram has no genes with 13–22 observed models; integer minimum coverage thresholds 13 through 23 (52–92%) select the same 17,786 genes. We retain 23/25 as the extended sensitivity boundary, chosen from coverage alone before dependency ranking. This is not a validated universal cutoff.

Available-case summaries describe the observed subset, not necessarily the entire cohort. Missingness may depend on library, model or processing characteristics. MCAR, MAR and MNAR are not established; observed data alone cannot distinguish MAR from MNAR [3]. No imputation is adopted because a credible predictive model and its assumptions have not been validated. This is a study-specific choice, not a claim that imputation is generally invalid.

## Dependency prevalence bounds
After a separate dependency classification rule is approved, let N=25, n be the number of paired observed models, and k the number classified dependent among them (0 <= k <= n).
- Observed prevalence = k/n for n>0; undefined for n=0.
- Lower bound = k/N.
- Upper bound = (k+N-n)/N.
- Bound width = (N-n)/N.
These are deterministic worst-case bounds for the fixed cohort under binary classification, not confidence intervals or population estimates. For n=0 report no observed prevalence and bounds [0,1] if a binary classification is conceptually defined. Do not impute or assign actual dependency labels to missing models. Example only: n=23, k=18 gives 78.26% observed prevalence and 72–80% bounds. Report bounds alongside observed prevalence and flag any future decision threshold crossed by the bounds.

## Sensitivity analysis specification
Use 25 as the primary analysis; compare extended sensitivity at minimum coverage 24 and 23 (17,203; 17,785; 17,786 genes), plus exploratory 12 (17,930 including the 144 low-coverage genes). Report membership changes, coverage counts, and after separate approval of ranking rules, candidate-set overlap and rank stability on shared genes. For the 144 genes report observed counts by QC-aware library group and separate descriptive estimates; do not generalize from the KY-only singleton. Report reference-line evidence separately. For all genes report n, missing count, common-essential flag, tier, and provenance; for n>0 report median and IQR of observed paired scores (dispersion not informative for singleton). No dependency cutoff or ranking is authorized by this revision. Preserve all original data and versions v0.0.1 and v0.0.2.

## Verified references (accessed 2026-12-27)
1. DepMap. DepMap Quarterly Release Notes, 26Q3 section. https://forum.depmap.org/t/depmap-quarterly-release-notes/3560
2. Dempster JM et al. Chronos: a cell population dynamics model of CRISPR experiments that improves inference of gene fitness effects. Genome Biology 22, 343 (2021). https://doi.org/10.1186/s13059-021-02540-7
3. Sterne JAC et al. Multiple imputation for missing data in epidemiological and clinical research: potential and pitfalls. BMJ 338:b2393 (2009). https://doi.org/10.1136/bmj.b2393
References 1–3 are inherited from v0.0.2; additional articles below are carried forward from the preceding literature review and have not been independently reopened during this documentation-only revision. The prevalence bounds are elementary arithmetic, not a DepMap-specific published threshold.

## Version 0.0.3: original research precedent and analytical hierarchy
The preceding literature review identified complete-gene filtering in integrative loss-of-function analysis [4], cross-platform LOESS imputation in shinyDepMap [5], matched-observation filtering in CRISPR/RNAi comparisons [6], median gene-effect and essentiality-frequency prioritization [7], and temporary imputation followed by restoration of missing entries in cross-study integration [8]. These are methodological precedents, not proof that a single strategy is optimal for TNBC. Cross-platform imputation is not transferable directly to two derived CRISPR matrices. Complete-case gene selection ensures a common denominator across the 25 models but may preferentially retain well-represented genes. Extended sensitivity and separate exploratory analysis mitigate omission of evidence without claiming to remove selection bias.

Tier I: 17,203 complete genes (primary). Tier II: 583 additional high-coverage genes (extended sensitivity; 17,786 cumulative). Tier III: 144 genes with 12 observations (separate exploratory analysis, not pooled into primary ranking). Tier IV: 504 genes with no observations (audit only). Total: 18,434. Retain all 25 models. For shared genes, unchanged observed scores and summaries must remain identical across coverage sets; future ranking comparisons require separately approved rules. Report newly eligible candidates separately. Prevalence bounds remain unchanged and are only calculated after classification approval.

Additional original research references (from preceding review; bibliographic and method details pending independent recheck):
4. Integrative analysis of large-scale loss-of-function screens identifies robust cancer-associated genetic interactions. eLife (2020). https://elifesciences.org/articles/58925
5. shinyDepMap, a tool to identify targetable cancer genes and their functional connections from Cancer Dependency Map data (2021). https://pmc.ncbi.nlm.nih.gov/articles/PMC7924953/
6. Partial gene suppression improves identification of cancer vulnerabilities when CRISPR-Cas9 knockout is pan-lethal (2023). https://pmc.ncbi.nlm.nih.gov/articles/PMC10464129/
7. A novel pipeline for prioritizing cancer type-specific therapeutic vulnerabilities using DepMap identifies PAK2 as a target in head and neck squamous cell carcinomas (2024). https://doi.org/10.1002/1878-0261.13558
8. Integrated cross-study datasets of genetic dependencies in cancer (2021). https://www.nature.com/articles/s41467-021-21898-7

## Change control
Documentation-only revision. No filtering, imputation, workflow dispatch, score recalculation or repository visibility change. Implementation requires separate approval.
