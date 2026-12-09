# Changelog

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
