"""06 - Feature-space adversarial robustness (Chapter 3 Section 3.8, Chapter 4 Section 4.8, Tables 4.13 and 4.14; S3).

Per outer fold of the binary task (StratifiedGroupKFold 5, seed 42): SHAP-20 on the training fold;
logistic-regression surrogate on standardised features; FGSM and PGD (ART; PGD 40 steps of eps/10) on the
ransomware test snapshots; projection to the training range, rounding of integer features and clipping of
ratio features; transfer of the adversarial examples to XGBoost (200 trees, depth 4), random forest (300
trees) and the stacked ensemble. Budgets eps = 0.1, 0.25, 0.5, 1, 2 (SD units). Also records the S3
diagnostics (FGSM-PGD difference, distances after projection, share of clipped values).

Usage:  python 06_adversarial.py --data CSV [--fold 0] [--out results]
"""
import argparse, os, json, time
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
import shap
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from art.estimators.classification.scikitlearn import ScikitlearnLogisticRegression
from art.attacks.evasion import FastGradientMethod, ProjectedGradientDescent
from thesis.common import Data, save_json, load_json

EPS = [0.1, 0.25, 0.5, 1.0, 2.0]
ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--fold', type=int, default=None)
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=2)
a = ap.parse_args(); NJ = a.n_jobs
WORK = os.path.join(a.out, 'work', '06_adversarial'); os.makedirs(WORK, exist_ok=True)
D = Data(a.data); F, X, y, G, d = D.F, D.X, D.y, D.G, D.d


def run(fi):
    t0 = time.time(); tr, te = D.OUTER[fi]; Xtr, ytr, gtr = X[tr], y[tr], G[tr]
    m0 = XGBClassifier(n_estimators=120, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xtr, ytr)
    sub = np.random.RandomState(0).choice(len(Xtr), 2000, replace=False)
    sv = np.array(shap.TreeExplainer(m0).shap_values(Xtr[sub])); idx = np.argsort(np.abs(sv).mean(0).ravel())[::-1][:20]
    S = Xtr[:, idx]; sel = [F[i] for i in idx]
    is_int = np.array([np.allclose(d[f], d[f].round()) for f in sel]); is_ratio = np.array([d[f].min() >= 0 and d[f].max() <= 1 for f in sel])
    lo, hi = S.min(0), S.max(0)
    sc = StandardScaler().fit(S); lr = LogisticRegression(max_iter=3000).fit(sc.transform(S), ytr)
    xp = dict(n_estimators=200, max_depth=4, learning_rate=0.1, subsample=0.9, colsample_bytree=0.9, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss')
    xgb = XGBClassifier(**xp).fit(S, ytr); rf = RandomForestClassifier(300, n_jobs=NJ, random_state=0).fit(S, ytr)
    oof = cross_val_predict(XGBClassifier(**xp), S, ytr, cv=StratifiedGroupKFold(3, shuffle=True, random_state=1), groups=gtr, method='predict_proba')[:, 1:]
    ms = StandardScaler().fit(S); meta = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([ms.transform(S), oof]), ytr)

    def preds(R):
        px = xgb.predict_proba(R)[:, 1]
        return {'LogReg(target)': lr.predict(sc.transform(R)), 'XGB': (px >= .5).astype(int), 'RF': rf.predict(R),
                'Stack': (meta.predict_proba(np.hstack([ms.transform(R), px[:, None]]))[:, 1] >= .5).astype(int)}

    def project(Za):
        R = np.clip(sc.inverse_transform(Za), lo, hi); R[:, is_int] = np.round(R[:, is_int]); R[:, is_ratio] = np.clip(R[:, is_ratio], 0, 1); return R
    Rte = X[te][y[te] == 1][:, idx]; Zte = sc.transform(Rte); art = ScikitlearnLogisticRegression(model=lr)
    res = {'fold': fi, 'n_ransom_test': int(len(Rte)), 'n_int_features': int(is_int.sum()), 'clean': {k: float(v.mean()) for k, v in preds(Rte).items()},
           'attacks': [], 'diagnostics': []}
    for eps in EPS:
        Z = {}
        for name, atk in [('FGSM', FastGradientMethod(art, eps=eps)), ('PGD', ProjectedGradientDescent(art, eps=eps, eps_step=eps / 10, max_iter=40, verbose=False))]:
            Z[name] = atk.generate(x=Zte, y=np.eye(2)[np.ones(len(Zte), int)])
            R = project(Z[name]); p = preds(R)
            res['attacks'].append({'eps': eps, 'attack': name, 'recall': {k: float(v.mean()) for k, v in p.items()},
                                   'mean_changed_features': float((np.abs(R - Rte) > 1e-9).sum(1).mean())})
        Rf, Rp = project(Z['FGSM']), project(Z['PGD']); post = sc.transform(Rf) - Zte
        res['diagnostics'].append(dict(eps=eps, max_abs_diff_fgsm_pgd_scaled=float(np.abs(Z['FGSM'] - Z['PGD']).max()),
                                       max_abs_diff_after_projection=float(np.abs(Rf - Rp).max()),
                                       sign_agreement=float(np.mean(np.sign(Z['FGSM'] - Zte) == np.sign(Z['PGD'] - Zte))),
                                       linf_post_median=float(np.median(np.abs(post).max(1))), l2_post_median=float(np.median(np.linalg.norm(post, axis=1))),
                                       frac_feat_clipped=float(np.mean((sc.inverse_transform(Z['FGSM']) < lo) | (sc.inverse_transform(Z['FGSM']) > hi)))))
    res['sec'] = round(time.time() - t0)
    json.dump(res, open(os.path.join(WORK, f'fold{fi}.json'), 'w')); print('fold', fi, 'done', res['sec'], 's', flush=True)


