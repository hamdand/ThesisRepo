"""Compare the JSON outputs of scripts 01-07 with the numbers reported in Chapter 4 (Chapter4_Results_v4)
and in the result files of the thesis checkpoint.

Each obtained value is rounded to the precision used in the thesis and compared with the reported value.
Status:  MATCH | DIFF | MISSING (result file not produced yet) | ERROR (key not found)
Entries marked [R] come from analyses whose original code was not saved and was reconstructed for this
package; a DIFF there may come from the reconstruction rather than from the environment.

Usage:  python compare.py [--results results] [--only DIFF]
Writes results/compare_report.md and results/compare_report.json.
"""
import argparse, json, os

ap = argparse.ArgumentParser()
ap.add_argument('--results', default='results')
ap.add_argument('--only', default=None, choices=[None, 'DIFF', 'MATCH', 'MISSING', 'ERROR'])
a = ap.parse_args()
E = []


def add(where, file, get, expected, fmt=2, label=None, recon=False):
    E.append(dict(where=where, file=file, get=get, expected=expected, fmt=fmt, label=label or where, recon=recon))


FAMS = ['Ako', 'Conti', 'Maze', 'Pysa', 'Shade']
# ---------------------------------------------------------------- 01 data preparation
f = '01_data_prep.json'
add('Sec 3.3 records (ransomware + benign)', f, lambda j: j['binary_records'], 39089, 'int')
add('Sec 3.3 benign records', f, lambda j: j['benign_records'], 29298, 'int')
add('Sec 3.3 features used', f, lambda j: j['n_features_used'], 52, 'int')
add('Sec 3.3 constant features', f, lambda j: j['constant_features'], ['handles.nport', 'pslist.nprocs64bit', 'svcscan.interactive_process_services'], 'set')
T41 = {'Ako': (200, 2000, 200), 'Conti': (200, 1988, 199), 'Maze': (176, 1958, 175), 'Pysa': (192, 1717, 167), 'Shade': (229, 2128, 211), 'Total': (997, 9791, 952)}
for fam, (p_, s_, s1) in T41.items():
    add(f'Table 4.1 {fam} programs', f, lambda j, fam=fam: j['table_4_1'][fam]['programs'], p_, 'int')
    add(f'Table 4.1 {fam} snapshots', f, lambda j, fam=fam: j['table_4_1'][fam]['snapshots'], s_, 'int')
    add(f'Table 4.1 {fam} programs with snapshot 1', f, lambda j, fam=fam: j['table_4_1'][fam]['programs_with_snapshot1'], s1, 'int')
add('S4 programs without snapshot 1', f, lambda j: j['programs_without_snapshot1'], 45, 'int')
add('S4 programs with repeated snapshot 1', f, lambda j: j['programs_with_repeated_snapshot1'], 29, 'int')
add('S4 repeated snapshot-1 pairs identical', f, lambda j: j['repeated_snapshot1_pairs_identical'], 29, 'int')
add('Sec 4.9.5 extra duplicate copies, ransomware', f, lambda j: j['duplicate_extra_copies']['ransomware'], 268, 'int')
add('Sec 4.9.5 extra duplicate copies, benign', f, lambda j: j['duplicate_extra_copies']['benign'], 67, 'int')
add('Sec 4.9.4 benign records in duplicate vectors', f, lambda j: j['records_in_duplicate_vectors']['benign'], 85, 'int')
add('Sec 4.9.4 benign duplicate vectors', f, lambda j: j['records_in_duplicate_vectors']['benign_vectors'], 18, 'int')
add('Sec 4.9.1 features with single-rule accuracy >= 99%', f, lambda j: j['n_rules_ge99'], 6, 'int')
add('Sec 4.9.1 features with single-rule accuracy >= 95%', f, lambda j: j['n_rules_ge95'], 19, 'int')
add('Sec 4.9.2 median nservices at snapshot 1..10', f, lambda j: sorted(set(j['nservices_median_by_snapshot'].values())), [389.0], 'set')
add('Sec 4.9.2 programs with >1 snapshot', f, lambda j: j['nservices_multi_snapshot_programs'], 988, 'int')
add('Sec 4.9.2 programs with no change in nservices', f, lambda j: j['nservices_no_change'], 886, 'int')
add('Sec 4.9.2 changed programs ending higher', f, lambda j: j['nservices_changed_end_higher'], 82, 'int')
for fam, v in zip(FAMS, [93.5, 89.9, 92.3, 94.3, 88.2]):
    add(f'Sec 4.9.2 service tuple at snapshot 1, {fam} %', f, lambda j, fam=fam: j['service_tuple_share_snapshot1_by_family'][fam], v, 1)
add('Sec 4.9.2 service tuple, benign records', f, lambda j: j['service_tuple_benign_records'], 15, 'int')
for feat, b, s1 in [('pslist.nproc', 42, 42), ('dlllist.ndlls', 2086, 1616), ('handles.nhandles', 12185, 8763)]:
    add(f'Sec 4.9.2 {feat} median benign', f, lambda j, feat=feat: j['snapshot1_vs_benign_medians'][feat]['benign'], b, 0)
    add(f'Sec 4.9.2 {feat} median snapshot 1', f, lambda j, feat=feat: j['snapshot1_vs_benign_medians'][feat]['snapshot1'], s1, 0)
add('Table 4.10 hashes under >1 family', f, lambda j: j['hashes_under_more_than_one_family'], 0, 'int')
add('Table 4.10 snapshots sharing vector with other family', f, lambda j: j['snapshots_sharing_vector_with_other_family'], 6, 'int')
add('Dataset SHA-256 (checkpoint)', f, lambda j: j['sha256'], '624ecb6c9229cf62bd3b8f65d23a2b132760e6bada458aa46eee134a313840c4', 'str')

