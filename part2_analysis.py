"""Glucose Puzzle / Part II (compact version, reuses Part I).

Run from the repository root:
    python part2_analysis_short.py data part2_output

Requires the group's unchanged ``part1_hypotheses.py`` in the same folder.
Only the provided CSVs are read; test data NEVER train the transforms or models.
"""
import argparse
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score, silhouette_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED, LOW, HIGH = 42, 70, 180
CORE = ['cgm', 'lag_5', 'lag_15', 'lag_30', 'trend_15', 'mean_30',
        'hour_sin', 'hour_cos', 'weekend']
EXTRA = ['carbs_120', 'bolus_120', 'basal_rate', 'exercise_60',
         'sleep_flag', 'heart_rate', 'steps_30']


def load_data(folder):
    """Use teammate's load() for TRAIN, preserve raw CSVs for missingness."""
    from part1_hypotheses import load as load_part1  # requires CLI data_dir
    raw, data = {}, {}
    for path in sorted(folder.glob('*-ws-*.csv')):
        if path.name.count('-') != 2 or not path.name.endswith(('-training.csv', '-testing.csv')):
            continue
        sid, _, split_ext = path.name.split('-', 2)
        split = split_ext.removesuffix('.csv')
        d = pd.read_csv(path, parse_dates=['datetime']).sort_values('datetime').reset_index(drop=True)
        if d.datetime.isna().any() or d.datetime.duplicated().any():
            raise ValueError(f'Bad timestamps: {path.name}')
        if not (d.datetime.diff().iloc[1:] == pd.Timedelta(minutes=5)).all():
            raise ValueError(f'Non-5-minute time grid: {path.name}')
        raw[(sid, split)] = d
        if split == 'testing':
            data[(sid, split)] = d.assign(subject=sid)
    train = load_part1()  # training only; teammate fills event gaps with zero
    for sid, d in train.groupby('subject'):
        data[(str(sid), 'training')] = d.sort_values('datetime').reset_index(drop=True)
    train_ids = {s for s, sp in data if sp == 'training'}
    test_ids = {s for s, sp in data if sp == 'testing'}
    if len(train_ids) != 6 or train_ids != test_ids or len(raw) != 12:
        raise ValueError('Expected six matched train/test subject pairs (12 CSV files).')
    return data, raw


def save(df, out, file):
    df.to_csv(out / file, index=False)


def missingness(raw, out):
    rows = []
    for (sid, split), d in raw.items():
        for col in d.columns.drop('datetime'):
            bad = d[col].isna().to_numpy()
            changes = np.diff(np.r_[False, bad, False].astype(int))
            runs = np.where(changes == -1)[0] - np.where(changes == 1)[0]
            rows.append([sid, split, col, len(d), bad.mean()*100,
                         int(runs.max()*5) if runs.size else 0])
    df = pd.DataFrame(rows, columns=['subject','split','feature','rows',
                                     'missing_pct','max_gap_min'])
    save(df, out, 'missingness_by_subject.csv')
    summary = (df.groupby(['split','feature']).apply(
        lambda g: pd.Series({'missing_pct': np.average(g.missing_pct, weights=g.rows),
                             'max_gap_min': g.max_gap_min.max()}),
        include_groups=False).reset_index())
    save(summary, out, 'missingness_summary.csv')
    grid = df[df.split == 'training'].pivot(index='subject', columns='feature', values='missing_pct')
    fig, ax = plt.subplots(figsize=(12, 3.5))
    im = ax.imshow(grid, aspect='auto', vmin=0, vmax=100)
    ax.set_xticks(range(len(grid.columns)), grid.columns, rotation=65, ha='right', fontsize=8)
    ax.set_yticks(range(len(grid.index)), grid.index)
    ax.set_title('Raw feature missingness (%) — training subjects')
    fig.colorbar(im, ax=ax); fig.tight_layout()
    fig.savefig(out / 'fig1_missingness.png', dpi=170); plt.close(fig)
    return df


def daily_summary(data, out):
    rows = []
    for (sid, split), d in data.items():
        for day, q in d.groupby(d.datetime.dt.normalize()):
            c = q.CGM.dropna()
            if not len(c):
                continue
            rows.append(dict(subject=sid, split=split, date=day.date(),
                coverage=len(c)/288, mean_cgm=c.mean(), sd_cgm=c.std(),
                cv=c.std()/c.mean() if len(c)>1 and c.mean()>0 else np.nan,
                day_night=(q.loc[q.datetime.dt.hour >= 6,'CGM'].mean() -
                           q.loc[q.datetime.dt.hour < 6,'CGM'].mean()),
                TIR=100*c.between(LOW,HIGH).mean(),
                TBR=100*(c<LOW).mean(), TAR=100*(c>HIGH).mean(),
                hypo_starts=int(((q.CGM<LOW) & ~(q.CGM.shift().lt(LOW).fillna(False))).sum()),
                carbs=q.carbs.fillna(0).clip(lower=0).sum(),
                bolus=q.bolus.fillna(0).clip(lower=0).sum(),
                exercise_min=5*(q.exercise_flag.fillna(0)>0).sum()))
    df = pd.DataFrame(rows)
    for split in ('training', 'testing'):
        save(df[df.split == split], out, f'daily_{split}_metrics.csv')
    return df[df.coverage >= .70].copy()


