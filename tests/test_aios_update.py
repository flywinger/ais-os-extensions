#!/usr/bin/env python3
"""End-to-end tests for aios-update on synthetic repos (a made-up kit, a made-up customized copy).

Run:  python3 tests/test_aios_update.py
Nothing here touches a real repo: everything lives in a temp folder.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "aios-update", "scripts", "aios-update")
ENV = dict(os.environ, GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="t@example.com",
           GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="t@example.com",
           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")


def sh(*args, cwd, check=True):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=ENV)
    if check and p.returncode:
        raise AssertionError(f"{args} failed in {cwd}:\n{p.stdout}\n{p.stderr}")
    return p


def write(root, path, text):
    fp = os.path.join(root, path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w") as f:
        f.write(text)


def read(root, path):
    with open(os.path.join(root, path)) as f:
        return f.read()


def commit(root, msg):
    sh("git", "add", "-A", cwd=root)
    sh("git", "commit", "-q", "-m", msg, cwd=root)


SKILL = "---\nname: {n}\ndescription: {d}\n---\n\n# {n}\n"


class AiosUpdateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="aios-update-test-")
        self.kit = os.path.join(self.tmp, "kit")
        self.origin = os.path.join(self.tmp, "origin.git")
        self.me = os.path.join(self.tmp, "my-os")

        # the kit, v1
        os.makedirs(self.kit)
        sh("git", "init", "-q", "-b", "main", cwd=self.kit)
        write(self.kit, "CLAUDE.md", "# Kit OS\n\nIntro line.\n\nRules:\n- be helpful\n\nFooter.\n")
        write(self.kit, "README.md", "Kit readme v1\n")
        write(self.kit, "decisions/log.md", "# Decisions\n")
        write(self.kit, ".claude/skills/audit/SKILL.md", SKILL.format(n="audit", d="kit audit v1"))
        write(self.kit, "notes.md", "one\ntwo\nthree\nfour\nfive\nsix\nseven\n")
        commit(self.kit, "kit v1")

        # my copy: clone, wire origin (for push), customize
        sh("git", "clone", "-q", self.kit, self.me, cwd=self.tmp)
        sh("git", "remote", "rename", "origin", "upstream", cwd=self.me)
        sh("git", "init", "-q", "--bare", "-b", "main", self.origin, cwd=self.tmp)
        sh("git", "remote", "add", "origin", self.origin, cwd=self.me)
        write(self.me, ".aios-update.json", json.dumps({
            "upstream": {"remote": "upstream", "branch": "main"},
            "ours": ["decisions/log.md", "context/**"],
            "skip": ["docs/media/"],
            "push": {"remote": "origin", "branch": "main"},
        }))
        write(self.me, "CLAUDE.md", "# My OS\n\nIntro line.\n\nRules:\n- be helpful\n- no em dashes\n\nFooter.\n")
        write(self.me, "decisions/log.md", "# Decisions\n- 2026-01-01 my decision\n")
        write(self.me, "context/me.md", "about me\n")
        write(self.me, "notes.md", "one MINE\ntwo\nthree\nfour\nfive\nsix\nseven\n")
        commit(self.me, "my layer")
        sh("git", "push", "-q", "origin", "HEAD:main", cwd=self.me)

        # the kit, v2
        write(self.kit, "CLAUDE.md", "# Kit OS v2\n\nIntro line.\n\nRules:\n- be helpful\n- cite sources\n\nFooter.\n")
        write(self.kit, "README.md", "Kit readme v2\n")
        write(self.kit, "decisions/log.md", "# Decisions\n- kit author's own decision\n")
        write(self.kit, ".claude/skills/grill-me/SKILL.md", SKILL.format(n="grill-me", d="interview"))
        write(self.kit, "docs/media/demo.mp4", "pretend video\n")
        write(self.kit, "notes.md", "one\ntwo\nthree\nfour\nfive\nsix\nseven KIT\n")
        write(self.kit, "context/example.md", "kit example context\n")
        commit(self.kit, "kit v2")

    def tearDown(self):
        sh("git", "worktree", "prune", cwd=self.me, check=False)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_tool(self, *args, code=0, cwd=None):
        p = subprocess.run([sys.executable, TOOL, *args], cwd=cwd or self.me,
                           capture_output=True, text=True, env=ENV)
        out = p.stdout + p.stderr
        if code is not None:
            self.assertEqual(p.returncode, code, f"aios-update {' '.join(args)}:\n{out}")
        return out

    def wt(self):
        return self.me + "-update"

    def test_full_cycle(self):
        out = self.run_tool("status")
        self.assertIn("1 new kit commit", out)
        self.assertIn("conflict", out)

        out = self.run_tool("preview")
        self.assertIn("CONFLICT", out)
        self.assertIn("CLAUDE.md", out)
        self.assertIn("docs/media/demo.mp4", out.split("SKIP")[1])
        self.assertIn("decisions/log.md", out.split("OURS")[1])
        self.assertIn("notes.md", out.split("MERGE")[1].split("\n\n")[0])

        # uncommitted work in my copy must survive the whole thing
        write(self.me, "context/me.md", "about me, edited but not committed\n")

        out = self.run_tool("start")
        self.assertIn("Backup: tag aios-update/backup-", out)
        self.assertIn("uncommitted changes", out)
        wt = self.wt()
        self.assertIn("<<<<<<<", read(wt, "CLAUDE.md"))
        self.assertEqual(read(self.me, "CLAUDE.md").count("<<<<<<<"), 0, "my copy must be untouched")
        self.assertEqual(read(wt, "decisions/log.md"), "# Decisions\n- 2026-01-01 my decision\n")
        self.assertFalse(os.path.exists(os.path.join(wt, "docs/media/demo.mp4")))
        self.assertFalse(os.path.exists(os.path.join(wt, "context/example.md")))
        self.assertEqual(read(wt, "notes.md"), "one MINE\ntwo\nthree\nfour\nfive\nsix\nseven KIT\n")

        out = self.run_tool("validate", code=1)
        self.assertIn("conflict markers left in CLAUDE.md", out)
        out = self.run_tool("finish", code=2)
        self.assertIn("problem", out)

        # fix the conflict: keep both
        write(wt, "CLAUDE.md", "# My OS\n\nIntro line.\n\nRules:\n- be helpful\n- no em dashes\n- cite sources\n\nFooter.\n")
        out = self.run_tool("validate", cwd=wt)  # works from inside the merge folder too
        self.assertIn("All checks pass", out)
        self.assertIn("review: CLAUDE.md", out)

        out = self.run_tool("finish")
        self.assertIn("Pushed to origin/main", out)
        self.assertFalse(os.path.exists(wt))
        self.assertEqual(read(self.me, "README.md"), "Kit readme v2\n")
        self.assertTrue(os.path.exists(os.path.join(self.me, ".claude/skills/grill-me/SKILL.md")))
        self.assertIn("- no em dashes\n- cite sources", read(self.me, "CLAUDE.md"))
        self.assertEqual(read(self.me, "context/me.md"), "about me, edited but not committed\n")
        self.assertEqual(sh("git", "rev-parse", "HEAD", cwd=self.me).stdout,
                         sh("git", "rev-parse", "main", cwd=self.origin).stdout)
        parents = sh("git", "log", "-1", "--format=%P", cwd=self.me).stdout.split()
        self.assertEqual(len(parents), 2, "update must be a real merge commit")

        out = self.run_tool("status")
        self.assertIn("Nothing new", out)

        # kit v3 touches the skipped file again and adds a skill; skip must hold, no conflict asked
        write(self.kit, "docs/media/demo.mp4", "pretend video v3\n")
        write(self.kit, ".claude/skills/link/SKILL.md", SKILL.format(n="link", d="link stuff"))
        commit(self.kit, "kit v3")
        out = self.run_tool("start")
        self.assertIn("No conflicts", out)
        self.assertFalse(os.path.exists(os.path.join(self.wt(), "docs/media/demo.mp4")))
        self.run_tool("finish")
        self.assertTrue(os.path.exists(os.path.join(self.me, ".claude/skills/link/SKILL.md")))

        # rollback, then undo the rollback
        out = self.run_tool("rollback")
        self.assertIn("Rolled back", out)
        self.assertFalse(os.path.exists(os.path.join(self.me, ".claude/skills/link/SKILL.md")))
        self.assertTrue(os.path.exists(os.path.join(self.me, ".claude/skills/grill-me/SKILL.md")))
        self.assertIn("was rolled back", self.run_tool("status"))
        self.run_tool("rollback", code=2)  # can't roll back twice
        out = self.run_tool("rollback", "--undo")
        self.assertIn("Re-applied", out)
        self.assertTrue(os.path.exists(os.path.join(self.me, ".claude/skills/link/SKILL.md")))
        self.assertEqual(read(self.me, "context/me.md"), "about me, edited but not committed\n")
        hist = self.run_tool("history")
        self.assertEqual(hist.count("update "), 2)
        self.assertIn("rollback", hist)
        self.assertIn("reapply", hist)

    def test_dropped_lines_block_finish(self):
        self.run_tool("start")
        wt = self.wt()
        # resolve by taking the kit's version: my "no em dashes" rule is lost
        write(wt, "CLAUDE.md", read(self.kit, "CLAUDE.md"))
        out = self.run_tool("validate", code=1)
        self.assertIn("DROPPED: CLAUDE.md", out)
        self.assertIn("no em dashes", out)
        self.run_tool("finish", code=2)
        out = self.run_tool("finish", "--accept-drops", "--no-push")
        self.assertIn("Updated to kit", out)
        self.assertIn("Not pushed", out)

    def test_moved_lines_are_not_drops(self):
        self.run_tool("start")
        wt = self.wt()
        # take the kit's CLAUDE.md, move my rule into its own file
        write(wt, "CLAUDE.md", read(self.kit, "CLAUDE.md").replace("# Kit OS v2", "# My OS"))
        write(wt, "rules/mine.md", "- no em dashes\n")
        out = self.run_tool("validate")
        self.assertIn("CLAUDE.md: 1 of your line(s) moved to rules/mine.md", out)
        self.assertNotIn("DROPPED", out)

    def test_zip_download_no_shared_history(self):
        # a copy made from kit v1 files with no git history, then customized
        zipcopy = os.path.join(self.tmp, "zip-os")
        shutil.copytree(self.kit, zipcopy, ignore=shutil.ignore_patterns(".git"))
        for path in ["docs/media/demo.mp4", "context/example.md", ".claude/skills/grill-me/SKILL.md"]:
            os.remove(os.path.join(zipcopy, path))  # those are kit v2; put the folder back at v1
        for path in ["CLAUDE.md", "README.md", "decisions/log.md", "notes.md"]:
            write(zipcopy, path, sh("git", "show", f"HEAD~1:{path}", cwd=self.kit).stdout)
        sh("git", "init", "-q", "-b", "main", cwd=zipcopy)
        sh("git", "remote", "add", "upstream", self.kit, cwd=zipcopy)
        write(zipcopy, ".aios-update.json", json.dumps({"upstream": {"remote": "upstream"}}))
        write(zipcopy, "my-notes.md", "mine\n")
        commit(zipcopy, "my AIS-OS from a zip")
        out = self.run_tool("status", cwd=zipcopy)
        self.assertIn("shares no git history", out)
        self.assertIn("kit v1", out)
        self.assertIn("new kit commit", out)
        out = self.run_tool("start", cwd=zipcopy)
        self.assertIn("No conflicts", out)
        out = self.run_tool("finish", cwd=zipcopy)
        self.assertIn("Updated to kit", out)
        self.assertEqual(read(zipcopy, "README.md"), "Kit readme v2\n")
        self.assertEqual(read(zipcopy, "my-notes.md"), "mine\n")
        out = self.run_tool("status", cwd=zipcopy)
        self.assertIn("Nothing new", out)
        self.assertNotIn("shares no git history", out)

    def test_no_config_finds_kit_remote_and_protects_defaults(self):
        os.remove(os.path.join(self.me, ".aios-update.json"))
        commit(self.me, "no config")
        sh("git", "remote", "rename", "upstream", "origin-kit", cwd=self.me)
        env = dict(ENV, AIOS_KIT_URL=self.kit + "/")
        p = subprocess.run([sys.executable, TOOL, "start"], cwd=self.me, capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("upstream", sh("git", "remote", cwd=self.me).stdout)  # used origin-kit, added nothing
        wt = self.wt()
        self.assertEqual(read(wt, "decisions/log.md"), "# Decisions\n- 2026-01-01 my decision\n")
        self.assertFalse(os.path.exists(os.path.join(wt, "docs/media/demo.mp4")))

    def test_protected_file_edit_is_caught(self):
        self.run_tool("start")
        wt = self.wt()
        write(wt, "CLAUDE.md", "# My OS\n\nIntro line.\n\nRules:\n- be helpful\n- no em dashes\n\nFooter.\n")
        write(wt, "decisions/log.md", "# Decisions\n- 2026-01-01 my decision\n- sneaky\n")
        out = self.run_tool("validate", code=1)
        self.assertIn("decisions/log.md is protected", out)

    def test_abort_leaves_nothing(self):
        head = sh("git", "rev-parse", "HEAD", cwd=self.me).stdout
        self.run_tool("start")
        out = self.run_tool("abort")
        self.assertIn("Aborted", out)
        self.assertFalse(os.path.exists(self.wt()))
        self.assertEqual(sh("git", "rev-parse", "HEAD", cwd=self.me).stdout, head)
        self.assertNotIn("aios-update/", sh("git", "branch", cwd=self.me).stdout)
        self.assertIn("1 new kit commit", self.run_tool("status"))

    def test_bad_skill_and_duplicate_name_caught(self):
        self.run_tool("start")
        wt = self.wt()
        write(wt, "CLAUDE.md", "# My OS\n\nIntro line.\n\nRules:\n- be helpful\n- no em dashes\n- cite sources\n\nFooter.\n")
        write(wt, ".claude/skills/my-audit/SKILL.md", SKILL.format(n="audit", d="mine"))
        write(wt, ".claude/skills/broken/SKILL.md", "no front matter\n")
        out = self.run_tool("validate", code=1)
        self.assertIn("two skills named 'audit'", out)
        self.assertIn("broken/SKILL.md: SKILL.md needs front matter", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
