# The Glucose Puzzle — Part II (Data-driven Analysis)

**Course:** Systems Biology, WS 26/27  
**Script:** `part2_analysis.py`  
**Input:** six training + six testing CSV files provided by the course  
**Output:** `part2_output/` CSV tables, PNG figures, and `results.md`

## 1. Put the script into your existing repository

Copy `part2_analysis.py` into `sysbio-glucose-puzzle/` (next to `part1_hypotheses.py`). Keep the original Part I script unchanged. Use the existing `data/` directory, which should contain these exact file names:

- `559-ws-training.csv` and `559-ws-testing.csv`
- `563-ws-training.csv` and `563-ws-testing.csv`
- `570-ws-training.csv` and `570-ws-testing.csv`
- `575-ws-training.csv` and `575-ws-testing.csv`
- `588-ws-training.csv` and `588-ws-testing.csv`
- `591-ws-training.csv` and `591-ws-testing.csv`

## 2. Install dependencies

In the VS Code PowerShell terminal from the *repository root*:

```powershell
python -m pip install -r requirements.txt
python -m pip install scikit-learn
```

For shared reproducibility, add `scikit-learn>=1.8` as an extra line in the existing repository's `requirements.txt` (do not delete the other lines).

## 3. Run Part II

```powershell
python part2_analysis.py data part2_output
```

Alternative quick check without the random forest (not the final analysis):

```powershell
python part2_analysis.py data part2_output --skip-forest
```

If you ran the quick check, run the **full command again** to generate final random-forest results. The output folder is created automatically. The 12 CSVs are *not* modified.

## 4. Outputs, and which to use for the report

| Output | Purpose |
|---|---|
| `results.md` | Automatically generated method summary, test results, limitations |
| `missingness_by_subject.csv`, `missingness_summary.csv` | Feature-level missingness and longest missing runs |
| `missing_strategy_impact.csv` | Rows retained with imputation versus complete-case deletion |
| `daily_training_metrics.csv`, `daily_testing_metrics.csv` | Daily CGM mean, SD, CV, TIR/TBR/TAR, hypo runs, meal/insulin/exercise summaries |
| `pca_variance.csv`, `pca_loadings.csv` | PCA explained variance and loadings |
| `cluster_silhouette.csv` | Training silhouette scores in full and two-component PCA space |
| `daily_train_clusters.csv`, `daily_test_clusters.csv` | Day phenotypes; fit on train, assigned to test |
| `cluster_clinical_summary.csv` | Cluster descriptions in CGM and clinical metrics |
| `model_kept_features_*.csv`, `model_dropped_features_*.csv` | Train-only feature screening/collinearity |
| `validation_metrics.csv` | Performance on latest training 20%, used for model selection and threshold |
| `test_metrics.csv` | Independent official testing performance, with `selected=True` marking preselected model |
| `test_metrics_by_subject.csv` | Patient-level testing heterogeneity |
| `persistence_baseline.csv` | Simple rule: currently out of range => predict future abnormality |
| `hypo_hyper_detection.csv` | Sensitivity of combined-risk alarm to hypo vs hyper events |
| `fig1_missingness.png` | Training missingness heatmap |
| `fig2_daily_pca_clusters.png` | PCA visualization of training-day clusters |
| `fig3_cluster_clinical.png` | Clinical TIR/TBR/TAR summary by cluster |
| `fig4_prediction_metrics.png` | Selected test-model AUROC/AUPRC/F1, 30 and 60 min |

## 5. Design decisions

- **CGM threshold:** below 70 mg/dL = hypoglycemia; above 180 mg/dL = hyperglycemia. 70–180 inclusive = in-range.
- **Future target:** any observed abnormal CGM reading in the *next* 30/60 minutes, excluding the current reading. At least 80% of future CGM readings must be observed; absent targets are not imputed.
- **New onset:** a separate task restricted to examples with current CGM **within range**. This prevents persistence of existing abnormalities from masquerading as an early warning.
- **Missingness:** event zeros are treated as no recorded event (as in Part I); basal rates are forward-filled **within** the subject/split; numerical feature medians are learned from the training fold. CGM target values are never filled.
- **Leakage prevention:** time-based and subject-wise train/validation separation; 60-minute label embargo; fixed official test files untouched during model selection; lagged predictors use past/current values only.
- **Candidate models:** balanced logistic regression on core glucose/time features, balanced logistic regression with context, and balanced random forest with context. Select using validation AUPRC; tune threshold for validation F1. Refit selected/configured models on all training samples before final testing.
- **PCA and clustering:** daily descriptors computed from original observed CGM; PCA and K-means trained on eligible *training* days only. Two-component PCA silhouette scores are compared with clustering in the full descriptor space. TIR/TBR/TAR are not included among clustering predictors, but describe the resulting clusters.
- **Reported performance:** AUROC, AUPRC, F1, precision, recall, balanced accuracy, confusion matrix entries, patient-specific metrics. The 'any event' classification and 'new onset' classification are different tasks.

## 6. Important limitations to discuss in the report

- The models predict **whether an abnormal reading occurs**, not whether it will be specifically high or low. `hypo_hyper_detection.csv` evaluates capture of the two event types separately, but is not a subtype-specific classifier.
- There are only six subjects, and 5-minute readings and adjacent prediction windows are highly autocorrelated. Rows are not independent patients; metrics should not be given patient-level confidence-interval interpretations.
- Training and official testing involve the **same six subjects in later periods**; this is temporal generalization, **not** validation on unseen patients.
- Missing target readings may conceal events; event zeros and missing sensor values are imperfect observations.
- Thresholds are tuned on a temporal validation fold. Refit probabilities may shift; no prospective calibration is demonstrated.
- The dataset's dates are privacy-shifted. Do not interpret calendar year as real patient chronology.

**Privacy:** The original OhioT1DM data must not be added to public GitHub. Confirm the dataset agreement before committing any derived day-level data or results.

## 7. Relationship to Part I

Part I's `part1_hypotheses.py` is unchanged. Its hypotheses H1 (day/night), H2 (weekend/weekday) and H3 (exercise vs matched controls) are distinct from Part II's predictive tasks. The scripts intentionally write into separate output directories and can later be discussed in the combined Part I+II scientific report (maximum ten pages).
