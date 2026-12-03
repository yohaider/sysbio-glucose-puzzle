"""
Glucose Puzzle - Part I: statistical hypothesis tests.

Only methods from Seminar 3 / Lab 3 are used:
  normality checks : Lilliefors, Jarque-Bera
  paired data      : Wilcoxon signed-rank  (paired t-test shown for comparison)
  unpaired data    : Wilcoxon rank-sum     (two-sample t-test and
                                            Kolmogorov-Smirnov for comparison)
  multiple testing : Bonferroni (FWER) and Benjamini-Hochberg (FDR)

H1  Mean glucose differs between night (00:00-06:00) and day (06:00-24:00).
H2  Daily mean glucose differs between weekend and weekday days.
H3  Glucose falls more in the 60 min after exercise starts than in matched
    non-exercise control windows.

Unit of analysis: CGM readings 5 min apart are strongly autocorrelated, so
testing raw readings would violate the independence assumption of every test
above and give far too small p-values. We therefore aggregate first: one value
per day (H1, H2) or per exercise bout / control window (H3).

Two levels per hypothesis:
  * per subject: one test per subject (6 tests) -> Bonferroni and BH;
  * across subjects: Wilcoxon signed-rank on the 6 per-subject effects
    (each subject = one independent unit), answering "is the effect
    consistent across patients?".

Usage:  python part1_hypotheses.py <data_dir> [out_dir]
Only the *training* files are used; the test files are kept for Part II.
"""
import sys
import glob
import os
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from statsmodels.stats.diagnostic import lilliefors

warnings.filterwarnings("ignore")
DATA_DIR = sys.argv[1]
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else "part1_output"
os.makedirs(OUT_DIR, exist_ok=True)

ALPHA = 0.05
MIN_COVERAGE = 0.70        # a window needs >=70% of its CGM readings present
NIGHT_END_H = 6            # night = 00:00-05:59
EX_HORIZON = 12            # 12 bins = 60 min after exercise start
CTRL_EXCLUSION = 24        # no exercise within +-2 h of a control window
CTRL_TOL_MIN = 30          # control start within +-30 min clock time of bout
BASE_TOL = 20              # control baseline within +-20 mg/dL of bout baseline


# ---------------------------------------------------------------- helpers
def load():
    frames = []
    for f in sorted(glob.glob(os.path.join(DATA_DIR, "*-ws-training.csv"))):
        d = pd.read_csv(f, parse_dates=["datetime"])
        d["subject"] = os.path.basename(f).split("-")[0]
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    d["date"] = d.datetime.dt.normalize()
    d["hour"] = d.datetime.dt.hour
    d["minute_of_day"] = d.hour * 60 + d.datetime.dt.minute
    for c in ["exercise_flag", "carbs", "bolus"]:
        d[c] = d[c].fillna(0)
    return d


def bonferroni(p):
    """Adjusted p = min(1, N*p)  <=>  compare raw p to alpha/N (Seminar 3)."""
    p = np.asarray(p, float)
    return np.minimum(1.0, len(p) * p)