# ---------------------------------------------------------------- 02 binary nested CV
f = '02_binary_base7.json'
T45 = {  # model: acc, acc boot lo, hi, bal, bal fold sd, macro-F1, recall, recall lo, hi, FPR, FPR lo, hi, TP, FN, FP
    'RF': (99.992, 99.982, 100.000, 99.991, 0.011, 99.990, 99.990, 99.97, 100.00, 0.0068, 0.0019, 0.0249, 9790, 1, 2),
    'Stack': (99.982, 99.964, 99.997, 99.971, 0.036, 99.976, 99.949, 99.88, 100.00, 0.0068, 0.0019, 0.0249, 9786, 5, 2),
    'XGB': (99.957, 99.909, 99.992, 99.920, 0.148, 99.942, 99.847, 99.65, 99.99, 0.0068, 0.0019, 0.0249, 9776, 15, 2),
    'XGB_ALL52': (99.957, 99.909, 99.992, 99.920, 0.148, 99.942, 99.847, 99.65, 99.99, 0.0068, 0.0019, 0.0249, 9776, 15, 2),
    'LogReg': (99.954, 99.928, 99.977, 99.942, 0.045, 99.939, 99.918, 99.83, 99.98, 0.0341, 0.0185, 0.0628, 9783, 8, 10),
    'LightGBM': (99.951, 99.903, 99.987, 99.913, 0.144, 99.935, 99.837, 99.64, 99.98, 0.0102, 0.0035, 0.0301, 9775, 16, 3),
    'XGB_MI20': (99.936, 99.883, 99.977, 99.879, 0.217, 99.915, 99.765, 99.55, 99.93, 0.0068, 0.0019, 0.0249, 9768, 23, 2)}
for m, v in T45.items():
    g = lambda k, i=None, m=m: (lambda j: j['models'][m][k] if i is None else j['models'][m][k][i])
    for name, getter, val, fm in [('accuracy %', g('acc'), v[0], 3), ('accuracy CI low', g('acc_clusterboot', 0), v[1], 3), ('accuracy CI high', g('acc_clusterboot', 1), v[2], 3),
                                  ('balanced acc %', g('bal'), v[3], 3), ('balanced acc fold SD', g('bal_fold_sd'), v[4], 3), ('macro-F1 %', g('macro_f1'), v[5], 3),
                                  ('recall %', g('recall'), v[6], 3), ('recall CI low', g('recall_progboot', 0), v[7], 2), ('recall CI high', g('recall_progboot', 1), v[8], 2),
                                  ('FPR %', g('fpr'), v[9], 4), ('FPR CI low', g('fpr_wilson', 0), v[10], 4), ('FPR CI high', g('fpr_wilson', 1), v[11], 4),
                                  ('TP', g('TP'), v[12], 'int'), ('FN', g('FN'), v[13], 'int'), ('FP', g('FP'), v[14], 'int')]:
        add(f'Table 4.5 {m} {name}', f, getter, val, fm)
for m, v in [('Stack', 994), ('RF', 996), ('XGB', 993)]:
    add(f'Sec 4.4 {m} programs with all snapshots detected', f, lambda j, m=m: j['models'][m]['prog_full'], v, 'int')
add('Table 4.4 stable core (10 features)', f, lambda j: j['stable_core'], ['svcscan.nservices', 'handles.avg_handles_per_proc', 'handles.nevent', 'svcscan.process_services', 'dlllist.avg_dlls_per_proc',
                                                                       'ldrmodules.not_in_load', 'handles.nthread', 'pslist.avg_threads', 'handles.nmutant', 'callbacks.ncallbacks'], 'set')
add('Sec 4.3 distinct features selected over the 5 folds', f, lambda j: j['n_distinct_selected'], 29, 'int')
for fi, (ne, md, lr) in enumerate([(109, 3, 0.2557), (122, 4, 0.2467), (216, 3, 0.1020), (100, 3, 0.2212), (204, 4, 0.1778)]):
    add(f'Checkpoint App. A fold {fi} n_estimators', f, lambda j, fi=fi: j['fold_params'][fi]['n_estimators'], ne, 'int')
    add(f'Checkpoint App. A fold {fi} max_depth', f, lambda j, fi=fi: j['fold_params'][fi]['max_depth'], md, 'int')
    add(f'Checkpoint App. A fold {fi} learning_rate', f, lambda j, fi=fi: j['fold_params'][fi]['learning_rate'], lr, 4)
f = '02_binary_dedup.json'
add('Sec 4.9.5 records after removing duplicates', f, lambda j: j['n_records'], 38754, 'int')
for m, acc in [('Stack', 99.992), ('RF', 99.987), ('XGB', 99.990)]:
    add(f'Sec 4.9.5 dedup {m} accuracy %', f, lambda j, m=m: j['models'][m]['acc'], acc, 3)
add('Sec 4.9.5 dedup Stack FN', f, lambda j: j['models']['Stack']['FN'], 1, 'int')
add('Sec 4.9.5 dedup Stack FP', f, lambda j: j['models']['Stack']['FP'], 2, 'int')
add('Sec 4.9.5 dedup Stack CI low', f, lambda j: j['models']['Stack']['acc_clusterboot'][0], 99.982, 3)
add('Sec 4.9.5 dedup Stack CI high', f, lambda j: j['models']['Stack']['acc_clusterboot'][1], 100.000, 3)
for var, vals in [('e1main', {'Stack': (99.990, 2, 2), 'RF': (99.987, 1, 4), 'XGB': (99.982, 3, 4), 'LightGBM': (99.974, 6, 4), 'LogReg': (99.928, 7, 21)}),
                  ('e1fold', {'Stack': (99.990, 1, 3), 'RF': (99.985, 1, 5), 'XGB': (99.987, 0, 5), 'LightGBM': (99.974, 5, 5), 'LogReg': (99.931, 9, 18)})]:
    for m, (acc, fn, fp) in vals.items():
        add(f'Table 4.16 {var} {m} accuracy %', f'02_binary_{var}.json', lambda j, m=m: j['models'][m]['acc'], acc, 3)
        add(f'Table 4.16 {var} {m} FN', f'02_binary_{var}.json', lambda j, m=m: j['models'][m]['FN'], fn, 'int')
        add(f'Table 4.16 {var} {m} FP', f'02_binary_{var}.json', lambda j, m=m: j['models'][m]['FP'], fp, 'int')
