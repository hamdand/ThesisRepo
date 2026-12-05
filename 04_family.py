"""04 - Discrimination of the five ransomware families (Chapter 3 Section 3.6.3, Chapter 4 Section 4.6,
Tables 4.8, 4.10 and 4.19, Figure 4.3, early window and per-snapshot results of Section 4.6.2).

Parts (--part, default: all):
  ladder        model ladder, single snapshot, program-grouped 5-fold (mc_ladder.py)          Figure 4.3
  metrics       LightGBM per-family metrics, snapshot and sequence level (fam_metrics.py)      Table 4.8
  sequence      sequence representation (260 features), RF and LightGBM; majority vote (mc_agg.py)
  bound         learning curve, shuffled-label control, 1-NN / Cover-Hart (mc_bound.py)       Table 4.10
  tuned_stack   tuned stacked ensemble, all snapshots vs snapshots 1-3 (Phase_EarlyWindow notebook, section 4)
  per_snapshot  XGBoost evaluated separately at each snapshot index                            Section 4.6.2
  checks        label checks and standardised separability                                     Table 4.10
  confound      LightGBM with feature subsets (family_confound.py)                             Table 4.19

Parts marked RECONSTRUCTED in the output JSON were re-written for this package because the original code
was not saved; their output is compared with the thesis numbers by compare.py.

Usage:  python 04_family.py --data CSV [--part ladder] [--out results]
"""
import argparse, os, json, time
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_val_predict
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix, precision_recall_fscore_support
from thesis.common import CONST, best_rule, save_json

PARTS = ['ladder', 'metrics', 'sequence', 'bound', 'tuned_stack', 'per_snapshot', 'checks', 'confound']
ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--part', default='all', choices=['all'] + PARTS)
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=2)
a = ap.parse_args(); NJ = a.n_jobs
WORK = os.path.join(a.out, 'work', '04_family'); os.makedirs(WORK, exist_ok=True)

# ---- loader (mc_common.py) ----
df = pd.read_csv(a.data); df.columns = [c.strip() for c in df.columns]; df['Class'] = df['Class'].str.strip()
FEATURES = [c for c in df.columns if c not in ('Category', 'Class') + tuple(CONST)]
rw = df[df['Class'].eq('Malware') & df['Category'].str.startswith('Ransomware')].copy()
p = rw['Category'].str.extract(r'^[^-]+-(?P<fam>[^-]+)-(?P<hash>.+)-(?P<snap>\d+)\.raw$')
rw['fam'] = p['fam']; rw['hash'] = p['hash']; rw['snap'] = p['snap'].astype(int)
rw['sid'] = rw['fam'] + '-' + rw['hash']
y, FAMS = pd.factorize(rw['fam']); rw['y'] = y
X = rw[FEATURES].values.astype(float); G = rw['sid'].values
CV = lambda: StratifiedGroupKFold(5, shuffle=True, random_state=42)


def lgb31(**k):
    from lightgbm import LGBMClassifier
    return LGBMClassifier(n_estimators=600, learning_rate=0.03, num_leaves=31, subsample=0.8, subsample_freq=1, colsample_bytree=0.7, verbose=-1, n_jobs=NJ, **k)


def lgb15():
    from lightgbm import LGBMClassifier
    return LGBMClassifier(n_estimators=500, learning_rate=0.03, num_leaves=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.6, min_child_samples=10, verbose=-1, n_jobs=NJ)


def seq_features(d):
    g = d.groupby('sid')
    agg = pd.concat([g[FEATURES].mean().add_suffix('_mean'), g[FEATURES].std().fillna(0).add_suffix('_std'),
                     g[FEATURES].min().add_suffix('_min'), g[FEATURES].max().add_suffix('_max')], axis=1)
    fs = d.sort_values('snap').groupby('sid')[FEATURES]
    agg = agg.join((fs.last() - fs.first()).add_suffix('_delta'))
    return agg, g['y'].first().loc[agg.index].values


