#!/usr/bin/env python3
"""Usage: python3 -I check-workspace.py [workspace_dir] [--allow NAME]...
       python3 -I check-workspace.py --self-test
(On Windows, `python` instead of `python3`.)

Checks the layout of a workspace built to WORKSPACE-STANDARD.md, so that nobody has to read the files to find drift.
Prints one line per finding and never prints file contents. Exit code 1 if there is any error.

Errors:
  top-level  a file at the top level that is not a register the standard names (§3, §5) or one passed with --allow
  budget     an entry point over its line budget: RESUME-HERE.md 150 lines, or 60 when streams/ exists (it is then an
             index); a <ROLE>-RESUME-HERE.md 150; streams/<name>/STATUS.md 100
  header     a register without a `Kind:` line in its first 8 lines: a top-level .md, a folder's README.md, a STATUS.md
  dated      a file or folder named with an ISO date outside records/, reports/, ledgers/, deliverables/, snapshots/
             or a folder whose name contains "archive"
  empty      an empty folder, or one holding only .gitkeep: scaffolding that looks like information
  stream     a streams/<name>/ folder without both README.md and STATUS.md
  case       two names in one folder that differ only by case: one silently replaces the other on a
             case-insensitive disk (macOS, Windows)
Warnings (exit code unaffected):
  long       any other top-level register over 300 lines
  name       a name with a space or a non-ASCII letter, outside the frozen folders (records/, ledgers/, snapshots/,
             evidence/, reference/): scripts and links break on them

Skipped: .git, node_modules, scratch, secrets, claude-memory (a copy), __pycache__, .venv, .DS_Store. Records are
never checked for headers or names, because they are never rewritten. AGENTS.md and CLAUDE.md need no header: tools
load them as they are. Links are checked by check-links.py, secrets by scan-secrets.sh.
--self-test builds one sample per rule with a planted fault and one clean sample, and fails unless every fault is
caught by its own rule and the clean sample passes.
"""
import re
import sys
import tempfile
from pathlib import Path

SKIP = {'.git', 'node_modules', 'scratch', 'secrets', 'claude-memory', '__pycache__', '.venv', '.DS_Store'}
FROZEN = {'records', 'ledgers', 'snapshots', 'evidence', 'reference'}
NO_HEADER = {'AGENTS.md', 'CLAUDE.md'}
TOP_ALLOWED = {'README.md', 'RESUME-HERE.md', 'NEEDS-A-PERSON.md', 'THIS-MACHINE.md', 'DEPLOYED-NOW.md',
               'NEXT-WORK.md', 'MOVING-TO-ANOTHER-MACHINE.md', 'WHAT-WENT-WRONG.md', 'AGENTS.md', 'CLAUDE.md',
               '.gitignore', '.DS_Store'}
ROLE_RESUME = re.compile(r'^[A-Z0-9]+(?:-[A-Z0-9]+)*-RESUME-HERE\.md$')
DATED_HOMES = {'records', 'reports', 'ledgers', 'deliverables', 'snapshots'}
ISO_DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
BUDGET_INDEX, BUDGET_RESUME, BUDGET_STATUS, BUDGET_OTHER = 60, 150, 100, 300


def lines(path):
    try:
        return path.read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError:
        return []


def has_header(path):
    return any('Kind:' in line for line in lines(path)[:8])


def case_collisions(names):
    """Names that equal another name in the same folder when case is ignored."""
    seen = {}
    for name in names:
        seen.setdefault(name.lower(), []).append(name)
    return sorted(n for group in seen.values() if len(group) > 1 for n in group)


def walk(root):
    """Yield every path under root except the skipped folders."""
    stack = [root]
    while stack:
        here = stack.pop()
        for child in sorted(here.iterdir()):
            if child.name in SKIP:
                continue
            yield child
            if child.is_dir() and not child.is_symlink():
                stack.append(child)


