# GitHub CLI Setup & Authentication

Reference for preparing the environment before running repo operations.

## 1. Install the GitHub CLI (`gh`)

- macOS: `brew install gh`
- Debian/Ubuntu: `sudo apt install gh` (or use the official apt repo)
- Other platforms: https://github.com/cli/cli#installation

Verify: `gh --version`

## 2. Log in (device / web flow)

The device flow works without pasting any token and is the recommended path for
interactive use:

```bash
gh auth login --hostname github.com --git-protocol ssh --web --skip-ssh-key
```

Behavior to expect:
- It prints a **one-time code** (e.g. `XXXX-XXXX`) and a URL
  `https://github.com/login/device`.
- The command only starts polling once it is told to open the browser. When
  running non-interactively, pipe a newline so it proceeds to polling:

  ```bash
  printf '\n' | gh auth login --hostname github.com --git-protocol ssh --skip-ssh-key
  ```

- Give the user the code and URL; the command completes once they authorize.
- Confirm with `gh auth status`.

## 3. Alternative auth methods

- **Token (non-interactive / CI):**
  `echo "<TOKEN>" | gh auth login --with-scopes repo` or set `GH_TOKEN`.
- **HTTPS credential helper:** `gh auth login --git-protocol https`.

## 4. SSH keys

Check whether the local key is already registered with GitHub:

```bash
ssh -o StrictHostKeyChecking=accept-new -T git@github.com
# Expected: "Hi <user>! You've successfully authenticated..."
```

List keys already on the account: `gh api user/keys --jq '.[].key'`
Add a public key: `gh ssh-key add <path/to/key.pub> -t "device-label"`

If SSH auth fails, fall back to HTTPS protocol for the remote.

## 5. Identity configuration (git, not gh)

```bash
git config --global user.name  "<display name>"
git config --global user.email "<email>"
```

Never hard-code these values into scripts or committed files - read or set them
at runtime from the environment.
