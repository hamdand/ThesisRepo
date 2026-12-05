"""03 - Leave-one-family-out (LOFO) detection of held-out ransomware families
(Chapter 3 Section 3.7, Chapter 4 Section 4.5, Table 4.7; earliest-available-snapshot count of S4).

For each held-out family: train on the other four families (all snapshots) plus 80% of the benign records
(benign shuffled with seed 0; the same 5,859 benign test records in every split); SHAP-20 on the training
data; XGBoost 200 trees depth 4; random forest 300 trees; stacked ensemble (OOF XGB + MLP 64-32).
A program counts as detected at snapshot 1 only if all its snapshot-1 records are detected.

Usage:  python 03_lofo.py --data CSV [--family Ako] [--out results]
"""
import argparse, os, json, time
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
import shap
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from thesis.common import CONST, FAMS_ORDER, save_json, load_json

ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--family', default=None, choices=FAMS_ORDER)
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=2)
a = ap.parse_args(); NJ = a.n_jobs
WORK = os.path.join(a.out, 'work', '03_lofo'); os.makedirs(WORK, exist_ok=True)

df = pd.read_csv(a.data); df.columns = [c.strip() for c in df.columns]; df['Class'] = df['Class'].str.strip()
F = [c for c in df.columns if c not in ('Category', 'Class') + tuple(CONST)]
rw = df[df.Category.str.startswith('Ransomware')].copy()
p = rw.Category.str.extract(r'^[^-]+-(?P<fam>[^-]+)-(?P<hash>.+)-(?P<snap>\d+)\.raw$')
rw['fam'] = p.fam; rw['snap'] = p.snap.astype(int); rw['sid'] = p.fam + '-' + p.hash
bn = df[df.Class == 'Benign'].sample(frac=1, random_state=0)
nbt = int(len(bn) * 0.2); bte, btr = bn.iloc[:nbt], bn.iloc[nbt:]   # benign: fixed 80/20 row split


def run(held):
    t0 = time.time()
    trm = rw[rw.fam != held]; tem = rw[rw.fam == held]
    Xtr = np.vstack([trm[F].values, btr[F].values]).astype(float); ytr = np.r_[np.ones(len(trm)), np.zeros(len(btr))].astype(int)
    gtr = np.r_[trm.sid.values, [f'b{i}' for i in range(len(btr))]]
    m0 = XGBClassifier(n_estimators=120, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xtr, ytr)
    sub = np.random.RandomState(0).choice(len(Xtr), 2000, replace=False)
    sv = np.array(shap.TreeExplainer(m0).shap_values(Xtr[sub])); idx = np.argsort(np.abs(sv).mean(0).ravel())[::-1][:20]
    S = Xtr[:, idx]
    xp = dict(n_estimators=200, max_depth=4, learning_rate=0.1, subsample=0.9, colsample_bytree=0.9, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss')
    xgb = XGBClassifier(**xp).fit(S, ytr)
    rf = RandomForestClassifier(300, n_jobs=NJ, random_state=0).fit(S, ytr)
    oof = cross_val_predict(XGBClassifier(**xp), S, ytr, cv=StratifiedGroupKFold(3, shuffle=True, random_state=1), groups=gtr, method='predict_proba')[:, 1:]
    sc = StandardScaler().fit(S); meta = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([sc.transform(S), oof]), ytr)

    def pred(Xr):
        Z = Xr[:, idx]; px = xgb.predict_proba(Z)[:, 1]
        return {'Stack': (meta.predict_proba(np.hstack([sc.transform(Z), px[:, None]]))[:, 1] >= .5).astype(int),
                'XGB': (px >= .5).astype(int), 'RF': rf.predict(Z).astype(int)}
    Pm = pred(tem[F].values.astype(float)); Pb = pred(bte[F].values.astype(float))
    out = {'held': held, 'n_programs': int(tem.sid.nunique()), 'n_snapshots': int(len(tem)), 'n_benign_test': int(len(bte)), 'models': {}}
    for k in Pm:
        t = tem.assign(h=Pm[k])
        prog = t.groupby('sid').h.agg(['sum', 'count'])
        s1p = t[t.snap == 1].groupby('sid').h.agg(['sum', 'count'])
        first = t[t.snap == t.groupby('sid').snap.transform('min')].groupby('sid').h.agg(['sum', 'count'])
        nos1 = first.drop(index=s1p.index, errors='ignore')
        out['models'][k] = {'s1_programs': int(len(s1p)), 's1_detected': int((s1p['sum'] == s1p['count']).sum()),
                            'snap_hits': int(t.h.sum()), 'prog_all_detected': int((prog['sum'] == prog['count']).sum()),
                            'prog_any_detected': int((prog['sum'] > 0).sum()),
                            'earliest_programs': int(len(first)), 'earliest_detected': int((first['sum'] == first['count']).sum()),
                            'no_s1_programs': int(len(nos1)), 'no_s1_detected': int((nos1['sum'] == nos1['count']).sum()),
                            'benign_fp': int(Pb[k].sum())}
    out['sec'] = round(time.time() - t0)
    json.dump(out, open(os.path.join(WORK, f'{held}.json'), 'w')); print(held, 'done', out['sec'], 's', flush=True)


for held in ([a.family] if a.family else FAMS_ORDER):
    if a.family is None and os.path.exists(os.path.join(WORK, f'{held}.json')):
        print(held, 'already done, skipped'); continue
    run(held)

if all(os.path.exists(os.path.join(WORK, f'{h}.json')) for h in FAMS_ORDER):
    per = {h: load_json(os.path.join(WORK, f'{h}.json')) for h in FAMS_ORDER}
    tot = {m: {k: sum(per[h]['models'][m][k] for h in FAMS_ORDER) for k in per['Ako']['models'][m]} for m in ['Stack', 'XGB', 'RF']}
    save_json(dict(per_family=per, total=tot), os.path.join(a.out, '03_lofo.json'))
