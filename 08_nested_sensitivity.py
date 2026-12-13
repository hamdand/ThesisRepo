"""08 - Sensitivity check of the placement of SHAP feature selection in nested program-grouped CV
(supervisor requirement 6, 7 Dec 2026). New script; no existing file of the package is changed.

Protocol A (control) = 02_binary_nested.py --variant base7. Its functions run_fold() and aggregate() are
copied below word for word (02_binary_nested.py has all its code at module level, so it cannot be imported
without running it). Protocol A must reproduce all values of reference_run/results/02_binary_base7.json
exactly; otherwise the script stops before protocol B.

Protocol B: SHAP top-20 selection refitted inside every inner training part, for the tuning of XGBoost and
for the out-of-fold (OOF) probabilities of the meta-learner. Outer folds, seeds, candidate settings, final
model structure and the outer test folds are unchanged.

Self-check: the manual tuning and OOF loops of protocol B are run once with the outer-selected 20 features;
they must reproduce RandomizedSearchCV (mean_test_score, best_index_) and cross_val_predict exactly.

Usage:  python 08_nested_sensitivity.py --data CSV [--out results] [--n-jobs 2]
        [--reference reference_run/results/02_binary_base7.json]
Output: <out>/08_nested_sensitivity.json
"""
import argparse, os, sys, json, time, shutil, types
from collections import Counter
import numpy as np, pandas as pd
import shap, scipy.stats as st
from scipy.stats import rankdata
from sklearn.model_selection import StratifiedGroupKFold, RandomizedSearchCV, cross_val_predict, ParameterSampler
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, balanced_accuracy_score, roc_auc_score
from statsmodels.stats.proportion import proportion_confint as ci
from statsmodels.stats.contingency_tables import mcnemar
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from thesis.common import Data, best_rule, save_json

ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=2)
ap.add_argument('--reference', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reference_run', 'results', '02_binary_base7.json'))
args = ap.parse_args()
NJ = args.n_jobs
RUN = os.path.join(args.out, 'work', '08_nested_sensitivity'); shutil.rmtree(RUN, ignore_errors=True)
A_OUT = os.path.join(RUN, 'A'); B_OUT = os.path.join(RUN, 'B')
T = {}  # run times (seconds)

# Globals used by the copied functions, set as 02_binary_nested.py sets them for --variant base7.
# 'a.out' points to a private folder so that aggregate() does not overwrite results/02_binary_base7.json.
a = types.SimpleNamespace(variant='base7', out=A_OUT, n_jobs=NJ)
WORK = os.path.join(a.out, 'work', '02_' + a.variant); os.makedirs(WORK, exist_ok=True)
t0 = time.time()
D = Data(args.data); F = D.F; X, y, G = D.X, D.y, D.G
Gx = G; idx_rows = np.arange(len(y)); feat_idx = list(range(len(F))); drop_fn = None
Xv, yv, Gv = X[idx_rows], y[idx_rows], Gx[idx_rows]
OUTER = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(Xv, yv, Gv))
T['data_loading'] = time.time() - t0


# ======================= copied word for word from 02_binary_nested.py (HEAD 0d5cccf) =======================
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


# ===================================== end of the copied functions =====================================


def leaves_diff(x, y_, p=''):
    """All differences between two JSON objects (exact equality of every leaf)."""
    out = []
    if isinstance(x, dict):
        if set(x) != set(y_): out.append((p, 'keys', sorted(set(x) ^ set(y_))))
        for k in x:
            if k in y_: out += leaves_diff(x[k], y_[k], f'{p}/{k}')
    elif isinstance(x, list):
        if len(x) != len(y_): return [(p, 'length', len(x), len(y_))]
        for i, (u, v) in enumerate(zip(x, y_)): out += leaves_diff(u, v, f'{p}[{i}]')
    elif x != y_:
        out.append((p, x, y_))
    return out


def n_leaves(x):
    return sum(n_leaves(v) for v in x.values()) if isinstance(x, dict) else (sum(n_leaves(v) for v in x) if isinstance(x, list) else 1)


R = dict(script='08_nested_sensitivity.py', n_jobs=NJ, reference=os.path.abspath(args.reference))

# ------------------------------------------------------------------ protocol A (control) + reproduction check
t0 = time.time()
for fi in range(5):
    run_fold(fi)
