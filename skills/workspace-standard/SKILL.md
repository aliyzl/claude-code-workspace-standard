---
name: workspace-standard
description: Use when setting up, tidying, checking or reading a project's workspace (the folder that holds everything about a project that is not code), when deciding where a new file or folder goes, when handing work to another session or another AI tool (Claude Code, Codex, ChatGPT, Antigravity), when RESUME-HERE.md or another register has grown long, or when an agent spends many tokens just finding where the work stands. Also in Persian: «ورک‌اسپیس», «فولدربندی», «کجا بذارم», «هندآف», «ادامه بده», «توکن زیاد مصرف می‌شه». It is the working form of WORKSPACE-STANDARD.md; open that file only for a section this skill names.
---

# Workspace standard: the working form

The full standard ([WORKSPACE-STANDARD.md](../../WORKSPACE-STANDARD.md), about 73 KB) is the reference. This skill
is what a session needs day to day. Open a section (§) of the standard only when a step below names it. Reading the
whole standard costs more than most tasks. If this folder was copied out of the standard's repository, the standard
is at <https://github.com/aliyzl/claude-code-workspace-standard>.

**The cost this prevents:** every session pays for whatever it reads before it can work. Long entry points, rules
spread across files, and no map of what depends on what make each new session read the project again. When work
passes between tools at a usage limit, that cost is paid again in every tool.

## 1. Read only this much

1. `AGENTS.md`: the rules. Every tool loads it.
2. `RESUME-HERE.md`: the project at a glance. With streams (section 4), it is an index of one row per stream.
3. The stream the task belongs to: its `README.md` (scope, files, rules, tests) and `STATUS.md` (where it stands).
4. The contracts map (section 5), only the rows for the shared files your change touches.

Then open only the files the stream names. Search (`rg`, `grep`) before you open a large file, and read the function,
not the file. Do not read `records/`, archives or the git history unless the task needs that history. If the task
fits no stream, say so before reading further.

## 2. Where the workspace lives

- **Inside the code repository as `workspace/`**, when one repository is the project and it moves between machines
  or tools by `git pull`. The state then travels with the code.
- **Beside the repositories, as its own git repository**, when the project spans several repositories (§2).

The layout is the same in both cases:

```text
AGENTS.md                  rules for every tool (in the repository root, or in the workspace when it is its own repo)
workspace/
├── README.md              what this folder is; links to the read order in AGENTS.md
├── RESUME-HERE.md         register · entry point, or the index of streams
├── NEEDS-A-PERSON.md      register · what only a person can decide or do
├── THIS-MACHINE.md        register · paths and versions, measured, with commands
├── streams/<stream>/      README.md (stable) + STATUS.md (current), when there are two or more areas of work
├── records/YYYY-MM-DD/    what happened: <stream>--<topic>.md, never rewritten
├── reports/YYYY-MM-DD-<topic>/   an investigation: README.md verdict + evidence/
└── deliverables/          finished documents for people outside the agent loop
docs/contracts.md          the map of what depends on what (or workspace/contracts.md)
docs/archive/YYYY-MM-DD-<topic>/  superseded documents, with a README that says so
```

Add any other folder from the table in §3 only when its first real file exists.

## 3. Registers and records

- A **register** says what is true now. It is edited in place, carries a `**Kind:** register · **Last checked:**`
  line, and done items are deleted, not ticked.
- A **record** says what happened. It is dated, sits in `records/YYYY-MM-DD/`, and is never rewritten; a correction is
  a new record.
- **One fact, one place.** Link to it; never copy it.
- **Budgets:** `RESUME-HERE.md` 150 lines, or 60 when it is an index of streams; a stream's `STATUS.md` 100 lines;
  any other register about two screens. When a register passes its budget, move its history into a record in the same
  edit. *An entry point that grew to 3,255 lines was re-read, whole, by every session.*

## 4. Streams: one area of work, one place

Use streams when a project has two or more areas of work that change independently (an app, a pipeline, an
integration, operations), or when several sessions or tools take turns. Split by **area of code or responsibility**,
never by activity such as "testing" or "archive". A stream is §11's role file made into a folder.

- `streams/<stream>/README.md` (register, stable): what the stream covers, the files it owns (path and one line each,
  with a warning on any very large file), the contracts it reads and writes, its rules, its targeted test commands,
  and links to its history.
- `streams/<stream>/STATUS.md` (register, current): **Now**, **Open problems** (each with a link to its record),
  **Next** (numbered), **Branch** (the open one, or none).
- `RESUME-HERE.md` becomes: standing facts, one row per stream (where it stands, next), traps that already cost
  something.
- Branches are named `<stream>/<topic>`; commits `<type>(<stream>): <summary>`; records
  `records/YYYY-MM-DD/<stream>--<topic>.md`. Then `git log`, the records folder and the branch list all answer
  "what was done on X" without reading anything else.

## 5. The contracts map

One file lists everything that more than one stream reads or writes. Build it from the code (`grep` for each file
name and constant), not from memory, and name the commit it was checked against.

| What | Written by | Read by | If you change it, also change / run |
| --- | --- | --- | --- |

Add three more lists under it: constants copied in more than one place, modules that import each other, and the test
command per area. *Without it, an agent either reads the whole project before a change or breaks another stream.*

## 6. Where a new file or folder goes

