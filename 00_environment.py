"""00 - Record the software and hardware environment of the run (results/00_environment.json).

Usage:  python 00_environment.py [--data CSV] [--out results]
"""
import argparse, json, os, platform, subprocess, sys
from importlib import metadata

ap = argparse.ArgumentParser()
ap.add_argument('--data', default=None)
ap.add_argument('--out', default='results')
a = ap.parse_args()
PKGS = ['numpy', 'pandas', 'scipy', 'scikit-learn', 'xgboost', 'lightgbm', 'catboost', 'shap', 'statsmodels',
        'adversarial-robustness-toolbox', 'onnx', 'onnxruntime', 'skl2onnx', 'onnxmltools']
env = {'python': sys.version, 'executable': sys.executable, 'platform': platform.platform(), 'machine': platform.machine(),
       'processor': platform.processor(), 'cpu_count': os.cpu_count(), 'packages': {}}
for p in PKGS:
    try: env['packages'][p] = metadata.version(p)
    except metadata.PackageNotFoundError: env['packages'][p] = None
try:
    env['pip_freeze'] = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], capture_output=True, text=True, timeout=120).stdout.splitlines()
except Exception as e:
    env['pip_freeze'] = f'not available: {e}'
req = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'requirements.txt')
if os.path.exists(req):
    pinned = dict(l.split('#')[0].strip().split('==') for l in open(req) if '==' in l and not l.startswith('#'))
    env['differs_from_requirements'] = {k: dict(pinned=v, installed=env['packages'].get(k)) for k, v in pinned.items() if env['packages'].get(k) != v}
if a.data:
    from thesis.common import sha256
    env['dataset'] = {'path': os.path.abspath(a.data), 'bytes': os.path.getsize(a.data), 'sha256': sha256(a.data)}
os.makedirs(a.out, exist_ok=True)
json.dump(env, open(os.path.join(a.out, '00_environment.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in env.items() if k != 'pip_freeze'}, indent=1))
