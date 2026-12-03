# Part II — Data-driven analysis (OhioT1DM, six subjects)

## Study design

Training: 75,759 5-min rows; testing: 16,898 rows. All preprocessing is fitted on training only. Each patient/split is handled separately.

## 1. Missingness and handling

Original NaNs are profiled in `missingness_by_subject.csv` and `missingness_summary.csv` (gaps in minutes, before preprocessing).

CGM missing (training): 8.59%. Observed CGM is required at forecast origin; outcomes require at least 80% coverage in a complete future 30/60-min grid. Never interpolate targets.

Empty meal, bolus and context event indicators are encoded as zero, consistent with Part I. Basal rates are forward-filled only within each subject/split. Other numeric features are median-imputed with training-fold statistics (for model fitting, re-fit on all training after validation).

The number of rows lost by complete-case filtering versus retained under imputation is in `missing_strategy_impact.csv`. No values are inferred from the test set for fitting preprocessing.

## 2. Daily features, PCA and clustering

Clinical daily metrics use observed CGM only (target range 70–180 mg/dL, 70% full-day coverage). Low/high are <70 and >180 mg/dL. Hypoglycemia episodes are approximate observed runs; missing values may split runs.

Eligible training days: 238; test days: 55. PCA uses 7 train-selected standardized descriptors, PC1=26.8%, PC2=24.9% variance. The best K-means k by training silhouette (k=2..5) is 2 (silhouette 0.250).

TIR, TBR and TAR are *descriptive outcomes*, not clustering inputs. The `cluster_silhouette.csv` file also compares 2-D PCA-space and full-feature clustering to assess whether reduction preserves day structure. Clinical summaries and cluster-level differences are descriptive, not significance tests.

## 3. Forecasting 30 and 60 min ahead

Two binary tasks: (a) any glucose outside 70–180 mg/dL in the next 30/60 min; (b) the same future event *given the CURRENT CGM is in range* (new onset). Future CGM bins never enter predictors. At least 80% of future CGM bins must be observed to assign a label.

Candidates: balanced logistic regression on glucose/time only, balanced logistic regression on glucose/time+context, and balanced random forest on full features (unless `--skip-forest` used). A subject-wise last-20%-of-training chronological validation fold, with 60-min training-label embargo, selects model using validation AUPRC and sets the F1-optimal probability threshold. The chosen model is refit on all training and evaluated on original testing split.

`persistence_baseline.csv` provides an elementary baseline that predicts an abnormal future reading whenever current CGM is already abnormal; this highlights the potential inflation of the any-event task.

`hypo_hyper_detection.csv` reports how often the combined-risk alarms capture future hypoglycemic and hyperglycemic events individually; this classifier does not identify which subtype will occur.

### Independent test results (validation-selected model)

| Task | Horizon | Model | N | Prevalence | AUROC | AUPRC | F1 | Precision | Recall |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| any | 30 min | random_forest | 15745 | 0.505 | 0.981 | 0.984 | 0.930 | 0.954 | 0.908 |
| any | 60 min | random_forest | 15549 | 0.565 | 0.955 | 0.971 | 0.896 | 0.921 | 0.872 |
| onset | 30 min | random_forest | 8775 | 0.132 | 0.892 | 0.601 | 0.570 | 0.495 | 0.673 |
| onset | 60 min | random_forest | 8674 | 0.237 | 0.827 | 0.626 | 0.587 | 0.494 | 0.723 |

## Interpretive limits

- Five-minute CGM samples are autocorrelated; point-wise metrics are correlated and are not confidence intervals. Check variation across patients in `test_metrics_by_subject.csv`.
- `any` detection includes ongoing abnormal glucose, which can create deceptively strong results; *new onset* is the more clinically relevant early-warning check.
- Short missing target windows are excluded; residual missing events may remain unobserved.
- Event zeros assume absent entries imply no recorded event. Wearable missingness may be non-random and the data are not an intervention study.
- Time-shifted calendar dates must not be interpreted as real absolute years.
- This is a retrospective educational study, not a validated clinical alarm.

## Reproduction

`python part2_analysis.py data part2_output`

`python -m pip install scikit-learn` if this package is not installed.

Do not upload the restricted raw OhioT1DM CSVs to GitHub. Review data-use requirements before publishing any row-level derived files.