for var, (ng, lg, acc, fs, fr, fx) in {'gdup': (29231, 11, 99.992, 2, 2, 2), 'gc01': (6733, 997, 99.992, 2, 2, 2), 'gc025': (3640, 1214, 99.977, 2, 30, 2), 'gk200': (200, 1030, 99.926, 25, 41, 22)}.items():
    ff = f'02_binary_{var}.json'
    add(f'Table 4.18 {var} benign groups', ff, lambda j: j['n_benign_groups'], ng, 'int')
    add(f'Table 4.18 {var} largest benign group', ff, lambda j: j['largest_benign_group'], lg, 'int')
    add(f'Table 4.18 {var} Stack accuracy %', ff, lambda j: j['models']['Stack']['acc'], acc, 3)
    for m, v in [('Stack', fs), ('RF', fr), ('XGB', fx)]:
        add(f'Table 4.18 {var} {m} FP', ff, lambda j, m=m: j['models'][m]['FP'], v, 'int')
add('Table 4.18 note gk200 Stack accuracy Wilson low', '02_binary_gk200.json', lambda j: j['models']['Stack']['acc_wilson'][0], 99.893, 3)
add('Table 4.18 note gk200 Stack accuracy Wilson high', '02_binary_gk200.json', lambda j: j['models']['Stack']['acc_wilson'][1], 99.948, 3)
add('Table 4.18 note gk200 Stack recall %', '02_binary_gk200.json', lambda j: j['models']['Stack']['recall'], 99.959, 3)

# ---------------------------------------------------------------- 03 LOFO
f = '03_lofo.json'
for fam, (s1, alld) in zip(FAMS, [(200, 198), (199, 200), (175, 176), (167, 191), (211, 229)]):
    add(f'Table 4.7 {fam} programs with snapshot 1', f, lambda j, fam=fam: j['per_family'][fam]['models']['Stack']['s1_programs'], s1, 'int')
    add(f'Table 4.7 {fam} detected at snapshot 1', f, lambda j, fam=fam: j['per_family'][fam]['models']['Stack']['s1_detected'], s1, 'int')
    add(f'Table 4.7 {fam} all snapshots detected', f, lambda j, fam=fam: j['per_family'][fam]['models']['Stack']['prog_all_detected'], alld, 'int')
    add(f'Table 4.7 {fam} benign false positives', f, lambda j, fam=fam: j['per_family'][fam]['models']['Stack']['benign_fp'], 0, 'int')
    add(f'Table 4.7 {fam} benign test records', f, lambda j, fam=fam: j['per_family'][fam]['n_benign_test'], 5859, 'int')
add('Sec 4.5 Stack snapshot hits (of 9,791)', f, lambda j: j['total']['Stack']['snap_hits'], 9782, 'int')
add('Sec 4.5 RF snapshot hits', f, lambda j: j['total']['RF']['snap_hits'], 9790, 'int')
add('Sec 4.5 XGB snapshot hits', f, lambda j: j['total']['XGB']['snap_hits'], 9785, 'int')
add('S4 detected at earliest available snapshot (of 997)', f, lambda j: j['total']['Stack']['earliest_detected'], 996, 'int')
add('S4 programs without snapshot 1 detected (of 45)', f, lambda j: j['total']['Stack']['no_s1_detected'], 44, 'int')

# ---------------------------------------------------------------- 04 family
f = '04_family_ladder.json'
for m, te, sd, tr in [('kNN_k15', 39.06, 2.38, 52.92), ('DeepMLP', 41.00, 2.86, 59.66), ('ExtraTrees', 43.58, 1.70, 99.97), ('CatBoost', 44.96, 2.98, 69.49),
                      ('RandomForest', 45.93, 2.59, 99.97), ('LightGBM', 46.76, 2.33, 92.56)]:
    add(f'Fig 4.3 {m} test accuracy %', f, lambda j, m=m: j[m]['test'], te, 2)
    add(f'Fig 4.3 {m} SD', f, lambda j, m=m: j[m]['std'], sd, 2)
    add(f'Fig 4.3 {m} training accuracy %', f, lambda j, m=m: j[m]['train'], tr, 2)
f = '04_family_metrics.json'
T48 = {'Ako': (39.4, 41.2, 40.3, 45.5, 48.5, 47.0), 'Conti': (45.7, 48.6, 47.1, 48.1, 49.5, 48.8), 'Maze': (49.8, 45.3, 47.4, 51.8, 48.3, 50.0),
       'Pysa': (44.5, 37.1, 40.4, 55.1, 44.8, 49.4), 'Shade': (53.2, 59.4, 56.2, 56.6, 63.8, 60.0)}
for fam, v in T48.items():
    for lvl, off in [('snapshot', 0), ('sequence', 3)]:
        for k, name, i in [('prec', 'precision', 0), ('rec', 'recall', 1), ('f1', 'F1', 2)]:
            add(f'Table 4.8 {fam} {lvl} {name} %', f, lambda j, fam=fam, lvl=lvl, k=k: j[lvl][k][j['fams'].index(fam)] * 100, v[off + i], 1)
