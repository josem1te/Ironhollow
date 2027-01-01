# §50 Plugin audit: Ponytail and Elephant-Goldfish (2026-12-31, against v2.43)

Audit only. Nothing was installed, no plugin code was run, and no game file or rule was changed. 

**Decision (Alonzo, 2026-12-31): "Leave both plugins for now — audit accepted, nothing installed."** Ponytail is parked for a possible efficiency pass, Elephant-Goldfish for big briefs only, "both locked to an exact copy if we ever test."

**Result: USE NOW 0, TEST LATER 2, SKIP 0.** Neither plugin fixes something that is blocking the game. If only one is tested, test Elephant-Goldfish, once, on a new gameplay brief. Leave Ponytail until the efficiency pass.

| | Ponytail | Elephant-Goldfish (EGM) |
|---|---|---|
| Verdict | **Test later**, never always-on | **Test later**, large briefs only |
| The Ironhollow problem it might solve | `game/index.html` grew from 0.87 MB (2026-12-27) to 1.35 MB (2026-12-31) | A new mechanic's brief can miss a clash with existing code, and I review my own briefs |
| Biggest concern | Runs by itself in every session, and its rules fight our "keep the old look behind a toggle" rule | Many tokens, many stops, and reviewers that never see `CLAUDE.md` |
| License | MIT, from the license file | Apache-2.0, from the license file |

## What was checked
- Both repos were cloned read-only from the two addresses in the brief. No PyPI, npm or mirror was used.
- **Read:** licenses, manifests, install and uninstall notes, Ponytail's hooks and task board code, and EGM's agents, skills and data-handling page.
- **How sure this is:** security statements come from reading and searching the code. Nothing was run or watched on a network.

| | Ponytail | EGM |
|---|---|---|
| Source | github.com/DietrichGebert/ponytail | github.com/google/elephant-goldfish-model |
| Version in the manifest | 5.4.0 | 0.2.0 |
| Released tag | `v5.4.0` = `4b36f09c2754e7663f93afe1ee8b79b684e59356` | `v0.2.0` = `95a088f4348798a1e0053d026d27d9b4b81ec613` |
| Latest code read | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | `74cb79cc3eaf0a0061aaeede6444529af1acfde0` |

**Watch out: the version number does not identify the code.** In both repos the latest code still carries the released version number but differs from the release. Ponytail has about 2,200 added lines in its task board. EGM has a new `/egm` command that the release lacks. This audit read the latest code. A test should be pinned to one exact commit, and `CLAUDE.md` should record that commit as well as the version.

---

## 1. Ponytail

### What it does
It adds a prompt of about 3,500 characters to every session, telling Claude to act like a "lazy senior developer". That means reusing what exists, preferring built-in features, writing the smallest complete change and deleting rather than adding. It has levels: lite, full (the default), ultra and off. It also adds commands for reviewing code, auditing a repo for excess, listing shortcuts and taking a task to a pull request. Newer versions add a task board that logs each session's cost, tokens and task name.

### License
MIT, © 2026 DietrichGebert, read from `LICENSE`. The release and the latest code have the same file.

### Security surface
| What | When | Asks first? |
|---|---|---|
| Startup hook: adds the rules, writes small state files in `~/.claude`, reads `~/.claude/settings.json`, scans up to 4,000 source files for a function list | Every start, resume, clear and compaction | **No** |
| Startup hook: tells Claude once to offer a status line, which would edit `settings.json` | First session | The edit needs a yes |
| Helper hook: adds the rules to every helper agent | Every helper | **No** |
| Message hook: reads **every message you type**, looking for its commands | Every message | **No** |
| Task board: watches shell, edit and write calls, reads past session transcripts, runs `git grep`, `grep`, `ps` and `node`. It only watches; it doesn't block or change calls | During work | **No** |
| Task board log: cost, tokens, turns and task names in `~/.config/ponytail/band/` | After every turn, **on by default** | **No** |
| `/ponytail band import`: background process that reads all past session transcripts | Only when typed | Typing it is the yes |
| `/ponytail-task-to-pr`: pushes, opens a pull request, posts comments, up to 10 review rounds | Only when typed | Asks for a go first |

- **Network:** the only outgoing path found in the hooks is an optional web address for the task board, empty by default. No telemetry was found.
- **Can it run code without your approval?** Yes. Once installed, its hooks run Node scripts automatically with the session's own access.

### Conflicts with Ironhollow
| Our rule | Ponytail | Result |
|---|---|---|
| Keep old looks behind toggles | "Deletion beats addition"; no option nobody asked for | **Direct conflict** |
| Tuning tables and `ok` / `live` switches | Discourages extra settings | **Conflict** |
| Changelog, start-up file and detailed reports | Short replies, short comments | Friction |
| No pull request unless asked; `gh pr` is blocked here | `/ponytail-task-to-pr` uses it | Never use that command |
| One huge `index.html` | Its function list reads `.js`, `.py` and similar, not `.html` | **It can't see the game.** Its reuse list would show art scripts only |