| What | Where |
| --- | --- |
| Rules for every agent | `AGENTS.md` (one file; others link to it) |
| Standing technical rules and maps | `docs/` |
| A stream's scope / its current state | `streams/<stream>/README.md` / `STATUS.md` |
| What happened, and how it was checked | `records/YYYY-MM-DD/<stream>--<topic>.md` |
| An investigation behind a decision | `reports/YYYY-MM-DD-<topic>/` |
| A question or decision for the owner | `NEEDS-A-PERSON.md` |
| A script that outlives the session | `tools/`, listed in `tools/README.md` |
| Superseded documents | `docs/archive/YYYY-MM-DD-<topic>/` |
| Throwaway output | `scratch/` (git-ignored, never linked from a register) |

**New folders.** A folder must have a row in the project's own version of this table before it is created. If
nothing fits, write the question in `NEEDS-A-PERSON.md` and use `scratch/` meanwhile. A new top-level folder needs
the owner's word and a `README.md` saying what belongs in it. No empty placeholder folders. Names: lowercase ASCII
words joined by hyphens, no spaces; dated folders `YYYY-MM-DD-<topic>`. Data names that code already reads keep their
names until the code changes; list them as exceptions in `AGENTS.md`.

## 7. Handing over between sessions and tools

- **One rules file.** `AGENTS.md` holds the read order and every rule. Codex, Antigravity and recent Claude Code load
  it by themselves. If a tool does not, its own file only points to it (`CLAUDE.md` holding `@AGENTS.md` plus any
  Claude-only lines). The workspace `README.md` links to the read order instead of repeating it.
- **Finish every work batch with these five steps, before the session ends or hits its limit:**
  1. rewrite the stream's `STATUS.md` (Now, Open problems, Next, Branch); delete what is done;
  2. update the stream's row in `RESUME-HERE.md` if its headline changed;
  3. write the record: what changed, how it was checked (commands and results), what is **not** verified, what next;
  4. commit on the stream branch, or list the uncommitted work in `STATUS.md`;
  5. give the owner the start line for the next chat:
     `Project: <name>. Stream: <stream>. Task: <task>. Read AGENTS.md, then continue from workspace/streams/<stream>/STATUS.md.`
- **A change made where the target machine cannot check it** (another OS, no data, no devices) ships with a one-time
  checklist at the top level of the workspace, announced at the top of `AGENTS.md` and deleted when done.
- **A fresh chat is cheaper than a long one.** After three or four finished batches, or when the context is heavy,
  finish the handoff and start a new chat. Use compaction only in the middle of an unfinished task.

## 8. Working lean

- Match the ceremony to the size. A small change needs no spec, no plan file and no review subagent; settle open
  product questions in a few lines of chat, then build. Keep written designs and independent reviews for multi-part
  work and risky surfaces (file formats, money, security, data).
- Run the targeted test while working and the area's full suite once at the end of the batch.
- A very large source file is a cost every session pays. Name it in the stream README, read by function, and split it
  when the stream has time.
- To know whether a change in method saved anything, record a baseline first (events, bytes and tool calls per work
  batch, measured from the session logs) and compare against it (§7).

## 9. Checks that cost no tokens

Run these at the end of a batch and read their output, not the files. Each one can prove it can fail.

- `python3 -I <this skill>/scripts/check-workspace.py workspace` (`--self-test` first on a new machine): top-level
  files, entry-point budgets, kind headers, dated names outside `records/`, empty folders, incomplete streams, names
  that differ only by case.
- `python3 -I tools/check-links.py` (§18): broken links in live documents.
- `tools/scan-secrets.sh --self-test`, then `tools/scan-secrets.sh .` (§8, §18), enforced by a pre-commit hook
  (`git config core.hooksPath .githooks`, once per clone) and a CI job, because a rule only a model follows has
  already failed once.

## 10. Slimming a workspace that grew

Do it as one batch, on its own branch, with no code changes in it.

1. **Measure first:** `wc -l` of every register, the number of top-level files, and `check-workspace.py`.
2. **Move the long entry point, never delete it:** `git mv` the old `RESUME-HERE.md` to
   `records/<today>/<stream>--resume-here-before-<change>.md`, adjust only its relative links, and write the new index.
3. **Find the streams in the code,** not in the old documents: which folders change together, and who reads what.
4. **Write each stream's README and STATUS** from the latest records. Mark anything not re-checked as not verified.
5. **Write the contracts map** from `grep`. Translate or move rule documents without changing a rule; for a
   translation, compare every number in both versions with a script.
6. **Move stray top-level files by kind** (§4). Superseded documents go to `docs/archive/` with a README that says
   they are history. Repoint live links in the same commit.
7. **Run section 9's checks**, scan the history for secrets before the first push, and write the record of the
   restructure, listing every call you made that the owner may want to reverse.

## 11. Install

- **Claude Code:** link or copy this folder to `~/.claude/skills/workspace-standard/`.
- **Codex:** `~/.agents/skills/workspace-standard/` (older versions: `~/.codex/skills/`).
- **Antigravity:** a global skills folder under `~/.gemini/` (the path differs between versions; see its docs).
- **For one project, in every tool at once:** copy this folder into the repository at
  `.agents/skills/workspace-standard/` (read by Codex and Antigravity) and add one line to `AGENTS.md` pointing to it,
  so a tool without skills reads it as a file. Note the commit it was copied from; update it from the standard, not by
  hand.