for lvl, vals in [('snapshot', (46.76, 44.37, 49.08, 46.32, 46.29)), ('sequence', (51.45, 48.35, 54.55, 50.97, 51.03))]:
    add(f'Table 4.8 {lvl} accuracy %', f, lambda j, lvl=lvl: j[lvl]['acc'] * 100, vals[0], 2)
    add(f'Table 4.8 {lvl} CI low', f, lambda j, lvl=lvl: j[lvl]['ci'][0] * 100, vals[1], 2)
    add(f'Table 4.8 {lvl} CI high', f, lambda j, lvl=lvl: j[lvl]['ci'][1] * 100, vals[2], 2)
    add(f'Table 4.8 {lvl} balanced accuracy %', f, lambda j, lvl=lvl: j[lvl]['bal'] * 100, vals[3], 2)
    add(f'Table 4.8 {lvl} macro-F1 %', f, lambda j, lvl=lvl: j[lvl]['mf1'] * 100, vals[4], 2)
f = '04_family_sequence.json'
add('Sec 4.6.3 sequence LightGBM %', f, lambda j: j['all_10_snapshots']['LightGBM'], 51.45, 2)
add('Sec 4.6.3 sequence random forest %', f, lambda j: j['all_10_snapshots']['RF'], 49.45, 2)
add('Sec 4.6.3 sequence snapshots 1-3 LightGBM %', f, lambda j: j['early_snap_1to3']['LightGBM'], 47.89, 2)
add('Sec 4.6.3 sequence snapshots 1-3 programs', f, lambda j: j['early_snap_1to3']['n_samples'], 973, 'int')
add('Sec 4.6.3 majority vote %', f, lambda j: j['snapshot_majority_vote'], 50.55, 2)
f = '04_family_bound.json'
for frac, v in zip(['0.2', '0.4', '0.6', '0.8', '1.0'], [39.42, 42.53, 45.85, 49.95, 51.76]):
    add(f'Table 4.10 learning curve {frac}', f, lambda j, frac=frac: j['lc'][frac], v, 2)
add('Table 4.10 shuffled-label control %', f, lambda j: j['shuffled'], 21.66, 2)
add('Table 4.10 grouped 1-NN error %', f, lambda j: j['Rnn'], 61.29, 2)
add('Table 4.10 Cover-Hart Bayes error bound %', f, lambda j: j['Rstar'], 41.3, 1)
f = '04_family_tuned_stack.json'
for setting, folds, mean, sd in [('full', [0.4686, 0.4397, 0.3858, 0.4287, 0.4404], 43.26, 2.69), ('early', [0.4286, 0.3986, 0.5009, 0.4106, 0.4293], 43.36, 3.56)]:
    for fi, v in enumerate(folds):
        add(f'Sec 4.6.2 tuned stack {setting} fold {fi}', f, lambda j, s=setting, fi=fi: j[s]['fold_acc'][fi], v, 4)
    add(f'Sec 4.6.2 tuned stack {setting} mean %', f, lambda j, s=setting: j[s]['mean'], mean, 2)
    add(f'Sec 4.6.2 tuned stack {setting} SD', f, lambda j, s=setting: j[s]['sd'], sd, 2)
add('Sec 4.6.2 early window snapshots', f, lambda j: j['early']['n'], 2936, 'int')
add('Sec 4.6.2 early window programs', f, lambda j: j['early']['programs'], 973, 'int')
f = '04_family_per_snapshot.json'
for s, v in enumerate([45.57, 44.28, 42.38, 42.70, 44.82, 41.99, 42.71, 43.55, 48.82, 43.70], start=1):
    add(f'Sec 4.6.2 XGBoost at snapshot {s} %', f, lambda j, s=s: j[str(s)]['acc'], v, 2, recon=True)
add('Sec 4.6.2 snapshots at index 1', f, lambda j: j['1']['n'], 981, 'int', recon=True)
f = '04_family_checks.json'
add('Table 4.10 separability, families', f, lambda j: j['families']['ratio'], 0.274, 3, recon=True)
add('Table 4.10 separability, ransomware vs benign', f, lambda j: j['ransomware_vs_benign']['ratio'], 1.575, 3, recon=True)
f = '04_family_confound.json'
for name, acc, bal in [('all 52', 46.76, 46.32), ('svcscan only (6)', 25.31, 24.46), ('without svcscan (46)', 46.86, 46.41),
                       ('only the 19 class-separating features', 46.29, 45.78), ('without the 19 class-separating features', 42.52, 42.17)]:
    add(f'Table 4.19 {name} accuracy %', f, lambda j, n=name: j['results'][n]['acc'], acc, 2)
    add(f'Table 4.19 {name} balanced accuracy %', f, lambda j, n=name: j['results'][n]['bal'], bal, 2)

# ---------------------------------------------------------------- 05 validity
f = '05_validity_e3.json'
rule = lambda name, k: (lambda j: [r for r in j['rules'] if r['f'] == name][0][k])
for name, ins, cv, sd, thr, td, bm, rm in [('svcscan.nservices', 99.683, 99.683, 0.117, 389, 0, 395, 389), ('dlllist.avg_dlls_per_proc', 99.675, 99.675, 0.205, 40.74, 2, 49.61, 38.69),
                                           ('svcscan.shared_process_services', 99.626, 99.626, 0.074, 116, 0, 118, 116), ('svcscan.kernel_drivers', 99.542, 99.542, 0.081, 221, 0, 222, 221),
                                           ('pslist.avg_handlers', 99.447, 99.430, 0.372, 225.2, 1, 289.65, 208.44), ('handles.avg_handles_per_proc', 99.417, 99.412, 0.363, 225.6, 1, 291.26, 209.26)]:
    add(f'Table 4.15 {name} in-sample %', f, rule(name, 'ins'), ins, 3)
    add(f'Table 4.15 {name} held-out %', f, rule(name, 'cv'), cv, 3)
    add(f'Table 4.15 {name} fold SD', f, rule(name, 'cv_sd'), sd, 3)
    add(f'Table 4.15 {name} threshold', f, rule(name, 'thr'), thr, td)
    add(f'Table 4.15 {name} benign median', f, rule(name, 'benign_median'), bm, 2)
    add(f'Table 4.15 {name} ransomware median', f, rule(name, 'ransomware_median'), rm, 2)
