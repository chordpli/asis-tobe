#!/usr/bin/env python3
"""Run one mechanical pass over a finished document's text. Finds line-break, modifier, and emphasis-overuse problems and reports them line by line.

    python3 -I text_lint.py <doc.html> [--max-ko 70] [--max-en 160]

What it finds:
- modifier: modifiers (매우, 정말, 크게, 단순히, very, simply, seamlessly ...). They add no facts, so delete them
- vague: empty evaluative words (깔끔한, 강력한, 효과적인, robust, clean ...). Replace with what improved and how
- long: a sentence is too long (over 70 chars for ko, 160 for en). Split it or move evidence to a .src line. Not counted: the scenario rail (.rail, chips are not a sentence), quoted PR titles (.prs), line diffs (.dv-body), text inside 「」 or “ ”, and the .where tag of an impact path node
- br: <br> inside a sentence. CSS does the line breaking. A forced break lands in an awkward spot when the width changes
- paren: a parenthetical is over 40 chars. Unwrap it into a sentence or move it to an evidence line
- strong: two or more <strong> in one paragraph. Emphasis stops being emphasis
- quote: three or more quotation pairs (「」 or “”) in one sentence. Quote only on-screen text
- verdict: the summary conclusion is too long (over 100 chars for ko, 160 for en), or the text of the merge line is (over 140 for ko, 230 for en)
- verdict-code: the summary conclusion contains an identifier (<code>); it is written in the user's words
- cell: a cell of a summary card (.card) table is over 25 chars (45 for en) or has two or more clauses split by sentence punctuation. Each cell of the rollout order table is one phrase
- dense: a paragraph is too dense. Over 280 chars for ko (500 for en), or over 70% of that with more than four sentences, or over half of that with five or more identifiers (<code>). If the paragraph lists runs, commits, or items as sentences, turn it into a table
- asked-order: a 「정해야 할 것」 item asks whether to split the change or put part of it off (「나눌까?」). The page knows the safer order: write it in the rollout order and the merge line. Keep it when it is about something else (splitting a list on the screen)
- term-mix: two words for one concept in the same document (버전 and 판, 필드 and 칸, ...). Pick one and keep it (terms.md, "One concept, one term")
- transl: Korean translationese shapes (~에 의해, ~에 대한, ~을 통해, ~로부터, ~로 하여금, -들 on common nouns, ~할 수 있게 된다). Rewrite as Korean (terms.md, "Korean editing")
- link: `[text](address)` stands on the page as it was written. Only `#…` and `http(s)://…` become links; write another address as text or as code
- hangul-en: Hangul left in the English edition (lang="en"). Identifiers whose original is Hangul, such as test names and fixture values, are skipped when placed inside <code>

In the scope line only the reason after the counts is checked: the build writes the rest.
Output: one line per finding, `kind | start of sentence`. The last line is a JSON of counts per kind. A person makes the judgment (some 「크게」 are needed in context).
Dependencies: standard library only.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser

KO_MODIFIERS = ['매우', '정말', '아주', '굉장히', '상당히', '크게', '완전히', '단순히', '그저', '사실상', '기본적으로',
                '확실히', '분명히', '훨씬', '다소', '꽤', '무척', '너무', '엄청', '전혀 문제없이', '자연스럽게', '깔끔하게']
KO_VAGUE = ['깔끔한', '강력한', '효과적인', '효율적인', '획기적인', '직관적인', '원활한', '최적의', '다양한', '유연한', '개선된']
EN_MODIFIERS = ['very', 'really', 'simply', 'just', 'basically', 'actually', 'quite', 'extremely', 'easily',
                'seamlessly', 'significantly', 'greatly', 'clearly', 'obviously', 'completely']
# The end of a question that hands the rollout order to the reader. English ship, merge, and land are also what a product does (「Should new todos land first?」),
# so they count only with a pronoun or with what a rollout ships
SHIPS = (r'(PRs?|pull requests?|change|commits?|migrations?|releases?|servers?|back ?end|service|api|app|page|front ?end|client|schema|column|index|flag|job|worker)')
ASKED_ORDER = {'ko': re.compile(r'(나눌까|쪼갤까|미룰까|(따로|먼저|나눠서?|나중에) (머지할까|낼까|내보낼까|배포할까|나갈까)|(별도|다른|다음) (PR|커밋|배포|릴리스) ?((에서|(으)?로)(?!도)[^?.]*까|[을를] [^?.]{0,6}(낼까|뺄까|만들까))|(PR|커밋|배포|릴리스)( ?(둘|셋|(두|세|여러) (개|번)))?(을|를)? ?(으)?로 [^?.]{0,8}분리할까|(이|이번) (PR|커밋|배포|릴리스) ?에서[^?.]{0,20}뺄까|따로 뺄까|'
                                r'(PR|커밋|배포|마이그레이션) ?(을|를|은|는|도|만) [^?.]*분리할까|다음 (배포|릴리스|버전)(에|으?로|까지| 때)[^?.]*까)(요)?\?'),
               'en': re.compile(r'\b(split (it|this|them|(the |this )?(PR|pull request|change|commit|migration|release|deploy))\b|'
                                r'(PR|pull request|change|commit|migration|release|deploy)s? be split|split (up )?into [^?.]{0,40}\b(PRs?|pull requests?|commits?|releases?|deploys?)|(ship|merge|deploy|land) (it|them|this) (separately|later|first)|'
                                r'(should|do|does|can|could|shall) (we|the|this|these|that)( new| old)?( ' + SHIPS + r')?( be)? (ship|merge|deploy|land)(p?ed)?( the)?( new| old)?( ' + SHIPS + r')? (separately|later|first)|'
                                r'(should|do|can|could|shall) we (ship|merge|deploy|land)( the)?( new| old)? ' + SHIPS + r' (before|after)|'
                                r'(should|do|does|can|could) (the|this|these|that)( new| old)?( ' + SHIPS + r')?( be)? (ship|merge|deploy|land)(p?ed)? (before|after)( the)?( new| old)? ?(#\d+|' + SHIPS + r')|'
                                r'(separate|next|later) (release|PR|pull request)|put (it|this) off)\b[^?.]*\?', re.I)}
# The fixed words before the second line of the premise and of the rollback
MORE_LABEL = re.compile(r'^\s*(확인하는 법|되돌릴 수 있는 마지막 때|How to find out|Last moment to go back): ')
EN_VAGUE = ['robust', 'clean', 'powerful', 'effective', 'efficient', 'intuitive', 'seamless', 'optimal', 'various', 'improved']

P = r'(?=[이가은는을를의에와과도로만,.)」\s]|$)'
NB = r'(?<![가-힣])'
# Words that, right before 칸, name a box on the screen rather than a field: 「날짜 칸」 is the date input, not a payload field
SCREEN_BOX = ('입력', '여섯', '걸친', '날짜', '제목', '검색', '이름', '메모', '내용', '비밀번호', '이메일', '주소', '숫자', '텍스트', '체크', '선택')

# Pairs of words for one concept. The first is the glossary word. Particles after the noun are allowed; longer words (판정, 칸막이) are not matches
TERM_PAIRS = [
    ('버전', NB + r'버전' + P, NB + r'판' + P),
    # 칸 is also the template's rail cell (「여섯 칸」) and an on-screen input box (「입력 칸」, 「날짜 칸」, 「제목 칸」); those are not the API field
    ('필드', NB + r'필드' + P, ''.join(f'(?<!{w} )' for w in SCREEN_BOX) + r'(?<![가-힣])칸' + P),
    ('호출처', NB + r'호출처' + P, r'소비자' + P + r'|읽는 곳|쓰는 곳'),
    ('스토어 배포 빌드', r'스토어 배포|구버전 앱', r'옛 앱|스토어 판'),
    ('영향 경로', r'영향 경로', NB + r'사슬' + P),
]
KO_TRANSL = [
    ('에 의해', r'에 의해|에 의한'),
    ('에 대한', r'에 대한|에 대해|에 관한|에 관해'),
    ('을 통해', r'[을를] 통해|[을를] 통한'),
    ('로부터', r'로부터'),
    ('로 하여금', r'로 하여금'),
    ('-들', r'(필드|호출처|파일|화면|요청|커밋|테스트|값|변경|항목|시나리오|문구)들(?=[이은을의에도과,\s]|$)'),
    ('수 있게 된다', r'수 있게 되|것이 필요하'),
]

SKIP_TAGS = {'script', 'style', 'pre', 'code', 'kbd', 'title'}
VOID_TAGS = {'br', 'img', 'input', 'meta', 'link', 'hr', 'col', 'source', 'wbr', 'area', 'base', 'embed', 'track'}
NOLONG_CLASSES = {'rail', 'prs'}   # chips and quoted PR titles are not sentences
MUTE_CLASSES = {'where', 'edge', 'erd-wrap', 'dv-head', 'dv-body'}   # a location tag glued to the end of an impact path claim; the last moment to go back, which the script repeats above its step; the entity diagram's SVG labels; the name and path over a line diff, and its lines
BLOCK_TAGS = {'p', 'li', 'td', 'th', 'h1', 'h2', 'h3', 'h4', 'summary', 'div', 'section'}


class Blocks(HTMLParser):
    """Collects, per block element, the text (excluding code), the emphasis count, and the <br> count."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = 'ko'
        self.blocks = []
        self.cur = None
        self.skip = 0
        self.stack = []
        self.divs = 0
        self.card_at = None
        self.decide_at = None
        self.open = []      # (tag, kind) for every open non-void element; kind is 'nolong', 'mute' or ''
        self.nolong = 0
        self.mute = 0

    def flush(self):
        if self.cur and self.cur['text'].strip():
            self.cur['text'] = re.sub(r'\s+', ' ', self.cur['text']).strip()
            self.blocks.append(self.cur)
        self.cur = None

    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            cls = set((dict(attrs).get('class') or '').split())
            kind = 'nolong' if cls & NOLONG_CLASSES else 'mute' if cls & MUTE_CLASSES else ''
            self.open.append((tag, kind))
            if kind == 'nolong':
                self.nolong += 1
            if kind == 'mute':
                self.mute += 1
        if tag == 'html':
            self.lang = dict(attrs).get('lang', 'ko')[:2]
        if tag in SKIP_TAGS:
            self.skip += 1
            if self.cur is not None and tag in ('code', 'kbd'):
                self.cur['text'] += ' ⟨code⟩ '
            return
        if tag == 'div':
            self.divs += 1
            if self.card_at is None and 'card' in (dict(attrs).get('class') or '').split():
                self.card_at = self.divs
            if dict(attrs).get('id') == 'ask-decide':
                self.decide_at = self.divs
        if tag in BLOCK_TAGS:
            self.flush()
            self.cur = {'tag': 'td' if tag == 'th' and dict(attrs).get('scope') == 'row' else tag, 'text': '', 'strong': 0, 'br': 0, 'verdict': 'verdict' in (dict(attrs).get('class') or ''),
                        'scope': (dict(attrs).get('class') or '') == 'scope', 'merge': 'merge' in (dict(attrs).get('class') or '').split(),
                        'card': self.card_at is not None, 'decide': self.decide_at is not None, 'nolong': self.nolong > 0,
                        'labelled': bool({'warn', 'merge', 'ship'} & set((dict(attrs).get('class') or '').split()))}
        elif tag == 'span' and self.cur is not None and (dict(attrs).get('class') or '') == 'more':
            # The second line of a summary block (how to find out, the last moment to go back) is read as a paragraph of its own
            at = self.cur
            self.flush()
            self.cur = {**at, 'text': '', 'strong': 0, 'br': 0, 'more': True}
        elif tag == 'span' and self.cur is not None and (dict(attrs).get('class') or '') == 'checked':
            # The line under the merge line is written by the script, not by the author
            at = self.cur
            self.flush()
            self.cur = {**at, 'text': '', 'strong': 0, 'br': 0, 'merge': False, 'scope': True}
        elif tag == 'span' and self.cur is not None and self.cur['scope'] and (dict(attrs).get('class') or '') == 'rests':
            # The reason at the end of the scope line is the author's own text, unlike the counts before it
            at = self.cur
            self.flush()
            self.cur = {**at, 'text': '', 'scope': False}
        elif self.cur is not None:
            # <b> is not counted: it is a structural marker of the template (step numbers, layer tags, 「같음.」). In-sentence emphasis uses only <strong>
            if tag == 'strong':
                self.cur['strong'] += 1
            if tag == 'br':
                self.cur['br'] += 1

    def handle_endtag(self, tag):
        if tag == 'b' and self.cur is not None and self.cur['labelled']:    # the fixed label is not part of the author's first sentence
            self.cur.update(text='', labelled=False)
        while self.open:
            otag, kind = self.open.pop()
            if kind == 'nolong':
                self.nolong -= 1
            if kind == 'mute':
                self.mute -= 1
            if otag == tag:
                break
        if tag == 'div':
            if self.card_at == self.divs:
                self.card_at = None
            if self.decide_at == self.divs:
                self.decide_at = None
            self.divs = max(0, self.divs - 1)
        if tag in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if tag in BLOCK_TAGS:
            self.flush()

    def handle_data(self, data):
        if self.skip or self.mute or self.cur is None:
            return
        self.cur['text'] += data


