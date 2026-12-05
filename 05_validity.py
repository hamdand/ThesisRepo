"""05 - Dataset validity analyses and supervisor checks E1-E4 and S1-S9
(Chapter 3 Section 3.9, Chapter 4 Sections 4.2.2, 4.3, 4.4, 4.6 and 4.9; Tables 4.2, 4.3, 4.6, 4.9, 4.10, 4.15, 4.17).

Parts (--part, default: all):
  e3      single-feature threshold rules, in-sample and held out; fully nested best rule      Table 4.15
  e1      progressive removal of features (peeling) and correlated substitutes               Table 4.17
          (the nested pipeline without the 19 features is 02_binary_nested.py --variant e1main / e1fold)
  e2      benign dependence: duplicates, nearest-neighbour distances, isolated benign records  Section 4.9.4
          (requires results of 02_binary_nested.py --variant base7 for the isolated-record FPR)
          (the regrouped pipelines are 02_binary_nested.py --variant gdup / gc01 / gc025 / gk200)
  e4      number of SHAP features chosen inside the training folds, family and binary task  Table 4.3
  s1      stacked ensemble vs RF / XGB: McNemar, bootstrap, Brier, ECE; SHAP-20 vs MI-20      Table 4.6
          (requires 02_binary_nested.py --variant base7)
  s5      LightGBM family accuracy over five seeds; stronger regularisation                  Table 4.10
  s6      untuned family stack with 20 vs 52 features                                         Table 4.10
  s7      single snapshot vs sequence, matched per program                                    Table 4.9
  s8      leakage gap random vs program-grouped CV over five seeds; duplicates removed        Table 4.2
  s9      model size of stack / RF / XGB (outer fold 1); indicative Python timings            Table 4.6
          (requires 02_binary_nested.py --variant base7)
S2 (program bootstrap of accuracy) is computed by 02_binary_nested.py, S3 (FGSM vs PGD) by 06_adversarial.py,
S4 (missing / repeated first snapshots, earliest-snapshot LOFO) by 01_data_prep.py and 03_lofo.py.

Usage:  python 05_validity.py --data CSV [--part e3] [--out results]
"""
import argparse, os, json, time, pickle
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_val_predict
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from statsmodels.stats.proportion import proportion_confint as ci
from statsmodels.stats.contingency_tables import mcnemar
from thesis.common import Data, best_rule, apply_rule, save_json, load_json

PARTS = ['e3', 'e1', 'e2', 'e4', 's1', 's5', 's6', 's7', 's8', 's9']
ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--part', default='all', choices=['all'] + PARTS)
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=2)
a = ap.parse_args(); NJ = a.n_jobs
D = Data(a.data); F, X, y, G, d, OUTER, SNAP, FAM = D.F, D.X, D.y, D.G, D.d, D.OUTER, D.SNAP, D.FAM
Xf, yf, Gf, Sf, FAMS, rw = D.Xf, D.yf, D.Gf, D.Sf, D.FAMS, D.rw
BASE7 = os.path.join(a.out, 'work', '02_base7')


def need_base7():
    if not all(os.path.exists(os.path.join(BASE7, f'f{i}.npz')) for i in range(5)):
        raise SystemExit('Run 02_binary_nested.py --variant base7 first (predictions are needed for this part).')
    fs = [np.load(os.path.join(BASE7, f'f{i}.npz')) for i in range(5)]
    return fs, np.concatenate([f['te'] for f in fs]), np.concatenate([f['y'] for f in fs])