add('Sec 4.9.1 held-out rules >= 99%', f, lambda j: j['n_cv_ge99'], 6, 'int')
add('Sec 4.9.1 held-out rules >= 95%', f, lambda j: j['n_cv_ge95'], 19, 'int')
add('E3 nested single rule accuracy %', f, lambda j: j['nested']['acc'], 99.637, 3)
for k, v in [('TP', 9737), ('FN', 54), ('FP', 88)]:
    add(f'E3 nested single rule {k}', f, lambda j, k=k: j['nested'][k], v, 'int')
f = '05_validity_e1.json'
for rem, kept, acc, bal, rec, fpr in [(0, 52, 99.957, 99.920, 99.847, 0.007), (19, 33, 99.967, 99.951, 99.918, 0.017), (23, 29, 99.959, 99.949, 99.929, 0.031),
                                      (27, 25, 99.923, 99.888, 99.816, 0.041), (29, 23, 99.713, 99.513, 99.111, 0.085), (31, 21, 97.713, 96.138, 92.983, 0.707),
                                      (33, 19, 95.354, 92.426, 86.559, 1.707), (40, 12, 93.934, 90.340, 83.138, 2.458), (41, 11, 86.229, 75.499, 53.999, 3.000)]:
    row = lambda k, rem=rem: (lambda j: [r for r in j['peeling'] if r['removed'] == rem][0][k])
    add(f'Table 4.17 {rem} removed: kept', f, row('kept'), kept, 'int')
    add(f'Table 4.17 {rem} removed: accuracy %', f, row('acc'), acc, 3)
    add(f'Table 4.17 {rem} removed: balanced %', f, row('bal'), bal, 3)
    add(f'Table 4.17 {rem} removed: recall %', f, row('recall'), rec, 3)
    add(f'Table 4.17 {rem} removed: FPR %', f, row('fpr'), fpr, 3)
add('E1 remaining features with |rho| >= 0.8', f, lambda j: j['n_rho_ge08'], 5, 'int')
add('E1 remaining features with |rho| >= 0.6', f, lambda j: j['n_rho_ge06'], 14, 'int')
f = '05_validity_e2.json'
add('Sec 4.9.4 benign test records with identical training vector', f, lambda j: j['benign_test_with_identical_benign_training_vector'], 83, 'int')
add('Sec 4.9.4 median benign nearest-neighbour distance', f, lambda j: j['benign_nn_distance_median'], 0.008, 3)
add('Sec 4.9.4 median consecutive-snapshot distance', f, lambda j: j['consecutive_snapshot_distance_median'], 1.278, 3)
add('Sec 4.9.4 benign test with training neighbour within 0.1 (n)', f, lambda j: j['benign_test_with_training_neighbour_within']['0.1']['n'], 24104, 'int')
add('Sec 4.9.4 within 0.1 %', f, lambda j: j['benign_test_with_training_neighbour_within']['0.1']['pct'], 82.3, 1)
add('Sec 4.9.4 within 0.5 (n)', f, lambda j: j['benign_test_with_training_neighbour_within']['0.5']['n'], 28266, 'int')
add('Sec 4.9.4 within 0.5 %', f, lambda j: j['benign_test_with_training_neighbour_within']['0.5']['pct'], 96.5, 1)
def iso(t, *keys):
    def g(j):
        x = j['isolated_benign_records_RECONSTRUCTED'][t]
        for k in keys: x = x[k]
        return x
    return g
add('Sec 4.9.4 isolated benign records (> 0.5 units)', f, iso('0.5', 'n'), 1032, 'int', recon=True)
add('Sec 4.9.4 Stack FP among isolated records', f, iso('0.5', 'Stack', 'fp'), 2, 'int', recon=True)
add('Sec 4.9.4 FPR among isolated records %', f, iso('0.5', 'Stack', 'fpr'), 0.19, 2, recon=True)
add('Sec 4.9.4 exact CI low', f, iso('0.5', 'Stack', 'exact_ci', 0), 0.02, 2, recon=True)
add('Sec 4.9.4 exact CI high', f, iso('0.5', 'Stack', 'exact_ci', 1), 0.70, 2, recon=True)
add('E2 isolated benign records (> 1.0 units)', f, iso('1.0', 'n'), 132, 'int', recon=True)
add('E2 Stack FP among records > 1.0 units', f, iso('1.0', 'Stack', 'fp'), 1, 'int', recon=True)
f = '05_validity_e4.json'
for k, (fm, fs, bm, bs) in {'5': (45.34, 2.45, 99.91, 0.14), '10': (46.56, 2.06, 99.91, 0.14), '15': (46.70, 2.75, 99.92, 0.15), '20': (46.86, 2.34, 99.92, 0.15),
                            '25': (46.41, 2.28, 99.92, 0.15), '30': (46.52, 2.39, 99.92, 0.15), '52': (45.76, 2.31, 99.92, 0.15)}.items():
    add(f'Table 4.3 family k={k} mean %', f, lambda j, k=k: j['family']['sweep'][k]['mean'], fm, 2)
    add(f'Table 4.3 family k={k} SD', f, lambda j, k=k: j['family']['sweep'][k]['sd'], fs, 2)
    add(f'Table 4.3 binary k={k} mean %', f, lambda j, k=k: j['binary']['sweep'][k]['mean'], bm, 2)
    add(f'Table 4.3 binary k={k} SD', f, lambda j, k=k: j['binary']['sweep'][k]['sd'], bs, 2)
