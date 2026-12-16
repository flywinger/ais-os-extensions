# Example run

A full update on made-up repos: a small "kit" and a copy someone customized. Both sides edited the same rule in `CLAUDE.md`, the user filled in their decisions log, and the kit added a skill and a demo video. Same repos as the tests in `tests/`. In real use your agent runs these commands for you, explains each step and asks before the last one.

```
$ aios-update status
1 new kit commit(s) on upstream/main (latest 54d88f3 2026-12-16):
  54d88f3 2026-12-16 kit v2

7 file(s):
     1  new      new from the kit, added as is
     1  update   kit changed, you never touched it: taken as is
     1  merge    both changed, merges cleanly: review after
     1  conflict both changed the same place: you fix by hand
     2  ours     your file (config 'ours'): kit change ignored
     1  skip     kit file you don't want (config 'skip'): left out

Next: `aios-update preview` for every file, then `aios-update start`.
```

```
$ aios-update preview

NEW: new from the kit, added as is (1)
  .claude/skills/grill-me/SKILL.md

UPDATE: kit changed, you never touched it: taken as is (1)
  README.md

MERGE: both changed, merges cleanly: review after (1)
  notes.md

CONFLICT: both changed the same place: you fix by hand (1)
  CLAUDE.md

OURS: your file (config 'ours'): kit change ignored (2)
  context/example.md
  decisions/log.md

SKIP: kit file you don't want (config 'skip'): left out (1)
  docs/media/demo.mp4

Git's notes on the conflicts:
  Auto-merging CLAUDE.md
  CONFLICT (content): Merge conflict in CLAUDE.md

See one file both ways: aios-update preview --diff <path>
```

```
$ aios-update start
Backup: tag aios-update/backup-20270105-091500
Merged 1 kit commit(s) into ~/my-ais-os-update (branch aios-update/20270105-091500). Your copy is untouched.
Kept your version of 3 file(s) (config ours/skip).

1 file(s) need you (look for <<<<<<< markers):
  ~/my-ais-os-update/CLAUDE.md

Fix them, then `aios-update validate` and `aios-update finish`.
Merged cleanly but worth a look (1): notes.md
```

```
$ aios-update validate
  review: CLAUDE.md: you had customized it; all your lines are still there, review the merge
  review: notes.md: you had customized it; all your lines are still there, review the merge
  ERROR: conflict markers left in CLAUDE.md

Not ready: 1 problem(s).
```

```
$ # fix CLAUDE.md in ~/my-ais-os-update: keep both rules
$ aios-update validate
  review: CLAUDE.md: you had customized it; all your lines are still there, review the merge
  review: notes.md: you had customized it; all your lines are still there, review the merge

All checks pass. Next: `aios-update finish`.
```

```
$ aios-update finish
  review: CLAUDE.md: you had customized it; all your lines are still there, review the merge
  review: notes.md: you had customized it; all your lines are still there, review the merge

Updated to kit 54d88f3 2026-12-16. Commit 1a2b3c4d. Backup tag aios-update/backup-20270105-091500.
Pushed to origin/main.
```

```
$ aios-update status
Up to date with upstream/main (54d88f3 2026-12-16). Nothing new.
```

