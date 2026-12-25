---
name: asis-tobe
description: Turns one change (a PR, a branch, an uncommitted working tree, a bundle of PRs across several repos, or an issue) into one HTML page. Each layer (data, API payload, server behavior, screen, user outcome) shows AS-IS and TO-BE side by side, and a causal chain links the layers. Follow this skill even when not invoked by name for Korean requests like "AS-IS TO-BE 정리해줘", "이 PR 이 화면에 뭘 바꾸는지", "서버 바꾸면 앱에 어떤 영향", "payload 가 어떻게 바뀌고 그래서 뭐가 달라지는지", "ERD 전후 비교", "변경 전후 비교 문서", "PR 본문에 전후 비교 넣어줘". Use it too when a PR changes both server and screen and reviewers or planners need a before/after comparison before it goes up. It gives a per-layer comparison, the causality between layers, and the rollout order. It is not an exhaustive risk hunt, a narrative walk through the code, or a single structure diagram.
user-invocable: true
---

# AS-IS / TO-BE

Find the layers a change touches. Put AS-IS and TO-BE side by side for each. Link the layers with arrows that carry evidence: "this field is dropped, so this response changes, so this disappears from (or appears on) this screen." If code changes but what the user sees stays the same, saying so is the conclusion. Do not invent changes.

`<skill>` in the commands below is this skill's base directory, the folder that holds this `SKILL.md`. A user-level install puts it at `~/.claude/skills/asis-tobe`, a project-level one at `<project>/.claude/skills/asis-tobe`. Replace it with the real path before running a command.

## Principles

1. **Side by side.** AS-IS left, TO-BE right. Only a capture or a diagram too wide for half the page stacks, AS-IS above TO-BE, and the scripts decide that.
2. **Compare real artifacts.** Payloads per 「실물 고르는 순서」 ([references/layers.md](references/layers.md), "API spec"), screens from real screenshots, schemas from real migration and model diffs. Without the real thing: 「실물 없음: <이유>」 ("no real artifact: <reason>"). Hand-made examples: 「예시(손으로 만듦)」 ("example (hand-made)").
3. **Draw only changed layers.** A layer is changed when what it compares comes out different, not when a file assigned to it was edited. A screen nobody touched that now shows an error, or no longer gets a reply, is changed. An unchanged layer gets 「변경 없음」 ("no change") plus one line of evidence. No empty tables.
4. **Every arrow has evidence.** A `file:line` or a commit per link of the impact path. Without evidence, mark it 「추정:」 ("estimate:").
5. **Say who still uses the old spec.** Whatever keeps running old code after this ships: app builds already in the store, browser tabs still open on the old page, other services, other call sites such as an admin tool or a bot. This decides merge and rollout order.
6. **Decision first.** Most readers open the page to decide one thing: can this be merged as it is. The first line answers it (step 6), and the first screen alone must support that answer. What you know is written as an answer, never as a question to the reader. The parts of the first screen and their limits: [references/document.md](references/document.md) ("Summary cards", "Question cards"). Say each fact once. A sentence already in the conclusion or the warning is not repeated in the lead, the question cards, or a scenario. Everything below is evidence. Fold long payloads and exhaustive tables into `<details>`; do not delete them. No introduction, progress narrative, or closing remarks.
7. **Layout is content.** At 420px width the page must not scroll horizontally (only tables may). Body width capped at 880px; only tables and side-by-side comparisons use full width. `code` inside tables only for identifiers; only file paths and identifiers are monospace, Korean descriptions never. Sentences around 70 characters, modifiers cut. Two color schemes switched by a toggle above the title: default Dusk, beige (AS-IS) and slate blue (TO-BE); Bloom, pink (AS-IS) and mint (TO-BE). Do not follow the system dark-mode setting. Dashed and solid lines always accompany color. In-line code highlights use the light `--a-mark`, `--b-mark`, not the dark chip colors. Render once in each scheme and once at 420px.
8. **Industry terms, explained once.** Use words developers, QA, and planners understand immediately. In the Korean document use 레이어, 필드, API 스펙, 호출처, deprecated, breaking change, mock 응답, with a plain explanation in parentheses on first use only (e.g. codegen(서버 스펙으로 자동 생성한 타입 파일) — "type files auto-generated from the server spec"). For internal jargon (「AC」, made-up screen nicknames), state what it is on first use. Glossary: [references/terms.md](references/terms.md). If a term blocks you, read it there; do not skip the step.

## Layers

