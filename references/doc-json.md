# The document as JSON

You write the document's facts as one JSON file per language, `doc.json` (`doc.ko.json`, `doc.en.json` for two editions), in your work folder. `scripts/build.py doc.json --out <doc.html>` renders it into the page: every element, class, id, fixed label, count, and link is the script's job, so you never write HTML. What goes in each field, and what not to write, is [document.md](document.md); this file is only the shape. Start from [doc.skeleton.json](doc.skeleton.json).

The script refuses a file that does not fit this shape and names the field (`scenarios[0].cells[2].kind: expected one of same, add, del, mod, na`). It also computes what used to be written by hand, so those are not fields: the label of the merge line and the line under it, the badge and its text, the order of the compatibility rows, the warning label, the rollback class, the layer pills, the 「변경 없는 레이어」 section, the scenario picker and mini rails, each scenario's 「n/6 바뀜」, the line under the warning that counts the rows that break, the test result and the three marked counts of the scope line, the 「나머지 n건」 counts, the panel and stage ids, the place of the compatibility section, the width of each rail step, and the link from the user-change card to the first scenario.

## Text

Every text field is one line of plain text in the output language, with three marks:

- `` `x` `` → code (identifiers, paths, `file:line`, commands, error text)
- `**x**` → bold
- `[text](#s2)` or `[text](https://…)` → a link

