# Data Pipeline — mlops-digits-classifier

## Pipeline Stages
| Stage | Purpose | Input | Output | Log line (this run) |
|---|---|---|---|---|
| Collect | Obtain raw Digits data | sklearn `load_digits` | `data/raw/digits_raw.csv` | `Collected 1797 rows` |
| Preprocess | Remove duplicates, fix types, impute medians | `digits_raw.csv` | `data/processed/digits_preprocessed.csv` | `Dropped 0 duplicate rows`, `Preprocessed 1797 rows` |
| Feature Engineering | Add "total_ink", "active_pixels", "top_bottom_ink_ratio", "ink_bin" | `digits_preprocessed.csv` | `data/processed/digits_features.csv` | `Engineered 69 features` |
| Validate | Check schema, nulls, label values and ranges | `digits_features.csv` | PASS / exit code 1 | `Validation PASSED: 1797 rows, 69 columns` |

## Flow
```
collect -> preprocess -> features -> validate
```
- `dvc repro` re-runs only the stages whose dependencies changed (hashes in `dvc.lock`); the second run printed `didn't change, skipping` for all four stages.
- `dvc dag` shows the linear graph above.
- `dvc push` sent the 3 stage outputs to `myremote` (`~/dvc-remote-storage`); tag `digits/p3-pipeline-v1` marks this state.

## Validation failure check
Setting row 1 `pixel_3_3` from 0 to 40 in `digits_features.csv` gave:
```
[ERROR] 1 rows out of expected range for 'pixel_3_3' (0-16)
[ERROR] Pipeline halted: Validation failed with 1 error(s)
```
with exit code 1. Re-running the features stage restored the file.
