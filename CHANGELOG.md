# Changelog

## 1.1.10 (2026-12-23)

Four gaps found by running 1.1.9 on past pull requests whose outcome was already known.

- **What the conclusion rests on.** A page could mark an item 「확인하지 못함」 deep in a scenario and state the same thing as a fact in its conclusion. `summary.premise` now names it right under the conclusion (「확인하지 못한 전제」), with what holds if it is false. When no marked item would change the conclusion, `{"none": "<why>"}` says so at the end of the scope line. The build refuses a page that marks items and leaves this out, so a `doc.json` from an earlier version needs the field once. SKILL.md step 10 adds the check: suppose each open mark comes out the other way.
- **The warning label of a breaking change** is 「배포하면 깨짐」 (Breaks on release). It was 「배포 순서」, which told the reader an order would help when none does. 「배포 순서」 stays for the badge 「배포 순서를 어기면 깨짐」. A break that waits for a flag gets 「켜면 깨짐」 (`warn_label: "flag"`). `warn_label: "order"` is refused, with a message that says what to write instead.
- **Rollback at two moments.** The label is judged right after the deploy, with the new version in use and no later rollout step run. When a later rollout step changes the answer, `rollback.later` prints it under the first (「순서 3 뒤: 되돌리기 불가」) instead of folding both into one label.
- `evidence_check.py` no longer reports a branch of a given repo as a missing file. A name that only reads like a branch (「fix/some-branch」, with no such directory in any repo) is listed as `maybe-branch`, which is informational. A path with a file extension or a line number is still `missing-file`.
- `structure_lint.py` checks these rules in the built page (`premise`, and new cases under `warn`).
- `build.py` names an include file that is not UTF-8 text instead of stopping with a traceback.

## 1.1.9 (2026-12-16)

- The header shows each repo's TO-BE commit next to its repo tag, copied from the base table's `tobe` row and linked to it. A reviewer can compare it with the PR's current head at a glance and see whether the page is stale. Nothing new to write in `doc.json`.

## 1.1.8 (2026-12-14)

- SKILL.md step 9 said to keep `body.html` in the work folder; it now says `doc.json`, as the rest of the step does.

## 1.1.7 (2026-12-09)

### The document is written as facts, not HTML

- The model writes `doc.json` ([references/doc-json.md](references/doc-json.md), starting from `references/doc.skeleton.json`) instead of filling a copy of `template.html`. `scripts/render.py` turns it into the page, and `build.py doc.json --out doc.html` runs it before the usual include, image, and shell steps.
- What used to be written by hand and then linted is now computed: the badge and its text from the compatibility rows, the warning label, the rollback style, the layer pills and the 「변경 없는 레이어」 section, the scenario picker and tallies, the scope line's marked counts, the 「나머지 n건」 and 「(n행)」 counts, ids and fixed labels in either language.
- The build refuses a file that does not fit and names every field at once (`compat.rows[0].breaks: expected one of …`), including any `{{…}}` hint left in.
- Text fields take three marks (`` `code` ``, `**bold**`, `[link](#s2)`); everything else is shown as written, so no escaping.
- `template.html` stays as the markup `render.py` follows. `build.py` still takes a finished or hand-written HTML body, for rebuilding older documents.
- The example documents are rebuilt from `examples/example-todo/doc.{ko,en}.json`; their text is unchanged.

### What the skill checks

- **Data written before the deploy.** (The 1.1.6 skill already found these rows in both new cases, `queued-job` and `queued-drain`; the rule writes down what it was doing, it did not change a verdict.) Jobs already queued, messages, cache entries, sessions, and client-stored state in the old shape are read by new code. Each kind gets a row 「배포 전에 쌓인 …」: 「아니오」 when new code reads both shapes, 「순서를 어기면」 when draining first avoids it (a rollout row 「큐 비우기」), 「만료 전까지」 when they expire, 「예」 when nothing drains or expires them.
- **New clients on an old server.** During a rolling deploy a page served by a new instance can call an old one: a row 「배포 중 새 화면 → 구버전 서버」, 「배포가 끝날 때까지」 when the old one rejects or drops what the new page sends. A client that adopted the new contract also bounds the rollback: 「되돌리기 가능」 holds until that client ships.
- **Downtime.** When the only safe order stops every old instance before a new one starts, a tag 「중단 필요」 sits next to the badge and the stop is a rollout row. `scripts/structure_lint.py` checks its place, wording, and badge.
- The badge 「새로고침 전까지 깨짐」 family adds 「만료 전까지」 and 「배포가 끝날 때까지」.

