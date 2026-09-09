# Repository Setup Routines

Load this file only when the pre-flight check determines that Case 1 or Case 2 applies.

## GitHub authentication pre-check
Run `gh auth status` before any `gh` command. If multiple auth contexts exist, confirm the active context matches `github.username` from config before proceeding.

If authentication is missing or invalid:
- Stop.
- Inform the user: `GitHub CLI is not authenticated. Run gh auth login -h github.com, then retry.`
- Do not attempt remote creation until authentication is confirmed.

## Case 1: no local repository, no remote
Run only after explicit user confirmation.
```bash
git init
git branch -m main
git add .
git commit -m "chore: initial commit"
gh repo create <repo-name> --private --source=. --remote=origin --push
gh repo view <github.username>/<repo-name>
```
Rules:
- Before `git add .`, check whether `.gitignore` exists. If it does not, warn the user and offer to create one before committing.
- If `init.add_readme: true` and `README.md` does not exist, create a minimal `README.md` before `git add .`.
- Use the current folder name as `<repo-name>` unless the user specifies another name.
- Replace `--private` with `--public` only if `github.default_visibility` requires it.
- Do not use `--gitignore` with `gh repo create --source=.`, because it conflicts with existing directories.
- After push, if `repo_metadata.topics` is non-empty, apply topics with:
  ```bash
  gh repo edit <repo-name> --add-topic <topic>
  ```
- Then continue with **Branch workflow** as if starting from `main`.

## Case 2: local repository exists, no remote
```bash
gh repo create <repo-name> --private --source=. --remote=origin --push
gh repo view <github.username>/<repo-name>
```
Rules:
- Use the current folder name as `<repo-name>` unless the user specifies another name.
- Replace `--private` with `--public` only if `github.default_visibility` requires it.
- After push, continue with **Branch workflow**.