Anything else is shown as written: `<`, `&`, and quotes need no escaping, and a tag you type appears as text. A backslash keeps the next `` ` ``, `*`, `[`, `]`, or `\` as a plain character (``"missing field \\`list_id\\`"`` in JSON shows 「missing field \`list_id\`」 without code); code cannot hold a backtick. 「」 quotes stay as they are. The marks 「추정:」, 「확인하지 못함」, 「실물 없음」 are plain text; the script counts them for the scope line.

Three kinds of link are made for you. 「순서 2」 links to that step of the order when a common particle (의, 을, 에서, 으로), a mark, 뒤, 전, or nothing follows the number (「순서 2 의 배포 뒤」, not 「순서 2 배포 뒤」); in the summary and the question cards "step 2" does too. The name of a card in quotation marks (「직접 확인하는 법」) links to that card. A path from the root of the repo in code, with its line, and a sha that `base` or `summary.order` lists, link to that line or commit on GitHub when the page is about one repo written as `owner/name` in `repos` and one of its PRs is linked somewhere in the file (``"[#12](https://github.com/owner/name/pull/12)"``). Without a line, a path in a folder links to the file when its extension is a common one (`src/api.ts`), and a name without a folder does not link (`package.json`). With its line such a name links when its extension is a common one too (not `Makefile:3` or `go.mod:3`), unless the page also names a file of that name in a folder (`package.json:12` beside `apps/web/package.json`). A path is read at the TO-BE commit. One of the AS-IS side therefore says so right beside it: ``AS-IS `src/api.ts:41` `` or `` `src/api.ts:41`(AS-IS) ``. A mark in front of a list holds for all of it (``AS-IS `src/api.ts:41`, `src/db.ts:7` ``), so a path of the other side in it gets its own (``TO-BE `src/db.ts:9` ``). In a paragraph, a list item, or a cell that says AS-IS or names a commit, a branch, or a release (a sha, `HEAD`, `main`, `v1.2.0`), or whose row does in its first cell, give every path its own mark, for TO-BE too (``AS-IS 는 합계만 보낸다. TO-BE `src/api.ts:41` 은 통화도 보낸다``). The build names every path that is no link for lack of a mark. A line number alone is a link only in a list right behind its file (`` `src/api.ts:41`, `:48` ``).

## Top level

A field this file marks optional, `or null`, or a list that may be empty can be left out; a left-out field counts as `null` (or `[]`, or `false` for a boolean). Every other field is required.

| Field | Type | Notes |
|---|---|---|
| `lang` | `"ko"` or `"en"` | Picks every fixed label. |
| `title` | text | The h1. |
| `key` | string, optional | Issue key; goes before the lead and into the page title. Left out when there is no PR. |
| `lead` | text | One or two sentences under the title. |
| `repos` | list of strings | The repo tags, `owner/name` when the repo has a remote. |
| `prs` | integer | 「PR n건」. |
| `date` | `"YYYY-MM-DD"` | |
| `unchanged` | list of `{layer, text}` | One per unchanged layer, and one for compatibility when it has no section. `layer` is one of `data`, `api`, `behavior`, `screen`, `user`, `compat`; `text` is the evidence after 「변경 없음.」 (for `screen` with an unreachable branch, the whole line after the label, starting 「현재 데이터로는 변경 없음」). A layer not listed here is changed and its pill is on. |
| `summary` | object | Below. |
| `user_changes` | object | Below. |
| `scope` | `{rerun, fixed}` | Both integers after step 10, both `null` before it (「문장을 코드와 다시 대조하지 않음」). |
| `asks` | object | The three question cards, below. |
| `scenarios` | object | Below. |
| `base` | object | 「기준 커밋과 캡처 출처」, below. |
| `chain` | object | 「영향 경로」, below. |
| `sections` | list | Layer sections, in the order they appear (largest impact first). Below. |
| `compat` | object or `null` | 「호환성」. `null` only when neither the Data nor the API layer changed, the badge is `no`, and no consumer has a row; then `unchanged` has the `compat` line. |
| `unintended` | list of text | 「의도 밖 변경」, one paragraph each; empty when there is none. |

## `summary`

| Field | Type | Notes |
|---|---|---|
| `merge` | `{kind, text, act}` | The first line of the page (SKILL.md step 6). `kind`: `go` (이대로 머지해도 된다), `after` (머지 전에 할 일이 있다), `no` (이대로 머지하면 안 된다). `text`: one or two sentences, 140 characters at most for ko, 230 for en. `act` is optional: `merge`, or `ship` (「이대로 내보내도 된다」 …) when nothing is left to merge; left out, it is `merge` when `prs` is above 0 and `ship` otherwise, so an already merged PR sets `ship`; when the change is already live, the text says what to do now. Refused: `go` with the badge `yes` (`warn_label: "flag"` aside), with a `premise` text, with `downtime`, or when the first step of `order` is not a commit of this change (「없음」, 「확인하지 못함」, or a sha that no TO-BE row of the base table has; with `prs` above 1 any sha counts). When every TO-BE in the base table is a commit, with no working tree among them, also refused: `no` while `order` or `ship` still ships all of them, and `go` or `after` while one of its rows, or a `ship` that does not name the TO-BE sha, has 「커밋 전」 (English: `Uncommitted`), which marks the commit an edit is still to make. |
| `phase` | `expand`, `migrate`, `contract`, `swap`, or `null` | Required when the `data` or `api` layer changed, `null` otherwise. |
| `downtime` | boolean | The 「중단 필요」 tag ([compatibility.md](compatibility.md), "Old server during the deploy"). Only with a badge of `ord` or `yes`. |
| `verdict` | text | |
| `premise` | `{text, test}`, `{"none": text}`, or `null` | 「확인하지 못한 전제」, under the conclusion ([document.md](document.md), "Unverified premise"). `text`: what you could not check that would change the merge line if you knew it came out the worse way, every way it can come out, and what hangs on it. `test`: how to find out, and what each result means; printed after 「확인하는 법: 」. `{"none": "<why>"}`: the page has marked items, or places `compat.reach` left unread, and none of them is a premise; printed on a line of its own under the numbers of the scope line. `null` only when the page marks nothing 「추정:」, 「확인하지 못함」, or 「실물 없음」 and `compat.reach` left no place unread. The build counts the marks, leaving out the rollback blocks, and refuses the other combinations. |
| `warn` | text or `null` | The breakage warning's body. Required unless the badge is `no`, and `null` then. Its label comes from the badge. |
| `warn_label` | `stored`, `flag`, or `null`, optional | Only with the badge `yes`, whose label is 「배포하면 깨짐」 (Breaks on release) by default: `stored` makes it 「쌓인 데이터」 (Stored data), `flag` makes it 「켜면 깨짐」 (Breaks when turned on). Use `stored` when `yes` comes from a 「배포 전에 쌓인 …」 row (jobs, messages, or rows written by the old version and read by the new one) and no rollout order prevents it, and `flag` when nothing breaks until a flag that ships off is turned on ([compatibility.md](compatibility.md), "Behind a flag"). Either one wins over 「리포 밖 호출처」. Other badges derive their label. |
| `data_warn` | text or `null` | 「기존 데이터」. |
| `rollback` | `{kind, text, last, later}` | `kind`: `ok` (되돌리기 가능), `no` (배포만 되돌리면 안 됨), `unverified` (되돌리기 확인하지 못함), judged right after the deploy: the new version is in use and no later rollout step has run. `last`: the last moment at which redeploying the previous version is still enough, a phrase (「순서 2 의 마이그레이션 전」), printed after 「되돌릴 수 있는 마지막 때: 」 and again in the order table above the step it names; required with `no`, and then it names a step of `order` when there is one. With the merge answer `no` it names none (「마이그레이션이 돌기 전」): it is about the commit as it is, and the order about the edited one. With `ok` and a `later` leave it out, the script writes 「순서 3 전」 itself. A step it names is in `order`. `later`: `null` (or left out), or `{step, kind, text}` when a later rollout step changes the answer. `step` is that step's number in `order.rows`, after the first one that ships this change, `kind` differs from the first, and it prints as 「순서 3 뒤: 배포만 되돌리면 안 됨」. |
| `ship` | text or `null` | The one-line 「배포」 when shipping is one step. Exactly one of `ship` and `order` is set. |
| `order` | object or `null` | `{rows, note}`. `rows`: two or more `{step, pr, commit, after}`; `pr` is text (`"[#12](https://…) 목록 API"`, `"작업 트리 커밋"`, ``"`NEW_CHECKOUT` 켜기"``), `commit` is a sha (shown as code), 「커밋 전」 for the commit still to be made, 「없음」 for a step that ships no commit of this change (a command, another team's deploy), or 「확인하지 못함」 (English: `Uncommitted`, `None`, `Not verified`), and `after` is text. `step` goes up from 1; rows that may go in either order share a number. The rows are the safest order the pieces of this change allow, not only the order it arrived in. `note` is text, `null`, or a list of texts, one line each: use the list when a line holds a command to copy, such as the backup and how to restore it. Without a PR the second column is titled 「할 일」 (Step to take) instead of 「PR」, and when every commit is 「없음」 or 「커밋 전」 the commit column is left out. |

The badge is not a field. The script takes the worst `breaks` value of the compatibility rows (`yes` > `ord` > `upd` > `no`): a row's `breaks` is `yes`, `ord`, `upd`, `no`, `na` (해당 없음), or `unverified` (확인하지 못함), and an `unverified` row with `"counts_as": "yes"` (an outside consumer whose contract changed, [compatibility.md](compatibility.md), "Consumers you could not look at") counts as `yes` and makes the warning label 「리포 밖 호출처」. An `unverified` row without it is refused when the badge would be `no`. For `upd` the badge and warning label take the `until` that ends last, whichever row comes first: `expire` before `reload`, then `restart`, then `update`. When `deploy_end` stands beside another end they name both (「배포가 끝나고 새로고침할 때까지」): a reload during the deploy does not help, and a page left open is still broken after it. When an `upd` row has `loses` they say that a value is lost instead (below). Under the warning the script prints how many rows break and how many are `unverified`, when that is more than one, and what ends the breakage when it is the same for every breaking row and nothing is lost.

## `user_changes`

`{rows, note}`. `rows`: one to six `[action, now, after]` text triples. `note`: the line on existing data; the script appends the link to the first scenario.

Nothing a user does changes: `{"none": "<evidence>"}` instead, shown as 「없음. <evidence>」 with the same link after it. An empty `rows` is refused.

## `asks`

| Card | Shape |
|---|---|
| `decide` | `{items}`: one to six `{text, ev}`. Every item is shown; the fold (「근거」) holds one line with their `ev` (「위 세 줄의 근거: …」). `ev` is text or `null`. Empty list: give `none` instead. |
| `read` | `{size: {files, add, del, new, new_lines}, files: [{path, why}], premises: [text], tests: text}`. `new_lines` is the line count of untracked files, or `null`. Up to three `files`. `tests` ends with 「실행 결과: 통과 n개」, 「실행 결과: 통과 n개, 실패 m개(<실패한 테스트>)」, 「실행 결과: 확인하지 못함」, or 「실행 결과: 테스트 없음」 (`Run result: 80 passed`, `77 passed, 3 failed (<tests>)`, `Not verified`, `no tests`): the scope line and the line under the merge line repeat what stands after the colon (「확인하지 못함」 as 「돌린 결과 없음」), and a card without it is refused. |
| `check` | `{items: [text], get: text, run: text, seed: text}`. The first three items are shown; the rest go in the fold after get, run, and seed. `run` is text like the others; put the commands in `` ` ``. |