def rules_table():
    ins = {f: best_rule(X[:, j], y) for j, f in enumerate(F)}
    held = {f: np.zeros(len(y), int) for f in F}; foldacc = {f: [] for f in F}; pred_best = np.zeros(len(y), int); chosen = []
    for k, (tr, te) in enumerate(OUTER):
        best = (-1, None)
        for j, f in enumerate(F):
            acc, op, t = best_rule(X[tr, j], y[tr]); pp = apply_rule(X[te, j], op, t); held[f][te] = pp; foldacc[f].append((pp == y[te]).mean())
            if acc > best[0]: best = (acc, j, op, t)
        acc, j, op, t = best; pred_best[te] = apply_rule(X[te, j], op, t); chosen.append((F[j], op, float(t), acc))
    rows = []
    for f in F:
        pp = held[f]
        rows.append(dict(f=f, ins=ins[f][0] * 100, op=ins[f][1], thr=float(ins[f][2]), cv=(pp == y).mean() * 100, cv_sd=np.std(foldacc[f]) * 100,
                         fn=int(((pp == 0) & (y == 1)).sum()), fp=int(((pp == 1) & (y == 0)).sum()),
                         benign_median=float(d.loc[y == 0, f].median()), ransomware_median=float(d.loc[y == 1, f].median())))
    return pd.DataFrame(rows).sort_values('ins', ascending=False).reset_index(drop=True), pred_best, chosen


def part_e3():
    R, pb, chosen = rules_table()
    tp = int(((pb == 1) & (y == 1)).sum()); fn = int(((pb == 0) & (y == 1)).sum()); fp = int(((pb == 1) & (y == 0)).sum()); tn = int(((pb == 0) & (y == 0)).sum())
    hit = (pb == y).astype(int); s = pd.DataFrame({'g': G, 'h': hit}).groupby('g').h.agg(['sum', 'count'])
    rng = np.random.RandomState(0); sm, ct = s['sum'].values, s['count'].values; bs = []
    for _ in range(2000):
        i = rng.randint(0, len(s), len(s)); bs.append(sm[i].sum() / ct[i].sum())
    lo, hi = ci(tp + tn, len(y), method='wilson')
    return dict(rules=R.to_dict('records'), n_ins_ge99=int((R.ins >= 99).sum()), n_ins_ge95=int((R.ins >= 95).sum()),
                n_cv_ge99=int((R.cv >= 99).sum()), n_cv_ge95=int((R.cv >= 95).sum()), list19=list(R.f[:19]),
                nested=dict(acc=hit.mean() * 100, wilson=[lo * 100, hi * 100], boot=[np.percentile(bs, 2.5) * 100, np.percentile(bs, 97.5) * 100],
                            TP=tp, FN=fn, FP=fp, TN=tn, chosen=chosen))


def part_e1():
    from xgboost import XGBClassifier
    from scipy.stats import spearmanr
    R, _, _ = rules_table(); R = R.set_index('f'); L19 = list(R.index[:19]); rest = [f for f in F if f not in L19]
    rho = pd.DataFrame(spearmanr(d[F].values).statistic, index=F, columns=F).abs()
    T = pd.DataFrame({'cv_rule_acc': R.loc[rest, 'cv'], 'max_rho_with_19': rho.loc[rest, L19].max(1), 'most_corr': rho.loc[rest, L19].idxmax(1)}).sort_values('cv_rule_acc', ascending=False)

    def cv(feats):
        idx = [F.index(f) for f in feats]; pr = np.zeros(len(y), int)
        for tr, te in OUTER:
            m = XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.1, tree_method='hist', n_jobs=NJ, verbosity=0).fit(X[tr][:, idx], y[tr]); pr[te] = m.predict(X[te][:, idx])
        rec = pr[y == 1].mean(); tnr = 1 - pr[y == 0].mean(); return (pr == y).mean() * 100, (rec + tnr) / 2 * 100, rec * 100, (1 - tnr) * 100
    order = list(R.sort_values('cv', ascending=False).index); cur = list(F); curve = []
    for n in range(0, 52):
        if n in (0, 19) or (n > 19 and n % 2 == 1) or n >= 40:
            if not cur: break
            acc = cv(cur); curve.append(dict(removed=n, kept=len(cur), acc=acc[0], bal=acc[1], recall=acc[2], fpr=acc[3])); print('peeling', curve[-1], flush=True)
            if acc[1] < 75: break
        cur = [f for f in cur if f != order[n]]
    return dict(peeling=curve, n_rho_ge08=int((T.max_rho_with_19 >= 0.8).sum()), n_rho_ge06=int((T.max_rho_with_19 >= 0.6).sum()),
                substitutes=T.reset_index().rename(columns={'index': 'f'}).head(15).to_dict('records'))


