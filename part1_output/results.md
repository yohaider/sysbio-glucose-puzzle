# Part I results (training data, 6 subjects)

alpha = 0.05; per-subject p-values corrected over 6 tests (p_bonf = Bonferroni, p_BH = Benjamini-Hochberg).
normal_*_p: Lilliefors p-value (small = NOT normal -> rank test).

## H1: night (00-06h) vs day (06-24h)

Primary test: Wilcoxon signed-rank (paired by calendar day). diff = day - night.

|   subject |   n_days |   night_mean |   day_mean |   median_diff |   normal_lillie_p |   normal_jb_p |      p |   p_paired_t |   p_bonf |   p_BH |
|----------:|---------:|-------------:|-----------:|--------------:|------------------:|--------------:|-------:|-------------:|---------:|-------:|
|       559 |       32 |      138.979 |    169.365 |       47.662  |            0.0011 |        0.0046 | 0.0021 |       0.0044 |   0.0124 | 0.0124 |
|       563 |       40 |      135.428 |    151.573 |       21.1861 |            0.3103 |        0.31   | 0.013  |       0.0125 |   0.0782 | 0.0391 |
|       570 |       35 |      201.805 |    183.8   |      -28.6759 |            0.1869 |        0.2815 | 0.0438 |       0.0411 |   0.263  | 0.0877 |
|       575 |       38 |      139.192 |    142.258 |        9.0905 |            0.5869 |        0.5437 | 0.4639 |       0.5941 |   1      | 0.6958 |
|       588 |       43 |      164.299 |    166.512 |        6.0231 |            0.5328 |        0.6492 | 0.6625 |       0.7049 |   1      | 0.795  |
|       591 |       35 |      155.261 |    154.329 |        4.4487 |            0.7684 |        0.648  | 0.942  |       0.9135 |   1      | 0.942  |

**Across subjects** (signed-rank on 6 median differences): p = 0.312

## H2: weekend vs weekday daily mean

Primary test: Wilcoxon rank-sum (unpaired).

|   subject |   n_weekend |   n_weekday |   weekend_mean |   weekday_mean |   median_diff |   normal_we_p |   normal_wd_p |      p |    p_t |   p_KS |   p_bonf |   p_BH |
|----------:|------------:|------------:|---------------:|---------------:|--------------:|--------------:|--------------:|-------:|-------:|-------:|---------:|-------:|
|       559 |          12 |          26 |        159.151 |        164.841 |       11.115  |        0.0946 |        0.2512 | 0.7535 | 0.572  | 0.2408 |   1      | 0.9638 |
|       563 |          11 |          29 |        144.586 |        148.517 |        6.2539 |        0.4527 |        0.1606 | 0.9638 | 0.6108 | 0.9499 |   1      | 0.9638 |
|       570 |          12 |          28 |        172.707 |        194.415 |      -23.5859 |        0.7067 |        0.6207 | 0.063  | 0.0381 | 0.097  |   0.3778 | 0.3778 |
|       575 |          11 |          28 |        151.307 |        137.486 |        5.8809 |        0.1336 |        0.3485 | 0.2235 | 0.1592 | 0.124  |   1      | 0.6706 |
|       588 |          12 |          32 |        170.363 |        163.715 |       18.1701 |        0.7508 |        0.3181 | 0.4447 | 0.504  | 0.3026 |   1      | 0.8895 |
|       591 |          10 |          27 |        157.344 |        154.722 |       -3.0553 |        0.7168 |        0.6627 | 0.8912 | 0.8115 | 0.4868 |   1      | 0.9638 |

**Across subjects** (signed-rank on 6 median differences): p = 0.562

## H3: 60-min CGM change after exercise start vs matched controls

Primary test: Wilcoxon rank-sum. Controls matched on subject, clock time (+-30 min) and starting glucose (+-20 mg/dL).

- **all windows**: n_ex=118, n_ctrl=541; median change -38.0 (exercise) vs 0.7 (control) mg/dL; baseline 174 vs 160 (rank-sum p = 0.005); exercise deltas normal? Lilliefors p = 0.609; **rank-sum p = <0.001**, t-test p = <0.001, KS p = <0.001
- **no meal/bolus in window**: n_ex=74, n_ctrl=268; median change -31.5 (exercise) vs -10.8 (control) mg/dL; baseline 171 vs 163 (rank-sum p = 0.324); exercise deltas normal? Lilliefors p = 0.811; **rank-sum p = <0.001**, t-test p = <0.001, KS p = <0.001

Per subject (rank-sum, all windows):

|   subject |   n_ex |   n_ctrl |   med_ex |   med_ctrl |   median_diff |      p |   p_bonf |   p_BH |
|----------:|-------:|---------:|---------:|-----------:|--------------:|-------:|---------:|-------:|
|       559 |     18 |       69 | -52.3333 |    12.6667 |      -65      | 0.0021 |   0.0128 | 0.0043 |
|       563 |     15 |       96 |   8.3333 |     7      |        1.3333 | 0.474  |   1      | 0.5688 |
|       570 |     22 |      118 | -33.3333 |    -9      |      -24.3333 | 0.0126 |   0.0759 | 0.019  |
|       575 |      5 |       52 |  -7      |     2.8333 |       -9.8333 | 0.9438 |   1      | 0.9438 |
|       588 |     36 |       72 | -54.5    |    -7.3333 |      -47.1667 | 0      |   0      | 0      |
|       591 |     22 |      134 | -45      |     5      |      -50      | 0      |   0      | 0      |

**Across subjects** (signed-rank on 6 median differences): p = 0.062
