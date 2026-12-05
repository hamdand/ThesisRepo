"""Run every experiment script in the order of the README and record the run time of each step.

Usage:  python run_all.py --data path/to/Obfuscated-MalMem2022.csv [--out results] [--n-jobs 4] [--skip 04_family:ladder ...]
Steps already finished are skipped by the scripts themselves where they save per-fold results
(02, 03, 06, tuned stack of 04), so the run can be resumed after an interruption.
Run times are written to <out>/run_times.json; finally compare.py is run.
"""
import argparse, json, os, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', default='2')
ap.add_argument('--skip', nargs='*', default=[])
a = ap.parse_args()
P = [sys.executable]
STEPS = [('00_environment', ['00_environment.py']),
         ('01_data_prep', ['01_data_prep.py'])]
STEPS += [(f'02_binary:{v}', ['02_binary_nested.py', '--variant', v, '--n-jobs', a.n_jobs]) for v in ['base7', 'dedup', 'e1main', 'e1fold', 'gdup', 'gc01', 'gc025', 'gk200']]
STEPS += [('03_lofo', ['03_lofo.py', '--n-jobs', a.n_jobs])]
STEPS += [(f'04_family:{p}', ['04_family.py', '--part', p, '--n-jobs', a.n_jobs]) for p in ['ladder', 'metrics', 'sequence', 'bound', 'tuned_stack', 'per_snapshot', 'checks', 'confound']]
STEPS += [(f'05_validity:{p}', ['05_validity.py', '--part', p, '--n-jobs', a.n_jobs]) for p in ['e3', 'e1', 'e2', 'e4', 's1', 's5', 's6', 's7', 's8', 's9']]
STEPS += [('06_adversarial', ['06_adversarial.py', '--n-jobs', a.n_jobs]),
          ('07_onnx:20', ['07_onnx_export.py', '--features', '20']), ('07_onnx:52', ['07_onnx_export.py', '--features', '52'])]
here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(a.out, exist_ok=True)
tf = os.path.join(a.out, 'run_times.json'); times = json.load(open(tf)) if os.path.exists(tf) else {}
for name, cmd in STEPS:
    if name in a.skip: print('skip', name); continue
    print(f'=== {name}', flush=True); t0 = time.time()
    r = subprocess.run(P + [os.path.join(here, cmd[0]), '--data', a.data, '--out', a.out] + cmd[1:], cwd=here)
    times[name] = dict(seconds=round(time.time() - t0), returncode=r.returncode)
    json.dump(times, open(tf, 'w'), indent=1)
    if r.returncode != 0: print(f'!!! {name} failed (return code {r.returncode}); continuing', flush=True)
subprocess.run(P + [os.path.join(here, 'compare.py'), '--results', a.out], cwd=here)