def sentences(text, lang):
    parts = re.split(r'(?<=[.!?。])\s+' if lang == 'en' else r'(?<=[다요음함됨임.!?])\.?\s+', text)
    return [p.strip() for p in parts if p.strip()]


def word_hits(sentence, words, lang):
    hits = []
    for w in words:
        if lang == 'en':
            if re.search(rf'\b{re.escape(w)}\b', sentence, re.I):
                hits.append(w)
        elif re.search(rf'(^|[\s(「“]){re.escape(w)}', sentence):
            hits.append(w)
    return hits


def main(argv):
    args, opts = [], {'--max-ko': 70, '--max-en': 160}
    it = iter(argv)
    for a in it:
        if a in opts:
            opts[a] = int(next(it))
        else:
            args.append(a)
    if len(args) != 1:
        raise SystemExit(__doc__)
    parser = Blocks()
    parser.feed(open(args[0], encoding='utf-8').read())
    parser.flush()
    lang = parser.lang
    mods, vague = (EN_MODIFIERS, EN_VAGUE) if lang == 'en' else (KO_MODIFIERS, KO_VAGUE)
    limit = opts['--max-en'] if lang == 'en' else opts['--max-ko']
    found, counts = [], {}

    def hit(kind, text, extra=''):
        counts[kind] = counts.get(kind, 0) + 1
        found.append(f'{kind} | {text[:60]}{"…" if len(text) > 60 else ""}{(" | " + extra) if extra else ""}')

    vlimit = 160 if lang == 'en' else 100
    for b in parser.blocks:
        if b.get('scope'):      # the script writes this line; the reason in it is a block of its own
            continue
        text = html.unescape(b['text'])
        if b.get('more'):
            text = MORE_LABEL.sub('', text)
        if b.get('verdict') and len(text.replace('⟨code⟩', 'x')) > vlimit:
            hit('verdict', text, f'{len(text)} chars, limit {vlimit}')
        mlimit = 230 if lang == 'en' else 140
        if b.get('merge') and len(text.replace('⟨code⟩', 'x')) > mlimit:
            hit('verdict', text, f'the merge line, {len(text)} chars, limit {mlimit}')
        if b.get('verdict') and '⟨code⟩' in text:
            hit('verdict-code', text, 'the conclusion names an identifier; say it in the user\'s words')
        if b.get('decide') and b['tag'] == 'li' and ASKED_ORDER['en' if lang == 'en' else 'ko'].search(text):
            hit('asked-order', text, 'write the safer order in the rollout order and the merge line')
        if b['br']:
            hit('br', text)
        for m in re.findall(r'\[[^\[\]]+\]\((?:[^()\s]+|[^()]*[/.][^()]*)\)', text):
            hit('link', m)
        if b['strong'] >= 2:
            hit('strong', text, f'{b["strong"]} found')
        if b['tag'] in ('th',):
            continue
        if b['tag'] == 'td' and b.get('card'):
            # PR numbers and identifier lists are lists, not phrases, so they are excluded from the length
            n = len(re.sub(r'\s+', ' ', re.sub(r'#\d+|⟨code⟩|,', '', text)).strip())
            if n > (45 if lang == 'en' else 25) or len(re.findall(r'[.。]\s', text + ' ')) >= 2:
                hit('cell', text, f'{n} chars')
        if b['tag'] in ('p', 'li', 'td', 'div', 'summary') and not b.get('scope'):  # the script writes the scope line's counts
            ss = sentences(text, lang)
            plain_all = text.replace('⟨code⟩', 'x')
            codes = text.count('⟨code⟩')
            cap = 500 if lang == 'en' else 280
            n = len(plain_all)
            # A cell of several short sentences or only identifiers is not hard to read. Flag it only when the length is also exceeded
            if n > cap or (len(ss) > 4 and n > cap * 0.7) or (codes >= 5 and len(ss) >= 3 and n > cap * 0.5):
                hit('dense', text, f'{len(ss)} sentences, {n} chars, {codes} identifiers')
        for s in sentences(text, lang):
            for w in word_hits(s, mods, lang):
                hit('modifier', s, w)
            for w in word_hits(s, vague, lang):
                hit('vague', s, w)
            plain = s.replace('⟨code⟩', 'x')
            # screen text quoted verbatim is not the author's sentence: a quotation counts as one character
            own = re.sub(r'「[^」]*」|“[^”]*”', 'x', plain)
            if len(own) > limit and not b.get('nolong') and not b.get('scope'):
                hit('long', s, f'{len(plain)} chars')
            for m in re.findall(r'\(([^()]*)\)', plain):
                if len(m) > 40 and not b.get('scope'):
                    hit('paren', s, f'parenthetical {len(m)} chars')
            if len(re.findall(r'「[^」]*」|“[^”]*”', s)) >= 3:
                hit('quote', s)
            if lang != 'en':
                for name, rx in KO_TRANSL:
                    if re.search(rx, s):
                        hit('transl', s, name)
            if lang == 'en' and re.search(r'[가-힣]', s):
                hit('hangul-en', s)
    if lang != 'en':
        alltext = ' '.join(html.unescape(b['text']) for b in parser.blocks)
        # Quoted originals (test names, on-screen text, commit titles) stay verbatim, so they are not counted
        alltext = re.sub(r'「[^」]*」|“[^”]*”', ' ', alltext)
        for name, a, b2 in TERM_PAIRS:
            na, nb = len(re.findall(a, alltext)), len(re.findall(b2, alltext))
            if na and nb:
                m = re.search(b2, alltext)
                hit('term-mix', alltext[max(0, m.start() - 20):m.end() + 20], f'{name}: {na} vs other {nb}')
    print('\n'.join(found))
    print(json.dumps(counts, ensure_ascii=False))


if __name__ == '__main__':
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        raise SystemExit(0)
    main(sys.argv[1:])
