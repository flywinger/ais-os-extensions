---
name: aios-update
description: Use when someone wants to update their AIS-OS to the latest version of Nate Herk's kit without losing their own changes, or says "update my AIS-OS", "pull the latest AIS-OS", "is there a new AIS-OS version", "upgrade my AI OS kit", or "undo the last AIS-OS update". Previews every file, backs up, merges in a separate folder, protects the user's own files, checks the result and can roll back.
argument-hint: "[status | rollback]"
---

# AIS-OS update

Bring the newest AIS-OS kit into the user's copy. Their own work comes through untouched. The script does the git work; your job is to explain what's coming, fix the conflicts the way the user would, and get a yes before anything lands.

**The script:** `scripts/aios-update` in this skill's folder. From the AIS-OS root, run it as
`python3 .claude/skills/aios-update/scripts/aios-update <command>` (Codex: `.agents/skills/aios-update/...`).
Below, `aios-update` means that command. It needs git 2.40 or newer.

## 1. Check

Run `aios-update status`.
- "Nothing new": tell the user they're up to date. Stop.
- "not inside a git repository" or "no commits yet": the copy isn't saved in git. Ask before running the command it prints, then continue.
- "shares no git history" (they downloaded the kit as a zip): the script guessed the kit version they started from and says how sure it is. Tell the user in one line and continue.

## 2. Preview and explain

Run `aios-update preview`. Tell the user, in plain words and a few bullets:
- how many new kit commits and what they add (read the commit titles),
- what comes in on its own (new files, kit files they never changed),
- which of their files are protected (OURS) and which kit files are left out (SKIP),
- which files need a decision (CONFLICT, and MERGE files worth a look).

Protected by default: `decisions/log.md`, `aios-intake.md`, `connections.md`, `context/`, `archives/`, `audits/`, `brainstorms/`. Left out by default: `docs/media/`. The user can change both in `.aios-update.json` at the AIS-OS root (see the script's `--help`).

## 3. Merge in a separate folder

Run `aios-update start`. It tags a backup, then merges in a sibling folder named `<AIS-OS folder>-update`. The user's copy is not touched until step 6.

For each conflict file in that folder, read both sides first: `aios-update preview --diff <path>` shows the kit's change and the user's change. Then edit the file in the merge folder:
- Keep everything the user wrote. Bring the kit's improvements in around it.
- If the kit's side is an unfilled template (`{{Your Name}}` and the like) and the user's is filled in, keep the user's.
- If both sides rewrote the same file into different things (say, a skill turned into a different tool), don't pick for them. Give the options in plain words and recommend one. Usually best: move the user's version to a new folder name and let the kit keep its name, so future kit updates merge with no conflict. Then update any line that pointed at the old name.
- Remove every `<<<<<<<`, `=======`, `>>>>>>>` marker.
- Edit only inside the merge folder.

## 4. Check

Run `aios-update validate` and fix what it reports:
- **ERROR** lines must be fixed: conflict markers, broken JSON, script syntax, skill files without a name and description, two skills with the same name, a protected file changed, a user file deleted.
- **DROPPED** lines are lines the user wrote that are gone. Restore them unless the change was on purpose. Every drop you keep is something you explain in step 5.
- **review** lines are for information: files the user customized that the kit also changed, and lines that moved to another file.

## 5. Show and ask

Before finishing, show the user:
- what lands: counts of new and changed files, the new skills or features by name,
- how each conflict was settled,
- every DROPPED line you kept on purpose, and why,
- what stays untouched.

Ask for a clear yes. No yes, no finish.

## 6. Finish

Run `aios-update finish`, adding `--accept-drops` only if the user approved the drops. It commits the update as a merge, brings it into their copy (uncommitted work is set aside and put back) and, if `.aios-update.json` has a `push` setting, pushes. Run `aios-update status` again: it should say "Nothing new". Report the backup tag it printed.

## Undo

- Throw away a merge in progress: `aios-update abort`. Nothing in their copy changed.
- Undo a finished update: `aios-update rollback` (a new commit, safe if already pushed). Redo it: `aios-update rollback --undo`.
- Past updates: `aios-update history`.

Never run `git reset --hard` or delete backup tags unless the user asks for exactly that.
