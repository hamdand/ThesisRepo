"""07 - Export of the deployed stacked pipeline to ONNX and benchmark samples for the C# latency programs
(Chapter 3 Section 3.10, Chapter 4 Section 4.7; onnx2/export.py and export52.py of the thesis experiments).

Pipeline: StandardScaler -> XGBoost on the RAW features (200 trees, depth 4) -> concat(scaled features,
XGB probabilities) -> MLP 64-32 meta-learner trained on out-of-fold XGB probabilities
(StratifiedGroupKFold 5, seed 1). Trained on all 39,089 ransomware and benign records.
  --features 20 : SHAP-20 selected on all records (XGB 120 trees, depth 4, 2,000 rows, seed 0)
  --features 52 : all 52 non-constant features (controlled comparison, Table 4.12)
Writes the .onnx file, 256 benchmark rows (128 ransomware + 128 benign, seed 7) with the expected
probabilities, the feature list, and a JSON with the ONNX-vs-Python check.

Usage:  python 07_onnx_export.py --data CSV --features 20 [--out results]
"""
import argparse, os, json
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
import shap, onnx, onnxruntime as ort
from onnx import helper
from onnx.compose import add_prefix
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from xgboost import XGBClassifier
from skl2onnx import to_onnx
from skl2onnx.common.data_types import FloatTensorType
from onnxmltools.convert import convert_xgboost
from onnxmltools.convert.common.data_types import FloatTensorType as MLF
from thesis.common import Data, save_json

ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True)
ap.add_argument('--features', type=int, default=20, choices=[20, 52])
ap.add_argument('--out', default='results')
ap.add_argument('--n-jobs', type=int, default=4)
a = ap.parse_args(); NJ = a.n_jobs
OUT = os.path.join(a.out, 'onnx'); os.makedirs(OUT, exist_ok=True)
D = Data(a.data); F, Xall, y, G = D.F, D.X, D.y, D.G

if a.features == 20:
    m0 = XGBClassifier(n_estimators=120, max_depth=4, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss').fit(Xall, y)
    sub = np.random.RandomState(0).choice(len(Xall), 2000, replace=False)
    sv = np.array(shap.TreeExplainer(m0).shap_values(Xall[sub])); idx = np.argsort(np.abs(sv).mean(0).ravel())[::-1][:20]
    sel = [F[i] for i in idx]; X = Xall[:, idx]
    onnx_name, csv_name, feat_name, meta_name = 'stacked_pipeline_ransomware_v2.onnx', 'benchmark_samples.csv', 'selected_features_v2.json', 'export20_meta.json'
else:
    sel = list(F); X = Xall
    onnx_name, csv_name, feat_name, meta_name = 'stacked_pipeline_ransomware_52.onnx', 'benchmark_samples_52.csv', 'features_52.json', 'export52_meta.json'
NF = X.shape[1]
sc = StandardScaler().fit(X); Xs = sc.transform(X)
xp = dict(n_estimators=200, max_depth=4, learning_rate=0.1, subsample=0.9, colsample_bytree=0.9, tree_method='hist', n_jobs=NJ, verbosity=0, eval_metric='logloss')
oof = cross_val_predict(XGBClassifier(**xp), X, y, cv=StratifiedGroupKFold(5, shuffle=True, random_state=1), groups=G, method='predict_proba')
base = XGBClassifier(**xp).fit(X, y)                       # XGB on RAW features, exactly as in the nested CV
meta = MLPClassifier((64, 32), max_iter=500, random_state=0).fit(np.hstack([Xs, oof]), y)
py = lambda Xr: meta.predict_proba(np.hstack([sc.transform(Xr), base.predict_proba(Xr)]))[:, 1]
parts = [add_prefix(to_onnx(sc, initial_types=[('input', FloatTensorType([None, NF]))], target_opset=15), 'sc_'),
         add_prefix(convert_xgboost(base, initial_types=[('scaled', MLF([None, NF]))], target_opset=15), 'xg_'),
         add_prefix(to_onnx(meta, initial_types=[('meta_in', FloatTensorType([None, NF + 2]))], target_opset=15, options={id(meta): {'zipmap': False}}), 'mt_')]
gs, gx, gm = [p.graph for p in parts]
nodes = list(gs.node) + [helper.make_node('Identity', ['sc_input'], ['xg_scaled'])] + list(gx.node) + \
        [helper.make_node('Concat', ['sc_variable', 'xg_probabilities'], ['cc'], axis=1), helper.make_node('Identity', ['cc'], ['mt_meta_in'])] + list(gm.node)
g = helper.make_graph(nodes, 'stacked_ransomware_vs_benign' + ('' if a.features == 20 else '_52'), [gs.input[0]], [o for o in gm.output if o.name == 'mt_probabilities'],
                      list(gs.initializer) + list(gx.initializer) + list(gm.initializer))
model = helper.make_model(g, opset_imports=[helper.make_opsetid('', 15), helper.make_opsetid('ai.onnx.ml', 3)]); model.ir_version = 9
onnx.checker.check_model(model); onnx.save(model, os.path.join(OUT, onnx_name))
sess = ort.InferenceSession(os.path.join(OUT, onnx_name), providers=['CPUExecutionProvider'])
po = sess.run(None, {'sc_input': X.astype(np.float32)})[0][:, 1]; pp = py(X); diff = np.abs(po - pp)
print('max |onnx - python| =', diff.max(), '| label flips:', int(((po >= .5) != (pp >= .5)).sum()))
rng = np.random.RandomState(7); ri = np.r_[rng.choice(np.where(y == 1)[0], 128, False), rng.choice(np.where(y == 0)[0], 128, False)]
B = pd.DataFrame(X[ri].astype(np.float32), columns=sel); B['label'] = y[ri]; B['expected_p_ransomware'] = po[ri]
B.to_csv(os.path.join(OUT, csv_name), index=False)
json.dump(sel, open(os.path.join(OUT, feat_name), 'w'), indent=2)
save_json({'features': a.features, 'max_abs_diff': float(diff.max()), 'rows_diff_gt_1e-4': int((diff > 1e-4).sum()),
           'label_flips': int(((po >= .5) != (pp >= .5)).sum()), 'rows': int(len(y)), 'full_data_acc_onnx': float(((po >= .5) == y).mean()),
           'onnx_bytes': os.path.getsize(os.path.join(OUT, onnx_name)), 'selected_features': sel},
          os.path.join(a.out, f'07_onnx_{a.features}.json'))
