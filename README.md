# The Glucose Puzzle

Group project for **Systems Biology (WS 26/27)**: statistical, data-driven and mechanistic analysis of continuous glucose monitoring (CGM) data from people with type 1 diabetes, using the OhioT1DM dataset.

| Part | Content | Due | Status |
|---|---|---|---|
| I | Statistical hypothesis testing | 23.12.26 | Done |
| II | Data-driven analysis (missing data, features, PCA, day clustering, dysglycaemia prediction) | 23.12.26 | To do |
| III | Mechanistic modelling (Bergman minimal model) | 27.01.27 | To do |

## Repository layout

```
part1_hypotheses.py      Part I analysis script (H1–H3)
part1_output/            Result tables (results.md) and figures
report/report_draft.md   Full report draft (Parts I & II), Part II marked TODO
report/part1_report_draft.md  Part I Methods/Results text on its own
data/                    Put the CSV files here (not included, see below)
```

## Part I in brief

Three a priori hypotheses, tested per subject on day-level or event-level aggregates (raw 5-min CGM readings are autocorrelated, so they are not treated as independent samples). Tests are limited to those taught in the course: Wilcoxon signed-rank and rank-sum as primary tests, t-test and Kolmogorov–Smirnov as robustness checks, Lilliefors and Jarque–Bera for normality, Bonferroni and Benjamini–Hochberg for multiple testing.

| Hypothesis | Result |
|---|---|
| H1: mean glucose differs day vs. night | Significant in single subjects, in opposite directions (559 higher by day, 570 higher at night); not significant across subjects (p = 0.31) |
| H2: daily mean differs weekend vs. weekday | Not significant (across subjects p = 0.56) |
| H3: glucose falls after exercise vs. matched controls | Median 60-min change −31.5 vs. −10.8 mg/dL after excluding meals and boluses, p < 0.001 |

Full tables are in [`part1_output/results.md`](part1_output/results.md).

## Data

The analysis uses per-subject CSV files derived from the [OhioT1DM dataset](https://www.kaggle.com/datasets/ryanmouton/ohiot1dm) (Marling & Bunescu, 2020), resampled to a 5-minute grid. The data are **not included** in this repository: OhioT1DM is distributed under a data use agreement that does not allow redistribution. Place the course-provided files (`559-ws-training.csv`, `559-ws-testing.csv`, …) in `data/`.

## Running

```bash
pip install -r requirements.txt
python part1_hypotheses.py data part1_output
```

Only the `*-ws-training.csv` files are used in Part I; the test files are kept for evaluating the Part II prediction model.

## Reference

Marling C, Bunescu R. The OhioT1DM Dataset for Blood Glucose Level Prediction: Update 2020. *CEUR Workshop Proc.* 2020;2675:71–74.