**Could its minimum-code pressure cut validation, telegraphs or accessibility?**
- **Validation and accessibility:** its rules say never to cut these, nor anything you asked for. The risk is low, but it is only an instruction, not a lock.
- **Telegraphs: yes, this is the real gap.** Nothing in it names game readability or feel. A pale edge on a warning, a held wind-up frame or a second visual cue can look like excess code. `CLAUDE.md` would have to protect them by name.

### Cost per typical pass (estimates)
- **Added prompt:** about 1,000 to 1,500 tokens per session start and per helper. That is small: `CLAUDE.md` alone is about 34,000.
- **Savings:** the author reports 26% lower cost and 53% fewer lines over 39 tasks. **Unverified for us.** Those were web and Python tasks with the shell and `CLAUDE.md` turned off. Most of our pass time goes to screenshots, tuning and fight checks, which it doesn't shorten.
- **Honest guess:** between no change and 10% cheaper on a small code fix, and nothing on an art pass.

### Smallest reversible proof
**The fix:** on the smallest landscape size (740×360) the tutorial box covers the Squire at the start of his fight.

1. Fix it the normal way on a throwaway branch and record the diff, tokens and time.
2. From the same starting commit, fix it again with Ponytail on **lite**, with the task board off. Don't show it the first fix.
3. Compare the two. Only the better fix can go forward, after your approval.

| Pass bar | Needed |
|---|---|
| Diff | At least 25% fewer changed lines than the normal fix, in `game/index.html` only |
| Behaviour | Squire's moves, timings, hits and damage identical |
| Readability | Warnings, tutorial text and button sizes unchanged at 844×390, 740×360 and 390×844 |
| Defects | None new, and none that only the normal fix avoided |
| Rules | No toggle, tuning value or note removed |
| Cost | Total tokens no higher than the normal fix |

One fix is a small sample. A pass would justify a second test, not everyday use.

### Verdict: TEST LATER
The file size is a real problem, but much of it is old looks kept on purpose. What to delete is your decision, and Ponytail can't make it. Its best fit is one supervised use in the efficiency pass, then off again. Always-on is a **no**.

---

## 2. Elephant-Goldfish Model (EGM)

### What it does
The main chat (the "elephant") knows the history and writes a design document. Fresh helpers (the "goldfish") then read that document without the conversation and report what is unclear, oversized, missing or wrong against the code. The full review has five stages and up to 10 reviewers in one straight run. A lighter version, `egm-lite`, covers small changes with a checklist and a review of the finished code. Other commands write folder guides and compare documents with code. The README says it is not an officially supported Google product.

### License
Apache License 2.0, read from `LICENSE`. The copyright line at the end is still the blank template. The manifest names Google LLC as author.

### Security surface
| What | When | Asks first? |
|---|---|---|
| Hooks | None found in the release or the latest code | Not applicable |
| Its own server connections | None found | Not applicable |
| Its skills | Only when you type them; Claude is blocked from starting them | Typing it is the yes |
| Eight reviewers | During a review. Tools limited to reading and searching files | Session's normal permissions |
| Report writer | During a review. Can write files; "only the report" is an instruction, not a lock | Session's normal permissions |
| Folder-guide builder | Only `/egm-bootstrap`. Can use the shell and edit files | Session's normal permissions |
| `egm-lite` reviewer | Starts a plain fresh helper; the skill doesn't name the read-only type | Session's normal permissions |

- **Network and telemetry:** its data page says it has no service or telemetry, and the search agreed. An optional mode calls a separate `openspec` program. We don't have it and wouldn't use it.
- **Can it run code without your approval?** Not on its own. Once you start a command, it can do whatever the session's permission mode allows.
- **Files:** it writes drafts and reports into the project folder unless told where to put them.

### Conflicts with Ironhollow
- **It matches our workflow, and mostly repeats it.** We already do brief, approval, lineup proof, approval, live. The new part is a reader who hasn't seen the chat.
- **Its reviewers don't see `CLAUDE.md`.** That is on purpose. They won't know the pillars, danger colours or toggle rule unless given a short rules file, and may call our toggles needless.
- **It asks for unit tests.** `egm-lite` treats missing ones as a finding. We test fights in a browser, so expect false alarms.
- **It can't judge looks.** Much of our rework has been your taste (the fire wall, Vael, the Seraph's stain). A text review wouldn't have caught that.
- **The game file is hard to read cold:** 8,684 lines, some 4,500 characters long.

**Could the review loop stall small passes or overspend on trivial changes?** Yes to both.
- `egm-lite` stops for you after the critique, the checklist, the build and the review. That is at least three extra replies on your phone for a one-line fix.
- The full interactive review pauses after every stage. Two stages repeat until two clean rounds in a row, and only stop to ask you at five rounds.
- So it should never be used for small fixes, art passes, tuning or making an approved test live.

