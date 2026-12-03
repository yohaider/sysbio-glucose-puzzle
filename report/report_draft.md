<!--
REPORT DRAFT — Parts I & II (due Wed 23.12.26, 23:59; PDF, max 10 pages)
Required sections: Introduction (short), Methods (with justification), Results (figures/tables),
Discussion, Limitations.
Suggested page budget: Intro 0.5 | Methods 2.5 | Results 4.5 | Discussion 1.5 | Limitations 0.5 | Refs 0.5
Items marked [PART II – TODO] still need the analysis; do not submit placeholder text.
-->

# The Glucose Puzzle: Statistical and Data-Driven Analysis of Glucose Dynamics in Type 1 Diabetes

*Group [X] — [names] — Systems Biology WS 26/27, Institute for Computational Biomedicine*

## 1 Introduction

Type 1 diabetes (T1D) is an autoimmune disease in which the pancreas no longer produces insulin. Patients must replace it externally by injection or pump, and they must keep blood glucose within a narrow range. Glucose above this range (hyperglycaemia, > 180 mg/dL) causes long-term damage to the vessels and nerves. Glucose below it (hypoglycaemia, < 70 mg/dL) can cause seizures, unconsciousness and, in severe cases, death. Continuous glucose monitors (CGM) measure glucose every few minutes. International consensus recommends that patients spend more than 70 % of the time in the target range of 70–180 mg/dL (time-in-range, TIR) and less than 4 % below 70 mg/dL [2]. Many patients do not meet these targets, even with modern pumps and sensors, because glucose responds to meals, insulin, physical activity, sleep and stress. These factors interact with each other and differ between patients.

In this report we analyse the OhioT1DM dataset [1]. It contains about eight weeks of CGM, insulin, meal and activity data from six adults with T1D on insulin pumps. We address two questions:

1. **Statistical analysis (Part I).** Do time of day, weekday/weekend and physical exercise have a measurable effect on glucose? We test three *a priori* hypotheses with non-parametric tests and correct for multiple testing.
2. **Data-driven analysis (Part II).** Can glucose dynamics be summarised and structured at the level of days, and can upcoming dysglycaemia be predicted 30–60 min in advance? [PART II – TODO: adjust once the analysis is done.]

## 2 Methods

### 2.1 Data
The data were provided as one CSV file per subject and split (training/testing). They were derived from the OhioT1DM XML files [1, 3] and resampled to a uniform 5-min grid. The files contain the following signals:

- CGM and finger-stick glucose;
- basal, temporary basal and bolus insulin;
- carbohydrate intake;
- wearable signals (heart rate, galvanic skin response, skin and air temperature, steps);
- self-reported event flags (sleep, exercise, stress, work, illness, hypoglycaemia).

Calendar dates are shifted for privacy, but time of day and weekday structure are preserved. Gaps were left as missing values. We used the training files (about 11,600–13,100 bins, roughly 40–45 days per subject) for all analyses and model fitting. The test files (about 10 days per subject) were used only for the final evaluation of the prediction model.

### 2.2 Part I — Hypothesis testing

**Unit of analysis.** Consecutive CGM readings are strongly autocorrelated. Testing individual 5-min readings would violate the independence assumption of every test used here and would greatly underestimate p-values. We therefore first aggregated the data into independent units: one value per calendar day (H1, H2), or one value per exercise bout or control window (H3). A day or window was included only if at least 70 % of its expected CGM readings were present. Missing values were not imputed for this part.

**Hypotheses.** All three were defined *a priori*. In each case, H₀ states that any observed difference is due to chance.

- **H1** — Mean glucose differs between night (00:00–05:59) and day (06:00–23:59).
- **H2** — Daily mean glucose differs between weekend days and weekdays.
- **H3** — Glucose falls more in the 60 min after exercise onset than in comparable windows without exercise.

**Test selection.** We assessed normality with the Lilliefors and Jarque–Bera tests. Some groups were clearly non-normal (e.g. H1 day–night differences of subject 559, Lilliefors p = 0.001), and some groups were small (10–12 weekend days per subject). We also inspected density histograms with kernel density estimates (KDEs) for the H1 paired differences and H2 weekday/weekend daily means (Figs. 4–5). These are descriptive visualizations; the KDE for a small weekend sample should be interpreted cautiously. Rank-based tests make no assumption about the noise distribution and are more stable, so we used them as primary tests:

- **H1:** Wilcoxon signed-rank test, because the design is paired (each day yields a night mean and a day mean).
- **H2 and H3:** Wilcoxon rank-sum test, because the groups are independent.

The t-test (paired for H1, two-sample for H2 and H3) and the two-sample Kolmogorov–Smirnov test are reported as robustness checks.

**H3 window construction.**

- **Exercise windows.** The onset of an exercise bout was the first 5-min bin flagged as exercise. The baseline was the mean CGM over the 10 min up to onset. The outcome Δ was the mean CGM around +60 min minus the baseline.
- **Control windows.** Controls were matched to each bout *by design*. A control window had to come from the same subject, start at the same clock time (±30 min) on a different day, have no exercise within ±2 h, and start within ±20 mg/dL of the bout's baseline glucose. Matching on baseline glucose limits regression-to-the-mean bias.
- **Meal sensitivity analysis.** Meals and boluses also change glucose. We therefore repeated H3 after excluding all windows with carbohydrate intake or a bolus between −30 and +60 min.

**Multiple testing.** Each hypothesis was tested separately in each of the six subjects, giving six tests per hypothesis.

- We corrected these p-values with Bonferroni (controls the family-wise error rate; α_c = α/6) and with Benjamini–Hochberg (controls the false discovery rate), at α = 0.05.
- To test whether an effect was consistent across patients, we applied a Wilcoxon signed-rank test to the six per-subject median effects. With n = 6, the smallest attainable two-sided p-value of this test is 0.031.

### 2.3 Part II — Data-driven analysis [PART II – TODO]
<!-- Describe what was actually done and WHY (justification is required). Suggested structure: -->
- **Missing data.** [Profile of gaps per feature (CGM, wearables, insulin). Chosen strategy, e.g.: linear interpolation of CGM gaps ≤ 30 min, longer gaps left missing; basal carried forward; carbs/bolus missing = 0. Justification and impact on sample size.]
- **Feature engineering.** [Temporal features (hour as sin/cos, weekend), CGM lags and rate of change, insulin on board, carbohydrates on board, activity features. Redundancy removed via correlation matrix (|r| > 0.9).]
- **Dimensionality reduction.** [PCA on standardised features; variance explained; t-SNE for visualisation.]
- **Daily summaries.** [Per day: mean, SD, coefficient of variation, TIR (70–180), TBR (< 70), TAR (> 180), number of hypoglycaemic events.]
- **Day phenotypes.** [k-means / hierarchical clustering of standardised daily summaries; choice of k (elbow/silhouette).]
- **Dysglycaemia prediction.** [Target: CGM < 70 or > 180 mg/dL at t + 30 min (and/or 60 min). Features available at time t only. Models: logistic regression, random forest (decision tree baseline). Training on training files, evaluation on held-out test files. Metrics: AUROC, sensitivity, specificity, precision, given class imbalance.]

## 3 Results

### 3.1 Part I — Hypothesis testing

**H1 — Day vs. night.** 223 subject-days were included (Table 1, Fig. 1).

- **Subject 559:** day-time glucose was significantly higher than night-time glucose (median Δ = +47.7 mg/dL, p = 0.002). This remained significant after both Bonferroni and Benjamini–Hochberg correction (p_adj = 0.012).
- **Subject 563:** day-time glucose was higher (+21.2 mg/dL). This was significant under BH (p_adj = 0.039) but not under Bonferroni (p_adj = 0.078).
- **Subject 570:** the effect was reversed, with glucose higher at night (−28.7 mg/dL, uncorrected p = 0.044). This did not survive correction.
- **Across subjects:** because the direction differs between subjects, the effect was not significant (p = 0.31). Paired t-tests led to the same conclusions.

**Table 1.** Night (00–06 h) vs. day (06–24 h), paired by calendar day; Δ = day − night. Bold: significant at α = 0.05 after correction.

| Subject | Days | Night mean (mg/dL) | Day mean (mg/dL) | Median Δ (mg/dL) | p (signed-rank) | p Bonferroni | p BH |
|---|---|---|---|---|---|---|---|
| 559 | 32 | 139.0 | 169.4 | +47.7 | 0.002 | **0.012** | **0.012** |
| 563 | 40 | 135.4 | 151.6 | +21.2 | 0.013 | 0.078 | **0.039** |
| 570 | 35 | 201.8 | 183.8 | −28.7 | 0.044 | 0.263 | 0.088 |
| 575 | 38 | 139.2 | 142.3 | +9.1 | 0.464 | 1.000 | 0.696 |
| 588 | 43 | 164.3 | 166.5 | +6.0 | 0.663 | 1.000 | 0.795 |
| 591 | 35 | 155.3 | 154.3 | +4.4 | 0.942 | 1.000 | 0.942 |