def part_e2():
    from sklearn.neighbors import NearestNeighbors
    from sklearn.preprocessing import StandardScaler
    out = {}
    key = pd.Series([r.tobytes() for r in X]); cross = 0
    for tr, te in OUTER:
        trk = set(key[tr][y[tr] == 0]); cross += sum(1 for kk in key[te][y[te] == 0] if kk in trk)
    out['benign_test_with_identical_benign_training_vector'] = int(cross)
    Z = StandardScaler().fit(X).transform(X); B = np.where(y == 0)[0]
    dist, _ = NearestNeighbors(n_neighbors=2).fit(Z[B]).kneighbors(Z[B]); nnd = dist[:, 1]
    rdf = pd.DataFrame({'g': G, 's': SNAP, 'i': np.arange(len(y))})[y == 1].sort_values(['g', 's']); cons = []
    for _, s in rdf.groupby('g'):
        ii = s.i.values; cons += [np.linalg.norm(Z[p] - Z[q]) for p, q in zip(ii[:-1], ii[1:])]
    out['benign_nn_distance_median'] = float(np.median(nnd)); out['consecutive_snapshot_distance_median'] = float(np.median(cons))
    within = {}; nn_tr = np.zeros(len(y))
    for tr, te in OUTER:
        btr = tr[y[tr] == 0]; bte = te[y[te] == 0]
        dd, _ = NearestNeighbors(n_neighbors=1).fit(Z[btr]).kneighbors(Z[bte]); nn_tr[bte] = dd[:, 0]
    for tau in [0.1, 0.5]:
        c = int((nn_tr[B] <= tau + 1e-12).sum()); within[str(tau)] = dict(n=c, pct=c / len(B) * 100)
    out['benign_test_with_training_neighbour_within'] = within
    # RECONSTRUCTED (original code not saved): false positives of the main analysis among isolated benign test records
    if all(os.path.exists(os.path.join(BASE7, f'f{i}.npz')) for i in range(5)):
        fs, te, yy = need_base7(); iso = {}
        for tau in [0.5, 1.0]:
            mask = (yy == 0) & (nn_tr[te] > tau); r_ = {'n': int(mask.sum())}
            for m in ['Stack', 'RF', 'XGB']:
                pr = (np.concatenate([f[m] for f in fs]) >= .5).astype(int); fp = int(pr[mask].sum()); lo, hi = ci(fp, int(mask.sum()), method='beta')
                r_[m] = dict(fp=fp, fpr=fp / mask.sum() * 100, exact_ci=[lo * 100, hi * 100])
            iso[str(tau)] = r_
        out['isolated_benign_records_RECONSTRUCTED'] = iso
    return out


def part_e4():
    import shap
    from xgboost import XGBClassifier
    KS = [5, 10, 15, 20, 25, 30, 52]; out = {}
    for task in ['family', 'binary']:
        if task == 'family':
            Xt, yt, Gt = Xf, yf, Gf

            def rank(Xa, ya):
                m = XGBClassifier(n_estimators=120, max_depth=5, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='mlogloss').fit(Xa, ya)
                sub = np.random.RandomState(0).choice(len(Xa), min(1500, len(Xa)), replace=False)
                sv = np.array(shap.TreeExplainer(m).shap_values(Xa[sub])); return np.argsort(np.abs(sv).mean(axis=(0, 2)))[::-1]
            mk = lambda: XGBClassifier(n_estimators=150, max_depth=5, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='mlogloss'); score = accuracy_score
        else:
            Xt, yt, Gt = X, y, G

            def rank(Xa, ya):
                m = XGBClassifier(n_estimators=120, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xa, ya)
                sub = np.random.RandomState(0).choice(len(Xa), 2000, replace=False)
                sv = np.array(shap.TreeExplainer(m).shap_values(Xa[sub])); return np.argsort(np.abs(sv).mean(0).ravel())[::-1]
            mk = lambda: XGBClassifier(n_estimators=150, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss'); score = balanced_accuracy_score
        outer = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(Xt, yt, Gt))
        sweep = {k: [] for k in KS}; nested = []
        for fi, (tr, te) in enumerate(outer):
            order = rank(Xt[tr], yt[tr])
            for k in KS: sweep[k].append(score(yt[te], mk().fit(Xt[tr][:, order[:k]], yt[tr]).predict(Xt[te][:, order[:k]])))
            inner = StratifiedGroupKFold(3, shuffle=True, random_state=1); ik = {k: [] for k in KS}
            for itr, iva in inner.split(Xt[tr], yt[tr], Gt[tr]):
                p_, q_ = tr[itr], tr[iva]; o = rank(Xt[p_], yt[p_])
                for k in KS: ik[k].append(score(yt[q_], mk().fit(Xt[p_][:, o[:k]], yt[p_]).predict(Xt[q_][:, o[:k]])))
            im = {k: np.mean(v) for k, v in ik.items()}; best = max(im.values()); kc = min(k for k in KS if im[k] == best)
            nested.append(dict(fold=fi, k=kc, outer=score(yt[te], mk().fit(Xt[tr][:, order[:kc]], yt[tr]).predict(Xt[te][:, order[:kc]]))))
            print('e4', task, nested[-1], flush=True)
        out[task] = dict(sweep={str(k): dict(mean=np.mean(v) * 100, sd=np.std(v) * 100) for k, v in sweep.items()},
                         nested=dict(mean=np.mean([n['outer'] for n in nested]) * 100, sd=np.std([n['outer'] for n in nested]) * 100, k=[n['k'] for n in nested]))
    return out


