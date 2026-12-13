# Nested-validation sensitivity check: placement of SHAP feature selection (9 Dec 2026)

Supervisor requirement 6 (7 Dec 2026). Prompt: `claude/nested_sensitivity_prompt_2026-12-08.md`; Phase 1 approved on 9 Dec 2026 with four additions (word-for-word copy and 387-value check before B; the design sentence below; the self-check with the outer-selected features; the paired comparison of the tuned XGBoost as well).
All numbers below are taken from the outputs of the commands run in this session. No thesis chapter was edited. Nothing was pushed to GitHub.

## 1. Environment

| Item | This run | Reference run |
|---|---|---|
| Python | 3.13.18 (main, Oct 26 2026, 14:08:19) [Clang 23.1.3] | 3.13.18 (same build string) |
| Platform | Linux-6.18.44-fc-v1401-x86_64-with-glibc2.39 | Linux-6.18.44-fc-v726-x86_64-with-glibc2.39 |
| CPUs / `--n-jobs` | 2 / 2 | 2 / 2 |
| Pinned packages | all 14 equal to `requirements.txt` (`differs_from_requirements: {}`) | same |
| Repository | `hamdand/ThesisRepo`, HEAD `0d5cccfe4317f9e38ecd519532024412c051a3a0` | — |
| Dataset | 18,979,873 bytes; SHA-256 `624ecb6c9229cf62bd3b8f65d23a2b132760e6bada458aa46eee134a313840c4` | same |

Only the kernel build tag differs (`fc-v1401` vs `fc-v726`). `git status` after the run shows only the new untracked file `08_nested_sensitivity.py`; no existing file of the package was changed. The environment record of this run is `claude/00_environment_sensitivity_run.json`.

## 2. Control (Phase 1)

`02_binary_nested.py --variant base7 --n-jobs 2` (as `run_all.py` invokes it): 1 min 04 s wall time.
- All 387 leaf values of the JSON equal `reference_run/results/02_binary_base7.json` (0 differences), including the per-fold best parameters, the selected features and the MI-20 lists.
- Stacked ensemble TP/FN/FP/TN 9,786 / 5 / 2 / 29,296; tuned XGBoost (SHAP-20) 9,776 / 15 / 2 / 29,296 (Table 4.5).
- `compare.py`: the 125 rows of `02_binary_base7.json` are all MATCH (0 DIFF, 0 ERROR). The other 571 rows are MISSING because those files were not produced (01; 02 dedup, e1fold, e1main, gc01, gc025, gdup, gk200; 03; 04 bound, checks, confound, ladder, metrics, per_snapshot, sequence, tuned_stack; 05 e1–e4, s1, s5–s9; 06; 07_onnx_20, 07_onnx_52).

## 3. Design

**Protocol A (current, thesis §3.6.1).** Per outer program-grouped fold: SHAP top 20 once on the whole outer training fold → RandomizedSearchCV (10 candidates, inner StratifiedGroupKFold(3, shuffle, seed 1), balanced accuracy) on those 20 → cross_val_predict OOF probabilities on the same inner split and features → StandardScaler + MLP (64, 32) on [scaled 20 features, OOF probability] → final XGBoost refitted on the outer training fold; outer test fold scored once.

**Protocol B (sensitivity variant).** Same outer folds, seeds, candidates and final models. In each inner split, the SHAP base model (XGBoost 120 trees, depth 4) is fitted on the inner training part only, TreeSHAP is computed on 2,000 rows of that part drawn with RandomState(0), and that part's own top 20 is used (i) to train and score every candidate (B-tuning; mean over the three splits with `np.average(..., axis=1)`, best = lowest `rankdata(-mean, 'min')`, first index) and (ii) to produce the OOF probability of the chosen candidate (B-OOF). The final model is unchanged in structure: outer-fold SHAP top 20, XGBoost with B's chosen parameters refitted on the outer training fold, scaler on the outer training fold, meta-learner on [scaled outer-selected 20 features, B-OOF probability].

B-OOF equals the out-of-fold prediction of a "SHAP selection → XGBoost" pipeline refitted in each inner split; in folds where B chooses A's candidate, the tuned-XGBoost test predictions are identical by construction.

**Implementation.** `08_nested_sensitivity.py` (new script; SHA-256 `c0622176032c916566c2f0a04160bf8a56a6b8f69ceb4ab498f18304a60bc147`). `02_binary_nested.py` runs all its code at module level, so it was not imported: `run_fold()` (38 lines) and `aggregate()` (32 lines) are copied word for word (checked by string comparison with the file at HEAD 0d5cccf), with the module-level globals set as `02_binary_nested.py` sets them for `--variant base7`. Data loading is imported from `thesis/common.py`. Protocol B's pooled metrics are computed with the same copied `aggregate()`; the paired McNemar test uses `statsmodels ... mcnemar(..., exact=True)` as `05_validity.py` (S1).