Any card may instead be `{none: text}`, shown as 「없음. <text>」.

## `scenarios`

`{lead, items}`. Each item:

| Field | Type | Notes |
|---|---|---|
| `title` | text | Actor and one action. |
| `new` | text or `null` | Evidence that AS-IS could not do this; makes the scenario 신설. |
| `default` | 1–6 | The cell opened first. |
| `prs` | list of `{repo, n, title, time}` | The evidence row. Empty when it would repeat the summary. |
| `commits` | `{repo, base, head}` or `null` | |
| `cutover` | `{text, warned}` or `null` | `warned: false` with 「전환 없음. …」 text. |
| `timeline` | object or `null` | Two or more repos only: `{cols: [time], repos: [{name, role, cells: [pr number or null per col]}], gates: [{col, hard, text}], label}`. A gate is the vertical line before column `col` (2 or more): `hard` is an order that must be kept (thick), otherwise thin; `text` (or `null`) follows the fixed legend sentence. |
| `cells` | six objects | Below. Order is fixed: setup, request, response, screen, log, result. |
| `stages` | list | Screen stages, below. |

An unchanged cell is one line: `{"same": "<evidence>"}`, or `{"na": "<reason>"}` for 해당 없음. `name` and `missing` (an unchanged screen whose state cannot be shown, [screens.md](screens.md)) are optional beside it. A changed cell:

