# Early Ransomware Detection via XAI-Guided Memory Feature Selection and Hybrid ML — experiment code

Code for the experiments of the MSc thesis (Al-Ahliyya Amman University). The scripts reproduce the
results of Chapter 4 from the CIC-MalMem-2022 dataset: binary detection of ransomware versus benign
memory snapshots with nested program-grouped cross-validation, detection of held-out ransomware
families (LOFO), discrimination of the five ransomware families, the dataset validity analyses
(E1–E4, S1–S9), feature-space adversarial robustness, and the ONNX export used for the C# latency
benchmark. Scope: ransomware versus benign only (the Spyware and Trojan records of the dataset are not used).

## Dataset (not included)

The dataset is **not** part of this repository. Download it from the official page of the Canadian
Institute for Cybersecurity, University of New Brunswick:

<https://www.unb.ca/cic/datasets/malmem-2022.html>

The thesis used the file `Obfuscated-MalMem2022.csv` (the page gives no version number). The file used is
identified by:

| Property | Value |
|---|---|
| Size | 18,979,873 bytes |
| SHA-256 | `624ecb6c9229cf62bd3b8f65d23a2b132760e6bada458aa46eee134a313840c4` |

`00_environment.py --data …` and `01_data_prep.py` print the SHA-256 of the file you use, and
`compare.py` checks it.

## Installation

