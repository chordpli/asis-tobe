#!/usr/bin/env python3
"""Renders doc.json, the document's facts, into the document body: <main> ... </main> shaped exactly as references/template.html.

    python3 -I render.py doc.json [--out body.html]

The shape of doc.json is references/doc-json.md. You normally do not run this yourself: build.py runs it when its input is a .json file
and then goes on with includes, comment removal, image inlining, and the shell.

What it does:
1. Checks doc.json against the shape. Every error names the JSON path and what was expected, all of them at once; then exit code 2.
   A string that still holds {{ is an unfilled placeholder from doc.skeleton.json and is an error too.
2. Writes every element, class, id, and fixed label in the language of `lang`, and computes what is not a field: the label of the merge
   line (and refuses a kind the rest of the page contradicts), the badge and its text, the warning label, the rollback class, the last
   moment to go back when a later step ends it, the layer pills, the 변경 없는 레이어 section, the place of the compatibility table (before
   the scenarios unless the badge is 호환), the scenario picker and mini rails, the width of each step, n/6 바뀜 / 신설,
   the line under the warning that says how many rows break, the scope line's test result and its counts of 추정:, 확인하지 못함,
   실물 없음 (counted with structure_lint.py's own count, so the lint agrees), the 나머지 n건 counts, the (n행) of folded tables, and
   the link from the user-change card to the first scenario.
3. Text fields take three marks: `code`, **bold**, [text](url). A backslash keeps the next ` * [ ] \\ as it is. Everything else is escaped.
   A block of type include becomes `<!-- include: NAME -->`; <img src> stays the relative path. build.py fills in both.

Prints the body to stdout, or writes it to --out. Standard library only.
"""
import functools
import html
import importlib.util
import itertools
import json
import os
import re
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS = ['data', 'api', 'behavior', 'screen', 'user']
RANK = {'yes': 3, 'ord': 2, 'upd': 1, 'no': 0}
BREAK_ORDER = {'yes': 0, 'ord': 1, 'upd': 2, 'unverified': 3, 'no': 4, 'na': 5}
SHA = re.compile(r'(?<![0-9A-Za-z_])[0-9a-f]{7,40}(?![0-9A-Za-z_])')     # not \b: a particle right after it (a1b2c3d를) is a word character
# How a commit cell says that the row ships no commit, or one that does not exist yet
NO_COMMIT = re.compile(r'\W*(?:(?:해당|커밋)? ?없음|(?:none|no commit|no code|n/a|not applicable)\b(?! yet)|$)', re.I)
UNWRITTEN = re.compile(r'(?<!이 )커밋 전(?=$|[^가-힣]|이[다며고]|인|의 )|\b(?:un|not (?:yet )?)committed\b|\bno commit yet\b', re.I)
# A TO-BE cell that is a working tree; a sha beside it is the commit the tree stands on. A tree called clean is that commit
WORK_TREE = re.compile(UNWRITTEN.pattern + r'|미커밋|작업 ?트리(?!에? ?(?:깨끗|(?:남은 )?변경 없))|(?<!clean )\bwork(?:ing)? ?tree\b(?! (?:is )?clean)'
                       r'|\blocal changes\b|\bWIP\b|-dirty\b', re.I)
# The names of the page's own parts. Its links go to them, so nothing else may carry one, also on a page that has no such part
OWN_ID = re.compile(r'order(?:-\d+)?|back|uc|scope|premise|compat|base|user|data|api|behavior|screen|ask-(?:check|decide|read)')
UNKNOWN = re.compile(r'\W*(?:확인하지 못함|not verified\b)', re.I)
# 「없음. 200」 answers 「깨지는 조건」. On a row that does not break any other text says why not, so on a phone it stands under a plain label
NEVER = re.compile(r'\W*(?:(?:해당 )?없음|never|none|n/a|not applicable)\**\s*(?:$|[.,;:(·—–-])', re.I)
# A cell that may point at another compatibility row by where it stands. Wide on purpose: a wrong hit only leaves the rows in the order they were written
BY_PLACE = re.compile(r'(?<![가-힣\d])(?:(?:첫|둘|셋|넷|다섯|여섯)째?|(?:두|세|네|다섯|여섯|\d{1,2}) ?번째|맨 ?위의?|위의?|윗|아래|(?:앞|이전|다음)의?(?: ?(?:한|두|세|네))?|마지막) ?(?:행|줄|칸)'
                      r'|(?<![가-힣\d])(?:두|세|네|\d{1,2}번?) ?(?:행|줄|칸)(?:과|와|의|이랑|처럼| ?참[고조])|(?<![가-힣])(?:위와|상동)(?![가-힣])'
                      r'|\b(?:first|second|third|fourth|fifth|top|previous|preceding|next|last)(?: (?:two|three|four))? rows?\b|\b(?:row|one) (?:above|below|before)\b|\brow \d{1,2}\b'
                      r'|\b(?:as|see) above\b|\bditto\b', re.I)
# The steps a phrase names: 「순서 2 의 배포 전」, "before step 3", or a number that opens it (「3 의 재시작 전」)
STEP_REF = re.compile(r'(?:순서|\bsteps?) ?(\d+)|^ ?([1-9]\d*)(?= ?(?:의|번(?!째)|전(?:에)?(?![가-힣])|[과와]|사이))', re.I)
STEP_GAP = re.compile(r'(?:순서 ?|^ ?)(\d+)(?: ?번)? ?[과와~-] ?(?:순서 ?)?(\d+)(?: ?번)? ?사이|\bbetween steps? (\d+) and (?:step )?(\d+)', re.I)
STEP_LATER = re.compile(r'끝|마[치친]|완료|뒤|까지|다음|지나|(?<!오)후(?:에|로|의)?(?![가-힣])|(?<![재창광신경사])고 |(?:에서|부터) ?\d+(?: ?(?:번|단계))? ?(?:으?로|까지)(?![가-힣])')    # 「순서 1 이후 재시작 전」, 「순서 1 에서 2 로 넘어가기 전」: the moment is past that step
KD = {'add': '+', 'del': '−', 'mod': '~'}


def step_refs(last, steps):
    """The steps a phrase names. A number that opens it without 「순서」 is one only when the order has it: 「10 번 재시도가 끝나기 전」 names none."""
    return [m for m in STEP_REF.finditer(last or '') if m[1] or int(m[2]) in steps]


def stop_at(last, steps):
    """The step right above which the last moment stands. Its first sentence says it plainly in three forms: one step and 「전」 at the end of a phrase (「순서 2 의 마이그레이션 전」),
    "before" ahead of the only step ("before the restart in step 3"), and the gap between two steps (「순서 2 와 3 사이」). Any other gives None: a line at the wrong step is worse than none."""
    said = re.split(r'[.;](?=\s|$)', last or '')[0]
    gap, refs = STEP_GAP.search(said), step_refs(said, steps)
    if gap:
        a, b = sorted(int(x) for x in gap.groups() if x)
        return b if b == a + 1 and b in steps else None
    if len(refs) != 1:
        return None
    ahead, behind = said[:refs[0].start()], said[refs[0].end():]
    ends = re.search(r'(?<![가-힣])전(?:에|까지)?\s*(?:$|[,:()」])', behind)
    if ends and not STEP_LATER.search(behind[:ends.start()]) or (
            re.search(r'\bbefore\b', ahead, re.I) and not re.search(r'\b(?:after|once|until|through|including|follows?|following)\b', ahead, re.I)):
        return int(refs[0][1] or refs[0][2])
    return None