add('Table 4.3 family nested mean %', f, lambda j: j['family']['nested']['mean'], 46.78, 2)
add('Table 4.3 family nested SD', f, lambda j: j['family']['nested']['sd'], 2.19, 2)
add('Table 4.3 family nested k per fold', f, lambda j: j['family']['nested']['k'], [15, 20, 20, 10, 15], 'list')
add('Table 4.3 binary nested mean %', f, lambda j: j['binary']['nested']['mean'], 99.91, 2)
add('Table 4.3 binary nested SD', f, lambda j: j['binary']['nested']['sd'], 0.14, 2)
add('Table 4.3 binary nested k per fold', f, lambda j: j['binary']['nested']['k'], [10, 10, 20, 30, 5], 'list')
f = '05_validity_s1.json'
add('Table 4.6 RF right / Stack wrong', f, lambda j: j['RF_vs_Stack']['a_right_b_wrong'], 4, 'int')
add('Table 4.6 Stack right / RF wrong', f, lambda j: j['RF_vs_Stack']['b_right_a_wrong'], 0, 'int')
add('Table 4.6 McNemar p RF vs Stack', f, lambda j: j['RF_vs_Stack']['mcnemar_exact_p'], 0.125, 3)
add('Table 4.6 accuracy diff RF - Stack (pp)', f, lambda j: j['RF_vs_Stack']['diff_pp'], 0.010, 3)
add('Table 4.6 diff RF - Stack CI low', f, lambda j: j['RF_vs_Stack']['boot95'][0], 0.000, 3)
add('Table 4.6 diff RF - Stack CI high', f, lambda j: j['RF_vs_Stack']['boot95'][1], 0.026, 3)
add('Table 4.6 Stack right / XGB wrong', f, lambda j: j['Stack_vs_XGB']['a_right_b_wrong'], 12, 'int')
add('Table 4.6 XGB right / Stack wrong', f, lambda j: j['Stack_vs_XGB']['b_right_a_wrong'], 2, 'int')
add('Table 4.6 McNemar p Stack vs XGB', f, lambda j: j['Stack_vs_XGB']['mcnemar_exact_p'], 0.013, 3)
add('Table 4.6 accuracy diff XGB - Stack (pp)', f, lambda j: -j['Stack_vs_XGB']['diff_pp'], -0.026, 3)
add('Table 4.6 diff XGB - Stack CI low', f, lambda j: -j['Stack_vs_XGB']['boot95'][1], -0.068, 3)
add('Table 4.6 diff XGB - Stack CI high', f, lambda j: -j['Stack_vs_XGB']['boot95'][0], 0.005, 3)
for m, br, ece, unc in [('Stack', 1.49, 2.29, 16), ('RF', 1.78, 5.58, 118), ('XGB', 3.52, 3.11, 20)]:
    add(f'Table 4.6 Brier x1e-4 {m}', f, lambda j, m=m: j[f'cal_{m}']['brier'] * 1e4, br, 2)
    add(f'Table 4.6 ECE x1e-4 {m}', f, lambda j, m=m: j[f'cal_{m}']['ece'] * 1e4, ece, 2)
    add(f'Table 4.6 predictions in (0.05, 0.95) {m}', f, lambda j, m=m: j[f'cal_{m}']['n_uncertain'], unc, 'int')
for m, dv, lo, hi in [('RF', 0.29, -0.55, 1.08), ('XGB', 2.03, -0.45, 5.47)]:
    k = f'brier_diff_{m}_minus_Stack'
    add(f'Table 4.6 Brier diff {m} - Stack x1e-4', f, lambda j, k=k: j[k]['diff'] * 1e4, dv, 2)
    add(f'Table 4.6 Brier diff {m} CI low', f, lambda j, k=k: j[k]['boot95'][0] * 1e4, lo, 2, recon=True)
    add(f'Table 4.6 Brier diff {m} CI high', f, lambda j, k=k: j[k]['boot95'][1] * 1e4, hi, 2, recon=True)
add('Sec 4.3 SHAP-20 right / MI-20 wrong', f, lambda j: j['XGB_vs_XGB_MI20']['a_right_b_wrong'], 8, 'int')
add('Sec 4.3 MI-20 right / SHAP-20 wrong', f, lambda j: j['XGB_vs_XGB_MI20']['b_right_a_wrong'], 0, 'int')
add('Sec 4.3 programs behind the 8 snapshots', f, lambda j: j['XGB_vs_XGB_MI20']['discordant_groups'], 5, 'int')
add('S1 McNemar p SHAP-20 vs MI-20', f, lambda j: j['XGB_vs_XGB_MI20']['mcnemar_exact_p'], 0.0078, 4, recon=True)
f = '05_validity_s5.json'
add('Table 4.10 LightGBM five seeds mean %', f, lambda j: j['mean'], 46.78, 2)
add('Table 4.10 LightGBM five seeds SD', f, lambda j: j['sd'], 0.30, 2)
add('Table 4.10 LightGBM five seeds min %', f, lambda j: j['min'], 46.30, 2)
add('Table 4.10 LightGBM five seeds max %', f, lambda j: j['max'], 47.21, 2)
add('Sec 4.6.1 max SD of per-family recall over seeds', f, lambda j: j['recall_sd_max'], 1.2, 1)
for nl, tr, te in [(15, 72.56, 47.11), (7, 57.94, 44.76), (4, 50.92, 42.63)]:
    add(f'Table 4.10 LightGBM {nl} leaves train %', f, lambda j, nl=nl: [r for r in j['regularisation'] if r['num_leaves'] == nl][0]['train'], tr, 2)
    add(f'Table 4.10 LightGBM {nl} leaves test %', f, lambda j, nl=nl: [r for r in j['regularisation'] if r['num_leaves'] == nl][0]['test'], te, 2)
