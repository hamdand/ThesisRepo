"""Summarise the console output of the C# latency programs and test the 20- vs 52-feature difference
(Tables 4.11 and 4.12). Save the console output of each program to a text file first, e.g.
    dotnet run -c Release > latency_benchmark.txt               (LatencyBenchmark, Table 4.11)
    dotnet run -c Release -- <model folder> > latency_compare.txt  (LatencyCompare, Table 4.12)

Usage:  python csharp/analyze_latency.py --compare latency_compare.txt [--benchmark latency_benchmark.txt] [--out results]
Paired tests on block means pair the n-th block of the 20-feature model with the n-th block of the
52-feature model (run order), as in Section 3.10. Latency depends on the machine, so these numbers are
reported but not compared automatically with Chapter 4.
"""
import argparse, json, os, re
import numpy as np
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument('--compare', default=None)
ap.add_argument('--benchmark', default=None)
ap.add_argument('--out', default='results')
a = ap.parse_args()
COLS = ['mean', 'std', 'median', 'p95', 'p99', 'min', 'max', 'per_record', 'block_sd']
out = {}
if a.benchmark:
    rows = {}
    for line in open(a.benchmark, encoding='utf-8', errors='replace'):
        t = line.split()
        if len(t) == 10 and t[0].isdigit():
            rows[t[0]] = dict(zip(COLS, map(float, t[1:])))
    out['benchmark_20_features'] = rows
if a.compare:
    txt = open(a.compare, encoding='utf-8', errors='replace').read().splitlines()
    res = {}; batch = None
    for line in txt:
        m = re.match(r'^(20|52) features\s+(\d+)\s+(.*)$', line.strip())
        if m:
            batch = m.group(2); res.setdefault(batch, {})[m.group(1)] = dict(zip(COLS, map(float, m.group(3).split())))
        m = re.match(r'^block means \(ms\): 20f=(.*) \| 52f=(.*)$', line.strip())
        if m and batch:
            b20 = np.array(m.group(1).split(), float); b52 = np.array(m.group(2).split(), float)
            res[batch]['blocks_20'] = b20.tolist(); res[batch]['blocks_52'] = b52.tolist()
            res[batch]['blocks_52_slower'] = int((b52 > b20).sum())
            res[batch]['ratio_mean_52_20'] = float(res[batch]['52']['mean'] / res[batch]['20']['mean'])
            res[batch]['paired_t_p'] = float(stats.ttest_rel(b52, b20).pvalue)
            res[batch]['wilcoxon_p'] = float(stats.wilcoxon(b52, b20).pvalue)
    out['controlled_comparison'] = res
for k, v in out.items():
    print(k, json.dumps(v, indent=1))
os.makedirs(a.out, exist_ok=True)
json.dump(out, open(os.path.join(a.out, '08_latency.json'), 'w'), indent=1)