T = {
    'ko': {
        'prs': lambda n: f'PR {n}건',
        'layer': {'data': '데이터', 'api': 'API 스펙', 'behavior': '동작', 'screen': '화면', 'user': '사용자에게 달라지는 것', 'compat': '호환성'},
        'sum_aria': '요약', 'pill_same': '그대로', 'pill_cap': '바뀐 곳',
        'badge': {'yes': 'breaking change', 'ord': '배포 순서를 어기면 깨짐', 'no': '호환'},
        'until': {'reload': '새로고침 전까지', 'restart': '재시작 전까지', 'update': '업데이트 전까지', 'expire': '만료 전까지',
                  'deploy_end': '배포가 끝날 때까지'},
        'until_after': {'reload': '배포가 끝나고 새로고침할 때까지', 'restart': '배포가 끝나고 재시작할 때까지',
                        'update': '배포가 끝나고 업데이트할 때까지', 'expire': '배포가 끝나고 만료될 때까지'},
        'broken': lambda u: f'{u} 깨짐',
        'loses': '옛 버전에서 값이 사라짐', 'warn_loses': '값이 사라짐',
        'ends': {'reload': '새로고침하면 풀린다', 'restart': '재시작하면 풀린다', 'update': '업데이트하면 풀린다', 'expire': '만료되면 풀린다',
                 'deploy_end': '배포가 끝나면 풀린다'},
        'places': lambda n, m, end: (f'호환성 표에는 깨지는 곳이 {n}곳 있고, {"모두 " if n > 1 else ""}{end}' + (f'. 확인하지 못한 곳은 {m}곳이다' if m else '')) if end else (
            '호환성 표에는 ' + ', '.join(x for x in (n and f'깨지는 곳이 {n}곳', m and f'확인하지 못한 곳이 {m}곳') if x) + ' 있다'),
        'downtime': '중단 필요',
        'phase': {'expand': '새것만 더함: 옛 방식도 그대로 됨', 'migrate': '새것으로 옮기는 중: 옛 방식도 아직 됨',
                  'contract': '옛것을 없앰: 쓰던 곳을 먼저 옮겨야 함', 'swap': '옛 방식이 바로 막힘: 함께 쓰는 기간 없음'},
        'warn_order': '배포 순서', 'warn_yes': '배포하면 깨짐', 'warn_flag': '켜면 깨짐', 'warn_stored': '쌓인 데이터', 'warn_outside': '리포 밖 호출처', 'existing': '기존 데이터',
        'merge': {'merge': {'go': '이대로 머지해도 된다', 'after': '머지 전에 할 일이 있다', 'no': '이대로 머지하면 안 된다'},
                  'ship': {'go': '이대로 내보내도 된다', 'after': '내보내기 전에 할 일이 있다', 'no': '이대로 내보내면 안 된다'}},
        'premise': '확인하지 못한 전제', 'premise_none': '맨 위에 적은 것 말고는, 표시한 곳이 어느 쪽으로 밝혀져도 머지 판단은 그대로다. ', 'premise_test': '확인하는 법: ',
        'back': {'ok': '되돌리기 가능', 'no': '배포만 되돌리면 안 됨', 'unverified': '되돌리기 확인하지 못함'},
        'back_later': lambda n, x: f'순서 {n} 뒤: {x}',
        'toc': ('절', '순서', '되돌리기'),
        'last': '되돌릴 수 있는 마지막 때: ', 'last_no': '되돌릴 수 있는 마지막 때(고친 뒤 기준): ', 'last_step': lambda n: f'순서 {n} 전',
        'ship': '배포',
        'in_detail': ', 자세히', 'uc_h': '사용자에게 달라지는 것', 'uc_head': ('사용자 행동', '지금', '바뀐 뒤'),
        'uc_link': ' 단계별 근거는 아래 <a href="#s1">시나리오</a>에 있다.',
        'uc_head_no': ('사용자 행동', '지금', '이대로 나가면'),
        'uc_no': '고치기 전 코드가 기준이다. 필요한 수정이 모두 들어가면 달라질 수 있다.',
        'uc_more': lambda n: f' <a href="#user">아래 표</a>에 {n}가지가 더 있다.',
        'order_no': ' (고친 뒤 기준)', 'tobe_no': 'TO-BE 는 아직 고치기 전 커밋이다',
        'order_h': '머지와 배포 순서', 'order_head': ('순서', 'PR', '마지막 커밋', '먼저 끝낼 것'), 'order_do': '할 일',
        'scope_b': '확인 범위', 'ck_scope': '확인 범위', 'when_no': '조건',
        'ck_ran': '테스트 ', 'ck_not_ran': '테스트를 돌린 결과가 없다', 'ck_no_test': '테스트가 없다', 'ck_no_shot': '화면 캡처가 없다',
        'ck_reach': lambda n, m: f'바뀐 것을 쓰는 {n}곳 중 {m}곳만 끝까지 읽었다' if m else f'바뀐 것을 쓰는 {n}곳 중 끝까지 읽은 곳이 없다', 'ck_steps': lambda n: f'{n}단계', 'ck_items': lambda n: f'{n}건',
        'rerun': lambda r, f: f'코드와 다시 대조한 문장 <span data-k="rerun">{r}</span>개, 그중 고친 것 <span data-k="fixed">{f}</span>개.',
        'not_rerun': '<span data-k="rerun">문장을 코드와 다시 대조하지 않음</span>.',
        'counts': lambda: ('추정 <span data-k="est">\x00est\x00</span>곳, 확인하지 못함 <span data-k="unv">\x00unv\x00</span>곳, '
                           '실물(캡처나 실제 응답) 없음 <span data-k="na">\x00na\x00</span>곳.'),
        'asks_aria': '읽는 사람이 묻는 것',
        'decide_h': '정해야 할 것', 'read_h': '코드에서 먼저 볼 파일', 'check_h': '직접 확인하는 법',
        'none': '없음. ',
        'decide_fold': '근거',
        'decide_ev': {n: f'위 {w} 줄의 근거: ' for n, w in enumerate(('한', '두', '세', '네', '다섯', '여섯'), 1)},
        'size': lambda f, a, d, n: f'파일 {f}개, <b>+{a} −{d}</b>, 새 파일 {n}개',
        'read_fold': '전제와 테스트',
        'new_lines': lambda n, k: f'새 파일 {n}개의 {k:,}줄은 위 줄 수에 들어 있지 않다.',
        'tests': '테스트 함수: ', 'ran': '테스트: ', 'ran_none': '돌린 결과 없음', 'no_test': r'테스트 없음', 'ran_re': r'(?s)실행 결과: *(?=.*(?:(?:통과|실패) (?:\*\*)?[\d,]+(?:\*\*)?개|확인하지 못함|테스트 없음))(\S.*?)\.?\s*$', 'ran_say': '실행 결과: 통과 n개 / 통과 n개, 실패 m개(<실패한 테스트>) / 확인하지 못함 / 테스트 없음',
        'check_fold': lambda n: f'실행 방법과 나머지 {n}건' if n else '실행 방법',
        'get': '받기: ', 'run': '빌드와 실행: ', 'seed': '시드: ',
        'scn_h': '시나리오별 전후', 'picks_aria': '시나리오 고르기', 'scn': lambda n: f'시나리오 {n}',
        'tally': lambda n: f'{n}/6 바뀜', 'new': '신설',
        'legend': ('점선과 빗금', '실선과 채움', '걸친 단계 하나는 두 쪽이 같다는 뜻이다'),
        'cells': ['준비', '요청', '응답', '화면', '로그', '결과'],
        'sk': ['전제 조건', '트리거', '처리', '접점', '감사 추적', '사후 조건'],
        'same': '같음', 'na': '해당 없음',
        'rail_foot': '단계를 누르면 그 내용이 아래에 펼쳐진다.<span class="kb"> 좌우 화살표 키로도 옮긴다.</span>', 'all': '여섯 단계 모두 펼치기',
        'new_ml': 'AS-IS: 이 행동을 할 수 없다. ', 'change_req': '변경 요청', 'cutover': '배포할 때',
        'commits': lambda r: f'{r} 커밋: ', 'from': '에서',
        'tl_aria': '머지 순서. ',
        'gate_hard': '굵은 세로선은 지켜야 하는 순서다.', 'gate_soft': '가는 세로선은 어겨도 깨지지 않는 순서다.',
        'src': '근거: ',
        'see_stage': lambda sid: f'캡처는 아래 <a href="#{sid}">화면 전후</a>에서 본다. ',
        'fields_head': ('필드', '변경', '리소스'), 'chg': {'add': '추가', 'del': '빠짐', 'mod': '바뀜', 'eq': '같음'},
        'emit': ('남긴다', '남기지 않는다'), 'log_legend': ('남는다', '남지 않는다'),
        'stage_h': '화면 전후', 'cmp_aria': '화면 비교 방식', 'modes': ('나란히', '스와이프', '겹쳐 보기'), 'marks': '바뀐 곳 표시',
        'same_stage': '두 캡처가 같다.',
        'slide_aria': lambda a, b: f'{a} 와 {b} 사이 위치' if (a, b) == ('AS-IS', 'TO-BE') else f'{a}, {b} 사이 위치', 'changed_h': '바뀐 곳',
        'missing_side': lambda s: f'실물 없음({s}): ', 'missing': '실물 없음: ',
        'base_h': '기준 커밋과 캡처 출처', 'base_lead': '무엇과 무엇을 비교했고 캡처를 어디서 찍었는지 적는다.', 'base_head': ('구분', '리포', '커밋', '비고'),
        'base_kind': {'asis': 'AS-IS', 'tobe': 'TO-BE', 'capture': '캡처'},
        'chain_h': '영향 경로', 'branch': lambda n: f'갈래 {n}: ',
        'unchanged_h': '변경 없는 레이어', 'no_change': '변경 없음.', 'unintended_h': '의도 밖 변경',
        'compat_head': ('호출처', '깨질 수 있나', '깨지는 조건', '안전해지는 시점', '옛 방식 사용'),
        'yn': {'yes': '예', 'ord': '순서를 어기면', 'no': '아니오', 'na': '해당 없음', 'unverified': '확인하지 못함'},
        'partial': '부분 배포 상태: ', 'compat_fold': '호출처별 표', 'reach_h': '찾아본 범위',
        'reach': lambda n, m, left: '리포 안에는 없다.' if n == 0 else f'{n}곳을 {"모두 " if n > 1 else ""}끝까지 읽었다.' if n == m
                 else f'{n}곳 중 {f"{m}곳을 끝까지 읽었다" if m else "끝까지 읽은 곳이 없다"}. 읽지 않은 곳: {left}.',
        'rows': lambda n: f'({n}행)',
        'heads': {'api_fields': ('필드', 'AS-IS', 'TO-BE', '시맨틱 변경'), 'data_fields': ('테이블과 필드', 'AS-IS', 'TO-BE', '근거'),
                  'inputs': ('입력과 상태', 'AS-IS', 'TO-BE', '근거'), 'links': ('번호', '무엇이 오가나', '인증', '근거'),
                  'user_ac': ('이슈 AC와 사용자 행동', 'AS-IS', 'TO-BE', '맡은 PR'), 'user_action': ('사용자 행동', 'AS-IS', 'TO-BE'),
                  'runs': ('회차', '커밋', '확인한 것', '결과'), 'call_sites': ('호출하는 곳', '파일', '읽는 필드')},
        'chip_max': (28, 28, 20, 16, 14, 14), 'unwritten': '커밋 전', 'no_commit': '없음', 'unknown': '확인하지 못함',
    },
    'en': {
        'prs': lambda n: f'{n} PR' if n == 1 else f'{n} PRs',
        'layer': {'data': 'Data', 'api': 'API contract', 'behavior': 'Behavior', 'screen': 'Screen', 'user': 'What changes for users',
                  'compat': 'Compatibility'},
        'sum_aria': 'Summary', 'pill_same': 'unchanged', 'pill_cap': 'Changed',
        'badge': {'yes': 'breaking change', 'ord': 'Breaks if rollout order is wrong', 'no': 'Compatible'},
        'until': {'reload': 'Until reloaded', 'restart': 'Until restarted', 'update': 'Until updated', 'expire': 'Until expired',
                  'deploy_end': 'Until the deploy ends'},
        'until_after': {'reload': 'Until reloaded after the deploy', 'restart': 'Until restarted after the deploy',
                        'update': 'Until updated after the deploy', 'expire': 'Until expired after the deploy'},
        'broken': lambda u: f'Broken {u[0].lower()}{u[1:]}',
        'loses': 'Old version loses data', 'warn_loses': 'Data lost',
        'ends': {'reload': 'fixed by a reload', 'restart': 'fixed by a restart', 'update': 'fixed by an update', 'expire': 'over once it expires',
                 'deploy_end': 'over when the deploy ends'},
        'places': lambda n, m, end: 'In the compatibility table: ' + ', '.join(x for x in (
            n and f'{n} that break{"s" if n == 1 else ""}', end and f'{"each " if n > 1 else ""}{end}', m and f'{m} not checked') if x),
        'downtime': 'Needs downtime',
        'phase': {'expand': 'Adds only: the old way still works', 'migrate': 'Moving to the new: the old way still works',
                  'contract': 'Removes the old: move its callers first', 'swap': 'Old way stops at once: no overlap period'},
        'warn_order': 'Rollout order', 'warn_yes': 'Breaks on release', 'warn_flag': 'Breaks when turned on', 'warn_stored': 'Stored data', 'warn_outside': 'Outside the repo', 'existing': 'Existing data',
        'merge': {'merge': {'go': 'OK to merge as is', 'after': 'Something to do before merging', 'no': 'Do not merge as is'},
                  'ship': {'go': 'OK to ship as is', 'after': 'Something to do before shipping', 'no': 'Do not ship as is'}},
        'premise': 'Unverified premise', 'premise_none': 'Apart from what the top line names, nothing marked here would change its answer. ', 'premise_test': 'How to find out: ',
        'back': {'ok': 'Rollback possible', 'no': 'Redeploying is not enough', 'unverified': 'Rollback not verified'},
        'back_later': lambda n, x: f'After step {n}: {x[0].lower()}{x[1:]}',
        'toc': ('Sections', 'Order', 'Rollback'),
        'last': 'Last moment to go back: ', 'last_no': 'Last moment to go back (after the edits): ', 'last_step': lambda n: f'before step {n}',
        'ship': 'Ship',
        'in_detail': ', in detail', 'uc_h': 'What changes for users', 'uc_head': ('User action', 'Now', 'After'),
        'uc_link': ' Step-by-step evidence is in the <a href="#s1">scenarios</a> below.',
        'uc_head_no': ('User action', 'Now', 'If shipped as is'),
        'uc_no': 'This is the code before the edits. The table can change once every needed edit is in.',
        'uc_more': lambda n: f' {n} more {"is" if n == 1 else "are"} in <a href="#user">the table below</a>.',
        'order_no': ' (after the edits)', 'tobe_no': 'TO-BE is the commit before the edits',
        'order_h': 'Merge and rollout order', 'order_head': ('Order', 'PR', 'Head commit', 'Finish first'), 'order_do': 'Step to take',
        'scope_b': 'Checked', 'ck_scope': 'What was checked', 'when_no': 'Condition',
        'ck_ran': 'Tests: ', 'ck_not_ran': 'No test result', 'ck_no_test': 'There are no tests', 'ck_no_shot': 'No screen captures',
        'ck_reach': lambda n, m: f'Only {m} of the {n} places that use what changed were read to the end' if m else f'None of the {n} places that use what changed was read to the end', 'ck_steps': lambda n: f'({n} steps)', 'ck_items': lambda n: f'({n})',
        'rerun': lambda r, f: f'<span data-k="rerun">{r}</span> statement{"" if r == 1 else "s"} checked again against the code, <span data-k="fixed">{f}</span> corrected.',
        'not_rerun': '<span data-k="rerun">Statements not checked again against the code</span>.',
        'counts': lambda: ('<span data-k="est">\x00est\x00</span> assumed, <span data-k="unv">\x00unv\x00</span> not verified, '
                           '<span data-k="na">\x00na\x00</span> with no capture or real response.'),
        'asks_aria': 'What readers ask',
        'decide_h': 'To decide', 'read_h': 'Files to open first', 'check_h': 'How to check',
        'none': 'None. ',
        'decide_fold': 'Evidence',
        'decide_ev': {1: 'Evidence for the item above: ',
                      **{n: f'Evidence for the {w} items above: ' for n, w in enumerate(('two', 'three', 'four', 'five', 'six'), 2)}},
        'size': lambda f, a, d, n: f'{f} file{"" if f == 1 else "s"}, <b>+{a} −{d}</b>, {n} new file{"" if n == 1 else "s"}',
        'read_fold': 'Premises and tests',
        'new_lines': lambda n, k: (f'The {k:,} line{"" if k == 1 else "s"} of the {n} new file{"" if n == 1 else "s"} '
                                   f'{"is" if k == 1 else "are"} not included in the line counts above.'),
        'tests': 'Test functions: ', 'ran': 'Tests: ', 'ran_none': 'no result', 'no_test': r'[Nn]o tests', 'ran_re': r'(?s)Run result: *(?=.*(?:[\d,]+(?:\*\*)? (?:passed|failed)|Not verified|[Nn]o tests))(\S.*?)\.?\s*$', 'ran_say': 'Run result: n passed / n passed, m failed (<tests>) / Not verified / no tests',
        'check_fold': lambda n: f'How to run, and {n} more' if n else 'How to run',
        'get': 'Get the code: ', 'run': 'Build and run: ', 'seed': 'Seed: ',
        'scn_h': 'Scenarios, before and after', 'picks_aria': 'Choose a scenario', 'scn': lambda n: f'Scenario {n}',
        'tally': lambda n: f'{n}/6 changed', 'new': 'New',
        'legend': ('dashed and hatched', 'solid and filled', 'A step that spans both lanes is the same on both sides'),
        'cells': ['Setup', 'Request', 'Response', 'Screen', 'Logs', 'Outcome'],
        'sk': ['Precondition', 'Trigger', 'Process', 'Touchpoint', 'Audit trail', 'Postcondition'],
        'same': 'Same', 'na': 'Not applicable',
        'rail_foot': 'Select a step to expand it below.<span class="kb"> The left and right arrow keys also move between steps.</span>',
        'all': 'Expand all six steps',
        'new_ml': 'AS-IS: This action is not possible. ', 'change_req': 'Change request', 'cutover': 'During rollout',
        'commits': lambda r: f'{r} commits: ', 'from': 'to',
        'tl_aria': 'Merge order. ',
        'gate_hard': 'A thick vertical line is an order that must be kept.',
        'gate_soft': 'A thin vertical line is an order that breaks nothing when not kept.',
        'src': 'Evidence: ',
        'see_stage': lambda sid: f'The captures are under <a href="#{sid}">Screens, before and after</a> below. ',
        'fields_head': ('Field', 'Change', 'Resource'), 'chg': {'add': 'Added', 'del': 'Removed', 'mod': 'Changed', 'eq': 'Same'},
        'emit': ('Emitted', 'Not emitted'), 'log_legend': ('Written', 'Not written'),
        'stage_h': 'Screens, before and after', 'cmp_aria': 'Screen comparison mode', 'modes': ('2-up', 'Swipe', 'Onion skin'),
        'marks': 'Show changes', 'same_stage': 'The two captures are the same.', 'slide_aria': lambda a, b: f'Position between {a} and {b}', 'changed_h': 'What changed',
        'missing_side': lambda s: f'Not available ({s}): ', 'missing': 'Not available: ',
        'base_h': 'Base commits and capture sources', 'base_lead': 'What was compared, and where the captures come from.', 'base_head': ('Item', 'Repo', 'Commit', 'Notes'),
        'base_kind': {'asis': 'AS-IS', 'tobe': 'TO-BE', 'capture': 'Captures'},
        'chain_h': 'Impact chain', 'branch': lambda n: f'Branch {n}: ',
        'unchanged_h': 'Unchanged layers', 'no_change': 'No change.', 'unintended_h': 'Unintended changes',
        'compat_head': ('Consumer', 'Can it break?', 'Breaks when', 'Safe after', 'Uses old contract'),
        'yn': {'yes': 'Yes', 'ord': 'If the rollout order is wrong', 'no': 'No', 'na': 'Not applicable', 'unverified': 'Not verified'},
        'partial': 'Partial rollout state: ', 'compat_fold': 'By consumer', 'reach_h': 'Searched',
        'reach': lambda n, m, left: 'none in the repo.' if n == 0 else f'{"1 place" if n == 1 else "both places" if n == 2 else f"all {n} places"} read to the end.' if n == m
                 else f'{m or "none"} of {n} place{"" if n == 1 else "s"} read to the end. Not read: {left}.',
        'rows': lambda n: f'({n} row)' if n == 1 else f'({n} rows)',
        'heads': {'api_fields': ('Field', 'AS-IS', 'TO-BE', 'Semantic change'), 'data_fields': ('Table and field', 'AS-IS', 'TO-BE', 'Evidence'),
                  'inputs': ('Input or state', 'AS-IS', 'TO-BE', 'Evidence'), 'links': ('No.', 'What goes over it', 'Authentication', 'Evidence'),
                  'user_ac': ('Acceptance criterion', 'AS-IS', 'TO-BE', 'Covered by'), 'user_action': ('User action', 'AS-IS', 'TO-BE'),
                  'runs': ('Run', 'Commit', 'What was checked', 'Result'), 'call_sites': ('Caller', 'File', 'Fields read')},
        'chip_max': (40, 34, 28, 22, 18, 18), 'unwritten': 'Uncommitted', 'no_commit': 'None', 'unknown': 'Not verified',
    },
}


# ---------------------------------------------------------------- checking

def screen_at(d):
    """Where the page shows that the screen changed: the captures of the first scenario whose screen step changed, or that step."""
    s = d.get('scenarios')
    for i, it in enumerate(s.get('items') or [] if isinstance(s, dict) else [], 1):
        c = it.get('cells') if isinstance(it, dict) else None
        if isinstance(c, list) and len(c) == 6 and isinstance(c[3], dict) and c[3].get('kind') in KD:
            return f'#s{i}-stage' if it.get('stages') else f'#s{i}-p4'
    return None


class Checker:
    """Reads values out of doc.json and records every mismatch with its path. A bad value comes back as a harmless default,
    so rendering goes on and all errors are reported together."""

    def __init__(self):
        self.errors = []

    def err(self, path, msg):
        self.errors.append(f'{path or "(top)"}: {msg}')

    def obj(self, v, path, req, opt=()):
        if not isinstance(v, dict):
            self.err(path, f'expected an object, got {kind_of(v)}')
            return {}
        for k in v:
            if k not in req and k not in opt:
                self.err(join(path, k), 'unknown field')
        for k in req:
            if k not in v:
                self.err(join(path, k), 'missing')
        return v

    def lst(self, o, k, path, lo=0, hi=None):
        v = o.get(k, [])
        p = join(path, k)
        if not isinstance(v, list):
            self.err(p, f'expected a list, got {kind_of(v)}')
            return []
        if len(v) < lo:
            self.err(p, f'expected at least {lo} item(s), got {len(v)}')
        if hi is not None and len(v) > hi:
            self.err(p, f'expected at most {hi} item(s), got {len(v)}')
        return v

    def text(self, o, k, path, null=False, default=''):
        if k not in o:
            return None if null else default
        return self.text_v(o[k], join(path, k), null)

    def text_v(self, v, path, null=False):
        if v is None and null:
            return None
        if not isinstance(v, str):
            self.err(path, f'expected text{" or null" if null else ""}, got {kind_of(v)}')
            return None if null else ''
        if not v.strip():
            self.err(path, 'expected text, got an empty string' + (' (use null)' if null else ''))
        elif '\n' in v:
            self.err(path, 'expected one line of text, got a line break')
        return v

    def enum(self, o, k, path, choices, null=False):
        v = o.get(k)
        if v is None and null:
            return None
        if v not in choices:
            self.err(join(path, k), f'expected one of {", ".join(choices)}{" or null" if null else ""}, got {json.dumps(v, ensure_ascii=False)}')
            return None
        return v

    def int_(self, o, k, path, null=False, lo=None, hi=None):
        v = o.get(k)
        if v is None and null:
            return None
        if not isinstance(v, int) or isinstance(v, bool):
            self.err(join(path, k), f'expected an integer{" or null" if null else ""}, got {kind_of(v)}')
            return lo or 0
        if (lo is not None and v < lo) or (hi is not None and v > hi):
            self.err(join(path, k), f'expected an integer from {lo} to {hi}, got {v}')
        return v

    def num(self, o, k, path, lo=0, hi=100):
        v = o.get(k)
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            self.err(join(path, k), f'expected a number, got {kind_of(v)}')
            return 0
        if v < lo or v > hi:
            self.err(join(path, k), f'expected a number from {lo} to {hi}, got {v}')
        return v

    def bool_(self, o, k, path, default=False):
        if k not in o:
            return default
        v = o[k]
        if not isinstance(v, bool):
            self.err(join(path, k), f'expected true or false, got {kind_of(v)}')
            return default
        return v


def join(path, k):
    return f'{path}[{k}]' if isinstance(k, int) else (f'{path}.{k}' if path else k)


def kind_of(v):
    if v is None:
        return 'null'
    return {bool: 'a boolean', int: 'a number', float: 'a number', str: 'text', list: 'a list', dict: 'an object'}.get(type(v), type(v).__name__)


def placeholders(v, path, ck):
    if isinstance(v, str):
        if '{{' in v:
            ck.err(path, f'unfilled placeholder 「{v[:60]}」')
    elif isinstance(v, list):
        for i, x in enumerate(v):
            placeholders(x, join(path, i), ck)
    elif isinstance(v, dict):
        for k, x in v.items():
            placeholders(x, join(path, k), ck)


def texts(v, path=''):
    """Every text of a part of doc.json with the path to it."""
    if isinstance(v, str):
        yield path, v
    elif isinstance(v, (list, dict)):
        for k, x in enumerate(v) if isinstance(v, list) else v.items():
            yield from texts(x, join(path, k))


# ---------------------------------------------------------------- text marks

# Only an anchor or a web address becomes a link. Anything else (javascript:, file:) stays as the text that was written
LINK = re.compile(r'\[((?:\\.|[^\]\\])+)\]\(((?:#|https?://)[^)\s]+)\)')


def esc(s, quote=False):
    return html.escape(s, quote=quote)


# folders / file name . extension : line. A path like this is set in three parts
PATH = re.compile(r'((?:[^\s/:]+/)+)([^\s/:]+\.[A-Za-z][A-Za-z0-9]{0,9})(:\d+(?:-\d+)?)?')


