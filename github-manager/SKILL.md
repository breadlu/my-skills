---
name: github-manager
version: "1.0.0"
display_name: GitHub 仓库管理
display_name_en: GitHub Repository Manager
description_zh: 基于 GitHub CLI 端到端管理 GitHub 仓库：创建并关联仓库、身份认证、配置远程、推送、发起与合并 PR、管理 Issue 与 Release、调整仓库设置。当用户需要创建 GitHub 项目、将本地目录关联到 GitHub、配置 gh 认证或执行日常 gh/git 仓库操作时使用。
description_en: Manage GitHub repositories end to end with the GitHub CLI - create and link a repo from a local directory, authenticate, configure remotes, push, open and merge pull requests, manage issues and releases, and adjust repo settings. Use when the user wants to create a GitHub project, connect a local folder to GitHub, set up gh auth, push an initial commit, or perform routine gh/git repository operations.
description: Manage GitHub repositories end to end with the GitHub CLI - create and link a repo from a local directory, authenticate, configure remotes, push, open and merge pull requests, manage issues and releases, and adjust repo settings. Use when the user wants to create a GitHub project, connect a local folder to GitHub ("建立链接"/link a remote), set up gh auth, push an initial commit, or perform routine gh/git repository operations.
metadata:
  author: ninolj
---

# GitHub Manager

Workflow-driven helper for creating and managing GitHub repositories using the
GitHub CLI (`gh`) together with `git`.

## Privacy rule

Never embed real account names, emails, tokens, or personal identifiers in the
files this skill creates or commits. Always derive the owner at runtime
(`gh api user --jq .login`) and use placeholders like `<owner>`, `<repo>` in
examples and scripts.

## Core workflow: create a repo and link it

Use this when turning a local directory into a hosted GitHub repository:

1. **Preflight** - confirm tooling and identity:
   - `gh --version` (install with `brew install gh` on macOS if missing)
   - `gh auth status` (if not logged in, see "Authentication" below)
2. **Initialize locally** - `git init`, stage files, and make an initial commit.
   An empty directory still needs one commit: `git commit --allow-empty -m "Initial commit"`.
3. **Confirm details with the user** - repo name and public/private visibility.
   Do not guess; ask before creating anything remote.
4. **Choose transport** - prefer SSH when `ssh -T git@github.com` authenticates,
   otherwise fall back to HTTPS.
5. **Create + link + push** - run `scripts/bootstrap_repo.sh` (recommended) or the
   equivalent one-liner:
   ```bash
   gh repo create <name> --private --source=. --remote=origin --push
   ```
6. **Verify** - `git remote -v` and `git branch --show-current`, then report the
   repository URL.

### One-shot script

`scripts/bootstrap_repo.sh [repo_name] [--private|--public] [--path DIR]
[--protocol ssh|https] [--remote NAME] [--dry-run]`

It performs every step above, auto-detects the owner, falls back to HTTPS if SSH
fails, and can be previewed with `--dry-run`.

## Authentication

Device/web login is recommended. The command only begins polling after it is
told to open the browser, so when driving it non-interactively pipe a newline,
then relay the one-time code and URL to the user:

```bash
printf '\n' | gh auth login --hostname github.com --git-protocol ssh --skip-ssh-key
```

For token/CI auth, SSH key checks, and identity configuration see
[references/authentication.md](references/authentication.md).

## Day-to-day operations

For remotes, branches, pull requests, issues, releases, repo settings, and raw
API queries see [references/operations.md](references/operations.md).

## Safety

- Creating a repo, changing visibility, or archiving is fine once confirmed.
- **Destructive** actions (`gh repo delete`, force-push, branch deletion) require
  explicit user confirmation first.
