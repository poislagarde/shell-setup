#!/usr/bin/env python3
"""PreToolUse hook (Claude Code and Codex): refuse `git worktree add` into a
directory the OS empties on its own, such as /tmp or $TMPDIR, and refuse
`git worktree remove` of a checkout an open herdr space or pane is using."""

import json
import os
import re
import shlex
import subprocess
import sys

# macOS clears /private/tmp and the per-user /private/var/folders trees; on
# Linux, /tmp is usually a tmpfs that empties on reboot.
MKTEMP_ROOT = os.path.realpath(os.environ.get("TMPDIR") or "/tmp")
TEMP_ROOTS = sorted({os.path.realpath("/tmp"), os.path.realpath("/var/folders"), MKTEMP_ROOT})
OPERATORS = {"&&", "||", ";", ";;", "|", "&", "(", ")", "<", ">", ">>"}
VALUE_OPTIONS = {"-b", "-B", "--reason"}


def expand(word, env):
    word = re.sub(r"\$\{(\w+)\}|\$(\w+)", lambda m: env.get(m.group(1) or m.group(2), m.group(0)), word)
    return os.path.expanduser(word)


def worktree_targets(command, cwd):
    """Yield (subcommand, resolved path) for each `worktree add` and `worktree remove`;
    the path is None when it cannot be resolved."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    tokens = list(lexer)
    env, base, git_dir = dict(os.environ), cwd, None
    for index, token in enumerate(tokens):
        following = tokens[index + 1] if index + 1 < len(tokens) else None
        if token in OPERATORS:
            git_dir = None
        elif re.fullmatch(r"[A-Za-z_]\w*=.*", token):
            name, value = token.split("=", 1)
            env[name] = expand(value, env)
        elif token == "cd" and following and following not in OPERATORS:
            base = os.path.join(base, expand(following, env))
        elif token == "-C" and following and following not in OPERATORS:
            git_dir = os.path.join(base, expand(following, env))
        elif token == "worktree" and following in ("add", "remove"):
            path = None
            rest = iter(tokens[index + 2:])
            for argument in rest:
                if argument in OPERATORS:
                    break
                if argument == "--":
                    path = next(rest, None)
                    break
                if argument in VALUE_OPTIONS:
                    next(rest, None)
                elif not argument.startswith("-"):
                    path = argument
                    break
            if path is None:
                if following == "remove":
                    yield following, None  # the path comes from elsewhere, such as xargs
                continue
            path = expand(path, env)
            if "$" in path:
                yield following, None
            else:
                yield following, os.path.realpath(os.path.join(git_dir or base, path))


def temp_root(path):
    return next((root for root in TEMP_ROOTS if os.path.commonpath([path, root]) == root), None)


def inside(path, root):
    return bool(path) and os.path.commonpath([os.path.realpath(path), root]) == root


def herdr_paths():
    """List (directory, space label) for every open herdr space checkout and pane, or None without herdr."""
    def query(kind):
        result = subprocess.run([os.environ.get("HERDR_BIN_PATH", "herdr"), kind, "list"],
                                capture_output=True, text=True, timeout=5, check=True)
        return json.loads(result.stdout)["result"][kind + "s"]
    try:
        workspaces, panes = query("workspace"), query("pane")
        labels = {space["workspace_id"]: space["label"] for space in workspaces}
        paths = [((space.get("worktree") or {}).get("checkout_path"), space["label"]) for space in workspaces]
        paths += [(pane.get(key), labels.get(pane["workspace_id"], pane["workspace_id"]))
                  for pane in panes for key in ("cwd", "foreground_cwd")]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return None
    return [(path, label) for path, label in paths if path]


def refusal(command, cwd):
    spaces, queried = None, False
    for action, target in worktree_targets(command, cwd):
        if action == "add":
            # An unexpandable path counts as temporary only when mktemp produced it.
            root = temp_root(target) if target else (MKTEMP_ROOT if "mktemp" in command else None)
            if root:
                return (f"Refusing `git worktree add` into {target or 'a mktemp directory'}: {root} is "
                        "emptied automatically by the OS, so the checkout would disappear while it is still "
                        "in use. Create the worktree in a persistent directory instead, for example "
                        "~/.herdr/worktrees/<repo>/<name>. Keep temporary directories for other scratch files.")
            continue
        if not queried:
            spaces, queried = herdr_paths(), True
        if spaces is None:
            continue  # herdr is not running here: no space to protect
        if target is None:
            return ("Refusing `git worktree remove` with a path this hook cannot read, such as a loop "
                    "variable or a path from xargs. Name each checkout literally so the hook can check "
                    "that no open herdr space or pane is using it.")
        users = sorted({label for path, label in spaces if inside(path, target)})
        if users:
            return (f"Refusing `git worktree remove {target}`: the open herdr space "
                    f"{', '.join(users)} still uses it, and its panes would lose their directory. Leave the "
                    "checkout, or ask the user to close that space; the worktree-cleanup plugin then removes "
                    "the checkout when nothing in it needs keeping.")
    return None


def main():
    try:
        payload = json.load(sys.stdin)
        command = payload["tool_input"]["command"]
        if "worktree" not in command:
            return 0
        reason = refusal(command, payload.get("cwd") or os.getcwd())
    except (ValueError, KeyError, TypeError):
        return 0  # not a shell command this hook can read: let it run
    if reason:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