def code(s):
    """An identifier. A file path breaks after a slash, a long file name after a hyphen too, elsewhere only where it is wider than the line, and its folders stay quiet. A short one moves
    to the next line whole."""
    m = PATH.fullmatch(s)
    if not m:
        return f'<code>{esc(s)}</code>'
    names = [f'{esc(x)}/<wbr>' for x in m.group(1).split('/')[:-1]]
    up = f'<span class="up">{"".join(names[:-1])}</span>' if names[1:] else ''    # what a phone may leave out when the path is a link
    folders = f'<span class="dir">{up}{names[-1]}</span>'
    name = esc(m.group(2)) + (f'<span class="ln">{m.group(3)}</span>' if m.group(3) else '')
    if len(s) <= 36:    # one line of the narrowest column on a wide screen
        return f'<code><span class="file">{folders}{name}</span></code>'
    return f'<code>{folders}<span class="file{" long" if len(m.group(2)) > 36 else ""}">{name}</span></code>'


def md(s):
    """`code`, **bold**, [text](url); a backslash keeps the next mark character as it is; everything else is escaped."""
    if s is None:
        return ''
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c == '\\' and i + 1 < n and s[i + 1] in '\\`*[]':
            out.append(esc(s[i + 1]))
            i += 2
        elif c == '`' and s.find('`', i + 1) > i:
            j = s.find('`', i + 1)
            out.append(code(s[i + 1:j]))
            i = j + 1
        elif s.startswith('**', i) and s.find('**', i + 2) > i + 2:
            j = s.find('**', i + 2)
            out.append(f'<b>{md(s[i + 2:j])}</b>')
            i = j + 2
        elif c == '[' and LINK.match(s, i):
            m = LINK.match(s, i)
            out.append(f'<a href="{esc(m.group(2), True)}">{md(m.group(1))}</a>')
            i = m.end()
        else:
            out.append(esc(c))
            i += 1
    return ''.join(out)


def code_or_md(s):
    """A value with no marks at all is one identifier: shown as code. Otherwise the marks decide."""
    if s is None:
        return ''
    return code(s) if not re.search(r'[`*\[\\]', s) else md(s)


def shas(s):
    """The commits a text names, in lower case. `A1B2C3D` in backticks and 「a1b2c3d (PR head)」 name one too."""
    return SHA.findall(str(s or '').lower())


def alone(text):
    """The first line number of a text that stands before any file in it (「거절한다 `:129`」), or None. A usual port is none."""
    ev = load('evidence_check')
    p = ev.Refs()
    p.feed(f'<p>{md(text)}</p>')
    p.close()
    read = [r['text'] for r in p.refs]
    return next((x for x in re.findall(r'`(:\d+(?:-\d+)?)`', text or '') if x not in read and x[1:] not in ev.PORTS), None)


def plain(s):
    """A text without its marks and spaces, to tell whether two cells say the same."""
    return re.sub(r'[\s`*\\]', '', str(s))


def same_commit(a, b):
    return a.startswith(b) or b.startswith(a)


def commit(s):
    return f'<code>{esc(s)}</code>' if SHA.fullmatch(s or '') else md(s)


