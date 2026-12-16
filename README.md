# AIS-OS Updater: update Nate Herk's AIS-OS without losing your changes

Free, unofficial add-ons for [Nate Herk's AIS-OS](https://github.com/nateherkai/AIS-OS), the AI operating system starter kit for Claude Code and Codex. The first one is **aios-update**: it brings the newest kit into your copy and keeps everything you built on top of it.

I ran it on my own AIS-OS first. Nate's kit had 4 new commits touching 90 files. 4 of those files clashed with mine. All 90 came in, and nothing of mine was lost. The 3 lines of mine that changed, I changed on purpose. [See a full example run.](docs/example-run.md)

**Building AI for clients?** The ProfitLab partner program pays independent consultants to make AI work inside small businesses and agencies. [See the partner program.](https://profitlab.ai/partners?utm_source=github&utm_medium=referral&utm_campaign=ais-os-extensions&utm_content=top)

## The problem

You ran `/onboard`. You filled in your context, logged decisions, wrote your own skills. Then Nate ships an update: new skills like `/grill-me`, a better `/audit`.

Copy his files over yours and your work is gone. Skip the update and you fall behind. aios-update does a real merge instead, and your AI agent fixes the clashes the way you would.

## What it does

- **Shows you everything first.** Every file the update touches, and what will happen to it.
- **Backs up your copy** before it changes anything.
- **Merges in a separate folder.** Your copy stays untouched until you say yes.
- **Leaves your own files alone.** Your decisions log, context, intake answers, connections, audits and brainstorms keep exactly your version. You can add more.
- **Skips kit files you don't want.** Demo videos are left out by default.
- **Has your agent fix the clashes.** It keeps every line you wrote and brings the kit's changes in around them. When both sides rewrote the same skill, it asks you.
- **Checks the result:** leftover conflict markers, broken JSON, script errors, broken or duplicate skills, and any line you wrote that went missing.
- **Undoes with one command.**
- **Works whether you cloned the kit or downloaded the zip.**

## Install

You need git 2.40 or newer and Python 3.8 or newer. Your AIS-OS folder has to be a git repository. If you downloaded the zip, run this once inside it:

```bash
git init && git add -A && git commit -m "My AIS-OS"
```

Then install the skill:

```bash
git clone https://github.com/flywinger/ais-os-extensions.git
./ais-os-extensions/install.sh ~/path/to/your/AIS-OS
```

That copies `skills/aios-update` into your `.claude/skills/` folder, and into `.agents/skills/` too if you use Codex. To do it by hand, copy the folder yourself.

## Use it

Open your AIS-OS in Claude Code or Codex and say **"update my AIS-OS"** (or type `/aios-update`). Your agent will:

1. Check for a new kit version. If there's nothing new, it says so and stops.
2. Tell you what's coming: new skills, changed files, which of your files are protected, and which ones clash.
3. Back up your copy and merge in a folder next to it.
4. Fix each clash, keeping your lines and adding the kit's.
5. Run the checks.
6. Show you what will land and ask for a yes.
7. Bring it into your copy.

You can also run the script yourself from your AIS-OS folder:

```bash
python3 .claude/skills/aios-update/scripts/aios-update status    # anything new?
python3 .claude/skills/aios-update/scripts/aios-update preview   # every file and what happens to it
python3 .claude/skills/aios-update/scripts/aios-update --help    # all commands
```

## Settings (optional)

No settings needed for Nate's kit. To change what's protected, add `.aios-update.json` to your AIS-OS folder:

```json
{
  "ours": ["decisions/log.md", "aios-intake.md", "connections.md", "context/", "archives/",
           "audits/", "brainstorms/", "projects/"],
  "skip": ["docs/media/"],
  "validate": ["python3 scripts/my-check.py"],
  "push": {"remote": "origin", "branch": "main"}
}
```

- `ours`: your files. Kit changes to them are ignored.
- `skip`: kit files you don't want.
- `validate`: your own checks, run before an update can finish.
- `push`: push right after an update, if you sync your AIS-OS through GitHub.
- `upstream`: a different kit repo, if you follow a fork. Example: `{"url": "https://github.com/<owner>/AIS-OS.git", "branch": "main"}`.

Patterns: `*` matches within a folder, `**` across folders, and a trailing `/` means the whole folder.

## Undo

- **Stop a merge in progress:** `aios-update abort`. Your copy never changed.
- **Undo a finished update:** `aios-update rollback`. This adds a new commit, so it's safe even after you've pushed. To redo it: `aios-update rollback --undo`.
- **Full restore:** every update tags a backup first (`aios-update/backup-<date>-<time>`).

## FAQ

**How do I update AIS-OS without losing my changes?**
Install this skill, open your AIS-OS in Claude Code or Codex, and say "update my AIS-OS". It merges the new kit into your copy and leaves your own files alone. It checks that nothing you wrote went missing, and asks you before it lands.

**I downloaded AIS-OS as a zip. Can I still update?**
Yes. Commit your folder to git once (see Install). The tool works out which kit version you started from by comparing files, and after the first update it never needs to guess again.

**What does it never touch?**
Your decisions log, intake answers, connections list, and your `context/`, `archives/`, `audits/` and `brainstorms/` folders. Add your own in `ours`.

**What if Nate and I both changed the same file?**
Your agent opens both versions, keeps your lines and adds his. If you both rewrote it into different things, it gives you the options and asks. The checks block the update if any line you wrote is missing and you haven't said that's on purpose.

**Does it work with Codex?**
Yes. The installer puts the skill in `.agents/skills/` as well, with the same layout Nate's kit uses.

**Can I undo an update?**
Yes. `aios-update rollback` undoes the last one with a new commit, and `rollback --undo` brings it back.

**Is this made by Nate Herk?**
No. It's an unofficial add-on, not affiliated with or endorsed by Nate Herk or AI Automation Society. It doesn't include any of his code. It works on his kit.

## Tests

`python3 tests/test_aios_update.py` runs 8 end-to-end tests on made-up repos: a full update with a clash, protected files, a skipped file, a second update, rollback and redo, dropped lines, a zip download, and the no-settings defaults. They run on every push.

## Feedback

This repo doesn't accept pull requests. Found a bug or have an idea? [Open an issue](https://github.com/flywinger/ais-os-extensions/issues).

## Credits

[AIS-OS](https://github.com/nateherkai/AIS-OS) is by Nate Herk, MIT licensed. If you don't have it yet, start there.

## Get paid to make AI work inside small businesses

If you build systems like this for yourself, you can get paid to build them for clients. The ProfitLab partner program licenses independent consultants as forward deployed engineers. You find the work worth taking off a team's plate, scope it, build the jobs with the system's AI, get the team using it and prove the result. ProfitLab sets up, hosts and updates every install, so there's no code to write and no server to run.

It opens to the waitlist first: [profitlab.ai/partners](https://profitlab.ai/partners?utm_source=github&utm_medium=referral&utm_campaign=ais-os-extensions&utm_content=section). Have agency clients instead? You can refer them from the same page.

## Who made this

I'm Chris Lannon. I build AI systems on camera on YouTube: [youtube.com/@chrislannon](https://www.youtube.com/@chrislannon).

If you want an AI operating system set up and run for your agency or business, that's what we do at [profitlab.ai](https://profitlab.ai/?utm_source=github&utm_medium=referral&utm_campaign=ais-os-extensions).

## License

MIT. Copyright (c) 2026 ProfitLab-AI, Inc. See [LICENSE](LICENSE).