def part_ladder():
    from sklearn.preprocessing import QuantileTransformer
    from sklearn.pipeline import make_pipeline
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
    from sklearn.neural_network import MLPClassifier
    from catboost import CatBoostClassifier
    models = {
        'kNN_k15': lambda: make_pipeline(QuantileTransformer(output_distribution='normal'), KNeighborsClassifier(15)),
        'ExtraTrees': lambda: ExtraTreesClassifier(800, n_jobs=NJ, random_state=0),
        'RandomForest': lambda: RandomForestClassifier(800, n_jobs=NJ, random_state=0),
        'LightGBM': lambda: lgb31(),
        'CatBoost': lambda: CatBoostClassifier(iterations=800, depth=6, learning_rate=0.05, verbose=0, thread_count=NJ, random_seed=0),
        'DeepMLP': lambda: make_pipeline(QuantileTransformer(output_distribution='normal'), MLPClassifier((256, 128, 64), alpha=1e-3, early_stopping=True, max_iter=400, random_state=0)),
    }
    out = {}
    for name, mk in models.items():
        te_acc = []; tr_acc = []; t = time.time()
        for tr, te in CV().split(X, y, G):
            m = mk(); m.fit(X[tr], y[tr])
            te_acc.append(accuracy_score(y[te], m.predict(X[te]))); tr_acc.append(accuracy_score(y[tr], m.predict(X[tr])))
        out[name] = {'test': np.mean(te_acc) * 100, 'std': np.std(te_acc) * 100, 'train': np.mean(tr_acc) * 100, 'sec': round(time.time() - t)}
        print(name, out[name], flush=True)
    return out


def part_metrics():
    out = {}
    pr_ = cross_val_predict(lgb31(), X, y, cv=CV(), groups=G)
    hit = (pr_ == y).astype(int); prog = pd.DataFrame({'g': G, 'h': hit}).groupby('g').h.agg(['sum', 'count'])
    rng = np.random.RandomState(0); bs = []
    for _ in range(2000):
        s = prog.sample(len(prog), replace=True, random_state=rng); bs.append(s['sum'].sum() / s['count'].sum())
    pr, rc, f1, sup = precision_recall_fscore_support(y, pr_)
    out['snapshot'] = dict(n=len(y), acc=accuracy_score(y, pr_), ci=[np.percentile(bs, 2.5), np.percentile(bs, 97.5)], bal=balanced_accuracy_score(y, pr_),
                           mf1=f1_score(y, pr_, average='macro'), cm=confusion_matrix(y, pr_).tolist(), prec=pr.tolist(), rec=rc.tolist(), f1=f1.tolist(), sup=sup.tolist())
    from statsmodels.stats.proportion import proportion_confint as ci
    agg, ys = seq_features(rw)
    ps = cross_val_predict(lgb15(), agg.values, ys, cv=StratifiedKFold(5, shuffle=True, random_state=42))
    k = int((ps == ys).sum()); lo, hi = ci(k, len(ys), method='wilson')
    pr, rc, f1, sup = precision_recall_fscore_support(ys, ps)
    out['sequence'] = dict(n=len(ys), acc=k / len(ys), ci=[lo, hi], bal=balanced_accuracy_score(ys, ps), mf1=f1_score(ys, ps, average='macro'),
                           cm=confusion_matrix(ys, ps).tolist(), prec=pr.tolist(), rec=rc.tolist(), f1=f1.tolist(), sup=sup.tolist())
    out['fams'] = list(FAMS)
    return out


def part_sequence():
    from sklearn.ensemble import RandomForestClassifier
    out = {}
    for label, snaps in [('all_10_snapshots', range(1, 11)), ('early_snap_1to3', [1, 2, 3])]:
        agg, ys = seq_features(rw[rw['snap'].isin(snaps)])
        accs = {}
        for nm, mk in [('LightGBM', lgb15), ('RF', lambda: RandomForestClassifier(800, n_jobs=NJ, random_state=0))]:
            pp = cross_val_predict(mk(), agg.values, ys, cv=StratifiedKFold(5, shuffle=True, random_state=42)); accs[nm] = accuracy_score(ys, pp) * 100
        out[label] = {'n_samples': len(ys), 'n_features': agg.shape[1], **accs}; print(label, out[label], flush=True)
    pp = cross_val_predict(lgb15(), X, y, cv=CV(), groups=G)
    vote = pd.DataFrame({'sid': G, 'p': pp, 'y': y}).groupby('sid').agg(p=('p', lambda s: s.mode()[0]), y=('y', 'first'))
    out['snapshot_majority_vote'] = accuracy_score(vote.y, vote.p) * 100
    return out