*Fig. 1 (h1_day_night.png): Night-time (blue) and day-time (orange) mean CGM per calendar day, by subject.*

**H2 — Weekend vs. weekday.** 238 complete days were included, with 10–12 weekend days per subject.

- No subject showed a significant weekend effect after correction (all p_adj ≥ 0.38; Fig. 2), and the across-subject test was not significant (p = 0.56).
- Subject 570 is the only borderline case: weekday glucose was about 22 mg/dL higher (rank-sum p = 0.063). The two-sample t-test gives a nominally significant p = 0.038 for this subject, which illustrates how the normality assumption of the t-test can overstate significance compared with the rank-based test.

*Fig. 2 (h2_weekend.png): Daily mean CGM on weekdays (grey) and weekend days (green), by subject.*

**H3 — Exercise.** We analysed 118 exercise bouts with complete CGM coverage and 541 matched control windows.

- **All windows.** Glucose fell by a median of 38.0 mg/dL in the hour after exercise onset, compared with +0.7 mg/dL in control windows (rank-sum, t-test and KS all p < 0.001; Fig. 3).
- **No meal or bolus in the window.** After this exclusion, baseline glucose was balanced between the groups (171 vs. 163 mg/dL, p = 0.32). The effect remained highly significant: −31.5 vs. −10.8 mg/dL (74 vs. 268 windows; all tests p < 0.001).
- **Per subject** (Table 2):
  - Subjects 559, 588 and 591 showed a significant drop after Bonferroni correction (median difference to control −47 to −65 mg/dL).
  - Subject 570 was significant under BH only.
  - Subjects 563 and 575 showed no effect; subject 575 had only five bouts.
- **Across subjects.** Five of six subjects showed a drop (p = 0.062, close to the minimum attainable 0.031).

**Table 2.** 60-min CGM change after exercise onset vs. matched controls (all windows). Δ = exercise median − control median.

| Subject | Bouts | Controls | Exercise (mg/dL) | Control (mg/dL) | Δ (mg/dL) | p (rank-sum) | p Bonferroni | p BH |
|---|---|---|---|---|---|---|---|---|
| 559 | 18 | 69 | −52.3 | +12.7 | −65.0 | 0.002 | **0.013** | **0.004** |
| 563 | 15 | 96 | +8.3 | +7.0 | +1.3 | 0.474 | 1.000 | 0.569 |
| 570 | 22 | 118 | −33.3 | −9.0 | −24.3 | 0.013 | 0.076 | **0.019** |
| 575 | 5 | 52 | −7.0 | +2.8 | −9.8 | 0.944 | 1.000 | 0.944 |
| 588 | 36 | 72 | −54.5 | −7.3 | −47.2 | <0.001 | **<0.001** | **<0.001** |
| 591 | 22 | 134 | −45.0 | +5.0 | −50.0 | <0.001 | **<0.001** | **<0.001** |

*Fig. 3 (h3_exercise.png): 60-min CGM change in matched control windows (grey) and after exercise onset (red); each dot is one bout.*

*Fig. 4 (h1_day_night_density.png): Density histograms (bars) and KDE curves for per-day day–night differences by subject. The dashed line marks zero difference.*

*Fig. 5 (h2_weekday_weekend_density.png): Overlaid density histograms (bars) and KDE curves for weekday (grey) and weekend (green) daily mean glucose, by subject.*

### 3.2 Part II — Data-driven analysis [PART II – TODO]
<!-- One short paragraph + one figure/table per task. Keep to ~2.5 pages. -->
- **Missing data:** [table of % missing per feature and subject; impact of the chosen strategy]
- **Features & redundancy:** [correlation heatmap; list of removed features]
- **Dimensionality reduction:** [PCA scree plot / PC1–PC2 scatter coloured by subject or time of day]
- **Daily summaries:** [table of mean, SD, TIR/TBR/TAR, hypo count per subject]
- **Day phenotypes:** [cluster plot + table describing each cluster by TIR/TAR/TBR, with a clinical label, e.g. "well-controlled", "hyperglycaemic", "high-variability"]
- **Dysglycaemia prediction:** [ROC curves; table of AUROC / sensitivity / specificity per model and horizon on the test set]

## 4 Discussion

