# Missing Data Handling Protocol v0.0.1

Status: Proposed, pending methodological approval. No filtering executed.
Release: DepMap Public 26Q3. Cohort: 25 provisionally eligible TNBC cell lines.

## Evidence
QC audit run 52121560949; library identity run 52103154314 (attempt 4).
Both published CRISPR matrices have identical missingness masks: 15,056/460,850 cohort cells missing (3.267%). There are 18,434 gene headers. QC-aware metadata retains 79/80 sequences, all 25 models and all 36 screens. Library groups remain 11 Avana+KY, 13 Avana-only and 1 KY-only. HCC38 retains both libraries despite one failed Avana sequence. Missingness is associated with library representation; causation and guide coverage are not established.

## Proposed rules
| Observed models | Genes | Treatment |
|---|---:|---|
| 25/25 | 17203 | Primary analysis |
| 24/25 | 582 | Primary analysis using observed pairs |
| 23/25 | 1 | Primary analysis using observed pairs |
| 12/25 | 144 | Separate exploratory library-stratified analysis |
| 0/25 | 504 | Not estimable in TNBC; retain in audit inventory |

Primary minimum coverage: 23/25 (92%), yielding 17,786 genes. This is a proposed cohort-specific threshold motivated by the observed coverage gap, not a universal validated cutoff. No imputation, zero substitution or inference of nonessentiality from missing values. Preserve all 18,434 gene identifiers and both original matrices.

## Estimation and sensitivity
For each gene, use paired observed model-level effect and dependency values; report observed n, missing n, median effect, median dependency probability and dispersion (IQR). Any subsequent dependency prevalence uses observed n as denominator, with missing counts explicit. Dependency cutoffs require separate approval. Compare complete-case (25/25), >=24/25 and >=23/25 gene sets (17,203; 17,785; 17,786). For 144 genes with 12 observations, report library-specific support and do not treat results as representative of all TNBC. KY-only group has one model, so no reliable within-group dispersion or generalizable group inference. Do not remove HCC70 or HCC38 solely for missingness. Reference lines MDA-MB-231 and MDA-MB-468 have 17,930 shared observed genes; report their evidence separately. Flag common essential status rather than automatically excluding genes.

## Implementation and validation (pending)
Verify input checksums, release, unique identifiers, paired missingness, exact coverage counts and model membership. Fail on unexpected coverage categories or mismatched masks. Produce gene-level audit table with coverage, missing model IDs, QC-aware library support, common essential flag, reference-line availability, analysis tier and exclusion reason. Produce sensitivity summary and provenance manifest with source run IDs, input hashes and code commit. Assert all 18,434 genes accounted for and original matrices unchanged. Do not overwrite source data. No dependency ranking until protocol approval.

## Limitations
Published scores are not recomputed from raw screens. Sequence metadata QC is not a replacement for score-level QC. Library-associated missingness may be confounded by model and processing differences. Missingness mechanism remains unresolved. Thresholds are provisional and require approval before implementation.

Sources: https://github.com/peterDataScientia/MPINGO/actions/runs/52121560949 and https://github.com/peterDataScientia/MPINGO/actions/runs/52103154314 .
