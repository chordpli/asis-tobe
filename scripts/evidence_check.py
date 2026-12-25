#!/usr/bin/env python3
"""Check mechanically that the evidence references in a finished document resolve in the real repositories. Catches paths that do not exist, line numbers past the end of a file, and commits that do not exist.

    python3 -I evidence_check.py <doc.html> [--repo PATH[@TOBE[..ASIS]]] [--repo ...]

    --repo ~/src/server@WORKTREE..8243b68 --repo ~/src/app@a1b2c3d..9f8e7d6

PATH is a git repo. TOBE is a commit-ish, or WORKTREE (the default) for the files on disk, which covers uncommitted work. ASIS is the base commit-ish; without it an AS-IS reference is reported as unchecked, not as an error. The separator is the last `@` in the argument (only when what follows contains no `/`) and the first `..` after it, so a path may contain `..` or `@` in the middle of a directory name, but a commit-ish may not contain `@` or `..`. Give --repo once per repo of a multi-repo change. With no --repo the script only lists the references it found and exits.

What it extracts, from `<code>` elements:
- file references: `path/to/file.ext`, optionally `:N` or `:N-M`. A bare `:N` code in the same parent element after a file reference inherits that file. Skipped: a bare name without `/` or a line number that resolves nowhere (a tool or script name such as diff_boxes.py; it is not counted in `refs`, except with no --repo, where nothing is resolved and it is listed), URLs, text with a space, MIME types, routes that start with `/` and have no source extension (/api/..., /v1/...), a bare `:N` that is a usual port (`:8080`), a path behind a shell variable (`$HOME/x.json`), a branch of one of the given repos (`fix/x`, `origin/fix/x`) that is no file there, and anything that is not a path with a `/` or a known source extension. Like the bare name, such a branch is not counted in `refs`, except with no --repo, or as an AS-IS reference with no ASIS commit (unchecked)
- shas: 7 to 40 hex characters with at least one digit and one letter a-f (so 1500000 is not a sha). Skipped: codes inside line diffs (`.dv`) and codes in a block that mentions sha256 (a file digest is not a commit)
A reference is AS-IS when AS-IS stands right before the `<code>` (AS-IS `a.py:3`, AS-IS: `a.py:3`) or `(AS-IS)` right behind it, when it stands in a list that such a mark opens (AS-IS `a.py:3`, `b.py:5`), when an enclosing element is the AS-IS side (`.side.a`, `.frame.a`, `.logrow .la`, an AS-IS note of a capture), or when it sits in a table column whose header starts with AS-IS (or says 지금 or Now next to a column 바뀐 뒤, 이대로 나가면, After, or If shipped as is). TO-BE beside a path wins over the place it stands in. Everything else is TO-BE. A bare `:N` inherits the side of the file it follows. The marks are in capitals: "kept as-is" is none.
A side or a file that the text leaves open is still read this way, and marked for render.py, which makes no link then. The side is open for a path with no mark right beside it when its paragraph, list item or cell, or the first cell of its row, names the other side, or a commit, a branch or a release (a sha, HEAD, main, v1.2.0, 기준 커밋), anywhere else (only a mark of a path behind it says nothing about it: `a.py:3`, AS-IS `b.py:5`). It is open too where a mark without brackets stands right behind the path (`a.py:3` AS-IS). The file is open for a bare `:N` that does not follow its file in a list (`a.py:3`, `:9`).

What it finds:
- missing-file: the path exists at the expected side in none of the repos (TO-BE ref or the disk; AS-IS commit)
- line-range: the file exists but has fewer lines than N (or M), or the range is empty or reversed
- asis-only: a reference not marked AS-IS that resolves only at the AS-IS commit (the file was removed or renamed; the document should label it AS-IS)
- unknown-sha: a sha that is a commit in none of the repos (a hex value right after md5, sha1, sha256, checksum, 체크섬, or 해시 is taken for a checksum and skipped)
- unchecked: an AS-IS reference when no repo was given an ASIS commit (informational)
- maybe-branch: would be missing-file, but reads like a branch of a repo that was not given: no line number, no file extension, a first segment such as fix/, feat/, release/, or origin/, and no given repo has a top-level directory of that name (informational; when it is meant as a path, it is a missing file)
- bad-path: a path with a `..` segment or starting with `/` or `-` plus a source extension; it is never given to git or the disk

What it cannot do: tell whether the line supports the claim. A reference that resolves can still point at the wrong line. A person reads that.

Output: one line per finding, `kind | html line | reference | detail`. The last line is a JSON of counts per kind plus `refs`, the number of references extracted. With no --repo, every extracted reference is listed as `ref | html line | reference | AS-IS or TO-BE`.
Exit code: 0, or 2 when the document cannot be read, a --repo is not a git repo, or a given commit does not resolve. Findings do not change the exit code.
Git is run with a list argv, never through a shell. Paths come from an untrusted document.
Dependencies: standard library only, plus the git binary.
"""
import html
import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser

