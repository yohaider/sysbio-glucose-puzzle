# Part I — Statistical Analysis (draft text)

## Methods

### Data and unit of analysis
We used the training files of all six OhioT1DM subjects (559, 563, 570, 575, 588, 591), about six weeks per subject on a 5-minute grid. The test files were kept for the prediction task in Part II. Only the CGM signal was analysed. Missing CGM values were not imputed in this part; they were left out of the window averages described below.

Consecutive CGM readings are strongly autocorrelated. Treating individual 5-minute readings as independent samples would violate the independence assumption of every test used and would greatly underestimate p-values. We therefore aggregated the data into independent units before testing. The unit was one value per calendar day for H1 and H2, and one value per exercise bout or control window for H3. A day or window was included only if at least 70 % of its expected CGM readings were present.

### Hypotheses
All three hypotheses were defined *a priori*:

- **H1 (day vs. night).** Mean glucose differs between night (00:00–05:59) and day (06:00–23:59).
  H₀: the day–night difference in mean glucose is due to chance.
- **H2 (weekend vs. weekday).** Daily mean glucose differs between weekend days (Saturday, Sunday) and weekdays.
  H₀: weekend and weekday daily means come from the same distribution.
- **H3 (exercise).** Glucose falls more in the 60 min after the start of exercise than in comparable windows without exercise.
  H₀: the 60-min glucose change after exercise onset does not differ from that in control windows.

### Test selection
Before choosing between parametric and rank-based tests, we checked normality with the Lilliefors and Jarque–Bera tests. Some groups were clearly non-normal (e.g., the H1 day–night differences of subject 559, Lilliefors p = 0.001). Some groups were small (10–12 weekend days per subject). We also inspected density histograms with kernel density estimates (KDEs) for the H1 paired differences and H2 weekday/weekend daily means (Figs. 4–5). These are descriptive visualizations; the KDE for a small weekend sample should be interpreted cautiously. Rank-based tests make no assumption about the noise distribution and are more stable, so we used them as the primary tests:

- **H1** has a paired design, because each calendar day yields both a night mean and a day mean. We used the **Wilcoxon signed-rank test**.
- **H2** and **H3** compare independent groups. We used the **Wilcoxon rank-sum test**.

As a robustness check we also report the t-test (paired for H1, two-sample for H2 and H3). For H2 and H3 we additionally report the two-sample Kolmogorov–Smirnov (KS) test, which compares whole distributions rather than location only.

### H3 window construction
Exercise onsets were taken as the first 5-min bin of each period flagged as exercise. For each onset, the baseline was the mean CGM over the 10 min before and at onset (3 bins). The outcome Δ was the mean CGM around +60 min (3 bins) minus that baseline.

For each bout, control windows were selected from the same subject. A control window had to meet all of these conditions:

1. It started at the same clock time (±30 min) on a different day, so that diurnal effects are matched.
2. It had no exercise within ±2 h.
3. Its starting glucose was within ±20 mg/dL of the bout's starting glucose.

Condition 3 limits regression-to-the-mean bias, because windows that start high tend to fall regardless of exercise. Carbohydrate intake and bolus insulin also lower or raise glucose. We therefore repeated the analysis excluding every window, exercise or control, with a meal or bolus between −30 and +60 min.

### Multiple testing
Each hypothesis was tested separately in each of the six subjects, which gives six tests per hypothesis. We corrected these p-values with **Bonferroni** (family-wise error rate, α_c = α/6) and with **Benjamini–Hochberg** (false discovery rate), both at α = 0.05.

To ask whether an effect was consistent *across* patients, we applied a Wilcoxon signed-rank test to the six per-subject median effects, treating each subject as one independent unit. With n = 6, the smallest attainable two-sided p-value of this test is 0.031. It is reached only if all six subjects show an effect in the same direction.

## Results

### H1 — Day vs. night
Data from 223 subject-days were included (Table 1, Fig. 1).