def fmt(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


# ---------------------------------------------------------------- rendering

class Renderer:
    def __init__(self, doc, base):
        self.ck = Checker()
        self.doc = doc
        self.base = base
        self.L = T['ko']
        self.includes = []
        self.notes = []     # what the build says without stopping
        self.stage_no = 0
        self.h3_ids = []    # (where in doc.json, id)

    # -- small pieces

    def file_ok(self, name, path, what):
        if not isinstance(name, str) or not name:
            return
        full = os.path.realpath(os.path.join(self.base, name))
        if os.path.isabs(name) or os.path.commonpath([full, os.path.realpath(self.base)]) != os.path.realpath(self.base):
            self.ck.err(path, f'expected a {what} path inside the folder of doc.json, got {name}')
        elif not os.path.isfile(full):
            self.ck.err(path, f'{what} not found next to doc.json: {name}')

    # -- blocks

    def blocks(self, v, path, ctx=None):
        if not isinstance(v, list):
            self.ck.err(path, f'expected a list of blocks, got {kind_of(v)}')
            return []
        out = []
        for i, b in enumerate(v):
            out += self.block(b, join(path, i), ctx)
        return out

    def block(self, b, path, ctx):
        ck, L = self.ck, self.L
        if not isinstance(b, dict) or 'type' not in b:
            ck.err(path, 'expected a block object with a type')
            return []
        t = b['type']
        shapes = {'same': ['text'], 'include': ['file'], 'split': ['b'], 'fields': ['rows'], 'logs': ['rows'],
                  'cost': ['label', 'a', 'b'], 'table': ['head', 'rows'], 'details': ['summary', 'blocks'], 'p': ['text'],
                  'note': ['text'], 'src': ['text'], 'list': ['items'], 'h3': ['text'], 'stage': None, 'missing': ['text']}
        if t not in shapes:
            ck.err(join(path, 'type'), f'expected one of {", ".join(shapes)}, got {json.dumps(t, ensure_ascii=False)}')
            return []
        if t == 'stage':
            return self.stage(b, path, None, stage_block=True)
        opt = {'split': ['a', 'rich'], 'table': ['cmp', 'fold', 'head_last'], 'h3': ['id']}.get(t, [])
        ck.obj(b, path, ['type'] + shapes[t], opt)
        if t == 'same':
            lab = L['na'] if ctx == 'na' else L['same']
            return [f'<div class="side same"><b>{lab}.</b> {md(ck.text(b, "text", path))}</div>']
        if t == 'include':
            name = b.get('file')
            if not isinstance(name, str) or not name.strip():
                ck.err(join(path, 'file'), 'expected a file name')
                return []
            self.file_ok(name, join(path, 'file'), 'include file')
            if '-->' in name:
                ck.err(join(path, 'file'), 'a file name cannot hold -->')
            self.includes.append(name)
            return [f'<!-- include: {name} -->']
        if t == 'split':
            def side(k, cls, lt):
                v = b.get(k)
                p = join(path, k)
                if isinstance(v, list):
                    if not v:
                        ck.err(p, 'expected text or a non-empty list of texts')
                    body = '<ul>' + ''.join(f'<li>{md(ck.text_v(x, join(p, i)))}</li>' for i, x in enumerate(v)) + '</ul>'
                else:
                    body = f'<p>{md(ck.text_v(v, p))}</p>'
                return f'  <div class="side {cls}"><i class="lt {lt}">{"AS-IS" if lt == "a" else "TO-BE"}</i>{body}</div>'
            rich = ck.bool_(b, 'rich', path)
            if b.get('a') is None:
                return ['<div class="split solo">', side('b', 'b', 'b'), '</div>']
            return [f'<div class="split{" rich" if rich else ""}">', side('a', 'a hatch', 'a'), side('b', 'b', 'b'), '</div>']
        if t == 'fields':
            rows = []
            for i, r in enumerate(ck.lst(b, 'rows', path, lo=1)):
                p = join(join(path, 'rows'), i)
                ck.obj(r, p, ['field', 'change', 'res'], ['type'])
                if not isinstance(r, dict):
                    continue
                ch = ck.enum(r, 'change', p, ['add', 'del', 'mod', 'eq'])
                fv = r.get('field')
                if isinstance(fv, dict):
                    ck.obj(fv, join(p, 'field'), ['old', 'new'])
                    fld = (f'<code class="old">{esc(ck.text(fv, "old", join(p, "field")))}</code> → '
                           f'<code class="new">{esc(ck.text(fv, "new", join(p, "field")))}</code>')
                else:
                    fld = code_or_md(ck.text(r, 'field', p))
                typ = ck.text(r, 'type', p, null=True)
                if typ:
                    fld += f' <code>{esc(typ)}</code>'
                if ch == 'eq':
                    chg = f'<span class="chg eq">{L["chg"]["eq"]}</span>'
                elif ch:
                    chg = f'<span class="chg"><i class="kd {ch}" aria-hidden="true">{KD[ch]}</i>{L["chg"][ch]}</span>'
                else:
                    chg = ''
                cls = f' class="{ch}"' if ch in ('add', 'del') else ''
                rows.append(f'    <tr{cls}><td>{fld}</td><td>{chg}</td><td>{md(ck.text(r, "res", p))}</td></tr>')
            h = ''.join(f'<th>{x}</th>' for x in L['fields_head'])
            return ['<table class="ft">', f'  <thead><tr>{h}</tr></thead>', '  <tbody>', *rows, '  </tbody>', '</table>']
        if t == 'logs':
            out = ['<div class="logs">']
            for i, r in enumerate(ck.lst(b, 'rows', path, lo=1)):
                p = join(join(path, 'rows'), i)
                ck.obj(r, p, ['branch', 'event', 'change'], ['a', 'b'])
                if not isinstance(r, dict):
                    continue
                ch = ck.enum(r, 'change', p, ['add', 'del', 'mod', 'eq'])
                kd = f'<i class="kd {ch}" aria-hidden="true">{KD[ch]}</i>' if ch in KD else ''
                out.append('  <div class="logrow">')
                out.append(f'    <div class="ev"><div class="ch">{kd}{md(ck.text(r, "branch", p))}</div>{code_or_md(ck.text(r, "event", p))}</div>')
                for k, cls, lt in (('a', 'la hatch', 'a'), ('b', 'lb', 'b')):
                    s = r.get(k)
                    if s is None:
                        continue
                    sp = join(p, k)
                    ck.obj(s, sp, ['emit', 'text'])
                    if not isinstance(s, dict):
                        continue
                    em = ck.bool_(s, 'emit', sp)
                    dot = 'dot' if em else 'dot off'
                    out.append(f'    <div class="{cls}"><i class="lt {lt}">{"AS-IS" if lt == "a" else "TO-BE"}</i><div class="emit">'
                               f'<i class="{dot}" aria-hidden="true"></i>{L["emit"][0 if em else 1]}</div>{md(ck.text(s, "text", sp))}</div>')
                out.append('  </div>')
            out.append('</div>')
            out.append(f'<p class="legend"><span><i class="dot" aria-hidden="true"></i>{L["log_legend"][0]}</span>'
                       f'<span><i class="dot off" aria-hidden="true"></i>{L["log_legend"][1]}</span></p>')
            return out
        if t == 'cost':
            out = [f'<div class="cost" role="img" aria-label="{esc(ck.text(b, "label", path), True)}">']
            for k, cls in (('a', 'a hatch'), ('b', 'b')):
                s = ck.obj(b.get(k), join(path, k), ['value', 'ratio'])
                r = fmt(ck.num(s, 'ratio', join(path, k)))
                out.append(f'  <div class="cbar"><i class="lt {k}">{"AS-IS" if k == "a" else "TO-BE"}</i><div class="track">'
                           f'<div class="fill {cls}" style="width:{r}%">{md(ck.text(s, "value", join(path, k)))}</div></div></div>')
            out.append('</div>')
            return out
        if t == 'table':
            return self.table(b, path)
        if t == 'details':
            inner = self.blocks(b.get('blocks'), join(path, 'blocks'))
            return [f'<details><summary>{md(ck.text(b, "summary", path))}</summary>', *['  ' + x for x in inner], '</details>']
        if t in ('p', 'note', 'src'):
            cls = '' if t == 'p' else f' class="{t}"'
            return [f'<p{cls}>{md(ck.text(b, "text", path))}</p>']
        if t == 'missing':
            return [f'<p class="missing">{L["missing"]}{md(ck.text(b, "text", path))}</p>']
        if t == 'list':
            items = ck.lst(b, 'items', path, lo=1)
            return ['<ul>', *[f'  <li>{md(ck.text_v(x, join(join(path, "items"), i)))}</li>' for i, x in enumerate(items)], '</ul>']
        if t == 'h3':
            i = ck.text(b, 'id', path, null=True)
            if i is not None and not re.fullmatch(r'[A-Za-z][\w-]*', i):
                ck.err(join(path, 'id'), f'expected an id of letters, digits, - and _, got {i}')
            elif i is not None and OWN_ID.fullmatch(i):
                ck.err(join(path, 'id'), f'{i} is an id the page gives itself, and its links would go to the wrong one: choose another')
            elif i is not None:
                self.h3_ids.append((join(path, 'id'), i))
            return [f'<h3{f" id={chr(34)}{esc(i, True)}{chr(34)}" if i else ""}>{md(ck.text(b, "text", path))}</h3>']
        return []

    def table(self, b, path):
        ck, L = self.ck, self.L
        head = b.get('head')
        if isinstance(head, str):
            if head not in L['heads']:
                ck.err(join(path, 'head'), f'expected one of {", ".join(L["heads"])} or a list of texts, got {head}')
                cells = []
            else:
                cells = [esc(x) for x in L['heads'][head]]
                if head == 'user_action':
                    cells.append(md(ck.text_v(b.get('head_last'), join(path, 'head_last'))))
                elif 'head_last' in b:
                    ck.err(join(path, 'head_last'), 'only with head user_action')
        elif isinstance(head, list) and head:
            cells = [md(ck.text_v(x, join(join(path, 'head'), i))) for i, x in enumerate(head)]
        else:
            ck.err(join(path, 'head'), f'expected a header key or a list of texts, got {kind_of(head)}')
            cells = []
        rows = []
        for i, r in enumerate(ck.lst(b, 'rows', path, lo=1)):
            p = join(join(path, 'rows'), i)
            if not isinstance(r, list):
                ck.err(p, f'expected a list of texts, got {kind_of(r)}')
                continue
            tds, width = [], 0
            for j, c in enumerate(r):
                if isinstance(c, dict):
                    ck.obj(c, join(p, j), ['old', 'new'])
                    tds.append(f'<td colspan="2"><code class="old">{esc(ck.text(c, "old", join(p, j)))}</code> → '
                               f'<code class="new">{esc(ck.text(c, "new", join(p, j)))}</code></td>')
                    width += 2
                else:
                    tds.append(f'<td>{md(ck.text_v(c, join(p, j)))}</td>')
                    width += 1
            if cells and width != len(cells):
                ck.err(p, f'expected {len(cells)} cells to match the header (a rename counts as two), got {width}')
            rows.append(f'    <tr>{"".join(tds)}</tr>')
        cls = 'ft cmp' if ck.bool_(b, 'cmp', path) else 'ft'
        cls += ' ev' if head in ('data_fields', 'inputs') else ''    # the last column is the evidence
        out = [f'<table class="{cls}">', f'  <thead><tr>{"".join(f"<th>{c}</th>" for c in cells)}</tr></thead>', '  <tbody>', *rows,
               '  </tbody>', '</table>']
        fold = ck.text(b, 'fold', path, null=True)
        if fold:
            return [f'<details><summary>{md(fold)} {L["rows"](len(rows))}</summary>', *out, '</details>']
        return out

    # -- stage

    def stage(self, st, path, sid, stage_block=False, k=1):
        ck, L = self.ck, self.L
        ck.obj(st, path, (['type'] if stage_block else []) + ['title', 'capnote'],
               ['wide', 'a', 'b', 'callouts', 'missing', 'offs', 'note', 'labels', 'same'])
        if not isinstance(st, dict):
            return []
        # Both sides can be the new version at two moments (references/screens.md): labels then replace AS-IS and TO-BE in this stage
        lab = {'a': 'AS-IS', 'b': 'TO-BE'}
        labels = st.get('labels')
        if labels is not None:
            if not isinstance(labels, list) or len(labels) != 2:
                got = f'a list of {len(labels)}' if isinstance(labels, list) else kind_of(labels)
                ck.err(join(path, 'labels'), f'expected [a, b], two texts, or null; got {got}')
            else:
                lab = {k: ck.text_v(v, join(join(path, 'labels'), i)) or lab[k] for i, (k, v) in enumerate(zip('ab', labels))}
        if sid is None:
            self.stage_no += 1
            stid = f'stage-{self.stage_no}'
        else:
            stid = f'{sid}-stage' if k == 1 else f'{sid}-stage-{k}'
        a, b = st.get('a'), st.get('b')
        solo = a is None or b is None
        same = ck.bool_(st, 'same', path)
        if a is None and b is None:
            ck.err(path, 'a and b are both null; a stage needs at least one capture')
        if same and solo:
            ck.err(join(path, 'same'), 'only on a stage with both captures')
        missing = ck.text(st, 'missing', path, null=True)
        if solo and not missing:
            ck.err(join(path, 'missing'), 'a stage with one side null needs the reason in missing')
        if not solo and missing:
            ck.err(join(path, 'missing'), 'only for a stage with one side null')
        wide = ck.bool_(st, 'wide', path)
        cls = 'stage' + (' wide' if wide else '') + (' solo' if solo else '') + (' same' if same else '')
        out = [f'<div class="{cls}" id="{stid}" data-mode="2up">', '  <div class="stage-bar">',
               f'    <h4>{L["stage_h"]} <small>{md(ck.text(st, "title", path))}</small></h4>']
        if not solo:
            m = L['modes']
            out += ['    <div class="tools nojs-hide">',
                    f'      <span class="seg" role="group" aria-label="{L["cmp_aria"]}"><button type="button" data-mode="2up" aria-pressed="true">{m[0]}</button>'
                    f'<button type="button" data-mode="swipe" aria-pressed="false">{m[1]}</button>'
                    f'<button type="button" data-mode="onion" aria-pressed="false">{m[2]}</button></span>']
            if not same:
                out.append(f'      <button class="btn" type="button" data-marks aria-pressed="true">{L["marks"]}</button>')
            out.append('    </div>')
        out.append('  </div>')
        if solo:
            out.append(f'  <p class="missing">{L["missing_side"](esc(lab["a"] if a is None else lab["b"]))}{md(missing)}</p>')
        out += ['  <div class="stage-grid">', '    <div class="viewer">', '      <div class="shots" data-mode="2up">']
        nums = {'a': set(), 'b': set()}
        sizes = []
        for side in ('a', 'b'):
            f = st.get(side)
            if f is None:
                continue
            p = join(path, side)
            ck.obj(f, p, ['src', 'w', 'h', 'alt'], ['marks'])
            if not isinstance(f, dict):
                continue
            src = ck.text(f, 'src', p)
            self.file_ok(src, join(p, 'src'), 'capture')
            w, h = ck.int_(f, 'w', p, lo=1), ck.int_(f, 'h', p, lo=1)
            sizes.append((w, h))
            lt = lab[side]
            marks = []
            mlist = ck.lst(f, 'marks', p)
            if same and mlist:
                ck.err(join(p, 'marks'), 'a stage with same: true has no boxes')
            for i, mk in enumerate(mlist):
                mp = join(join(p, 'marks'), i)
                ck.obj(mk, mp, ['x', 'y', 'w', 'h', 'n'], ['out', 'left'])
                if not isinstance(mk, dict):
                    continue
                n = ck.int_(mk, 'n', mp, lo=1, hi=99)
                if n in nums[side]:
                    ck.err(join(mp, 'n'), f'number {n} is used twice on this side')
                nums[side].add(n)
                o = ck.enum(mk, 'out', mp, ['down', 'up'], null=True)
                ncls = f'n {side}' + {None: '', 'down': ' out', 'up': ' out up'}[o] + (' l' if ck.bool_(mk, 'left', mp) else '')
                box = ';'.join(f'{css}:{fmt(ck.num(mk, key, mp))}%' for css, key in (('left', 'x'), ('top', 'y'), ('width', 'w'), ('height', 'h')))
                marks.append(f'          <span class="mark" style="{box}"><span class="{ncls}" aria-hidden="true">{n}</span></span>')
            img = (f'<img src="{esc(src, True)}" width="{w}" height="{h}" alt="{esc(lt + ". " + ck.text(f, "alt", p), True)}">')
            body = '\n'.join([img] + marks)
            out.append(f'        <figure class="frame {side}"><figcaption><i class="lt {side}">{esc(lt)}</i></figcaption>')
            out.append(f'          <div class="bezel"><div class="shot">{body}</div></div></figure>')
        if len(sizes) == 2 and sizes[0] != sizes[1]:
            ck.err(path, f'the two captures differ in size: {sizes[0][0]}×{sizes[0][1]} and {sizes[1][0]}×{sizes[1][1]}; crop them to one size')
        boxed = nums['a'] | nums['b']
        if not same and not solo and not boxed:
            ck.err(path, 'a two-sided stage needs at least one box (a one-side change is boxed on that side only); '
                         'for two identical captures set same: true')
        if not solo:
            out.append('        <span class="cut" aria-hidden="true"></span>')
        out.append('      </div>')
        if not solo:
            out.append(f'      <label class="slide"><span>{esc(lab["a"])}</span><input type="range" min="0" max="100" value="50" '
                       f'aria-label="{esc(L["slide_aria"](lab["a"], lab["b"]), True)}"><span>{esc(lab["b"])}</span></label>')
        offs = ck.text(st, 'offs', path, null=True)
        if offs:
            out.append(f'      <p class="capnote offs">{md(offs)}</p>')
        out += [f'      <p class="capnote">{md(ck.text(st, "capnote", path))}</p>', '    </div>', '    <div class="notes">']
        note = ck.text(st, 'note', path, null=True)
        if same:
            if st.get('callouts'):
                ck.err(join(path, 'callouts'), 'a stage with same: true has no callouts')
            out.append(f'      <p class="note">{L["same_stage"]}{" " + md(note) if note else ""}</p>')
            out += ['    </div>', '  </div>', '</div>']
            return out
        out += [f'      <h5>{L["changed_h"]}</h5>', '      <ol class="callouts">']
        called = []
        for i, c in enumerate(ck.lst(st, 'callouts', path, lo=1)):
            cp = join(join(path, 'callouts'), i)
            ck.obj(c, cp, ['n', 'side'], ['a', 'b'])
            if not isinstance(c, dict):
                continue
            n = ck.int_(c, 'n', cp, lo=1, hi=99)
            called.append(n)
            sd = ck.enum(c, 'side', cp, ['both', 'a', 'b'])
            need = {'both': ('a', 'b'), 'a': ('a',), 'b': ('b',)}.get(sd, ())
            for k2 in ('a', 'b'):
                if k2 in need and c.get(k2) is None:
                    ck.err(join(cp, k2), 'missing')
                elif k2 not in need and c.get(k2) is not None:
                    ck.err(join(cp, k2), f'expected null or left out with side {sd}')
                if k2 in need and st.get(k2) is None:
                    ck.err(join(cp, 'side'), f'callout {n} names side {k2}, but this stage has no {k2} capture')
                elif k2 in need and n not in nums[k2]:
                    ck.err(join(cp, 'side'), f'callout {n} names side {k2}, but the {k2} capture has no box {n}')
            # Its class tells the side of the paths in it. With `labels` both captures are the new version
            spans = [f'          <span class="{"b" if labels else k2}"><i class="lt {k2}">{esc(lab[k2])}</i>{md(ck.text(c, k2, cp))}</span>' for k2 in need]
            nside = 'a' if sd == 'a' else 'b'
            out += [f'        <li><span class="n {nside}" aria-hidden="true">{n}</span><div class="sides{"" if sd == "both" else " one"}">',
                    *spans, '        </div></li>']
        if sorted(called) != list(range(1, len(called) + 1)):
            ck.err(join(path, 'callouts'), f'callout numbers {called} are not 1..{len(called)} in order')
        for n in sorted(boxed - set(called)):
            ck.err(path, f'box {n} has no callout')
        out.append('      </ol>')
        if note:
            out.append(f'      <p class="note">{md(note)}</p>')
        out += ['    </div>', '  </div>', '</div>']
        return out

    # -- the page

    def render(self):
        d, ck = self.doc, self.ck
        placeholders(d, '', ck)
        top_req = ['lang', 'title', 'lead', 'repos', 'prs', 'date', 'summary', 'user_changes', 'scope', 'asks',
                   'scenarios', 'base', 'chain', 'sections']
        ck.obj(d, '', top_req, ['key', 'unchanged', 'compat', 'unintended'])
        if not isinstance(d, dict):
            return None
        lang = ck.enum(d, 'lang', '', ['ko', 'en']) or 'ko'
        L = self.L = T[lang]

        # layers: unchanged list decides the pills
        unchanged = {}
        for i, u in enumerate(ck.lst(d, 'unchanged', '')):
            p = join('unchanged', i)
            ck.obj(u, p, ['layer', 'text'])
            if not isinstance(u, dict):
                continue
            ly = ck.enum(u, 'layer', p, LAYERS + ['compat'])
            if ly in unchanged:
                ck.err(join(p, 'layer'), f'{ly} is listed twice')
            if ly:
                unchanged[ly] = ck.text(u, 'text', p)
        changed = [ly for ly in LAYERS if ly not in unchanged]

        # compat decides the badge
        compat = d.get('compat')
        rows_html, by_place, worst, outside, loses, ends = [], [], 'no', False, False, []   # ends: what ends the breakage of each breaking row
        if compat is not None:
            ck.obj(compat, 'compat', ['lead', 'rows'], ['reach', 'partial'])
            if isinstance(compat, dict) and compat.get('reach') is None:
                ck.err('compat.reach', 'missing: what you searched the repo for, how many places came up, how many of them you read up to what starts '
                       'them, and which you did not (compatibility.md, "Callers in this repo")')
            if 'compat' in unchanged:
                ck.err('unchanged', 'lists compat while compat is set; one or the other')
            crow = ck.lst(compat, 'rows', 'compat', lo=1) if isinstance(compat, dict) else []
            for i, r in enumerate(crow):
                p = join('compat.rows', i)
                ck.obj(r, p, ['consumer', 'breaks', 'old', 'when', 'safe'], ['until', 'loses', 'counts_as'])
                if not isinstance(r, dict):
                    continue
                br = ck.enum(r, 'breaks', p, ['yes', 'ord', 'upd', 'no', 'na', 'unverified'])
                until = r.get('until')
                if br == 'upd':
                    until = ck.enum(r, 'until', p, list(L['until']))
                elif until is not None and br is not None:
                    ck.err(join(p, 'until'), 'only on a row whose breaks is upd; use null')
                if r.get('loses') is not None and ck.bool_(r, 'loses', p):
                    if br is not None and br != 'upd':
                        ck.err(join(p, 'loses'), 'only on a row whose breaks is upd: no other badge says the breakage ends by itself')
                    loses = True
                cas = r.get('counts_as')
                if cas is not None:
                    if br is None:
                        pass
                    elif br != 'unverified':
                        ck.err(join(p, 'counts_as'), 'only on a row whose breaks is unverified')
                    elif cas != 'yes':
                        ck.err(join(p, 'counts_as'), f'expected "yes" or null, got {json.dumps(cas, ensure_ascii=False)}')
                eff = 'yes' if (br == 'unverified' and cas == 'yes') else br
                if eff in RANK and RANK[eff] > RANK[worst]:
                    worst = eff
                    outside = br == 'unverified'
                elif eff == 'yes' and worst == 'yes' and br != 'unverified':
                    outside = False
                if br in ('yes', 'ord', 'upd'):
                    ends.append(((until or 'reload') if br == 'upd' else None, bool(r.get('loses'))))
                if br == 'upd':
                    yn, cls = L['until'].get(until or 'reload'), 'yes'
                elif br:
                    yn, cls = L['yn'][br], 'yes' if br in ('yes', 'ord') else 'no'
                else:
                    yn, cls = '', 'no'
                h, old = L['compat_head'], ck.text(r, 'old', p) or ''
                when, safe = ck.text(r, 'when', p), ck.text(r, 'safe', p)
                n = alone(when) or alone(safe)
                if n and re.search(r'`[^`\s]+\.\w+:\d', old):
                    self.notes.append(f'{p} names `{n}` without its file. The evidence is the last column, so the reader meets the number first: write the path out')
                if BY_PLACE.search(f'{r.get("consumer")} {old} {when} {safe}'):
                    by_place.append(i)
                rows_html.append((BREAK_ORDER.get(br, 9),
                                  f'      <tr><th scope="row">{md(ck.text(r, "consumer", p))}</th><td><span class="yn {cls}{" unv" if br == "unverified" else ""}">{yn}</span></td>'
                                  f'<td data-h="{L["when_no"] if br in ("no", "na") and not NEVER.match(when or "") else h[2]}">{md(when)}</td><td data-h="{h[3]}">{md(safe)}</td>'
                                  f'<td class="evd" data-h="{h[4]}">{md(old)}</td></tr>', i))
        # What breaks comes first, then what nobody checked, then what is safe; rows of one kind keep the order they were written in
        rows_sorted = sorted(rows_html, key=lambda x: x[0])
        if [x[2] for x in rows_sorted] != [x[2] for x in rows_html]:
            # 「호환성 표의 첫 줄에 있다」 elsewhere on the page points at a row too
            told = ([join('compat.rows', i) for i in by_place] + [p for p, s in texts({k: v for k, v in compat.items() if k != 'rows'}, 'compat') if BY_PLACE.search(s)]
                    + [p for p, s in texts({k: v for k, v in d.items() if k != 'compat'}) if re.search(r'호환성|\bcompatibility\b', s, re.I) and BY_PLACE.search(s)])
            if told:
                self.notes.append(f'{told[0]} seems to point at a compatibility row by its place (「첫 행」, "the row above"), so the rows stay in the order '
                                  'you wrote them; name the caller instead, and the rows that break come first')
                rows_sorted = rows_html
        rows_html = [x[1] for x in rows_sorted]
        badge = worst
        if badge == 'no' and any(isinstance(r, dict) and r.get('breaks') == 'unverified' for r in (compat or {}).get('rows', []) if isinstance(compat, dict)):
            ck.err('compat.rows', 'a row says unverified while every other row leaves the badge no: make it no with evidence that nothing it '
                   'could use changed, or give it "counts_as": "yes" (compatibility.md, "Consumers you could not look at"); for a server this '
                   'change calls, write "ord" with 「추정:」 in the condition cell (the same file, "The table and the badge")')
        if compat is None:
            if 'compat' not in unchanged:
                ck.err('compat', 'is null, so unchanged needs a compat line (or give the compatibility rows)')
            if 'api' in changed or 'data' in changed:
                ck.err('compat', 'is null while the data or api layer changed: every caller of what changed gets a row, and so does the old server '
                       'during the deploy, a 「no」 row included (compatibility.md)')
        upd_until = None
        if badge == 'upd':
            by = [u for u, _ in ends]
            own = [u for u in ('expire', 'reload', 'restart', 'update') if u in by]   # an expiry has a limit, the others wait for a person
            # Both kinds: a reload during the deploy does not help, and a page left open is still broken when the deploy has ended
            upd_until = L['until_after' if own and 'deploy_end' in by else 'until'][own[-1] if own else 'deploy_end']

        # summary
        sm = ck.obj(d.get('summary'), 'summary', ['merge', 'verdict', 'rollback'], ['phase', 'downtime', 'premise', 'warn', 'warn_label', 'data_warn', 'ship', 'order'])
        phase = ck.enum(sm, 'phase', 'summary', list(L['phase']), null=True)
        shape_changed = any(ly in changed for ly in ('data', 'api'))
        if shape_changed and phase is None and sm.get('phase') is None:
            ck.err('summary.phase', 'required: the data or api layer changed (expand, migrate, contract, or swap)')
        if not shape_changed and phase is not None:
            ck.err('summary.phase', 'expected null: neither the data nor the api layer changed')
        downtime = ck.bool_(sm, 'downtime', 'summary')
        if downtime and badge not in ('ord', 'yes'):
            ck.err('summary.downtime', f'only with a badge of ord or yes; the compatibility rows make the badge {badge}')
        warn = ck.text(sm, 'warn', 'summary', null=True)
        if badge != 'no' and not warn:
            ck.err('summary.warn', f'required: the compatibility rows make the badge {badge}')
        if badge == 'no' and warn:
            ck.err('summary.warn', 'expected null: the compatibility rows make the badge no (호환)')
        data_warn = ck.text(sm, 'data_warn', 'summary', null=True)
        pr_in = sm.get('premise')
        premise = premise_none = premise_test = None
        if isinstance(pr_in, dict) and 'none' in pr_in:
            premise_none = ck.text(ck.obj(pr_in, 'summary.premise', ['none']), 'none', 'summary.premise')
        elif isinstance(pr_in, dict):
            po = ck.obj(pr_in, 'summary.premise', ['text', 'test'])
            premise, premise_test = ck.text(po, 'text', 'summary.premise'), ck.text(po, 'test', 'summary.premise')
        elif pr_in is not None:
            ck.err('summary.premise', 'expected {"text": …, "test": …}, {"none": …}, or null; test says how to find out which way the premise comes out')
        rb = ck.obj(sm.get('rollback'), 'summary.rollback', ['kind', 'text'], ['last', 'later'])
        rbk_in = ck.enum(rb, 'kind', 'summary.rollback', ['ok', 'no', 'unverified'])
        rbk = rbk_in or 'ok'
        ship = ck.text(sm, 'ship', 'summary', null=True)
        order = sm.get('order')
        if (ship is None) == (order is None):
            ck.err('summary', 'exactly one of ship and order is set')

        loses = loses and badge == 'upd'  # under ord and yes the badge does not promise that anything comes back
        badge_txt = L['loses'] if loses else L['broken'](upd_until) if badge == 'upd' else L['badge'][badge]
        # A heading for a screen reader: moving by headings would otherwise skip the verdict and land on the user-change table
        card1 = [f'      <span class="brk {badge}"{" data-loses" if loses else ""} role="heading" aria-level="2">{esc(badge_txt)}</span>']
        if downtime:
            card1.append(f'      <span class="downtime">{L["downtime"]}</span>')
        if phase:
            card1.append(f'      <span class="phase {phase}">{L["phase"][phase]}</span>')
        card1.append(f'      <p class="verdict">{md(ck.text(sm, "verdict", "summary"))}</p>')
        if premise:
            card1 += [f'      <div class="warn premise" id="premise"><b role="heading" aria-level="3">{L["premise"]}</b><span>{md(premise)}</span>',
                      f'        <span class="more">{L["premise_test"]}{md(premise_test)}</span></div>']
        wlab = None
        if sm.get('warn_label') == 'order':
            ck.err('summary.warn_label', '"order" is gone: the label of ord is 배포 순서 by itself, and no order prevents a yes. Use null, "stored", or "flag"')
        else:
            wlab = ck.enum(sm, 'warn_label', 'summary', ['stored', 'flag'], null=True)
        if wlab is not None and badge != 'yes':
            ck.err('summary.warn_label', f'only with the badge yes; the compatibility rows make the badge {badge}, whose label is derived')
        if warn and badge != 'no':
            # 배포 순서 only for ord: with yes no order helps, and that label would tell the reader one does
            wl = {'upd': L['warn_loses'] if loses else upd_until, 'ord': L['warn_order'], 'yes': L['warn_outside'] if outside else L['warn_yes']}[badge]
            if wlab and badge == 'yes':
                wl = L[f'warn_{wlab}']
            places = ''
            # The warning tells one breakage; a reader who stops here has to know there are more
            brs = [r.get('breaks') for r in (compat.get('rows') if isinstance(compat, dict) else None) or [] if isinstance(r, dict)]
            nb, nu = sum(b in ('yes', 'ord', 'upd') for b in brs), brs.count('unverified')
            if nb + nu > 1:
                # When every breakage ends the same way and nothing is lost, the line says so: a bare count reads as lasting damage
                alike = {None if lost else u for u, lost in ends}
                end = L['ends'].get(alike.pop()) if len(alike) == 1 else None
                places = f'\n        <span class="more places"><a href="#compat">{L["places"](nb, nu, end)}</a></span>'
                said = (sm.get('merge') or {}).get('text') if isinstance(sm.get('merge'), dict) else ''
                if nb > 1 and re.search(r'(?:것|곳|하나)만(?![가-힣])|\b(?:one|only) (?:thing|break\w*)\b', str(said)):
                    self.notes.append(f'summary.merge.text says 「만」 or "only", and the compatibility table has {nb} rows that break: name each of them, or say how many')
            card1.append(f'      <div class="warn"><b role="heading" aria-level="3">{wl}</b><span>{md(warn)}</span>{places}</div>')
        if data_warn:
            card1.append(f'      <div class="warn"><b role="heading" aria-level="3">{L["existing"]}</b><span>{md(data_warn)}</span></div>')
        last = ck.text(rb, 'last', 'summary.rollback', null=True)
        if rbk_in == 'no' and not last:
            ck.err('summary.rollback.last', 'required with kind no: the last moment at which redeploying the previous version is still enough, as a phrase')
        as_is = isinstance(sm.get('merge'), dict) and sm['merge'].get('kind') == 'no'   # the page is about a commit that must not ship
        later = rb.get('later')
        orows_in = order.get('rows') if isinstance(order, dict) else None
        orows_in = [r for r in orows_in if isinstance(r, dict)] if isinstance(orows_in, list) else []
        steps = [r.get('step') for r in orows_in]
        gone = [m[1] for m in step_refs(last, steps) if m[1] and int(m[1]) not in steps]
        if gone:
            ck.err('summary.rollback.last', f'names step {gone[0]}, ' + ('which summary.order does not have' if steps else 'and there is no summary.order'))
        if rbk_in == 'no' and last and any(steps) and not as_is and not step_refs(last, steps):
            ck.err('summary.rollback.last', f'「{last}」 names no step of summary.order: say at which step it passes (「순서 4 에서 …」, "before step 4"), so that the '
                   'order table can mark the place to stop')
        if rbk_in == 'ok' and isinstance(later, dict):
            if last:
                ck.err('summary.rollback.last', 'leave it out: with kind ok and a later block the last moment is that step, and the script writes it')
            last = L['last_step'](later.get('step'))   # with a later block the last moment is that step, already on the page
        # A later step is one of the order, which starts from the edited code; any other last moment is about the commit as it is, like the badge
        by = L['last_no' if as_is and isinstance(later, dict) else 'last']
        # The deadline is the answer; what fails after it is the reason, and the reason can be four lines of paths long
        why = md(ck.text(rb, "text", "summary.rollback"))
        card1.append(f'      <div class="warn back{" ok" if rbk == "ok" else ""}" id="back"><b role="heading" aria-level="3">{L["back"][rbk]}</b>'
                     + (f'<span class="by">{by}{md(last)}</span>\n        <span class="more">{why}</span>' if last else f'<span>{why}</span>') + '</div>')
        if later is not None:
            lp = 'summary.rollback.later'
            later = ck.obj(later, lp, ['step', 'kind', 'text'])
            lk = ck.enum(later, 'kind', lp, ['ok', 'no', 'unverified'])
            ls = ck.int_(later, 'step', lp, lo=1)
            numbered = [r for r in orows_in if type(r.get('step')) is int]
            # When no row names a TO-BE commit (a merge commit in its place), any commit is taken for this change
            shipped = [r['step'] for r in numbered if self.ours(r.get('commit'))] or [r['step'] for r in numbered if shas(r.get('commit'))]
            if ls in steps and shipped and ls <= min(shipped):
                ck.err(join(lp, 'step'), f'step {ls} is not after step {min(shipped)}, the first one that ships this change: summary.rollback.kind already says '
                       'what holds right after the deploy')
            if ls not in steps:
                ck.err(join(lp, 'step'), f'no row of summary.order has step {ls}; a step this change does not ship is not a later rollback')
            if lk is not None and lk == rbk_in:
                ck.err(join(lp, 'kind'), f'is {lk}, the same as summary.rollback.kind; use null when no later step changes the answer')
            lt = ck.text(later, 'text', lp)
            if lk is not None:
                card1.append(f'      <div class="warn back later{" ok" if lk == "ok" else ""}"><b role="heading" aria-level="3">{L["back_later"](ls, L["back"][lk])}</b><span>{md(lt)}</span></div>')
        if ship:
            card1.append(f'      <p class="ship"><b>{L["ship"]}</b>{md(ship)}</p>')

        # The step at which redeploying the previous version stops being enough, and what the page says about it. The sentence stands in the
        # rollback block already; right above the step it is read by the person who is about to take it
        at = stop_at(last, steps)
        if as_is and not later:
            if step_refs(last, steps):
                self.notes.append(f'summary.rollback.last: 「{last}」 names a step of summary.order, which starts from the edited code, while with the merge answer no this '
                                  'moment is about the commit as it is. Say the moment without a step number (「마이그레이션이 돌기 전」)')
        elif step_refs(last, steps) and not at:
            self.notes.append(f'summary.rollback.last: 「{last}」 does not say plainly before which step, so the order table does not mark the place to stop. '
                              'Name that one step only: 「순서 4 에서 … 전」, "before step 4"')
        marked = re.search(r'추정:|확인하지 못함|실물 없음|\b(?:Assumed|Estimated?):|[Nn]ot verified|[Nn]ot available', last or '')    # counted where it stands, not again here
        # With the answer no and no later step the moment belongs to the commit as it is: it has no place in an order that starts from the edited code
        edge = {at: L['last'].rstrip(': ') if marked else f'{L["last"]}{md(last)}'} if at and (later or not as_is) else {}
        merge = self.merge(sm, badge, premise, ship, order)

        uc_in = d.get('user_changes')
        uc_none = isinstance(uc_in, dict) and 'none' in uc_in
        uc = ck.obj(uc_in, 'user_changes', ['none'] if uc_none else ['rows', 'note'])
        uc_rows = []
        if not uc_none and isinstance(uc.get('rows'), list) and not uc['rows']:
            ck.err('user_changes.rows', 'is empty; with nothing a user does differently write {"none": "<evidence>"} instead')
        for i, r in enumerate([] if uc_none else ck.lst(uc, 'rows', 'user_changes', hi=6)):
            p = join('user_changes.rows', i)
            if not isinstance(r, list) or len(r) != 3:
                ck.err(p, 'expected [action, now, after]')
                continue
            uc_rows.append('          <tr>' + ''.join(f'<td>{md(ck.text_v(x, join(p, j)))}</td>' if j else f'<th scope="row">{md(ck.text_v(x, join(p, j)))}</th>'
                                                  for j, x in enumerate(r)) + '</tr>')
        uc_head = ''.join(f'<th>{x}</th>' for x in L['uc_head_no' if as_is else 'uc_head'])
        shown = {plain(r[0]) for r in (uc.get('rows') if not uc_none else None) or [] if isinstance(r, list) and r}
        more = sum(isinstance(r, list) and bool(r) and plain(r[0]) not in shown for s in d.get('sections') or [] if isinstance(s, dict) and s.get('layer') == 'user'
                   for b in s.get('blocks') or [] if isinstance(b, dict) and b.get('type') == 'table' and b.get('head') == 'user_action' for r in b.get('rows') or [])
        if uc_none:
            uc_card = [f'      <p class="src">{L["none"]}{md(ck.text(uc, "none", "user_changes"))}{L["uc_link"]}</p>']
        else:
            uc_card = [*([f'      <p class="which">{L["uc_no"]}</p>'] if as_is else []),
                       '      <table class="ft uc">', f'        <thead><tr>{uc_head}</tr></thead>', '        <tbody>', *uc_rows, '        </tbody>',
                       '      </table>', f'      <p class="src">{md(ck.text(uc, "note", "user_changes"))}{L["uc_more"](more) if more else ""}{L["uc_link"]}</p>']

        order_html = []
        if order is not None:
            ck.obj(order, 'summary.order', ['rows'], ['note'])
            orows = []
            # No PR, and no step with a commit to name: the column would say 「없음」 down the page. One that was not verified stays: it is a mark
            bare = not d.get('prs') and all(str(r.get('commit')).strip() in ('없음', '커밋 전', 'None', 'Uncommitted') for r in (order.get('rows') if isinstance(order, dict) else None) or [] if isinstance(r, dict))
            ohead = [L['order_head'][0], L['order_do'], L['order_head'][3]] if bare else L['order_head']
            for i, r in enumerate(ck.lst(order, 'rows', 'summary.order', lo=2) if isinstance(order, dict) else []):
                p = join('summary.order.rows', i)
                ck.obj(r, p, ['step', 'pr', 'commit', 'after'])
                if not isinstance(r, dict):
                    continue
                cell = ck.text(r, 'commit', p)
                if cell and not (shas(cell) or NO_COMMIT.match(cell) or UNWRITTEN.search(cell) or UNKNOWN.match(cell)):
                    ck.err(join(p, 'commit'), f'expected a sha, 「{L["no_commit"]}」, 「{L["unwritten"]}」, or 「{L["unknown"]}」, got 「{cell}」. A step that ships no '
                           f'commit of this change (a command, another team\'s deploy) has 「{L["no_commit"]}」')
                no = ck.int_(r, 'step', p, lo=1)
                first = not any(f' id="order-{no}"' in x for x in orows)    # steps that may go in either order share a number
                if first and no in edge:
                    orows.append(f'          <tr class="edge"><td colspan="{len(ohead)}">{edge[no]}</td></tr>')
                at_id = f' id="order-{no}"' if first else ''
                orows.append(f'          <tr{at_id}><th scope="row">{no}</th><td>{md(ck.text(r, "pr", p))}</td>'
                             f'{"" if bare else f"<td>{commit(cell)}</td>"}<td>{md(ck.text(r, "after", p))}</td></tr>')
            nums = [r['step'] for r in order.get('rows') or [] if isinstance(r, dict) and type(r.get('step')) is int] if isinstance(order, dict) else []
            if nums and (nums != sorted(nums) or len(set(nums)) != max(nums)):
                ck.err('summary.order.rows', f'steps numbered {", ".join(map(str, nums))}: number them 1, 2, 3 from top to bottom, in the order they happen')
            lines = order.get('note') if isinstance(order, dict) and isinstance(order.get('note'), list) else None    # a list gives each line a row: a command to copy does not stand in the middle of a sentence
            note = ck.text(order, 'note', 'summary.order', null=True) if isinstance(order, dict) and lines is None else None
            lines = [md(ck.text_v(x, join('summary.order.note', i))) for i, x in enumerate(lines or [])]
            oh = ''.join(f'<th>{x}</th>' for x in ohead)
            order_html = ['    <div class="card order" id="order">', f'      <h4 aria-level="3">{L["order_h"]}{L["order_no"] if as_is else ""}</h4>', '      <table class="ft">',
                          f'        <thead><tr>{oh}</tr></thead>', '        <tbody>', *orows, '        </tbody>', '      </table>']
            if note:
                order_html.append(f'      <p class="note">{md(note)}</p>')
            if lines:
                order_html.append('      <ul class="note plain">' + ''.join(f'<li>{x}</li>' for x in lines) + '</ul>')
            order_html.append('    </div>')

        # scope
        sc = ck.obj(d.get('scope'), 'scope', ['rerun', 'fixed'])
        rerun = ck.int_(sc, 'rerun', 'scope', null=True, lo=0)
        fixed = ck.int_(sc, 'fixed', 'scope', null=True, lo=0)
        if (rerun is None) != (fixed is None):
            ck.err('scope', 'rerun and fixed are both integers or both null')
        first = L['not_rerun'] if rerun is None else L['rerun'](rerun, fixed)
        rd = (d.get('asks') or {}).get('read') if isinstance(d.get('asks'), dict) else None
        ran = ''
        if isinstance(rd, dict) and isinstance(rd.get('tests'), str):
            # In lower case the mark would be printed without being counted
            rd['tests'] = re.sub(r'(?i)(Run result: *)not verified', r'\1Not verified', rd['tests'])
            m = re.search(L['ran_re'], rd['tests'])
            if m:
                said, bold = m[1], re.compile(r'(`[^`]*`)|\*\*')     # ** inside code is part of a test's name
                if sum(not c[1] for c in bold.finditer(said)) % 2:      # a bold that began before the captured part
                    said = bold.sub(lambda c: c[1] or '', said).strip().rstrip('.')
                # 「12개 통과, 3개 실패, 통합 테스트는 확인하지 못함」 is a result: what failed must not turn into 「no result」
                unrun = bool(UNKNOWN.match(said)) and not re.search(r'통과|실패|pass|fail', said, re.I)
                ran = f'{L["ran"]}{L["ran_none"] if unrun else md(said)}. '
                self.checked(merge, unrun, md(said), changed, compat)
            else:
                ck.err('asks.read.tests', f'say whether you ran them, in these words: 「{L["ran_say"]}」. The scope line repeats it')
        scope = f'  <p class="scope" id="scope"><b>{L["scope_b"]}</b>{ran}{first} {L["counts"]()}'
        scope += f' <span class="rests">{L["premise_none"]}{md(premise_none)}</span></p>' if premise_none else '</p>'

        decide, asks = self.asks(d.get('asks'))
        scen = self.scenarios(d.get('scenarios'))
        base = self.base_table(d.get('base'))
        chain = self.chain(d.get('chain'))

        # screen pill against the scenarios' screen cells
        screen_moved = getattr(self, 'screen_moved', False)

        # sections
        sec_html, seen = [], set()
        for i, s in enumerate(ck.lst(d, 'sections', '')):
            p = join('sections', i)
            ck.obj(s, p, ['layer', 'lead', 'blocks'])
            if not isinstance(s, dict):
                continue
            ly = ck.enum(s, 'layer', p, LAYERS)
            if ly in seen:
                ck.err(join(p, 'layer'), f'{ly} has two sections')
            if ly in unchanged:
                ck.err(join(p, 'layer'), f'{ly} is listed in unchanged; an unchanged layer has no section')
            seen.add(ly)
            sec_html += ['', f'  <h2 id="{ly}">{L["layer"].get(ly, "")}{L["in_detail"] if ly == "user" and uc_card else ""}</h2>', f'  <p class="lead">{md(ck.text(s, "lead", p))}</p>']
            sec_html += ['  ' + x for x in self.blocks(s.get('blocks'), join(p, 'blocks'))]
        if screen_moved and 'screen' in unchanged:
            ck.err('unchanged', 'lists screen, but a scenario\'s 화면 cell (cell 4) changed')
        if 'screen' in changed and not screen_moved and 'screen' not in seen:
            ck.err('unchanged', 'screen is not listed, but no scenario changes its 화면 cell and there is no screen section')

        comp_html = []
        if compat is not None and isinstance(compat, dict):
            ch = ''.join(f'<th>{x}</th>' for x in L['compat_head'])
            comp_html = ['', f'  <h2 id="compat">{L["layer"]["compat"]}</h2>', f'  <p class="lead">{md(ck.text(compat, "lead", "compat"))}</p>',
                         *([f'  <details><summary>{L["compat_fold"]} {L["rows"](len(rows_html))}</summary>'] if badge == 'no' and len(rows_html) > 4 else []),
                         '  <table class="ft compat">', f'    <thead><tr>{ch}</tr></thead>', '    <tbody>', *rows_html, '    </tbody>', '  </table>',
                         *(['  </details>'] if badge == 'no' and len(rows_html) > 4 else [])]
            # How far the search went. A 「no」 reads as if everything had been looked at, so the page says how many places were, and which were not
            if compat.get('reach') is not None:
                rc = ck.obj(compat['reach'], 'compat.reach', ['what', 'found', 'followed'], ['left'])
                what, left = ck.text(rc, 'what', 'compat.reach'), ck.text(rc, 'left', 'compat.reach', null=True)
                found, followed = ck.int_(rc, 'found', 'compat.reach', lo=0), ck.int_(rc, 'followed', 'compat.reach', lo=0)
                if any(type(rc.get(k)) is not int or rc[k] < 0 for k in ('found', 'followed')):
                    pass    # already reported; what follows from a wrong count would only mislead
                elif followed > found:
                    ck.err('compat.reach.followed', f'{followed} places followed, but only {found} found')
                elif followed < found and left is None:
                    ck.err('compat.reach.left', f'required: {found - followed} of the {found} places were not followed. Name them by what they do for a person')
                elif followed == found and left is not None:
                    ck.err('compat.reach.left', 'expected null: every place found was followed. A place you did not read lowers followed')
                comp_html.append(f'  <p class="reach"><b>{L["reach_h"]}</b>{md((what or "").rstrip(". :"))}: {L["reach"](found, followed, md((left or "").rstrip(". ")))}</p>')
            partial = ck.text(compat, 'partial', 'compat', null=True)
            if partial:
                comp_html.append(f'  <p class="note">{L["partial"]}{md(partial)}</p>')
        # Who breaks decides the merge, so with a badge other than no the table comes before the scenarios; with no it is evidence, after them
        if badge == 'no':
            sec_html, comp_html = sec_html + comp_html, []
        if unchanged:
            sec_html += ['', f'  <h2>{L["unchanged_h"]}</h2>']
            for ly in LAYERS + ['compat']:
                if ly in unchanged:
                    t = unchanged[ly] or ''
                    body = md(t) if ly == 'screen' and re.match(r'(현재 데이터로는 변경 없음|No change with the current data)', t) else f'{L["no_change"]} {md(t)}'
                    sec_html.append(f'  <p class="note">{L["layer"][ly]}: {body}</p>')
        un = ck.lst(d, 'unintended', '')
        if un:
            sec_html += ['', f'  <h2>{L["unintended_h"]}</h2>']
            sec_html += [f'  <p>{md(ck.text_v(x, join("unintended", i)))}</p>' for i, x in enumerate(un)]

        # header
        key = ck.text(d, 'key', '', null=True)
        lead = md(ck.text(d, 'lead', ''))
        repos = ck.lst(d, 'repos', '', lo=1)
        date = ck.text(d, 'date', '')
        if date and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
            ck.err('date', f'expected YYYY-MM-DD, got {date}')
        moved = screen_at(d)
        to = {ly: f'#{ly}' for ly in seen} | {'user': '#uc'} | ({'screen': moved} if 'screen' not in seen and moved else {})
        pills = ''.join(f'<li class="off" data-same="{L["pill_same"]}">{L["layer"][ly]}</li>' if ly in unchanged else
                        f'<li class="on">' + (f'<a href="{to[ly]}">{L["layer"][ly]}</a>' if ly in to else L['layer'][ly]) + '</li>' for ly in sorted(LAYERS, key=lambda x: x in unchanged))
        # each repo's TO-BE commit, taken from the base table, so a reader can compare it with the PR's head at a glance
        heads = {}
        b = d.get('base')
        for r in (b.get('rows') if isinstance(b, dict) and isinstance(b.get('rows'), list) else []):
            if isinstance(r, list) and len(r) == 4 and r[0] == 'tobe' and isinstance(r[1], str) and isinstance(r[2], str):
                heads.setdefault(r[1], r[2])

        def repo_tag(r, i):
            name = ck.text_v(r, join('repos', i)) or ''
            h = heads.get(name)
            web, at = web_base(d)
            to = f'{web}/compare/{at["asis"]}...{at["tobe"]}" target="_blank" rel="noopener noreferrer' if web and len(at) == 2 else '#base'
            head = f' <a class="head" href="{to}">TO-BE {commit(h)}</a>' if h else ''
            return f'    <span class="tag">{esc(name)}</span>{head}'
        out = ['<main>', f'  <h1>{md(ck.text(d, "title", ""))}</h1>',
               f'  <p class="lead">{esc(key) + " " if key else ""}{lead}</p>', '  <div class="meta">',
               *[repo_tag(r, i) for i, r in enumerate(repos)],
               f'    <span>{L["prs"](ck.int_(d, "prs", "", lo=0))}</span>', f'    <span>{esc(date or "")}</span>', '  </div>',
               f'  <ul class="layers" data-cap="{L["pill_cap"]}">', f'    {pills}', '  </ul>', '',
               f'  <section class="sum" aria-label="{L["sum_aria"]}">', *merge, '    <div class="card">', *card1, '    </div>',
               '    <div class="col">', *order_html, '    <div class="card" id="uc">', f'      <h4 aria-level="3">{L["uc_h"]}</h4>', *uc_card, '    </div>', '    </div>', *decide,
               '  </section>', '', scope, '', *asks, '  <!--toc-->', *comp_html, '', *scen, '', *chain, *sec_html, *base, '</main>']
        page = self.toc('\n'.join(out) + '\n')
        for path, i in self.h3_ids:    # `s1-p4`, `h3`: numbered as the page is built, so only the finished page knows
            if re.search(rf'<(?!h3\b)[a-z][a-z0-9]*\b[^>]* id="{re.escape(i)}"', page):
                ck.err(path, f'{i} is an id the page gives itself, and its links would go to the wrong one: choose another')
        return page

    def toc(self, page):
        """The sections as links, for a viewer that runs no scripts (a pull request tab, a mail preview). The page script puts its own in its place."""
        parts = re.split(r'<h2(?: id="([^"]+)")?>', page)
        ids = [x or f'h{n}' for n, x in enumerate(parts[1::2], 1)]    # the same names the page script gives
        page = parts[0] + ''.join(f'<h2 id="{x}">{rest}' for x, rest in zip(ids, parts[2::2]))
        name, order, back = self.L['toc']
        pins = ''.join(f'<a href="#{x}">{t}</a>' for x, t in (('order', order), ('back', back)) if f' id="{x}"' in page)
        pins = f'<span class="pins">{pins}</span>' if pins else ''
        links = ''.join(f'<a href="#{x}">{t}</a>' for x, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', page))
        nav = f'  <nav class="toc plain" aria-label="{name}">{pins}{links}</nav>' if len(ids) > 2 else ''
        return page.replace('  <!--toc-->', nav, 1)

    def checked(self, merge, unrun, said, changed, compat):
        """Second line of the merge block: whether tests were run, places found and not read, no capture of a changed screen. Only
        from fields the document already has, so the writer adds nothing; only gaps, so the line never makes a page look more checked."""
        L, d = self.L, self.doc
        if not merge:
            return
        say = [L['ck_not_ran'] if unrun else L['ck_no_test'] if re.fullmatch(L['no_test'], said) else L['ck_ran'] + said]
        rc = compat.get('reach') if isinstance(compat, dict) else None
        n, m = (rc.get('found'), rc.get('followed')) if isinstance(rc, dict) else (None, None)
        if type(n) is int and type(m) is int and 0 <= m < n:
            say.append(L['ck_reach'](n, m))
        items = (d.get('scenarios') or {}).get('items') if isinstance(d.get('scenarios'), dict) else None
        shots = any(isinstance(i, dict) and i.get('stages') for i in items or []) or any(
            isinstance(b, dict) and b.get('type') == 'stage' for s in d.get('sections') or [] if isinstance(s, dict) for b in s.get('blocks') or [])
        if 'screen' in changed and not shots:
            say.append(L['ck_no_shot'])
        # Links under the names of the places they go to: the order, what waits for a decision, how much was checked
        sm, ask = d.get('summary'), (d.get('asks') or {}).get('decide') if isinstance(d.get('asks'), dict) else None
        steps = len((sm.get('order') or {}).get('rows') or []) if isinstance(sm, dict) and isinstance(sm.get('order'), dict) else 0
        wait = len(ask.get('items') or []) if isinstance(ask, dict) else 0
        go = [f'<a href="#{i}">{t}</a>' for i, t in (('order', steps and f'{L["order_h"]} {L["ck_steps"](steps)}'),
                                                     ('ask-decide', wait and f'{L["decide_h"]} {L["ck_items"](wait)}'), ('scope', L['ck_scope'])) if t]
        end = '</div>'
        merge[0] = merge[0][:-len(end)] + f'<span class="checked"><span>{". ".join(say)}.</span>{"".join(go)}</span>{end}'

    def tobe(self):
        """The commit cells of the TO-BE rows of the base table."""
        base = self.doc.get('base')
        rows = base.get('rows') if isinstance(base, dict) else None
        return [str(r[2]) for r in rows if isinstance(r, list) and len(r) == 4 and r[0] == 'tobe'] if isinstance(rows, list) else []

    def ours(self, cell):
        """Whether a commit cell of the order ships this change: a commit still to be written, or one that a TO-BE cell names. A bundle
        ships its PRs one by one, so there any commit may be one of them."""
        cell, prs, cells = str(cell or ''), self.doc.get('prs'), self.tobe()
        return bool(UNWRITTEN.search(cell) or shas(cell) and (type(prs) is not int or prs > 1 or not cells
                                                              or any(same_commit(x, h) for x in shas(cell) for c in cells for h in shas(c))))

    def merge(self, sm, badge, premise, ship, order):
        """The first line of the page: can this change be merged as it is. The kind is the writer's judgement; a kind that the rest
        of the page contradicts is refused."""
        ck, L, p = self.ck, self.L, 'summary.merge'
        if sm.get('merge') is None:
            ck.err(p, 'write {"kind": "go", "after", or "no", "text": "<one or two sentences>"} (SKILL.md step 6)')
            return []
        m = ck.obj(sm.get('merge'), p, ['kind', 'text'], ['act'])
        kind = ck.enum(m, 'kind', p, ['go', 'after', 'no'])
        act = ck.enum(m, 'act', p, ['merge', 'ship'], null=True) or ('merge' if self.doc.get('prs') else 'ship')
        text = md(ck.text(m, 'text', p))
        rows = order.get('rows') if isinstance(order, dict) else None
        rows = [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []
        # The commits of each TO-BE row of the base table; none for a working tree, whatever commit it stands on
        heads = [[] if WORK_TREE.search(c) else shas(c) for c in self.tobe()]
        known = [h for hs in heads for h in hs]
        if kind == 'go':
            if badge == 'yes' and sm.get('warn_label') != 'flag':
                ck.err(join(p, 'kind'), 'go with the badge yes: a call site stays broken whatever order this ships in. Use no when an edit to this '
                       'change avoids that, after when its owner has to accept or check it first')
            if sm.get('downtime') is True:
                ck.err(join(p, 'kind'), 'go while summary.downtime says the service has to stop; use after, and let the text say that the hour comes first')
            if premise:
                ck.err(join(p, 'kind'), 'go while summary.premise names something nobody checked that would change this answer; use after, and let the text name the test')
            steps = [r['step'] for r in rows if isinstance(r.get('step'), int)]
            lead = [str(r.get('commit')) for r in rows if steps and r.get('step') == min(steps)]
            if lead and not any(map(self.ours, lead)):
                ck.err(join(p, 'kind'), f'go while the first step of summary.order is not a commit of this change (「{", ".join(lead)}」); use after, and let the '
                       'text name that step. The row that ships this change has its TO-BE commit from the base table; a commit that belongs to this change is named in '
                       'a TO-BE cell there')
        # Against the order, only when every TO-BE is a commit: with a working tree among them, 커밋 전 is that tree and not an edit to come
        if heads and all(heads):
            shipped = [x for c in [r.get('commit') for r in rows] + [ship] for x in shas(c)]
            waits = [join(join('summary.order.rows', i), 'commit') for i, r in enumerate(rows) if UNWRITTEN.search(str(r.get('commit')))]
            # A sentence that names the TO-BE commit ships that one, whatever else it says about a time before a commit
            if ship and UNWRITTEN.search(ship) and not any(same_commit(x, h) for x in shas(ship) for h in known):
                waits.append('summary.ship')
            if kind in ('go', 'after') and waits:
                ck.err(join(p, 'kind'), f'{kind} while {", ".join(waits)} ships a commit that is still to be written (「{L["unwritten"]}」). When this change has to '
                       'be edited first, use no and let the text name the edit. A step that ships no commit of this change (another team\'s deploy) has '
                       f'「{L["no_commit"]}」, new code that is not part of this change stays out of the table, and a ship that sends this change out names its TO-BE commit')
            if kind == 'no' and all(any(same_commit(x, h) for x in shipped for h in hs) for hs in heads):
                ck.err(join(p, 'kind'), f'no while the rollout order still ships {", ".join(hs[0] for hs in heads)}; the row of the edited commit has '
                       f'「{L["unwritten"]}」 as its commit, and ship names no sha')
        return [f'    <div class="merge {kind or "after"}"><b role="heading" aria-level="2">{L["merge"][act][kind or "after"]}</b><span>{text}</span></div>']

    def asks(self, a):
        ck, L = self.ck, self.L
        a = ck.obj(a, 'asks', ['decide', 'read', 'check'])
        out = [f'  <section class="asks" aria-label="{L["asks_aria"]}">']

        def none_card(c, p):
            ck.obj(c, p, ['none'])
            return [f'      <ul><li>{L["none"]}{md(ck.text(c, "none", p))}</li></ul>']

        # decide
        c, p = a.get('decide'), 'asks.decide'
        body = []
        if isinstance(c, dict) and 'none' in c:
            body = none_card(c, p)
        else:
            ck.obj(c, p, ['items'])
            items = ck.lst(c, 'items', p, lo=1, hi=6) if isinstance(c, dict) else []
            vals = []
            for i, it in enumerate(items):
                ip = join(join(p, 'items'), i)
                ck.obj(it, ip, ['text'], ['ev'])
                if isinstance(it, dict):
                    vals.append((md(ck.text(it, 'text', ip)), ck.text(it, 'ev', ip, null=True)))
            # Every decision is on the page: what stands behind a fold is mostly not opened. Only the evidence is folded
            body = ['      <ul>', *[f'        <li>{t}</li>' for t, _ in vals], '      </ul>']
            evs = [f'<span class="ev">{md(e)}</span>' if e else '–' for _, e in vals]     # one part for each question, in the same order, its paths read on their own
            if any(e for _, e in vals):
                body.append(f'      <details><summary>{L["decide_fold"]}</summary><ul><li>{L["decide_ev"].get(len(vals), "")}{"; ".join(evs)}</li></ul></details>')
        decide = ['    <div class="card" id="ask-decide">', f'      <h4 aria-level="3">{L["decide_h"]}</h4>', *body, '    </div>']

        # read
        c, p = a.get('read'), 'asks.read'
        if isinstance(c, dict) and 'none' in c:
            body = none_card(c, p)
        else:
            ck.obj(c, p, ['size', 'files', 'tests'], ['premises'])
            sz = ck.obj(c.get('size') if isinstance(c, dict) else None, join(p, 'size'), ['files', 'add', 'del', 'new'], ['new_lines'])
            sp = join(p, 'size')
            nf, na_, nd, nn = (ck.int_(sz, k, sp, lo=0) for k in ('files', 'add', 'del', 'new'))
            nl = ck.int_(sz, 'new_lines', sp, null=True, lo=0)
            files = ck.lst(c, 'files', p, lo=1, hi=3) if isinstance(c, dict) else []
            lis = []
            for i, f in enumerate(files):
                fp = join(join(p, 'files'), i)
                ck.obj(f, fp, ['path', 'why'])
                if isinstance(f, dict):
                    lis.append(f'        <li>{code_or_md(ck.text(f, "path", fp))}: {md(ck.text(f, "why", fp))}</li>')
            prem = ck.lst(c, 'premises', p) if isinstance(c, dict) else []
            fold = [f'        <li>{md(ck.text_v(x, join(join(p, "premises"), i)))}</li>' for i, x in enumerate(prem)]
            if nl is not None:
                fold.append(f'        <li>{L["new_lines"](nn, nl)}</li>')
            tests = ck.text(c, 'tests', p) if isinstance(c, dict) else ''
            fold.append(f'        <li>{L["tests"]}{md(tests)}</li>')
            body = [f'      <p class="size">{L["size"](nf, na_, nd, nn)}</p>', '      <ul>', *lis, '      </ul>',
                    f'      <details><summary>{L["read_fold"]}</summary><ul>', *fold, '      </ul></details>']
        out += ['    <div class="card" id="ask-read">', f'      <h4 aria-level="3">{L["read_h"]}</h4>', *body, '    </div>']

        # check
        c, p = a.get('check'), 'asks.check'
        if isinstance(c, dict) and 'none' in c:
            body = none_card(c, p)
        else:
            ck.obj(c, p, ['items', 'get', 'run', 'seed'])
            items = ck.lst(c, 'items', p, lo=1) if isinstance(c, dict) else []
            vals = [md(ck.text_v(x, join(join(p, 'items'), i))) for i, x in enumerate(items)]
            shown, rest = vals[:3], vals[3:]
            cc = c if isinstance(c, dict) else {}
            fold = [f'        <li>{L[k]}{md(ck.text(cc, k, p))}</li>' for k in ('get', 'run', 'seed')]
            fold += [f'        <li>{x}</li>' for x in rest]
            body = ['      <ul>', *[f'        <li>{x}</li>' for x in shown], '      </ul>',
                    f'      <details><summary>{L["check_fold"](len(rest))}</summary><ul>', *fold, '      </ul></details>']
        out += ['    <div class="card" id="ask-check">', f'      <h4 aria-level="3">{L["check_h"]}</h4>', *body, '    </div>']
        out.append('  </section>')
        return decide, out

    def scenarios(self, s):
        ck, L = self.ck, self.L
        s = ck.obj(s, 'scenarios', ['lead', 'items'])
        items = ck.lst(s, 'items', 'scenarios', lo=1)
        picks, secs = [], []
        self.screen_moved = False
        for n, it in enumerate(items, 1):
            p = join('scenarios.items', n - 1)
            sid = f's{n}'
            ck.obj(it, p, ['title', 'default', 'cells'], ['new', 'prs', 'commits', 'cutover', 'timeline', 'stages'])
            if not isinstance(it, dict):
                continue
            new = ck.text(it, 'new', p, null=True)
            title = md(ck.text(it, 'title', p))
            cells = ck.lst(it, 'cells', p, lo=6, hi=6)
            cells = [self.cell(c, join(join(p, 'cells'), k)) for k, c in enumerate(cells)]
            kinds = []
            for k, c in enumerate(cells[:6]):
                cp = join(join(p, 'cells'), k)
                ck.obj(c, cp, ['kind', 'blocks'], ['name', 'a', 'b', 'small', 'gist', 'src'])
                kinds.append(ck.enum(c, 'kind', cp, ['same', 'add', 'del', 'mod', 'na']) if isinstance(c, dict) else None)
            while len(kinds) < 6:
                kinds.append(None)
                cells = list(cells) + [{}]
            diff = [k in KD for k in kinds]
            if diff[3]:
                self.screen_moved = True
            ndiff = sum(diff)
            tally = L['new'] if new else L['tally'](ndiff)
            default = ck.int_(it, 'default', p, lo=1, hi=6)
            if ndiff and 1 <= default <= 6 and not diff[default - 1]:
                ck.err(join(p, 'default'), f'cell {default} did not change; point at a changed cell ({", ".join(str(i + 1) for i, x in enumerate(diff) if x)})')
            mini = ''.join(f'<i class="d{" nw" if new else ""}"></i>' if x else '<i></i>' for x in diff)
            picks += [f'    <a class="pick" href="#{sid}"><small><span>{L["scn"](n)}</span><span>{tally}</span></small><strong>{title}</strong>',
                      f'      <span class="mini" aria-hidden="true">{mini}</span></a>']

            stages = ck.lst(it, 'stages', p)
            head = self.scn_head(it, p, sid, new)
            rail, panels = [], []
            for k, c in enumerate(cells[:6]):
                cp = join(join(p, 'cells'), k)
                kind = kinds[k]
                c = c if isinstance(c, dict) else {}
                nm = md(ck.text(c, 'name', cp, null=True)) or L['cells'][k]
                sk = L['sk'][k]
                st = k + 1
                if kind in KD:
                    for need in (('b', 'gist') if new else ('a', 'b', 'gist')):
                        if c.get(need) is None:
                            ck.err(join(cp, need), f'required on a changed cell (kind {kind})')
                    b = md(ck.text(c, 'b', cp))
                    pa = ''
                    if not new:
                        a = ck.text(c, 'a', cp)
                        pa = f'<span class="pill a hatch"><span class="vh">AS-IS </span><em>{md(a)}</em></span>'
                        self.chip(a, join(cp, 'a'), ndiff)
                    self.chip(c.get('b'), join(cp, 'b'), ndiff)
                    rail.append(f'        <a class="step diff" href="#{sid}-p{st}" data-step="{st}"><span class="sh"><b>{st}</b><span class="nm">{nm}<span class="sk">{sk}</span></span>'
                                f'<i class="kd {kind}" aria-hidden="true">{KD[kind]}</i></span>{pa}<span class="pill b"><span class="vh">TO-BE </span><em>{b}</em></span></a>')
                    gist = md(ck.text(c, 'gist', cp))
                else:
                    chip = L['na'] if kind == 'na' else L['same']
                    rail.append(f'        <a class="step" href="#{sid}-p{st}" data-step="{st}"><span class="sh"><b>{st}</b><span class="nm">{nm}<span class="sk">{sk}</span></span></span>'
                                f'<span class="pill m"><em>{chip}</em></span></a>')
                    gist = md(ck.text(c, 'gist', cp, null=True)) or chip
                small = ck.text(c, 'small', cp, null=True)
                sm = f' <small>{md(small)}</small>' if small else ''
                stcls = 'st d' if kind in KD else 'st'
                blk = self.blocks(c.get('blocks', []), join(cp, 'blocks'), ctx=kind)
                if kind in ('same', 'na'):
                    bl = c.get('blocks')
                    ok = isinstance(bl, list) and 1 <= len(bl) <= 2 and all(isinstance(x, dict) for x in bl) \
                        and bl[0].get('type') == 'same' and (len(bl) == 1 or bl[1].get('type') == 'missing')
                    if not ok:
                        ck.err(join(cp, 'blocks'), f'a {kind} cell has one block of type same, optionally followed by one of type missing')
                src = ck.text(c, 'src', cp, null=True)
                srcl = []
                if src or (k == 3 and stages and kind in KD):
                    pre = L['see_stage'](f'{sid}-stage') if (k == 3 and stages) else ''
                    srcl = [f'        <p class="src">{pre}{L["src"] + md(src) if src else ""}</p>']
                panels += ['', f'      <article class="panel" id="{sid}-p{st}" data-step="{st}">',
                           f'        <h4 class="p-head"><b>{st}</b>{nm} <span class="sk">{sk}</span>{sm}<span class="{stcls}">{gist}</span></h4>',
                           *['        ' + x for x in blk], *srcl, '      </article>']
            # The changed steps share the width that the unchanged ones do not need
            cols = '' if ndiff in (0, 6) else ' style="--rail: ' + ' '.join('minmax(0, 1fr)' if x else 'var(--stub)' for x in diff) + '"'
            stage_html = []
            for k, stg in enumerate(stages, 1):
                stage_html += [''] + ['    ' + x for x in self.stage(stg, join(join(p, 'stages'), k - 1), sid, k=k)]
            secs += ['', f'  <section class="scn" id="{sid}" data-default="{default}">', '    <div class="scn-head">',
                     f'      <span class="scn-no">{L["scn"](n)}</span>', f'      <h3>{title}</h3>', f'      <span class="tally">{tally}</span>',
                     '    </div>', *head, '', '    <div class="railwrap">',
                     '      <div class="lanes" aria-hidden="true"><span class="a">AS-IS</span><span class="b">TO-BE</span></div>',
                     f'      <div class="rail"{cols}>', *rail, '      </div>', '    </div>', '    <div class="rail-foot nojs-hide">',
                     f'      <span>{L["rail_foot"]}</span>', f'      <button class="btn" type="button" data-all>{L["all"]}</button>',
                     '    </div>', '', '    <div class="panels">', *panels[1:], '    </div>', *stage_html, '  </section>']
        lg = L['legend']
        mg = (self.doc.get('summary') or {}).get('merge') if isinstance(self.doc.get('summary'), dict) else None
        if isinstance(mg, dict) and mg.get('kind') == 'no':
            lg = (*lg[:2], f'{lg[2]}</span><span>{L["tobe_no"]}')
        return [f'  <h2>{L["scn_h"]}</h2>', f'  <p class="lead">{md(ck.text(s, "lead", "scenarios"))}</p>',
                f'  <nav class="picks" aria-label="{L["picks_aria"]}">', *picks, '  </nav>', '  <p class="legend">',
                f'    <span><i class="lt a">AS-IS</i>{lg[0]}</span>', f'    <span><i class="lt b">TO-BE</i>{lg[1]}</span>',
                f'    <span>{lg[2]}</span>', '  </p>', *secs[1:]] if secs else \
               [f'  <h2>{L["scn_h"]}</h2>', f'  <p class="lead">{md(ck.text(s, "lead", "scenarios"))}</p>']

    def cell(self, c, p):
        """An unchanged cell is written {"same": evidence} or {"na": reason}. The code below reads the long form."""
        k = next((k for k in ('same', 'na') if isinstance(c, dict) and k in c and c.get('kind', k) == k), None)
        if k is None:
            return c
        self.ck.obj(c, p, [k], ['name', 'missing', 'kind'])
        blocks = [{'type': 'same', 'text': self.ck.text(c, k, p) or '-'}]
        if c.get('missing') is not None:
            blocks.append({'type': 'missing', 'text': self.ck.text(c, 'missing', p) or '-'})
        return {'name': c.get('name'), 'kind': k, 'blocks': blocks}

    def chip(self, v, path, ndiff):
        if isinstance(v, str):
            shown = html.unescape(re.sub(r'<[^>]+>', '', md(v)))
            most = self.L['chip_max'][max(ndiff, 1) - 1]
            if len(shown) > most:
                self.ck.err(path, f'chip 「{v}」 is {len(shown)} characters; with {ndiff} changed cells keep it to {most}')

    def scn_head(self, it, p, sid, new):
        ck, L = self.ck, self.L
        rows = []
        if new:
            rows.append(f'      <div class="ml"><b>{L["new"]}</b><p class="new">{L["new_ml"]}{md(new)}</p></div>')
        prs = ck.lst(it, 'prs', p)
        cm = it.get('commits')
        if prs or cm is not None:
            inner = []
            if prs:
                lis = []
                for i, r in enumerate(prs, 1):
                    rp = join(join(p, 'prs'), i - 1)
                    ck.obj(r, rp, ['repo', 'n', 'title', 'time'])
                    if isinstance(r, dict):
                        lis.append(f'          <li><b>{i}</b><span><small>{esc(ck.text(r, "repo", rp))} #{ck.int_(r, "n", rp, lo=1)}</small>'
                                   f'{md(ck.text(r, "title", rp))}</span><time>{md(ck.text(r, "time", rp))}</time></li>')
                inner += ['        <ol class="prs">', *lis, '        </ol>']
            if cm is not None:
                cp = join(p, 'commits')
                ck.obj(cm, cp, ['repo', 'base', 'head'])
                if isinstance(cm, dict):
                    inner.append(f'        <p class="commits">{esc(L["commits"](ck.text(cm, "repo", cp)))}<i class="lt a">AS-IS</i> {commit(ck.text(cm, "base", cp))}'
                                 f'<i class="arr" role="img" aria-label="{L["from"]}"></i><i class="lt b">TO-BE</i> {commit(ck.text(cm, "head", cp))}</p>')
            rows += [f'      <div class="ml"><b>{L["change_req"]}</b><div>', *inner, '      </div></div>']
        cut = it.get('cutover')
        tl = it.get('timeline')
        if cut is not None:
            cp = join(p, 'cutover')
            ck.obj(cut, cp, ['text'], ['warned'])
            cut = cut if isinstance(cut, dict) else {}
            warned = ck.bool_(cut, 'warned', cp)
            inner = [f'        <p>{md(ck.text(cut, "text", cp))}</p>']
            if tl is not None:
                inner += self.timeline(tl, join(p, 'timeline'))
            rows += [f'      <div class="ml cutover{" warned" if warned else ""}"><b>{L["cutover"]}</b><div>', *inner, '      </div></div>']
        elif tl is not None:
            ck.err(join(p, 'timeline'), 'a timeline goes inside the cutover row; set cutover too')
        if not rows:
            return [f'    <span id="{sid}-p7"></span>']
        return [f'    <div class="scn-meta" id="{sid}-p7">', *rows, '    </div>']

    def timeline(self, tl, p):
        ck, L = self.ck, self.L
        ck.obj(tl, p, ['cols', 'repos', 'gates'], ['label'])
        if not isinstance(tl, dict):
            return []
        cols = ck.lst(tl, 'cols', p, lo=2)
        repos = ck.lst(tl, 'repos', p, lo=2)
        gates = ck.lst(tl, 'gates', p, lo=1)
        gcls = {}
        lis = []
        for i, g in enumerate(gates):
            gp = join(join(p, 'gates'), i)
            ck.obj(g, gp, ['col', 'hard'], ['text'])
            if not isinstance(g, dict):
                continue
            col = ck.int_(g, 'col', gp, lo=2, hi=max(2, len(cols)))
            hard = ck.bool_(g, 'hard', gp)
            gcls[col] = 'g1' if hard else 'g2'
            txt = ck.text(g, 'text', gp, null=True)
            lab = L['gate_hard'] if hard else L['gate_soft']
            lis.append(f'          <li><i{"" if hard else " class=" + chr(34) + "s" + chr(34)} aria-hidden="true"></i><span>{lab}{" " + md(txt) if txt else ""}</span></li>')

        def g(col, base):
            return f'{base} {gcls[col]}' if col in gcls else base
        out = [f'        <div class="tl" style="--cols:{len(cols)}" role="img" aria-label="{esc(L["tl_aria"] + (ck.text(tl, "label", p) or ""), True)}">',
               '          <div class="hd"></div>']
        out.append('          ' + ''.join(f'<div class="{g(i, "hd")}"><b>{i}</b>{md(ck.text_v(t, join(join(p, "cols"), i - 1)))}</div>' for i, t in enumerate(cols, 1)))
        for i, r in enumerate(repos):
            rp = join(join(p, 'repos'), i)
            ck.obj(r, rp, ['name', 'cells'], ['role'])
            if not isinstance(r, dict):
                continue
            role = ck.text(r, 'role', rp, null=True)
            name = esc(ck.text(r, 'name', rp))
            out.append(f'          <div class="rp"><span>{name}<small>{md(role)}</small></span></div>' if role else f'          <div class="rp">{name}</div>')
            cells = ck.lst(r, 'cells', rp, lo=len(cols), hi=len(cols))
            cs = []
            for j, c in enumerate(cells, 1):
                if c is not None and (not isinstance(c, int) or isinstance(c, bool)):
                    ck.err(join(join(rp, 'cells'), j - 1), f'expected a PR number or null, got {kind_of(c)}')
                    c = None
                cs.append(f'<div class="{g(j, "c")}">{f"<span class={chr(34)}pr{chr(34)}>#{c}</span>" if c is not None else ""}</div>')
            out.append('          ' + ''.join(cs))
        out.append('        </div>')
        out += ['        <ul class="gates">', *lis, '        </ul>']
        return out

    def base_table(self, b):
        ck, L = self.ck, self.L
        ck.obj(b, 'base', ['rows'], ['runs', 'note'])
        if not isinstance(b, dict):
            return []
        rows = []
        for i, r in enumerate(ck.lst(b, 'rows', 'base', lo=2)):
            p = join('base.rows', i)
            if not isinstance(r, list) or len(r) != 4:
                ck.err(p, 'expected [kind, repo, commit, note]')
                continue
            kind = ck.text_v(r[0], join(p, 0))
            kl = esc(L['base_kind'][kind]) if kind in L['base_kind'] else md(kind)
            rows.append(f'      <tr><td>{kl}</td><td>{md(ck.text_v(r[1], join(p, 1)))}</td><td>{commit(ck.text_v(r[2], join(p, 2)))}</td>'
                        f'<td>{md(ck.text_v(r[3], join(p, 3)))}</td></tr>')
        h = ''.join(f'<th>{x}</th>' for x in L['base_head'])
        out = ['', f'  <h2 id="base">{L["base_h"]}</h2>', f'  <p class="lead">{L["base_lead"]}</p>', '  <table class="ft">', f'    <thead><tr>{h}</tr></thead>', '    <tbody>', *rows,
               '    </tbody>', '  </table>']
        runs = ck.lst(b, 'runs', 'base')
        if len(runs) == 1:
            ck.err('base.runs', 'expected none or two or more runs, got 1')
        if runs:
            rr = []
            for i, r in enumerate(runs):
                p = join('base.runs', i)
                if not isinstance(r, list) or len(r) != 4:
                    ck.err(p, 'expected [n, commit, what, result]')
                    continue
                n = r[0] if isinstance(r[0], int) and not isinstance(r[0], bool) else None
                if isinstance(r[0], str) and r[0].strip().isdigit():
                    n = int(r[0])
                if n is None:
                    ck.err(join(p, 0), f'expected the run number (1, or "1"), got {kind_of(r[0])}')
                rr.append(f'      <tr><td>{n}</td><td>{commit(ck.text_v(r[1], join(p, 1)))}</td><td>{md(ck.text_v(r[2], join(p, 2)))}</td>'
                          f'<td>{md(ck.text_v(r[3], join(p, 3)))}</td></tr>')
            h = ''.join(f'<th>{x}</th>' for x in L['heads']['runs'])
            out += ['  <table class="ft">', f'    <thead><tr>{h}</tr></thead>', '    <tbody>', *rr, '    </tbody>', '  </table>']
        note = ck.text(b, 'note', 'base', null=True)
        if note:
            out.append(f'  <p class="note">{md(note)}</p>')
        return out

    def chain(self, c):
        ck, L = self.ck, self.L
        ck.obj(c, 'chain', ['lead', 'branches'])
        if not isinstance(c, dict):
            return []
        out = [f'  <h2>{L["chain_h"]}</h2>', f'  <p class="lead">{md(ck.text(c, "lead", "chain"))}</p>']
        brs = ck.lst(c, 'branches', 'chain', lo=1, hi=3)
        focal = 0
        for i, br in enumerate(brs):
            p = join('chain.branches', i)
            ck.obj(br, p, ['nodes'], ['label'])
            if not isinstance(br, dict):
                continue
            label = ck.text(br, 'label', p, null=True)
            if len(brs) > 1 and not label:
                ck.err(join(p, 'label'), 'required with two or more branches')
            if len(brs) == 1 and label:
                ck.err(join(p, 'label'), 'expected null with one branch')
            if label:
                out.append(f'  <p class="src">{L["branch"](i + 1)}{md(label)}</p>')
            lis = []
            for j, nd in enumerate(ck.lst(br, 'nodes', p, lo=1, hi=7)):
                np_ = join(join(p, 'nodes'), j)
                ck.obj(nd, np_, ['layer', 'claim'], ['where', 'ev', 'mark', 'focal', 'cross'])
                if not isinstance(nd, dict):
                    continue
                mark = ck.enum(nd, 'mark', np_, list(KD), null=True)
                fc, cr = ck.bool_(nd, 'focal', np_), ck.bool_(nd, 'cross', np_)
                focal += fc
                cls = ' '.join(x for x, on in (('focal', fc), ('cross', cr)) if on)
                where = ck.text(nd, 'where', np_, null=True)
                evs = nd.get('ev') or []
                if not isinstance(evs, list):
                    ck.err(join(np_, 'ev'), f'expected a list of file:line, got {kind_of(evs)}')
                    evs = []
                claim = ck.text(nd, 'claim', np_)
                if fc and not evs:
                    # A focal result (what the user can now do) has no file:line; like the template, it carries no marker
                    mark = None
                if mark and not evs and not re.search(r'추정:|\b(Assumed|Estimated?):', claim or ''):
                    ck.err(join(np_, 'ev'), 'a node with a change mark needs evidence (or 추정: / Assumed: in its claim); a focal result node is exempt')
                kd = f'<i class="kd {mark}" aria-hidden="true">{KD[mark]}</i>' if mark else ''
                wh = f'<span class="where">{md(where)}</span>' if where else ''
                ev = ''.join(f'<span class="ev">{code_or_md(ck.text_v(e, join(join(np_, "ev"), k)))}</span>' for k, e in enumerate(evs))
                lis.append(f'    <li{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><b>{md(ck.text(nd, "layer", np_))}</b><span><span class="claim">{kd}{md(claim)}{wh}</span>{ev}</span></li>')
            out += ['  <ol class="chain">', *lis, '  </ol>']
        if focal not in (1, 2):
            ck.err('chain.branches', f'{focal} nodes have focal: true over the whole path; mark one or two')
        return out


# 「순서 2」 is a step when nothing, a mark, or one of these words follows. Any other word may count something: 「순서 2가지」, 「순서 2단계」, 「순서 2 개월 뒤」. Not "step 2 of the checkout" either
STEP_THEN = r'(?:의|를|을|은|는|이|가|과|와|으?로|보다|도|번|뒤|전|후|다음|이전|이후|직전|직후|동안|없이|대신|시작|완료|종료|까지|부터|에서|에)(?:에서|에|까지|부터|만|는|도|은|의|로)*(?![가-힣])'
STEP_WORD = {k: re.compile(rf'(?:{w}) ?(\d+)(?!\d| ?(?!{STEP_THEN})[가-힣]| of (?!the (?:order|rollout)\b))') for k, w in ((1, '순서'), (2, r'순서|\b[Ss]tep'))}

def link_places(body, L, own_last=False):
    """A step of the rollout order and a card of this page that a sentence names become links to them. Text inside a link, a code, a heading,
    or a fold title stays as it is, and inside the order card a step is no link. 「순서 2」 is always a step of the rollout; "step 2" is one only
    in the summary and the question cards: elsewhere, and in an item that names a scenario, it may be a step of a scenario.
    own_last: the last moment to go back is about the commit as it is, and the order starts from the edited one, so a step in it is no link."""
    cards = {L['premise']: 'premise', L['check_h']: 'ask-check', L['decide_h']: 'ask-decide', L['read_h']: 'ask-read', L['order_h']: 'order'}
    ids = set(re.findall(r'\bid="([^"]+)"', body))
    names = '|'.join(re.escape(k) for k, v in cards.items() if v in ids)
    quoted = re.compile(rf'(?<=[「“"])({names})(?=[」”"])') if names else None
    out, stack, scene = [], [], False    # scene: this item names a scenario
    block = re.compile(r'</?(?:p|li|div|td|th|dd|dt|h[1-6]|ul|ol|small|summary|section|table)\b', re.I)

    def text(t, steps):
        if steps:
            t = STEP_WORD[steps].sub(lambda m: m[0] if f'order-{m[1]}' not in ids or scene and m[0][0] in 'sS' else f'<a href="#order-{m[1]}">{m[0]}</a>', t)
        return quoted.sub(lambda m: f'<a href="#{cards[m[1]]}">{m[1]}</a>', t) if quoted else t

    parts = re.split(r'(<[^>]*>)', body)
    for k, part in enumerate(parts):
        m = re.match(r'<(/?)([a-zA-Z][\w-]*)', part)
        if m and block.match(part):
            item = itertools.takewhile(lambda x: not block.match(x), (parts[j] for j in range(k + 1, len(parts))))
            scene = bool(re.search(r'(?i)scenario|시나리오', ''.join(x for x in item if x[:1] != '<')))
        if m and m[1]:
            while stack and stack.pop()[0] != m[2].lower():
                pass
        elif m and m[2].lower() not in ('br', 'img', 'input', 'hr', 'wbr', 'col', 'meta', 'link'):
            shut = m[2].lower() in ('a', 'code', 'h1', 'h2', 'h3', 'h4', 'summary', 'button', 'title', 'svg') or own_last and part == '<span class="by">'
            up = stack[-1] if stack else (None, False, 1)
            own = re.search(r'class="(card order|sum|asks)\b', part)
            stack.append((m[2].lower(), shut or up[1], up[2] if not own else 0 if own[1] == 'card order' else 2))
        out.append(part if part.startswith('<') or stack and stack[-1][1] else text(part, stack[-1][2] if stack else 1))
    return ''.join(out)


PULL = re.compile(r'(https?://[^\s/)"]+/([\w.-]+/[\w.-]+))/pull/\d+')


def web_base(doc):
    """The web address of the repo and its two commits: (address, {'asis': sha, 'tobe': sha}). The address is the one a PR link of the
    document already has. Only with one repo: with several, nothing says which one a path belongs to, and a link to the wrong file is
    worse than none."""
    repos, base = doc.get('repos'), doc.get('base')
    if not (isinstance(repos, list) and len(repos) == 1 and isinstance(repos[0], str)):
        return None, {}
    web = next((m[1] for m in PULL.finditer(json.dumps(doc, ensure_ascii=False)) if m[2].lower() == repos[0].lower()), None)
    owner, _, name = repos[0].rpartition('/')
    own = re.compile(rf'(?<![\w./-])(?:{re.escape(owner)}/)?{re.escape(name)}(?![\w./-])', re.I)      # `shop`, `acme/shop #12`, a link; not acme/shop-admin
    at = {}
    for r in (base.get('rows') if isinstance(base, dict) and isinstance(base.get('rows'), list) else []):
        if isinstance(r, list) and len(r) == 4 and r[0] in ('asis', 'tobe') and own.search(str(r[1])) and not WORK_TREE.search(str(r[2])) and shas(r[2]):
            if not same_commit(at.setdefault(r[0], shas(r[2])[0]), shas(r[2])[0]):
                return None, {}    # two head commits of one repo: nothing says which of them a path is read at
    if not doc.get('prs'):
        at.pop('tobe', None)    # a commit without a PR may not have been pushed: its link would be a 404
    return web, at


def folders(refs):
    return {r['path'] for r in refs if r['kind'] == 'file' and '/' in r['path']}


def in_repo(r, paths):
    """Whether a path can be a link at all. A bare name such as test_api.py is no path from the root, and a name without an extension may be a branch or a folder.
    ~/.claude/x.json is on some computer, ~/x.vue and @/x.vue are aliases, and installed packages are in no repo."""
    ev, path = load('evidence_check'), r['path']
    if ev.bad_path(path) or re.match(r'~|@/|(?:.*/)?node_modules/', path) or r['n'] is None and ('/' not in path or path.rsplit('.', 1)[-1].lower() not in ev.EXTS):
        return False
    return '/' in path or not any(x.endswith('/' + path) for x in paths)    # `server.py:12` beside `src/worker/server.py`: there may be no such file at the root


def link_refs(body, doc):
    """Turns each `path:line` into a link to that line at the commit of its side, and each commit into a link to it. The references and
    their sides are the ones evidence_check.py reads, so a link opens exactly what that check looked up."""
    web, at = web_base(doc)
    if not web or not at:
        return body
    p = load('evidence_check').Refs()
    p.feed(body)
    p.close()
    starts = [0]
    for ln in body.split('\n'):
        starts.append(starts[-1] + len(ln) + 1)
    paths = folders(p.refs)
    named_shas = shas(json.dumps([doc.get('base'), (doc.get('summary') or {}).get('order')], ensure_ascii=False))
    out, end = [], 0
    for r in p.refs:
        if r['in_a'] or r['kind'] == 'file' and not (r['sure'] and r['own']):
            continue
        i = starts[r['at'][0] - 1] + r['at'][1]
        j = body.index('</code>', i) + len('</code>')
        side = 'asis' if r['asis'] else 'tobe'
        if r['kind'] == 'sha':
            if not any(same_commit(r['text'], x) for x in ({*at.values(), *named_shas} if 'tobe' in at else at.values())):
                continue    # a request id is hex too: only a commit that the document lists is one
            href, tip, inner = f'{web}/commit/{r["text"]}', '', body[i:j]
        else:
            path, n, m = r['path'], r['n'], r['m']
            if side not in at or not in_repo(r, paths):
                continue
            href = f'{web}/blob/{at[side]}/{quote(path)}' + (f'#L{n}' if n else '') + (f'-L{m}' if m else '')
            tip = f'{"AS-IS" if r["asis"] else "TO-BE"} {at[side]}'
            inner = body[i:j]
        out += [body[end:i], f'<a class="ref" href="{esc(href, True)}"{f" title={chr(34)}{esc(tip, True)}{chr(34)}" if tip else ""} target="_blank" rel="noopener noreferrer">{inner}</a>']
        end = j
    body = ''.join(out) + body[end:]
    # A sha of digits only is no sha to the check (1500000 is a count), but one that the base table names is
    for sha in set(at.values()):
        body = body.replace(f'<td><code>{sha}</code></td>', f'<td><a class="ref" href="{web}/commit/{sha}" target="_blank" rel="noopener noreferrer"><code>{sha}</code></a></td>')
    return body


def unclear(body):
    """What the text leaves open, so that it is no link: the paths whose side it does not say, and the line numbers whose file it does not say."""
    p = load('evidence_check').Refs()
    p.feed(body)
    p.close()
    paths = folders(p.refs)
    refs = [r for r in p.refs if r['kind'] == 'file' and not r['in_a'] and in_repo(r, paths)]
    return [f'`{r["text"]}`' for r in refs if r['own'] and not r['sure']], [f'`{r["text"]}`' for r in refs if not r['own']]


@functools.lru_cache(maxsize=None)
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


INCLUDE = re.compile(r'<!--\s*include:\s*(.+?)\s*-->')


def fill_counts(body, lang, base):
    """Counts 추정:, 확인하지 못함, 실물 없음 the way structure_lint.py does, over the body with its includes pulled in.
    Returns (body, those the summary has to answer for, how many there are)."""
    lint = load('structure_lint')
    root = os.path.realpath(base)

    def pull(m):
        path = os.path.realpath(os.path.join(root, m.group(1)))
        if os.path.commonpath([path, root]) != root or not os.path.isfile(path):    # file_ok has refused it; never open it (a device has no end)
            return ''
        try:
            with open(path, encoding='utf-8') as f:
                return f.read()
        except (OSError, UnicodeDecodeError):    # build.py reports the file when it pulls it in
            return ''
    full = INCLUDE.sub(pull, body)
    dom = lint.Dom()
    dom.feed(f'<html lang="{lang}"><body>{full}</body></html>')
    dom.close()
    scope = lint.q1(dom.root, 'p', 'scope')
    skip = {scope} if scope is not None else set()
    counts = lint.count_blocks(dom.root, lint.LANG[lang], skip)
    for k in ('est', 'unv', 'na'):
        body = body.replace(f'\x00{k}\x00', str(counts[k]), 1)
    return body, lint.premise_marks(dom.root, lint.LANG[lang], skip), sum(counts.values())


def premise_errors(doc, need, total):
    """The page marks what it could not check; the summary has to say whether its conclusion rests on any of it. Places the search
    found and nobody read are such an item too: 「깨지는 호출처가 없다」 over 12 unread places is a guess."""
    p = doc['summary'].get('premise')
    reach = doc['compat'].get('reach') if isinstance(doc.get('compat'), dict) else None
    counts = [reach.get(k) for k in ('found', 'followed')] if isinstance(reach, dict) else []
    unread = counts[0] - counts[1] if len(counts) == 2 and all(type(n) is int for n in counts) else 0
    if (need or unread > 0) and p is None:
        what = [f'the page marks {len(need)} item(s) as assumed, not verified, or not available ({"; ".join(f"「{x}」" for x in need[:4])})'] if need else []
        what += [f'compat.reach leaves {unread} place(s) unread'] if unread > 0 else []
        return [f'summary.premise: required: {" and ".join(what)}. Write the one that would change summary.merge if you knew it came out the worse '
                'way, or {"none": "<why the merge line holds either way>"} (document.md, "Unverified premise")']
    if not total and unread <= 0 and p is not None:
        return ['summary.premise: expected null: the page marks nothing as assumed, not verified, or not available. Mark the item where it '
                'stands, or use null']
    return []


def render_file(path):
    """Returns (body, doc). Prints every error and exits 2 when doc.json does not fit the shape."""
    try:
        with open(path, encoding='utf-8') as f:
            doc = json.load(f)
    except OSError as e:
        sys.stderr.write(f'render.py: cannot read {path}: {e.strerror}\n')
        raise SystemExit(2)
    except (ValueError, RecursionError) as e:  # not JSON, not UTF-8, or nested too deep
        sys.stderr.write(f'render.py: {path} is not valid JSON: {e}\n')
        raise SystemExit(2)
    base = os.path.dirname(os.path.abspath(path))
    r = Renderer(doc, base)
    try:
        body = r.render()
    except Exception as e:  # a shape the checks did not foresee; the errors found so far say where
        r.ck.err('(render)', f'stopped at {type(e).__name__}: {e}')
        body = None
    errors = list(r.ck.errors)
    if body is not None and isinstance(doc.get('summary'), dict):
        # Also with other errors, so that a missing premise is named in the same run; the rest of the check needs a whole page
        body, need, total = fill_counts(body, doc['lang'] if doc.get('lang') in list(T) else 'ko', base)
        errors += premise_errors(doc, need, total or bool(errors))
    if errors or body is None:
        sys.stderr.write(f'render.py: {path} does not fit references/doc-json.md ({len(errors)} error(s))\n')
        for e in errors:
            sys.stderr.write(f'  {e}\n')
        raise SystemExit(2)
    web, at = web_base(doc)
    if web and not at and doc.get('prs'):
        r.notes.append(f'no asis or tobe row of base.rows names {doc["repos"][0]} with a commit, so the paths on the page are no links')
    if not web and len(doc['repos']) == 1 and '/' not in doc['repos'][0]:
        full = next((m[2] for m in PULL.finditer(json.dumps(doc, ensure_ascii=False)) if m[2].lower().endswith('/' + doc['repos'][0].lower())), None)
        if full:
            r.notes.append(f'repos says "{doc["repos"][0]}" without its owner, so the paths on the page are no links; write "{full}"')
    if web and at:
        side, own = unclear(body)
        if side:
            r.notes.append(f'{len(side)} path(s) are no links, because the text around them names the other side or a commit and they have no mark of their own: write AS-IS or TO-BE, '
                           f'one of the two, right before {", ".join(dict.fromkeys(side))}')
        if own:
            r.notes.append(f'{len(own)} line number(s) are no links, because other words stand between them and their file: write the path out at {", ".join(dict.fromkeys(own))}')
    for n in r.notes:
        sys.stderr.write(f'render.py: note: {n}\n')
    sm = doc['summary']
    own_last = sm['merge']['kind'] == 'no' and not sm['rollback'].get('later')
    return link_places(link_refs(body, doc), T[doc['lang']], own_last), doc


def main(argv):
    args, out = [], None
    i = 0
    while i < len(argv):
        if argv[i] == '--out' and i + 1 < len(argv):
            out = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 1:
        sys.stderr.write('usage: render.py doc.json [--out body.html]\n')
        return 2
    body, _ = render_file(args[0])
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            f.write(body)
    else:
        sys.stdout.write(body)
    return 0


if __name__ == '__main__':
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        raise SystemExit(0)
    sys.exit(main(sys.argv[1:]))
