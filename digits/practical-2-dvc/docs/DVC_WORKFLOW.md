# DVC Workflow — mlops-digits-classifier

## Setup
- DVC initialised with `dvc init --subdir` (DVC lives in `digits/practical-2-dvc/` only).
- Remote `myremote` → `~/dvc-remote-storage` (local folder, set as default with `dvc remote add -d`).

## Cycle followed for every data change
`dvc add data/raw/digits_v1.csv` → `git add data/raw/digits_v1.csv.dvc` → `git commit` → `git tag` → `dvc push`

## Dataset versions
| Version | Git tag | Rows | Lines (`wc -l`) | MD5 | Size | Change |
|---|---|---|---|---|---|---|
| v1 | `digits/p2-data-v1` | 1797 | 1798 | `a8b36464999172cfce2a948bbafc535e` | 495375 B | Original `load_digits` dataset |
| v2 | `digits/p2-data-v2` | 1817 | 1818 | `55891240f3dd391851f68cec2dec18d4` | 520650 B | +20 noisy synthetic rows (`src/augment_data.py`) |

Remote storage holds one object per version, addressed by hash:
`files/md5/a8/b36464999172cfce2a948bbafc535e` and `files/md5/55/891240f3dd391851f68cec2dec18d4`.

## Comparing and restoring versions
- `dvc diff digits/p2-data-v1` shows `data/raw/digits_v1.csv` as Modified.
- `git show digits/p2-data-v1:./data/raw/digits_v1.csv.dvc` / `git show digits/p2-data-v2:./data/raw/digits_v1.csv.dvc` show the two hashes.
- Restore v1: `git checkout digits/p2-data-v1 -- data/raw/digits_v1.csv.dvc` then `dvc checkout data/raw/digits_v1.csv.dvc` (`wc -l` → 1798).
- Back to latest: `git checkout HEAD -- data/raw/digits_v1.csv.dvc` then `dvc checkout data/raw/digits_v1.csv.dvc` (`wc -l` → 1818).