def check(root, allow=()):
    root = Path(root)
    errors, warnings = [], []
    rel = lambda p: p.relative_to(root).as_posix()
    has_streams = (root / 'streams').is_dir()

    for entry in sorted(root.iterdir()):
        if entry.is_file() and entry.name not in TOP_ALLOWED and entry.name not in allow \
                and not ROLE_RESUME.match(entry.name):
            errors.append(('top-level', rel(entry), 'move it into a folder by kind or topic (§3, §4)'))

    for name in case_collisions([e.name for e in root.iterdir()]):
        errors.append(('case', name, 'another name here differs only by case'))

    for entry in sorted(root.glob('*.md')):
        n = len(lines(entry))
        if entry.name == 'RESUME-HERE.md':
            limit = BUDGET_INDEX if has_streams else BUDGET_RESUME
            if n > limit:
                errors.append(('budget', rel(entry), f'{n} lines, budget {limit}'))
        elif ROLE_RESUME.match(entry.name):
            if n > BUDGET_RESUME:
                errors.append(('budget', rel(entry), f'{n} lines, budget {BUDGET_RESUME}'))
        elif n > BUDGET_OTHER:
            warnings.append(('long', rel(entry), f'{n} lines, about two screens is the aim'))

    for path in walk(root):
        parts = path.relative_to(root).parts
        in_records = parts[0] == 'records'
        frozen = bool(FROZEN & set(parts[:-1]))
        if path.is_dir():
            content = [c for c in path.iterdir() if c.name not in ('.DS_Store',)]
            if not content or all(c.name == '.gitkeep' for c in content):
                errors.append(('empty', rel(path), 'create a folder when its first real file exists'))
            for name in case_collisions([c.name for c in content]):
                errors.append(('case', rel(path / name), 'another name here differs only by case'))
        if ISO_DATE.search(path.name):
            ancestors = {p.lower() for p in parts[:-1]}
            if not (ancestors & DATED_HOMES or any('archive' in p for p in ancestors)):
                errors.append(('dated', rel(path), 'dated files belong in records/ or reports/ (§4)'))
        if not frozen and (' ' in path.name or not path.name.isascii()):
            why = 'space' if ' ' in path.name else 'non-ASCII'
            warnings.append(('name', rel(path), f'{why}: use lowercase ASCII words joined by hyphens (§4)'))
        if path.is_file() and path.suffix == '.md' and not in_records:
            is_register = len(parts) == 1 or path.name in ('README.md', 'STATUS.md')
            if is_register and parts[0] not in ('reports', 'ledgers') and path.name not in NO_HEADER \
                    and not has_header(path):
                errors.append(('header', rel(path), 'add the **Kind:** line under the title (§4)'))

    if has_streams:
        for stream in sorted(p for p in (root / 'streams').iterdir() if p.is_dir()):
            status = stream / 'STATUS.md'
            missing = [f for f in ('README.md', 'STATUS.md') if not (stream / f).is_file()]
            if missing:
                errors.append(('stream', rel(stream), 'missing ' + ' and '.join(missing)))
            elif len(lines(status)) > BUDGET_STATUS:
                errors.append(('budget', rel(status), f'{len(lines(status))} lines, budget {BUDGET_STATUS}'))
    return errors, warnings


def report(root, errors, warnings):
    for level, items in (('ERROR', errors), ('warn ', warnings)):
        for rule, path, detail in items:
            print(f'{level} {rule:9} {path}  ({detail})')
    print(f'check-workspace: {len(errors)} error(s), {len(warnings)} warning(s) in {root}')


def self_test():
    def make(base, files):
        for name, text in files.items():
            p = base / name
            if name.endswith('/'):
                p.mkdir(parents=True, exist_ok=True)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding='utf-8')
    head = '# T\n\n**Kind:** register · **Last checked:** 2026-01-01\n'
    clean = {'README.md': head, 'RESUME-HERE.md': head, 'records/2026-01-01/event.md': '# e\n',
             'streams/shop/README.md': head, 'streams/shop/STATUS.md': head}
    faults = {
        'top-level': {'notes.md': head},
        'budget': {'RESUME-HERE.md': head + 'x\n' * 200},
        'header': {'NEEDS-A-PERSON.md': '# no header\n'},
        'dated': {'design/2026-01-02-plan.md': head},
        'empty': {'later/': ''},
        'stream': {'streams/bot/README.md': head},
        'name': {'old notes/README.md': head},
    }
    failed = 0
    if case_collisions(['Notes.md', 'notes.md', 'other.md']) != ['Notes.md', 'notes.md'] or case_collisions(['a', 'b']):
        print('self-test: the "case" rule did not separate a collision from distinct names')
        failed += 1
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / 'clean'
        make(base, clean)
        errors, warnings = check(base)
        if errors or warnings:
            print(f'self-test: the clean sample was flagged: {errors + warnings}')
            failed += 1
        for rule, files in faults.items():
            base = Path(tmp) / rule
            make(base, {**clean, **files})
            errors, warnings = check(base)
            found = {f[0] for f in errors + warnings}
            if rule not in found:
                print(f'self-test: the planted "{rule}" fault was not caught')
                failed += 1
    if failed:
        print(f'self-test FAILED ({failed} problem(s))')
        return 1
    print(f'self-test: {len(faults) + 1}/{len(faults) + 1} planted faults caught, clean sample passed')
    return 0


def main(argv):
    if '--self-test' in argv:
        return self_test()
    allow, paths, it = [], [], iter(argv)
    for arg in it:
        if arg == '--allow':
            allow.append(next(it, ''))
        else:
            paths.append(arg)
    root = Path(paths[0]) if paths else (Path('workspace') if Path('workspace').is_dir() else Path('.'))
    if not root.is_dir():
        print(f'check-workspace: {root} is not a folder')
        return 1
    errors, warnings = check(root, set(allow))
    report(root, errors, warnings)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