- **Subject 559:** day-time glucose was significantly higher than night-time glucose (median difference +47.7 mg/dL, p = 0.002). This remained significant under both Bonferroni and Benjamini–Hochberg correction (p_adj = 0.012).
- **Subject 563:** day-time glucose was higher by a median of +21.2 mg/dL. This was significant under BH (p_adj = 0.039) but not under Bonferroni (p_adj = 0.078).
- **Subject 570:** the effect was reversed, with glucose higher at night (−28.7 mg/dL, uncorrected p = 0.044). This did not survive either correction.
- **Remaining subjects:** no difference was found.

Because the direction of the effect differs between subjects, the across-subject test was not significant (p = 0.31). Paired t-tests gave the same conclusions.

**Table 1.** H1: night (00–06 h) vs. day (06–24 h), paired by calendar day. Δ = day − night.

| Subject | Days | Night mean (mg/dL) | Day mean (mg/dL) | Median Δ (mg/dL) | p (signed-rank) | p Bonferroni | p BH |
|---|---|---|---|---|---|---|---|
| 559 | 32 | 139.0 | 169.4 | +47.7 | 0.002 | **0.012** | **0.012** |
| 563 | 40 | 135.4 | 151.6 | +21.2 | 0.013 | 0.078 | **0.039** |
| 570 | 35 | 201.8 | 183.8 | −28.7 | 0.044 | 0.263 | 0.088 |
| 575 | 38 | 139.2 | 142.3 | +9.1 | 0.464 | 1.000 | 0.696 |
| 588 | 43 | 164.3 | 166.5 | +6.0 | 0.663 | 1.000 | 0.795 |
| 591 | 35 | 155.3 | 154.3 | +4.4 | 0.942 | 1.000 | 0.942 |

*Fig. 1 (h1_day_night.png): Distribution of night-time (blue) and day-time (orange) mean CGM per calendar day for each subject.*

### H2 — Weekend vs. weekday
Data from 238 complete days were included (10–12 weekend days per subject).

- After correction, no subject showed a significant weekend effect (Table 2, Fig. 2), and the across-subject test was not significant (p = 0.56).
- Subject 570 is the only borderline case: weekday glucose was higher by about 22 mg/dL (rank-sum p = 0.063). The two-sample t-test gives p = 0.038 before correction. This illustrates how the t-test, with its normality assumption, can overstate significance relative to the rank-based test.

**Table 2.** H2: daily mean CGM on weekend vs. weekday days.

| Subject | Weekend days | Weekday days | Weekend mean (mg/dL) | Weekday mean (mg/dL) | p (rank-sum) | p t-test | p KS | p Bonferroni | p BH |
|---|---|---|---|---|---|---|---|---|---|
| 559 | 12 | 26 | 159.2 | 164.8 | 0.754 | 0.572 | 0.241 | 1.000 | 0.964 |
| 563 | 11 | 29 | 144.6 | 148.5 | 0.964 | 0.611 | 0.950 | 1.000 | 0.964 |
| 570 | 12 | 28 | 172.7 | 194.4 | 0.063 | 0.038 | 0.097 | 0.378 | 0.378 |
| 575 | 11 | 28 | 151.3 | 137.5 | 0.224 | 0.159 | 0.124 | 1.000 | 0.671 |
| 588 | 12 | 32 | 170.4 | 163.7 | 0.445 | 0.504 | 0.303 | 1.000 | 0.890 |
| 591 | 10 | 27 | 157.3 | 154.7 | 0.891 | 0.812 | 0.487 | 1.000 | 0.964 |

*Fig. 2 (h2_weekend.png): Daily mean CGM on weekdays (grey) and weekend days (green) for each subject.*

### H3 — Exercise
We identified 118 exercise bouts with complete CGM coverage, together with 541 matched control windows.

- **All windows.** Glucose fell by a median of 38.0 mg/dL in the hour after exercise onset, compared with +0.7 mg/dL in control windows (rank-sum p < 0.001; t-test and KS p < 0.001; Fig. 3). In this full set, exercise windows still started slightly higher than controls (median 174 vs. 160 mg/dL, p = 0.005).
- **No meal or bolus in the window (primary result).** After excluding windows with a meal or bolus, starting glucose was balanced between groups (171 vs. 163 mg/dL, p = 0.32). The exercise effect remained highly significant: median change −31.5 mg/dL after exercise vs. −10.8 mg/dL in controls (74 vs. 268 windows; rank-sum, t-test and KS all p < 0.001).
- **Per subject** (Table 3):
  - The drop was significant after Bonferroni correction for subjects 559, 588 and 591, with median differences to control of −47 to −65 mg/dL.
  - Subject 570 was significant under BH only.
  - Subjects 563 and 575 showed no effect; subject 575 had only five bouts.
