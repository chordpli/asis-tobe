#!/usr/bin/env python3
"""Grade eval runs made outside `claude plugin eval` and, on request, record them in evals/LEDGER.md.

    python3 -I evals/grade.py <run-root> <case> [<case> ...] [--ledger --version 1.1.6 --runner "session agent" [--note TEXT]]

<run-root>/<case>/repo is the repository a run documented; its document is out/asis-tobe.html. Each grader in
evals/<case>/graders is applied as `claude plugin eval` would: file_exists and regex (match: not_contains inverts it).
tool_used graders cannot be seen from outside a run and are skipped; the summary says how many.

Output: one line per grader (PASS / FAIL), then one summary line per case. With --ledger, one row per case is appended
to evals/LEDGER.md: date, version, case, runner, passed/total (weights ignored), the graders that failed, the note.
Dependencies: standard library only.
"""
import argparse
import datetime
import pathlib
import re
import sys

EVALS = pathlib.Path(__file__).resolve().parent


def grader_meta(path):
    head = path.read_text().split('---')[1]
    return dict(re.findall(r"^(\w+):\s*(.*)$", head, re.M))


def grade(repo, case):
    results, skipped = [], 0
    for g in sorted((EVALS / case / 'graders').glob('*.md')):
        meta = grader_meta(g)
        kind = meta.get('type')
        if kind == 'tool_used':
            skipped += 1
            continue
        if kind == 'file_exists':
            ok = (repo / meta['path']).exists()
        elif kind == 'regex':
            pattern = meta['pattern'].strip()
            if pattern[:1] == pattern[-1:] == "'":
                pattern = pattern[1:-1].replace("''", "'")
            doc = repo / 'out/asis-tobe.html'
            hit = doc.exists() and re.search(pattern, doc.read_text()) is not None
            ok = (not hit) if meta.get('match', '').strip() == 'not_contains' else hit
        else:
            sys.exit(f'{g}: grader type {kind!r} is not supported here')
        results.append((g.stem, ok))
    return results, skipped


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('root', type=pathlib.Path)
    ap.add_argument('cases', nargs='+')
    ap.add_argument('--ledger', action='store_true')
    ap.add_argument('--version')
    ap.add_argument('--runner', default='session agent')
    ap.add_argument('--note', default='')
    a = ap.parse_args()
    if a.ledger and not a.version:
        ap.error('--ledger needs --version')
    rows = []
    for case in a.cases:
        if not (EVALS / case / 'graders').is_dir():
            sys.exit(f'no such case: {case}')
        results, skipped = grade(a.root / case / 'repo', case)
        for name, ok in results:
            print(f'{case:20} {name:22} {"PASS" if ok else "FAIL"}')
        passed = sum(ok for _, ok in results)
        failed = [n for n, ok in results if not ok]
        print(f'{case:20} {passed}/{len(results)} passed' + (f', {skipped} tool_used skipped' if skipped else ''))
        rows.append(f'| {datetime.date.today()} | {a.version} | {case} | {a.runner} | {passed}/{len(results)} | '
                    f'{", ".join(failed) or "-"} | {a.note} |')
    if a.ledger:
        with open(EVALS / 'LEDGER.md', 'a') as f:
            f.write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    main()
