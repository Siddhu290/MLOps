# Practical 3 — Data pipeline (Handwritten Digit)

Branch: `digits/practical-3` · Folder: `digits/practical-3-pipeline/` · Lab manual: Expt 4

Run every command below from inside this folder unless it says otherwise.

```bash
git switch main && git pull origin main
git switch -c digits/practical-3
cd digits/practical-3-pipeline
```

## Steps

```bash
python -m pip install dvc pandas scikit-learn pyyaml
dvc init --subdir
git add .dvc .dvcignore
git commit -m "chore: initialize DVC in practical-3"
mkdir -p ~/dvc-remote-storage
dvc remote add -d myremote ~/dvc-remote-storage

# run each stage once by hand
python src/pipeline/collect.py         # Collected 1797 rows
python src/pipeline/preprocess.py      # Dropped 0 duplicate rows
python src/pipeline/features.py        # Engineered 69 features
python src/pipeline/validate.py        # Validation PASSED: 1797 rows, 69 columns

# then as a DVC pipeline
dvc repro                              # runs collect -> preprocess -> features -> validate
dvc repro                              # every stage: didn't change, skipping
dvc dag
dvc push
```

Validation failure check: open `data/processed/digits_features.csv`, set one `pixel_3_3` value to 40, run `python src/pipeline/validate.py` → range error and exit code 1 (`echo $?`). Then `dvc repro` again to restore the file.

## Submit

```bash
cd ../..                               # back to the repo root
git status                             # check: no .venv, data CSVs or mlflow.db listed
git add digits/practical-3-pipeline
git commit -m "feat: complete practical 3 - DVC data pipeline"
git push -u origin digits/practical-3
```

On GitHub: **Compare & pull request** → base `main`, compare `digits/practical-3` → Create → Merge pull request → Confirm merge.
