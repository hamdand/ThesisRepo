"""Shared data loading for all experiment scripts.

The definitions below are identical to those used for the thesis (common.py / fold.py of the
original experiments): ransomware records versus benign records, the three constant features
removed, one group per ransomware program and one group per benign record, and the outer
program-grouped folds (StratifiedGroupKFold, 5 folds, shuffled, seed 42).
"""
import json, os, re, hashlib, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from sklearn.model_selection import StratifiedGroupKFold

CONST = ['pslist.nprocs64bit', 'handles.nport', 'svcscan.interactive_process_services']
FAMS_ORDER = ['Ako', 'Conti', 'Maze', 'Pysa', 'Shade']


class Data:
    """Binary data (ransomware + benign) and family data (ransomware only)."""

    def __init__(self, path):
        df = pd.read_csv(path)
        df.columns = [c.strip() for c in df.columns]
        df['Class'] = df['Class'].str.strip()
        self.path = path
        self.df = df
        self.F = [c for c in df.columns if c not in ('Category', 'Class') + tuple(CONST)]
        d = df[(df.Class == 'Benign') | df.Category.str.startswith('Ransomware')].reset_index(drop=True)
        self.d = d
        self.y = (d.Class == 'Malware').astype(int).values
        self.X = d[self.F].values.astype(float)
        self.G = np.array([f'b_{i}' if c == 'Benign' else re.sub(r'-\d+\.raw$', '', c) for i, c in enumerate(d.Category)])
        self.SNAP = np.array([int(m.group(1)) if (m := re.search(r'-(\d+)\.raw$', c)) else 0 for c in d.Category])
        self.FAM = np.array([c.split('-')[1] if c != 'Benign' else 'Benign' for c in d.Category])
        self.OUTER = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(self.X, self.y, self.G))
        # family task (ransomware snapshots only), as fam_common.py
        r = self.y == 1
        self.rw = d[r].reset_index(drop=True)
        self.Xf = self.rw[self.F].values.astype(float)
        self.yf, self.FAMS = pd.factorize(self.FAM[r])
        self.Gf = self.G[r]
        self.Sf = self.SNAP[r]


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def best_rule(x, yy):
    """Best single-threshold rule on one feature (accuracy, operator, threshold)."""
    N = len(yy); P = yy.sum(); Nn = N - P
    o = np.argsort(x, kind='mergesort'); xs, ys = x[o], yy[o]
    cp, cn = np.cumsum(ys), np.cumsum(1 - ys); idx = np.where(np.r_[xs[:-1] != xs[1:], True])[0]
    le = (cp[idx] + (Nn - cn[idx])) / N; gt = ((P - cp[idx]) + cn[idx]) / N
    i, j = le.argmax(), gt.argmax()
    return (le[i], '<=', xs[idx[i]]) if le[i] >= gt[j] else (gt[j], '>', xs[idx[j]])


def apply_rule(x, op, t):
    return (x <= t).astype(int) if op == '<=' else (x > t).astype(int)


def save_json(obj, path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else (o.tolist() if hasattr(o, 'tolist') else str(o)))
    print('wrote', path)


def load_json(path):
    with open(path) as f:
        return json.load(f)