for fi in ([a.fold] if a.fold is not None else range(5)):
    if a.fold is None and os.path.exists(os.path.join(WORK, f'fold{fi}.json')):
        print('fold', fi, 'already done, skipped'); continue
    run(fi)

if all(os.path.exists(os.path.join(WORK, f'fold{i}.json')) for i in range(5)):
    R = [load_json(os.path.join(WORK, f'fold{i}.json')) for i in range(5)]
    models = list(R[0]['clean'])
    tab = {'0': {m: dict(mean=np.mean([r['clean'][m] for r in R]) * 100, sd=np.std([r['clean'][m] for r in R]) * 100) for m in models}}
    fgsm_eq_pgd = True
    for eps in EPS:
        rows = [[x for x in r['attacks'] if x['eps'] == eps] for r in R]
        f_ = [[x for x in rr if x['attack'] == 'FGSM'][0] for rr in rows]; p_ = [[x for x in rr if x['attack'] == 'PGD'][0] for rr in rows]
        fgsm_eq_pgd &= all(f['recall'] == p['recall'] for f, p in zip(f_, p_))
        tab[str(eps)] = {m: dict(mean=np.mean([f['recall'][m] for f in f_]) * 100, sd=np.std([f['recall'][m] for f in f_]) * 100) for m in models}
        tab[str(eps)]['changed_features'] = float(np.mean([f['mean_changed_features'] for f in f_]))
    diag = {str(eps): {k: float(np.mean([[x for x in r['diagnostics'] if x['eps'] == eps][0][k] for r in R]))
                       for k in ['max_abs_diff_fgsm_pgd_scaled', 'linf_post_median', 'l2_post_median', 'frac_feat_clipped', 'sign_agreement']} for eps in EPS}
    overall_max = max(x['max_abs_diff_fgsm_pgd_scaled'] for r in R for x in r['diagnostics'])
    save_json(dict(recall=tab, fgsm_equals_pgd_recall=bool(fgsm_eq_pgd), diagnostics_fold_mean=diag, max_fgsm_pgd_diff_overall=overall_max,
                   n_ransom_test=[r['n_ransom_test'] for r in R], n_int_features=[r['n_int_features'] for r in R]), os.path.join(a.out, '06_adversarial.json'))