def daily_pca_clusters(days, out):
    cols = ['mean_cgm','sd_cgm','cv','day_night','carbs','bolus','exercise_min']
    train, test = [days[days.split == s].copy() for s in ('training','testing')]
    cols, removed = prune_correlated(train, cols)
    save(pd.DataFrame(removed, columns=['feature','reason']), out, 'daily_dropped_features.csv')
    imp, scale = SimpleImputer(strategy='median'), StandardScaler()
    x = scale.fit_transform(imp.fit_transform(train[cols]))
    xt = scale.transform(imp.transform(test[cols]))
    pca = PCA(n_components=2).fit(x)
    z, zt = pca.transform(x), pca.transform(xt)
    ks = []
    for n in range(2, 6):
        original = KMeans(n_clusters=n, n_init=10, random_state=SEED).fit_predict(x)
        reduced = KMeans(n_clusters=n, n_init=10, random_state=SEED).fit_predict(z)
        ks.append((n, silhouette_score(x, original), silhouette_score(z, reduced)))
    save(pd.DataFrame(ks, columns=['k','silhouette_full','silhouette_pca2']), out, 'cluster_silhouette.csv')
    k = max(ks, key=lambda a: a[1])[0]
    km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(x)
    train['cluster'], test['cluster'] = km.predict(x), km.predict(xt)
    train[['PC1','PC2']], test[['PC1','PC2']] = z, zt
    save(train, out, 'daily_train_clusters.csv')
    save(test, out, 'daily_test_clusters.csv')
    summary = train.groupby('cluster').agg(n_days=('date','size'), n_subjects=('subject','nunique'),
                  mean_cgm=('mean_cgm','mean'), TIR=('TIR','mean'), TBR=('TBR','mean'),
                  TAR=('TAR','mean'), hypo_starts=('hypo_starts','mean')).reset_index()
    save(summary, out, 'cluster_clinical_summary.csv')
    save(pd.DataFrame({'PC':['PC1','PC2'], 'variance_ratio':pca.explained_variance_ratio_}),
         out, 'pca_variance.csv')
    save(pd.DataFrame({'feature':cols, 'PC1_loading':pca.components_[0],
                       'PC2_loading':pca.components_[1]}), out, 'pca_loadings.csv')
    fig, ax = plt.subplots(figsize=(7,4.5))
    for cl in range(k):
        mask = train.cluster.eq(cl).to_numpy()
        ax.scatter(z[mask,0], z[mask,1], s=18, label=f'Cluster {cl} (n={mask.sum()})')
    ax.set(xlabel=f'PC1 ({pca.explained_variance_ratio_[0]:.1%})',
           ylabel=f'PC2 ({pca.explained_variance_ratio_[1]:.1%})',
           title='Training days: PCA and K-means')
    ax.legend(); fig.tight_layout(); fig.savefig(out/'fig2_daily_pca_clusters.png', dpi=170); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6,4))
    summary.set_index('cluster')[['TBR','TIR','TAR']].plot.bar(ax=ax)
    ax.set(ylabel='% of observed CGM', title='Cluster clinical characteristics')
    fig.tight_layout(); fig.savefig(out/'fig3_cluster_clinical.png', dpi=170); plt.close(fig)
    return k, pca.explained_variance_ratio_