def part_s1():
    fs, te, yy = need_base7()
    P = {m: np.concatenate([f[m] for f in fs]) for m in ['Stack', 'RF', 'XGB', 'LightGBM', 'LogReg', 'XGB_MI20']}
    c = {m: ((P[m] >= .5).astype(int) == yy) for m in P}
    out = {'note': 'XGB_vs_XGB_MI20 and brier_diff_* are RECONSTRUCTED (original code not saved); the other entries are s1.py.'}
    for x_, z_ in [('RF', 'Stack'), ('Stack', 'XGB'), ('RF', 'XGB'), ('XGB', 'XGB_MI20')]:
        n01 = int((c[x_] & ~c[z_]).sum()); n10 = int((~c[x_] & c[z_]).sum()); pv = mcnemar([[0, n01], [n10, 0]], exact=True).pvalue
        g = G[te]; dfp = pd.DataFrame({'g': g, 'd': c[x_].astype(int) - c[z_].astype(int)}).groupby('g').d.agg(['sum', 'count'])
        rng = np.random.RandomState(0); sm, ct = dfp['sum'].values, dfp['count'].values; bs = []
        for _ in range(5000):
            i = rng.randint(0, len(dfp), len(dfp)); bs.append(sm[i].sum() / ct[i].sum() * 100)
        disc = pd.Series(g[c[x_] != c[z_]]).nunique()
        out[f'{x_}_vs_{z_}'] = dict(a_right_b_wrong=n01, b_right_a_wrong=n10, mcnemar_exact_p=pv, diff_pp=(c[x_].mean() - c[z_].mean()) * 100,
                                   boot95=[np.percentile(bs, 2.5), np.percentile(bs, 97.5)], discordant_groups=int(disc))

    def ece(p, yv, nb=10):
        bins = np.linspace(0, 1, nb + 1); e = 0
        for lo, hi in zip(bins[:-1], bins[1:]):
            m = (p >= lo) & (p < hi if hi < 1 else p <= hi)
            if m.sum(): e += m.mean() * abs(yv[m].mean() - p[m].mean())
        return e
    for m in ['Stack', 'RF', 'XGB', 'LightGBM', 'LogReg']:
        out[f'cal_{m}'] = dict(brier=np.mean((P[m] - yy) ** 2), ece=ece(P[m], yy), n_uncertain=int(((P[m] > 0.05) & (P[m] < 0.95)).sum()))
    g = G[te]
    for other in ['RF', 'XGB']:   # program bootstrap of the Brier difference (other - stack), 5,000 resamples
        dfb = pd.DataFrame({'g': g, 'd': (P[other] - yy) ** 2 - (P['Stack'] - yy) ** 2}).groupby('g').d.agg(['sum', 'count'])
        rng = np.random.RandomState(0); sm, ct = dfb['sum'].values, dfb['count'].values; bs = []
        for _ in range(5000):
            i = rng.randint(0, len(dfb), len(dfb)); bs.append(sm[i].sum() / ct[i].sum())
        out[f'brier_diff_{other}_minus_Stack'] = dict(diff=float(np.mean((P[other] - yy) ** 2) - np.mean((P['Stack'] - yy) ** 2)), boot95=[np.percentile(bs, 2.5), np.percentile(bs, 97.5)])
    return out