Python 3.13, then

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Linux/macOS)
pip install -r requirements.txt
```

`requirements.txt` pins exact versions. Versions marked `[Ch3]` are those recorded in Chapter 3 of the
thesis (the environment of the analyses after the supervisor's review; CatBoost, skl2onnx and onnx from the
original experiments). `onnxmltools` and the Python `onnxruntime` were not recorded in Chapter 3; the current
releases (1.16.0 and 1.32.0, 22 November 2026) are pinned instead. Python itself cannot be pinned in
`requirements.txt`; Chapter 3 records Python 3.13.

The C# programs need the .NET 10 SDK; the projects reference `Microsoft.ML.OnnxRuntime` 1.31.1.

## Folder layout

```
README.md
requirements.txt
run_all.py                 runs every step in order, records run times, then runs compare.py
00_environment.py          records Python, packages, CPU and dataset hash   -> results/00_environment.json
01_data_prep.py            class definition, groups, dataset checks          -> results/01_data_prep.json
02_binary_nested.py        nested program-grouped CV, binary task            -> results/02_binary_<variant>.json
03_lofo.py                 leave-one-family-out                              -> results/03_lofo.json
04_family.py               family discrimination                             -> results/04_family_<part>.json
05_validity.py             validity analyses E1–E4 and S1–S9                 -> results/05_validity_<part>.json
06_adversarial.py          FGSM / PGD feature-space attacks                  -> results/06_adversarial.json
07_onnx_export.py          ONNX export + benchmark samples                   -> results/07_onnx_<20|52>.json, results/onnx/
compare.py                 compares results/*.json with Chapter 4            -> results/compare_report.md / .json
reference_run/             JSON results, run times, environment and compare report of the Linux test run
windows_run/               JSON results, run times and environment of the Windows 11 runs (results_nj2/, results_nj4/)
                           and the compare.py reports of 25 Nov 2026 (compare_2026-11-25/)
08_nested_sensitivity.py   sensitivity check of the nested validation (Appendix B) -> results/08_nested_sensitivity.json
sensitivity_run/           output, environment record and report of that check (Linux, 9 Dec 2026)
thesis/common.py           shared loader, groups, folds, single-feature rule
csharp/LatencyBenchmark/   Program.cs (Table 4.11) + .csproj
csharp/LatencyCompare/     ProgramCompare.cs (Table 4.12) + .csproj
csharp/analyze_latency.py  summary and paired tests of the C# output        -> results/08_latency.json
```

Every Python script takes the dataset path with `--data` and writes to `--out` (default `results`).
Intermediate per-fold files go to `results/work/`; the scripts that save per-fold results skip folds that
are already finished, so an interrupted run can be resumed. `--n-jobs` sets the number of threads
(default 2; the seeds do not depend on it).

## Run order

Run from the repository folder (the scripts import `thesis/common.py`). Either everything at once:

```
python run_all.py --data path\to\Obfuscated-MalMem2022.csv --n-jobs 4
```

or step by step, in this order (05 parts `e2`, `s1` and `s9` need the predictions of `02 … --variant base7`):

| # | Command | Thesis results | Run time* |
|---|---|---|---|
| 1 | `python 00_environment.py --data CSV` | environment record | 2 s |
| 2 | `python 01_data_prep.py --data CSV` | Table 4.1; Sections 4.9.1–4.9.2, 4.9.5; S4; label checks of Table 4.10 | 6 s |
| 3 | `python 02_binary_nested.py --data CSV --variant base7` | Tables 4.4, 4.5; Section 4.3 (SHAP-20 vs all 52 vs MI-20); S2 | 1 min 37 s |
| 4 | `… --variant dedup` | Section 4.9.5 (duplicates removed) | 1 min 32 s |
| 5 | `… --variant e1main` | Table 4.16, column 3 (E1) | 1 min 39 s |
| 6 | `… --variant e1fold` | Table 4.16, column 4 (E1) | 1 min 40 s |
| 7 | `… --variant gdup` | Table 4.18, row 2 (E2) | 1 min 33 s |
| 8 | `… --variant gc01` | Table 4.18, row 3 (E2) | 1 min 12 s |
| 9 | `… --variant gc025` | Table 4.18, row 4 (E2) | 1 min 11 s |
| 10 | `… --variant gk200` | Table 4.18, row 5 (E2) | 1 min 08 s |
| 11 | `python 03_lofo.py --data CSV` | Table 4.7; Section 4.5; S4 (earliest available snapshot) | 37 s |
| 12 | `python 04_family.py --data CSV --part ladder` | Figure 4.3; Section 4.6.1 | 3 min 28 s |
| 13 | `… --part metrics` | Table 4.8, Figure 4.4 | 49 s |
| 14 | `… --part sequence` | Section 4.6.3 | 1 min 19 s |
| 15 | `… --part bound` | Table 4.10 (learning curve, shuffled labels, 1-NN, Cover–Hart) | 1 min 34 s |
| 16 | `… --part tuned_stack` | Section 4.6.2 (early window, tuned stack) | 6 min 44 s |
| 17 | `… --part per_snapshot` | Section 4.6.2 (per snapshot index) [R] | 28 s |
| 18 | `… --part checks` | Table 4.10 (label checks, separability [R]) | 1 s |
| 19 | `… --part confound` | Table 4.19 | 1 min 36 s |
| 20 | `python 05_validity.py --data CSV --part e3` | Table 4.15; E3 | 7 s |
| 21 | `… --part e1` | Table 4.17; E1 substitutes | 30 s |
| 22 | `… --part e2` | Section 4.9.4; E2 (after 02 base7) | 10 s |
| 23 | `… --part e4` | Table 4.3; E4 | 3 min 02 s |
| 24 | `… --part s1` | Table 4.6 (McNemar, bootstrap, Brier, ECE); S1 (after 02 base7) | 12 s |
| 25 | `… --part s5` | Table 4.10 (five seeds, regularisation); S5 | 4 min 01 s |
| 26 | `… --part s6` | Table 4.10 (untuned stack 20 vs 52); S6 | 3 min 03 s |
| 27 | `… --part s7` | Table 4.9; S7 | 1 min 08 s |
| 28 | `… --part s8` | Table 4.2; S8 | 1 min 43 s |
| 29 | `… --part s9` | Table 4.6 (model size); S9 (after 02 base7) | 21 s |
| 30 | `python 06_adversarial.py --data CSV` | Tables 4.13, 4.14; S3 | 1 min 02 s |
| 31 | `python 07_onnx_export.py --data CSV --features 20` | Section 4.7 (ONNX check); input of Table 4.11 | 15 s |
| 32 | `python 07_onnx_export.py --data CSV --features 52` | input of Table 4.12 | 17 s |

\* Measured in the test run described below (Linux, **2 CPU cores**, `--n-jobs 2`). With more cores the run
is shorter; the longest steps are the tuned family stack, the five-seed checks and the model ladder. Total: about 44 minutes.

Then compare:

```
python compare.py --results results            # all values
python compare.py --results results --only DIFF
```

Each value is rounded to the precision printed in the thesis and compared with the reported value. Items
marked `[R]` belong to analyses whose original code was not saved and that were re-written for this package
(see below); a difference there can come from the reconstruction rather than from the environment.

## C# latency benchmark (Tables 4.11 and 4.12)

1. `python 07_onnx_export.py --data … --features 20` and `--features 52` write to `results/onnx/`:
   `stacked_pipeline_ransomware_v2.onnx`, `benchmark_samples.csv`, `stacked_pipeline_ransomware_52.onnx`,
   `benchmark_samples_52.csv` (256 real records with the expected Python probabilities).
2. Table 4.11: copy the 20-feature `.onnx` and `benchmark_samples.csv` next to `csharp/LatencyBenchmark`
   (the program reads them from the working folder) and run
   `dotnet run -c Release > latency_benchmark.txt`.
3. Table 4.12: `cd csharp/LatencyCompare` and `dotnet run -c Release -- ..\..\results\onnx > latency_compare.txt`.
4. `python csharp/analyze_latency.py --benchmark latency_benchmark.txt --compare latency_compare.txt`
   prints the statistics and the paired t-test and Wilcoxon test on block means.

Both programs first check the C# outputs against the Python probabilities (must print `OK`). Latency
depends on the machine (thesis: Intel Core i7-13620H, 16 GB, Windows, laptop on charger, other
applications closed, Release build), so `compare.py` does not compare latency values.
Changes made for the repository: `ProgramCompare.cs` read the models from a fixed local folder; the folder
is now the first command-line argument. The `.csproj` files were written for this package from the settings
recorded in Chapter 3 (.NET 10, ONNX Runtime 1.31.1).

## Seeds and protocol (as in Chapter 3)

- Outer folds: `StratifiedGroupKFold(5, shuffle=True, random_state=42)`; inner folds `(3, shuffle=True, random_state=1)`.
- Groups: one group per ransomware program (`Category` without the `-n.raw` suffix); every benign record is its own group.
- SHAP-20: XGBoost 120 trees, depth 4 (family task: depth 5, 1,500 rows), on 2,000 training rows drawn with seed 0.
- Tuning: `RandomizedSearchCV`, 10 iterations, `random_state` = outer-fold index.
- MLP meta-learner (64, 32), `max_iter=500`, seed 0; random forest seed 0; bootstrap seed 0 (2,000 resamples; 5,000 for S1).
- LOFO: benign records shuffled with seed 0; the same 20% (5,859 records) are the benign test set in every split.
- Benchmark rows for C#: 128 ransomware + 128 benign drawn with seed 7.

## Reproduction notes

These points are known from the test run of this package and from the thesis records:

1. **Test run of this package (reference platform).** Reproduction of the thesis values is on **Linux with the
   pinned environment of `requirements.txt` and Python 3.13**. All scripts were run end to end there (2 CPU cores,
   `--n-jobs 2`); `reference_run/` holds the results. Result of `compare.py`: all 696 values equal the thesis
   values (point 9). Before the thesis update of point 9 the count was 687 / 696, and before the two rounding
   corrections of point 7 it was 685 / 696.
2. **Tuned family stack (Section 4.6.2).** The code is that of the notebook `Phase_EarlyWindow_Tuned_Stack.ipynb`
   (section 4). In the test environment 6 of the 10 fold accuracies equal those of the original run; folds 0, 1 and 4
   of the full-timeline setting and fold 4 of the early window differ (means 43.26% and 43.36% against
   43.53% and 43.33% in the original run; the thesis now reports the values of this package, point 9). The environment of the original run (in particular its XGBoost version) was not
   recorded, so the cause has not been established.
3. **Reconstructed analyses `[R]`.** The original code of the following analyses was not saved; the package
   contains re-written versions: accuracy per snapshot index (Section 4.6.2), standardised separability
   (Table 4.10), false-positive rate among isolated benign records (Section 4.9.4), bootstrap intervals of the
   Brier differences and the McNemar test SHAP-20 vs MI-20 (S1), and the leakage gap after removing duplicates
   (Table 4.2, third row; the three seeds were not recorded, seeds 42, 1 and 7 are used). In the test run all of
   them reproduce the thesis values except the separability of the families (0.274 against 0.266; the
   ransomware-versus-benign value 1.575 is reproduced), so the exact definition used for the families is not known. The thesis now reports 0.274 and defines the
   measure as computed here (Chapter 3, Section 3.6.3; point 9).
4. **Exact-duplicate benign grouping (`02 … --variant gdup`).** The original run labelled the groups with
   Python's `hash()`, whose values change between Python sessions; the package uses a SHA-1 key. The groups are
   the same, but the shuffled fold assignment can differ from the original run. The thesis now reports the
   stacked-ensemble accuracy of this grouping as obtained here (99.992%; point 9).
5. **Indicative Python timings** in `05_validity_s9.json` are not the C#/ONNX benchmark and are not compared.
6. **C# programs.** They are the programs used for the thesis measurements, with the change described above.
   They were not compiled in the Linux test environment (no .NET SDK there). On Windows 11 (10.0.26300; .NET SDK
   11.0.100, runtime 10.0.15; ONNX Runtime 1.31.1) both built in Release without warnings and both correctness
   checks printed `OK` (maximum difference 0.0, no changed label, for the 20- and the 52-feature model).
7. **Rounding (corrected).** Two values were rounded incorrectly in an earlier version of Chapter 4: the largest
   standard deviation of a family's recall over five seeds is 1.2455 (now printed as 1.2, previously 1.3), and the
   share of clipped values at ε = 2 is 32.8465% (now 32.8%, previously 32.9%). Chapter 4 and the expected values in
   `compare.py` have been corrected.
8. **Other platforms (Windows).** The full pipeline was also run on Windows 11 (Intel Core i7-13620H, 16 logical
   processors, 16 GB; Python 3.13.17 with the pinned packages). Windows gives small differences: with `--n-jobs 2`,
   627 of 696 values equal the thesis values (617 with `--n-jobs 4`). The differences
   are caused by hyperparameter selection: the randomised search of the tuned binary XGBoost chooses
   different hyperparameters in three of the five outer folds (fold indices 0, 1 and 3, with both 2 and 4 threads),
   which changes the values that depend on that model (stacked ensemble, XGBoost, model size, Brier scores,
   adversarial recall), and the tuned family stack chooses differently in some folds. The number of threads
   (`--n-jobs`) also changes individual values on Windows. The conclusions of the thesis are unchanged on Windows:
   the binary results of the stacked ensemble and the random forest in Table 4.5 (identical with `--n-jobs 2`), LOFO detection at snapshot 1 (952 / 952)
   and at the earliest available snapshot (996 / 997) with no benign false positive, family accuracy (46.76%,
   sequence 51.45%), the single-feature and validity results and the calibration conclusion are the same.
9. **Thesis values updated to the reference run (23 Nov 2026).** The nine values that the reference run did not
   reproduce exactly (points 2–4) are now reported in the thesis as obtained in `reference_run/`: tuned family
   stack, all snapshots 43.26% ± 2.69 (folds 0.4686, 0.4397, 0.3858, 0.4287, 0.4404) and early window 43.36% ± 3.56
   (fold 4: 0.4293); stacked ensemble with exact benign duplicates grouped 99.992%; family separability 0.274.
   No conclusion of the thesis changes (the early window still gives no gain larger than the fold SD).
   The expected values in `compare.py` were updated accordingly, and `reference_run/results/compare_report.md`
   now reads 696 / 0.

## Additional evidence (Appendix B)

- `windows_run/results_nj2/` and `windows_run/results_nj4/`: the result JSON files, `run_times.json` and
  `00_environment.json` of the Windows 11 runs of point 8 (`--n-jobs 2` and `--n-jobs 4`), copied unchanged
  (CRLF line endings as written on Windows). Per-fold files (`work/`), ONNX models and CSV samples are not included.
- `windows_run/compare_2026-11-25/`: reports of the updated `compare.py` (SHA-256
  `d6c267e3bf6839df3d019536f29e06ea973c6daffbe34ade3d4253e6e868712d`) on copies of the result folders, generated
  25 Nov 2026: `compare_report_ref.md` (reference run, MATCH 696), `compare_report_nj2.md` (MATCH 627, DIFF 69) and
  `compare_report_nj4.md` (MATCH 617, DIFF 79); 0 MISSING and 0 ERROR in each.
- `08_nested_sensitivity.py` and `sensitivity_run/`: sensitivity check of the placement of SHAP feature selection in
  the nested validation (Protocol A = `02_binary_nested.py --variant base7` as control; Protocol B = SHAP selection
  inside each inner split). Run on Linux (Python 3.13.18, 2 CPUs, `--n-jobs 2`) on HEAD `0d5cccf`, 9 Dec 2026.
  The script sits in the root because it imports `thesis.common` and reads `reference_run/results/02_binary_base7.json`.
  `sensitivity_run/08_nested_sensitivity_results.json` is the file the script writes as `results/08_nested_sensitivity.json`.