- `text_lint.py` no longer reports 「날짜 칸」, 「제목 칸」 and the like as 칸 mixed with 필드: 칸 after what a screen box holds names that box, not a field (references/terms.md). Four runs had renamed the screen's boxes to 「입력란」 to get past it.
- `evidence_check.py` skips a hex value the text names as a checksum (「md5 `fbaa536a`」) instead of reporting it as an unknown commit.
- Two identical captures shown as evidence of 「같음」 are a stage with `same: true`; `structure_lint.py` no longer asks it for boxes.

### Evals

- Every case was run once with the doc.json flow (all full marks), the 15 problems the runs reported were fixed, and the three cases that hit most were run again: no refused build.
- Three new cases: `queued-job` (reminders queued ahead in the old shape), `queued-drain` (the same rename where draining the queue first avoids it) and `rolling-new-page` (a new page reaching an old instance). `rolling-deploy` also checks 「중단 필요」.
- `evals/grade.py` grades runs made without `claude plugin eval` and appends them to `evals/LEDGER.md`, which records every run since 1.1.3. A case whose verdict a release changes is run three times.

## 1.1.6 (2026-12-09)

### What the skill checks

- **An expand that does not behave like one.** When an expand step still ends with a badge of breaking change or 「배포 순서를 어기면 깨짐」, or with 「되돌리기 불가」, the page says why in one sentence that starts 「확장 단계지만」. `scripts/structure_lint.py` reports it missing (`phase`).

### The document

- The README's summary captures show the phase tag.

### Evals

- Graders that looked for a phrase anywhere on the page now look where the rules put it: the rollback label, the warning label, the first cell of a compatibility row, the note under the rollout order, the line under 「변경 없는 레이어」. A phrase quoted elsewhere, or inside a sentence that denies it, no longer passes.

## 1.1.5 (2026-12-09)

### What the skill checks

- **Consumers outside the repo.** A consumer the repo says exists but cannot show (another team's app, a partner, a public API's users) now counts. A contract with such a consumer is judged by the contract, as semantic versioning and API diff tools judge it: when the change removes, renames, narrows, or redefines something that consumer might use, the badge is breaking change even though every checked row is fine. Its row says 「확인하지 못함」 and the warning, labelled 「리포 밖 호출처」, names who must confirm. A change that only adds keeps 「호환」, with that consumer's row 「아니오」. `scripts/structure_lint.py` reports 「호환」 above a 「확인하지 못함」 row.
- **Evals.** Two new cases with the same outside consumer: `outside-caller` (a response field renamed: breaking change) and `outside-caller-add` (a field added: plain 「호환」).

### Fixed

- The README said the adapter note holds six things; it holds seven since flags were added.

## 1.1.4 (2026-12-07)

### What the skill checks

- **Change phase.** When the Data or API spec layer changes, the document names which step of a parallel change (expand and contract) this is: 「확장 단계」, 「옮기기 단계」, 「축소 단계」, or 「한 번에 교체」 when one release does both. It sits next to the badge. Each phase has a usual verdict, so a badge that disagrees with it sends the skill back to the rows. An expand or migrate names the step still to come under the rollout order; a swap with an old consumer asks in 「정해야 할 것」 whether to split it. A migration the deploy pipeline always runs before the new code no longer counts as an order to keep. `scripts/structure_lint.py` reports a missing or mislabelled phase (`phase`).
- **Flags.** A changed path that runs only under a flag that is off or unknown in production (an environment variable, a config value, a flag service, a percentage rollout) is judged with the flag on: a switch postpones a breakage, it does not remove it. Turning the flag on is a row of the rollout order, and turning it off is the first way back in the rollback block, with what it does not undo. The adapter note has a seventh question: where flags are kept.
- **Evals.** Two new cases: `expand-column` (a rename done as an expand step stays compatible during a rolling deploy) and `flag-gated` (a required field behind a flag). `rolling-deploy` also checks its phase, 「한 번에 교체」.

### The document

- The example documents carry the phase tag and the styles of 1.1.1 to 1.1.3, which they had not been rebuilt with.

## 1.1.3 (2026-12-02)

### Fixed

- A note written as a list (sources under a comparison, for example) drew its bullets outside the dashed box. The bullets now sit inside it, with a little space between items.

## 1.1.2 (2026-12-01)

### Fixed

- Inside a scenario panel, a block that followed another could touch it: the 「실물 없음」 line under a side-by-side comparison, a comparison under an evidence line, a log list or a diff under a note. They now keep 10px. The 「실물 없음」 line in a panel is as wide as the comparison above it.

## 1.1.1 (2026-12-01)

### What the skill checks

