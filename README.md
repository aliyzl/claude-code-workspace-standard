# Claude Code Workspace Standard

A written standard for keeping **everything about a project that is not code** in one trustworthy folder, so that a
Claude Code session can pick the project up after a compaction, a restart or a machine move without the owner
explaining it again.

It was distilled from several long-running workspaces kept with Claude Code: products in production, shared build
servers, and several sessions working at once. Every rule names the failure it prevents.

## Use it

Give your agent one line:

> Read `WORKSPACE-STANDARD.md` and set up a workspace for `<project>` at `<path>`.

The standard is self-contained. The agent needs nothing else, apart from your own preferences (language, timezone,
commit identity), which it reads from your `CLAUDE.md` or memory, or asks you for (§0.1).

For everyday work, install the skill in [`skills/workspace-standard/`](skills/workspace-standard/SKILL.md) instead
of having every session read the whole standard. It is the standard's working form: what to read, where a file goes,
streams, the contracts map, handing over between tools, and a check script that costs no tokens. It works in Claude
Code, Codex and Antigravity.

## Make it yours

The standard is generic and meant to be shared. Do not fork it to add your preferences. Keep them in **a private
repository of your own** (for example `workspace-private`): an `OWNER-PROFILE.md` with your language, timezone, git
identity, delegation rules and stock phrases; a memory note that every new project installs on day one; and any
servers and tools you reuse across projects.

Then keep **one local entry file** that points an agent to your profile first and to this standard second. The profile
outranks the standard's defaults, and the standard stays clean for everyone else. §0.2 of the standard explains the
layout, and §18 has the `OWNER-PROFILE.md` template.

## What is here

| path | what it is |
| --- | --- |
| [`WORKSPACE-STANDARD.md`](WORKSPACE-STANDARD.md) | the standard: layout, document kinds, rules, secrets, git, Claude memory, multi-session work, a bootstrap procedure, a verification checklist and copy-ready templates |
| [`example/`](example/README.md) | a fully worked, fictional workspace (`acme-shop`) after its first three days, mapped rule by rule to the standard |
| [`skills/workspace-standard/`](skills/workspace-standard/SKILL.md) | the working form of the standard as an agent skill, with `scripts/check-workspace.py`, a layout check that proves it can fail |

## The ideas in one screen

1. **Answer in a file, then summarise in chat.** A chat window is not memory.
2. **Registers vs records.** A register says what is true now: undated, edited in place, checked against reality,
   and short (an entry point that grew to 2,379 lines stopped being read). A record says what happened: dated, and
   never rewritten.
3. **Every number carries its date and the command that measured it.** "I could not check this" is an entry, not a
   silence.
4. **Before you believe a number, ask which result would have been impossible.** A check that cannot fail proves
   nothing, and that applies to your own scans too.
5. **Link, never copy**, anything a code repository owns.
6. **Secrets never land in the workspace in plaintext.** Ask for access, not secrets. Scan by whole token
   family, and print counts, never matches. Enforce it with a git hook and a CI job, not a sentence. Git history is permanent.
7. **Never block on the owner.** Questions wait in a file. Decisions taken under delegation are recorded with their
   reason and their cost to reverse.
8. **Several sessions, one checkout:** commit with `git commit --only <paths>`. Permission does not travel between
   sessions. Shared memory directories get appends, not rewrites.
9. **The laptop's SSD is a consumable.** AI-driven development can write terabytes a day; one laptop wrote 1.77 TB in
   a single day. Databases, container stacks, full test suites and large installs run on a development server. That
   is enforced on the machine by a user-level warning, a hook and a write-rate alarm, not left to a project's memory
   (§10).

```
workspace/
├── README.md  RESUME-HERE.md  NEEDS-A-PERSON.md  THIS-MACHINE.md   ← registers, read first
├── records/<date>/                                                  ← what happened; never rewritten
├── reports/<date>-<topic>/{README.md, evidence/}                    ← investigations behind decisions
├── servers/<name>-<ip>/                                             ← what we may and may not do on each machine
├── tools/                                                           ← scripts that outlive a session
└── claude-memory/                                                   ← a copy of Claude's memory, so it travels
```

## License

[MIT](LICENSE).
