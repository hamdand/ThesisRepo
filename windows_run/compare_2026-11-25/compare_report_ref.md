# compare.py report — thesis_code/reference_run/results (Linux reference run)

Generated 2026-11-25 by re-running the updated compare.py (after the 9-value update and rounding fixes of 23 Nov) on copies of the result JSONs; the original result folders were not modified.
compare.py SHA-256: d6c267e3bf6839df3d019536f29e06ea973c6daffbe34ade3d4253e6e868712d
Command: python compare.py --results <copy of thesis_code/reference_run/results (Linux reference run)>  (Python 3.10.12; compare.py uses only the standard library)


Summary: MATCH 696, DIFF 0, MISSING 0, ERROR 0 (696 values). [R] = reconstructed analysis (original code not saved).

| Status | Item | Expected | Obtained | Result file |
|---|---|---|---|---|
| MATCH | Sec 3.3 records (ransomware + benign) | 39089 | 39089 | 01_data_prep.json |
| MATCH | Sec 3.3 benign records | 29298 | 29298 | 01_data_prep.json |
| MATCH | Sec 3.3 features used | 52 | 52 | 01_data_prep.json |
| MATCH | Sec 3.3 constant features | ['handles.nport', 'pslist.nprocs64bit', 'svcscan.interactive_process_services'] | ['handles.nport', 'pslist.nprocs64bit', 'svcscan.interactive_process_services'] | 01_data_prep.json |
| MATCH | Table 4.1 Ako programs | 200 | 200 | 01_data_prep.json |
| MATCH | Table 4.1 Ako snapshots | 2000 | 2000 | 01_data_prep.json |
| MATCH | Table 4.1 Ako programs with snapshot 1 | 200 | 200 | 01_data_prep.json |
| MATCH | Table 4.1 Conti programs | 200 | 200 | 01_data_prep.json |
| MATCH | Table 4.1 Conti snapshots | 1988 | 1988 | 01_data_prep.json |
| MATCH | Table 4.1 Conti programs with snapshot 1 | 199 | 199 | 01_data_prep.json |
| MATCH | Table 4.1 Maze programs | 176 | 176 | 01_data_prep.json |
| MATCH | Table 4.1 Maze snapshots | 1958 | 1958 | 01_data_prep.json |
| MATCH | Table 4.1 Maze programs with snapshot 1 | 175 | 175 | 01_data_prep.json |
| MATCH | Table 4.1 Pysa programs | 192 | 192 | 01_data_prep.json |
| MATCH | Table 4.1 Pysa snapshots | 1717 | 1717 | 01_data_prep.json |
| MATCH | Table 4.1 Pysa programs with snapshot 1 | 167 | 167 | 01_data_prep.json |
| MATCH | Table 4.1 Shade programs | 229 | 229 | 01_data_prep.json |
| MATCH | Table 4.1 Shade snapshots | 2128 | 2128 | 01_data_prep.json |
| MATCH | Table 4.1 Shade programs with snapshot 1 | 211 | 211 | 01_data_prep.json |
| MATCH | Table 4.1 Total programs | 997 | 997 | 01_data_prep.json |
| MATCH | Table 4.1 Total snapshots | 9791 | 9791 | 01_data_prep.json |
| MATCH | Table 4.1 Total programs with snapshot 1 | 952 | 952 | 01_data_prep.json |
| MATCH | S4 programs without snapshot 1 | 45 | 45 | 01_data_prep.json |
| MATCH | S4 programs with repeated snapshot 1 | 29 | 29 | 01_data_prep.json |
| MATCH | S4 repeated snapshot-1 pairs identical | 29 | 29 | 01_data_prep.json |
| MATCH | Sec 4.9.5 extra duplicate copies, ransomware | 268 | 268 | 01_data_prep.json |
| MATCH | Sec 4.9.5 extra duplicate copies, benign | 67 | 67 | 01_data_prep.json |
| MATCH | Sec 4.9.4 benign records in duplicate vectors | 85 | 85 | 01_data_prep.json |
| MATCH | Sec 4.9.4 benign duplicate vectors | 18 | 18 | 01_data_prep.json |
| MATCH | Sec 4.9.1 features with single-rule accuracy >= 99% | 6 | 6 | 01_data_prep.json |
| MATCH | Sec 4.9.1 features with single-rule accuracy >= 95% | 19 | 19 | 01_data_prep.json |
| MATCH | Sec 4.9.2 median nservices at snapshot 1..10 | [389.0] | [389.0] | 01_data_prep.json |
| MATCH | Sec 4.9.2 programs with >1 snapshot | 988 | 988 | 01_data_prep.json |
| MATCH | Sec 4.9.2 programs with no change in nservices | 886 | 886 | 01_data_prep.json |
| MATCH | Sec 4.9.2 changed programs ending higher | 82 | 82 | 01_data_prep.json |
| MATCH | Sec 4.9.2 service tuple at snapshot 1, Ako % | 93.5 | 93.5 | 01_data_prep.json |
| MATCH | Sec 4.9.2 service tuple at snapshot 1, Conti % | 89.9 | 89.9 | 01_data_prep.json |
| MATCH | Sec 4.9.2 service tuple at snapshot 1, Maze % | 92.3 | 92.3 | 01_data_prep.json |
| MATCH | Sec 4.9.2 service tuple at snapshot 1, Pysa % | 94.3 | 94.3 | 01_data_prep.json |
| MATCH | Sec 4.9.2 service tuple at snapshot 1, Shade % | 88.2 | 88.2 | 01_data_prep.json |
| MATCH | Sec 4.9.2 service tuple, benign records | 15 | 15 | 01_data_prep.json |
| MATCH | Sec 4.9.2 pslist.nproc median benign | 42.0 | 42.0 | 01_data_prep.json |
| MATCH | Sec 4.9.2 pslist.nproc median snapshot 1 | 42.0 | 42.0 | 01_data_prep.json |
| MATCH | Sec 4.9.2 dlllist.ndlls median benign | 2086.0 | 2086.0 | 01_data_prep.json |
| MATCH | Sec 4.9.2 dlllist.ndlls median snapshot 1 | 1616.0 | 1616.0 | 01_data_prep.json |
| MATCH | Sec 4.9.2 handles.nhandles median benign | 12185.0 | 12185.0 | 01_data_prep.json |
| MATCH | Sec 4.9.2 handles.nhandles median snapshot 1 | 8763.0 | 8763.0 | 01_data_prep.json |
| MATCH | Table 4.10 hashes under >1 family | 0 | 0 | 01_data_prep.json |
| MATCH | Table 4.10 snapshots sharing vector with other family | 6 | 6 | 01_data_prep.json |
| MATCH | Dataset SHA-256 (checkpoint) | 624ecb6c9229cf62bd3b8f65d23a2b132760e6bada458aa46eee134a313840c4 | 624ecb6c9229cf62bd3b8f65d23a2b132760e6bada458aa46eee134a313840c4 | 01_data_prep.json |
| MATCH | Table 4.5 RF accuracy % | 99.992 | 99.992 | 02_binary_base7.json |
| MATCH | Table 4.5 RF accuracy CI low | 99.982 | 99.982 | 02_binary_base7.json |
| MATCH | Table 4.5 RF accuracy CI high | 100.0 | 100.0 | 02_binary_base7.json |
| MATCH | Table 4.5 RF balanced acc % | 99.991 | 99.991 | 02_binary_base7.json |
| MATCH | Table 4.5 RF balanced acc fold SD | 0.011 | 0.011 | 02_binary_base7.json |
| MATCH | Table 4.5 RF macro-F1 % | 99.99 | 99.99 | 02_binary_base7.json |
| MATCH | Table 4.5 RF recall % | 99.99 | 99.99 | 02_binary_base7.json |
| MATCH | Table 4.5 RF recall CI low | 99.97 | 99.97 | 02_binary_base7.json |
| MATCH | Table 4.5 RF recall CI high | 100.0 | 100.0 | 02_binary_base7.json |
| MATCH | Table 4.5 RF FPR % | 0.0068 | 0.0068 | 02_binary_base7.json |
| MATCH | Table 4.5 RF FPR CI low | 0.0019 | 0.0019 | 02_binary_base7.json |
| MATCH | Table 4.5 RF FPR CI high | 0.0249 | 0.0249 | 02_binary_base7.json |
| MATCH | Table 4.5 RF TP | 9790 | 9790 | 02_binary_base7.json |
| MATCH | Table 4.5 RF FN | 1 | 1 | 02_binary_base7.json |
| MATCH | Table 4.5 RF FP | 2 | 2 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack accuracy % | 99.982 | 99.982 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack accuracy CI low | 99.964 | 99.964 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack accuracy CI high | 99.997 | 99.997 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack balanced acc % | 99.971 | 99.971 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack balanced acc fold SD | 0.036 | 0.036 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack macro-F1 % | 99.976 | 99.976 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack recall % | 99.949 | 99.949 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack recall CI low | 99.88 | 99.88 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack recall CI high | 100.0 | 100.0 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack FPR % | 0.0068 | 0.0068 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack FPR CI low | 0.0019 | 0.0019 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack FPR CI high | 0.0249 | 0.0249 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack TP | 9786 | 9786 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack FN | 5 | 5 | 02_binary_base7.json |
| MATCH | Table 4.5 Stack FP | 2 | 2 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB accuracy % | 99.957 | 99.957 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB accuracy CI low | 99.909 | 99.909 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB accuracy CI high | 99.992 | 99.992 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB balanced acc % | 99.92 | 99.92 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB balanced acc fold SD | 0.148 | 0.148 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB macro-F1 % | 99.942 | 99.942 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB recall % | 99.847 | 99.847 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB recall CI low | 99.65 | 99.65 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB recall CI high | 99.99 | 99.99 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB FPR % | 0.0068 | 0.0068 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB FPR CI low | 0.0019 | 0.0019 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB FPR CI high | 0.0249 | 0.0249 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB TP | 9776 | 9776 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB FN | 15 | 15 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB FP | 2 | 2 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 accuracy % | 99.957 | 99.957 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 accuracy CI low | 99.909 | 99.909 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 accuracy CI high | 99.992 | 99.992 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 balanced acc % | 99.92 | 99.92 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 balanced acc fold SD | 0.148 | 0.148 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 macro-F1 % | 99.942 | 99.942 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 recall % | 99.847 | 99.847 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 recall CI low | 99.65 | 99.65 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 recall CI high | 99.99 | 99.99 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 FPR % | 0.0068 | 0.0068 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 FPR CI low | 0.0019 | 0.0019 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 FPR CI high | 0.0249 | 0.0249 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 TP | 9776 | 9776 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 FN | 15 | 15 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_ALL52 FP | 2 | 2 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg accuracy % | 99.954 | 99.954 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg accuracy CI low | 99.928 | 99.928 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg accuracy CI high | 99.977 | 99.977 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg balanced acc % | 99.942 | 99.942 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg balanced acc fold SD | 0.045 | 0.045 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg macro-F1 % | 99.939 | 99.939 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg recall % | 99.918 | 99.918 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg recall CI low | 99.83 | 99.83 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg recall CI high | 99.98 | 99.98 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg FPR % | 0.0341 | 0.0341 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg FPR CI low | 0.0185 | 0.0185 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg FPR CI high | 0.0628 | 0.0628 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg TP | 9783 | 9783 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg FN | 8 | 8 | 02_binary_base7.json |
| MATCH | Table 4.5 LogReg FP | 10 | 10 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM accuracy % | 99.951 | 99.951 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM accuracy CI low | 99.903 | 99.903 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM accuracy CI high | 99.987 | 99.987 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM balanced acc % | 99.913 | 99.913 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM balanced acc fold SD | 0.144 | 0.144 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM macro-F1 % | 99.935 | 99.935 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM recall % | 99.837 | 99.837 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM recall CI low | 99.64 | 99.64 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM recall CI high | 99.98 | 99.98 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM FPR % | 0.0102 | 0.0102 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM FPR CI low | 0.0035 | 0.0035 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM FPR CI high | 0.0301 | 0.0301 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM TP | 9775 | 9775 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM FN | 16 | 16 | 02_binary_base7.json |
| MATCH | Table 4.5 LightGBM FP | 3 | 3 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 accuracy % | 99.936 | 99.936 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 accuracy CI low | 99.883 | 99.883 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 accuracy CI high | 99.977 | 99.977 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 balanced acc % | 99.879 | 99.879 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 balanced acc fold SD | 0.217 | 0.217 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 macro-F1 % | 99.915 | 99.915 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 recall % | 99.765 | 99.765 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 recall CI low | 99.55 | 99.55 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 recall CI high | 99.93 | 99.93 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 FPR % | 0.0068 | 0.0068 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 FPR CI low | 0.0019 | 0.0019 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 FPR CI high | 0.0249 | 0.0249 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 TP | 9768 | 9768 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 FN | 23 | 23 | 02_binary_base7.json |
| MATCH | Table 4.5 XGB_MI20 FP | 2 | 2 | 02_binary_base7.json |
| MATCH | Sec 4.4 Stack programs with all snapshots detected | 994 | 994 | 02_binary_base7.json |
| MATCH | Sec 4.4 RF programs with all snapshots detected | 996 | 996 | 02_binary_base7.json |
| MATCH | Sec 4.4 XGB programs with all snapshots detected | 993 | 993 | 02_binary_base7.json |
| MATCH | Table 4.4 stable core (10 features) | ['callbacks.ncallbacks', 'dlllist.avg_dlls_per_proc', 'handles.avg_handles_per_proc', 'handles.nevent', 'handles.nmutant', 'handles.nthread', 'ldrmodules.not_in_load', 'pslist.avg_threads', 'svcscan.nservices', 'svcscan.process_services'] | ['callbacks.ncallbacks', 'dlllist.avg_dlls_per_proc', 'handles.avg_handles_per_proc', 'handles.nevent', 'handles.nmutant', 'handles.nthread', 'ldrmodules.not_in_load', 'pslist.avg_threads', 'svcscan.nservices', 'svcscan.process_services'] | 02_binary_base7.json |
| MATCH | Sec 4.3 distinct features selected over the 5 folds | 29 | 29 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 0 n_estimators | 109 | 109 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 0 max_depth | 3 | 3 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 0 learning_rate | 0.2557 | 0.2557 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 1 n_estimators | 122 | 122 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 1 max_depth | 4 | 4 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 1 learning_rate | 0.2467 | 0.2467 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 2 n_estimators | 216 | 216 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 2 max_depth | 3 | 3 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 2 learning_rate | 0.102 | 0.102 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 3 n_estimators | 100 | 100 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 3 max_depth | 3 | 3 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 3 learning_rate | 0.2212 | 0.2212 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 4 n_estimators | 204 | 204 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 4 max_depth | 4 | 4 | 02_binary_base7.json |
| MATCH | Checkpoint App. A fold 4 learning_rate | 0.1778 | 0.1778 | 02_binary_base7.json |
| MATCH | Sec 4.9.5 records after removing duplicates | 38754 | 38754 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup Stack accuracy % | 99.992 | 99.992 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup RF accuracy % | 99.987 | 99.987 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup XGB accuracy % | 99.99 | 99.99 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup Stack FN | 1 | 1 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup Stack FP | 2 | 2 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup Stack CI low | 99.982 | 99.982 | 02_binary_dedup.json |
| MATCH | Sec 4.9.5 dedup Stack CI high | 100.0 | 100.0 | 02_binary_dedup.json |
| MATCH | Table 4.16 e1main Stack accuracy % | 99.99 | 99.99 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main Stack FN | 2 | 2 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main Stack FP | 2 | 2 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main RF accuracy % | 99.987 | 99.987 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main RF FN | 1 | 1 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main RF FP | 4 | 4 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main XGB accuracy % | 99.982 | 99.982 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main XGB FN | 3 | 3 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main XGB FP | 4 | 4 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main LightGBM accuracy % | 99.974 | 99.974 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main LightGBM FN | 6 | 6 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main LightGBM FP | 4 | 4 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main LogReg accuracy % | 99.928 | 99.928 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main LogReg FN | 7 | 7 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1main LogReg FP | 21 | 21 | 02_binary_e1main.json |
| MATCH | Table 4.16 e1fold Stack accuracy % | 99.99 | 99.99 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold Stack FN | 1 | 1 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold Stack FP | 3 | 3 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold RF accuracy % | 99.985 | 99.985 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold RF FN | 1 | 1 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold RF FP | 5 | 5 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold XGB accuracy % | 99.987 | 99.987 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold XGB FN | 0 | 0 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold XGB FP | 5 | 5 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold LightGBM accuracy % | 99.974 | 99.974 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold LightGBM FN | 5 | 5 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold LightGBM FP | 5 | 5 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold LogReg accuracy % | 99.931 | 99.931 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold LogReg FN | 9 | 9 | 02_binary_e1fold.json |
| MATCH | Table 4.16 e1fold LogReg FP | 18 | 18 | 02_binary_e1fold.json |
| MATCH | Table 4.18 gdup benign groups | 29231 | 29231 | 02_binary_gdup.json |
| MATCH | Table 4.18 gdup largest benign group | 11 | 11 | 02_binary_gdup.json |
| MATCH | Table 4.18 gdup Stack accuracy % | 99.992 | 99.992 | 02_binary_gdup.json |
| MATCH | Table 4.18 gdup Stack FP | 2 | 2 | 02_binary_gdup.json |
| MATCH | Table 4.18 gdup RF FP | 2 | 2 | 02_binary_gdup.json |
| MATCH | Table 4.18 gdup XGB FP | 2 | 2 | 02_binary_gdup.json |
| MATCH | Table 4.18 gc01 benign groups | 6733 | 6733 | 02_binary_gc01.json |
| MATCH | Table 4.18 gc01 largest benign group | 997 | 997 | 02_binary_gc01.json |
| MATCH | Table 4.18 gc01 Stack accuracy % | 99.992 | 99.992 | 02_binary_gc01.json |
| MATCH | Table 4.18 gc01 Stack FP | 2 | 2 | 02_binary_gc01.json |
| MATCH | Table 4.18 gc01 RF FP | 2 | 2 | 02_binary_gc01.json |
| MATCH | Table 4.18 gc01 XGB FP | 2 | 2 | 02_binary_gc01.json |
| MATCH | Table 4.18 gc025 benign groups | 3640 | 3640 | 02_binary_gc025.json |
| MATCH | Table 4.18 gc025 largest benign group | 1214 | 1214 | 02_binary_gc025.json |
| MATCH | Table 4.18 gc025 Stack accuracy % | 99.977 | 99.977 | 02_binary_gc025.json |
| MATCH | Table 4.18 gc025 Stack FP | 2 | 2 | 02_binary_gc025.json |
| MATCH | Table 4.18 gc025 RF FP | 30 | 30 | 02_binary_gc025.json |
| MATCH | Table 4.18 gc025 XGB FP | 2 | 2 | 02_binary_gc025.json |
| MATCH | Table 4.18 gk200 benign groups | 200 | 200 | 02_binary_gk200.json |
| MATCH | Table 4.18 gk200 largest benign group | 1030 | 1030 | 02_binary_gk200.json |
| MATCH | Table 4.18 gk200 Stack accuracy % | 99.926 | 99.926 | 02_binary_gk200.json |
| MATCH | Table 4.18 gk200 Stack FP | 25 | 25 | 02_binary_gk200.json |
| MATCH | Table 4.18 gk200 RF FP | 41 | 41 | 02_binary_gk200.json |
| MATCH | Table 4.18 gk200 XGB FP | 22 | 22 | 02_binary_gk200.json |
| MATCH | Table 4.18 note gk200 Stack accuracy Wilson low | 99.893 | 99.893 | 02_binary_gk200.json |
| MATCH | Table 4.18 note gk200 Stack accuracy Wilson high | 99.948 | 99.948 | 02_binary_gk200.json |
| MATCH | Table 4.18 note gk200 Stack recall % | 99.959 | 99.959 | 02_binary_gk200.json |
| MATCH | Table 4.7 Ako programs with snapshot 1 | 200 | 200 | 03_lofo.json |
| MATCH | Table 4.7 Ako detected at snapshot 1 | 200 | 200 | 03_lofo.json |
| MATCH | Table 4.7 Ako all snapshots detected | 198 | 198 | 03_lofo.json |
| MATCH | Table 4.7 Ako benign false positives | 0 | 0 | 03_lofo.json |
| MATCH | Table 4.7 Ako benign test records | 5859 | 5859 | 03_lofo.json |
| MATCH | Table 4.7 Conti programs with snapshot 1 | 199 | 199 | 03_lofo.json |
| MATCH | Table 4.7 Conti detected at snapshot 1 | 199 | 199 | 03_lofo.json |
| MATCH | Table 4.7 Conti all snapshots detected | 200 | 200 | 03_lofo.json |
| MATCH | Table 4.7 Conti benign false positives | 0 | 0 | 03_lofo.json |
| MATCH | Table 4.7 Conti benign test records | 5859 | 5859 | 03_lofo.json |
| MATCH | Table 4.7 Maze programs with snapshot 1 | 175 | 175 | 03_lofo.json |
| MATCH | Table 4.7 Maze detected at snapshot 1 | 175 | 175 | 03_lofo.json |
| MATCH | Table 4.7 Maze all snapshots detected | 176 | 176 | 03_lofo.json |
| MATCH | Table 4.7 Maze benign false positives | 0 | 0 | 03_lofo.json |
| MATCH | Table 4.7 Maze benign test records | 5859 | 5859 | 03_lofo.json |
| MATCH | Table 4.7 Pysa programs with snapshot 1 | 167 | 167 | 03_lofo.json |
| MATCH | Table 4.7 Pysa detected at snapshot 1 | 167 | 167 | 03_lofo.json |
| MATCH | Table 4.7 Pysa all snapshots detected | 191 | 191 | 03_lofo.json |
| MATCH | Table 4.7 Pysa benign false positives | 0 | 0 | 03_lofo.json |
| MATCH | Table 4.7 Pysa benign test records | 5859 | 5859 | 03_lofo.json |
| MATCH | Table 4.7 Shade programs with snapshot 1 | 211 | 211 | 03_lofo.json |
| MATCH | Table 4.7 Shade detected at snapshot 1 | 211 | 211 | 03_lofo.json |
| MATCH | Table 4.7 Shade all snapshots detected | 229 | 229 | 03_lofo.json |
| MATCH | Table 4.7 Shade benign false positives | 0 | 0 | 03_lofo.json |
| MATCH | Table 4.7 Shade benign test records | 5859 | 5859 | 03_lofo.json |
| MATCH | Sec 4.5 Stack snapshot hits (of 9,791) | 9782 | 9782 | 03_lofo.json |
| MATCH | Sec 4.5 RF snapshot hits | 9790 | 9790 | 03_lofo.json |
| MATCH | Sec 4.5 XGB snapshot hits | 9785 | 9785 | 03_lofo.json |
| MATCH | S4 detected at earliest available snapshot (of 997) | 996 | 996 | 03_lofo.json |
| MATCH | S4 programs without snapshot 1 detected (of 45) | 44 | 44 | 03_lofo.json |
| MATCH | Fig 4.3 kNN_k15 test accuracy % | 39.06 | 39.06 | 04_family_ladder.json |
| MATCH | Fig 4.3 kNN_k15 SD | 2.38 | 2.38 | 04_family_ladder.json |
| MATCH | Fig 4.3 kNN_k15 training accuracy % | 52.92 | 52.92 | 04_family_ladder.json |
| MATCH | Fig 4.3 DeepMLP test accuracy % | 41.0 | 41.0 | 04_family_ladder.json |
| MATCH | Fig 4.3 DeepMLP SD | 2.86 | 2.86 | 04_family_ladder.json |
| MATCH | Fig 4.3 DeepMLP training accuracy % | 59.66 | 59.66 | 04_family_ladder.json |
| MATCH | Fig 4.3 ExtraTrees test accuracy % | 43.58 | 43.58 | 04_family_ladder.json |
| MATCH | Fig 4.3 ExtraTrees SD | 1.7 | 1.7 | 04_family_ladder.json |
| MATCH | Fig 4.3 ExtraTrees training accuracy % | 99.97 | 99.97 | 04_family_ladder.json |
| MATCH | Fig 4.3 CatBoost test accuracy % | 44.96 | 44.96 | 04_family_ladder.json |
| MATCH | Fig 4.3 CatBoost SD | 2.98 | 2.98 | 04_family_ladder.json |
| MATCH | Fig 4.3 CatBoost training accuracy % | 69.49 | 69.49 | 04_family_ladder.json |
| MATCH | Fig 4.3 RandomForest test accuracy % | 45.93 | 45.93 | 04_family_ladder.json |
| MATCH | Fig 4.3 RandomForest SD | 2.59 | 2.59 | 04_family_ladder.json |
| MATCH | Fig 4.3 RandomForest training accuracy % | 99.97 | 99.97 | 04_family_ladder.json |
| MATCH | Fig 4.3 LightGBM test accuracy % | 46.76 | 46.76 | 04_family_ladder.json |
| MATCH | Fig 4.3 LightGBM SD | 2.33 | 2.33 | 04_family_ladder.json |
| MATCH | Fig 4.3 LightGBM training accuracy % | 92.56 | 92.56 | 04_family_ladder.json |
| MATCH | Table 4.8 Ako snapshot precision % | 39.4 | 39.4 | 04_family_metrics.json |
| MATCH | Table 4.8 Ako snapshot recall % | 41.2 | 41.2 | 04_family_metrics.json |
| MATCH | Table 4.8 Ako snapshot F1 % | 40.3 | 40.3 | 04_family_metrics.json |
| MATCH | Table 4.8 Ako sequence precision % | 45.5 | 45.5 | 04_family_metrics.json |
| MATCH | Table 4.8 Ako sequence recall % | 48.5 | 48.5 | 04_family_metrics.json |
| MATCH | Table 4.8 Ako sequence F1 % | 47.0 | 47.0 | 04_family_metrics.json |
| MATCH | Table 4.8 Conti snapshot precision % | 45.7 | 45.7 | 04_family_metrics.json |
| MATCH | Table 4.8 Conti snapshot recall % | 48.6 | 48.6 | 04_family_metrics.json |
| MATCH | Table 4.8 Conti snapshot F1 % | 47.1 | 47.1 | 04_family_metrics.json |
| MATCH | Table 4.8 Conti sequence precision % | 48.1 | 48.1 | 04_family_metrics.json |
| MATCH | Table 4.8 Conti sequence recall % | 49.5 | 49.5 | 04_family_metrics.json |
| MATCH | Table 4.8 Conti sequence F1 % | 48.8 | 48.8 | 04_family_metrics.json |
| MATCH | Table 4.8 Maze snapshot precision % | 49.8 | 49.8 | 04_family_metrics.json |
| MATCH | Table 4.8 Maze snapshot recall % | 45.3 | 45.3 | 04_family_metrics.json |
| MATCH | Table 4.8 Maze snapshot F1 % | 47.4 | 47.4 | 04_family_metrics.json |
| MATCH | Table 4.8 Maze sequence precision % | 51.8 | 51.8 | 04_family_metrics.json |
| MATCH | Table 4.8 Maze sequence recall % | 48.3 | 48.3 | 04_family_metrics.json |
| MATCH | Table 4.8 Maze sequence F1 % | 50.0 | 50.0 | 04_family_metrics.json |
| MATCH | Table 4.8 Pysa snapshot precision % | 44.5 | 44.5 | 04_family_metrics.json |
| MATCH | Table 4.8 Pysa snapshot recall % | 37.1 | 37.1 | 04_family_metrics.json |
| MATCH | Table 4.8 Pysa snapshot F1 % | 40.4 | 40.4 | 04_family_metrics.json |
| MATCH | Table 4.8 Pysa sequence precision % | 55.1 | 55.1 | 04_family_metrics.json |
| MATCH | Table 4.8 Pysa sequence recall % | 44.8 | 44.8 | 04_family_metrics.json |
| MATCH | Table 4.8 Pysa sequence F1 % | 49.4 | 49.4 | 04_family_metrics.json |
| MATCH | Table 4.8 Shade snapshot precision % | 53.2 | 53.2 | 04_family_metrics.json |
| MATCH | Table 4.8 Shade snapshot recall % | 59.4 | 59.4 | 04_family_metrics.json |
| MATCH | Table 4.8 Shade snapshot F1 % | 56.2 | 56.2 | 04_family_metrics.json |
| MATCH | Table 4.8 Shade sequence precision % | 56.6 | 56.6 | 04_family_metrics.json |
| MATCH | Table 4.8 Shade sequence recall % | 63.8 | 63.8 | 04_family_metrics.json |
| MATCH | Table 4.8 Shade sequence F1 % | 60.0 | 60.0 | 04_family_metrics.json |
| MATCH | Table 4.8 snapshot accuracy % | 46.76 | 46.76 | 04_family_metrics.json |
| MATCH | Table 4.8 snapshot CI low | 44.37 | 44.37 | 04_family_metrics.json |
| MATCH | Table 4.8 snapshot CI high | 49.08 | 49.08 | 04_family_metrics.json |
| MATCH | Table 4.8 snapshot balanced accuracy % | 46.32 | 46.32 | 04_family_metrics.json |
| MATCH | Table 4.8 snapshot macro-F1 % | 46.29 | 46.29 | 04_family_metrics.json |
| MATCH | Table 4.8 sequence accuracy % | 51.45 | 51.45 | 04_family_metrics.json |
| MATCH | Table 4.8 sequence CI low | 48.35 | 48.35 | 04_family_metrics.json |
| MATCH | Table 4.8 sequence CI high | 54.55 | 54.55 | 04_family_metrics.json |
| MATCH | Table 4.8 sequence balanced accuracy % | 50.97 | 50.97 | 04_family_metrics.json |
| MATCH | Table 4.8 sequence macro-F1 % | 51.03 | 51.03 | 04_family_metrics.json |
| MATCH | Sec 4.6.3 sequence LightGBM % | 51.45 | 51.45 | 04_family_sequence.json |
| MATCH | Sec 4.6.3 sequence random forest % | 49.45 | 49.45 | 04_family_sequence.json |
| MATCH | Sec 4.6.3 sequence snapshots 1-3 LightGBM % | 47.89 | 47.89 | 04_family_sequence.json |
| MATCH | Sec 4.6.3 sequence snapshots 1-3 programs | 973 | 973 | 04_family_sequence.json |
| MATCH | Sec 4.6.3 majority vote % | 50.55 | 50.55 | 04_family_sequence.json |
| MATCH | Table 4.10 learning curve 0.2 | 39.42 | 39.42 | 04_family_bound.json |
| MATCH | Table 4.10 learning curve 0.4 | 42.53 | 42.53 | 04_family_bound.json |
| MATCH | Table 4.10 learning curve 0.6 | 45.85 | 45.85 | 04_family_bound.json |
| MATCH | Table 4.10 learning curve 0.8 | 49.95 | 49.95 | 04_family_bound.json |
| MATCH | Table 4.10 learning curve 1.0 | 51.76 | 51.76 | 04_family_bound.json |
| MATCH | Table 4.10 shuffled-label control % | 21.66 | 21.66 | 04_family_bound.json |
| MATCH | Table 4.10 grouped 1-NN error % | 61.29 | 61.29 | 04_family_bound.json |
| MATCH | Table 4.10 Cover-Hart Bayes error bound % | 41.3 | 41.3 | 04_family_bound.json |
| MATCH | Sec 4.6.2 tuned stack full fold 0 | 0.4686 | 0.4686 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack full fold 1 | 0.4397 | 0.4397 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack full fold 2 | 0.3858 | 0.3858 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack full fold 3 | 0.4287 | 0.4287 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack full fold 4 | 0.4404 | 0.4404 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack full mean % | 43.26 | 43.26 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack full SD | 2.69 | 2.69 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early fold 0 | 0.4286 | 0.4286 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early fold 1 | 0.3986 | 0.3986 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early fold 2 | 0.5009 | 0.5009 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early fold 3 | 0.4106 | 0.4106 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early fold 4 | 0.4293 | 0.4293 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early mean % | 43.36 | 43.36 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 tuned stack early SD | 3.56 | 3.56 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 early window snapshots | 2936 | 2936 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 early window programs | 973 | 973 | 04_family_tuned_stack.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 1 % [R] | 45.57 | 45.57 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 2 % [R] | 44.28 | 44.28 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 3 % [R] | 42.38 | 42.38 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 4 % [R] | 42.7 | 42.7 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 5 % [R] | 44.82 | 44.82 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 6 % [R] | 41.99 | 41.99 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 7 % [R] | 42.71 | 42.71 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 8 % [R] | 43.55 | 43.55 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 9 % [R] | 48.82 | 48.82 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 XGBoost at snapshot 10 % [R] | 43.7 | 43.7 | 04_family_per_snapshot.json |
| MATCH | Sec 4.6.2 snapshots at index 1 [R] | 981 | 981 | 04_family_per_snapshot.json |
| MATCH | Table 4.10 separability, families [R] | 0.274 | 0.274 | 04_family_checks.json |
| MATCH | Table 4.10 separability, ransomware vs benign [R] | 1.575 | 1.575 | 04_family_checks.json |
| MATCH | Table 4.19 all 52 accuracy % | 46.76 | 46.76 | 04_family_confound.json |
| MATCH | Table 4.19 all 52 balanced accuracy % | 46.32 | 46.32 | 04_family_confound.json |
| MATCH | Table 4.19 svcscan only (6) accuracy % | 25.31 | 25.31 | 04_family_confound.json |
| MATCH | Table 4.19 svcscan only (6) balanced accuracy % | 24.46 | 24.46 | 04_family_confound.json |
| MATCH | Table 4.19 without svcscan (46) accuracy % | 46.86 | 46.86 | 04_family_confound.json |
| MATCH | Table 4.19 without svcscan (46) balanced accuracy % | 46.41 | 46.41 | 04_family_confound.json |
| MATCH | Table 4.19 only the 19 class-separating features accuracy % | 46.29 | 46.29 | 04_family_confound.json |
| MATCH | Table 4.19 only the 19 class-separating features balanced accuracy % | 45.78 | 45.78 | 04_family_confound.json |
| MATCH | Table 4.19 without the 19 class-separating features accuracy % | 42.52 | 42.52 | 04_family_confound.json |
| MATCH | Table 4.19 without the 19 class-separating features balanced accuracy % | 42.17 | 42.17 | 04_family_confound.json |
| MATCH | Table 4.15 svcscan.nservices in-sample % | 99.683 | 99.683 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.nservices held-out % | 99.683 | 99.683 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.nservices fold SD | 0.117 | 0.117 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.nservices threshold | 389.0 | 389.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.nservices benign median | 395.0 | 395.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.nservices ransomware median | 389.0 | 389.0 | 05_validity_e3.json |
| MATCH | Table 4.15 dlllist.avg_dlls_per_proc in-sample % | 99.675 | 99.675 | 05_validity_e3.json |
| MATCH | Table 4.15 dlllist.avg_dlls_per_proc held-out % | 99.675 | 99.675 | 05_validity_e3.json |
| MATCH | Table 4.15 dlllist.avg_dlls_per_proc fold SD | 0.205 | 0.205 | 05_validity_e3.json |
| MATCH | Table 4.15 dlllist.avg_dlls_per_proc threshold | 40.74 | 40.74 | 05_validity_e3.json |
| MATCH | Table 4.15 dlllist.avg_dlls_per_proc benign median | 49.61 | 49.61 | 05_validity_e3.json |
| MATCH | Table 4.15 dlllist.avg_dlls_per_proc ransomware median | 38.69 | 38.69 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.shared_process_services in-sample % | 99.626 | 99.626 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.shared_process_services held-out % | 99.626 | 99.626 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.shared_process_services fold SD | 0.074 | 0.074 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.shared_process_services threshold | 116.0 | 116.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.shared_process_services benign median | 118.0 | 118.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.shared_process_services ransomware median | 116.0 | 116.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.kernel_drivers in-sample % | 99.542 | 99.542 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.kernel_drivers held-out % | 99.542 | 99.542 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.kernel_drivers fold SD | 0.081 | 0.081 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.kernel_drivers threshold | 221.0 | 221.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.kernel_drivers benign median | 222.0 | 222.0 | 05_validity_e3.json |
| MATCH | Table 4.15 svcscan.kernel_drivers ransomware median | 221.0 | 221.0 | 05_validity_e3.json |
| MATCH | Table 4.15 pslist.avg_handlers in-sample % | 99.447 | 99.447 | 05_validity_e3.json |
| MATCH | Table 4.15 pslist.avg_handlers held-out % | 99.43 | 99.43 | 05_validity_e3.json |
| MATCH | Table 4.15 pslist.avg_handlers fold SD | 0.372 | 0.372 | 05_validity_e3.json |
| MATCH | Table 4.15 pslist.avg_handlers threshold | 225.2 | 225.2 | 05_validity_e3.json |
| MATCH | Table 4.15 pslist.avg_handlers benign median | 289.65 | 289.65 | 05_validity_e3.json |
| MATCH | Table 4.15 pslist.avg_handlers ransomware median | 208.44 | 208.44 | 05_validity_e3.json |
| MATCH | Table 4.15 handles.avg_handles_per_proc in-sample % | 99.417 | 99.417 | 05_validity_e3.json |
| MATCH | Table 4.15 handles.avg_handles_per_proc held-out % | 99.412 | 99.412 | 05_validity_e3.json |
| MATCH | Table 4.15 handles.avg_handles_per_proc fold SD | 0.363 | 0.363 | 05_validity_e3.json |
| MATCH | Table 4.15 handles.avg_handles_per_proc threshold | 225.6 | 225.6 | 05_validity_e3.json |
| MATCH | Table 4.15 handles.avg_handles_per_proc benign median | 291.26 | 291.26 | 05_validity_e3.json |
| MATCH | Table 4.15 handles.avg_handles_per_proc ransomware median | 209.26 | 209.26 | 05_validity_e3.json |
| MATCH | Sec 4.9.1 held-out rules >= 99% | 6 | 6 | 05_validity_e3.json |
| MATCH | Sec 4.9.1 held-out rules >= 95% | 19 | 19 | 05_validity_e3.json |
| MATCH | E3 nested single rule accuracy % | 99.637 | 99.637 | 05_validity_e3.json |
| MATCH | E3 nested single rule TP | 9737 | 9737 | 05_validity_e3.json |
| MATCH | E3 nested single rule FN | 54 | 54 | 05_validity_e3.json |
| MATCH | E3 nested single rule FP | 88 | 88 | 05_validity_e3.json |
| MATCH | Table 4.17 0 removed: kept | 52 | 52 | 05_validity_e1.json |
| MATCH | Table 4.17 0 removed: accuracy % | 99.957 | 99.957 | 05_validity_e1.json |
| MATCH | Table 4.17 0 removed: balanced % | 99.92 | 99.92 | 05_validity_e1.json |
| MATCH | Table 4.17 0 removed: recall % | 99.847 | 99.847 | 05_validity_e1.json |
| MATCH | Table 4.17 0 removed: FPR % | 0.007 | 0.007 | 05_validity_e1.json |
| MATCH | Table 4.17 19 removed: kept | 33 | 33 | 05_validity_e1.json |
| MATCH | Table 4.17 19 removed: accuracy % | 99.967 | 99.967 | 05_validity_e1.json |
| MATCH | Table 4.17 19 removed: balanced % | 99.951 | 99.951 | 05_validity_e1.json |
| MATCH | Table 4.17 19 removed: recall % | 99.918 | 99.918 | 05_validity_e1.json |
| MATCH | Table 4.17 19 removed: FPR % | 0.017 | 0.017 | 05_validity_e1.json |
| MATCH | Table 4.17 23 removed: kept | 29 | 29 | 05_validity_e1.json |
| MATCH | Table 4.17 23 removed: accuracy % | 99.959 | 99.959 | 05_validity_e1.json |
| MATCH | Table 4.17 23 removed: balanced % | 99.949 | 99.949 | 05_validity_e1.json |
| MATCH | Table 4.17 23 removed: recall % | 99.929 | 99.929 | 05_validity_e1.json |
| MATCH | Table 4.17 23 removed: FPR % | 0.031 | 0.031 | 05_validity_e1.json |
| MATCH | Table 4.17 27 removed: kept | 25 | 25 | 05_validity_e1.json |
| MATCH | Table 4.17 27 removed: accuracy % | 99.923 | 99.923 | 05_validity_e1.json |
| MATCH | Table 4.17 27 removed: balanced % | 99.888 | 99.888 | 05_validity_e1.json |
| MATCH | Table 4.17 27 removed: recall % | 99.816 | 99.816 | 05_validity_e1.json |
| MATCH | Table 4.17 27 removed: FPR % | 0.041 | 0.041 | 05_validity_e1.json |
| MATCH | Table 4.17 29 removed: kept | 23 | 23 | 05_validity_e1.json |
| MATCH | Table 4.17 29 removed: accuracy % | 99.713 | 99.713 | 05_validity_e1.json |
| MATCH | Table 4.17 29 removed: balanced % | 99.513 | 99.513 | 05_validity_e1.json |
| MATCH | Table 4.17 29 removed: recall % | 99.111 | 99.111 | 05_validity_e1.json |
| MATCH | Table 4.17 29 removed: FPR % | 0.085 | 0.085 | 05_validity_e1.json |
| MATCH | Table 4.17 31 removed: kept | 21 | 21 | 05_validity_e1.json |
| MATCH | Table 4.17 31 removed: accuracy % | 97.713 | 97.713 | 05_validity_e1.json |
| MATCH | Table 4.17 31 removed: balanced % | 96.138 | 96.138 | 05_validity_e1.json |
| MATCH | Table 4.17 31 removed: recall % | 92.983 | 92.983 | 05_validity_e1.json |
| MATCH | Table 4.17 31 removed: FPR % | 0.707 | 0.707 | 05_validity_e1.json |
| MATCH | Table 4.17 33 removed: kept | 19 | 19 | 05_validity_e1.json |
| MATCH | Table 4.17 33 removed: accuracy % | 95.354 | 95.354 | 05_validity_e1.json |
| MATCH | Table 4.17 33 removed: balanced % | 92.426 | 92.426 | 05_validity_e1.json |
| MATCH | Table 4.17 33 removed: recall % | 86.559 | 86.559 | 05_validity_e1.json |
| MATCH | Table 4.17 33 removed: FPR % | 1.707 | 1.707 | 05_validity_e1.json |
| MATCH | Table 4.17 40 removed: kept | 12 | 12 | 05_validity_e1.json |
| MATCH | Table 4.17 40 removed: accuracy % | 93.934 | 93.934 | 05_validity_e1.json |
| MATCH | Table 4.17 40 removed: balanced % | 90.34 | 90.34 | 05_validity_e1.json |
| MATCH | Table 4.17 40 removed: recall % | 83.138 | 83.138 | 05_validity_e1.json |
| MATCH | Table 4.17 40 removed: FPR % | 2.458 | 2.458 | 05_validity_e1.json |
| MATCH | Table 4.17 41 removed: kept | 11 | 11 | 05_validity_e1.json |
| MATCH | Table 4.17 41 removed: accuracy % | 86.229 | 86.229 | 05_validity_e1.json |
| MATCH | Table 4.17 41 removed: balanced % | 75.499 | 75.499 | 05_validity_e1.json |
| MATCH | Table 4.17 41 removed: recall % | 53.999 | 53.999 | 05_validity_e1.json |
| MATCH | Table 4.17 41 removed: FPR % | 3.0 | 3.0 | 05_validity_e1.json |
| MATCH | E1 remaining features with |rho| >= 0.8 | 5 | 5 | 05_validity_e1.json |
| MATCH | E1 remaining features with |rho| >= 0.6 | 14 | 14 | 05_validity_e1.json |
| MATCH | Sec 4.9.4 benign test records with identical training vector | 83 | 83 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 median benign nearest-neighbour distance | 0.008 | 0.008 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 median consecutive-snapshot distance | 1.278 | 1.278 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 benign test with training neighbour within 0.1 (n) | 24104 | 24104 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 within 0.1 % | 82.3 | 82.3 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 within 0.5 (n) | 28266 | 28266 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 within 0.5 % | 96.5 | 96.5 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 isolated benign records (> 0.5 units) [R] | 1032 | 1032 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 Stack FP among isolated records [R] | 2 | 2 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 FPR among isolated records % [R] | 0.19 | 0.19 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 exact CI low [R] | 0.02 | 0.02 | 05_validity_e2.json |
| MATCH | Sec 4.9.4 exact CI high [R] | 0.7 | 0.7 | 05_validity_e2.json |
| MATCH | E2 isolated benign records (> 1.0 units) [R] | 132 | 132 | 05_validity_e2.json |
| MATCH | E2 Stack FP among records > 1.0 units [R] | 1 | 1 | 05_validity_e2.json |
| MATCH | Table 4.3 family k=5 mean % | 45.34 | 45.34 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=5 SD | 2.45 | 2.45 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=5 mean % | 99.91 | 99.91 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=5 SD | 0.14 | 0.14 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=10 mean % | 46.56 | 46.56 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=10 SD | 2.06 | 2.06 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=10 mean % | 99.91 | 99.91 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=10 SD | 0.14 | 0.14 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=15 mean % | 46.7 | 46.7 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=15 SD | 2.75 | 2.75 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=15 mean % | 99.92 | 99.92 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=15 SD | 0.15 | 0.15 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=20 mean % | 46.86 | 46.86 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=20 SD | 2.34 | 2.34 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=20 mean % | 99.92 | 99.92 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=20 SD | 0.15 | 0.15 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=25 mean % | 46.41 | 46.41 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=25 SD | 2.28 | 2.28 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=25 mean % | 99.92 | 99.92 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=25 SD | 0.15 | 0.15 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=30 mean % | 46.52 | 46.52 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=30 SD | 2.39 | 2.39 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=30 mean % | 99.92 | 99.92 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=30 SD | 0.15 | 0.15 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=52 mean % | 45.76 | 45.76 | 05_validity_e4.json |
| MATCH | Table 4.3 family k=52 SD | 2.31 | 2.31 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=52 mean % | 99.92 | 99.92 | 05_validity_e4.json |
| MATCH | Table 4.3 binary k=52 SD | 0.15 | 0.15 | 05_validity_e4.json |
| MATCH | Table 4.3 family nested mean % | 46.78 | 46.78 | 05_validity_e4.json |
| MATCH | Table 4.3 family nested SD | 2.19 | 2.19 | 05_validity_e4.json |
| MATCH | Table 4.3 family nested k per fold | [15, 20, 20, 10, 15] | [15, 20, 20, 10, 15] | 05_validity_e4.json |
| MATCH | Table 4.3 binary nested mean % | 99.91 | 99.91 | 05_validity_e4.json |
| MATCH | Table 4.3 binary nested SD | 0.14 | 0.14 | 05_validity_e4.json |
| MATCH | Table 4.3 binary nested k per fold | [10, 10, 20, 30, 5] | [10, 10, 20, 30, 5] | 05_validity_e4.json |
| MATCH | Table 4.6 RF right / Stack wrong | 4 | 4 | 05_validity_s1.json |
| MATCH | Table 4.6 Stack right / RF wrong | 0 | 0 | 05_validity_s1.json |
| MATCH | Table 4.6 McNemar p RF vs Stack | 0.125 | 0.125 | 05_validity_s1.json |
| MATCH | Table 4.6 accuracy diff RF - Stack (pp) | 0.01 | 0.01 | 05_validity_s1.json |
| MATCH | Table 4.6 diff RF - Stack CI low | 0.0 | 0.0 | 05_validity_s1.json |
| MATCH | Table 4.6 diff RF - Stack CI high | 0.026 | 0.026 | 05_validity_s1.json |
| MATCH | Table 4.6 Stack right / XGB wrong | 12 | 12 | 05_validity_s1.json |
| MATCH | Table 4.6 XGB right / Stack wrong | 2 | 2 | 05_validity_s1.json |
| MATCH | Table 4.6 McNemar p Stack vs XGB | 0.013 | 0.013 | 05_validity_s1.json |
| MATCH | Table 4.6 accuracy diff XGB - Stack (pp) | -0.026 | -0.026 | 05_validity_s1.json |
| MATCH | Table 4.6 diff XGB - Stack CI low | -0.068 | -0.068 | 05_validity_s1.json |
| MATCH | Table 4.6 diff XGB - Stack CI high | 0.005 | 0.005 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier x1e-4 Stack | 1.49 | 1.49 | 05_validity_s1.json |
| MATCH | Table 4.6 ECE x1e-4 Stack | 2.29 | 2.29 | 05_validity_s1.json |
| MATCH | Table 4.6 predictions in (0.05, 0.95) Stack | 16 | 16 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier x1e-4 RF | 1.78 | 1.78 | 05_validity_s1.json |
| MATCH | Table 4.6 ECE x1e-4 RF | 5.58 | 5.58 | 05_validity_s1.json |
| MATCH | Table 4.6 predictions in (0.05, 0.95) RF | 118 | 118 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier x1e-4 XGB | 3.52 | 3.52 | 05_validity_s1.json |
| MATCH | Table 4.6 ECE x1e-4 XGB | 3.11 | 3.11 | 05_validity_s1.json |
| MATCH | Table 4.6 predictions in (0.05, 0.95) XGB | 20 | 20 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier diff RF - Stack x1e-4 | 0.29 | 0.29 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier diff RF CI low [R] | -0.55 | -0.55 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier diff RF CI high [R] | 1.08 | 1.08 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier diff XGB - Stack x1e-4 | 2.03 | 2.03 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier diff XGB CI low [R] | -0.45 | -0.45 | 05_validity_s1.json |
| MATCH | Table 4.6 Brier diff XGB CI high [R] | 5.47 | 5.47 | 05_validity_s1.json |
| MATCH | Sec 4.3 SHAP-20 right / MI-20 wrong | 8 | 8 | 05_validity_s1.json |
| MATCH | Sec 4.3 MI-20 right / SHAP-20 wrong | 0 | 0 | 05_validity_s1.json |
| MATCH | Sec 4.3 programs behind the 8 snapshots | 5 | 5 | 05_validity_s1.json |
| MATCH | S1 McNemar p SHAP-20 vs MI-20 [R] | 0.0078 | 0.0078 | 05_validity_s1.json |
| MATCH | Table 4.10 LightGBM five seeds mean % | 46.78 | 46.78 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM five seeds SD | 0.3 | 0.3 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM five seeds min % | 46.3 | 46.3 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM five seeds max % | 47.21 | 47.21 | 05_validity_s5.json |
| MATCH | Sec 4.6.1 max SD of per-family recall over seeds | 1.2 | 1.2 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM 15 leaves train % | 72.56 | 72.56 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM 15 leaves test % | 47.11 | 47.11 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM 7 leaves train % | 57.94 | 57.94 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM 7 leaves test % | 44.76 | 44.76 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM 4 leaves train % | 50.92 | 50.92 | 05_validity_s5.json |
| MATCH | Table 4.10 LightGBM 4 leaves test % | 42.63 | 42.63 | 05_validity_s5.json |
| MATCH | Table 4.10 untuned stack 20 features % | 43.74 | 43.74 | 05_validity_s6.json |
| MATCH | Table 4.10 untuned stack 20 features SD | 2.19 | 2.19 | 05_validity_s6.json |
| MATCH | Table 4.10 untuned stack 52 features % | 42.95 | 42.95 | 05_validity_s6.json |
| MATCH | Table 4.10 untuned stack 52 features SD | 1.46 | 1.46 | 05_validity_s6.json |
| MATCH | Table 4.9 earliest programs | 997 | 997 | 05_validity_s7.json |
| MATCH | Table 4.9 earliest accuracy % | 47.14 | 47.14 | 05_validity_s7.json |
| MATCH | Table 4.9 earliest CI low | 44.06 | 44.06 | 05_validity_s7.json |
| MATCH | Table 4.9 earliest CI high | 50.25 | 50.25 | 05_validity_s7.json |
| MATCH | Table 4.9 vote programs | 997 | 997 | 05_validity_s7.json |
| MATCH | Table 4.9 vote accuracy % | 50.15 | 50.15 | 05_validity_s7.json |
| MATCH | Table 4.9 vote CI low | 47.05 | 47.05 | 05_validity_s7.json |
| MATCH | Table 4.9 vote CI high | 53.25 | 53.25 | 05_validity_s7.json |
| MATCH | Table 4.9 meanprob programs | 997 | 997 | 05_validity_s7.json |
| MATCH | Table 4.9 meanprob accuracy % | 52.46 | 52.46 | 05_validity_s7.json |
| MATCH | Table 4.9 meanprob CI low | 49.35 | 49.35 | 05_validity_s7.json |
| MATCH | Table 4.9 meanprob CI high | 55.54 | 55.54 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_all programs | 997 | 997 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_all accuracy % | 53.36 | 53.36 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_all CI low | 50.26 | 50.26 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_all CI high | 56.44 | 56.44 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_1to3 programs | 973 | 973 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_1to3 accuracy % | 49.23 | 49.23 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_1to3 CI low | 46.1 | 46.1 | 05_validity_s7.json |
| MATCH | Table 4.9 seq_1to3 CI high | 52.37 | 52.37 | 05_validity_s7.json |
| MATCH | S7 McNemar sequence vs earliest p | 0.0003 | 0.0003 | 05_validity_s7.json |
| MATCH | S7 discordant: sequence right | 175 | 175 | 05_validity_s7.json |
| MATCH | S7 discordant: earliest right | 113 | 113 | 05_validity_s7.json |
| MATCH | S7 McNemar sequence vs vote p | 0.05 | 0.05 | 05_validity_s7.json |
| MATCH | S7 programs with 10 snapshots | 902 | 902 | 05_validity_s7.json |
| MATCH | S7 10-snapshot programs, sequence % | 52.22 | 52.22 | 05_validity_s7.json |
| MATCH | S7 10-snapshot programs, earliest % | 46.45 | 46.45 | 05_validity_s7.json |
| MATCH | Table 4.2 seed 42 standard CV % | 58.17 | 58.17 | 05_validity_s8.json |
| MATCH | Table 4.2 seed 42 standard CV SD | 0.37 | 0.37 | 05_validity_s8.json |
| MATCH | Table 4.2 seed 42 grouped CV % | 46.38 | 46.38 | 05_validity_s8.json |
| MATCH | Table 4.2 seed 42 grouped CV SD | 2.4 | 2.4 | 05_validity_s8.json |
| MATCH | Table 4.2 seed 42 difference pp | 11.79 | 11.79 | 05_validity_s8.json |
| MATCH | Table 4.2 five seeds standard CV min % | 57.58 | 57.58 | 05_validity_s8.json |
| MATCH | Table 4.2 five seeds standard CV max % | 58.17 | 58.17 | 05_validity_s8.json |
| MATCH | Table 4.2 five seeds grouped CV min % | 45.17 | 45.17 | 05_validity_s8.json |
| MATCH | Table 4.2 five seeds grouped CV max % | 46.56 | 46.56 | 05_validity_s8.json |
| MATCH | Table 4.2 difference mean pp | 11.84 | 11.84 | 05_validity_s8.json |
| MATCH | Table 4.2 difference SD | 0.55 | 0.55 | 05_validity_s8.json |
| MATCH | Table 4.2 difference min | 11.21 | 11.21 | 05_validity_s8.json |
| MATCH | Table 4.2 difference max | 12.85 | 12.85 | 05_validity_s8.json |
| MATCH | Table 4.2 records after removing duplicates | 9523 | 9523 | 05_validity_s8.json |
| MATCH | Table 4.2 duplicates removed standard CV min [R] | 56.66 | 56.66 | 05_validity_s8.json |
| MATCH | Table 4.2 duplicates removed standard CV max [R] | 57.33 | 57.33 | 05_validity_s8.json |
| MATCH | Table 4.2 duplicates removed grouped CV min [R] | 46.44 | 46.44 | 05_validity_s8.json |
| MATCH | Table 4.2 duplicates removed grouped CV max [R] | 46.66 | 46.66 | 05_validity_s8.json |
| MATCH | Table 4.2 duplicates removed difference min [R] | 10.2 | 10.2 | 05_validity_s8.json |
| MATCH | Table 4.2 duplicates removed difference max [R] | 10.9 | 10.9 | 05_validity_s8.json |
| MATCH | Table 4.6 model size xgb_trees | 109 | 109 | 05_validity_s9.json |
| MATCH | Table 4.6 model size xgb_nodes | 527 | 527 | 05_validity_s9.json |
| MATCH | Table 4.6 model size mlp_params | 3521 | 3521 | 05_validity_s9.json |
| MATCH | Table 4.6 model size rf_trees | 300 | 300 | 05_validity_s9.json |
| MATCH | Table 4.6 model size rf_nodes | 8248 | 8248 | 05_validity_s9.json |
| MATCH | Table 4.13 eps=0 LogReg(target) recall % | 99.92 | 99.92 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 LogReg(target) SD | 0.09 | 0.09 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 XGB recall % | 99.85 | 99.85 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 XGB SD | 0.28 | 0.28 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 RF recall % | 99.99 | 99.99 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 RF SD | 0.02 | 0.02 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 Stack recall % | 99.95 | 99.95 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0 Stack SD | 0.06 | 0.06 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 LogReg(target) recall % | 99.73 | 99.73 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 LogReg(target) SD | 0.28 | 0.28 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 XGB recall % | 99.8 | 99.8 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 XGB SD | 0.27 | 0.27 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 RF recall % | 99.96 | 99.96 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 RF SD | 0.04 | 0.04 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 Stack recall % | 99.9 | 99.9 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 Stack SD | 0.11 | 0.11 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 LogReg(target) recall % | 88.07 | 88.07 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 LogReg(target) SD | 1.69 | 1.69 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 XGB recall % | 64.61 | 64.61 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 XGB SD | 31.04 | 31.04 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 RF recall % | 76.84 | 76.84 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 RF SD | 34.06 | 34.06 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 Stack recall % | 80.1 | 80.1 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 Stack SD | 16.34 | 16.34 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 LogReg(target) recall % | 12.99 | 12.99 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 LogReg(target) SD | 3.3 | 3.3 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 XGB recall % | 6.98 | 6.98 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 XGB SD | 1.17 | 1.17 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 RF recall % | 12.56 | 12.56 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 RF SD | 10.16 | 10.16 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 Stack recall % | 21.71 | 21.71 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 Stack SD | 5.02 | 5.02 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 LogReg(target) recall % | 3.48 | 3.48 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 LogReg(target) SD | 0.81 | 0.81 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 XGB recall % | 2.58 | 2.58 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 XGB SD | 0.87 | 0.87 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 RF recall % | 5.79 | 5.79 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 RF SD | 1.58 | 1.58 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 Stack recall % | 9.08 | 9.08 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 Stack SD | 3.34 | 3.34 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 LogReg(target) recall % | 1.28 | 1.28 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 LogReg(target) SD | 0.75 | 0.75 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 XGB recall % | 1.71 | 1.71 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 XGB SD | 1.12 | 1.12 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 RF recall % | 1.83 | 1.83 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 RF SD | 1.18 | 1.18 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 Stack recall % | 1.48 | 1.48 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 Stack SD | 0.85 | 0.85 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.1 features changed | 14.2 | 14.2 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.25 features changed | 17.2 | 17.2 | 06_adversarial.json |
| MATCH | Table 4.13 eps=0.5 features changed | 18.9 | 18.9 | 06_adversarial.json |
| MATCH | Table 4.13 eps=1.0 features changed | 18.9 | 18.9 | 06_adversarial.json |
| MATCH | Table 4.13 eps=2.0 features changed | 18.9 | 18.9 | 06_adversarial.json |
| MATCH | Sec 4.8 FGSM and PGD recall identical | True | True | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.1 largest FGSM-PGD difference | 1.3e-05 | 1.3e-05 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.1 median Linf after projection | 0.109 | 0.109 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.1 median L2 after projection | 0.37 | 0.37 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.1 values clipped % | 7.0 | 7.0 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.25 largest FGSM-PGD difference | 3.3e-07 | 3.3e-07 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.25 median Linf after projection | 0.371 | 0.371 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.25 median L2 after projection | 1.07 | 1.07 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.25 values clipped % | 7.4 | 7.4 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.5 largest FGSM-PGD difference | 4.8e-07 | 4.8e-07 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.5 median Linf after projection | 0.688 | 0.688 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.5 median L2 after projection | 2.18 | 2.18 | 06_adversarial.json |
| MATCH | Table 4.14 eps=0.5 values clipped % | 8.8 | 8.8 | 06_adversarial.json |
| MATCH | Table 4.14 eps=1.0 largest FGSM-PGD difference | 6.7e-07 | 6.7e-07 | 06_adversarial.json |
| MATCH | Table 4.14 eps=1.0 median Linf after projection | 1.292 | 1.292 | 06_adversarial.json |
| MATCH | Table 4.14 eps=1.0 median L2 after projection | 4.29 | 4.29 | 06_adversarial.json |
| MATCH | Table 4.14 eps=1.0 values clipped % | 12.7 | 12.7 | 06_adversarial.json |
| MATCH | Table 4.14 eps=2.0 largest FGSM-PGD difference | 8.6e-07 | 8.6e-07 | 06_adversarial.json |
| MATCH | Table 4.14 eps=2.0 median Linf after projection | 2.02 | 2.02 | 06_adversarial.json |
| MATCH | Table 4.14 eps=2.0 median L2 after projection | 7.91 | 7.91 | 06_adversarial.json |
| MATCH | Table 4.14 eps=2.0 values clipped % | 32.8 | 32.8 | 06_adversarial.json |
| MATCH | S3 largest FGSM-PGD difference overall | 6.1e-05 | 6.1e-05 | 06_adversarial.json |
| MATCH | Checkpoint ransomware test snapshots per fold | [1959, 1958, 1958, 1958, 1958] | [1959, 1958, 1958, 1958, 1958] | 06_adversarial.json |
| MATCH | Checkpoint integer features among the 20 per fold | [13, 13, 13, 12, 17] | [13, 13, 13, 12, 17] | 06_adversarial.json |
| MATCH | Sec 4.7 ONNX vs Python max difference (20 features) | 1.068e-06 | 1.068e-06 | 07_onnx_20.json |
| MATCH | Sec 4.7 ONNX label flips (20 features) | 0 | 0 | 07_onnx_20.json |
| MATCH | Checkpoint deployed SHAP-20 feature order | ['dlllist.avg_dlls_per_proc', 'svcscan.nservices', 'handles.avg_handles_per_proc', 'svcscan.process_services', 'svcscan.shared_process_services', 'handles.nevent', 'pslist.avg_threads', 'ldrmodules.not_in_load', 'handles.nmutant', 'handles.nthread', 'malfind.uniqueInjections', 'dlllist.ndlls', 'callbacks.ncallbacks', 'psxview.not_in_session_false_avg', 'handles.ndirectory', 'pslist.avg_handlers', 'ldrmodules.not_in_init', 'ldrmodules.not_in_load_avg', 'handles.nfile', 'psxview.not_in_ethread_pool_false_avg'] | ['dlllist.avg_dlls_per_proc', 'svcscan.nservices', 'handles.avg_handles_per_proc', 'svcscan.process_services', 'svcscan.shared_process_services', 'handles.nevent', 'pslist.avg_threads', 'ldrmodules.not_in_load', 'handles.nmutant', 'handles.nthread', 'malfind.uniqueInjections', 'dlllist.ndlls', 'callbacks.ncallbacks', 'psxview.not_in_session_false_avg', 'handles.ndirectory', 'pslist.avg_handlers', 'ldrmodules.not_in_init', 'ldrmodules.not_in_load_avg', 'handles.nfile', 'psxview.not_in_ethread_pool_false_avg'] | 07_onnx_20.json |
| MATCH | ONNX label flips (52 features) | 0 | 0 | 07_onnx_52.json |
