#!/usr/bin/env python3
"""Feed the worktree guard PreToolUse payloads and check which commands it denies."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


GUARD = Path(__file__).resolve().parents[1] / "worktree-guard.py"

# macOS always sets TMPDIR; Linux usually leaves it unset, so give "$TMPDIR"
# a value for the guard to expand.
os.environ.setdefault("TMPDIR", "/tmp")

# A stand-in for `herdr <kind> list`: it prints $FAKE_HERDR_DIR/<kind>.json and
# fails, like a stopped herdr, when that file is missing.
FAKE_DIR = tempfile.TemporaryDirectory()
FAKE_HERDR = Path(FAKE_DIR.name, "herdr")
FAKE_HERDR.write_text('#!/bin/sh\nexec cat "$FAKE_HERDR_DIR/$1.json"\n')
FAKE_HERDR.chmod(0o755)
NO_SPACES = {"workspace": [], "pane": []}


def decide(command, cwd="/path/to/repo", herdr=NO_SPACES):
    """herdr maps "workspace" and "pane" to what herdr lists; None means herdr is not running."""
    payload = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": cwd,
               "tool_input": {"command": command}}
    with tempfile.TemporaryDirectory() as state:
        for kind, items in (herdr or {}).items():
            Path(state, kind + ".json").write_text(json.dumps({"result": {kind + "s": items}}))
        env = dict(os.environ, HERDR_BIN_PATH=str(FAKE_HERDR), FAKE_HERDR_DIR=state)
        result = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(payload),
                                capture_output=True, text=True, check=True, env=env)
    if not result.stdout:
        return "allow"
    output = json.loads(result.stdout)["hookSpecificOutput"]
    assert output["permissionDecisionReason"]
    return output["permissionDecision"]


class WorktreeGuard(unittest.TestCase):
    def test_denies_worktrees_under_temporary_directories(self):
        commands = [
            "git worktree add /tmp/wt main",
            'git worktree add "$TMPDIR/wt"',
            'git worktree add "$(mktemp -d)/wt"',
            "cd /tmp && git worktree add wt",
            "git -C /tmp/repo worktree add ../wt",
            "git worktree add --reason why --lock -- /tmp/wt",
        ]
        # /private/tmp is where macOS's /tmp symlink points; Linux has no such path.
        if sys.platform == "darwin":
            commands += [
                "git -C /path/to/repo worktree add -b feature /private/tmp/wt main",
                "S=/private/tmp/agent/scratchpad; cd /path/to/repo && git worktree add -q --detach $S/wt origin/main",
            ]
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(decide(command), "deny")

    def test_allows_persistent_worktrees_and_unrelated_temp_use(self):
        for command in (
            "git worktree add ~/.herdr/worktrees/repo/feature main > /tmp/worktree.log",
            "git worktree add -b feature ../feature main && cp /tmp/notes ../feature/",
            "git worktree add $UNSET_DIRECTORY/feature",
            'echo "git worktree add /tmp/wt"',
            "git worktree list && ls /tmp",
            "git worktree remove /tmp/wt",
        ):
            with self.subTest(command=command):
                self.assertEqual(decide(command), "allow")

    def test_denies_removing_a_checkout_an_open_herdr_space_uses(self):
        herdr = {"workspace": [{"workspace_id": "w1", "label": "feature",
                                "worktree": {"checkout_path": "/path/to/worktrees/feature"}},
                               {"workspace_id": "w2", "label": "main"}],
                 "pane": [{"workspace_id": "w2", "cwd": "/path/to/repo",
                           "foreground_cwd": "/path/to/worktrees/agent/services"}]}
        for command in (
            "git worktree remove /path/to/worktrees/feature",
            "cd /path/to/worktrees && git worktree remove --force agent",
            'while read wt; do git -C /path/to/repo worktree remove "$wt"; done < list.txt',
            "xargs -n1 git worktree remove < list.txt",
        ):
            with self.subTest(command=command):
                self.assertEqual(decide(command, herdr=herdr), "deny")
        for command in ("git worktree remove /path/to/worktrees/finished", "git worktree prune"):
            with self.subTest(command=command):
                self.assertEqual(decide(command, herdr=herdr), "allow")

    def test_allows_any_removal_when_herdr_is_not_running(self):
        for command in ("git worktree remove /path/to/worktrees/feature", 'git worktree remove "$wt"'):
            with self.subTest(command=command):
                self.assertEqual(decide(command, herdr=None), "allow")

    def test_relative_path_resolves_against_hook_cwd(self):
        self.assertEqual(decide("git worktree add wt", cwd="/tmp/repo"), "deny")
        self.assertEqual(decide("git worktree add wt", cwd=os.path.expanduser("~")), "allow")

    def test_ignores_payloads_without_a_shell_command(self):
        result = subprocess.run([sys.executable, str(GUARD)], input='{"tool_name": "Edit", "tool_input": {}}',
                                capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