| Layer | What to compare | Where the real artifact comes from |
|---|---|---|
| Data (데이터) | Tables, fields, types, enums, constraints, indexes. An entity diagram of only the changed entities, and the model code | Migrations, ORM schema (prisma etc.), DDL diff |
| API spec (API 스펙) | Request and response payloads, events, codegen types. Per-field additions, removals, type changes, semantic changes | OpenAPI diff, response DTOs, test fixtures |
| Behavior (동작) | The result the server and client produce for the same input | Test assertion diff, state transition code |
| Screen (화면) | Two captures of the screen in the same state | The project's screenshot tool ([references/adapters.md](references/adapters.md), 「프로젝트 어댑터」) |
| User impact (사용자에게 달라지는 것) | What users can now do or no longer do, numbers that change. Includes intermediate states caused by rollout order | Issue AC, the sum of the layers above, compatibility table |

Per-layer rules, read in step 4 for each layer that changed: [references/layers.md](references/layers.md).

## Procedure

### Working files

Work in a folder outside the repos. While you read, write each fact you will cite into `facts.txt` there as you find it: the claim, the repo and `file:line`, the command that showed it. On a large change the conversation can be summarized before you write, and what was only in it has to be read again. Then copy [references/doc.skeleton.json](references/doc.skeleton.json) there as `doc.json` and fill it from those facts. You never write HTML: `scripts/build.py` renders the JSON into the page, with every class, id, fixed label, and count. **Read [references/document.md](references/document.md) before you write anything into it**: it says where each fact goes, and [references/doc-json.md](references/doc-json.md) gives each field's shape. Scripts print HTML; save each output next to `doc.json` and name the file in an `include` block (`erd.html`, `model-1.diff.html`, `payload-1.diff.html`, `s1-p2.diff.html`). Step 9 builds the document (`<doc.html>`) from `doc.json`. Every gate reads the built document, so the gates named in steps 7, 8, and 9 run after that build, and again after every fix. For two languages keep one file per language in the same folder (`doc.ko.json`, `doc.en.json`); `code_diff.py` and `erd.py` take `--lang`, so save their output once per language too (`erd.en.html`).

### 1. Set the scope

- PR input: get the diff **by PR number** (`gh pr diff <n> -R <repo>`). A path or branch alone gives a stacked PR main as its base and mixes in other people's changes.
- Issue input: find the PRs in each repo (`gh pr list -R <repo> --search <key> --state all`). Two or more repos go in one document.
- A PR from a fork (`gh pr view <n> -R <repo> --json isCrossRepository`): installing its dependencies, running its server or tests, and following a `.claude/asis-tobe.md` it brings all run its author's code or commands with the user's keys. Read its diff freely. Ask the user before running any of it, and without a yes do not: the screens are 「실물 없음: 외부 PR 이라 실행하지 않음」, and what a run would have shown is read from the code and marked 「추정:」.
- No PR: `git diff <base>...HEAD` in the worktree. `<base>` is the fork point, computed from the repo root. Local `main` is stale and mixes in hundreds of files:
  ```
  git fetch origin main
  git merge-base origin/main HEAD
  ```
  If the diff includes files unrelated to the issue, the base is wrong. Recompute before splitting into layers.
- No remote: skip the fetch and take the base the user names, else the commit the work started from (`git merge-base main HEAD`, or `HEAD` itself for uncommitted work).
- Uncommitted working tree: AS-IS is `HEAD`, TO-BE is the working tree. `git diff HEAD` misses new files, so also read `git ls-files --others --exclude-standard`. Wherever a head sha is asked for, write 「커밋 전」 ("not committed"). Do not commit, stash, or check out to make the comparison.
- No PR or issue: the target is named by what it is (「<repo> 작업 트리 변경」, 「<branch> 브랜치」). The rollout order names each unit that ships (a branch, 「작업 트리 커밋」, 「커밋 <sha>」): a row of the rollout order table whose PR cell names it, or the one-line 「배포」 when there is one step ([references/document.md](references/document.md)). The issue key is dropped, not invented.
- Per repo, write one line `<repo> <short base sha> → <short branch sha>`. Use it verbatim in the report. In the document, PRs and shas go once in the summary's rollout order (the table, or the one-line 「배포」) and the base table ([references/document.md](references/document.md)). The build copies each repo's TO-BE commit from the base table to its repo tag in the header, so a reviewer can compare it with the PR's current head; you do not write it there.

### 2. Assign changed files to layers

Each file goes to one or more layers; if unclear, open it. Test files are not assigned; they are evidence for the Behavior (동작) layer. This table decides which layers you examine. A layer gets a section only if what it compares changed (principle 3): step 3 can find Screen unchanged though its files were edited. The table is working material and is not printed in the document.

### 3. First decide whether the screen actually changes

Even if screen code changed, ask before capturing: **is the changed branch reachable with current data?** Pick one value the branch depends on and find whether the server actually produces it.

