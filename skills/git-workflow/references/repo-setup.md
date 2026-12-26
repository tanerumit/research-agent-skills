# Repository Setup Routines

Load this file only when the pre-flight check or a readiness audit determines that Case 1, 2, or 3 applies and the user has said the work needs a remote.

Read [Git defaults](git-config.yaml) alongside this reference for GitHub account, repository creation, and remote defaults.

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
- Then continue with `branching.md`, starting from `main`.

## Case 2: local repository exists, no remote
Run only after explicit user confirmation of the name, owner, and visibility. First check whether the repository already exists:
```bash
gh repo view <github.username>/<repo-name>
```
If it exists, stop and ask: link it (Case 3) or choose another name. Never push into an existing remote repository without confirming it is the intended one.
```bash
gh repo create <repo-name> --private --source=. --remote=origin --push
gh repo view <github.username>/<repo-name>
```
Rules:
- Use the current folder name as `<repo-name>` unless the user specifies another name.
- Replace `--private` with `--public` only if `github.default_visibility` requires it.
- After push, continue with `branching.md`.

## Case 3: remote repository exists, not linked locally
Run only after the user confirms it is the intended repository.
```bash
git remote add origin https://github.com/<owner>/<repo-name>.git
git fetch origin
git log --oneline -1 origin/<default-branch>
```
Rules:
- If the remote is empty, push with `git push -u origin <trunk>`.
- If the remote has history, compare it with local history before any push. When histories are unrelated or diverged, stop and report; do not force-push, merge unrelated histories, or reset without explicit owner direction.
- When the histories share ancestry, set tracking with `git branch --set-upstream-to=origin/<trunk>` and push only if the owner asks.