def make_rows(data, horizon):
    """All predictors are measured at or before t; future CGM only defines y."""
    rows = []
    n = horizon // 5
    for (sid, split), d in data.items():
        d = d.reset_index(drop=True).copy()
        for c in ('carbs','bolus','exercise_flag','sleep_flag'):
            d[c] = d[c].fillna(0)
        cgm = d.CGM
        minute = d.datetime.dt.hour*60 + d.datetime.dt.minute
        x = pd.DataFrame({'subject':sid, 'split':split, 'datetime':d.datetime,
                          'cgm':cgm, 'lag_5':cgm.shift(1), 'lag_15':cgm.shift(3),
                          'lag_30':cgm.shift(6), 'trend_15':cgm-cgm.shift(3),
                          'mean_30':cgm.rolling(6, min_periods=3).mean(),
                          'hour_sin':np.sin(2*np.pi*minute/1440),
                          'hour_cos':np.cos(2*np.pi*minute/1440),
                          'weekend':(d.datetime.dt.dayofweek>=5).astype(int),
                          'carbs_120':d.carbs.clip(lower=0).rolling(24,min_periods=1).sum(),
                          'bolus_120':d.bolus.clip(lower=0).rolling(24,min_periods=1).sum(),
                          'basal_rate':d.basal_rate.ffill(),
                          'exercise_60':(d.exercise_flag>0).rolling(12,min_periods=1).sum()*5,
                          'sleep_flag':d.sleep_flag,
                          'heart_rate':d.heart_rate,
                          'steps_30':d.steps.rolling(6,min_periods=1).sum()})
        future = pd.concat([cgm.shift(-i) for i in range(1,n+1)],axis=1)
        good = (cgm.notna() & (future.notna().sum(axis=1)>=math.ceil(.8*n)) &
                (d.datetime.shift(-n)-d.datetime==pd.Timedelta(minutes=horizon)))
        x['y'] = ((future.lt(LOW)|future.gt(HIGH)).any(axis=1)).astype(int)
        x['onset'] = cgm.between(LOW,HIGH)
        rows.append(x[good])
    return pd.concat(rows, ignore_index=True)


def prune_correlated(train, features):
    """Decide redundancy using DEVELOPMENT data only (not test)."""
    chosen, removed = [], []
    for col in features:
        if train[col].nunique(dropna=True)<2:
            removed.append((col, 'constant')); continue
        if any(abs(train[[col, old]].corr().iloc[0,1]) > .98
               for old in chosen):
            removed.append((col, 'correlated')); continue
        chosen.append(col)
    return chosen, removed


def evaluate(y, proba, threshold):
    y = np.asarray(y); predicted = proba>=threshold
    return dict(n=len(y), prevalence=y.mean(), threshold=threshold,
       AUROC=roc_auc_score(y,proba) if len(np.unique(y))==2 else np.nan,
       AUPRC=average_precision_score(y,proba) if sum(y)>0 else np.nan,
       precision=precision_score(y,predicted,zero_division=0),
       recall=recall_score(y,predicted,zero_division=0),
       f1=f1_score(y,predicted,zero_division=0))


def choose_threshold(y, score):
    p,r,t = precision_recall_curve(y,score)
    if not len(t): return .5
    f = 2*p[:-1]*r[:-1]/np.maximum(p[:-1]+r[:-1],1e-12)
    return float(t[np.argmax(f)])


def pipeline(cols, estimator):
    preprocess = ColumnTransformer([
        ('num', make_pipeline(SimpleImputer(strategy='median', keep_empty_features=True),
                              StandardScaler()), cols),
        ('sid', OneHotEncoder(handle_unknown='ignore'), ['subject'])])
    return make_pipeline(preprocess, estimator)