def lgbm(**k):
    from lightgbm import LGBMClassifier
    return LGBMClassifier(**k)


def part_s5():
    res = []
    for seed in [42, 1, 7, 13, 99]:
        pr = np.zeros(len(yf), int); tra = []
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(Xf, yf, Gf):
            m = lgbm(n_estimators=600, learning_rate=0.03, num_leaves=31, subsample=0.8, subsample_freq=1, colsample_bytree=0.7, verbose=-1, n_jobs=NJ, random_state=seed).fit(Xf[tr], yf[tr])
            pr[te] = m.predict(Xf[te]); tra.append(accuracy_score(yf[tr], m.predict(Xf[tr])))
        res.append(dict(seed=seed, acc=accuracy_score(yf, pr) * 100, train=np.mean(tra) * 100, rec=[(pr[yf == k] == k).mean() * 100 for k in range(5)])); print('s5', res[-1], flush=True)
    acc = [r['acc'] for r in res]
    cv = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(Xf, yf, Gf)); reg = []
    for nl, mcs, ne in [(31, 20, 600), (15, 50, 400), (7, 100, 300), (4, 200, 300)]:
        te_a = []; tr_a = []
        for tr, te in cv:
            m = lgbm(n_estimators=ne, learning_rate=0.03, num_leaves=nl, min_child_samples=mcs, subsample=0.8, subsample_freq=1, colsample_bytree=0.7, verbose=-1, n_jobs=NJ, random_state=0).fit(Xf[tr], yf[tr])
            te_a.append(accuracy_score(yf[te], m.predict(Xf[te]))); tr_a.append(accuracy_score(yf[tr], m.predict(Xf[tr])))
        reg.append(dict(num_leaves=nl, min_child=mcs, trees=ne, test=np.mean(te_a) * 100, sd=np.std(te_a) * 100, train=np.mean(tr_a) * 100)); print('s5b', reg[-1], flush=True)
    return dict(seeds=res, mean=np.mean(acc), sd=np.std(acc), min=min(acc), max=max(acc),
                recall_sd_max=float(np.max(np.std([r['rec'] for r in res], 0))), regularisation=reg)


def part_s6():
    import shap
    from xgboost import XGBClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.neural_network import MLPClassifier

    def shap_rank(Xtr, ytr):
        m = XGBClassifier(n_estimators=120, max_depth=5, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='mlogloss').fit(Xtr, ytr)
        sub = np.random.RandomState(0).choice(len(Xtr), min(1500, len(Xtr)), replace=False)
        sv = np.array(shap.TreeExplainer(m).shap_values(Xtr[sub])); return np.argsort(np.abs(sv).mean(axis=(0, 2)))[::-1]
    outer = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(Xf, yf, Gf)); res = {}
    for k in [20, 52]:
        accs = []; f1s = []
        for tr, te in outer:
            idx = shap_rank(Xf[tr], yf[tr])[:k]; Xtr, Xte = Xf[tr][:, idx], Xf[te][:, idx]
            base = XGBClassifier(n_estimators=200, max_depth=5, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='mlogloss')
            oof = cross_val_predict(base, Xtr, yf[tr], cv=StratifiedGroupKFold(5, shuffle=True, random_state=1), groups=Gf[tr], method='predict_proba', n_jobs=1)
            base.fit(Xtr, yf[tr]); sc = StandardScaler().fit(Xtr)
            meta = MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=400, random_state=0).fit(np.hstack([sc.transform(Xtr), oof]), yf[tr])
            pp = meta.predict(np.hstack([sc.transform(Xte), base.predict_proba(Xte)])); accs.append(accuracy_score(yf[te], pp)); f1s.append(f1_score(yf[te], pp, average='macro'))
        res[str(k)] = dict(acc=np.mean(accs) * 100, sd=np.std(accs) * 100, f1=np.mean(f1s) * 100); print('s6', k, res[str(k)], flush=True)
    return res


