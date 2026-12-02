# Version Control Workflow — mlops-digits-classifier

## Branching Strategy
| Branch | Purpose |
|---|---|
| `main` | Stable code; only changed through reviewed pull requests |
| `digits/practical-1` | Integration branch for this practical (plays the role of `develop`) |
| `digits/p1-feature/add-classification-report` | Feature branch, merged back into `digits/practical-1` via pull request |
| `digits/p1-conflict-a`, `digits/p1-conflict-b` | Branches created to practise merge-conflict resolution |

Rule: no direct commits to `main`. Flow: `digits/p1-feature/*` → Pull Request → `digits/practical-1` → Pull Request → `main`.

## Commit Convention
`feat:` new functionality · `fix:` bug fix · `docs:` documentation · `chore:` tooling/config · `refactor:` no behaviour change · `merge:` conflict resolution

## Merge Conflict Resolution
1. Merge (`git merge digits/p1-conflict-a` while on `digits/p1-conflict-b`); Git flags `README.md`.
2. Find the `<<<<<<<` / `=======` / `>>>>>>>` markers.
3. Keep current, incoming, or a combination; remove all markers.
4. `git add <file>` then `git commit`.
5. Run `python src/train.py` before pushing.

## .gitignore Policy
Datasets (`data/`), models (`models/*.joblib`), virtual environments and
Python caches are excluded from Git; datasets are tracked with DVC instead.
