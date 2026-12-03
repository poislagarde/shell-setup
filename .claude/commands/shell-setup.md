# Shell Setup

Set up a fresh macOS or Linux machine with my shell environment. Linux means
Arch-based (pacman plus an AUR helper such as `yay`), as on Omarchy.

Run each section in order. Pause and report after each section completes so I can verify before continuing.

Check the platform first (`uname`). Parts marked **macOS** or **Linux** apply to
that platform only; everything else applies to both. On Linux, `sudo` needs a
password the agent can't type: hand `sudo`, `yay` and `chsh` commands to the
user to run in a terminal, then verify their result.

## 1. Install Homebrew

**macOS.** On Linux, skip §1–§2: pacman, the AUR and mise install everything in §3–§4.

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

After install, put Homebrew ahead of the system directories on PATH for login
shells and the current session. The installer's `/etc/paths.d/homebrew` alone
puts it after `/bin`. `~/.zprofile` is installer-owned (§14), so append the line
only if it's missing:

```bash
grep -qxF 'eval "$(/opt/homebrew/bin/brew shellenv)"' ~/.zprofile 2>/dev/null ||
  printf '\n%s\n' 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

## 2. Add Homebrew Taps

```bash
brew tap auth0/auth0-cli
```

## 3. Install Homebrew Formulae

Install the core tools I use (skip transitive dependencies — the package manager resolves those).

**macOS:**

```bash
brew install \
  autojump \
  auth0 \
  bfg \
  ffmpeg \
  gh \
  go \
  jq \
  libpq \
  nvm \
  pipx \
  python \
  railway \
  rust \
  yt-dlp
```

**Linux:** the same tools from pacman and the AUR, plus `zsh` (§5 needs it).
`auth0` and `railway` have no Arch package, so mise installs them. `libpq` is
`postgresql-libs`; `nvm` comes from its own installer in §6. Install
`github-cli` too unless `gh` is already on PATH (Omarchy ships it through
mise).

```bash
sudo pacman -S --needed ffmpeg go jq postgresql-libs python python-pipx rust yt-dlp zsh
yay -S --needed autojump bfg
mise use -g github:auth0/auth0-cli@latest railway@latest
```

## 4. Install Homebrew Casks

**macOS:**

```bash
brew install --cask \
  font-symbols-only-nerd-font \
  gcloud-cli \
  ghostty \
  sanesidebuttons \
  session-manager-plugin
```

`font-symbols-only-nerd-font` provides the Nerd Font icon glyphs;
`ghostty/config` lists it as a
`font-family` fallback after JetBrains Mono, so those glyphs render at
single-cell width without changing the text font. (The git-branch glyph is
drawn by Ghostty natively and needs no font.)

Ghostty needs Full Disk Access to read history files under protected directories. Open the pane and let the user add `/Applications/Ghostty.app`:

```bash
open "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles"
```

**Linux:** `sanesidebuttons` and Full Disk Access are macOS-only; skip them.
The AUR `aws-session-manager-plugin` pulls in AWS CLI v1 at `/usr/bin/aws` as a
dependency; §10's v2 in `/usr/local/bin` comes first on PATH.

```bash
sudo pacman -S --needed ghostty ttf-nerd-fonts-symbols
yay -S --needed google-cloud-cli aws-session-manager-plugin
```

## 5. Install Oh My Zsh

**macOS:**

```bash
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

**Linux:** stop the installer from switching the login shell or starting zsh
mid-bootstrap. Switching the login shell (`chsh -s "$(command -v zsh)"`) is the
user's call; offer it after §9.

```bash
RUNZSH=no CHSH=no sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

## 6. Set Up NVM with ~/.nvm

This is critical: NVM must store node versions in `~/.nvm` (not the Homebrew cellar) so that `brew upgrade nvm` does not wipe installed node versions or global packages.

```bash
mkdir -p ~/.nvm
```

The Oh My Zsh `nvm` plugin handles sourcing `nvm.sh` automatically.

**Linux:** there is no `nvm` formula. Install nvm itself into `~/.nvm` with its
own installer; `PROFILE=/dev/null` keeps it out of the shell rc files (§9 loads
it). `nvm.sh` and `nvm-exec` are then regular files, so skip the symlink check
below.

```bash
tag=$(gh api repos/nvm-sh/nvm/releases/latest --jq .tag_name)
curl -fsSL "https://raw.githubusercontent.com/nvm-sh/nvm/$tag/install.sh" |
  NVM_DIR="$HOME/.nvm" PROFILE=/dev/null bash
```

**macOS:** symlinks from `~/.nvm/nvm.sh` and `~/.nvm/nvm-exec` into the Homebrew cellar are created by the `nvm` formula — verify they exist:

```bash
ls -la ~/.nvm/nvm.sh ~/.nvm/nvm-exec
```

If the symlinks are missing, create them:

```bash
ln -sf "$(brew --prefix nvm)/nvm.sh" ~/.nvm/nvm.sh
ln -sf "$(brew --prefix nvm)/nvm-exec" ~/.nvm/nvm-exec
```

## 7. Install Node via NVM

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"

nvm install --lts
nvm alias default lts/*
```

## 8. Install Global CLI Packages

Claude Code, via the **native installer** (not npm):

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

It installs to `~/.local/bin/claude` (a symlink into
`~/.local/share/claude/versions/`), which lands on PATH via the zshrc managed
block (§9) and `~/.zprofile` (§14). If a fresh machine somehow has an npm copy, remove it
(`npm uninstall -g @anthropic-ai/claude-code`) so PATH can't pick it up.

Codex CLI, likewise via its **native installer** (not the Homebrew cask):

```bash
curl -fsSL https://chatgpt.com/codex/install.sh | sh
```

It installs to `~/.codex/packages/standalone/` with a `~/.local/bin/codex`
symlink — which §14's PATH line already covers — and self-updates via
`codex update`.
The package is self-contained (it bundles its own `rg` search binary). If
the machine has a Homebrew cask or npm copy, remove it
(`brew uninstall --cask codex` / `npm uninstall -g @openai/codex`) so PATH
can't pick it up.

Where mise already provides `claude` or `codex` (Omarchy does), keep mise's copy
and skip that native installer: mise also updates it, and a second copy in
`~/.local/bin` would sit behind mise's on PATH anyway.

npm globals:

```bash
npm install -g vercel
```

(corepack and npm ship with node)

pipx tools (pipx itself comes from §3):

```bash
pipx install claude-swap   # provides `cswap` — switch between logged-in Claude Code accounts
```

After install, register accounts once: log into Claude Code, then run `cswap --add-account` (repeat per account). Switch with `cswap --switch` / `cswap --switch-to <n|email>` or the `cswap --tui` menu; `cswap --list` shows registered accounts. The account credentials live in cswap's own machine-local vault (not in this repo), so they must be re-registered on a fresh machine — restart Claude Code after switching to pick up the new token.

## 9. Append the managed block to ~/.zshrc

The `~/.zshrc` content lives in this repo at `zsh/zshrc`. Rather than
overwriting `~/.zshrc` (which would clobber whatever Oh My Zsh's installer just
wrote, plus any machine-local additions), append a **managed block** delimited
by marker comments whose sole content is a `source` line pointing at this
checkout's `zsh/zshrc` — so a later `git pull` of this repo updates the live
shell with no reinstall. The absolute checkout path is rendered into
`~/.zshrc` at bootstrap time; it must never be hardcoded in this repo. On
re-run, the old block is stripped and re-appended — so running this section
multiple times leaves the file in the same state as running it once
(idempotent).

Run from the root of this repo:

```bash
touch ~/.zshrc

# First-run backup: preserve the pre-shell-setup zshrc once. Subsequent runs
# (which already have the marker) are a no-op and won't overwrite the backup.
if ! grep -q '^# >>> shell-setup managed >>>$' ~/.zshrc \
   && [ ! -f ~/.zshrc.pre-shell-setup ]; then
  cp ~/.zshrc ~/.zshrc.pre-shell-setup
fi

# Strip any prior managed block (no-op if absent). `-i.bak` works with both
# BSD (macOS) and GNU (Linux) sed.
sed -i.bak '/^# >>> shell-setup managed >>>$/,/^# <<< shell-setup managed <<<$/d' ~/.zshrc &&
  rm -f ~/.zshrc.bak

# Trim any trailing blank lines left behind by the strip (or pre-existing in
# the file). Keeps the separator below at exactly one blank line across reruns.
while [ -s ~/.zshrc ] && [ -z "$(tail -n 1 ~/.zshrc)" ]; do
  sed -i.bak -e '$d' ~/.zshrc && rm -f ~/.zshrc.bak
done

# Append the managed block: a single source line pointing at this checkout.
{
  printf '\n# >>> shell-setup managed >>>\n'
  printf '# Sourced from the shell-setup checkout so `git pull` there updates this shell.\n'
  printf 'source "%s/zsh/zshrc"\n' "$PWD"
  printf '# <<< shell-setup managed <<<\n'
} >> ~/.zshrc
```

