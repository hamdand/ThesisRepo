"""01 - Data preparation and dataset checks (Chapter 3 Section 3.3, Chapter 4 Sections 4.2, 4.6.5 and 4.9).

Reads Obfuscated-MalMem2022.csv, applies the class definition (ransomware vs benign), removes the three
constant features, builds the program groups and reports the dataset facts used in the thesis:
dataset hash, record and program counts per family (Table 4.1), constant features, duplicate records,
missing / repeated first snapshots (S4a), single-feature statistics of Section 4.9.2, and the label
checks of Table 4.10.

Usage:  python 01_data_prep.py --data path/to/Obfuscated-MalMem2022.csv [--out results]
"""
import argparse, os
import numpy as np, pandas as pd
from thesis.common import Data, sha256, best_rule, save_json

ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--out', default='results')
a = ap.parse_args()

D = Data(a.data); df, d, y, X, G, F = D.df, D.d, D.y, D.X, D.G, D.F
res = {}
res['sha256'] = sha256(a.data)
res['bytes'] = os.path.getsize(a.data)
res['rows_total'] = int(len(df))
res['feature_columns_total'] = int(len([c for c in df.columns if c not in ('Category', 'Class')]))
res['constant_features'] = [c for c in df.columns if c not in ('Category', 'Class') and df[c].nunique() == 1]
res['n_features_used'] = len(F)
res['binary_records'] = int(len(y)); res['ransomware_snapshots'] = int(y.sum()); res['benign_records'] = int((y == 0).sum())
res['ransomware_programs'] = int(len(set(G[y == 1])))

# Table 4.1: programs, snapshots and programs with snapshot 1 per family
r = pd.DataFrame({'g': G, 's': D.SNAP, 'fam': D.FAM})[y == 1]
t41 = {}
for fam, gr in r.groupby('fam'):
    t41[fam] = dict(programs=int(gr.g.nunique()), snapshots=int(len(gr)), programs_with_snapshot1=int(gr[gr.s == 1].g.nunique()))
t41['Total'] = dict(programs=int(r.g.nunique()), snapshots=int(len(r)), programs_with_snapshot1=int(r[r.s == 1].g.nunique()))
res['table_4_1'] = t41

# snapshots per program, missing and repeated first snapshots (S4a)
c = r.groupby('g').agg(n=('s', 'size'), fam=('fam', 'first'), mins=('s', 'min'), n1=('s', lambda s: (s == 1).sum()), nuniq=('s', 'nunique'))
res['snapshots_per_program'] = {int(k): int(v) for k, v in c.n.value_counts().sort_index().items()}
res['programs_without_snapshot1'] = int((c.n1 == 0).sum())
res['programs_without_snapshot1_by_family'] = {k: int(v) for k, v in c[c.n1 == 0].fam.value_counts().items()}
res['programs_with_repeated_snapshot1'] = int((c.n1 > 1).sum())
res['programs_with_repeated_indices'] = int((c.n > c.nuniq).sum())
same = 0
for g in c[c.n1 > 1].index:
    ii = np.where((G == g) & (D.SNAP == 1))[0]; same += int(np.all(X[ii] == X[ii[0]]))
res['repeated_snapshot1_pairs_identical'] = same

# exact duplicate feature vectors (ransomware + benign subset)
keys = pd.Series([row.tobytes() for row in X])
dup_later = keys.duplicated().values
res['duplicate_extra_copies'] = dict(ransomware=int((dup_later & (y == 1)).sum()), benign=int((dup_later & (y == 0)).sum()))
in_dup = keys.duplicated(keep=False).values
res['records_in_duplicate_vectors'] = dict(ransomware=int((in_dup & (y == 1)).sum()), benign=int((in_dup & (y == 0)).sum()),
                                           benign_vectors=int(keys[(y == 0) & in_dup].nunique()))

# Section 4.9.1 / 4.9.2: single-feature rules on the full data and stability over snapshots
rules = []
for j, f in enumerate(F):
    acc, op, thr = best_rule(X[:, j], y); rules.append((f, acc * 100, op, float(thr)))
rules.sort(key=lambda t: -t[1])
res['single_rules_top'] = [dict(feature=f, acc=acc, op=op, thr=thr, benign_median=float(d.loc[y == 0, f].median()),
                                ransomware_median=float(d.loc[y == 1, f].median())) for f, acc, op, thr in rules[:8]]
res['n_rules_ge99'] = int(sum(t[1] >= 99 for t in rules)); res['n_rules_ge95'] = int(sum(t[1] >= 95 for t in rules))
rw = d[y == 1].assign(g=G[y == 1], s=D.SNAP[y == 1], fam=D.FAM[y == 1]); bn = d[y == 0]
res['nservices_median_by_snapshot'] = {int(k): float(v) for k, v in rw.groupby('s')['svcscan.nservices'].median().items()}
gg = rw.groupby('g')['svcscan.nservices']; multi = gg.size() > 1; changes = (gg.nunique() > 1)[multi]
res['nservices_multi_snapshot_programs'] = int(multi.sum()); res['nservices_no_change'] = int((~changes).sum())
first = rw.sort_values('s').groupby('g')['svcscan.nservices'].first(); last = rw.sort_values('s').groupby('g')['svcscan.nservices'].last()
chg = changes[changes].index
res['nservices_changed_end_higher'] = int((last.loc[chg] > first.loc[chg]).sum())
tup = lambda x: (x['svcscan.nservices'] == 389) & (x['svcscan.kernel_drivers'] == 221) & (x['svcscan.shared_process_services'] == 116)
s1 = rw[rw.s == 1]
res['service_tuple_share_snapshot1_by_family'] = {k: round(float(tup(v).mean() * 100), 1) for k, v in s1.groupby('fam')}
res['service_tuple_benign_records'] = int(tup(bn).sum())
res['snapshot1_vs_benign_medians'] = {f: dict(benign=float(bn[f].median()), snapshot1=float(s1[f].median()))
                                      for f in ['pslist.nproc', 'dlllist.ndlls', 'handles.nhandles']}

# Table 4.10 label checks (family task)
p = D.rw.Category.str.extract(r'^[^-]+-(?P<fam>[^-]+)-(?P<hash>.+)-(?P<snap>\d+)\.raw$')
res['hashes_under_more_than_one_family'] = int((p.groupby('hash').fam.nunique() > 1).sum())
kf = pd.Series([row.tobytes() for row in D.Xf]); nf = pd.DataFrame({'k': kf, 'f': D.yf}).groupby('k').f.nunique()
res['snapshots_sharing_vector_with_other_family'] = int(kf.map(nf).gt(1).sum())

save_json(res, os.path.join(a.out, '01_data_prep.json'))
