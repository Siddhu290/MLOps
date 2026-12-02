# Practical 1 — Git version control (Handwritten Digit) — what I must do in the exam

Lab manual: **Experiment 2** — install/configure Git, manage an ML repo, branch and merge,
collaborate through GitHub pull requests, resolve a merge conflict, document the workflow.

## Before starting
```bash
git config --global user.name  "Your Name"          # once per machine
git config --global user.email "you@example.com"
git switch main && git pull origin main
git switch -c digits/practical-1
mkdir -p digits/practical-1-git && cd digits/practical-1-git
python -m pip install scikit-learn pandas numpy joblib
```
Windows Git Bash: use `py -3.11` instead of `python3.11`, and `source .venv/Scripts/activate` instead of `source .venv/bin/activate`.

## Steps

### 1. Scaffold the folder
Purpose: create the project skeleton and ignore generated files *before* anything is generated.
```bash
touch .gitignore requirements.txt README.md     # paste contents
git add digits/practical-1-git/.gitignore digits/practical-1-git/requirements.txt digits/practical-1-git/README.md
git status
git commit -m "chore: scaffold practical-1 folder"
```
`.gitignore` ignores `.venv*/ venv/ __pycache__/ *.pyc data/ models/`.

### 2. Baseline training script
Purpose: first working ML code under version control (RandomForest on `load_digits`, 80/20 stratified split).
```bash
mkdir -p src && touch src/__init__.py src/train.py   # paste train.py (no report print yet)
python src/train.py
```
Expected / actual:
```
Accuracy: 0.9611
Model saved to models/digits_model.joblib
```
```bash
git add digits/practical-1-git/src/__init__.py digits/practical-1-git/src/train.py
git commit -m "feat: add digits baseline training script"
git push -u origin digits/practical-1
```
`models/digits_model.joblib` is NOT committed (ignored by `models/`).

### 3. Feature branch + pull request
Purpose: develop a change in isolation and merge it through a PR.
```bash
git switch -c digits/p1-feature/add-classification-report
# in main(): add  print(report)  after the accuracy print
python src/train.py
```
Actual output:
```
Accuracy: 0.9611
              precision    recall  f1-score   support
           0       0.97      0.97      0.97        36
           1       0.90      0.97      0.93        36
           2       1.00      0.97      0.99        35
           3       0.97      0.97      0.97        37
           4       0.97      0.97      0.97        36
           5       0.97      1.00      0.99        37
           6       1.00      0.97      0.99        36
           7       0.92      1.00      0.96        36
           8       0.94      0.86      0.90        35
           9       0.97      0.92      0.94        36
    accuracy                           0.96       360
```
```bash
git add digits/practical-1-git/src/train.py
git commit -m "feat: add classification report to training script"
git push -u origin digits/p1-feature/add-classification-report
```
On GitHub: **Compare & pull request** → base `digits/practical-1` ← compare `digits/p1-feature/add-classification-report` → Create → **Merge pull request** → Confirm.
URL: `https://github.com/Siddhu290/MLOps/compare/digits/practical-1...digits/p1-feature/add-classification-report?expand=1`
```bash
git switch digits/practical-1 && git pull origin digits/practical-1
```
(In this rehearsal the merge was done locally with `git merge --no-ff digits/p1-feature/add-classification-report`, which gives the same merge commit GitHub creates.)

### 4. Merge-conflict demo
Purpose: two branches change the same line → Git cannot auto-merge → resolve by hand.
```bash
git switch -c digits/p1-conflict-a          # from digits/practical-1
# line 1 of README.md -> "# Practical 1 — Version A"
git add digits/practical-1-git/README.md && git commit -m "docs: README title (Version A)"
git push -u origin digits/p1-conflict-a

git switch digits/practical-1 && git switch -c digits/p1-conflict-b
# line 1 of README.md -> "# Practical 1 — Version B"
git add digits/practical-1-git/README.md && git commit -m "docs: README title (Version B)"
git push -u origin digits/p1-conflict-b

git merge digits/p1-conflict-a
```
Actual output:
```
CONFLICT (content): Merge conflict in digits/practical-1-git/README.md
Automatic merge failed; fix conflicts and then commit the result.

<<<<<<< HEAD
# Practical 1 — Version B
=======
# Practical 1 — Version A
>>>>>>> digits/p1-conflict-a
```
Fix: replace those 5 lines with `# Practical 1 — Version A + B (resolved)` (VS Code: "Accept Both", then edit).
```bash
git add digits/practical-1-git/README.md
git commit -m "merge: resolve README conflict between version A and B"
git push origin digits/p1-conflict-b
git switch digits/practical-1 && git merge digits/p1-conflict-b     # Fast-forward
python src/train.py                                    # Accuracy: 0.9611 — still works
```

### 5. Document the workflow
```bash
# docs/VERSION_CONTROL_WORKFLOW.md: branching table, commit convention, conflict steps, .gitignore policy
git add digits/practical-1-git/docs/VERSION_CONTROL_WORKFLOW.md
git commit -m "docs: add version control workflow"
git add digits/practical-1-git/STEPS.md
git commit -m "docs: add practical-1 step log"
```

## Push and PR
```bash
git ls-files | grep -E '\.csv$|\.parquet$|\.db$|\.joblib$|\.pkl$|venv|mlruns|mlartifacts'   # must print nothing
git push -u origin digits/practical-1
git log --oneline --graph --all
```
GitHub: **Pull requests → New pull request** → base `main` ← compare `digits/practical-1` → Create pull request → Merge.

## What the examiner may check
| Check | Command |
|---|---|
| Branches exist locally and on GitHub | `git branch -a` |
| History shows feature merge + conflict merge | `git log --oneline --graph --all` |
| Conventional commit messages | `git log --oneline digits/practical-1` |
| No model/data/venv committed | `git ls-files` |
| Code still runs after merges | `python src/train.py` → `Accuracy: 0.9611` |
| No leftover conflict markers | `grep -rn '<<<<<<<' .` prints nothing |

## Viva points
- **Why is Git alone not enough for ML?** Git is built for small text diffs; datasets and model binaries bloat history and can't be diffed — DVC stores pointers in Git and data elsewhere.
- **Why did the README conflict happen?** Both branches changed line 1 relative to the common ancestor; Git's three-way merge cannot pick one, so it inserts `<<<<<<< ======= >>>>>>>` markers.
- **Merge commit vs squash merge?** Merge commit keeps every branch commit plus a joining commit; squash collapses the branch into one commit (cleaner history for noisy experiment branches).
- **Why was the last `git merge digits/p1-conflict-b` a fast-forward?** `digits/practical-1` had no new commits since `digits/p1-conflict-b` branched, so Git just moved the pointer.
- **Why is `models/` in .gitignore?** The `.joblib` model is a generated binary; it is reproduced by running `train.py`.

## Mistakes to avoid
- Never `git add .` from the repo root — stage `digits/practical-1-git/...` paths only, and run `git status` first.
- Create `.gitignore` *before* running `train.py`, otherwise `models/digits_model.joblib` shows up as untracked.
- After resolving a conflict, check no markers remain before `git add`.
- Branch `digits/p1-conflict-b` from `digits/practical-1`, not from `digits/p1-conflict-a`, or there is no conflict.
- Pull `digits/practical-1` after merging the PR on GitHub, before creating the next branch.