T['A_run_fold_total'] = time.time() - t0
t0 = time.time(); aggregate(); T['A_aggregate'] = time.time() - t0
A_JSON = os.path.join(A_OUT, '02_binary_base7.json'); A_WORK = WORK
resA = json.load(open(A_JSON)); ref = json.load(open(args.reference))
d = leaves_diff(resA, ref)
R['A_reproduction'] = dict(leaf_values_compared=n_leaves(ref), differences=len(d), first_differences=[str(x) for x in d[:20]])
print('A reproduction: values compared', n_leaves(ref), 'differences', len(d), flush=True)
if d:
    save_json(R, os.path.join(args.out, '08_nested_sensitivity.json'))
    sys.exit('STOP: protocol A does not reproduce 02_binary_base7.json; protocol B not run.')


# ------------------------------------------------------------------ protocol B
def xgb(**p):
    return XGBClassifier(**p, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss')


def shap_top20(Xa, ya):
    """SHAP-20 selection as in run_fold (XGB 120 trees, depth 4; TreeSHAP on 2,000 rows drawn with RandomState(0))."""
    m0 = XGBClassifier(n_estimators=120, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xa, ya)
    sub = np.random.RandomState(0).choice(len(Xa), 2000, replace=False)
    sv = np.array(shap.TreeExplainer(m0).shap_values(Xa[sub])); imp = np.abs(sv).mean(axis=0) if sv.ndim == 2 else np.abs(sv).mean(axis=(0, 2))
    return np.argsort(np.asarray(imp).ravel())[::-1][:min(20, Xa.shape[1])]


def tune(Xtr, ytr, splits, sels, cands):
    """Manual inner tuning: candidate c scored on inner split k with the features sels[k]."""
    sc_ = np.zeros((len(cands), len(splits)))
    for k, (itr, iva) in enumerate(splits):
        for c, p in enumerate(cands):
            m = xgb(**p).fit(Xtr[itr][:, sels[k]], ytr[itr])
            sc_[c, k] = balanced_accuracy_score(ytr[iva], m.predict(Xtr[iva][:, sels[k]]))
    means = np.average(sc_, axis=1)                       # as scikit-learn 1.9.1 (_format_results)
    rank = rankdata(-means, method='min').astype(np.int32)  # same rank rule; best = lowest rank, first
    return sc_, means, int(rank.argmin())


def oof_loop(Xtr, ytr, splits, sels, bp):
    o = np.full(len(ytr), np.nan)
    for k, (itr, iva) in enumerate(splits):
        o[iva] = xgb(**bp).fit(Xtr[itr][:, sels[k]], ytr[itr]).predict_proba(Xtr[iva][:, sels[k]])[:, 1]
    assert not np.isnan(o).any()
    return o[:, None]


sp = {'n_estimators': st.randint(100, 300), 'max_depth': st.randint(3, 7), 'learning_rate': st.uniform(0.03, 0.27),
      'subsample': st.uniform(0.7, 0.3), 'colsample_bytree': st.uniform(0.7, 0.3)}   # as run_fold
B_WORK = os.path.join(B_OUT, 'work', '02_B'); os.makedirs(B_WORK, exist_ok=True)
fold_info = []; OOF = {}
for fi in range(5):
    tf = {}; tr, te = OUTER[fi]
    Xtr, Xte, ytr, yte, gtr = Xv[tr], Xv[te], yv[tr], yv[te], Gv[tr]
    Ajs = json.load(open(os.path.join(A_WORK, f'f{fi}.json'))); Anz = np.load(os.path.join(A_WORK, f'f{fi}.npz'))
    inner = StratifiedGroupKFold(3, shuffle=True, random_state=1)
    # outer selection (identical to A)
    t0 = time.time(); sel_out = shap_top20(Xtr, ytr); tf['outer_shap'] = time.time() - t0
    assert [F[i] for i in sel_out] == Ajs['sel']
    S, Ste = Xtr[:, sel_out], Xte[:, sel_out]
    # A's search, OOF and stack once more (to obtain cv_results_ and the A OOF probabilities)
    t0 = time.time()
    srch = RandomizedSearchCV(XGBClassifier(tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss'), sp, n_iter=10, cv=inner,
                              scoring='balanced_accuracy', random_state=fi, n_jobs=1).fit(S, ytr, groups=gtr)
    bpA = srch.best_params_
    assert {k: float(v) for k, v in bpA.items()} == Ajs['bp']
    pxA = srch.best_estimator_.predict_proba(Ste)[:, 1]; assert np.array_equal(pxA, Anz['XGB'])
    oofA = cross_val_predict(xgb(**bpA), S, ytr, cv=inner, groups=gtr, method='predict_proba')[:, 1:]
    scA = StandardScaler().fit(S)
    pstA = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([scA.transform(S), oofA]), ytr).predict_proba(np.hstack([scA.transform(Ste), pxA[:, None]]))[:, 1]
    assert np.array_equal(pstA, Anz['Stack'])
    tf['A_search_oof_stack_rerun'] = time.time() - t0
    # identity checks: candidates, inner splits, explicit refit
    cands = list(ParameterSampler(sp, 10, random_state=fi))
    cand_same = len(cands) == len(srch.cv_results_['params']) and all(c == p for c, p in zip(cands, srch.cv_results_['params']))
    assert cand_same
    spS = list(inner.split(S, ytr, gtr)); splits = list(inner.split(Xtr, ytr, gtr))
    split_same = all(np.array_equal(u[0], v[0]) and np.array_equal(u[1], v[1]) for u, v in zip(spS, splits))
    assert split_same
    refit_same = bool(np.array_equal(xgb(**bpA).fit(S, ytr).predict_proba(Ste)[:, 1], pxA)); assert refit_same
    # self-check: manual loops with the outer-selected features must reproduce A exactly
    t0 = time.time()
    _, meansC, bestC = tune(Xtr, ytr, splits, [sel_out] * 3, cands)
    oofC = oof_loop(Xtr, ytr, splits, [sel_out] * 3, bpA)
    chk = dict(mean_scores_equal=bool(np.array_equal(meansC, srch.cv_results_['mean_test_score'])),
               max_abs_mean_score_diff=float(np.max(np.abs(meansC - srch.cv_results_['mean_test_score']))),
               best_index_manual=bestC, best_index_search=int(srch.best_index_), best_index_equal=bestC == int(srch.best_index_),
               oof_equal=bool(np.array_equal(oofC, oofA)), max_abs_oof_diff=float(np.max(np.abs(oofC - oofA))))
    tf['self_check'] = time.time() - t0
    print('fold', fi, 'self-check', chk, flush=True)
    assert chk['mean_scores_equal'] and chk['best_index_equal'] and chk['oof_equal'], 'STOP: self-check failed'
    # B: SHAP top 20 on each inner training part
    t0 = time.time(); sel_k = [shap_top20(Xtr[itr], ytr[itr]) for itr, _ in splits]; tf['B_inner_shap'] = time.time() - t0
    t0 = time.time(); scB, meansB, bestB = tune(Xtr, ytr, splits, sel_k, cands); bpB = cands[bestB]; tf['B_tuning'] = time.time() - t0
    t0 = time.time(); oofB = oof_loop(Xtr, ytr, splits, sel_k, bpB); tf['B_oof'] = time.time() - t0
    t0 = time.time()
    pxB = xgb(**bpB).fit(S, ytr).predict_proba(Ste)[:, 1]
    scB_ = StandardScaler().fit(S)
    pstB = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([scB_.transform(S), oofB]), ytr).predict_proba(np.hstack([scB_.transform(Ste), pxB[:, None]]))[:, 1]
    tf['B_final'] = time.time() - t0
    same = bestB == int(srch.best_index_)
    if same: assert np.array_equal(pxA, pxB)
    np.savez(os.path.join(B_WORK, f'f{fi}.npz'), te=te, rows=idx_rows[te], y=yte, XGB=pxB, Stack=pstB)
    json.dump({'fold': fi, 'sel': [F[i] for i in sel_out], 'mi20': None, 'bp': {k: float(v) for k, v in bpB.items()}}, open(os.path.join(B_WORK, f'f{fi}.json'), 'w'))
    OOF[fi] = (oofA.ravel(), oofB.ravel(), ytr)
    fold_info.append(dict(
        fold=fi, n_train=int(len(tr)), n_test=int(len(te)),
        inner_split_sizes=[[int(len(i)), int(len(v))] for i, v in splits],
        candidates=[{k: float(v) for k, v in c.items()} for c in cands],
        candidates_identical_to_search=cand_same, inner_splits_identical=split_same, explicit_refit_identical=refit_same, self_check=chk,
        A=dict(best_index=int(srch.best_index_), best_params={k: float(v) for k, v in bpA.items()}, mean_inner_score=float(srch.best_score_),
               mean_inner_scores=[float(v) for v in srch.cv_results_['mean_test_score']]),
        B=dict(best_index=bestB, best_params={k: float(v) for k, v in bpB.items()}, mean_inner_score=float(meansB[bestB]),
               mean_inner_scores=[float(v) for v in meansB], split_scores=scB.tolist()),
        same_candidate=same, xgb_test_predictions_identical=bool(np.array_equal(pxA, pxB)),
        outer_top20=[F[i] for i in sel_out], inner_top20=[[F[i] for i in s] for s in sel_k],
        overlap_with_outer=[int(len(set(s) & set(sel_out))) for s in sel_k],
        oof_A_vs_B=dict(max_abs_diff=float(np.max(np.abs(oofA - oofB))), mean_abs_diff=float(np.mean(np.abs(oofA - oofB))),
                        label_changes_at_0_5=int(((oofA >= .5) != (oofB >= .5)).sum())),
        seconds={k: round(v, 1) for k, v in tf.items()}))
    print('fold', fi, 'A', fold_info[-1]['A']['best_index'], 'B', bestB, 'overlap', fold_info[-1]['overlap_with_outer'], {k: round(v, 1) for k, v in tf.items()}, flush=True)