| Field | Type | Notes |
|---|---|---|
| `name` | text or `null` | The domain name of the cell ([domains.md](domains.md)); `null` keeps the default (준비, 요청, 응답, 화면, 로그, 결과). The skeleton name is added by the script. |
| `kind` | `add`, `del`, `mod` | `same` and `na` are accepted too, with a `same` block in `blocks`: the long form of an unchanged cell. |
| `a`, `b` | text | Chip values; `b` alone in a 신설 scenario. A chip may be 14 characters with five or six changed cells, 16 with four, 20 with three, 28 with one or two (English: 18, 22, 28, then 34 with two and 40 with one); a longer one is refused. |
| `small` | text or `null` | What the panel looks at. |
| `gist` | text | The panel head's one-phrase change. |
| `blocks` | list | The panel body, below. |
| `src` | text or `null` | The panel's last line, after 「근거:」. |

## Blocks

Panel bodies and layer sections are lists of blocks. Each block has a `type`:

| `type` | Fields | Renders |
|---|---|---|
| `same` | `text` | 「같음.」 + text (`na` cells: 「해당 없음.」) |
| `include` | `file` | A script's output saved next to doc.json (`s1-p2.diff.html`, `erd.html`, `topology.html`), as it was printed: a tag or attribute no script prints is refused. |
| `split` | `a`, `b`, `rich` | Side by side; `a: null` for a 신설 cell. `a` and `b` are text or a list of texts (a list). |
| `fields` | `rows: [{field, type, change, res}]` | The response field table. `change`: `add`, `del`, `mod`, `eq`. A `field` with no marks is shown as code; one with marks (``"`id`, `title` 외 3개"``) as written; a renamed field is `{"old": "start_time", "new": "starts_at"}`, shown as 「`old` → `new`」. `type` is shown as code, or `null`. |
| `logs` | `rows: [{branch, event, change, a: {emit, text}, b: {emit, text}}]` | The log rows and their legend. |
| `cost` | `label, a: {value, ratio}, b: {value, ratio}` | Bars; `ratio` is 0–100. |
| `table` | `head, rows, cmp, fold, head_last` | `head`: a header key (below) or a list of texts. `rows`: lists of texts, one per header cell. `cmp`: the AS-IS/TO-BE table style. `fold`: the summary text, or `null` to leave it open; the script adds 「(n행)」. `head_last`: only with `head: "user_action"`, below. |
| `details` | `summary, blocks` | A folded group (「payload 전문」, 「모델 코드 전후」). |
| `p`, `note`, `src` | `text` | A paragraph, a `.note`, a `.src` line. |
| `missing` | `text` | 「실물 없음: 」 + text, for a screen panel with no capture on either side. |
| `list` | `items: [text]` | |
| `h3` | `text`, `id` | `id` is optional; one that the page gives itself (`order`, `scope`, `s1-p4`) is refused. |
| `stage` | as in `stages` | A screen stage outside a scenario. |