```
# Example: removed the branch where the app showed a 「품절」 (“sold out”) badge when stockState === 'SOLD_OUT'
git -C <server repo> grep -n "SOLD_OUT" -- <source files>      # does the server put this value in a response anywhere?
git -C <app repo> grep -n "stockState" -- <generated types>   # values the generated type allows
```

No server code setting the value (only type or enum definitions) means unreachable, even if the generated type allows it. Record the `file:line` as the evidence for 「변경 없음」.

If only the place that computes a value moves (e.g. the server's `ERROR` is now computed by the app as `lastError`), put both formulas side by side with their `file:line`. Same value for the same input: same screen. Different: find one input that yields a different value and capture that state.

- Reachable: capture in step 4.
- Unreachable: the Screen layer is unchanged, though its code changed. It gets no section and its pill is off. Its line under 「변경 없는 레이어」 is 「화면: 현재 데이터로는 변경 없음. <이유와 근거>」 ("Screen: no change with current data. <reason and evidence>"). The scenario's screen cell stays 「같음」. After its line of evidence, the panel names the state no data reaches in one 「실물 없음」 line and shows its old appearance via the test strings whose assertions checked that state, or the rendering code's `file:line` when no test did. If confirmation is needed, capture one representative scenario and show sameness with md5. When another changed branch is reachable, the layer is changed, and this judgment is a line in its section.
- Unsure: capture.

### 4. Collect real artifacts per layer

**For each changed layer, read its section in [references/layers.md](references/layers.md) first.** It says what to collect, from which source, and with which script.

- **Data**: an entity diagram of the changed entities (`scripts/erd.py`), the model code before and after (`scripts/code_diff.py`), and a field table.
- **API spec**: the payload before and after (`scripts/code_diff.py`), a per-field table with the semantic change, and the call sites. Call sites include the released version: `git grep -n <field> <sha>` on the code already in users' hands ([references/adapters.md](references/adapters.md), "Finding the released version"). Its result decides the badge and the rollout order.
- **Behavior**: `입력·상태 | AS-IS | TO-BE | 근거(테스트 이름)` (input/state | AS-IS | TO-BE | evidence (test name)). When the change adds, removes, or rewires a part that runs on its own (a service, a function, a scheduled job, a queue, a database server, an outside account), also the topology of the parts involved, before and after (`scripts/topology.py`).
- **Screen**: **read [references/screens.md](references/screens.md) ("Capture") before capturing.** Skip capturing only when the platform cannot be captured (e.g. native) or step 3 found the branch unreachable; then write 「실물 없음: <이유>」 plus test assertion strings. If unsure, capture. Decide the badge (step 6) before you take the two builds apart: a badge that is not 「호환」 needs its broken state captured too. Keep the builds and the seeded copies of the data until step 10 has re-measured what it needs; the servers themselves can be stopped and started again.

A server you start to measure gets a port nothing uses and its own copy of the data. Before the first request, check that the only listener on that port is the process you started (`lsof -nP -iTCP:<port> -sTCP:LISTEN`): on a taken port your test writes go to another program on the user's machine.

Scripts print HTML. Save each output to a file next to your `doc.json` and name it in an `include` block; the build pulls the files in (step 9). Never paste script output into the JSON, and never write a diff or a diagram by hand: you give `erd.py` and `topology.py` names and relations, never coordinates. A figure neither script draws (a flow of steps, a sequence, a state machine) is a table.

### 4b. Fill the scenario rail

**Read [references/scenario-rail.md](references/scenario-rail.md) before filling 「시나리오별 전후」.** A scenario is one thing one actor goes through once, or one event; three per document at most, and one when a single flow changes. Each has six cells in a fixed order (준비, 요청, 응답, 화면, 로그, 결과) and a head block. Never reorder or drop a cell: a cell that did not change says 「같음」 with its evidence, and one that does not apply says 「해당 없음. <이유>」. `structure_lint.py` (step 9) checks the shape: the six cells and their ids, the changed-cell count, the chips. Cell names for other domains are in [references/domains.md](references/domains.md); only web and app development has been validated with a real document.

### 5. Link the impact path

One line at a time, in layer-table order. Each line starts with what the previous line ended on: the field, call, or screen the reader just met. It ends with the new fact, because the reader takes the end of a line as its point (Gopen and Swan, "The Science of Scientific Writing", topic and stress positions). The same holds for scenario cells and `.lead` lines: put the consequence at the end of the sentence, not in a trailing clause after it. A hypothetical example of the format:

```
[데이터] orders.status enum 에 PARTIALLY_REFUNDED 추가 (migrations/20261101_x.sql)
  → [API 스펙] GET /orders/{id} 의 status 가 새 값을 낼 수 있다 (openapi.yaml +1줄)
  → [화면] 주문 상세 배지에 「부분 환불」 (order-badge.tsx:40)
  → [사용자] 부분 환불 주문이 「환불 완료」로 잘못 보이지 않는다
```

Branches get separate lines. If the screen does not change, the path ends at API spec or Behavior, and user impact comes from the compatibility table. A branch that would only retell a row of that table is left out.

Each line is a node of `chain` in `doc.json` ([references/doc-json.md](references/doc-json.md)): its layer, a one-sentence claim, the repo and module (`where`), and the evidence (`ev`).
- **Subtract first.** Consecutive nodes in the same repo and layer merge into one node with several evidence entries. 7 nodes or fewer; if more, split by repo.
- **1–2 focal points.** `focal` only on the breaking link or the result the user sees.
- **Boundaries.** `cross` when the next node crosses a repo or network boundary.
- **Changes.** `mark` is `add`, `del`, or `mod`. A pass-through node gets none.

### 6. Compatibility and merge/rollout order

**Read [references/compatibility.md](references/compatibility.md) before filling the compatibility table.** When the Data or API spec layer changed, first name the change phase: expand, migrate, contract, or a swap that does expand and contract in one release ("Change phase"). Each has a usual verdict, so a badge that disagrees with it sends you back to the rows. A changed path that runs only under a flag is judged with the flag on, and turning it on is a rollout step of its own ("Behind a flag"). One row per call site of what this change touches: `호출처 | 깨질 수 있나(예/순서를 어기면/새로고침 전까지/아니오) | 깨지는 조건 | 안전해지는 시점 | 옛 방식 사용(근거)` (call site | can it break (yes / if order is violated / until refreshed / no) | breaking condition | when it becomes safe | uses the old contract (evidence)). Hunting for other risks is a separate review, not this document.

One summary badge, the worst row:

1. `.brk yes` (breaking change). An old call site stays broken whatever order you ship in.
2. `.brk ord` (「배포 순서를 어기면 깨짐」, "breaks if rollout order is violated"). An order of merges and deploys avoids it, and every state that order passes through is checked, or named as the premise.
3. `.brk upd` (「새로고침 전까지 깨짐」, "broken until refreshed"). An old consumer already running is broken only until it is refreshed. When a value is lost for good in that time, the badge says so instead: 「옛 버전에서 값이 사라짐」 (`loses` in the reference).
4. `.brk no` (「호환」, "compatible"). Breaks in no order. Never with a consumer outside the repo you could not look at when this change removes, narrows, or redefines something it might use: that is `yes`, judged by the contract, with a 「리포 밖 호출처」 warning ("Consumers you could not look at" in the reference, which has two exceptions).

Six questions are asked of every change, whatever the consumer. The reference has the rule for each, and for each kind of consumer (a page the server serves, an installed app, nothing released yet).

- Who in this repo runs into what is now refused? A new check, limit, required argument, or removed value can stop any caller, not only those the change edited. List every path to the refusal with the line that gives it what is asked for: one run (a request, a job, a command) can hold a path that has it and one that has not.
- What does the old consumer read? A released version that reads a removed or changed field breaks when the server ships first.
- What does it send? A request the new server now rejects breaks it. So does a request the server accepts while clearing a field the old consumer has never heard of: 200, and the data is gone.
- What does old server code do while it still runs beside the new one? During a rolling deploy it reads and writes the migrated data, a value it edits after a fill copied it stays only in the old column, and a record it saves whole loses the new field. How the service is deployed: [references/adapters.md](references/adapters.md), "Deploy method". When every safe order first stops old instances that the usual deploy keeps running, shipping needs downtime, and the summary says so.
- What did old code leave behind? Jobs already queued, cache entries, sessions, client-stored state in the old shape are read by new code.
- What does a new client meet on an old server? A page served by a new instance can call an old one during a rolling deploy, and a client that adopted the new contract breaks if the server is rolled back.

`yes`, `ord`, or `upd`: write that one breakage in the `.warn` block under the summary conclusion (rules in [references/document.md](references/document.md)). Under `ord`, what still breaks with the order kept goes there too. Data that shipping itself loses or hides gets a second `.warn`, labelled 「기존 데이터」, whatever the badge.

Whatever the badge, state whether shipping can be undone. Judge it once the new code is in production and in use: the deploy and any migration that runs with it are done, people have written with the new version, and no later rollout step has run (a migration whose row comes after the deploy is such a step). Can the previous version run again on the same data, and against the other services as this rollout leaves them? When a step up to this moment changes such a service and you cannot read its repo, the label is 「되돌리기 확인하지 못함」. 「가능」 means the previous version starts on the data as it is after shipping, shows the records users wrote since, and leaves what it does not know where it is. A value it has never heard of (a new field, a new kind of record kept in a table of its own) is not shown while it runs. That is the feature being gone, which every rollback means, and it is still 「가능」; the body says what is not shown, that it stays stored and returns when this version is put back, and what records written meanwhile will lack. 「배포만 되돌리면 안 됨」 ("redeploying the previous version is not enough", `no`) is one of three cases. The body says which, and what else going back takes; when nothing brings it back, it says that:

- The previous version does not start, or its requests fail, on that data: a column it reads or writes is gone or renamed, a column it never fills is now required, values were converted, or what the new version stored or queued is something it cannot read (an enum member it does not know, a job with a renamed key).
- It starts, but records it used to show now live in a store it never opens, so everything written since is out of sight. The body says the data stays intact and returns when this version is put back.
- It runs and destroys what it does not know: its save, in the page or in the server, writes the whole record back and the new field is gone, or a job of its own deletes rows it cannot read. Read the previous version's write path for this. The body says what is lost.

When you ran both versions, also open a copy of the migrated data with the AS-IS binary: see whether it starts and reads, then add one record with it and edit one that was there, and read the stored data back to see what each save left. What it did decides the label. When you could only read, the migration and the previous version's read and write paths decide: a rebuilt table, a column that version uses dropped or renamed, or values converted means redeploying is not enough. A down migration does not change the label: it is the way back, and the body names it with what running it loses. A migration that only adds needs no down migration for 「가능」 when the previous version can still write (nothing it leaves out was made required, unique, or checked) and starts on a database that holds a migration it does not know, which some migration tools refuse. Write the result in the summary's rollback block, labelled 「되돌리기 가능」, 「배포만 되돌리면 안 됨」, or 「되돌리기 확인하지 못함」. When a later step of the same rollout changes the answer (a cleanup that deletes the old data, a client release that needs the new API), do not fold the two moments into one label: the first keeps its own, and the step after which it changes goes in `rollback.later`. Use plain words: what going back means and what the way back is (a backup taken before the deploy, which loses what was written after it: say so). The error text goes after it.

Then number the merge and rollout order: per PR, what must be finished first (「없음」, 「1 머지」), plus one line on the partial rollout state, in the `.note` under the compatibility table: what happens when only one side has shipped, including the reverse order. **Write the safest order the pieces of this change allow**, not the one it arrived in. A piece that can ship apart (a removal, a dependency bump, a migration that can wait) gets a row of its own when that avoids an outage or a loss of existing data. The badge, the conclusion, 「사용자에게 달라지는 것」, the warning, and the rollback describe this commit, shipped in that order. When the commit has to change first (the next answer is `no`), they describe it as it is, and only the rows of the order are for the commit after the edit, with 「커밋 전」 in place of its sha; the build says so over both tables. One sentence of the rollback says what the edit changes about going back. Any other order that needs new code stays out of the table; the merge line or the note under the table names it.

Last, answer the question the page opens with, **can this be merged as it is** (`summary.merge`; when nothing is left to merge, can it ship as it is). With several PRs the answer is for merging them in the order of the table. Where merging does not deploy, or nothing says whether it does, it is whether the change may join the next release, and what has to come before the deploy and is not part of this change (a drain, a stop, another server's deploy) comes before the merge. Take the first that holds:

1. `no`, 「이대로 머지하면 안 된다」. The commit has to change, for one of these reasons:
   - Something stays broken after the rollout, when every open page, process, and cache entry is fresh, and an edit prevents it. An edit that gives up what the change is for does not count: a removal that only users outside still need is `after`, until they move or its announced date passes.
   - With the order kept, the new code or its migration still loses data it was not meant to delete (the server clears a field the request left out).
   - A piece sits in the wrong release, or has to come out and ship later because shipping it together causes an outage or loses data people already had.
   - A test that passed on AS-IS fails.

   The text names the edit the merge waits for, and what breaks when this commit goes in as it is. An edit you tried on a copy is written as it ran, here and wherever the page names it (`zone || 'UTC'`, not "pass the zone"): its shorter form is another edit, and may fail for the rows that have no value.
2. `after`, 「머지 전에 할 일이 있다」. The commit can stay, but something comes before it: an earlier row of the order, the test of the unverified premise, the answer of an outside consumer's owner, an hour when the service may stop. The text names it, and what happens without it.
3. `go`, 「이대로 머지해도 된다」. Nothing comes first. The text says why, then what merging accepts (an open page that fails until it is reloaded, a value of the new feature lost while the deploy runs) or the later row nobody may skip (a migration a person runs). Behind a flag that ships off the answer is for the merge alone: `go` unless a premise is open, and the text names what comes before the flag is turned on.

It is your judgement, made from rows and evidence that are on the page. The build refuses `go` over a badge of breaking change (a flag that ships off aside), a premise, a stop of the service, or a first step that is not the change itself; `no` while the order still ships the commit as it is; and any other answer for a committed change whose order ships an edit still to be made.

### 7. Mark the changed spots on screens

**Read [references/screens.md](references/screens.md) ("Stage layout", "Boxes") before this step.** Every screenshot pair gets boxes on the changed spots; never leave just the picture. Coordinates: `python3 -I <skill>/scripts/diff_boxes.py <ASIS.png> <TOBE.png>` (same scenario, same viewport width). One side only or no capture: that side `null` with `missing`, or a `missing` block in the panel; no script.

Gate, run on the built document (step 9) for every document, with or without screen pairs:

```
NODE_PATH=<node_modules containing puppeteer-core> node <skill>/scripts/render_check.mjs <doc.html> <out-dir>
```

`NODE_PATH` is a `node_modules` that contains `puppeteer-core`; the script drives the system Chrome. The project's adapter note names it ([references/adapters.md](references/adapters.md)). The output also reports `foldedHeight`, the page height at 1280px before anything is opened. The limit is about 3,000px times the number of scenarios plus one; the summary and the layer sections count as the one more. Past it, fold more or drop a stage that repeats another. If everything still open is something a rule keeps open, leave it and say so in the report. Finish only when `outside` (boxes or their numbers outside the image in that `.shot`), `overflowX` (horizontal scroll at that width), and `consoleErrors` (script error or broken image path) are all empty arrays and `cutTables` (tables with a cell that runs past the edge of its box on a phone; shorten the identifier in it) is 0. Then open `render.pair<N>.png`. If a box border touches text, widen it. If a number covers text, hang it outside with `out` ([references/screens.md](references/screens.md)).

### 8. Produce per language

- Output language follows the request; unspecified means a single Korean document. Two or more languages: one file each (`asis-tobe.ko.html`, `asis-tobe.en.html`).
- Capture screenshots in that edition's locale; no en screens in the ko edition. On-screen text quoted in callouts is that language's actual screen text.
- Follow that language's editing procedure in [references/terms.md](references/terms.md). The English edition is rewritten as English technical writing, not translated.
- Gate per edition, on the built document (step 9): `python3 -I <skill>/scripts/text_lint.py <doc.html>`. Judge each finding: fix it, or keep the wording when the screen or the code itself uses that word, and name what you kept in the report. It looks for modifiers, long sentences, long parentheticals, overused emphasis, mixed terms for one concept (`term-mix`), translationese (`transl`, ko only), and Hangul left in the English edition. Criteria: 「줄바꿈과 꾸밈말」 ("Line breaks and modifiers") in [references/terms.md](references/terms.md). `cell` and `dense` findings map to rules in [references/document.md](references/document.md).
- Cross-check editions: number of summary items, order steps, table rows, box numbers.

### 9. Produce the document

- **Finish the facts.** Fill `doc.json` by [references/document.md](references/document.md): the scenarios, the layer sections, and the screen stages, then the header, the question cards, the base table, and the summary, its merge line last. Replace every `{{…}}` hint. Fixed labels are not yours to write: `lang` picks them.
- **Build.** `python3 -I <skill>/scripts/build.py doc.json --out <doc.html>`. It checks the JSON against [references/doc-json.md](references/doc-json.md) and names every field that does not fit, then renders the page, computes what is derived (the badge from the compatibility rows, the line under the merge line, the layer pills, the scenario tallies, the scope line's marked counts), pulls in the include files (step 4), and puts every screenshot inside the HTML. The result is one file that still opens after being sent anywhere. Build before the gates of steps 7 and 8: they read the built document. To fix something, edit `doc.json` and build again; never edit the built file. A line that starts with `render.py: note:` stops nothing: read it, and fix what it names.
- Save location: the project's documentation rules or its adapter note if any (e.g. `docs/<repo>/<YYYYMMDD>_<slug>/asis-tobe.html` plus an index update). Otherwise `~/Downloads/asis-tobe-<slug>.html`. Report the absolute path. Keep `doc.json`, the included files, and the PNGs in your work folder (the markdown edition needs the PNGs); do not leave them next to the document.
- Gate: `python3 -I <skill>/scripts/structure_lint.py <doc.html>`. It reads the structure, not the facts: placeholders left in, a scenario without its six cells, a changed-cell count that does not match the rail, a merge line that contradicts the badge, a badge that is not the worst row of the compatibility table, a box number without its callout, scope-line counts that differ from the page, marked items with nothing said about whether one would change the merge line. Finish only when every count is 0. Until step 10 the scope line says 「문장을 코드와 다시 대조하지 않음」, which is true at that point; step 10 replaces it with the numbers.
- On request, a markdown edition for the PR body (see document.md).

### 10. Verify the facts before reporting

A document that passes `structure_lint`, `text_lint`, and `render_check` can still state a wrong sha, count, or boundary: those gates do not read facts. Check your own draft the way Chain-of-Verification does (Dhuliawala et al., arXiv 2309.11495). List the checkable claims. Answer each one again from the source without looking at the draft. Then fix the draft where the two differ.

1. **List the claims.** Go through the summary cards, the warning block, the rollout table, and the compatibility table. The conclusion and each row of 「사용자에게 달라지는 것」 are claims too: what would have to be true for that sentence to hold? Collect every claim of these kinds: a sha or PR number, a count (「+13줄」, 「6개 빌드 중 3개」), a time, a boundary (「<sha> 이후 빌드부터」, 「1.0.1 부터」), a 「0건」 / 「같음」 / 「읽지 않는다」 / 「…뿐이다」, a `file:line` reference, a quoted test name or on-screen text. Usually 10 to 20 claims.
2. **Re-run, do not recall.** Start with the references: `python3 -I <skill>/scripts/evidence_check.py <doc.html> --repo <path>@<TO-BE>..<AS-IS>`, one `--repo` per repo, `WORKTREE` as TO-BE for uncommitted work. It reports every `file:line` and sha on the page that does not exist. It cannot tell whether a line supports its claim; the re-runs do that. For each claim run the command that produces it again (`gh pr view`, `gh pr diff --stat`, `git show <sha>:<path>`, `git grep -n <field> <sha>`; with no PR, `git diff --stat <base>`, `git ls-files --others`) and read the output. A claim you measured by running the software (a response, a row count, a restart) is measured again. First confirm that what you measure is what you name: the process listening on the port (its PID: `lsof -nP -iTCP:<port> -sTCP:LISTEN`), that binary's checksum, and the data store it has open (`lsof -p <PID>`). A server that opens its store for each request shows nothing there; read where it points from its arguments or from the one variable the code reads instead (`ps eww -o command= -p <PID> | tr ' ' '\n' | grep '^DB='`; never the whole environment, which also holds keys), and for an interpreted app take the checksum of its source files. A server you thought you stopped answers with old data and looks like a finding. Requests that write change what you measure. Re-measure against a fresh copy of the data taken before the first measurement, not the store the first run already wrote to. Notes and memory from earlier steps are not evidence here: the wrong value is usually already in them. If you can start a subagent, hand it only the claim list and the repo paths, not the draft and not your notes, and let it answer each claim by running the command; then compare its answers with the draft yourself. An answer cannot copy a wrong value it never saw (the paper's factored variant). A 「0건」 needs a search that ran. So does 「…뿐이다」: look for another one by what it does (the field it writes, the endpoint it calls), not by the name you already have. Check the command's exit status and quote its pattern: a search that failed (a shell glob error, a wrong path) prints nothing too.
3. **Boundaries need both sides.** 「<sha> 부터 그린다」 is confirmed only by two outputs: the first sha that does it and the build just before it that does not. With N released builds, record the result per build (a row each), not a summary sentence written from memory. An unverified boundary is 「추정:」.
4. **Try to break each reassurance.** Take every sentence on the first screen, every 「아니오」 row you did not judge by the contract, and every 「지금」 cell that says something stays the same, keeps working, loses nothing, or can be undone. Look for the case where it is false: the deploy window, old with new in both directions; another way in (an older API version, an old SDK, an admin tool, a job); what the same run does outside the block that makes it safe, in the handler and in whatever called it; a record made between two steps; a value right at the limit. Found one: write the exception into the sentence (「불러올 수 있다. 다만 예전 API 로는 읽지 못한다」), or narrow it to what you checked. In a table cell, narrow the claim and put the exception in the line under the table. The counts in `compat.reach` are claims too: a place you did not read is in `left`.
5. **Follow each newly written value to its other readers.** For every value this change starts writing or stops writing, find the flows that copy, restore, revert, duplicate, export, or delete the owning record, and the update requests an old consumer still sends for it (step 6). Start from the entry points (routes, commands, jobs): the words alone match unrelated code (a `restore` constructor, a `Duplicate` error). State in one line whether each flow carries the value (e.g. 「버전 되돌리기는 이 필드를 되돌리지 않는다. <file:line>」). A project with no such flow at all gets one line saying so with the 0-hit grep. These lines go in a short list (`<ul>`) at the end of the Data section, one flow per item. Not found in the time available: 「확인하지 못함」, not silence.
6. **Turn each open mark over.** Take every item the page marks 「추정:」, 「확인하지 못함」, or 「실물 없음」, except the rollback's own label and a consumer judged by its contract (the warning names it), and the places in `compat.reach.left`, and suppose you knew that it comes out the worse way: a step of the order breaks, a rollback is not enough, a promised change does not happen, a screen called unchanged is broken. Would you then answer step 6 differently, with a stricter answer or with something else to do first? Then the merge waits for it: write it in `summary.premise` by [references/document.md](references/document.md), "Unverified premise". An unknown is not judged more strictly than the same thing known: when you would merge all the same, it is `{"none": …}`, the mark stays in its row, and the merge line says what is then lost and when (「워커가 겹쳐 돌면 그동안 만든 썸네일 일부에 워터마크가 빠진다」). For the rollout order, walk the order you recommend: after each step, which old part meets which new one, and where did you see that pair work? A pair you did not check is a premise, even when the answer would stay the same and no cell says so yet; mark it in its row. What a PR description, a README, or a comment says about another system or about the data in production (「백필은 이미 돌렸다」) is unchecked until you read that system's own code or config, or a vendor's published reference, or saw it run. What this repo itself says about how it is deployed (how many processes run, that the migration runs first) is evidence, not a premise: earlier releases relied on it too. A worry that nothing in the repo points to (another writer to the table, a consumer no file mentions) fits every change: leave it out. The build refuses a page that has marks and says nothing about them.
7. **Stacked PRs.** If a PR's base is another PR's branch, the rollout table says which PR must merge first and into what, even when it is already merged.
8. **Fix and re-gate.** Correct `doc.json`, set `scope.rerun` and `scope.fixed` ([references/document.md](references/document.md), "Scope line"), build again, then rerun step 9's `structure_lint`, step 8's `text_lint`, step 7's `render_check`, and `evidence_check` when a reference changed. Fast path: a change with no released consumer, no counts, and one repo usually has under five claims. Check them and move on.

## Report (보고)

```
AS-IS/TO-BE: <대상>
머지: <이대로 된다 / 먼저 할 일이 있다 / 이대로는 안 된다>. <페이지 첫 줄의 문장>
  <repo> <기준> → <브랜치>
  <repo> <기준> → <브랜치>
바뀐 레이어: … / 변경 없음: <레이어>(<근거>)
문서: <절대 경로>
실물 없는 항목: <있으면 무엇과 이유>
찾은 명령: <어댑터 노트에 없어 직접 찾은 것. 없으면 없음>
배포 순서: 1. … 2. …
검증: 코드와 다시 대조한 문장 <n>개, 그중 고친 것 <n>개(<무엇>)
그대로 둔 지적: <text_lint 지적 중 고치지 않은 것과 이유. 없으면 없음>
돌리지 못한 검사: <네 검사 중 돌지 않은 것과 이유. 없으면 없음>
```

Field names are literal and stay in Korean: `AS-IS/TO-BE:` (target), `머지:` (the merge line: OK as is / something first / not as is, then its sentence), `바뀐 레이어:` (changed layers), `변경 없음:` (unchanged), `문서:` (document), `실물 없는 항목:` (items without a real artifact), `찾은 명령:` (commands you had to find because no adapter note gave them, so the user can save them in one; [references/adapters.md](references/adapters.md)), `배포 순서:` (rollout order), `검증:` (step 10: how many claims you re-ran and what you corrected; if you did not re-run, write 「검증: 문장을 코드와 다시 대조하지 않음」 and why), `그대로 둔 지적:` (findings of `text_lint` you kept, and why), `돌리지 못한 검사:` (which of `structure_lint`, `text_lint`, `evidence_check`, `render_check` did not run, and why). Placeholders: <대상> target, <기준> base, <브랜치> branch, <레이어> layer, <근거> evidence, <절대 경로> absolute path, <있으면 무엇과 이유> what and why, if any. Values follow the conversation language.

## What not to do

- Do not fabricate a plausible payload or screen without a real artifact and present it as TO-BE.
- Do not hunt risk beyond the compatibility table. The 「코드에서 먼저 볼 파일」 card points at where the change is heavy and quotes premises the code states; it does not audit them. Note an unintended change you notice in the 「의도 밖 변경」 ("unintended changes") section and stop there.
- Do not modify code.
- No confidential data (e.g. customer records, real users' personal information) in examples. Use fixture values.

## Project adapters

[references/adapters.md](references/adapters.md) says where a project's screenshot commands, generated-code paths, released-version lookups, deploy method, `NODE_PATH`, and PR image branches come from: the project's adapter note, else what is found in the repo. It also has recipes for EAS apps and hand-deployed web.