def benjamini_hochberg(p):
    """BH-adjusted p-values: sort, scale p_(m) by N/m, enforce monotonicity.
    p_adj <= alpha  <=>  p_(m) <= (m/N)*alpha for the largest such m."""
    p = np.asarray(p, float)
    n = len(p)
    order = np.argsort(p)
    scaled = p[order] * n / np.arange(1, n + 1)
    scaled = np.minimum.accumulate(scaled[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(1.0, scaled)
    return out


def normality(x):
    """Lilliefors and Jarque-Bera p-values (H0: data are normal)."""
    x = np.asarray(x, float)
    return lilliefors(x, dist="norm")[1], stats.jarque_bera(x).pvalue


def add_corrections(res, col="p"):
    res["p_bonf"] = bonferroni(res[col])
    res["p_BH"] = benjamini_hochberg(res[col])
    return res


def fmt_p(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def paired_boxplot(groups, labels, colors, ylabel, title, fname):
    fig, ax = plt.subplots(figsize=(7, 4))
    data, pos = [], []
    for i, pair in enumerate(groups):
        data += pair
        pos += [i * 3, i * 3 + 1]
    bp = ax.boxplot(data, positions=pos, widths=0.8, patch_artist=True,
                    showfliers=False)
    for j, b in enumerate(bp["boxes"]):
        b.set_facecolor(colors[j % 2])
    ax.set_xticks([i * 3 + 0.5 for i in range(len(labels))], labels)
    ax.set_xlabel("Subject")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, fname), dpi=200)
    plt.close(fig)


def density_hist_kde(ax, values, bins, color, label):
    values = np.asarray(values, dtype=float)
    ax.hist(values, bins=bins, density=True, color=color, alpha=0.3)
    kde = stats.gaussian_kde(values)
    bandwidth = np.sqrt(kde.covariance[0, 0])
    grid = np.linspace(values.min() - 3 * bandwidth,
                       values.max() + 3 * bandwidth, 200)
    ax.plot(grid, kde(grid), color=color, lw=1.8, label=label)


# ---------------------------------------------------------------- H1
def h1_day_night(d):
    """Paired design: each calendar day gives a night mean and a day mean."""
    d = d.assign(period=np.where(d.hour < NIGHT_END_H, "night", "day"))
    agg = (d.groupby(["subject", "date", "period"]).CGM
           .agg(mean="mean", n="count").reset_index())
    expected = {"night": NIGHT_END_H * 12, "day": (24 - NIGHT_END_H) * 12}
    agg = agg[agg.n / agg.period.map(expected) >= MIN_COVERAGE]
    wide = (agg.pivot_table(index=["subject", "date"], columns="period",
                            values="mean").dropna().reset_index())
    wide["diff"] = wide.day - wide.night

    rows = []
    for sid, s in wide.groupby("subject"):
        p_lf, p_jb = normality(s["diff"])
        rows.append(dict(
            subject=sid, n_days=len(s),
            night_mean=s.night.mean(), day_mean=s.day.mean(),
            median_diff=s["diff"].median(),
            normal_lillie_p=p_lf, normal_jb_p=p_jb,
            p=stats.wilcoxon(s.day, s.night).pvalue,          # signed-rank
            p_paired_t=stats.ttest_rel(s.day, s.night).pvalue))
    res = add_corrections(pd.DataFrame(rows))

    across = stats.wilcoxon(res.median_diff)                 # n = 6 subjects
    paired_boxplot([[s.night, s.day] for _, s in wide.groupby("subject")],
                   sorted(wide.subject.unique()), ["#4a6fa5", "#e8a33d"],
                   "Mean CGM per window (mg/dL)",
                   "H1: night (00-06h, blue) vs day (06-24h, orange)",
                   "h1_day_night.png")
    subjects = sorted(wide.subject.unique())
    fig, axes = plt.subplots(2, 3, figsize=(11, 7), squeeze=False)
    for ax, sid in zip(axes.flat, subjects):
        values = wide.loc[wide.subject == sid, "diff"].to_numpy()
        bins = np.histogram_bin_edges(values, bins="auto")
        density_hist_kde(ax, values, bins, "#4a6fa5", "KDE")
        ax.axvline(0, color="k", lw=0.7, ls="--")
        ax.set_title(f"Subject {sid}")
        ax.set_xlabel("Day - night difference (mg/dL)")
        ax.set_ylabel("Probability density")
        ax.legend(fontsize=8)
    fig.suptitle("H1: Density of daily day-night differences")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(OUT_DIR, "h1_day_night_density.png"), dpi=200)
    plt.close(fig)
    return res, across