Header keys give the fixed headers in the edition's language: `api_fields` (필드, AS-IS, TO-BE, 시맨틱 변경), `data_fields` (테이블과 필드, AS-IS, TO-BE, 근거), `inputs` (입력과 상태, AS-IS, TO-BE, 근거), `links` (번호, 무엇이 오가나, 인증, 근거), `user_ac` (이슈 AC와 사용자 행동, AS-IS, TO-BE, 맡은 PR), `user_action` (사용자 행동, AS-IS, TO-BE, then the shipping unit given as `head_last`), `runs` (회차, 커밋, 확인한 것, 결과), `call_sites` (호출하는 곳, 파일, 읽는 필드 / Caller, File, Fields read: the API section's list of call sites). `call_sites` does not start with 「호출처」 / "Consumer" on purpose: structure_lint.py takes any table with that header for the compatibility table and checks its second column for 예/아니오.

`head_last` is a field of the table block, next to `head`: `{"type": "table", "head": "user_action", "head_last": "작업 트리 커밋", "rows": [["목록을 지운다", "없음", "「지우기」를 한 번 더 눌러야 지워진다", "포함"]], "cmp": true, "fold": null}`.

A renamed field in a `cmp` table is one object `{"old": "start_time", "new": "starts_at"}` that takes the place of the AS-IS and TO-BE cells; the first cell (what the row is about) stays. It spans both columns as 「`old` → `new`」 and counts as two cells when the row is matched against the header: `["시작 시각", {"old": "start_time", "new": "starts_at"}, "의미는 같다"]` under a four-column header.

## Stages