### Cost per typical pass
| Use | Tokens | Basis |
|---|---|---|
| One reviewer | 20,000 to 38,000 | Measured by the authors on a 169-line design |
| Six reviewers | 176,520 | Same run, not counting the main chat |
| Full review, 10 reviewers, one round | 250,000 to 450,000 | **My estimate** for one of our briefs |
| Interactive review with repeats | 500,000 or more | **My estimate**; no measured run exists |
| `egm-lite` on a small fix | 40,000 to 90,000 extra | **My estimate** |

Reviewers took 27 to 44 seconds each in that run. Another of the authors' runs took about 18 minutes for all five stages. Their notes also record a run that hit its plan's usage limit mid-review.

### Smallest reversible proof
**The slice:** the brief for **lava channels in Molten Deep** (§48, item 4). It adds a hazard, slows movement, touches the red-only-for-danger rule and could clash with the Colossus's rising lava. Plan only, no game code.

1. I write the brief the normal way, 150 lines at most.
2. A plain fresh helper reviews it with a short prompt and no plugin. This is the control.
3. EGM runs stages 5 and 6 only (3 reviewers), given a one-page rules summary and the relevant code excerpt.
4. I check every finding against the code and list which review found what.

| Pass bar | Needed |
|---|---|
| Defects | At least 2 real ones, confirmed in the code, that I and the plain helper both missed |
| False alarms | No more than 1 in 3 findings |
| Cost | 150,000 tokens or less in total |
| Your time | No more than 1 extra reply from you |
| Behaviour | `game/` unchanged, checked with `git status` |

If the plain helper does as well, **skip EGM** and keep the plain helper, which needs no install.

### Verdict: TEST LATER
It fits one real need: checking a big gameplay brief before days go into it. The lava brief is the first good candidate. It has nothing to offer the current cast restyle or the voxel knights.

---

## 3. Install, switch off, undo
**Not run.** For a proof I would clone the exact commit into a temporary folder and load it for a separate test session only:

```
claude --plugin-dir <temporary clone>
```

That avoids a permanent install and pins the code. **Unverified:** whether a second Claude session can sign in from this cloud container. If it can't, I would come back to you before a normal install.

**To undo that kind of proof:**
1. End the test session and delete the temporary clone.
2. For Ponytail, run `node scripts/uninstall.js` from the clone **before** deleting it. From reading the script, it leaves the task board files behind, so also remove `~/.config/ponytail/` and `~/.claude/.ponytail-band`.
3. For EGM, delete its draft and report files.
4. Check that `~/.claude/settings.json` matches a copy taken before the test, and that `git status` is clean.

**If one is ever installed normally:**

| | Ponytail | EGM |
|---|---|---|
| Switch off | `claude plugin disable ponytail@ponytail` | `claude plugin disable egm@egm` |
| Remove | Step 2 above, then `claude plugin uninstall ponytail@ponytail` | `claude plugin uninstall egm@egm` |
| Remove its source | `claude plugin marketplace remove ponytail` | `claude plugin marketplace remove egm` |

## 4. Unverified
- What either plugin does when running here. Neither was run.
- Whether Ponytail's task board runs in cloud sessions. Its README says the display doesn't show there; the logging behind it was not confirmed.
- Ponytail's savings on a game like this one.
- EGM's cost with our file sizes, and whether its reviewers can find their way around `index.html`.
- Whether later versions behave the same. Any update needs a new look.

## 5. Drafted `CLAUDE.md` lines (NOT APPLIED)
Add only the block for a plugin that passes its proof and that Alonzo approves.

> **Ponytail (approved YYYY-MM-DD, efficiency passes only).** MIT. Source: github.com/DietrichGebert/ponytail, version 5.4.0, commit `<the commit tested>`. Off by default; `lite` only; task board off; no web address; never `/ponytail-task-to-pr` or `band import`. It never removes a toggle, an `ok`/`live` switch, a tuning value, a changelog entry or a rollback tag. Telegraphs, danger colours, pale warning edges, wind-up and hit-stop timing, comfort settings and touch sizes are required behaviour, not excess code. When it disagrees with this file, this file wins. Deleting an old look needs Alonzo's approval by name. No updates without a new audit.

> **Elephant-Goldfish (approved YYYY-MM-DD, large briefs only).** Apache-2.0. Source: github.com/google/elephant-goldfish-model, version 0.2.0, commit `<the commit tested>`. Use it only for a new mechanic, arena or system, before Alonzo sees the brief. Never for fixes, art passes, tuning or making an approved test live. Stages 5 and 6 only, one round, 150,000 tokens at most. Give reviewers the pillars, danger-colour rules and toggle rule, because they don't see this file. Reports go in the scratchpad, not the repo. Its findings are advice: check each against the code, and Alonzo still approves every step. No `/egm-bootstrap`, `/egm-lite` or OpenSpec mode. No updates without a new audit.

## Noticed along the way
`CLAUDE.md` is 136,000 characters, roughly 34,000 tokens read at the start of every session. That is far more than either plugin adds or is likely to save on a small pass. Moving the per-version history into its own document could be a cheaper win than both plugins, and needs no install. Not done; it would need its own approval.