**Exercise lowers glucose robustly.** Exercise is the clearest effect in our data. Glucose falls by about 30–40 mg/dL within one hour of exercise onset. This is consistent with the known physiology: muscle contraction increases glucose uptake partly independently of insulin, and it increases insulin sensitivity [4]. The effect persists after excluding meals and boluses and after matching on clock time and starting glucose, so it is unlikely to be an artefact of those factors. Clinically, this matters for hypoglycaemia prevention. A drop of this size starting from a normal glucose level (about 100 mg/dL) brings the patient close to the hypoglycaemic threshold. Exercise status should therefore be an important input for the dysglycaemia predictor in Part II [PART II – TODO: confirm with feature importance].

**Effects differ strongly between patients.** H1 shows that a day–night effect exists within individual patients, but in opposite directions:

- Subject 559 runs markedly lower at night.
- Subject 570 runs about 30 mg/dL higher at night, with a night-time mean above 180 mg/dL. This suggests insufficient overnight basal insulin or a pronounced dawn phenomenon.

Pooled across patients, these effects cancel. The same heterogeneity appears in H3, where subject 563 shows no exercise effect at all. Two conclusions follow:

1. Population-level averages can hide clinically relevant patient-level patterns, so glucose dynamics should be analysed and modelled per patient. This motivates the subject-specific calibration in Part III.
2. In a study with only six patients, a non-significant across-subject result is weak evidence. The across-subject test cannot reach p < 0.031 even if every patient shows the same effect.

**Absence of a weekend effect.** We found no weekend effect (H2). However, failing to reject H₀ is not evidence that the effect is absent. With about 11 weekend days per subject, the tests have low power, so a type II error is plausible. Weekday/weekend can probably be omitted as a predictive feature, but we cannot rule out small effects.

**Methodological choices.** Two choices mattered:

- **Aggregating before testing.** This was essential. Tests on raw 5-min readings would have produced extremely small p-values even for negligible effects, because thousands of correlated readings would be treated as independent.
- **Choice of correction.** Bonferroni versus Benjamini–Hochberg changed the conclusion for two subject-level findings (563 in H1, 570 in H3). We report both, because the question here is one of confirmatory single findings (where FWER control is appropriate) rather than screening (where FDR control is sufficient).

[PART II – TODO: discuss day phenotypes (do clusters separate patients or day types?), whether PCA helped, and the prediction trade-off between sensitivity and false alarms: missing a hypo is worse than a false alarm, so the threshold should favour sensitivity.]

## 5 Limitations

- **Small cohort.** There are six patients with about six weeks of training data each. Across-subject tests have low power, and the results may not generalise to other T1D populations (e.g. children, or patients on multiple daily injections).
- **Self-reported context.** Exercise, sleep, meals and stress are self-reported. Onset times may be inaccurate, and some events are probably missing. This adds noise and may bias H3 towards zero.
- **Residual confounding.** H3 does not account for exercise type or intensity, pre-exercise insulin reduction, or unrecorded snacks. H1 uses a fixed clock-time definition of night rather than actual sleep periods.
- **Missing data.** Days and windows with less than 70 % CGM coverage were excluded. If sensor gaps are not random (e.g. dropouts during activity or at night), this exclusion may bias the results.
- **CGM measurement.** CGM measures interstitial rather than blood glucose. It lags blood glucose by about 5–15 min and is less accurate in the hypoglycaemic range, which affects both the exercise windows and hypoglycaemia labels.
- **Date shifting.** The weekday structure of the shifted dates is stated to be preserved, but we cannot verify this independently.
- [PART II – TODO: limitations of the prediction model, e.g. class imbalance, a short test period, per-patient vs. pooled training, no external validation.]

## References

1. Marling C, Bunescu R. The OhioT1DM Dataset for Blood Glucose Level Prediction: Update 2020. *CEUR Workshop Proc.* 2020;2675:71–74.
2. Battelino T, Danne T, Bergenstal RM, et al. Clinical targets for continuous glucose monitoring data interpretation: recommendations from the International Consensus on Time in Range. *Diabetes Care.* 2019;42(8):1593–1603.
3. Mouton R. OhioT1DM dataset (XML files). Kaggle. https://www.kaggle.com/datasets/ryanmouton/ohiot1dm
4. Riddell MC, Gallen IW, Smart CE, et al. Exercise management in type 1 diabetes: a consensus statement. *Lancet Diabetes Endocrinol.* 2017;5(5):377–390.