- **Across subjects.** Five of six subjects showed a drop. The across-subject signed-rank test gave p = 0.062, close to the minimum attainable value of 0.031 for n = 6.

**Table 3.** H3: 60-min CGM change after exercise onset vs. matched control windows (all windows). Δ = exercise median − control median.

| Subject | Bouts | Controls | Median change, exercise (mg/dL) | Median change, control (mg/dL) | Δ (mg/dL) | p (rank-sum) | p Bonferroni | p BH |
|---|---|---|---|---|---|---|---|---|
| 559 | 18 | 69 | −52.3 | +12.7 | −65.0 | 0.002 | **0.013** | **0.004** |
| 563 | 15 | 96 | +8.3 | +7.0 | +1.3 | 0.474 | 1.000 | 0.569 |
| 570 | 22 | 118 | −33.3 | −9.0 | −24.3 | 0.013 | 0.076 | **0.019** |
| 575 | 5 | 52 | −7.0 | +2.8 | −9.8 | 0.944 | 1.000 | 0.944 |
| 588 | 36 | 72 | −54.5 | −7.3 | −47.2 | <0.001 | **<0.001** | **<0.001** |
| 591 | 22 | 134 | −45.0 | +5.0 | −50.0 | <0.001 | **<0.001** | **<0.001** |

*Fig. 3 (h3_exercise.png): 60-min CGM change in matched control windows (grey) and after exercise onset (red). Each dot is one exercise bout. Dashed line: no change.*

*Fig. 4 (h1_day_night_density.png): Density histograms (bars) and KDE curves for per-day day–night differences by subject. The dashed line marks zero difference.*

*Fig. 5 (h2_weekday_weekend_density.png): Overlaid density histograms (bars) and KDE curves for weekday (grey) and weekend (green) daily mean glucose, by subject.*

## Discussion points (for the Discussion section)

- **Exercise.** H3 is the clearest result and fits the known physiology: muscle glucose uptake increases during exercise, partly independently of insulin. The effect survives meal/bolus exclusion and baseline matching, so it is unlikely to be explained by those factors alone.
- **Day vs. night.** H1 shows strong differences between patients. A day–night effect exists in individual patients, but in opposite directions: subject 559 runs low at night, while subject 570 runs high at night, suggesting the overnight basal insulin may be insufficient. The effects cancel when pooled. This supports analysing glucose dynamics per patient rather than only at population level, which is also relevant for the subject-specific calibration in Part III.
- **Weekend vs. weekday.** The H2 null result does not prove that weekends have no effect: absence of evidence is not evidence of absence. With about 11 weekend days per subject, the test has low power, so a type II error is plausible.
- **Choice of correction.** Bonferroni versus BH matters at this sample size. Subjects 563 (H1) and 570 (H3) are significant under FDR control but not under FWER control.

## Limitations (for the Limitations section)

- **Sample size.** There are only six subjects and about six weeks per subject. The across-subject tests have low power (minimum attainable p = 0.031).
- **Self-reported labels.** Exercise and sleep labels are self-reported, so bout start times and missed bouts add noise.
- **Fixed day/night boundary.** Day and night were defined by clock time (00–06 h), not by recorded sleep, and individual sleep schedules vary.
- **Residual confounding in H3.** Unrecorded snacks, reduced pre-exercise insulin and exercise intensity were not modelled.
- **Missing CGM data.** Days or windows with less than 70 % CGM coverage were excluded. If gaps are not random, for example sensor dropouts during activity, this could bias the results.
- **Shifted dates.** Calendar dates in the dataset are shifted for privacy. The weekday/weekend structure is stated to be preserved, but this cannot be verified independently.