def part_s7():
    L1 = lambda: lgbm(n_estimators=600, learning_rate=0.03, num_leaves=31, subsample=0.8, subsample_freq=1, colsample_bytree=0.7, verbose=-1, n_jobs=NJ, random_state=0)
    L2 = lambda: lgbm(n_estimators=500, learning_rate=0.03, num_leaves=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.6, min_child_samples=10, verbose=-1, n_jobs=NJ, random_state=0)
    rw2 = rw.assign(g=Gf, s=Sf, y=yf)

    def seqfeat(dd):
        g = dd.groupby('g'); agg = pd.concat([g[F].mean().add_suffix('_mean'), g[F].std().fillna(0).add_suffix('_std'), g[F].min().add_suffix('_min'), g[F].max().add_suffix('_max')], axis=1)
        fs = dd.sort_values('s').groupby('g')[F]; return agg.join((fs.last() - fs.first()).add_suffix('_delta'))
    progs = pd.Series(yf, index=Gf).groupby(level=0).first(); P = progs.index.values
    outer = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(Xf, yf, Gf))
    pred = {k: pd.Series(-1, index=P) for k in ['earliest', 'vote', 'meanprob', 'seq_all', 'seq_1to3']}
    SA = seqfeat(rw2); S3 = seqfeat(rw2[rw2.s.isin([1, 2, 3])])
    for tr, te in outer:
        trp = np.unique(Gf[tr]); tep = np.unique(Gf[te])
        m = L1().fit(Xf[tr], yf[tr]); pp = m.predict_proba(Xf[te]); t = rw2.iloc[te].assign(p=pp.argmax(1))
        e = t[t.s == t.groupby('g').s.transform('min')].groupby('g').p.agg(lambda s: s.mode()[0]); pred['earliest'].loc[e.index] = e.values
        v = t.groupby('g').p.agg(lambda s: s.mode()[0]); pred['vote'].loc[v.index] = v.values
        mp = pd.DataFrame(pp, index=t.g).groupby(level=0).mean().idxmax(1); pred['meanprob'].loc[mp.index] = mp.values
        for nm, SS in [('seq_all', SA), ('seq_1to3', S3)]:
            a_ = [p for p in trp if p in SS.index]; b_ = [p for p in tep if p in SS.index]
            pred[nm].loc[b_] = L2().fit(SS.loc[a_].values, progs.loc[a_].values).predict(SS.loc[b_].values)
    out = {}
    for k, v in pred.items():
        v = v[v >= 0]; c = (v == progs.loc[v.index]); lo, hi = ci(c.sum(), len(c), method='wilson'); out[k] = dict(n=int(len(c)), acc=c.mean() * 100, ci=[lo * 100, hi * 100])
    ca = (pred['earliest'] == progs); cs = (pred['seq_all'] == progs); cv_ = (pred['vote'] == progs)
    n01 = int((cs & ~ca).sum()); n10 = int((~cs & ca).sum()); out['mcnemar_seq_vs_earliest'] = dict(seq_right_earliest_wrong=n01, earliest_right_seq_wrong=n10, p=mcnemar([[0, n01], [n10, 0]], exact=True).pvalue)
    n01 = int((cs & ~cv_).sum()); n10 = int((~cs & cv_).sum()); out['mcnemar_seq_vs_vote'] = dict(a=n01, b=n10, p=mcnemar([[0, n01], [n10, 0]], exact=True).pvalue)
    nsn = rw2.groupby('g').size(); ok = nsn[nsn == 10].index
    out['seq_all_only_10snap'] = dict(n=int(len(ok)), acc=(pred['seq_all'].loc[ok] == progs.loc[ok]).mean() * 100)
    out['earliest_only_10snap'] = dict(n=int(len(ok)), acc=(pred['earliest'].loc[ok] == progs.loc[ok]).mean() * 100)
    return out