def part_bound():
    from sklearn.preprocessing import QuantileTransformer
    from sklearn.neighbors import KNeighborsClassifier
    agg, ys = seq_features(rw); Xs = agg.values
    cv = StratifiedKFold(5, shuffle=True, random_state=42); lc = {}
    for frac in [0.2, 0.4, 0.6, 0.8, 1.0]:
        acc = []
        for tr, te in cv.split(Xs, ys):
            rng = np.random.RandomState(0); sub = rng.choice(tr, int(len(tr) * frac), replace=False)
            acc.append(accuracy_score(ys[te], lgb15().fit(Xs[sub], ys[sub]).predict(Xs[te])))
        lc[str(frac)] = np.mean(acc) * 100
    ysh = np.random.RandomState(1).permutation(ys); acc = []
    for tr, te in cv.split(Xs, ysh):
        acc.append(accuracy_score(ysh[te], lgb15().fit(Xs[tr], ysh[tr]).predict(Xs[te])))
    K = 5; errs = []
    for tr, te in CV().split(X, y, G):
        qt = QuantileTransformer(output_distribution='normal').fit(X[tr])
        nn = KNeighborsClassifier(1).fit(qt.transform(X[tr]), y[tr]); errs.append(1 - accuracy_score(y[te], nn.predict(qt.transform(X[te]))))
    Rnn = np.mean(errs); Rstar = (K - 1) / K * (1 - np.sqrt(max(0, 1 - K / (K - 1) * Rnn)))
    return {'lc': lc, 'shuffled': np.mean(acc) * 100, 'Rnn': Rnn * 100, 'Rstar': Rstar * 100}


def part_tuned_stack():
    """Verbatim from Phase_EarlyWindow_Tuned_Stack.ipynb section 4, with the per-fold parameters logged."""
    import shap, scipy.stats as st
    from sklearn.model_selection import RandomizedSearchCV
    from sklearn.neural_network import MLPClassifier
    from sklearn.preprocessing import StandardScaler
    from xgboost import XGBClassifier

    def build(snaps):
        r = df[df['Class'].eq('Malware') & df['Category'].str.startswith('Ransomware')].copy()
        r['snap'] = r['Category'].str.extract(r'-(\d+)\.raw$').astype(int)
        r['fam'] = r['Category'].str.extract(r'^[^-]+-([^-]+)-')[0]
        r['sid'] = r['Category'].str.replace(r'-\d+\.raw$', '', regex=True)
        if snaps: r = r[r['snap'].isin(snaps)]
        yy, _ = pd.factorize(r['fam']); return r[FEATURES].values, yy, r['sid'].values

    def shap_top(Xtr, ytr, k=20):
        m = XGBClassifier(n_estimators=120, max_depth=5, tree_method='hist', n_jobs=4, verbosity=0, eval_metric='mlogloss'); m.fit(Xtr, ytr)
        sub = np.random.RandomState(0).choice(len(Xtr), min(1500, len(Xtr)), replace=False)
        sv = np.array(shap.TreeExplainer(m).shap_values(Xtr[sub]))
        return np.argsort(np.abs(sv).mean(axis=(0, 2)))[::-1][:k]
    sp = {'n_estimators': st.randint(100, 350), 'max_depth': st.randint(3, 8), 'learning_rate': st.uniform(0.02, 0.25),
          'subsample': st.uniform(0.7, 0.3), 'colsample_bytree': st.uniform(0.7, 0.3)}
    out = {}
    for setting, snaps in [('full', None), ('early', [1, 2, 3])]:
        Xa, ya, ga = build(snaps); folds = []
        outer = StratifiedGroupKFold(5, shuffle=True, random_state=42); inner = StratifiedGroupKFold(3, shuffle=True, random_state=1)
        for fi, (tr, te) in enumerate(outer.split(Xa, ya, ga)):
            fp_ = os.path.join(WORK, f'tuned_{setting}_f{fi}.json')
            if os.path.exists(fp_): folds.append(json.load(open(fp_))); continue
            t0 = time.time()
            Xtr, Xte, ytr, yte, gtr = Xa[tr], Xa[te], ya[tr], ya[te], ga[tr]
            idx = shap_top(Xtr, ytr); Xtr, Xte = Xtr[:, idx], Xte[:, idx]
            s = RandomizedSearchCV(XGBClassifier(tree_method='hist', n_jobs=4, verbosity=0, eval_metric='mlogloss'),
                                   sp, n_iter=10, cv=inner, scoring='accuracy', random_state=fi, n_jobs=1, refit=True)
            s.fit(Xtr, ytr, groups=gtr); base = s.best_estimator_
            oof = cross_val_predict(XGBClassifier(**s.best_params_, tree_method='hist', n_jobs=4, verbosity=0, eval_metric='mlogloss'),
                                    Xtr, ytr, cv=inner, groups=gtr, method='predict_proba', n_jobs=1)
            sc = StandardScaler().fit(Xtr)
            meta = MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=500, random_state=0); meta.fit(np.hstack([sc.transform(Xtr), oof]), ytr)
            pp = meta.predict(np.hstack([sc.transform(Xte), base.predict_proba(Xte)]))
            r_ = {'fold': fi, 'acc': accuracy_score(yte, pp), 'macro_f1': f1_score(yte, pp, average='macro'), 'n_test': int(len(te)),
                  'bp': {k: float(v) for k, v in s.best_params_.items()}, 'sel': [FEATURES[i] for i in idx], 'sec': round(time.time() - t0)}
            json.dump(r_, open(fp_, 'w')); folds.append(r_); print('tuned stack', setting, fi, round(r_['acc'], 4), flush=True)
        acc = [f['acc'] for f in folds]
        out[setting] = dict(folds=folds, fold_acc=acc, mean=np.mean(acc) * 100, sd=np.std(acc) * 100, n=int(len(ya)), programs=int(len(set(ga))))
    return out


