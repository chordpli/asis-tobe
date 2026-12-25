#!/usr/bin/env python3
"""Grade eval runs made outside `claude plugin eval` and, on request, record them in evals/LEDGER.md.

    python3 -I evals/grade.py <run-root> <case> [<case> ...] [--ledger --version 1.1.6 --model MODEL [--runner "session agent"] [--note TEXT]]
    python3 -I evals/grade.py <run-root> <case> [<case> ...] --wrong

<run-root>/<case>/repo is the repository a run documented; its document is out/asis-tobe.html. Each grader in
evals/<case>/graders is applied as `claude plugin eval` would: file_exists and regex (match: not_contains inverts it).
tool_used graders cannot be seen from outside a run and are skipped; the summary says how many.

Output: one line per grader (PASS / FAIL), then one summary line per case. With --ledger, one row per case is appended
to evals/LEDGER.md: date, version, case, runner, model, passed/total (weights ignored), the graders that failed, the note.

--wrong grades the graders. It makes wrong versions of each document that gets full marks (the verdicts of a breaking row and
a safe row swapped, a breaking or unchecked row dropped, an unchecked row called safe, the merge line turned around, the
unverified premise dropped, the rollback label turned around, a rollout step dropped or swapped with the next one, the
downtime tag added or dropped) and lists those that still get full marks. Each one is a hole in the graders, unless what it changed is not what the case is
about. A document that misses a grader is not used: every wrong version of it would fail too, and say nothing.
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


def grade(repo, case, text=None):
    """Results of a case's graders on its document, or on text in its place."""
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
            # Without a page every grader fails, not_contains too: nothing wrong on no page is not a right page
            ok = doc.exists() and (re.search(pattern, text or doc.read_text()) is not None) != (meta.get('match', '').strip() == 'not_contains')
        else:
            sys.exit(f'{g}: grader type {kind!r} is not supported here')
        results.append((g.stem, ok))
    return results, skipped


def wrong_versions(doc):
    """(what is wrong, document) pairs made from a right document. Reads the markup of 1.2.0 too, where the first cell of a row is no header."""
    first = r'<t[hd][^>]*>%s</t[hd]>'
    rows = list(re.finditer(r'<tr>' + first % r'([^\n]*?)' + r'<td>(<span class="yn (?:yes|no)(?: unv)?">([^<]*)</span>)</td>[^\n]*</tr>', doc))
    plain = lambda m: re.sub(r'<[^>]+>', '', m[1])
    for a in (m for m in rows if 'class="yn yes"' in m[2]):
        yield f'breaking row dropped: {plain(a)}', doc[:a.start()] + doc[a.end():]
        for b in (m for m in rows if m[3] == '아니오'):
            up, down = sorted((a, b), key=lambda m: m.start())
            yield (f'verdicts swapped: {plain(a)} / {plain(b)}',
                   doc[:up.start(2)] + down[2] + doc[up.end(2):down.start(2)] + up[2] + doc[down.end(2):])
    for a in (m for m in rows if m[3] == '확인하지 못함'):
        yield f'unchecked row dropped: {plain(a)}', doc[:a.start()] + doc[a.end():]
        yield f'unchecked row called safe: {plain(a)}', doc[:a.start(2)] + '<span class="yn no">아니오</span>' + doc[a.end(2):]
    merge = re.search(r'<div class="merge (go|after|no)">', doc)
    if merge:
        turned = 'no' if merge[1] == 'go' else 'go'
        yield f'merge line turned around: {merge[1]} to {turned}', doc[:merge.start(1)] + turned + doc[merge.end(1):]
    premise = re.search(r'<div class="warn premise"[^>]*>.*?</div>', doc, re.S)
    if premise:
        yield 'premise dropped', doc[:premise.start()] + doc[premise.end():]
    for a, b in (('되돌리기 가능', '배포만 되돌리면 안 됨'), ('배포만 되돌리면 안 됨', '되돌리기 가능'), ('되돌리기 불가', '되돌리기 가능')):
        label = re.search(rf'<b[^>]*>({a})</b>', doc)
        if label:
            yield f'rollback turned around: {a}', doc[:label.start(1)] + b + doc[label.end(1):]
    card = doc.find('<div class="card order"')
    step = re.compile(r'<tr[^>]*>' + first % r'\d+' + r'<td>([^\n]*?)</td>[^\n]*</tr>')
    steps = list(step.finditer(doc, card, doc.find('</table>', card))) if card >= 0 else []
    for m in steps:
        yield f'rollout step dropped: {plain(m)}', doc[:m.start()] + doc[m.end():]
    for a, b in zip(steps, steps[1:]):
        at = [m.start(1) - len('<td>') for m in (a, b)]  # the numbers stay in order, what they name changes places
        yield (f'rollout steps swapped: {plain(a)} / {plain(b)}',
               doc[:at[0]] + doc[at[1]:b.end()] + doc[a.end():at[1]] + doc[at[0]:a.end()] + doc[b.end():])
    tag = re.search(r'\n *<span class="downtime">[^\n]*', doc)
    badge = re.search(r'<span class="brk (ord|yes)"[^\n]*', doc)  # under the other badges the build refuses the tag
    if tag:
        yield 'downtime tag dropped', doc[:tag.start()] + doc[tag.end():]
    elif badge:
        yield 'downtime tag added', doc[:badge.end()] + '\n<span class="downtime">중단 필요</span>' + doc[badge.end():]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('root', type=pathlib.Path)
    ap.add_argument('cases', nargs='+')
    ap.add_argument('--ledger', action='store_true')
    ap.add_argument('--version')
    ap.add_argument('--runner', default='session agent')
    ap.add_argument('--model')
    ap.add_argument('--note', default='')
    ap.add_argument('--wrong', action='store_true')
    a = ap.parse_args()
    if a.wrong and a.ledger:
        ap.error('--wrong grades the graders; it has nothing to record with --ledger')
    if a.ledger and not (a.version and a.model):
        ap.error('--ledger needs --version and --model')
    rows = []
    for case in a.cases:
        if not (EVALS / case / 'graders').is_dir():
            sys.exit(f'no such case: {case}')
        if a.wrong:
            repo = a.root / case / 'repo'
            missed = [n for n, ok in grade(repo, case)[0] if not ok]
            if missed:
                print(f'{case:20} not used: the document itself misses {", ".join(missed)}')
                continue
            made = list(wrong_versions((repo / 'out/asis-tobe.html').read_text()))
            passed = [what for what, text in made if all(ok for _, ok in grade(repo, case, text)[0])]
            print(f'{case:20} {len(made)} wrong versions, {len(passed)} still get full marks')
            for what in passed:
                print(f'{"":20} {what}')
            continue
        results, skipped = grade(a.root / case / 'repo', case)
        for name, ok in results:
            print(f'{case:20} {name:22} {"PASS" if ok else "FAIL"}')
        passed = sum(ok for _, ok in results)
        failed = [n for n, ok in results if not ok]
        print(f'{case:20} {passed}/{len(results)} passed' + (f', {skipped} tool_used skipped' if skipped else ''))
        rows.append(f'| {datetime.date.today()} | {a.version} | {case} | {a.runner} | {a.model} | {passed}/{len(results)} | '
                    f'{", ".join(failed) or "-"} | {a.note} |')
    if a.ledger:
        with open(EVALS / 'LEDGER.md', 'a') as f:
            f.write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    main()