def predict(data, out, trees):
    validation, tests, by_subject, strategies, feature_log, baselines = [], [], [], [], [], []
    for horizon in (30,60):
        t = make_rows(data, horizon)
        train, test = [t[t.split==s].copy() for s in ('training','testing')]
        # Late 20% within each subject is a strictly future validation block.
        dev = pd.Series(False,index=train.index); val = dev.copy()
        for sid, g in train.groupby('subject'):
            cut = g.datetime.iloc[int(.8*len(g))]
            dev.loc[g.index] = g.datetime < cut-pd.Timedelta(minutes=60)
            val.loc[g.index] = g.datetime >= cut
        base_score = (~test.cgm.between(LOW, HIGH)).astype(int).to_numpy()
        baselines.append(dict(horizon=horizon, task='any', model='persistence',
                              **evaluate(test.y, base_score, .5)))
        core, _ = prune_correlated(train.loc[dev], CORE)
        full, discarded = prune_correlated(train.loc[dev], CORE+EXTRA)
        feature_log += [dict(horizon=horizon, feature=c, reason=r) for c,r in discarded]
        for label, block in (('training',train),('testing',test)):
            strategies.append(dict(horizon=horizon, split=label, eligible=len(block),
                complete_case=block[full].notna().all(axis=1).sum(),
                median_imputation_retains=len(block)))
        for task in ('any','onset'):
            a = train[train.onset] if task=='onset' else train
            b = test[test.onset] if task=='onset' else test
            dv, vv = a.loc[a.index.intersection(dev.index[dev])], a.loc[a.index.intersection(val.index[val])]
            if len(dv)==0 or len(vv)==0 or dv.y.nunique()!=2 or vv.y.nunique()!=2:
                raise ValueError(f'Insufficient training/validation classes for {horizon} {task}')
            models = [('logistic_core',core,LogisticRegression(class_weight='balanced',max_iter=500)),
                      ('logistic_full',full,LogisticRegression(class_weight='balanced',max_iter=500)),
                      ('random_forest',full,RandomForestClassifier(n_estimators=trees,max_depth=12,
                       min_samples_leaf=30,class_weight='balanced_subsample',n_jobs=-1,random_state=SEED))]
            candidates = []
            for name, cols, clf in models:
                cols = cols+['subject']
                estimator = pipeline(cols[:-1],clf)
                estimator.fit(dv[cols],dv.y)
                prob = estimator.predict_proba(vv[cols])[:,1]
                threshold = choose_threshold(vv.y,prob)
                m = evaluate(vv.y,prob,threshold)
                validation.append(dict(horizon=horizon,task=task,model=name,**m))
                candidates.append((name,cols,clf,threshold,m['AUPRC']))
            winner = max(candidates,key=lambda x:x[4])[0]
            for name,cols,clf,threshold,_ in candidates:
                estimator = pipeline(cols[:-1],clf)
                estimator.fit(a[cols],a.y)
                prob = estimator.predict_proba(b[cols])[:,1]
                result = evaluate(b.y,prob,threshold)
                tests.append(dict(horizon=horizon,task=task,model=name,selected=name==winner,**result))
                if name==winner:
                    print(f'{horizon} min / {task}: {name} AUROC={result["AUROC"]:.3f}, F1={result["f1"]:.3f}',flush=True)
                    for sid,g in b.groupby('subject'):
                        mask = b.subject.eq(sid).to_numpy()
                        by_subject.append(dict(horizon=horizon,task=task,subject=sid,
                                               **evaluate(g.y,prob[mask],threshold)))
    val_df, test_df = pd.DataFrame(validation), pd.DataFrame(tests)
    for df,file in ((val_df,'validation_metrics.csv'),(test_df,'test_metrics.csv'),
                    (pd.DataFrame(by_subject),'test_metrics_by_subject.csv'),
                    (pd.DataFrame(strategies),'missing_strategy_impact.csv'),
                    (pd.DataFrame(feature_log),'removed_features.csv'),
                    (pd.DataFrame(baselines),'persistence_baseline.csv')):
        save(df,out,file)
    s = test_df[test_df.selected]
    fig,ax = plt.subplots(figsize=(8,4))
    s.assign(label=s.task+' '+s.horizon.astype(str)+'min').set_index('label')[['AUROC','AUPRC','f1']].plot.bar(ax=ax)
    ax.set_ylim(0,1); ax.set_title('Out-of-sample predictive performance')
    fig.tight_layout(); fig.savefig(out/'fig4_prediction_metrics.png',dpi=170); plt.close(fig)
    return s


def main():
    p=argparse.ArgumentParser()
    p.add_argument('data_dir'); p.add_argument('out_dir',nargs='?',default='part2_output')
    p.add_argument('--trees',type=int,default=80)
    args=p.parse_args()
    out=Path(args.out_dir); out.mkdir(parents=True,exist_ok=True)
    data,raw=load_data(Path(args.data_dir))
    print('1/4 Missingness',flush=True); gaps=missingness(raw,out)
    print('2/4 Daily clinical metrics',flush=True); daily=daily_summary(data,out)
    print('3/4 PCA and clustering',flush=True); k,var=daily_pca_clusters(daily,out)
    print('4/4 Dysglycemia prediction',flush=True); results=predict(data,out,args.trees)
    report=['# Part II results','',
       'Six subjects; training only for hypothesis analysis, PCA/clustering and model fitting.',
       'Missingness is measured on raw CSVs, before Part I event-zero preprocessing.',
       'CGM missing labels are excluded; >=80% future 5-minute readings required.',
       'Temporal features use only past/current data; subject-wise chronological validation has 60-min embargo.',
       'Daily descriptors use only observed CGM, require >=70% coverage; 70-180 mg/dL defines TIR.',
       f'K-means clusters (training silhouette): {k}; PCA variance: {var[0]:.1%}, {var[1]:.1%}.',
       'New-onset task restricts forecast origins to current CGM in the target range.',
       'Model chosen by internal validation AUPRC; threshold chosen there using F1, never on test.',
       'Scores are not independent across adjacent windows. No external-subject validation.',
       'Event field NaNs are zero-filled as in Part I. Basal forward fill is within subject/split.',
       'Other feature gaps are filled with development/training-fold medians inside pipelines.',
       'See cluster_silhouette.csv for full-feature versus 2-PC silhouette scores.',
       'See persistence_baseline.csv for the current-state baseline; ongoing abnormal glucose inflates any-event scores.',
       'Clinical day clusters are descriptive; no causal claims.','',
       results[['horizon','task','model','n','AUROC','AUPRC','f1','precision','recall']].round(3).to_markdown(index=False)]
    (out/'results.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    print(f'COMPLETE: {out.resolve()}',flush=True)


if __name__=='__main__':
    main()