| Field | Type | Notes |
|---|---|---|
| `title` | text | Which screen. |
| `wide` | boolean, optional | Web capture (no device frame). |
| `a`, `b` | `{src, w, h, alt, marks}` or `null` | `src` is the image path (PNG, or WebP as the captures in examples/example-todo) relative to doc.json; `alt` is what is visible, and the script puts 「AS-IS. 」 or 「TO-BE. 」 before it. `marks`: `[{x, y, w, h, n, out, left}]`, the box in percent; `out` is `null` (number inside the box), `"down"` (hung below it), or `"up"` (above it); `left: true` aligns the number to the box's left edge. `null` on one side makes a solo stage and needs `missing`. A two-sided stage needs at least one box across the two captures; a change on one side only (added or removed) is boxed on that side only. |
| `missing` | text or `null` | The reason one side has no artifact. |
| `offs` | text or `null` | Why the two captures look misaligned. |
| `capnote` | text | 「mock 응답」 or 「실제 서버(mock 아님)」. |
| `callouts` | `[{n, side, a, b}]` | One per number, 1..k in order. `side`: `both`, `a`, `b`; the box `n` must be on the capture(s) `side` names. With `side` `a` or `b`, the other text is `null` or left out. Every box has a callout. |
| `same` | boolean, optional | `true` for two identical captures shown as evidence of 「같음」: no `marks`, no `callouts`, and the notes show 「두 캡처가 같다.」 (The two captures are the same.) then `note`. The stage gets the class `same`, and structure_lint.py does not ask it for boxes. |
| `note` | text or `null` | |
| `labels` | `[a, b]` or `null`, optional | Two texts that replace 「AS-IS」 and 「TO-BE」 everywhere in this stage: both figure captions, both ends of the slider and its `aria-label`, both labels of each callout, the `alt` prefixes, and the side named in `missing`. For a stage whose two sides are the new version at two moments ([screens.md](screens.md): 「옛 화면이 고치기 전」, 「고친 뒤」); the dashed and solid styles stay. |

## `base`, `chain`, `sections`, `compat`

- `base`: `{rows: [[kind, repo, commit, note]], runs: [[n, commit, what, result]]}`. `n` is the run number, `1` or `"1"`. `kind` is `asis`, `tobe`, or `capture` (the fixed labels), or any other text shown as written (「캡처 AS-IS 쪽」, 「박스」). A commit (here, in `runs`, and in `order`) that is a bare sha is shown as code; anything else is text with marks (``"`8243b68` 화면, 커밋 전 서버"``, 「커밋 전」, 「둘 다」). A `tobe` row's commit also appears next to that repo's tag in the header (the repo cell must match the name in `repos`), so a reviewer sees which head the page describes. `runs` is empty with fewer than two runs. An optional `note` (text) is a `.note` under the tables.
- `chain`: `{lead, branches: [{label, nodes}]}`, one to three branches. With one branch its `label` is `null`; with two or more every branch has a `label` (shown as 「갈래 n: <label>」). A node: `{layer, claim, where, ev, mark, focal, cross}`; `layer` is the node's bold name (text), `mark` is `add`, `del`, `mod`, or `null`, `ev` is a list of `file:line`; an entry with no marks is shown as code, one with marks as written (``"AS-IS `static/index.html:76`"``). A node with a `mark` needs `ev` or 「추정:」 in its claim, except a `focal` node with no `ev` (the user outcome): it is drawn without a marker, as the template draws it. One or two nodes over the whole path are `focal`.
- `sections`: `[{layer, lead, blocks}]`, `layer` one of `data`, `api`, `behavior`, `screen`, `user`. The h2 comes from `layer` and carries it as its id, so `[API 스펙](#api)` links to it; the compatibility h2 is `#compat`. A `stage` block in a section gets the id `stage-<n>`.
- `compat`: `{lead, rows, reach, partial}`. A row: `{consumer, breaks, until, loses, counts_as, old, when, safe}`. `until` names what ends an `upd` row: `reload`, `restart`, `update`, `expire`, `deploy_end`; `null` otherwise. `loses` is `true` on an `upd` row that loses a value for good before it ends ([compatibility.md](compatibility.md), "The table and the badge"), and left out otherwise. The script prints the rows worst first (`yes`, `ord`, `upd`, `unverified`, `no`, `na`), equal ones in your order. `reach` is the line 「찾아본 범위」 under the table: `{what, found, followed, left}`, two counts and two texts, `left` `null` or left out only when `followed` equals `found` ([compatibility.md](compatibility.md), "Callers in this repo"). `partial` is the 「부분 배포 상태」 note, or `null`. With the badge `no` the section comes last, and a table of more than four rows is folded (「호출처별 표 (n행)」); with any other badge it comes right after the question cards and stays open, since the breaking rows are what the reader came for.
