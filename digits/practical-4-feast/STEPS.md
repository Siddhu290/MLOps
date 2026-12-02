# Practical 4 — Feast feature store (Handwritten Digit) — what I must do in the exam

Lab manual: **Experiment 5** — create a feature repository, define/register features, ingest
(materialize) them, retrieve online and offline features, reuse them for a second model, analyse benefits.

## Before starting
```bash
git switch main && git pull origin main
git switch -c digits/practical-4
mkdir -p digits/practical-4-feast && cd digits/practical-4-feast
# create .gitignore FIRST (it must contain .venv*/ and data/), then:
python3.11 -m venv .venv-feast            # Windows: py -3.11 -m venv .venv-feast
source .venv-feast/bin/activate           # Windows Git Bash: source .venv-feast/Scripts/activate
python -m pip install --upgrade pip
pip install feast pandas pyarrow scikit-learn
feast version                             # this run: 0.68.0
git status                                # .venv-feast must NOT appear
```

## Steps

### 1. Scaffold
```bash
git add digits/practical-4-feast/.gitignore digits/practical-4-feast/requirements.txt digits/practical-4-feast/README.md
git commit -m "chore: scaffold practical-4 folder"
```

### 2. Produce the Expt 4 feature CSV (local copy of the pipeline)
```bash
mkdir -p src/pipeline && touch src/pipeline/__init__.py   # paste collect.py, preprocess.py, features.py
python src/pipeline/collect.py       # Collected 1797 rows
python src/pipeline/preprocess.py    # Preprocessed 1797 rows
python src/pipeline/features.py      # Engineered 69 features -> data/processed/digits_features.csv
git add digits/practical-4-feast/src/pipeline/__init__.py digits/practical-4-feast/src/pipeline/collect.py \
        digits/practical-4-feast/src/pipeline/preprocess.py digits/practical-4-feast/src/pipeline/features.py
git commit -m "feat: add local copy of Expt 4 pipeline scripts"
```

### 3. Feature repository + definitions
```bash
feast init -t local digits_feature_repo
cd digits_feature_repo/feature_repo
rm -rf feature_definitions.py test_workflow.py __pycache__ data/driver_*.parquet
# create feature_store.yaml, feature_columns.py, features.py
```
`features.py` defines: Entity `sample_id` (INT64) · FileSource `data/digits_features.parquet` ·
FeatureView `digits_measurements` (64 Float32) · FeatureView `digits_engineered_features` (3 Float32 + `ink_bin` String) · FeatureService `digits_feature_service`. TTL 365 days.
```bash
P=digits/practical-4-feast/digits_feature_repo/feature_repo
git add $P/feature_store.yaml $P/feature_columns.py $P/features.py
git commit -m "feat: define entity, feature views and feature service"
```

### 4. Source data, register, ingest
```bash
python prepare_feature_source.py     # Wrote 1797 rows to data/digits_features.parquet
feast apply
```
Actual:
```
Created project digits_feature_repo
Created entity sample_id
Created feature view digits_engineered_features
Created feature view digits_measurements
Created feature service digits_feature_service
Created sqlite table digits_feature_repo_digits_engineered_features
Created sqlite table digits_feature_repo_digits_measurements
```
```bash
feast entities list                  # sample_id  ValueType.INT64
feast feature-views list             # digits_measurements, digits_engineered_features
feast materialize-incremental $(date -u +"%Y-%m-%dT%H:%M:%S")
git add $P/prepare_feature_source.py
git commit -m "feat: add Feast source preparation"
```

### 5. Retrieval and reuse
```bash
python get_online_features.py
```
```
sample_id                    0         1         2
pixel_1_4                 10.0      16.0      15.0
...
active_pixels             35.0      30.0      34.0
total_ink                294.0     313.0     344.0
top_bottom_ink_ratio  1.145985  1.072848  0.839572
ink_bin                  light    medium     heavy
Any None values? False
```
```bash
python get_historical_features.py    # Shape: (5, 70) / Number of rows retrieved: 5
python reuse_features_for_clustering.py
```
```
KMeans cluster counts (1797 samples, 10 clusters):
0    215
1    189
2    121
3    144
4    279
5    215
6    131
7    152
8    158
9    193
```
```bash
feast feature-services list          # digits_feature_service  (68 features)
git add $P/get_online_features.py $P/get_historical_features.py $P/reuse_features_for_clustering.py
git commit -m "feat: add online, historical and reuse retrieval scripts"
cd ../..
```

### 6. Document and log
```bash
git add digits/practical-4-feast/docs/FEATURE_STORE_ANALYSIS.md && git commit -m "docs: add feature store analysis"
git add digits/practical-4-feast/STEPS.md && git commit -m "docs: add practical-4 step log"
```

## Push and PR
```bash
git ls-files | grep -E '\.csv$|\.parquet$|\.db$|\.joblib$|\.pkl$|venv|mlruns|mlartifacts'   # must print nothing
git push -u origin digits/practical-4
```
GitHub: **Pull requests → New** → base `main` ← compare `digits/practical-4` → Create → Merge.

## What the examiner may check
| Check | Command (inside `digits_feature_repo/feature_repo`) |
|---|---|
| Objects registered | `feast entities list`, `feast feature-views list`, `feast feature-services list` |
| Online store filled | `python get_online_features.py` → `Any None values? False` |
| Point-in-time training data | `python get_historical_features.py` → 5 rows |
| Reuse for another model | `python reuse_features_for_clustering.py` → 10 clusters |
| No parquet/db/venv in Git | `git ls-files digits/practical-4-feast` |

## Viva points
- **What is a feature store?** A central registry + storage for features so training (offline) and serving (online) use the same definitions.
- **Offline vs online store?** Offline (Parquet here) holds full history for training via `get_historical_features`; online (SQLite here) holds latest values for low-latency lookups.
- **What does `materialize-incremental` do?** Copies the latest feature values from the offline source into the online store up to the given timestamp.
- **Why event timestamps?** Point-in-time joins: each training row gets feature values as they were at that moment — no future leakage.
- **Why are the pixel columns named `pixel_r_c`?** `load_digits(as_frame=True)` names each pixel by its row and column in the 8x8 image; the names contain no `/` or `:`, so they work directly as Feast feature references (`view:feature`).

## Mistakes to avoid
- Write `.gitignore` (with `.venv*/` and `data/`) **before** creating the venv, or thousands of files appear in `git status`.
- Run `feast` commands from inside `digits_feature_repo/feature_repo` (where `feature_store.yaml` is).
- Run `prepare_feature_source.py` before `feast apply`/retrieval — it needs `digits/practical-4-feast/data/processed/digits_features.csv` from step 2.
- `feast init` also creates `README.md`, `.gitignore` and `__init__.py` files — they are not needed; don't stage them (or delete them).
- Feast 0.68 creates both `driver_stats.parquet` and `driver_quality_labels.parquet`; `rm data/driver_*.parquet` removes both.