EXTS = {'rs', 'py', 'js', 'jsx', 'ts', 'tsx', 'mjs', 'cjs', 'html', 'css', 'scss', 'sql', 'toml', 'json', 'yml', 'yaml', 'md',
        'kt', 'kts', 'java', 'swift', 'go', 'rb', 'sh', 'c', 'cc', 'cpp', 'h', 'hpp', 'cs', 'dart', 'vue', 'svelte', 'php',
        'xml', 'gradle', 'proto', 'graphql', 'tf', 'lock', 'env', 'ini', 'cfg', 'txt', 'plist', 'storyboard', 'xib'}
MIME_PREFIXES = ('application/', 'text/', 'image/', 'audio/', 'video/', 'multipart/', 'font/')
BLOCK_TAGS = {'li', 'p', 'td', 'th', 'tr', 'div', 'section', 'h1', 'h2', 'h3', 'h4', 'summary', 'dd', 'dt', 'ul', 'ol', 'table'}
VOID_TAGS = {'br', 'img', 'input', 'meta', 'link', 'hr', 'col', 'source', 'wbr', 'area', 'base', 'embed', 'track'}
REF_RX = re.compile(r'^([A-Za-z0-9_.@+~/-]+?)(?::(\d+)(?:-(\d+))?)?$')
ROUTE_RX = re.compile(r'^((?:[A-Za-z0-9_.@+~$()\[\]-]+/)+[A-Za-z0-9_.@+~$()\[\]-]+?)(?::(\d+)(?:-(\d+))?)?$')    # app/[id]/page.tsx, app/(shop)/cart.tsx, users.$id.tsx
BARE_RX = re.compile(r'^:(\d+)(?:-(\d+))?$')
PORTS = {'3000', '3001', '3306', '4000', '4200', '5000', '5173', '5432', '5672', '6379', '8000', '8080', '8081', '8443', '8888', '9000', '9090', '9092', '9200', '27017'}
# In the text of a block one character stands for each <code>: a path, a commit or a branch, anything else
P, C, X = '\ue000', '\ue001', '\ue002'
MARK = r'(?:AS-IS|TO-BE)\s*(?:[:(—–-]\s*)?'
LIST = r'\s*(?:,|·|(?:, ?)?(?:and|과|와|및|그리고))\s*'
BEFORE_RX = re.compile(rf'((?:AS-IS|TO-BE)[\s/→,·+&-]*(?:와|과|and|or|vs\.?)?\s*)?{MARK}$')    # the mark of a path: right before it (「AS-IS/TO-BE: `a.py:3`」 is none), or in brackets right behind it
BEHIND_RX = re.compile(r'\s*(?:\((?:AS-IS|TO-BE)(?: ?커밋| commit)?\)|, ?(?:AS-IS|TO-BE)\))')
LISTED_RX = re.compile(f'{MARK}{P}(?:{LIST}[{P}{C}{X}])*{LIST}$')    # the path stands in a list, and the mark before its first path
OTHERS_RX = re.compile(f'{MARK}(?={P})')    # the marks of other paths: 「`a.py:3`, AS-IS `b.py:5`」 leaves the first one plain
NEXT_RX = re.compile(rf'{P}(?:{LIST}(?:{MARK})?|\s*\(\s*{MARK})$')    # what may stand between a file and a bare :N of it
BRANCH_PREFIXES = {'fix', 'feat', 'feature', 'hotfix', 'bugfix', 'chore', 'refactor', 'release', 'revert', 'origin', 'upstream'}
# A commit, a branch or a release the text names, as code and in plain words. This script does not know which side that is
COMMIT_RX = re.compile(rf'[0-9a-f]{{7,40}}|HEAD(?:[~^]\d*)*|main|master|develop|dev|trunk|staging|AS-IS|TO-BE|(?:{"|".join(sorted(BRANCH_PREFIXES))})/[^\s.]+(?:\.\d+)*|v\d+(?:\.\d+)+|git show [^\s:]+:\S+')
BRANCH_RX = re.compile(rf'{C}|\borigin/|(?<![A-Za-z0-9_./-])(?:HEAD|(?:main|master|develop)(?! (?!branch\b)[a-z])|v\d+(?:\.\d+)+|(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{{7,40}}|As-[Ii]s|To-[Bb]e)(?!\.\w|[A-Za-z0-9_/-])'
                       r'|\b(?:on|in|at|from|of|to) (?:main|master)\b|(?:릴리스|\b[Rr]elease) \d+(?:\.\d+)+|(?:기준|기본|이전|직전|옛) (?:커밋|브랜치)|\b(?:base|default|previous) (?:commit|branch)\b')