def part_s8():
    from xgboost import XGBClassifier

    def gap(Xa, ya, Ga, seed):
        r = {}
        for nm, cv in [('random', StratifiedKFold(5, shuffle=True, random_state=seed).split(Xa, ya)), ('grouped', StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(Xa, ya, Ga))]:
            acc = [accuracy_score(ya[te], XGBClassifier(n_estimators=150, max_depth=5, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='mlogloss', random_state=seed).fit(Xa[tr], ya[tr]).predict(Xa[te])) for tr, te in cv]
            r[nm] = np.mean(acc) * 100; r[nm + '_sd'] = np.std(acc) * 100
        r['diff'] = r['random'] - r['grouped']; r['seed'] = seed; return r
    res = []
    for seed in [42, 1, 7, 13, 99]:
        res.append(gap(Xf, yf, Gf, seed)); print('s8', res[-1], flush=True)
    dd = [r['diff'] for r in res]
    keep = ~pd.Series([r.tobytes() for r in Xf]).duplicated().values
    dedup = []
    for seed in [42, 1, 7]:   # RECONSTRUCTED: the three seeds of the original run were not recorded
        dedup.append(gap(Xf[keep], yf[keep], Gf[keep], seed)); print('s8 dedup', dedup[-1], flush=True)
    return dict(seeds=res, diff_mean=np.mean(dd), diff_sd=np.std(dd), diff_min=min(dd), diff_max=max(dd), dedup_records=int(keep.sum()),
                dedup_RECONSTRUCTED=dedup)


def part_s9():
    from xgboost import XGBClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.neural_network import MLPClassifier
    from sklearn.ensemble import RandomForestClassifier
    need_base7()
    j = load_json(os.path.join(BASE7, 'f0.json')); tr, te = OUTER[0]; idx = [F.index(f) for f in j['sel']]; S = X[tr][:, idx]; ytr = y[tr]; gtr = G[tr]
    bp = {k: (int(v) if k in ('n_estimators', 'max_depth') else v) for k, v in j['bp'].items()}
    xgb = XGBClassifier(**bp, tree_method='hist', n_jobs=1, verbosity=0, eval_metric='logloss').fit(S, ytr)
    oof = cross_val_predict(XGBClassifier(**bp, tree_method='hist', n_jobs=1, verbosity=0, eval_metric='logloss'), S, ytr, cv=StratifiedGroupKFold(3, shuffle=True, random_state=1), groups=gtr, method='predict_proba')[:, 1:]
    sc = StandardScaler().fit(S); meta = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([sc.transform(S), oof]), ytr)
    rf = RandomForestClassifier(300, n_jobs=1, random_state=0).fit(S, ytr)
    stack = lambda Z: meta.predict_proba(np.hstack([sc.transform(Z), xgb.predict_proba(Z)[:, 1:]]))[:, 1]
    xdump = xgb.get_booster().trees_to_dataframe()
    out = {'size': dict(rf_trees=300, rf_nodes=int(sum(e.tree_.node_count for e in rf.estimators_)), rf_pickle_bytes=len(pickle.dumps(rf)),
                        xgb_trees=int(xdump.Tree.nunique()), xgb_nodes=int(len(xdump)), stack_pickle_bytes=len(pickle.dumps((sc, xgb, meta))),
                        mlp_params=int(sum(w.size for w in meta.coefs_) + sum(b.size for b in meta.intercepts_)))}
    Zt = X[te][:, idx]
    for name, f in [('Stack', stack), ('RF', lambda Z: rf.predict_proba(Z)[:, 1]), ('XGB', lambda Z: xgb.predict_proba(Z)[:, 1])]:
        for b in [1, 256]:
            Z = Zt[:b]; [f(Z) for _ in range(20)]; ts = []
            for _ in range(300 if b == 1 else 100):
                t = time.perf_counter(); f(Z); ts.append((time.perf_counter() - t) * 1000)
            out[f'python_timing_indicative_{name}_b{b}_ms'] = dict(median=float(np.median(ts)), mean=float(np.mean(ts)))
    return out


for part in (PARTS if a.part == 'all' else [a.part]):
    t0 = time.time(); r = globals()['part_' + part]()
    save_json(r, os.path.join(a.out, f'05_validity_{part}.json')); print(part, 'finished in', round(time.time() - t0), 's', flush=True)