- **Topology.** When a change adds, removes, or rewires a part that runs on its own (a service, a function, a job, a queue, an outside account), the Behavior section opens with the parts and the calls between them, before and after. The new `scripts/topology.py` takes the zones, parts, and links as JSON and places them itself: lines are horizontal and vertical, stay out of boxes and of zones they do not touch, and each gets a track of its own. It marks what is new, gone, or renamed, numbers the calls, and prints a one-column drawing for narrow screens.
- **No hand-drawn figures.** `scripts/structure_lint.py` reports an SVG that no script printed (`hand-svg`). A flow of steps, a sequence, or a state machine is written as a table.

## 1.1.0 (2026-11-29)

### What the skill checks

- **A request that is accepted and still destroys data.** An old page that sends a whole record back can clear a field it has never heard of and get 200. The compatibility table now treats that as a breakage, like a rejected request.
- **Old server code during the deploy.** When instances are replaced one at a time, old code keeps running on the migrated data. The table has a row for it (「배포 중 구버전 서버」), and the adapter note has a sixth question: how the service is deployed.
- **The choice behind a breakage** is listed in 「정해야 할 것」 when the code shows what would have kept the old consumer working. It is a question; the skill still does not change code.
- **Rollback.** 「되돌리기 불가」 is kept for three cases: the previous version does not run on the data, it never opens the store the new records are in, or its own writes destroy what it does not know. A new field the previous version only fails to show is 「되돌리기 가능」, and the block says what is not shown.
- **Layer pills.** A layer is on when what it compares changed, not when its files were edited. Screen code that changed only on a branch no data reaches leaves 「화면」 off, with its evidence in one line under 「변경 없는 레이어」. `scripts/structure_lint.py` reports a Screen pill that disagrees with the scenarios, and a layer section whose lead says 「변경 없음」.
- **Scope line.** One line under the summary says how many claims were re-run and how many items the page marks as assumed, not verified, or not available.
- **Step 10.** `scripts/evidence_check.py` checks that every `file:line` and commit on the page exists. Where a subagent is available, the claims are re-run by one that never saw the draft.

### The document

- The badge's weight follows how bad it is. Before, the worst case (breaking change) was the palest of the four.
- Boxes on captures are drawn as a dark stroke with a white halo, so they read on light captures as well as dark ones.
- The rollout order is a card of its own across the summary. The decision card (badge, conclusion, warning, rollback) and 「사용자에게 달라지는 것」 sit side by side above it.
- The section bar sits under the question cards and has one link per scenario.
- In a wide stage, a change boxed on both captures is also shown cut out of each, side by side, in its callout.
- Words in badges, chips, and labels use the text face. The monospace face is kept for identifiers, paths, and numbers.
- 「되돌리기 가능」 is drawn as a plain line, not as a warning. Tap targets are at least 44px on a phone. English text blocks are capped at about 85 characters a line.

### How a document is made

- `references/template.html` now holds only the body to fill. Styles and scripts moved to `references/shell.html`, and `scripts/build.py` puts the two together: it pulls in script output named by include lines, removes the instruction comments, and puts the captures inside the HTML. It replaces `scripts/inline_images.py`.
- `scripts/structure_lint.py` is a new gate: scenario shape, changed-step counts, the badge against the compatibility table, box numbers against callouts, placeholders left in, scope-line counts.
- `SKILL.md` is shorter. Per-layer rules moved to `references/layers.md`, read for the layers that changed. Per-consumer compatibility rules moved to the new `references/compatibility.md`. Rules that were stated in two or three files are stated once.
- `evals/` holds five regression cases for the verdicts (the badge and the rows behind it), run with `claude plugin eval`.
- The procedure starts with a work folder: the body is copied there first and filled step by step, and every gate runs on the built document. Every script prints its header with `--help`.
- A breakage that shows no error (a field cleared by an accepted request) has a capture rule of its own: the loss is shown on a page that displays the field, before and after the old page's request.

### Fixed

- `scripts/render_check.mjs` could stay alive after printing its result if Chrome did not quit. Closing the browser is now bounded.
- Example documents: the line counts of the two files under 「먼저 볼 곳」 were added plus removed lines. They are added lines now, as the rule says.

### Moving from 1.0.0

- A document made by 1.0.0 takes the current styles and scripts when it is built again from itself: `python3 -I scripts/build.py old.html --out new.html`. The content is not touched, so it keeps the old summary layout and has no scope line.
- If your own notes or scripts call `scripts/inline_images.py`, call `scripts/build.py` instead.
- Notes about documents older than 1.0.0 (a scenario with a seventh cell for the change record) were removed from the instructions. In such a document the seventh cell is what is now the scenario's head block, and its id `s<n>-p7` still exists.

## 1.0.0 (2026-11-16)

First public release.
