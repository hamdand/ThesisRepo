"""02 - Binary detection (ransomware vs benign), nested program-grouped cross-validation
(Chapter 3 Sections 3.4-3.6, Chapter 4 Sections 4.3-4.4, Tables 4.4, 4.5, 4.16 and 4.18; dedup result of 4.9.5).

Per outer fold (StratifiedGroupKFold 5, seed 42): SHAP-20 selection on the training fold (XGB 120 trees,
depth 4, 2,000 training rows, seed 0), RandomizedSearchCV for XGBoost (10 iterations, inner
StratifiedGroupKFold 3 seed 1, balanced accuracy, random_state = fold index), stacked ensemble
(out-of-fold XGB probabilities + standardised features -> MLP 64-32), random forest, LightGBM and
logistic regression on the same 20 features. Variant 'base7' also trains tuned XGB on all 52 features
and on 20 mutual-information features (MI-20).

Variants (--variant):
  base7   main analysis (Table 4.5)                              all 7 models
  dedup   exact duplicate feature vectors removed (Section 4.9.5)
  e1main  without the 19 high-separation features, full-data list (Table 4.16)
  e1fold  without the 19, list recomputed in each training fold (Table 4.16)
  gdup    exact-duplicate benign records grouped (Table 4.18)
  gc01    benign records within 0.1 SD units grouped (Table 4.18)
  gc025   benign records within 0.25 SD units grouped (Table 4.18)
  gk200   200 k-means benign regions held out as wholes (Table 4.18)

Usage:
  python 02_binary_nested.py --data CSV --variant base7            # all 5 folds, then aggregate
  python 02_binary_nested.py --data CSV --variant base7 --fold 3   # one fold only (resumable)
  python 02_binary_nested.py --data CSV --variant base7 --aggregate-only
"""
import argparse, os, json, time, hashlib
from collections import Counter
import numpy as np, pandas as pd
import shap, scipy.stats as st
from sklearn.model_selection import StratifiedGroupKFold, RandomizedSearchCV, cross_val_predict
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, balanced_accuracy_score, roc_auc_score
from statsmodels.stats.proportion import proportion_confint as ci
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from thesis.common import Data, best_rule, save_json

ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--variant', default='base7', choices=['base7', 'dedup', 'e1main', 'e1fold', 'gdup', 'gc01', 'gc025', 'gk200'])
ap.add_argument('--fold', type=int, default=None)
ap.add_argument('--aggregate-only', action='store_true')
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=2)
a = ap.parse_args()
NJ = a.n_jobs
WORK = os.path.join(a.out, 'work', '02_' + a.variant); os.makedirs(WORK, exist_ok=True)

D = Data(a.data); F = D.F; X, y, G = D.X, D.y, D.G


def benign_groups(variant):
    """Alternative groupings of benign records (e2groups.py). Ransomware grouping by program is unchanged."""
    from sklearn.neighbors import radius_neighbors_graph
    from scipy.sparse.csgraph import connected_components
    from sklearn.cluster import KMeans
    Z = StandardScaler().fit_transform(X); B = np.where(y == 0)[0]; g = G.copy()
    if variant == 'gdup':
        # NOTE: the original run used Python's hash() of the row bytes, whose value depends on PYTHONHASHSEED.
        # A deterministic SHA-1 key is used here; the grouping is identical, but group labels (and hence the
        # shuffled fold assignment) can differ from the original run.
        key = np.array([hashlib.sha1(r.tobytes()).hexdigest() for r in X])
        _, lab = np.unique(key[B], return_inverse=True); g[B] = [f'bx_{l}' for l in lab]
    elif variant in ('gc01', 'gc025'):
        tau = 0.1 if variant == 'gc01' else 0.25
        _, lab = connected_components(radius_neighbors_graph(Z[B], tau, n_jobs=NJ), directed=False); g[B] = [f'bc{tau}_{l}' for l in lab]
    elif variant == 'gk200':
        lab = KMeans(200, n_init=3, random_state=0).fit_predict(Z[B]); g[B] = [f'bk200_{l}' for l in lab]
    return g


# ---- data / grouping / feature list for the variant ----
Gx = G; idx_rows = np.arange(len(y)); feat_idx = list(range(len(F))); drop_fn = None
if a.variant == 'dedup':
    idx_rows = np.where(~pd.Series([r.tobytes() for r in X]).duplicated().values)[0]
