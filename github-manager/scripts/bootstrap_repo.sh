#!/usr/bin/env bash
#
# bootstrap_repo.sh - Create a GitHub repository from a local directory and link them.
#
# Turns the current (or given) directory into a git repo, creates a matching
# repository on GitHub via the GitHub CLI, wires up the "origin" remote, and
# pushes the initial commit. Fully parametric - it stores NO personal data and
# derives the account owner from the authenticated GitHub user at runtime.
#
# Usage:
#   bootstrap_repo.sh [repo_name] [options]
#
# Arguments:
#   repo_name        Name of the repository. Defaults to the directory name.
#
# Options:
#   --public         Create a public repository (default if neither given).
#   --private        Create a private repository.
#   --path DIR       Directory to initialize (defaults to current dir).
#   --protocol P     Git protocol: ssh (default) or https.
#   --remote NAME    Remote name to add (default: origin).
#   --dry-run        Print the commands without executing them.
#   -h, --help       Show this help.
#
set -euo pipefail

usage() { sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'; }

# ---- defaults --------------------------------------------------------------
REPO_NAME=""
VISIBILITY="--private"
TARGET_DIR="$PWD"
PROTOCOL="ssh"
REMOTE_NAME="origin"
DRY_RUN=0

while [ $# -gt 0 ]; do
  case "$1" in
    --public)   VISIBILITY="--public" ;;
    --private)  VISIBILITY="--private" ;;
    --path)     TARGET_DIR="${2:?--path needs a directory}"; shift ;;
    --protocol) PROTOCOL="${2:?--protocol needs ssh or https}"; shift ;;
    --remote)   REMOTE_NAME="${2:?--remote needs a name}"; shift ;;
    --dry-run)  DRY_RUN=1 ;;
    -h|--help)  usage; exit 0 ;;
    -*)         echo "Unknown option: $1" >&2; usage; exit 1 ;;
    *)          REPO_NAME="$1" ;;
  esac
  shift
done

case "$PROTOCOL" in
  ssh|https) ;;
  *) echo "Invalid --protocol '$PROTOCOL' (use ssh or https)" >&2; exit 1 ;;
esac

run() {
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] $*"
  else
    eval "$@"
  fi
}

fail() { echo "ERROR: $*" >&2; exit 1; }

# ---- preconditions ---------------------------------------------------------
command -v git >/dev/null 2>&1 || fail "git is not installed."
if ! command -v gh >/dev/null 2>&1; then
  echo "GitHub CLI (gh) not found. Install it first:" >&2
  echo "  macOS:  brew install gh" >&2
  echo "  Linux:  see https://github.com/cli/cli#installation" >&2
  exit 1
fi

gh auth status >/dev/null 2>&1 || fail "Not logged into GitHub. Run: gh auth login"

OWNER="$(gh api user --jq .login 2>/dev/null || gh auth status 2>&1 | sed -n 's/.*Logged in to.*as \([^ ]*\).*/\1/p' | head -1)"
[ -n "$OWNER" ] || fail "Could not determine the authenticated GitHub account."

cd "$TARGET_DIR"
[ -d .git ] || run "git init"

# Ensure there is something to commit so the first push never fails.
if ! git rev-parse HEAD >/dev/null 2>&1; then
  run "git commit --allow-empty -m 'Initial commit'"
fi

# ---- pick a working git protocol -------------------------------------------
# NOTE: `ssh -T git@github.com` exits non-zero even on success (no shell access),
# so detect success from the output text rather than the exit code.
if [ "$PROTOCOL" = "ssh" ]; then
  ssh_out="$(ssh -o StrictHostKeyChecking=accept-new -o BatchMode=yes -o ConnectTimeout=10 -T git@github.com 2>&1 || true)"
  case "$ssh_out" in
    *"successfully authenticated"*) : ;;
    *) echo "WARN: SSH auth to GitHub failed; falling back to https." >&2; PROTOCOL="https" ;;
  esac
fi

# ---- create + link + push --------------------------------------------------
run "gh repo create \"$REPO_NAME\" $VISIBILITY --source=. --remote=\"$REMOTE_NAME\" --protocol=$PROTOCOL --push"

echo "Done: https://github.com/$OWNER/${REPO_NAME:-$(basename "$TARGET_DIR")}"