# ---------------------------------------------------------------- H2
def h2_weekend(d):
    """Unpaired design: weekend days vs weekday days, one mean per day."""
    daily = (d.groupby(["subject", "date"]).CGM
             .agg(mean="mean", n="count").reset_index())
    daily = daily[daily.n / 288 >= MIN_COVERAGE]
    daily["weekend"] = daily.date.dt.dayofweek >= 5

    rows = []
    for sid, s in daily.groupby("subject"):
        we, wd = s[s.weekend]["mean"], s[~s.weekend]["mean"]
        rows.append(dict(
            subject=sid, n_weekend=len(we), n_weekday=len(wd),
            weekend_mean=we.mean(), weekday_mean=wd.mean(),
            median_diff=we.median() - wd.median(),
            normal_we_p=normality(we)[0], normal_wd_p=normality(wd)[0],
            p=stats.ranksums(we, wd).pvalue,                  # rank-sum
            p_t=stats.ttest_ind(we, wd, equal_var=False).pvalue,
            p_KS=stats.ks_2samp(we, wd).pvalue))
    res = add_corrections(pd.DataFrame(rows))

    across = stats.wilcoxon(res.median_diff)
    paired_boxplot([[s[~s.weekend]["mean"], s[s.weekend]["mean"]]
                    for _, s in daily.groupby("subject")],
                   sorted(daily.subject.unique()), ["#9aa5b1", "#6a994e"],
                   "Daily mean CGM (mg/dL)",
                   "H2: weekday (grey) vs weekend (green)", "h2_weekend.png")
    subjects = sorted(daily.subject.unique())
    fig, axes = plt.subplots(2, 3, figsize=(11, 7), squeeze=False)
    for ax, sid in zip(axes.flat, subjects):
        s = daily[daily.subject == sid]
        wd, we = s[~s.weekend]["mean"], s[s.weekend]["mean"]
        bins = np.histogram_bin_edges(np.concatenate([wd, we]), bins="auto")
        density_hist_kde(ax, wd, bins, "#9aa5b1", "Weekday KDE")
        density_hist_kde(ax, we, bins, "#6a994e", "Weekend KDE")
        ax.set_title(f"Subject {sid}")
        ax.set_xlabel("Daily mean CGM (mg/dL)")
        ax.set_ylabel("Probability density")
        ax.legend(fontsize=8)
    fig.suptitle("H2: Weekday and weekend daily mean density")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(OUT_DIR, "h2_weekday_weekend_density.png"), dpi=200)
    plt.close(fig)
    return res, across


# ---------------------------------------------------------------- H3
def window_stats(s, i):
    """Baseline (mean of bins -2..0) and 60-min change (bins 11..13 - base)."""
    if i - 2 < 0 or i + EX_HORIZON + 1 >= len(s):
        return np.nan, np.nan
    base = s.CGM.iloc[i - 2:i + 1].mean()
    end = s.CGM.iloc[i + EX_HORIZON - 1:i + EX_HORIZON + 2].mean()
    return base, end - base


def meal_or_bolus(s, i):
    """Any carbs or bolus between -30 min and +60 min of the window start."""
    lo, hi = max(i - 6, 0), min(i + EX_HORIZON + 1, len(s))
    return bool((s.carbs.iloc[lo:hi] > 0).any() or
                (s.bolus.iloc[lo:hi] > 0).any())


def h3_exercise(d):
    """Unpaired design: exercise windows vs control windows.
    Controls are matched by DESIGN (no regression model needed):
      same subject, same clock time (+-30 min), another day,
      no exercise within +-2 h, and similar starting glucose (+-20 mg/dL).
    Matching on starting glucose removes regression-to-the-mean bias:
    a window that starts high tends to fall regardless of exercise."""
    rows = []
    for sid, s in d.groupby("subject"):
        s = s.sort_values("datetime").reset_index(drop=True)
        ex = s.exercise_flag > 0
        starts = np.where(ex & ~ex.shift(fill_value=False))[0]
        near_ex = (ex.rolling(2 * CTRL_EXCLUSION + 1, center=True,
                              min_periods=1).max().astype(bool))
        for i in starts:
            base, delta = window_stats(s, i)
            if np.isnan(delta):
                continue
            rows.append(dict(subject=sid, group="exercise", idx=i, base=base,
                             delta=delta, meal=meal_or_bolus(s, i)))
            mod = s.minute_of_day.iloc[i]
            cand = np.where((~near_ex) &
                            ((s.minute_of_day - mod).abs() <= CTRL_TOL_MIN) &
                            (s.date != s.date.iloc[i]))[0]
            cdf = s.iloc[cand].assign(idx=cand,
                                      gap=(s.minute_of_day.iloc[cand] - mod).abs())
            for idx in cdf.sort_values("gap").groupby("date").idx.first():
                cb, cd = window_stats(s, idx)
                if np.isnan(cd) or abs(cb - base) > BASE_TOL:
                    continue
                rows.append(dict(subject=sid, group="control", idx=idx,
                                 base=cb, delta=cd,
                                 meal=meal_or_bolus(s, idx)))
    w = (pd.DataFrame(rows)
         .drop_duplicates(subset=["subject", "group", "idx"]))

    pooled = {}
    for label, sub in [("all windows", w),
                       ("no meal/bolus in window", w[~w.meal])]:
        e = sub[sub.group == "exercise"]
        c = sub[sub.group == "control"]
        pooled[label] = dict(
            n_ex=len(e), n_ctrl=len(c),
            med_ex=e.delta.median(), med_ctrl=c.delta.median(),
            base_ex=e.base.median(), base_ctrl=c.base.median(),
            p_base=stats.ranksums(e.base, c.base).pvalue,   # matching check
            normal_ex_p=normality(e.delta)[0],
            p_ranksum=stats.ranksums(e.delta, c.delta).pvalue,
            p_t=stats.ttest_ind(e.delta, c.delta, equal_var=False).pvalue,
            p_KS=stats.ks_2samp(e.delta, c.delta).pvalue)

    rows = []
    for sid, s in w.groupby("subject"):
        e, c = s[s.group == "exercise"].delta, s[s.group == "control"].delta
        rows.append(dict(subject=sid, n_ex=len(e), n_ctrl=len(c),
                         med_ex=e.median(), med_ctrl=c.median(),
                         median_diff=e.median() - c.median(),
                         p=stats.ranksums(e, c).pvalue))
    per_sub = add_corrections(pd.DataFrame(rows))
    across = stats.wilcoxon(per_sub.median_diff)

    fig, ax = plt.subplots(figsize=(5, 4))
    ex_d, ct_d = w[w.group == "exercise"].delta, w[w.group == "control"].delta
    bp = ax.boxplot([ct_d, ex_d], widths=0.6, patch_artist=True,
                    showfliers=False)
    for b, col in zip(bp["boxes"], ["#9aa5b1", "#c44e52"]):
        b.set_facecolor(col)
    jit = np.random.default_rng(0).normal(0, 0.06, len(ex_d))
    ax.scatter(2 + jit, ex_d, s=8, color="k", alpha=0.5, zorder=3)
    ax.axhline(0, color="k", lw=0.7, ls="--")
    ax.set_xticks([1, 2], [f"matched control\n(n={len(ct_d)})",
                           f"exercise\n(n={len(ex_d)})"])
    ax.set_ylabel("CGM change over 60 min (mg/dL)")
    ax.set_title("H3: glucose change after exercise start")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "h3_exercise.png"), dpi=200)
    plt.close(fig)
    return pooled, per_sub, across