# B pooled metrics with the copied aggregate()
a.variant = 'B'; a.out = B_OUT; WORK = B_WORK
t0 = time.time(); aggregate(); T['B_aggregate'] = time.time() - t0
resB = json.load(open(os.path.join(B_OUT, '02_binary_B.json')))

# ------------------------------------------------------------------ paired comparison A vs B (same records)
def load(wd):
    fs = [np.load(os.path.join(wd, f'f{i}.npz')) for i in range(5)]
    return fs, np.concatenate([f['te'] for f in fs]), np.concatenate([f['y'] for f in fs])


fA, teA, yA = load(A_WORK); fB, teB, yB = load(B_WORK)
assert np.array_equal(teA, teB) and np.array_equal(yA, yB)
grp = Gv[teA]; paired = {}
for m in ['Stack', 'XGB']:
    pa = np.concatenate([f[m] for f in fA]); pb = np.concatenate([f[m] for f in fB])
    ca = (pa >= .5).astype(int) == yA; cb = (pb >= .5).astype(int) == yA
    n01 = int((ca & ~cb).sum()); n10 = int((~ca & cb).sum())
    pv = mcnemar([[0, n01], [n10, 0]], exact=True).pvalue                 # as 05_validity.py (S1)
    def recs(mask):
        return [dict(row=int(r), group=str(g), cls='ransomware' if yy else 'benign', p_A=float(u), p_B=float(v))
                for r, g, yy, u, v in zip(teA[mask], grp[mask], yA[mask], pa[mask], pb[mask])]
    paired[m] = dict(only_A_right=n01, only_B_right=n10, both_right=int((ca & cb).sum()), both_wrong=int((~ca & ~cb).sum()),
                     mcnemar_exact_p=float(pv), records_only_A_right=recs(ca & ~cb), records_only_B_right=recs(~ca & cb),
                     groups_only_A_right=dict(Counter(grp[ca & ~cb])), groups_only_B_right=dict(Counter(grp[~ca & cb])),
                     identical_probabilities=int((pa == pb).sum()), n=int(len(yA)),
                     max_abs_probability_diff=float(np.max(np.abs(pa - pb))))
    print(m, 'only A right', n01, 'only B right', n10, 'McNemar exact p', pv, flush=True)

KEYS = ['TP', 'FN', 'FP', 'TN', 'acc', 'acc_clusterboot', 'bal', 'recall', 'recall_progboot', 'fpr', 'fpr_wilson', 'prog_full', 'progs']
R.update(dict(
    environment=dict(python=sys.version, n_jobs=NJ),
    pooled={m: dict(A={k: resA['models'][m][k] for k in KEYS}, B={k: resB['models'][m][k] for k in KEYS}) for m in ['Stack', 'XGB']},
    pooled_full=dict(A=resA, B=resB),
    folds=fold_info, paired=paired,
    seconds=dict({k: round(v, 1) for k, v in T.items()},
                 per_fold_parts_total={k: round(sum(f['seconds'][k] for f in fold_info), 1) for k in fold_info[0]['seconds']})))
save_json(R, os.path.join(args.out, '08_nested_sensitivity.json'))