def part_per_snapshot():
    from xgboost import XGBClassifier
    out = {'note': 'RECONSTRUCTED: original code not saved; XGBoost 150 trees depth 5, program-grouped 5-fold (seed 42), pooled accuracy'}
    for s in range(1, 11):
        m = rw['snap'].values == s; X_, y_, g_ = X[m], y[m], G[m]; pr_ = np.zeros(len(y_), int)
        for tr, te in CV().split(X_, y_, g_):
            pr_[te] = XGBClassifier(n_estimators=150, max_depth=5, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='mlogloss').fit(X_[tr], y_[tr]).predict(X_[te])
        out[str(s)] = dict(n=int(len(y_)), acc=accuracy_score(y_, pr_) * 100); print('snapshot', s, out[str(s)], flush=True)
    return out


def part_checks():
    from sklearn.preprocessing import StandardScaler
    out = {'note': 'RECONSTRUCTED: original code not saved. Separability = distance between class centroids / mean distance of '
                   'records to their own class centroid, after standardisation (families: mean over all centroid pairs).'}
    out['hashes_under_more_than_one_family'] = int((rw.groupby('hash').fam.nunique() > 1).sum())
    key = pd.Series([r.tobytes() for r in X]); nf = pd.DataFrame({'k': key, 'f': y}).groupby('k').f.nunique()
    out['snapshots_sharing_vector_with_other_family'] = int(key.map(nf).gt(1).sum())
    from itertools import combinations
    Z = StandardScaler().fit_transform(X); cent = np.array([Z[y == k].mean(0) for k in range(5)])
    within = np.mean([np.linalg.norm(Z[y == k] - cent[k], axis=1).mean() for k in range(5)])
    between = np.mean([np.linalg.norm(cent[i] - cent[j]) for i, j in combinations(range(5), 2)])
    out['families'] = dict(within=within, between=between, ratio=between / within)
    d = df[(df.Class == 'Benign') | df.Category.str.startswith('Ransomware')]; yb = (d.Class == 'Malware').astype(int).values
    Zb = StandardScaler().fit_transform(d[FEATURES].values.astype(float)); c0, c1 = Zb[yb == 0].mean(0), Zb[yb == 1].mean(0)
    wb = np.mean([np.linalg.norm(Zb[yb == 0] - c0, axis=1).mean(), np.linalg.norm(Zb[yb == 1] - c1, axis=1).mean()])
    out['ransomware_vs_benign'] = dict(within=wb, between=float(np.linalg.norm(c1 - c0)), ratio=float(np.linalg.norm(c1 - c0) / wb))
    return out


def part_confound():
    """family_confound.py (Table 4.19); the 19-feature list is computed with the single-rule search on the binary data."""
    d = df[(df.Class == 'Benign') | df.Category.str.startswith('Ransomware')]; yb = (d.Class == 'Malware').astype(int).values
    # same order as validity_numbers.py / family_confound.py: features sorted by single-rule accuracy (descending);
    # the column order matters because LightGBM samples columns (colsample_bytree)
    R = pd.DataFrame([dict(f=f, acc=best_rule(d[f].values.astype(float), yb)[0] * 100) for f in FEATURES]).sort_values('acc', ascending=False)
    sep95 = R[R.acc >= 95].f.tolist()
    svc = [f for f in FEATURES if f.startswith('svcscan.')]
    out = {'sep95': sep95, 'results': {}}
    for name, cols in [('all 52', FEATURES), ('svcscan only (6)', svc), ('without svcscan (46)', [f for f in FEATURES if f not in svc]),
                       (f'only the {len(sep95)} class-separating features', sep95), (f'without the {len(sep95)} class-separating features', [f for f in FEATURES if f not in sep95])]:
        pp = cross_val_predict(lgb31(), rw[cols].values, y, cv=CV(), groups=G)
        out['results'][name] = dict(k=len(cols), acc=accuracy_score(y, pp) * 100, bal=balanced_accuracy_score(y, pp) * 100); print(name, out['results'][name], flush=True)
    return out


for part in (PARTS if a.part == 'all' else [a.part]):
    t0 = time.time(); r = globals()['part_' + part]()
    save_json(r, os.path.join(a.out, f'04_family_{part}.json')); print(part, 'finished in', round(time.time() - t0), 's', flush=True)