f = '05_validity_s6.json'
add('Table 4.10 untuned stack 20 features %', f, lambda j: j['20']['acc'], 43.74, 2)
add('Table 4.10 untuned stack 20 features SD', f, lambda j: j['20']['sd'], 2.19, 2)
add('Table 4.10 untuned stack 52 features %', f, lambda j: j['52']['acc'], 42.95, 2)
add('Table 4.10 untuned stack 52 features SD', f, lambda j: j['52']['sd'], 1.46, 2)
f = '05_validity_s7.json'
for k, n, acc, lo, hi in [('earliest', 997, 47.14, 44.06, 50.25), ('vote', 997, 50.15, 47.05, 53.25), ('meanprob', 997, 52.46, 49.35, 55.54),
                          ('seq_all', 997, 53.36, 50.26, 56.44), ('seq_1to3', 973, 49.23, 46.10, 52.37)]:
    add(f'Table 4.9 {k} programs', f, lambda j, k=k: j[k]['n'], n, 'int')
    add(f'Table 4.9 {k} accuracy %', f, lambda j, k=k: j[k]['acc'], acc, 2)
    add(f'Table 4.9 {k} CI low', f, lambda j, k=k: j[k]['ci'][0], lo, 2)
    add(f'Table 4.9 {k} CI high', f, lambda j, k=k: j[k]['ci'][1], hi, 2)
add('S7 McNemar sequence vs earliest p', f, lambda j: j['mcnemar_seq_vs_earliest']['p'], 0.0003, 4)
add('S7 discordant: sequence right', f, lambda j: j['mcnemar_seq_vs_earliest']['seq_right_earliest_wrong'], 175, 'int')
add('S7 discordant: earliest right', f, lambda j: j['mcnemar_seq_vs_earliest']['earliest_right_seq_wrong'], 113, 'int')
add('S7 McNemar sequence vs vote p', f, lambda j: j['mcnemar_seq_vs_vote']['p'], 0.050, 3)
add('S7 programs with 10 snapshots', f, lambda j: j['seq_all_only_10snap']['n'], 902, 'int')
add('S7 10-snapshot programs, sequence %', f, lambda j: j['seq_all_only_10snap']['acc'], 52.22, 2)
add('S7 10-snapshot programs, earliest %', f, lambda j: j['earliest_only_10snap']['acc'], 46.45, 2)
f = '05_validity_s8.json'
s42 = lambda k: (lambda j: [r for r in j['seeds'] if r['seed'] == 42][0][k])
add('Table 4.2 seed 42 standard CV %', f, s42('random'), 58.17, 2)
add('Table 4.2 seed 42 standard CV SD', f, s42('random_sd'), 0.37, 2)
add('Table 4.2 seed 42 grouped CV %', f, s42('grouped'), 46.38, 2)
add('Table 4.2 seed 42 grouped CV SD', f, s42('grouped_sd'), 2.40, 2)
add('Table 4.2 seed 42 difference pp', f, s42('diff'), 11.79, 2)
add('Table 4.2 five seeds standard CV min %', f, lambda j: min(r['random'] for r in j['seeds']), 57.58, 2)
add('Table 4.2 five seeds standard CV max %', f, lambda j: max(r['random'] for r in j['seeds']), 58.17, 2)
add('Table 4.2 five seeds grouped CV min %', f, lambda j: min(r['grouped'] for r in j['seeds']), 45.17, 2)
add('Table 4.2 five seeds grouped CV max %', f, lambda j: max(r['grouped'] for r in j['seeds']), 46.56, 2)
add('Table 4.2 difference mean pp', f, lambda j: j['diff_mean'], 11.84, 2)
add('Table 4.2 difference SD', f, lambda j: j['diff_sd'], 0.55, 2)
add('Table 4.2 difference min', f, lambda j: j['diff_min'], 11.21, 2)
add('Table 4.2 difference max', f, lambda j: j['diff_max'], 12.85, 2)
add('Table 4.2 records after removing duplicates', f, lambda j: j['dedup_records'], 9523, 'int')
for nm, fn, v in [('standard CV min', lambda L: min(r['random'] for r in L), 56.66), ('standard CV max', lambda L: max(r['random'] for r in L), 57.33),
                  ('grouped CV min', lambda L: min(r['grouped'] for r in L), 46.44), ('grouped CV max', lambda L: max(r['grouped'] for r in L), 46.66),
                  ('difference min', lambda L: min(r['diff'] for r in L), 10.20), ('difference max', lambda L: max(r['diff'] for r in L), 10.90)]:
    add(f'Table 4.2 duplicates removed {nm}', f, lambda j, fn=fn: fn(j['dedup_RECONSTRUCTED']), v, 2, recon=True)
f = '05_validity_s9.json'
for k, v in [('xgb_trees', 109), ('xgb_nodes', 527), ('mlp_params', 3521), ('rf_trees', 300), ('rf_nodes', 8248)]:
    add(f'Table 4.6 model size {k}', f, lambda j, k=k: j['size'][k], v, 'int')

# ---------------------------------------------------------------- 06 adversarial
f = '06_adversarial.json'
T413 = {'0': [(99.92, 0.09), (99.85, 0.28), (99.99, 0.02), (99.95, 0.06)], '0.1': [(99.73, 0.28), (99.80, 0.27), (99.96, 0.04), (99.90, 0.11)],
        '0.25': [(88.07, 1.69), (64.61, 31.04), (76.84, 34.06), (80.10, 16.34)], '0.5': [(12.99, 3.30), (6.98, 1.17), (12.56, 10.16), (21.71, 5.02)],
        '1.0': [(3.48, 0.81), (2.58, 0.87), (5.79, 1.58), (9.08, 3.34)], '2.0': [(1.28, 0.75), (1.71, 1.12), (1.83, 1.18), (1.48, 0.85)]}
for eps, vals in T413.items():
    for m, (mean, sd) in zip(['LogReg(target)', 'XGB', 'RF', 'Stack'], vals):
        add(f'Table 4.13 eps={eps} {m} recall %', f, lambda j, e=eps, m=m: j['recall'][e][m]['mean'], mean, 2)
        add(f'Table 4.13 eps={eps} {m} SD', f, lambda j, e=eps, m=m: j['recall'][e][m]['sd'], sd, 2)