## 4. Checks inside the script (all passed)

1. **Protocol A reproduction (gate before B).** The copied `run_fold`/`aggregate` produced a JSON whose 387 leaf values equal `reference_run/results/02_binary_base7.json`: `A reproduction: values compared 387 differences 0`.
2. **Identity checks, every fold.** Outer SHAP top 20 equal to A's `sel`; A's best parameters equal; A's XGBoost and stacked test probabilities recomputed equal to the copied run; `ParameterSampler(sp, 10, random_state=fold)` candidates identical to `srch.cv_results_['params']`; inner splits on the 52 features identical to those on the 20 features; explicit refit `XGBClassifier(**best_params, …)` gives the same test probabilities as `srch.best_estimator_`.
3. **Self-check (manual loops with the outer-selected 20 features).**

| Fold | mean inner scores equal `cv_results_['mean_test_score']` (max abs diff) | manual best index / `best_index_` | OOF equal to `cross_val_predict` (max abs diff) |
|---|---|---|---|
| 0 | True (0.0) | 3 / 3 | True (0.0) |
| 1 | True (0.0) | 5 / 5 | True (0.0) |
| 2 | True (0.0) | 2 / 2 | True (0.0) |
| 3 | True (0.0) | 0 / 0 | True (0.0) |
| 4 | True (0.0) | 0 / 0 | True (0.0) |

## 5. Pooled results over the five outer folds

Denominators as Table 4.5: 9,791 ransomware snapshots from 997 programs, 29,298 benign records (39,089 records). Accuracy CI: program-level (cluster) bootstrap, 2,000 draws; recall CI: program-level bootstrap, 2,000 draws; FPR CI: Wilson — all as computed by `aggregate()`.

| Model | Protocol | TP | FN | FP | TN | Accuracy % (95% CI) | Balanced acc. % | Recall % (95% CI) | FPR % | Programs fully detected |
|---|---|---|---|---|---|---|---|---|---|---|
| Stacked ensemble | A | 9,786 | 5 | 2 | 29,296 | 99.982 (99.964–99.997) | 99.971 | 99.949 (99.88–100.00) | 0.0068 | 994 / 997 |
| Stacked ensemble | B | 9,786 | 5 | 2 | 29,296 | 99.982 (99.964–99.997) | 99.971 | 99.949 (99.88–100.00) | 0.0068 | 994 / 997 |
| Tuned XGBoost (SHAP-20) | A | 9,776 | 15 | 2 | 29,296 | 99.957 (99.909–99.992) | 99.920 | 99.847 (99.65–99.99) | 0.0068 | 993 / 997 |
| Tuned XGBoost (SHAP-20) | B | 9,776 | 15 | 2 | 29,296 | 99.957 (99.909–99.992) | 99.920 | 99.847 (99.65–99.99) | 0.0068 | 993 / 997 |

FPR Wilson 95% CI: 0.0019–0.0249 for all four rows.

AUC (pooled, from `aggregate()`): stacked ensemble A 0.9998616, B 0.9998717; tuned XGBoost A 0.9999944, B 0.9999938.

## 6. Per outer fold: tuning

Each outer training fold has 31,271 records (fold 4: 31,272); inner splits ≈ 20,847 / 10,424.

| Fold | A: chosen candidate (n_estimators, max_depth, learning_rate, subsample, colsample_bytree) | A: mean inner bal. acc. | B: chosen candidate | B: mean inner bal. acc. | Same candidate |
|---|---|---|---|---|---|
| 0 | #3: 109, 3, 0.2557, 0.8945, 0.8178 | 0.999894 | #0: 295, 6, 0.2231, 0.9542, 0.8646 | 0.999894 | No |
| 1 | #5: 122, 4, 0.2467, 0.8554, 0.9148 | 0.999511 | #2: 201, 5, 0.1755, 0.9056, 0.8190 | 0.996766 | No |
| 2 | #2: 216, 3, 0.1020, 0.8587, 0.7899 | 0.999894 | #2: 216, 3, 0.1020, 0.8587, 0.7899 | 0.999894 | Yes |
| 3 | #0: 100, 3, 0.2212, 0.8708, 0.8652 | 0.999830 | #5: 271, 6, 0.1884, 0.8634, 0.7919 | 0.999894 | No |
| 4 | #0: 204, 4, 0.1778, 0.9144, 0.9901 | 0.999936 | #2: 144, 5, 0.1474, 0.7593, 0.7759 | 0.999553 | No |

Ties: in fold 0 the highest mean inner score (0.9998935036) is shared by candidates 3 and 5 under A (candidate 9: 0.9998934791) and by candidates 0, 2, 5 and 7 under B; the first-best rule picks 3 and 0. All ten mean inner scores per fold and per protocol, and the per-split scores of B, are in the JSON (`folds[i].A.mean_inner_scores`, `folds[i].B.mean_inner_scores`, `folds[i].B.split_scores`).

