# Practical 5 — MLflow tracking + model registry (Handwritten Digit) — what I must do in the exam

Lab manual: **Experiment 6** — configure MLflow, train models, log parameters/metrics/artifacts,
compare runs, register the best model, move it to Staging and load it back from the registry.

## Before starting
```bash
git switch main && git pull origin main
git switch -c digits/practical-5
mkdir -p digits/practical-5-mlflow && cd digits/practical-5-mlflow
# .gitignore FIRST: .venv*/ data/ models/ mlruns/ mlartifacts/ mlflow.db confusion_matrix_*.png
python3.11 -m venv .venv-mlflow           # Windows: py -3.11 -m venv .venv-mlflow
source .venv-mlflow/bin/activate          # Windows Git Bash: source .venv-mlflow/Scripts/activate
python -m pip install --upgrade pip
pip install mlflow==2.17.2 "sqlalchemy<2.1" scikit-learn pandas matplotlib
mlflow --version                          # mlflow, version 2.17.2
```

## Steps

### 1. Scaffold
```bash
git add digits/practical-5-mlflow/.gitignore digits/practical-5-mlflow/requirements.txt digits/practical-5-mlflow/README.md
git commit -m "chore: scaffold practical-5 folder"
```

### 2. Produce the feature CSV (local copy of Expt 4 pipeline)
```bash
mkdir -p src/pipeline && touch src/pipeline/__init__.py   # paste collect.py, preprocess.py, features.py
python src/pipeline/collect.py && python src/pipeline/preprocess.py && python src/pipeline/features.py
# -> data/processed/digits_features.csv (1797 rows, 69 columns)
git add digits/practical-5-mlflow/src/pipeline/__init__.py digits/practical-5-mlflow/src/pipeline/collect.py \
        digits/practical-5-mlflow/src/pipeline/preprocess.py digits/practical-5-mlflow/src/pipeline/features.py
git commit -m "feat: add local copy of Expt 4 pipeline scripts"
```

### 3. Start the tracking server — Terminal 1 (leave it running)
```bash
mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
```
Ready when it prints `Booting worker with pid: ...` (check: `curl http://127.0.0.1:5000/health` → `OK`).

### 4. Train and track 3 models — Terminal 2
```bash
cd digits/practical-5-mlflow && source .venv-mlflow/bin/activate
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
python src/train_with_mlflow.py
```
Each run logs params (`model_type`, `C`/`max_iter` or `n_estimators`/`max_depth`), metrics
(`accuracy`, `precision_macro`, `recall_macro`, `f1_macro`), a confusion-matrix PNG and the model.
Actual comparison table:
```
                 model  accuracy  precision_macro  recall_macro  f1_macro
   logistic_regression  0.963889         0.964278      0.963726  0.963673
 random_forest_shallow  0.852778         0.864732      0.851800  0.844752
    random_forest_deep  0.969444         0.970860      0.969048  0.969041
Best model based on F1 score: random_forest_deep
```
```bash
git add digits/practical-5-mlflow/src/train_with_mlflow.py
git commit -m "feat: track 3 model runs with MLflow"
```

### 5. Register the best run and move it to Staging
```bash
python src/register_best_model.py
```
```
Best Run   Model: random_forest_deep   F1 Score: 0.9690411670666517
Successfully registered model 'digits-classifier-prod'.
Version: 1
Model moved to Staging successfully.
Model URI: models:/digits-classifier-prod/Staging
```
```bash
git add digits/practical-5-mlflow/src/register_best_model.py
git commit -m "feat: register best model to Staging"
```

### 6. Load the model from the registry
```bash
python src/load_registered_model.py
```
```
Model type: <class 'sklearn.ensemble._forest.RandomForestClassifier'>
RandomForestClassifier(n_estimators=200, random_state=42)
Predicted labels for first 5 rows: [np.int64(0), np.int64(1), np.int64(2), np.int64(3), np.int64(4)]
Actual labels for first 5 rows   : [0, 1, 2, 3, 4]
```
```bash
git add digits/practical-5-mlflow/src/load_registered_model.py
git commit -m "feat: load registered model from registry"
```

### 7. Show the UI, then stop the server
Open http://127.0.0.1:5000:
1. **Experiments** (left) → `digits-classification-baseline` → 3 runs listed.
2. Tick all 3 runs → **Compare** → parallel-coordinates / scatter of `f1_macro`, params table side by side.
3. Click a run → **Artifacts** → `confusion_matrix_<model>.png` and the `model/` folder.
4. **Models** tab (top) → `digits-classifier-prod` → Version 1 → Stage **Staging**.

Then Ctrl+C in Terminal 1 so `mlflow.db` is not locked.
```bash
git add digits/practical-5-mlflow/STEPS.md && git commit -m "docs: add practical-5 step log"
```

## Push and PR
```bash
git ls-files | grep -E '\.csv$|\.parquet$|\.db$|\.joblib$|\.pkl$|venv|mlruns|mlartifacts'   # must print nothing
git push -u origin digits/practical-5
```
GitHub: **Pull requests → New** → base `main` ← compare `digits/practical-5` → Create → Merge.

## What the examiner may check
| Check | How |
|---|---|
| 3 runs with params + metrics | UI → experiment → Compare |
| Artifacts logged | UI → run → Artifacts (confusion matrix + model) |
| Model registered in Staging | UI → Models → `digits-classifier-prod` v1 Staging |
| Loading by name works | `python src/load_registered_model.py` |
| No db/artifacts in Git | `git ls-files digits/practical-5-mlflow` |

## Viva points
- **Param vs metric vs artifact?** Param = input setting (C, max_depth); metric = numeric result (f1_macro); artifact = file (PNG, model).
- **Why a tracking server with SQLite?** The Model Registry needs a database backend; the plain file store (`mlruns/`) does not support registration.
- **How was the best model chosen?** `search_runs` ordered by `f1_macro DESC, start_time ASC` — `random_forest_deep` scored highest (0.969, vs 0.964 for logistic regression and 0.845 for the shallow forest); `start_time ASC` only breaks ties.
- **Why load via `models:/digits-classifier-prod/Staging`?** Consumers refer to a name + stage, not a run ID or file path, so a new version can be promoted without changing code.
- **Why LabelEncoder classes sorted?** `LabelEncoder` sorts the labels, so digits 0-9 map to themselves; the load script maps predictions back through the sorted class list, which is why they print as `np.int64(...)`.

## Mistakes to avoid
- Export `MLFLOW_TRACKING_URI` in **every** new terminal before running the scripts.
- Start the server from inside `digits/practical-5-mlflow/` so `mlflow.db` and `mlartifacts/` land there (both ignored).
- Running `train_with_mlflow.py` twice creates 6 runs; `register_best_model.py` twice creates Version 2.
- MLflow 2.17 prints FutureWarnings about stages (`transition_model_version_stage`) and LogisticRegression prints a convergence warning — both are harmless.
- Stop the server before `git add` / switching branches.