The sourced `zsh/zshrc` sets up Oh My Zsh (theme + shell-setup's required plugins),
points `NVM_DIR` at `~/.nvm`, activates mise where it's installed, wires Homebrew + user site-functions completions
onto `fpath`, the PATH, the `awsenv <profile>` AWS SSO helper, the
`claude` alias. Keyboard tweaks: `^U` → `backward-kill-line` (macOS
Cmd+Backspace semantics), Shift+Enter (Ghostty's CSI 13;2u) as a literal
newline, no-ops in bare shells for herdr's pane chords, and a precmd that
re-asserts a blinking thin-bar cursor. Ghostty shells stay plain until `herdr`
is run.

Because the managed block lives at the end of `~/.zshrc`, the sourced file's
scalar assignments (theme, `DISABLE_AUTO_TITLE`, etc.) win over anything
earlier in the file (zsh reads top-to-bottom, last assignment wins). The
`plugins` array is treated specially: `zsh/zshrc` uses
`plugins+=(git nvm autojump golang)` plus `typeset -U plugins` so any plugins
the user enabled earlier in their zshrc are preserved and merged with
shell-setup's required ones (de-duplicated). The re-`source $ZSH/oh-my-zsh.sh`
inside it re-runs OMZ with the merged plugin list so the additions actually
load.

> **Note:** edit zsh config only in the repo's `zsh/zshrc` — `~/.zshrc`
> sources it, so changes take effect on the next shell (or `source ~/.zshrc`).
> Machine-local additions belong in `~/.zshrc` outside the markers, never
> between them. See `AGENTS.md`.

Machine-local environment settings go in `~/.config/shell-setup/local-env.sh`,
which `zsh/zshrc` sources after its own exports and the herdr project launcher
sources too, so keep it POSIX sh. Set `PROJECTS_DIR` there. Where Zed isn't
installed (e.g. on Linux), also override the zshrc's `EDITOR="zed --wait"`. If
the file doesn't exist, ask the user for both values and create it, e.g.:

```sh
# Machine-local shell settings (not tracked in shell-setup). Sourced by zsh and
# by herdr's project launcher, so keep it POSIX sh.
export PROJECTS_DIR="$HOME/path/to/projects"
export EDITOR="nvim"   # Omarchy: "omarchy-launch-editor --inline"
```

**Linux:** Ghostty and herdr start `$SHELL`, so none of the above loads until
zsh is the login shell and the desktop session has picked it up. Check both:

```bash
getent passwd "$USER" | cut -d: -f7                  # login shell
systemctl --user show-environment | grep '^SHELL='   # what new terminals start
```

If the login shell isn't zsh, offer to switch it and hand the user:

```bash
chsh -s "$(command -v zsh)"
```

If the session's `SHELL` still isn't zsh, ask the user to reboot before
continuing. The session keeps the `SHELL` it logged in with, and a quick
log-out-and-in can leave systemd's user manager running with the old value.

## 10. Install AWS CLI

Use AWS's official installer (not Homebrew or a distro package — AWS does not maintain third-party repositories). Reference: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html

**macOS:**

```bash
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
rm AWSCLIV2.pkg
```

**Linux:** download and unpack the official zip in a fresh directory, then hand
the user the `sudo …/aws/install` line; it installs to `/usr/local/aws-cli`
with `aws` in `/usr/local/bin`.

```bash
d=$(mktemp -d)
curl -fsSL "https://awscli.amazonaws.com/awscli-exe-linux-$(uname -m).zip" -o "$d/awscliv2.zip"
unzip -q "$d/awscliv2.zip" -d "$d"
echo "Run: sudo $d/aws/install"
```

Only after the user reports the install finished, remove the download:

```bash
rm -rf "$d"
```

Verify:

```bash
which aws    # expect /usr/local/bin/aws
aws --version
```

## 11. Configure AWS CLI Profiles

Set up three SSO profiles sharing one SSO session:

- `prod` — read-only role on the production account
- `prod-admin` — admin role on the production account (used explicitly via `--profile prod-admin`)
- `dev` — admin role on the development account

Use the AWS CLI's built-in interactive commands rather than constructing `~/.aws/config` directly. `aws configure sso-session` creates the shared session; `aws configure sso --profile <name>` opens the browser, lets the user pick the actual account and role from what their SSO directory exposes, and writes the profile.

Because the flow is interactive and opens a browser, run it in a separate Terminal window. The wrapper script signals completion by touching `/tmp/aws-sso-setup-done` only on success (any earlier failure leaves the marker absent, so the agent will not proceed).

### Step 1: Write the wrapper script

```bash
cat > /tmp/aws-sso-setup.sh <<'SCRIPT'
#!/bin/bash
set -e
MARKER=/tmp/aws-sso-setup-done
rm -f "$MARKER"

echo "==============================================="
echo " AWS SSO Setup"
echo "==============================================="
echo
echo "This will configure three SSO profiles sharing one SSO session:"
echo "  - prod       (read-only role on the prod account)"
echo "  - prod-admin (admin role on the prod account)"
echo "  - dev        (admin role on the dev account)"
echo
echo "You will be prompted for the SSO start URL and region, then the"
echo "browser will open three times — once per profile — so you can pick"
echo "the account and role for each."
echo
read -r -p "Press Enter to start... "

echo
echo "--- Step 1/4: Configure the shared SSO session ---"
echo "Suggested session name: work"
aws configure sso-session

echo
echo "--- Step 2/4: Configure profile 'prod' (read-only role on prod account) ---"
aws configure sso --profile prod

echo
echo "--- Step 3/4: Configure profile 'prod-admin' (admin role on prod account) ---"
aws configure sso --profile prod-admin

echo
echo "--- Step 4/4: Configure profile 'dev' (admin role on dev account) ---"
aws configure sso --profile dev

echo
echo "All three profiles configured successfully."
touch "$MARKER"
echo "(You can close this window.)"
sleep 3
SCRIPT
chmod +x /tmp/aws-sso-setup.sh
```

### Step 2: Launch the script in a new Terminal window

**macOS:**

```bash
rm -f /tmp/aws-sso-setup-done
osascript \
  -e 'tell application "Terminal" to do script "/tmp/aws-sso-setup.sh"' \
  -e 'tell application "Terminal" to activate'
```

**Linux:** open the default terminal with `xdg-terminal-exec` (Omarchy and
most desktops provide it; otherwise start any terminal emulator on the script).

```bash
rm -f /tmp/aws-sso-setup-done
setsid -f xdg-terminal-exec /tmp/aws-sso-setup.sh >/dev/null 2>&1
```

### Step 3: Wait for the completion marker

The user will be answering CLI prompts and completing browser-based SSO logins for each profile — this typically takes 5–15 minutes. Run the wait in the background (do not use a foreground Bash call — its 2-minute default and 10-minute max timeout are both too short).

```bash
until [ -f /tmp/aws-sso-setup-done ]; do sleep 2; done && echo "AWS SSO setup completed"
```

If no completion notification arrives after ~20 minutes, check in with the user about whether they hit an error in the other window.

### Step 4: Verify and clean up

```bash
aws configure list-profiles
rm -f /tmp/aws-sso-setup.sh /tmp/aws-sso-setup-done
```

`aws configure list-profiles` should show `prod`, `prod-admin`, and `dev` (plus any pre-existing profiles).

> **Note:** The `awsenv` function in `~/.zshrc` (section 9) takes a profile name as its argument (`awsenv dev`, `awsenv prod`, `awsenv prod-admin`). The wrapper script creates those three profile names, so the function works with any of them as long as the script ran cleanly.

## 12. Configure Git

```bash
git config --global alias.up 'pull --rebase --autostash'
```

## 13. Install `git-mux`

[`git-mux`](https://github.com/poislagarde/git-mux) runs a git command across every repo in a directory **serially with per-host SSH connection multiplexing** (one shared connection per server), so a bulk `git mux pull` doesn't trip a host's connection-rate throttle the way many parallel pulls do. Works for any SSH git host, not just GitHub.

Clone the repo and run its installer (symlinks the script to `~/.local/bin/git-mux`, already on PATH from section 9). The installer ships but does not auto-install the zsh completion, so symlink it into the site-functions dir (on `fpath` from section 9) to enable it:

```bash
mkdir -p ~/repos
[ -d ~/repos/git-mux ] || git clone git@github.com:poislagarde/git-mux.git ~/repos/git-mux
~/repos/git-mux/install.sh
mkdir -p ~/.local/share/zsh/site-functions
ln -sf ~/repos/git-mux/completions/_git-mux ~/.local/share/zsh/site-functions/_git-mux
rm -f ~/.zcompdump*
```

Without a GitHub SSH key on the machine, clone over HTTPS instead
(`https://github.com/poislagarde/git-mux.git`).

The `_git-mux` completion delegates to git's own command completion (so `git mux sw<TAB>` expands to `git mux switch`) and additionally completes git-mux's own flags. Open a fresh shell to pick it up.

> **Note:** The `~/.local/share/zsh/site-functions` line in `~/.zshrc` must come **before** `compinit` for the `_git-mux` completion to load. Section 9 already places it correctly.

Verify from a directory of repos: `git mux -n pull` lists the repos and the plan. (`git mux --help` won't work — git intercepts `--help` to look for a man page — so use `git-mux --help` directly.)

## 14. Ensure the ~/.zprofile PATH line

This is what puts `~/.local/bin` on PATH for login shells, covering the pipx
tools plus `claude`, `codex`, and `git-mux`. `~/.zprofile` is installer-owned
territory — pipx writes its own PATH line there, and other installers may add
marker-delimited blocks of their own — so append only if the line isn't already
present, and never overwrite the file. pipx's own line usually has the same
effect already; if a login shell (`zsh -l`) puts `~/.local/bin` on PATH, skip
this step rather than adding a duplicate.

```bash
# pipx
export PATH="$PATH:$HOME/.local/bin"
```

## 15. Restore Claude Code Configuration

Deep-copy this repo's `.claude/` into `~/.claude/` — except this bootstrap command itself (`commands/shell-setup.md`), which is run one-time from this repo (a project-scoped `/shell-setup`) and is never needed as a global command. For `settings.json` specifically, recursively merge so existing keys are preserved and this repo's values win on conflict (everything else is overwritten by this repo's copy; files already in `~/.claude/` that don't exist in the repo are left alone).

The merged `settings.json` includes hooks pointing at `~/.shell-setup/` — `worktree-register.py` for deferred Herdr registration (§18), and `worktree-guard.py`, which refuses `git worktree add` into `/tmp` or `$TMPDIR` and `git worktree remove` of a checkout an open herdr space uses (linked below). Complete those symlinks before starting a new assistant session.

Run from the root of this repo:

```bash
mkdir -p ~/.claude ~/.codex

# Both assistants' hook files may hold hooks this repo doesn't track (a local
# integration registering its own PostToolUse, say), so neither may be copied
# over wholesale — and `jq -s '.[0] * .[1]'` is no better, since it merges
# objects recursively but REPLACES arrays, dropping those hooks the moment this
# repo registers the same event. Upsert per event instead: entries whose command
# runs out of ~/.shell-setup are this repo's and get replaced, all other entries
# are kept, and events the repo says nothing about are left alone. Every other
# key merges with the repo winning. Re-running replaces the same entries again,
# so it stays idempotent.
merge_hooks() {   # merge_hooks <live file> <repo file>
  [ -f "$2" ] || return 0
  if [ ! -f "$1" ]; then cp "$2" "$1"; return 0; fi
  tmp=$(mktemp)
  jq -s '
    def ours: (.command // "") | test("shell-setup");
    def drop_ours: map(.hooks |= map(select(ours | not)))
                 | map(select((.hooks | length) > 0));
    .[0] as $live | .[1] as $repo |
    ($live * ($repo | del(.hooks)))
    + { hooks: (($live.hooks // {}) + (($repo.hooks // {}) | with_entries(
          .key as $event
          | .value = ((($live.hooks[$event] // []) | drop_ours) + .value)
        ))) }
  ' "$1" "$2" > "$tmp" && mv "$tmp" "$1"
}

# 1. Claude Code settings.
merge_hooks ~/.claude/settings.json .claude/settings.json

# 2. Copy everything else, overwriting on conflict but preserving files in
#    ~/.claude that aren't in the repo (no --delete). Exclude the bootstrap
#    command itself — `shell-setup.md` runs one-time from this repo, so it
#    must not be installed as a global ~/.claude command — and the statusline
#    script and visual-work instruction, which are symlinked below instead.
rsync -av --exclude='settings.json' --exclude='commands/shell-setup.md' \
  --exclude='statusline-command.sh' --exclude='show-visual-work.md' \
  .claude/ ~/.claude/

# 3. Symlink the statusline script into place (one file, no repo/home drift).
ln -sf "$PWD/.claude/statusline-command.sh" ~/.claude/statusline-command.sh

# 3a. Both assistants' PreToolUse hook that keeps worktrees out of directories
#     macOS empties automatically.
mkdir -p ~/.shell-setup
ln -sfn "$PWD/assistants/worktree-guard.py" ~/.shell-setup/worktree-guard.py

# 3b. Global instruction to show visual work with the show-your-work tools.
#     Import it from ~/.claude/CLAUDE.md, which stays a regular file so
#     personal instructions never land in this public repo. Needed because
#     Claude Code drops the plugin's own prompt line for organization accounts.
ln -sf "$PWD/.claude/show-visual-work.md" ~/.claude/show-visual-work.md
grep -qxF '@~/.claude/show-visual-work.md' ~/.claude/CLAUDE.md 2>/dev/null ||
  printf '%s\n' '@~/.claude/show-visual-work.md' >> ~/.claude/CLAUDE.md

# 4. Codex CLI counterpart: install the hooks (the Codex-side equivalent of the
#    Claude hooks above; both point at scripts symlinked here and in §18). Codex requires
#    you to TRUST each hook before it runs, keyed by a hash of the entry — so
#    review and trust new or changed entries with /hooks on your first `codex`
#    run after this. Do not bypass hook trust.
merge_hooks ~/.codex/hooks.json .codex/hooks.json

# 5. Codex settings: merge the tracked top-level defaults and [tui] block into
#    ~/.codex/config.toml. Preserve all other machine-local settings.
touch ~/.codex/config.toml

# Replace or add each tracked root-level scalar before the first TOML table.
while IFS= read -r assignment; do
  case "$assignment" in
    ''|'#'*) continue ;;
  esac
  key=${assignment%% *}
  tmp=$(mktemp)
  awk -v key="$key" -v assignment="$assignment" '
    BEGIN { in_root = 1; replaced = 0 }
    in_root && /^[[:space:]]*\[/ {
      if (!replaced) print assignment
      in_root = 0
    }
    in_root && $0 ~ ("^" key "[[:space:]]*=") {
      if (!replaced) print assignment
      replaced = 1
      next
    }
    { print }
    END {
      if (in_root && !replaced) print assignment
    }
  ' ~/.codex/config.toml > "$tmp" && mv "$tmp" ~/.codex/config.toml
done < .codex/config-defaults.toml

# The native footer shows context used, model/reasoning, PR number, weekly
# limit, and 5h limit.
if ! grep -q '^\[tui\]' ~/.codex/config.toml; then
  cat .codex/config-tui.toml >> ~/.codex/config.toml
else
  echo "~/.codex/config.toml already has a [tui] section — reconcile it with .codex/config-tui.toml by hand."
fi

# 6. Codex feature flag: hooks.json is inert unless [features].hooks is on.
#    Set the key inside an existing [features] table (replacing the deprecated
#    `codex_hooks` spelling of it), or append the tracked block. Every other
#    feature flag in that table is left as it is.
if grep -q '^\[features\]' ~/.codex/config.toml; then
  tmp=$(mktemp)
  awk '
    /^\[features\]/ { in_f = 1; print; next }
    in_f && /^[[:space:]]*\[/ {
      if (!done) { print "hooks = true"; done = 1 }
      in_f = 0
    }
    in_f && /^[[:space:]]*(codex_)?hooks[[:space:]]*=/ {
      if (!done) { print "hooks = true"; done = 1 }
      next
    }
    { print }
    END { if (in_f && !done) print "hooks = true" }
  ' ~/.codex/config.toml > "$tmp" && mv "$tmp" ~/.codex/config.toml
else
  cat .codex/config-features.toml >> ~/.codex/config.toml
fi
```

## 16. Restore Ghostty Configuration

**macOS:** symlink this repo's Ghostty config into `~/.config/ghostty/` — a **symlink,
not a copy**, so the live file and the repo file are one file and can never
drift (see AGENTS.md). Replaces any prior config.

Run from the root of this repo:

```bash
mkdir -p ~/.config/ghostty
ln -sfn "$(pwd)/ghostty/config" ~/.config/ghostty/config
```

Verify it parses:

```bash
/Applications/Ghostty.app/Contents/MacOS/ghostty +validate-config --config-file=~/.config/ghostty/config
```

Reload a running Ghostty with `⌘⇧,` to pick up the new config.

**macOS:** for the top-right quick terminal, build Ghostty 1.3.1 with the pinned patch in
this repo. Install Zig 0.15.2 and gettext, select Xcode, and install its Metal
Toolchain if missing. From the repo root, run:

```bash
ghostty/build-top-right.sh
```

The script prints the staged app path. After Ghostty is fully quit, run
`ghostty/install-top-right.sh /path/to/Ghostty.app` with that path, then reopen
Ghostty. The installer checks the build and saves the current app under
`~/.local/share/shell-setup/ghostty-backups/`. Verify the quick terminal slides
down at the right edge on each display. The local build has an ad-hoc
signature: grant Ghostty Accessibility and Full Disk Access again if macOS
requests them. Rebuild and reinstall the patch after updating Ghostty.

**Linux:** keep the existing `~/.config/ghostty/config` (a distro default such
as Omarchy's supplies the theme, font and Wayland settings) and append a
**managed block** that loads this repo's config, then `ghostty/linux.conf`.
Ghostty reads `config-file` includes after the file's own settings and after
command-line flags, so the repo config wins over both. Re-running replaces the
block.

`ghostty/config` sets `initial-window = false` for the macOS quick-terminal
workflow; on Linux that would leave every direct launch (`xdg-terminal-exec`,
`ghostty -e`, Omarchy's terminal bindings) without a window, so
`ghostty/linux.conf` sets it back to `true`. Ghostty's D-Bus service, which the
desktop launcher, `ghostty +new-window` and `ghostty +toggle-quick-terminal`
start, must stay windowless or a launcher start opens two windows: a systemd
drop-in adds `--config-file=…/linux-service.conf` (`initial-window = false`) to
its command line, and a command-line config file loads after every include.
Run from the root of this repo:

```bash
mkdir -p ~/.config/ghostty
touch ~/.config/ghostty/config
[ -f ~/.config/ghostty/config.pre-shell-setup ] ||
  cp ~/.config/ghostty/config ~/.config/ghostty/config.pre-shell-setup
sed -i.bak '/^# >>> shell-setup managed >>>$/,/^# <<< shell-setup managed <<<$/d' ~/.config/ghostty/config &&
  rm -f ~/.config/ghostty/config.bak
{
  printf '\n# >>> shell-setup managed >>>\n'
  printf 'config-file = "%s/ghostty/config"\n' "$PWD"
  printf 'config-file = "%s/ghostty/linux.conf"\n' "$PWD"
  printf '%s\n' 'config-file = ?"~/.config/ghostty/local.conf"'
  printf '# <<< shell-setup managed <<<\n'
} >> ~/.config/ghostty/config
ghostty +validate-config

# Keep Ghostty's D-Bus service windowless.
mkdir -p ~/.shell-setup ~/.config/systemd/user/app-com.mitchellh.ghostty.service.d
ln -sfn "$PWD/ghostty/linux-service.conf" ~/.shell-setup/ghostty-service.conf
ln -sfn "$PWD/ghostty/linux-service-override.conf" \
  ~/.config/systemd/user/app-com.mitchellh.ghostty.service.d/shell-setup.conf
systemctl --user daemon-reload
```

A running Ghostty service keeps its old command line until it restarts:
`systemctl --user restart app-com.mitchellh.ghostty.service` closes its windows.

The block loads the optional `~/.config/ghostty/local.conf` last, for
machine-local overrides of the repo config. For example, `font-size = 9`
matches Omarchy's other apps where the repo's `font-size = 12` doesn't. The
file stays outside this repo. Don't set `initial-window` there; `linux.conf`
and the service override own it.

On Omarchy, §20 makes Ghostty the default terminal (Super + Return, the Quake
console and Omarchy's TUI launchers).
Reload a running Ghostty with `ctrl+shift+,`. Under Hyprland, the config's
`super+…` chords go to the window manager, not Ghostty. The top-right quick
terminal build above is macOS-only.

## 17. Remove an Earlier tmux Setup

This repo no longer sets up tmux. Where an earlier version of this step
installed it, remove everything it left: the tmux-only assistant hooks (they
would fail on every Claude Code and Codex event once their scripts are gone),
the launchd agent that kept a tmux server running, tmux itself, the links into
this repo's former `tmux/` directory, and tmux's plugins and saved sessions.
Each command does nothing where its target is absent, so run the block on every
machine, Linux included.

**macOS:** booting out the agent stops the tmux server and everything running
in it.

Run from the root of this repo:

```bash
# 1. The tmux-only assistant hooks (assistant-resurrect/, assistant-activity/),
#    dropping events they leave empty. Every other hook is kept.
strip_tmux_hooks() {   # strip_tmux_hooks <live hooks file>
  jq -e '.hooks' "$1" >/dev/null 2>&1 || return 0
  tmp=$(mktemp)
  jq '.hooks |= (with_entries(.value |= (map(.hooks |= map(select((.command // "")
        | test("assistant-(resurrect|activity)/") | not)))
        | map(select((.hooks | length) > 0))))
      | with_entries(select((.value | length) > 0)))' "$1" > "$tmp" && mv "$tmp" "$1"
}
strip_tmux_hooks ~/.claude/settings.json
strip_tmux_hooks ~/.codex/hooks.json

# 2. macOS: the launchd agent (stopping the server it owns), then tmux.
if [ "$(uname)" = Darwin ]; then
  launchctl bootout gui/$(id -u)/local.shell-setup.tmux-server 2>/dev/null
  rm -f ~/Library/LaunchAgents/local.shell-setup.tmux-server.plist
  if brew list tmux >/dev/null 2>&1; then brew uninstall tmux; fi
fi

# 3. Links into this repo's former tmux/ directory.
for link in ~/.tmux.conf ~/.shell-setup/pane-border-format.conf \
  ~/.shell-setup/status-refresh.sh ~/.shell-setup/tmux-persistence.sh \
  ~/.shell-setup/tmux-server-agent.sh ~/.shell-setup/assistant-resurrect \
  ~/.shell-setup/assistant-activity; do
  case "$(readlink "$link" 2>/dev/null)" in
    "$PWD"/tmux/*) rm -f "$link" ;;
  esac
done

# 4. tmux's plugins (TPM, tmux-resurrect) and saved sessions.
rm -rf ~/.tmux "${XDG_DATA_HOME:-$HOME/.local/share}/tmux" \
  "${XDG_STATE_HOME:-$HOME/.local/state}/tmux-persistence"
```

## 18. Restore herdr Configuration

Install herdr with its native installer (`~/.local/bin/herdr`, updated with
`herdr update`), then symlink the config and the Claude launcher — symlinks,
not copies, same reasoning as §16. Check its keybinds against Ghostty and
OS-level shortcuts.

```bash
command -v herdr >/dev/null || curl -fsSL https://herdr.dev/install.sh | sh
mkdir -p ~/.config/herdr ~/.shell-setup
ln -sfn "$(pwd)/herdr/config.toml" ~/.config/herdr/config.toml
ln -sfn "$(pwd)/herdr/claude-pane.sh" ~/.shell-setup/claude-pane.sh
ln -sfn "$(pwd)/herdr/claude-detection-overlay.sh" ~/.shell-setup/herdr-claude-detection.sh
if [ "$(uname)" = Darwin ]; then
  sed "s|__HOME__|$HOME|g" herdr/local.shell-setup.herdr-claude-detection.plist \
    > ~/Library/LaunchAgents/local.shell-setup.herdr-claude-detection.plist
  launchctl bootout gui/$(id -u)/local.shell-setup.herdr-claude-detection 2>/dev/null || true
  launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.shell-setup.herdr-claude-detection.plist
else
  # systemd user units: the .path unit watches what the plist's WatchPaths do.
  systemctl --user link "$(pwd)/herdr/local.shell-setup.herdr-claude-detection.service" \
    "$(pwd)/herdr/local.shell-setup.herdr-claude-detection.path"
  systemctl --user daemon-reload
  systemctl --user enable --now local.shell-setup.herdr-claude-detection.path
  systemctl --user start local.shell-setup.herdr-claude-detection.service
fi
herdr integration install claude
herdr integration install codex
herdr plugin install poislagarde/herdr-branch-labels \
  --ref "$(cat herdr/branch-labels.ref)" --yes
branch_labels_config_dir="$(herdr plugin config-dir poislagarde.branch-labels)"
ln -sfn "$(pwd)/herdr/branch-labels.json" "$branch_labels_config_dir/config.json"
herdr plugin install poislagarde/herdr-last-workspace \
  --ref "$(cat herdr/last-workspace.ref)" --yes
python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ is required for the worktree plugins"'
herdr plugin install poislagarde/herdr-worktree-cleanup \
  --ref "$(cat herdr/worktree-cleanup.ref)" --yes || exit 1
ln -sfn "$(pwd)/herdr/worktree-register.py" ~/.shell-setup/worktree-register.py
worktree_repositories_file="${XDG_CONFIG_HOME:-$HOME/.config}/herdr/worktree-repositories.txt"
if [ -f "$worktree_repositories_file" ]; then
  while IFS= read -r checkout || [ -n "$checkout" ]; do
    case "$checkout" in ''|\#*) continue ;; esac
    if git -C "$checkout" rev-parse --git-dir >/dev/null 2>&1; then
      python3 ~/.shell-setup/worktree-register.py install "$checkout" || exit 1
    fi
  done < "$worktree_repositories_file"
fi
if [ -f herdr/worktree-cleanup-disposable.gitignore ]; then
  worktree_cleanup_config_dir="$(herdr plugin config-dir poislagarde.worktree-cleanup)"
  ln -sfn "$(pwd)/herdr/worktree-cleanup-disposable.gitignore" "$worktree_cleanup_config_dir/disposable.gitignore"
fi
if herdr plugin install poislagarde/herdr-pr-worktree \
  --ref "$(cat herdr/pr-worktree.ref)" --yes; then
  if [ -L "$HOME/.shell-setup/pr-worktree.py" ] && \
    [ "$(readlink "$HOME/.shell-setup/pr-worktree.py")" = "$(pwd)/herdr/pr-worktree.py" ]; then
    rm "$HOME/.shell-setup/pr-worktree.py"
  fi
fi
herdr plugin install tdi/herdr-worktree-setup \
  --ref "$(cat herdr/worktree-setup.ref)" --yes
worktree_setup_config_dir="$(herdr plugin config-dir tdi.worktree-setup)"
if [ ! -e "$worktree_setup_config_dir/config.toml" ] && [ ! -L "$worktree_setup_config_dir/config.toml" ]; then
  cp herdr/worktree-setup.example.toml "$worktree_setup_config_dir/config.toml"
fi
herdr config check
if herdr status server >/dev/null 2>&1; then
  herdr server reload-config
  herdr plugin action invoke poislagarde.last-workspace.init
  herdr plugin action invoke poislagarde.branch-labels.refresh
  herdr plugin action invoke poislagarde.worktree-cleanup.observe
fi
```

The launcher needs `jq` (§3). If `~/.config/herdr/config.toml` is a regular
file, reconcile its differences into the repo first, then re-symlink. A distro
default (Omarchy ships one) is not drift: back it up as
`config.toml.pre-shell-setup` and link over it. A distro-installed herdr (Omarchy
packages it) satisfies the `command -v herdr` check; update it with the system
package manager instead of `herdr update`.

The Claude Code and Codex integrations add a `SessionStart` hook to
`~/.claude/settings.json` and `~/.codex/hooks.json` that reports each session
to herdr, so after a server restart herdr resumes those panes with
`claude --resume` or `codex resume`. Without them, restored agent panes come
back as plain shells, including those revived by the worktree-cleanup plugin.
§15's hook merge keeps these entries. Trust the new Codex hook with `/hooks` on
the next `codex` run. When `herdr integration status` reports either as
outdated, rerun its install command.

`herdr/claude-detection-overlay.sh` writes herdr's local Claude detection
override, `~/.config/herdr/agent-detection/claude.toml`, from the cached remote
manifest plus the rules in the script. Its extra rule shows a Claude pane idle
with a background shell or Monitor as `working`, so the sidebar circle stays
yellow until the job exits. A local override replaces herdr's manifest
entirely, so the `local.shell-setup.herdr-claude-detection` LaunchAgent (a
systemd path unit of the same name on Linux) reruns
the script whenever herdr refreshes the remote copy. After editing the rules,
run `herdr/tests/claude-detection-test.sh`, then
`~/.shell-setup/herdr-claude-detection.sh`; it reloads herdr's manifests when
the override changes. `herdr agent explain <pane>` names the matched rule.

The PR worktree plugin needs Python 3.11+, Git, and authenticated `gh`
(`gh auth status`). Its source commit is pinned in `herdr/pr-worktree.ref`.
From any space, press `Ctrl+Space`, then `Alt+G`, paste a GitHub PR URL, and press
Enter, or run `herdr plugin action invoke poislagarde.pr-worktree.open`.
The plugin finds a matching repository in the current directory or another open
space in this herdr session, then opens the PR branch beneath that repository's
space. The repository needs a GitHub remote matching the URL; open it in a space
first if it is not already available. Existing worktrees are reused as-is,
preserving local commits and uncommitted changes. A branch with no worktree is
fast-forwarded when it is behind the PR; if it has commits not in the PR, push,
rebase, or rename it before retrying.

The worktree-setup plugin needs Node 18+ on the herdr server's `PATH` and npm
(§7) for installation; individual setup scripts may require another Node version.
Its source commit is pinned in `herdr/worktree-setup.ref`. Bootstrap seeds
`config.toml` in the plugin's configuration directory from
`herdr/worktree-setup.example.toml` only when no local config exists. Keep this
config as a regular local file: repository paths and commands must stay outside
this public repository. Set each project's `path` to its main checkout, using
`~` for the home directory. Steps run inside the new worktree. Keep setup scripts
independent of Herdr by passing `$HERDR_MAIN_REPO` as `--source` and
`$HERDR_WORKTREE` as `--target` in the configured command. The example config
invokes a Node script from the main checkout with those arguments. Configuration
changes apply to the next `worktree.created` event.
Inspect runs with `herdr plugin log list --plugin tdi.worktree-setup`; complete
output is also kept in the plugin's state directory as `setup-*.log`.

The branch-labels plugin builds with Rust/Cargo (§3) and needs Git. Its source
commit is pinned in `herdr/branch-labels.ref`. Symlink `herdr/branch-labels.json`
into the plugin's configuration directory as `config.json`; reconcile an
existing regular file into the repo before replacing it. This checkout's rule strips
`type/YYYY-MM-DD-`; the standalone plugin leaves branch names unchanged until
a regex is configured. Edit `pattern` and `replacement` in the repo JSON using
`fancy-regex` syntax and `$1` or `${name}` capture replacements, then invoke
`herdr plugin action invoke poislagarde.branch-labels.refresh`. See the
[plugin guide](https://github.com/poislagarde/herdr-branch-labels) for regex
examples and refresh rules.

The space-history plugin builds with Rust/Cargo (§3). Its source commit is
pinned in `herdr/last-workspace.ref`; update that file after validating a new
plugin revision, then repeat the install command above. `Alt+Backtick` goes
back through space history; `Alt+Shift+Backtick` goes forward. The plugin tracks
workspace changes independently of pane/tab focus and keeps history per herdr
session. `init` records the current space without changing focus.

The worktree-cleanup plugin needs Python 3.11+ and Git; authenticated `gh`
(`gh auth status`) enables cleanup of finished local branches. Its source commit
is pinned in `herdr/worktree-cleanup.ref`. Closing a linked worktree's space,
including its last shell exiting, removes the checkout if clean and its remaining
files are disposable. Unpushed commits, open PRs, and branches without PRs retain
the local branch. Closed or merged PR branches are deleted only after verifying
their current tip is recoverable from GitHub and no other worktree uses them.
GitHub failures retain the branch without blocking checkout removal. On herdr
startup, a pane whose recorded checkout was deleted gets the checkout recreated
from its recorded branch and its agent session resumed in a replacement pane.

Enroll each repository once to automatically register worktrees created by
ordinary `git worktree add`. Run the installer against its main checkout:

```bash
python3 ~/.shell-setup/worktree-register.py install /path/to/main-checkout
```

Repeat for each repository you want to enroll. The command is safe to rerun;
no Herdr or shell restart is required. To restore enrollment during bootstrap,
keep one absolute checkout path per line in the local-only
`~/.config/herdr/worktree-repositories.txt` (or under `$XDG_CONFIG_HOME`). Blank
lines and `#` comments are ignored. Transfer this local file separately between
machines; never add repository inventories to the public bootstrap.

After enrollment, create worktrees from the Herdr pane whose space should own
them:

```bash
git -C /path/to/main-checkout worktree add -b my-feature /path/to/new-worktree
```

Closing that space checks its registered worktrees across all enrolled
repositories. Worktrees created or opened through Herdr's own worktree commands
are already observed and do not require this Git-hook enrollment. Enrollment
does not register existing worktrees or run cleanup.

The installer keeps `core.hooksPath` and other hooks unchanged. It chains an
existing simple `post-checkout` from `post-checkout.shell-setup-original`, with
its arguments, stdin and exit status preserved. It refuses recognized hook-manager
or filename-dependent scripts, backup conflicts, and relative `core.hooksPath`.
For those cases, add `python3 ~/.shell-setup/worktree-register.py post-checkout
"$@"` through the existing hook manager, preserving its original exit status.
For `git worktree add --no-checkout` or an existing worktree, run this from
the Herdr pane that should own it:

```bash
python3 ~/.shell-setup/worktree-register.py register /path/to/linked-checkout
```

Register it from each space that will use it. A registered worktree stays
protected until all its owner spaces close.

When a sandbox blocks access to Herdr, registration can queue a request if
`~/.local/state/herdr` (or the configured XDG state directory) is writable.
The Claude/Codex tool-completion hooks retry queued registrations. Review and
trust the Codex hook with `/hooks`. To retry due queued requests manually:

```bash
python3 ~/.shell-setup/worktree-register.py drain
```

`register` and `drain` do not clean files. If registration reports an error,
fix the reported context or permissions issue and run `register` again from
the owning Herdr pane.

Configure disposable ignored files in the optional
`herdr/worktree-cleanup-disposable.gitignore`; symlink it as `disposable.gitignore`
under `herdr plugin config-dir poislagarde.worktree-cleanup`. Reconcile an
existing regular file into the repo before replacing it. Patterns use gitignore
syntax, apply only to ignored files, and support protective `!` exceptions.
Ignored symlinks are unlinked without following their targets; hardlinks need
another link outside the deletion set. Without disposal rules, ordinary ignored
files remain protected. Tracked changes, non-ignored untracked files, and
unapproved ignored files keep the checkout; approved ignored files can still be
removed in a partial cleanup. No recovery archives are created.

Other local herdr spaces and panes must no longer use the worktree. Primary
checkouts, protected branches, locked worktrees, and active Git operations are
protected. The plugin rechecks state before deletion, keeps affected data when
checks fail, and reports partial or skipped cleanup with its blockers. Worktree
deletion runs without a timeout.

The `observe` action records live herdr worktree provenance without deleting
files. Startup and space creation/opening also record provenance. Preview a
sweep with `herdr plugin action invoke poislagarde.worktree-cleanup.check-unused`;
run `herdr plugin action invoke poislagarde.worktree-cleanup.clean-unused` to
clean unused recorded worktrees. Open an older unrecorded worktree in herdr once
before including it in a sweep. There is no periodic or startup cleanup.

Inspect decisions with `herdr plugin log list --plugin poislagarde.worktree-cleanup`.
To use notifications instead of removal, set `{"mode":"notify"}` in `config.json`
under `herdr plugin config-dir poislagarde.worktree-cleanup`. Disable automatic
checks with `herdr plugin disable poislagarde.worktree-cleanup`.

## 19. Restore the Karabiner Hyper Key

**macOS only.** Karabiner-Elements doesn't exist on Linux; skip this section.

Caps Lock acts as Hyper (shift+ctrl+option+cmd), a spare modifier for app chords.
Karabiner-Elements is installed from its own installer (https://karabiner-elements.pqrs.org)
and needs its Input Monitoring / driver approvals once in System Settings.
`karabiner.json` holds other rules and device state, so the Hyper rule is
merged, not symlinked:

```bash
[ -f ~/.config/karabiner/karabiner.json ] && karabiner/merge-hyper.sh
```

Karabiner picks the change up on save.

## 20. Adjust Omarchy's Hyprland Defaults

**Linux, Omarchy only.** Skip this section where
`${OMARCHY_PATH:-/usr/share/omarchy}/default/hypr/qconsole.lua` doesn't exist.

`omarchy/qconsole.lua` adjusts Omarchy's Quake console (Super + \`):

- It opens the default shell instead of the default agent, and none when a
  window is moved onto it.
- It spans the full width and 75% of the usable height.
- It is bound to the physical \` key (`code:49`), which dead-key layouts such as
  US International never send as `grave`.

`omarchy/hyper-keys.lua` moves Omarchy's window keys on Super + arrows and
Super + Backspace to Hyper with the same extra modifiers: Hyper + arrows focus,
Hyper + Shift + arrows swap, and so on. Hyper is Caps Lock once §21 has run.

`omarchy/text-keys.lua` gives every app macOS-style text keys, with Super as
Cmd and Alt as Option:

- Alt + ←/→ jump a word, Alt + Shift + ←/→ select a word at a time, and
  Alt + Backspace deletes the previous word. GUI apps get the Ctrl chords;
  terminals get the Alt chords, which Ghostty turns into word jumps (§16) or
  passes on to zsh and the apps in herdr. Browsers lose Alt + ←/→ for
  back/forward.
- Super + ←/→ go to the start or end of the line, Super + ↑/↓ to the start or
  end of the document, and Super + Backspace deletes to the start of the line;
  with Shift, the arrows select. GUI apps get Home/End and Ctrl + Home/End;
  terminals get the Super chords, which Ghostty turns into `^A` / `^E` / `^U`
  (§16) or passes on.
- AltGr acts as Alt with these keys and with ↑/↓, so AltGr + ↑/↓ switch herdr
  spaces. Apps can't see AltGr as a modifier and would get a plain key.

`omarchy/undo-move.lua` binds Super + Shift + Z to undo the last move of a
window to another workspace, such as a Super + Shift + 1..0 slip that pulls the
console's window out. The window returns to the workspace it left; a window
returned to the console or scratchpad reopens it over the workspace that was
showing. One level only.

The console and Hyper modules have to act while Omarchy's defaults load, so a
**managed block** replaces the `require("default.hypr.omarchy")` line in
`~/.config/hypr/hyprland.lua` with lines that wrap it and then load the text
keys and undo modules. Re-running
replaces the block. `omarchy refresh hyprland` resets the file, so run this
section again after one. Run from the root of this repo:

```bash
f=~/.config/hypr/hyprland.lua
[ -f "$f.pre-shell-setup" ] || cp "$f" "$f.pre-shell-setup"
tmp=$(mktemp)
awk -v dir="$PWD/omarchy" '
  /^-- >>> shell-setup managed >>>$/ { inblock = 1; next }
  inblock && /^-- <<< shell-setup managed <<<$/ { inblock = 0; $0 = "require(\"default.hypr.omarchy\")" }
  inblock { next }
  $0 == "require(\"default.hypr.omarchy\")" && !done {
    print "-- >>> shell-setup managed >>>"
    print "-- Omarchy defaults, wrapped by the shell-setup Quake console and Hyper"
    print "-- key changes, then the shell-setup text keys and window-move undo."
    printf "local shell_setup_qconsole = dofile(\"%s/qconsole.lua\")\n", dir
    printf "local shell_setup_hyper_keys = dofile(\"%s/hyper-keys.lua\")\n", dir
    print "shell_setup_qconsole.capture()"
    print "shell_setup_hyper_keys.capture()"
    print "require(\"default.hypr.omarchy\")"
    print "shell_setup_hyper_keys.apply()"
    print "shell_setup_qconsole.apply()"
    printf "dofile(\"%s/text-keys.lua\")\n", dir
    printf "dofile(\"%s/undo-move.lua\")\n", dir
    print "-- <<< shell-setup managed <<<"
    done = 1
    next
  }
  { print }
' "$f" > "$tmp" && cat "$tmp" > "$f" && rm -f "$tmp"
grep -qxF 'shell_setup_qconsole.apply()' "$f" ||
  echo "No require(\"default.hypr.omarchy\") line in $f; wrap it by hand." >&2
hyprctl reload >/dev/null && hyprctl configerrors
```

`hyprctl configerrors` must report nothing, and all six checks must pass. If
one of the first two fails after an Omarchy update, Omarchy changed how
`qconsole.lua` seeds or sizes the console; the console then keeps that part of
Omarchy's default. If the fourth finds a Super chord, Omarchy bound a window key
outside Hyprland's `hl.bind` while its defaults load; move it by hand.

```bash
hyprctl repl 'return qconsole_agent_seeds_removed'   # expect 1
hyprctl repl 'return tostring(qconsole_resized)'     # expect true
hyprctl repl 'return hyper_keys_moved'               # expect 25
hyprctl binds -j | jq '[.[] | select((.modmask / 64 | floor) % 2 == 1) | select(.key | ascii_upcase | IN("LEFT", "RIGHT", "UP", "DOWN", "BACKSPACE")) | select(.description | test("^(Go to|Select to|Delete to line start)") | not)] | length'   # expect 0
hyprctl binds -j | jq '[.[] | select(.description | test("^(Word |Select word |Delete word back|Alt \\+ |Go to |Select to |Delete to line start)"))] | length'   # expect 21
hyprctl binds -j | jq '[.[] | select(.description == "Undo window move")] | length'   # expect 1
```

Make Ghostty Omarchy's default terminal, so Super + Return, the console and
Omarchy's TUI launchers open it (§16 makes Ghostty work for those launches):

```bash
omarchy default terminal ghostty
```

A console that is already open keeps its windows; the shell seeding applies the
next time it is created empty.

Use the Retro 82 theme, with Ghostty's default text in soft white while the
theme is dark. Omarchy renders `omarchy/themed/shell-setup-ghostty.conf.tpl`
into the current theme on every theme change; `ghostty/linux.conf` loads the
result, which loads `ghostty/linux-dark.conf` for dark themes only. That file
loads after `~/.config/ghostty/local.conf`, so a `foreground` there doesn't
override it.

The top bar's text takes the same color. `omarchy/theme-set-bar-text.sh`, a
theme-set hook, reads the `foreground` of `ghostty/linux-dark.conf` and writes
it as `[bar] text` into a **managed block** at the end of
`~/.config/omarchy/shell.toml`; on a light theme it removes the block. The bar
watches that file and layers it over the theme. Other settings in the file,
such as `[font] base-size` from `omarchy display text size`, stay outside the
markers; never edit between them.

When Retro 82 is already active, refresh it instead of setting it again, since
`omarchy theme set` resets the background. Either one runs the hook. Run from
the root of this repo:

```bash
mkdir -p ~/.shell-setup ~/.config/omarchy/themed ~/.config/omarchy/hooks/theme-set.d
ln -sfn "$PWD/ghostty/linux-dark.conf" ~/.shell-setup/ghostty-dark.conf
ln -sfn "$PWD/omarchy/themed/shell-setup-ghostty.conf.tpl" \
  ~/.config/omarchy/themed/shell-setup-ghostty.conf.tpl
ln -sfn "$PWD/omarchy/theme-set-bar-text.sh" \
  ~/.config/omarchy/hooks/theme-set.d/shell-setup-bar-text
if [ "$(omarchy theme current)" = "Retro 82" ]; then
  omarchy theme refresh
else
  omarchy theme set "Retro 82"
fi
omarchy theme current                                # expect Retro 82
ghostty +show-config --changes-only=false | grep '^foreground'   # expect #e4e4e4
grep -A2 '^# >>> shell-setup managed >>>$' ~/.config/omarchy/shell.toml   # expect [bar] text = "#e4e4e4"
```

## 21. Adjust US International Dead Keys

**Linux only.**

`omarchy/dead-keys.XCompose` makes US International's dead keys work like
macOS's U.S. International – PC layout. A dead key accents only the letters that
layout accents: á é í ó ú ý ç, ä ë ï ö ü ÿ, à è ì ò ù, ã ñ õ, and â ê î ô û.
Before any other key, it types its own mark and then that key, so `'` + `m`
gives `'m`. Layouts without dead keys never reach these lines.

`~/.XCompose` holds personal compose sequences, so it stays a regular file. A
**managed block** at its end includes the repo file after the system table,
which lets the repo's lines override that table. Re-running replaces the block.
Run from the root of this repo:

```bash
f=~/.XCompose
if [ -f "$f" ]; then
  [ -f "$f.pre-shell-setup" ] || cp "$f" "$f.pre-shell-setup"
else
  # A user compose file replaces the locale's table unless it includes it.
  printf 'include "%%L"\n' > "$f"
fi
sed -i '/^# >>> shell-setup managed >>>$/,/^# <<< shell-setup managed <<<$/d' "$f"
while [ -s "$f" ] && [ -z "$(tail -n 1 "$f")" ]; do sed -i '$d' "$f"; done
{
  printf '\n# >>> shell-setup managed >>>\n'
  printf 'include "%s/omarchy/dead-keys.XCompose"\n' "$PWD"
  printf '# <<< shell-setup managed <<<\n'
} >> "$f"
```

Where fcitx5 is installed, turn off preedit, its inline preview of a character
being composed, and clear its `Ctrl+Alt+P` preedit toggle, which takes the key
before herdr's Claude Code tab binding. Omarchy owns the rest of
`~/.config/fcitx5/config`, so change only these two settings. Re-running
replaces them; the reload below applies them:

```bash
if command -v fcitx5 >/dev/null; then
  mkdir -p ~/.config/fcitx5 && touch ~/.config/fcitx5/config
  python3 - ~/.config/fcitx5/config <<'EOF'
import sys
path = sys.argv[1]
note = "# shell-setup: leave Ctrl+Alt+P to herdr."
out, skip = [], False
for line in open(path).read().splitlines():
    if line.startswith("["):
        skip = line.strip() == "[Hotkey/TogglePreedit]"
    if not skip and line != note and not line.startswith("PreeditEnabledByDefault="):
        out.append(line)
headers = [line.strip() for line in out]
if "[Behavior]" in headers:
    out.insert(headers.index("[Behavior]") + 1, "PreeditEnabledByDefault=False")
else:
    out += ["", "[Behavior]", "PreeditEnabledByDefault=False"]
while out and not out[-1].strip():
    out.pop()
out += ["", note, "[Hotkey/TogglePreedit]"]
open(path, "w").write("\n".join(out).lstrip("\n") + "\n")
EOF
fi
```

**Omarchy only:** make the `` ` `` key a plain key and Caps Lock a Hyper key.
Skip this part where `/etc/xkb/rules/evdev` doesn't exist, since the repo's
rules load it.

`omarchy/xkb/` holds XKB rules that load Omarchy's. For `us intl` only, they
make `` ` `` and `~` type immediately and move their dead keys to AltGr and
AltGr + Shift. ñ stays on AltGr + N. §20 binds the Quake console to the
physical key, so the console keeps working. Wherever Omarchy's
`omarchy:shift_caps_compose` option is set (its default, and on any keyboard
whose own options repeat it), Caps Lock becomes Hyper: a modifier of its own
(Mod3) that §20 binds Omarchy's window keys to. That replaces Caps Lock and
Omarchy's Shift + Caps Lock Compose; there is no Compose key. libxkbcommon reads `~/.config/xkb`
before `/etc/xkb`, so link both files there. If
`~/.config/xkb/rules/evdev` already exists and isn't this link, stop and ask:
it would be replaced.

```bash
mkdir -p ~/.config/xkb/rules ~/.config/xkb/symbols
ln -sfn "$PWD/omarchy/xkb/rules/evdev" ~/.config/xkb/rules/evdev
ln -sfn "$PWD/omarchy/xkb/symbols/shell-setup" ~/.config/xkb/symbols/shell-setup
```

Reload. On Omarchy, Hyprland recompiles keymaps only when a keyboard setting
changes, so set the rules name at runtime first; the reload restores it. fcitx5
keeps a copy of the keymap and also reloads the compose table:

```bash
hyprctl repl 'hl.config({input = {kb_rules = "evdev"}})' >/dev/null
hyprctl reload >/dev/null && hyprctl configerrors
omarchy restart xcompose
xkbcli dump-keymap-wayland | grep 'key <TLDE>'   # expect grave, asciitilde, dead_grave, dead_tilde
xkbcli dump-keymap-wayland | grep -A4 'key <CAPS>' | grep -c 'SetMods(modifiers=Mod3)'   # expect 1
```

Elsewhere, log out and back in. Apps that compose keys themselves, without the
input method, pick up the compose change when they restart.

## 22. Post-Setup Verification

Run these checks and report results:

```bash
zsh -c 'source ~/.zshrc && echo "zsh: OK"'
brew --version    # macOS only
nvm --version
node --version
npm --version
go version
gh --version
claude --version
codex --version
```

Confirm that `~/.nvm/versions/node/` contains the installed node version (not empty).

Confirm `claude` resolves to the native install (`which claude` →
`~/.local/bin/claude`, a symlink into `~/.local/share/claude/versions/`), not
an npm global. Likewise `codex` → `~/.local/bin/codex` (a symlink into
`~/.codex/packages/standalone/`), not a Homebrew cask or npm global. Where §8
kept mise's copies, both resolve into `~/.local/share/mise/` instead.

Confirm `~/.config/herdr/config.toml` and, on macOS, `~/.config/ghostty/config`
are **symlinks into this repo** (`ls -l` shows `->`), not copies — a copy
silently drifts from the repo on the next edit. On Linux, `~/.config/ghostty/config` is
a regular file whose managed block loads this repo's `ghostty/config` and
`ghostty/linux.conf`; `ghostty +validate-config` must pass.

**Linux:** confirm the herdr detection watcher is active, Ghostty's D-Bus
service loads the windowless override, and `~/.XCompose` includes §21's dead
keys:

```bash
systemctl --user is-active local.shell-setup.herdr-claude-detection.path
systemctl --user show -p ExecStart app-com.mitchellh.ghostty.service | grep -q ghostty-service.conf &&
  echo "ghostty service override: OK"
grep -c '/omarchy/dead-keys.XCompose"$' ~/.XCompose   # expect 1
```

**Omarchy:** confirm §20's Quake console changes, Hyper window keys, text keys
and window-move undo, and §21's plain `` ` `` key and Hyper key, loaded:

```bash
hyprctl configerrors
hyprctl repl 'return qconsole_agent_seeds_removed'   # expect 1
hyprctl repl 'return tostring(qconsole_resized)'     # expect true
hyprctl repl 'return hyper_keys_moved'               # expect 25
hyprctl binds -j | jq '[.[] | select(.description | test("^(Word |Select word |Delete word back|Alt \\+ |Go to |Select to |Delete to line start)"))] | length'   # expect 21
hyprctl binds -j | jq '[.[] | select(.description == "Undo window move")] | length'   # expect 1
omarchy default terminal                             # expect ghostty
xkbcli dump-keymap-wayland | grep 'key <TLDE>'       # expect grave, asciitilde, dead_grave, dead_tilde
xkbcli dump-keymap-wayland | grep -A4 'key <CAPS>' | grep -c 'SetMods(modifiers=Mod3)'   # expect 1
```

Confirm §17 left nothing of tmux behind:

```bash
grep -l 'assistant-\(resurrect\|activity\)/' ~/.claude/settings.json ~/.codex/hooks.json 2>/dev/null ||
  echo "tmux hooks: none"
ls -d ~/.tmux.conf ~/.tmux ~/.shell-setup/tmux-* ~/.shell-setup/assistant-* 2>/dev/null ||
  echo "tmux files: none"
command -v tmux || echo "tmux: absent"   # macOS: expect absent
```