for eps, ch in zip(['0.1', '0.25', '0.5', '1.0', '2.0'], [14.2, 17.2, 18.9, 18.9, 18.9]):
    add(f'Table 4.13 eps={eps} features changed', f, lambda j, e=eps: j['recall'][e]['changed_features'], ch, 1)
add('Sec 4.8 FGSM and PGD recall identical', f, lambda j: j['fgsm_equals_pgd_recall'], True, 'bool')
for eps, md, li, l2, cl in [('0.1', 1.3e-5, 0.109, 0.37, 7.0), ('0.25', 3.3e-7, 0.371, 1.07, 7.4), ('0.5', 4.8e-7, 0.688, 2.18, 8.8), ('1.0', 6.7e-7, 1.292, 4.29, 12.7), ('2.0', 8.6e-7, 2.020, 7.91, 32.8)]:
    add(f'Table 4.14 eps={eps} largest FGSM-PGD difference', f, lambda j, e=eps: j['diagnostics_fold_mean'][e]['max_abs_diff_fgsm_pgd_scaled'], md, 'sig2')
    add(f'Table 4.14 eps={eps} median Linf after projection', f, lambda j, e=eps: j['diagnostics_fold_mean'][e]['linf_post_median'], li, 3)
    add(f'Table 4.14 eps={eps} median L2 after projection', f, lambda j, e=eps: j['diagnostics_fold_mean'][e]['l2_post_median'], l2, 2)
    add(f'Table 4.14 eps={eps} values clipped %', f, lambda j, e=eps: j['diagnostics_fold_mean'][e]['frac_feat_clipped'] * 100, cl, 1)
add('S3 largest FGSM-PGD difference overall', f, lambda j: j['max_fgsm_pgd_diff_overall'], 6.1e-5, 'sig2')
add('Checkpoint ransomware test snapshots per fold', f, lambda j: j['n_ransom_test'], [1959, 1958, 1958, 1958, 1958], 'list')
add('Checkpoint integer features among the 20 per fold', f, lambda j: j['n_int_features'], [13, 13, 13, 12, 17], 'list')

# ---------------------------------------------------------------- 07 ONNX
f = '07_onnx_20.json'
add('Sec 4.7 ONNX vs Python max difference (20 features)', f, lambda j: j['max_abs_diff'], 1.068e-06, 'sig4')
add('Sec 4.7 ONNX label flips (20 features)', f, lambda j: j['label_flips'], 0, 'int')
add('Checkpoint deployed SHAP-20 feature order', f, lambda j: j['selected_features'],
    ['dlllist.avg_dlls_per_proc', 'svcscan.nservices', 'handles.avg_handles_per_proc', 'svcscan.process_services', 'svcscan.shared_process_services', 'handles.nevent',
     'pslist.avg_threads', 'ldrmodules.not_in_load', 'handles.nmutant', 'handles.nthread', 'malfind.uniqueInjections', 'dlllist.ndlls', 'callbacks.ncallbacks',
     'psxview.not_in_session_false_avg', 'handles.ndirectory', 'pslist.avg_handlers', 'ldrmodules.not_in_init', 'ldrmodules.not_in_load_avg', 'handles.nfile',
     'psxview.not_in_ethread_pool_false_avg'], 'list')
add('ONNX label flips (52 features)', '07_onnx_52.json', lambda j: j['label_flips'], 0, 'int')


# ---------------------------------------------------------------- comparison
def fmt_val(v, fm):
    if v is None: return None
    if fm == 'int': return int(round(v))
    if fm in ('set',): return sorted(v)
    if fm in ('list', 'bool', 'str'): return v
    if isinstance(fm, str) and fm.startswith('sig'):
        n = int(fm[3:]); return float(f'{v:.{n - 1}e}') if v != 0 else 0.0
    return round(float(v) + 0.0, fm)


cache = {}; rows = []
for e in E:
    path = os.path.join(a.results, e['file'])
    if path not in cache:
        cache[path] = json.load(open(path)) if os.path.exists(path) else None
    j = cache[path]
    if j is None:
        status, got = 'MISSING', None
    else:
        try:
            got = fmt_val(e['get'](j), e['fmt']); exp = fmt_val(e['expected'], e['fmt'])
            status = 'MATCH' if got == exp else 'DIFF'
        except Exception as ex:
            status, got = 'ERROR', f'{type(ex).__name__}: {ex}'
    rows.append(dict(item=e['label'] + (' [R]' if e['recon'] else ''), file=e['file'], expected=fmt_val(e['expected'], e['fmt']), obtained=got, status=status))

cnt = {s: sum(r['status'] == s for r in rows) for s in ['MATCH', 'DIFF', 'MISSING', 'ERROR']}
show = [r for r in rows if a.only is None or r['status'] == a.only]
w = max(len(r['item']) for r in show) if show else 10
for r in show:
    print(f"{r['status']:8s} {r['item']:<{w}}  expected {r['expected']!s:<14} obtained {r['obtained']!s}")
print('\nSummary:', cnt, f'({len(rows)} values checked)')
os.makedirs(a.results, exist_ok=True)
json.dump(dict(summary=cnt, rows=rows), open(os.path.join(a.results, 'compare_report.json'), 'w'), indent=1, default=str)
with open(os.path.join(a.results, 'compare_report.md'), 'w') as fh:
    fh.write('# Comparison with the values reported in Chapter 4\n\n')
    fh.write('Summary: ' + ', '.join(f'{k} {v}' for k, v in cnt.items()) + f' ({len(rows)} values). [R] = reconstructed analysis (original code not saved).\n\n')
    fh.write('| Status | Item | Expected | Obtained | Result file |\n|---|---|---|---|---|\n')
    for r in rows:
        fh.write(f"| {r['status']} | {r['item']} | {r['expected']} | {r['obtained']} | {r['file']} |\n")
print('wrote', os.path.join(a.results, 'compare_report.md'))