SHA_RX = re.compile(r'^[0-9a-f]{7,40}$')
EXT_RX = re.compile(r'\.[A-Za-z][A-Za-z0-9]*$')    # .scala, .csv; not the .2 of release/1.2


class Refs(HTMLParser):
    """Collects every <code> reference with its HTML line, its side (AS-IS or not), whether the text makes that side clear, and the file a bare :N inherits."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []      # dicts: kind file|sha, text, line, asis, sure, own; path, n, m for a file. sure is False where the text leaves the side open, own where
                            # it leaves the file of a bare :N open: render.py makes no link then
        self.stack = []     # open non-void elements: {'tag', 'cls', 'last': the file reference before this text, or None, 'block': the block it is in}
        self.tables = []    # {'hdr': [..], 'col': int, 'in_th': bool, 'row': [the text of the first cell of the row]}
        self.block = {'text': '', 'row': [''], 'ref': None}    # the paragraph, item or cell this text is in, one character for each <code>, and its last file reference
        self.code = None

    def top_asis_class(self):
        return any(e['cls'] & {'a', 'la'} for e in self.stack)

    def in_dv(self):
        return any('dv' in e['cls'] for e in self.stack)

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        cls = set((dict(attrs).get('class') or '').split())
        span = colspan(attrs)
        if tag == 'table':
            self.tables.append({'hdr': [], 'col': 0, 'in_th': False, 'row': ['']})
        if tag == 'tr' and self.tables:
            self.tables[-1].update(col=0, row=[''])
        if tag in ('th', 'td') and self.tables:
            self.tables[-1]['in_th'] = tag == 'th'
            if tag == 'th':
                self.tables[-1]['hdr'].extend([''] * span)
                self.tables[-1]['span'] = span
        if tag in VOID_TAGS:
            return
        parent = next((e for e in reversed(self.stack) if e['tag'] != 'a'), None)    # a link around a path is no place of its own: the next `:12` still belongs to it
        self.stack.append({'tag': tag, 'cls': cls, 'last': None, 'line': line, 'col': self.tables[-1]['col'] if self.tables else None, 'span': span, 'parent': parent,
                           'block': self.block})
        if tag in BLOCK_TAGS or cls & {'ev', 'a', 'b'}:    # the evidence of a step, and what a callout says of one capture, are no part of the text beside them
            self.block = {'text': '', 'row': self.tables[-1]['row'] if self.tables and self.tables[-1]['col'] else [''], 'ref': None}
        if tag == 'code':
            self.code = {'line': line, 'at': self.getpos(), 'in_a': any(e['tag'] == 'a' for e in self.stack), 'text': '', 'parent': parent,
                         'asis': self.top_asis_class() or self.in_asis_column(), 'dv': self.in_dv()}

    def in_asis_column(self):
        if not self.tables:
            return False
        t = self.tables[-1]
        cell = next((e for e in reversed(self.stack) if e['tag'] == 'td'), None)
        if cell is None or cell['col'] is None or cell['col'] >= len(t['hdr']):
            return False
        heads = [h.strip().upper() for h in t['hdr']]
        # 「지금 | 바뀐 뒤」, as in the user-change table, says it in plain words
        return heads[cell['col']].startswith('AS-IS') or heads[cell['col']] in ('지금', 'NOW') and bool({'바뀐 뒤', '이대로 나가면', 'AFTER', 'IF SHIPPED AS IS'} & set(heads))

    def handle_endtag(self, tag):
        if tag == 'code' and self.code is not None:
            self.finish_code()
        if tag in ('th', 'td') and self.tables:
            cell = next((e for e in reversed(self.stack) if e['tag'] == tag), None)
            self.tables[-1]['col'] += cell['span'] if cell else 1
            self.tables[-1]['in_th'] = False
        if tag == 'table' and self.tables:
            self.tables.pop()
        while self.stack:
            e = self.stack.pop()
            self.block = e['block']
            if e['tag'] == tag:
                break

    def handle_data(self, data):
        if self.code is not None:
            self.code['text'] += data
            return
        if self.tables and self.tables[-1]['in_th'] and self.tables[-1]['hdr']:
            for i in range(1, self.tables[-1]['span'] + 1):
                self.tables[-1]['hdr'][-i] += data
        self.put(data)

    def put(self, text):
        self.block['text'] += text
        if self.tables and self.tables[-1]['col'] == 0:
            self.tables[-1]['row'][0] += text

    def finish_code(self):
        c, self.code = self.code, None
        text = html.unescape(c['text']).strip()
        if c['dv'] or not text:
            return
        ref = self.read_code(text, c)
        if ref:
            self.refs.append({'text': text, 'line': c['line'], 'at': c['at'], 'in_a': c['in_a'], 'asis': c['asis'], 'sure': True, 'own': True, **ref})
            self.refs[-1]['place'] = (self.block, len(self.block['text']), self.block['ref'], c['parent'] and c['parent']['last'])
            if ref['kind'] == 'file':
                self.block['ref'] = self.refs[-1]
                if c['parent'] is not None:
                    c['parent']['last'] = self.refs[-1]
        self.put(C if COMMIT_RX.fullmatch(text) else P if ref and ref['kind'] == 'file' else X)

    def read_code(self, text, c):
        before, last = self.block['text'], c['parent'] and c['parent']['last']
        m = BARE_RX.match(text)
        if m and last:
            return None if m[1] in PORTS and not m[2] else {'kind': 'file', 'path': last['path'], 'n': int(m[1]), 'm': int(m[2]) if m[2] else None}
        # A checksum is hex too: skip a value the text just before names as one (md5 fbaa536a, 체크섬 …)
        checksum = re.search(r'(md5|sha1|sha256|checksum|체크섬|해시)\W{0,3}$', re.split(f'[{P}{C}{X}]', before)[-1][-24:], re.I)
        if SHA_RX.match(text) and re.search(r'\d', text) and re.search('[a-f]', text) and 'sha256' not in before.lower() and not checksum:
            return {'kind': 'sha'}
        ref = parse_file_ref(text)
        return ref and {'kind': 'file', 'path': ref[0], 'n': ref[1], 'm': ref[2]}

    def close(self):
        super().close()
        for ref in self.refs:
            self.settle(ref, *ref.pop('place'))

    @staticmethod
    def settle(ref, block, at, prev, last):
        """The side of a path once its whole block is read. A mark of its own says it. Without one it is on the side of its list or of its place, and
        that is clear only when nothing else in the block, or in the first cell of the row, names the other side or a commit. Where such a word stands does not matter."""
        before, behind, row = block['text'][:at], block['text'][at + 1:], block['row'][0]
        bare = last if ref['text'].startswith(':') else None
        mark = BEFORE_RX.search(before)
        mark = mark if mark and not mark[1] else BEHIND_RX.match(behind)
        odd = re.match(r'\s*(AS-IS|TO-BE)' + (rf'(?!\s*(?:[:(—–-]\s*)?{P})' if mark else ''), behind)    # 「`a.py:3` AS-IS `b.py:5` TO-BE」: the marks may stand behind their paths
        if mark:
            ref['asis'] = 'AS-IS' in mark[0]
            ref['sure'] = not odd or odd[1] in mark[0]
        else:
            listed = LISTED_RX.search(before)
            if listed:
                before = OTHERS_RX.sub('', before)    # it has a mark, so the ones of the other paths say nothing about it
            if listed or bare:
                ref['asis'] = 'AS-IS' in listed[0] if listed else bare['asis']
            rest = f'{row} {before}{X}{OTHERS_RX.sub("", behind)}'
            twice = listed and prev and ref.get('n') and (prev['path'], prev['n']) == (ref['path'], ref['n'])    # AS-IS `a.ts:110-115`, `a.ts:110-112`: one place in its two versions
            ref['sure'] = not odd and not twice and not BRANCH_RX.search(rest) and ('TO-BE' if ref['asis'] else 'AS-IS') not in rest and (not bare or bare['sure'])
        if bare:
            ref['own'] = bare['own'] and bare is prev and bool(NEXT_RX.search(before))


def colspan(attrs):
    v = dict(attrs).get('colspan') or '1'
    return int(v) if v.isdigit() and 0 < int(v) <= 100 else 1


def parse_file_ref(text):
    """Return (path, n, m) when the code text is a file reference, otherwise None."""
    if ' ' in text or '://' in text or text.startswith(MIME_PREFIXES):
        return None
    plain = REF_RX.match(text)
    m = plain or ROUTE_RX.match(text)
    if not m:
        return None
    path, n, mm = m.group(1), m.group(2), m.group(3)
    if path[0] == '$' or '$(' in path:
        return None    # $HOME/x.json, $(pwd)/x.sh: a place on some computer, in no repo
    base = path.rstrip('/').rsplit('/', 1)[-1]
    ext = base.rsplit('.', 1)[-1].lower() if '.' in base.strip('.') else ''
    has_ext = ext in EXTS
    if not has_ext and ('/' not in path or not plain):
        return None
    if path.startswith('/') and not has_ext:
        return None    # a route such as /api/lists or /v1/todos
    if path.endswith('/'):
        return None
    return path, int(n) if n else None, int(mm) if mm else None


def bad_path(path):
    return path.startswith(('/', '-')) or '..' in path.split('/') or '\x00' in path


class Repo:
    def __init__(self, path, tobe, asis):
        self.path, self.tobe, self.asis = path, tobe, asis
        self.cache = {}

    def git(self, *args):
        return subprocess.run(['git', '-C', self.path, *args], capture_output=True)

    def lines(self, side, path):
        """Line count of the file at the side ('tobe' or 'asis'), or None if it is not a file there."""
        key = (side, path)
        if key in self.cache:
            return self.cache[key]
        ref = self.tobe if side == 'tobe' else self.asis
        result = None
        if ref is None:
            result = None
        elif ref == 'WORKTREE':
            full = os.path.join(self.path, path)
            if os.path.isfile(full):
                with open(full, 'rb') as f:
                    result = count_lines(f.read())
        else:
            r = self.git('show', f'{ref}:{path}')
            if r.returncode == 0:
                result = count_lines(r.stdout)
        self.cache[key] = result
        return result

    def has_tree(self, side, path):
        """A directory reference such as src/web exists at the side."""
        ref = self.tobe if side == 'tobe' else self.asis
        if ref is None:
            return False
        if ref == 'WORKTREE':
            return os.path.isdir(os.path.join(self.path, path))
        r = self.git('cat-file', '-t', f'{ref}:{path}')
        return r.returncode == 0 and r.stdout.strip() == b'tree'

    def has_branch(self, name):
        r = self.git('for-each-ref', '--format=%(refname)', f'refs/heads/{name}', f'refs/remotes/{name}', f'refs/remotes/*/{name}')
        return r.returncode == 0 and any(x.endswith(f'/{name}') for x in r.stdout.decode('utf-8', 'replace').split())

    def has_commit(self, sha):
        return self.git('cat-file', '-e', f'{sha}^{{commit}}').returncode == 0


def count_lines(data):
    return data.count(b'\n') + (1 if data and not data.endswith(b'\n') else 0)


def parse_repo(arg):
    path, tobe, asis = arg, 'WORKTREE', None
    if '@' in arg:
        head, tail = arg.rsplit('@', 1)
        if '/' not in tail:
            path = head
            tobe, _, asis = tail.partition('..')
            tobe, asis = tobe or 'WORKTREE', asis or None
    path = os.path.expanduser(path)
    for ref in (tobe, asis):
        if ref and ref.startswith('-'):
            raise SystemExit(f'a commit-ish may not start with "-": {ref}')
    r = subprocess.run(['git', '-C', path, 'rev-parse', '--git-dir'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'not a git repo: {path}')
    repo = Repo(path, tobe, asis)
    for ref in (tobe, asis):
        if ref and ref != 'WORKTREE' and repo.git('rev-parse', '--verify', '--quiet', f'{ref}^{{commit}}').returncode != 0:
            raise SystemExit(f'commit-ish does not resolve in {path}: {ref}')
    return repo


def branch_like(ref, repos):
    """For a `/` text that resolved to no file: 'branch' when a given repo has it, 'maybe' when it only reads like one, else None."""
    path = ref['path']
    if ref['n'] is not None or '/' not in path:
        return None
    if any(r.has_branch(path) for r in repos):
        return 'branch'
    top = path.split('/', 1)[0]
    if EXT_RX.search(path) or top not in BRANCH_PREFIXES or any(r.has_tree(side, top) for r in repos for side in ('tobe', 'asis')):
        return None
    return 'maybe'


def check(ref, repos):
    """Return (kind, detail) findings for one file reference."""
    path, n, m = ref['path'], ref['n'], ref['m']
    if bad_path(path):
        return [('bad-path', 'rejected: a path may not contain "..", start with "/" or "-"')]
    side = 'asis' if ref['asis'] else 'tobe'
    if side == 'asis' and not any(r.asis for r in repos):
        return [('unchecked', 'AS-IS reference and no ASIS commit was given')]
    found = [(r, r.lines(side, path)) for r in repos]
    found = [(r, c) for r, c in found if c is not None]
    if not found:
        if any(r.has_tree(side, path) for r in repos):
            return [] if n is None else [('line-range', 'a directory has no lines')]
        if side == 'asis' and any(r.asis is None for r in repos):
            return [('unchecked', 'not found in the repos that have an ASIS commit; the others have none')]
        if side == 'tobe' and any(r.lines('asis', path) is not None for r in repos):
            return [('asis-only', 'exists only at the AS-IS commit; label it AS-IS or point to the new path')]
        if side == 'asis' and any(r.lines('tobe', path) is not None for r in repos):
            return [('missing-file', 'not at the AS-IS commit, only on the TO-BE side. An AS-IS mark holds for the whole list behind it: write TO-BE before this path')]
        where = 'AS-IS commit' if side == 'asis' else 'TO-BE side'
        return [('missing-file', f'not in any repo at the {where}')]
    if n is None:
        return []
    top = m if m is not None else n
    if m is not None and m < n or n < 1:
        return [('line-range', f'empty or reversed range {n}-{m}' if m is not None else 'line numbers start at 1')]
    if any(c >= top for _, c in found):
        return []
    return [('line-range', f'the file has {max(c for _, c in found)} lines, the reference goes to {top}')]


def main(argv):
    doc, specs = None, []
    it = iter(argv)
    for a in it:
        if a == '--repo':
            try:
                specs.append(next(it))
            except StopIteration:
                raise SystemExit(__doc__)
        elif doc is None:
            doc = a
        else:
            raise SystemExit(__doc__)
    if doc is None:
        raise SystemExit(__doc__)
    try:
        with open(doc, encoding='utf-8') as f:
            source = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f'cannot read {doc}: {e}', file=sys.stderr)
        return 2
    try:
        repos = [parse_repo(s) for s in specs]
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    parser = Refs()
    parser.feed(source)
    parser.close()
    out, counts = [], {'refs': len(parser.refs)}

    def hit(kind, ref, detail):
        counts[kind] = counts.get(kind, 0) + 1
        out.append(f'{kind} | line {ref["line"]} | {ref["text"]} | {detail}')

    for r in parser.refs:
        shown = dict(r, text=r['text'] if r['kind'] == 'sha' or not r['text'].startswith(':') else f'{r["text"]} ({r["path"]})')
        if not repos:
            out.append(f'ref | line {r["line"]} | {shown["text"]} | {"AS-IS" if r["asis"] else "TO-BE"}')
            continue
        if r['kind'] == 'sha':
            if not any(repo.has_commit(r['text']) for repo in repos):
                hit('unknown-sha', shown, 'not a commit in any repo')
            continue
        findings = check(r, repos)
        if r['n'] is None and '/' not in r['path'] and [k for k, _ in findings] == ['missing-file']:
            counts['refs'] -= 1    # a bare tool or script name such as diff_boxes.py, not a file reference
            continue
        like = branch_like(r, repos) if [k for k, _ in findings] == ['missing-file'] else None
        if like == 'branch':
            counts['refs'] -= 1
            continue
        if like == 'maybe':
            findings = [('maybe-branch', 'no such file; reads like a branch of a repo that was not given. If it is a path, it is missing')]
        for kind, detail in findings:
            hit(kind, shown, detail)
    print('\n'.join(out))
    print(json.dumps(counts, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        raise SystemExit(0)
    sys.exit(main(sys.argv[1:]))
