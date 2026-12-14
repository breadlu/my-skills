# Common Repository Operations

Quick `gh` / `git` recipes for managing GitHub repositories day to day.
Replace `<owner>`, `<repo>`, `<branch>` with runtime values - never store real
account names or personal data in committed files.

## Create & link

- Bootstrap a new repo from a local dir: `scripts/bootstrap_repo.sh <name> --private`
- Create an empty remote repo (no local source): `gh repo create <owner>/<name> --private`
- Clone a repo: `gh repo clone <owner>/<repo>`
- List your repos: `gh repo list --limit 100`
- View a repo: `gh repo view <owner>/<repo> --web`

## Remotes

- Show remotes: `git remote -v`
- Add remote: `git remote add origin git@github.com:<owner>/<repo>.git`
- Switch remote to SSH: `git remote set-url origin git@github.com:<owner>/<repo>.git`
- Switch remote to HTTPS: `git remote set-url origin https://github.com/<owner>/<repo>.git`

## Push / pull / branches

- First push with tracking: `git push -u origin HEAD`
- Sync: `git pull --rebase`
- Branch: `git switch -c <branch>` then `git push -u origin <branch>`

## Pull requests

- Create PR: `gh pr create --fill` (or `--title ... --body ...`)
- List PRs: `gh pr list`
- Checkout someone's PR: `gh pr checkout <number>`
- View / checks: `gh pr view <number>` , `gh pr checks <number>`
- Merge: `gh pr merge <number> --squash --delete-branch`

## Issues

- Create: `gh issue create --title "..." --body "..."`
- List: `gh issue list`
- Close: `gh issue close <number>`

## Releases

- Create release: `gh release create v1.0.0 --generate-notes`
- Upload asset: `gh release create v1.0.0 dist/*.tar.gz --title v1.0.0`
- List: `gh release list`

## Repo settings

- Visibility: `gh repo edit <owner>/<repo> --visibility private`
- Default branch: `gh repo edit <owner>/<repo> --default-branch main`
- Archive: `gh repo archive <owner>/<repo>`
- Delete: `gh repo delete <owner>/<repo> --yes` (destructive - confirm with the user first)

## API / raw queries

- Current user: `gh api user --jq .login`
- Any endpoint: `gh api /repos/<owner>/<repo>/commits --jq '.[].sha'`