# ---------------------------------------------------------------- main
def main():
    d = load()
    L = ["# Part I results (training data, 6 subjects)\n",
         f"alpha = {ALPHA}; per-subject p-values corrected over 6 tests "
         "(p_bonf = Bonferroni, p_BH = Benjamini-Hochberg).\n"
         "normal_*_p: Lilliefors p-value (small = NOT normal -> rank test).\n"]

    r1, a1 = h1_day_night(d)
    L += ["## H1: night (00-06h) vs day (06-24h)\n",
          "Primary test: Wilcoxon signed-rank (paired by calendar day). "
          "diff = day - night.\n",
          r1.round(4).to_markdown(index=False), "",
          f"**Across subjects** (signed-rank on 6 median differences): "
          f"p = {fmt_p(a1.pvalue)}\n"]

    r2, a2 = h2_weekend(d)
    L += ["## H2: weekend vs weekday daily mean\n",
          "Primary test: Wilcoxon rank-sum (unpaired).\n",
          r2.round(4).to_markdown(index=False), "",
          f"**Across subjects** (signed-rank on 6 median differences): "
          f"p = {fmt_p(a2.pvalue)}\n"]

    p3, s3, a3 = h3_exercise(d)
    L += ["## H3: 60-min CGM change after exercise start vs matched controls\n",
          "Primary test: Wilcoxon rank-sum. Controls matched on subject, "
          "clock time (+-30 min) and starting glucose (+-20 mg/dL).\n"]
    for k, v in p3.items():
        L.append(
            f"- **{k}**: n_ex={v['n_ex']}, n_ctrl={v['n_ctrl']}; median change "
            f"{v['med_ex']:.1f} (exercise) vs {v['med_ctrl']:.1f} (control) "
            f"mg/dL; baseline {v['base_ex']:.0f} vs {v['base_ctrl']:.0f} "
            f"(rank-sum p = {fmt_p(v['p_base'])}); exercise deltas normal? "
            f"Lilliefors p = {fmt_p(v['normal_ex_p'])}; "
            f"**rank-sum p = {fmt_p(v['p_ranksum'])}**, t-test p = "
            f"{fmt_p(v['p_t'])}, KS p = {fmt_p(v['p_KS'])}")
    L += ["", "Per subject (rank-sum, all windows):\n",
          s3.round(4).to_markdown(index=False), "",
          f"**Across subjects** (signed-rank on 6 median differences): "
          f"p = {fmt_p(a3.pvalue)}\n"]

    text = "\n".join(L)
    with open(os.path.join(OUT_DIR, "results.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