elif a.variant in ('gdup', 'gc01', 'gc025', 'gk200'):
    Gx = benign_groups(a.variant)
elif a.variant == 'e1main':
    accs = sorted([(best_rule(X[:, j], y)[0], f) for j, f in enumerate(F)], key=lambda t: -t[0])
    L19 = [f for acc, f in accs if acc >= 0.95]
    feat_idx = [i for i, f in enumerate(F) if f not in L19]
elif a.variant == 'e1fold':
    feat_idx = None
    def drop_fn(tr): return [j for j in range(len(F)) if best_rule(X[tr, j], y[tr])[0] < 0.95]
Xv, yv, Gv = X[idx_rows], y[idx_rows], Gx[idx_rows]
OUTER = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(Xv, yv, Gv))


def run_fold(fi):
    """Same as bin_rerun/fold.py and pipe.py of the thesis experiments."""
    t0 = time.time(); tr, te = OUTER[fi]
    FI = np.array(drop_fn(tr) if drop_fn is not None else feat_idx)
    Xf = Xv[:, FI]; Fn = [F[i] for i in FI]
    Xtr, Xte, ytr, yte, gtr = Xf[tr], Xf[te], yv[tr], yv[te], Gv[tr]
    assert len(set(Gv[tr]) & set(Gv[te])) == 0          # group separation check
    inner = StratifiedGroupKFold(3, shuffle=True, random_state=1)
    m0 = XGBClassifier(n_estimators=120, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xtr, ytr)
    sub = np.random.RandomState(0).choice(len(Xtr), 2000, replace=False)
    sv = np.array(shap.TreeExplainer(m0).shap_values(Xtr[sub])); imp = np.abs(sv).mean(axis=0) if sv.ndim == 2 else np.abs(sv).mean(axis=(0, 2))
    sel = np.argsort(np.asarray(imp).ravel())[::-1][:min(20, Xf.shape[1])]
    sp = {'n_estimators': st.randint(100, 300), 'max_depth': st.randint(3, 7), 'learning_rate': st.uniform(0.03, 0.27),
          'subsample': st.uniform(0.7, 0.3), 'colsample_bytree': st.uniform(0.7, 0.3)}
    S = Xtr[:, sel]; Ste = Xte[:, sel]
    srch = RandomizedSearchCV(XGBClassifier(tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss'), sp, n_iter=10, cv=inner,
                              scoring='balanced_accuracy', random_state=fi, n_jobs=1).fit(S, ytr, groups=gtr)
    bp = srch.best_params_; xgb = srch.best_estimator_; P = {}
    P['XGB'] = xgb.predict_proba(Ste)[:, 1]
    oof = cross_val_predict(XGBClassifier(**bp, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss'), S, ytr, cv=inner, groups=gtr, method='predict_proba')[:, 1:]
    sc = StandardScaler().fit(S)
    meta = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([sc.transform(S), oof]), ytr)
    P['Stack'] = meta.predict_proba(np.hstack([sc.transform(Ste), P['XGB'][:, None]]))[:, 1]
    P['RF'] = RandomForestClassifier(300, n_jobs=NJ, random_state=0).fit(S, ytr).predict_proba(Ste)[:, 1]
    P['LightGBM'] = LGBMClassifier(n_estimators=300, learning_rate=0.05, verbose=-1, n_jobs=NJ).fit(S, ytr).predict_proba(Ste)[:, 1]
    P['LogReg'] = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(S, ytr).predict_proba(Ste)[:, 1]
    mi20 = None
    if a.variant == 'base7':
        P['XGB_ALL52'] = XGBClassifier(**bp, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xtr, ytr).predict_proba(Xte)[:, 1]
        mi = mutual_info_classif(Xtr[sub], ytr[sub], random_state=0); mi20 = np.argsort(mi)[::-1][:20]
        P['XGB_MI20'] = XGBClassifier(**bp, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xtr[:, mi20], ytr).predict_proba(Xte[:, mi20])[:, 1]
    np.savez(os.path.join(WORK, f'f{fi}.npz'), te=te, rows=idx_rows[te], y=yte, **P)
    json.dump({'fold': fi, 'n_feat': int(len(FI)), 'sel': [Fn[i] for i in sel], 'mi20': [Fn[i] for i in mi20] if mi20 is not None else None,
               'bp': {k: float(v) for k, v in bp.items()}, 'n_train': int(len(tr)), 'n_test': int(len(te)),
               'sec': round(time.time() - t0)}, open(os.path.join(WORK, f'f{fi}.json'), 'w'))
    print(a.variant, 'fold', fi, 'done', round(time.time() - t0), 's', flush=True)


def aggregate():
    """Pooled metrics (agg.py and bin_rerun/agg.py of the thesis experiments)."""
    fs = [np.load(os.path.join(WORK, f'f{i}.npz')) for i in range(5)]
    te = np.concatenate([f['te'] for f in fs]); yy = np.concatenate([f['y'] for f in fs]); g = Gv[te]
    res = {}
    for m in [k for k in fs[0].files if k not in ('te', 'rows', 'y')]:
        p = np.concatenate([f[m] for f in fs]); pr = (p >= .5).astype(int)
        tp = int(((pr == 1) & (yy == 1)).sum()); fn = int(((pr == 0) & (yy == 1)).sum()); fp = int(((pr == 1) & (yy == 0)).sum()); tn = int(((pr == 0) & (yy == 0)).sum())
        acc = (tp + tn) / len(yy); lo, hi = ci(tp + tn, len(yy), method='wilson')
        s = pd.DataFrame({'g': g, 'h': (pr == yy).astype(int)}).groupby('g').h.agg(['sum', 'count']); rng = np.random.RandomState(0)
        sm, ct = s['sum'].values, s['count'].values
        bs = [(lambda i: sm[i].sum() / ct[i].sum())(rng.randint(0, len(s), len(s))) for _ in range(2000)]
        prog = pd.DataFrame({'g': g[yy == 1], 'h': pr[yy == 1]}).groupby('g')['h'].agg(['sum', 'count'])
        rng2 = np.random.RandomState(0); bsr = []
        for _ in range(2000):
            ss = prog.sample(len(prog), replace=True, random_state=rng2); bsr.append(ss['sum'].sum() / ss['count'].sum())
        fold_bal = [balanced_accuracy_score(f['y'], (f[m] >= .5).astype(int)) for f in fs]
        res[m] = dict(acc=acc * 100, acc_wilson=[lo * 100, hi * 100], acc_clusterboot=[np.percentile(bs, 2.5) * 100, np.percentile(bs, 97.5) * 100],
                      bal=balanced_accuracy_score(yy, pr) * 100, bal_fold_sd=float(np.std(fold_bal) * 100), macro_f1=f1_score(yy, pr, average='macro') * 100,
                      recall=tp / (tp + fn) * 100, recall_progboot=[np.percentile(bsr, 2.5) * 100, np.percentile(bsr, 97.5) * 100],
                      fpr=fp / (fp + tn) * 100, fpr_wilson=[x * 100 for x in ci(fp, fp + tn, method='wilson')], auc=roc_auc_score(yy, p),
                      TP=tp, FN=fn, FP=fp, TN=tn, prog_full=int((prog['sum'] == prog['count']).sum()), progs=int(len(prog)))
        print(f"{a.variant:7s} {m:9s} acc {acc*100:7.3f} TP/FN/FP/TN {tp}/{fn}/{fp}/{tn} progs {res[m]['prog_full']}/{res[m]['progs']}")
    meta = [json.load(open(os.path.join(WORK, f'f{i}.json'))) for i in range(5)]
    cnt = Counter(f for mm in meta for f in mm['sel'])
    out = dict(variant=a.variant, n_records=int(len(yv)), n_benign_groups=int(len(set(Gv[yv == 0]))),
               largest_benign_group=int(pd.Series(Gv[yv == 0]).value_counts().max()), models=res,
               stable_core=[f for f, k in cnt.items() if k == 5], n_distinct_selected=len(cnt),
               fold_params=[mm['bp'] for mm in meta], fold_sel=[mm['sel'] for mm in meta], fold_mi20=[mm['mi20'] for mm in meta])
    save_json(out, os.path.join(a.out, f'02_binary_{a.variant}.json'))


if not a.aggregate_only:
    for fi in ([a.fold] if a.fold is not None else range(5)):
        if a.fold is None and os.path.exists(os.path.join(WORK, f'f{fi}.npz')):
            print('fold', fi, 'already done, skipped'); continue
        run_fold(fi)
if all(os.path.exists(os.path.join(WORK, f'f{i}.npz')) for i in range(5)):
    aggregate()