OOF probabilities A vs B (outer training fold):

| Fold | max |A − B| | mean |A − B| | records whose OOF label (0.5) changes |
|---|---|---|---|
| 0 | 0.1329 | 0.00010 | 0 |
| 1 | 0.9130 | 0.00133 | 53 |
| 2 | 0.1895 | 0.00005 | 0 |
| 3 | 0.1048 | 0.00006 | 1 |
| 4 | 0.7833 | 0.00019 | 6 |

## 7. Feature stability

Shared features (of 20) between the outer-fold top 20 and the top 20 of each inner training part:

| Fold | Inner split 1 | Inner split 2 | Inner split 3 |
|---|---|---|---|
| 0 | 19 | 14 | 17 |
| 1 | 14 | 12 | 17 |
| 2 | 15 | 18 | 15 |
| 3 | 18 | 13 | 17 |
| 4 | 15 | 14 | 14 |

Range 12–19 (mean 15.5 over the 15 inner splits). The feature lists are in the JSON (`folds[i].outer_top20`, `folds[i].inner_top20`).

## 8. Paired comparison A vs B (same 39,089 records, threshold 0.5)

| Model | Only A right | Only B right | Both right | Both wrong | Exact McNemar p (record level) | Records with identical probability | Max |pA − pB| |
|---|---|---|---|---|---|---|---|
| Stacked ensemble | 0 | 0 | 39,082 | 7 | 1.0 | 24 | 0.2106 |
| Tuned XGBoost | 0 | 0 | 39,072 | 17 | 1.0 | 7,850 | 0.2440 |

There are no discordant records, so no programs are listed for "only A right" or "only B right"; the misclassified records are the same under A and B for both models. With zero discordant pairs, statsmodels' exact test returns p = 1.0. Caveat as in the thesis: records are clustered within programs, so the record-level McNemar test treats correlated snapshots as independent. The 7,850 identical XGBoost probabilities include the 7,818 test records of fold 2, where both protocols chose the same candidate.

## 9. Run times (2 CPUs, `--n-jobs 2`)

| Part | Seconds |
|---|---|
| Data loading | 5.7 |
| Protocol A, copied `run_fold` (5 folds, all 7 models) | 52.6 |
| Protocol A, `aggregate` | 3.8 |
| Outer SHAP top 20 (5 folds, inside the B loop) | 1.1 |
| A search + OOF + stack recomputed (5 folds, to obtain `cv_results_` and A's OOF) | 36.8 |
| Self-check (manual loops with outer features, 5 folds) | 21.2 |
| B: inner SHAP rankings (15) | 2.1 |
| B: tuning (5 × 10 candidates × 3 splits) | 19.4 |
| B: OOF (15 fits) | 2.0 |
| B: final XGBoost + scaler + meta-learner (5 folds) | 6.0 |
| B: `aggregate` | 1.1 |
| Whole script (wall) | 166 (2 min 46 s) |

## 10. Deviations and notes

- `02_binary_nested.py` was not imported (module-level code); its two functions were copied word for word, as approved.
- To obtain `cv_results_`, `best_score_` and A's OOF probabilities, A's search, OOF and stack were computed a second time inside the B loop; they were asserted equal to the copied run's outputs.
- The new script was run from the repository folder (it imports `thesis/common.py`); it is an untracked file there and was not committed or pushed.
- Platform kernel build tag differs from the reference run (§1).

## 11. Summary of the facts

With the SHAP top-20 selection refitted inside every inner training part (protocol B), the randomised search chose a different XGBoost candidate than the current protocol (A) in four of the five outer program-grouped folds (folds 0, 1, 3, 4), with mean inner balanced accuracies of the chosen candidates between 0.996766 and 0.999894 under B and between 0.999511 and 0.999936 under A. The inner-training top-20 lists shared 12 to 19 features with the outer-fold top 20. The out-of-fold probabilities changed (largest absolute differences 0.10 to 0.91 per fold; 0 to 53 label changes per fold), and the test probabilities of both models changed by at most 0.2106 (stacked ensemble) and 0.2440 (tuned XGBoost). At the 0.5 threshold, the pooled results are identical under A and B for both models: stacked ensemble TP/FN/FP 9,786 / 5 / 2, accuracy 99.982% (program-level bootstrap 95% CI 99.964–99.997), recall 99.949% (99.88–100.00); tuned XGBoost 9,776 / 15 / 2, accuracy 99.957% (99.909–99.992), recall 99.847% (99.65–99.99); FPR 0.0068% for both. No record is classified correctly by one protocol and not by the other (exact McNemar p = 1.0 for both models).

## Files

- `claude/08_nested_sensitivity.py` — the script
- `claude/08_nested_sensitivity_results.json` — its output (`results/08_nested_sensitivity.json`)
- `claude/00_environment_sensitivity_run.json` — environment record of this run
- `claude/nested_sensitivity_report_2026-12-09.md` — this report
