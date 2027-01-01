# Changelog

## 1.2.2 (2027-01-01)

Found by a design critique of the Korean example on a desktop, a phone, and paper. Thirty-six of its 37 findings are in; 「나란히」 stays the name of the first comparison mode also where wide captures are stacked. The reader was a model again: nobody has read a page on a real phone or with a screen reader, and whether people decide faster or better was not measured.

A `doc.json` written for 1.2.1 builds as it is. A sentence that starts 「확장 단계지만」 still passes `structure_lint.py`, and so does the old tag in a page built again from its HTML. The tag of a page built from `doc.json` no longer says 「확장 단계」: write 「새것만 더하지만」 (It only adds, yet).

### First screen

- **The open decisions are linked from the merge line whatever the answer is.** With 「된다」 they were left out, and in the example the first of them would avoid the very breakage that the line asks to accept.
- 「정해야 할 것」 stands under the decision card, where the page was empty.
- **The phase tag says what happens to the old way** instead of naming a step: 「새것만 더함: 옛 방식도 그대로 됨」, 「새것으로 옮기는 중: 옛 방식도 아직 됨」, 「옛것을 없앰: 쓰던 곳을 먼저 옮겨야 함」, 「옛 방식이 바로 막힘: 함께 쓰는 기간 없음」.
- How many places break stands inside the warning. A note of the build says when the merge line speaks of one thing 「…만」 and the table has more rows that break. In the example the line named one of two.
- `order.note` takes a list, one line each, for the commands that make a backup and restore it. Without a PR the second column is 「할 일」, and the commit column is left out when every cell says 「없음」 or 「커밋 전」.
- The reason in the scope line starts on a line of its own, and 「이대로 머지해도 된다」 is filled like the other two answers.

### Copying

- The copied Markdown has the number of places that break and the scope line. Without them it read as more checked than it was.
- Where the browser refuses to copy, the text opens selected. It said 「복사 안 됨」 for a moment and nothing else.
- A command with a blank to fill in (`<파일>`, `<DB 파일>`) has no copy button.

### Captures

- **On paper the marked part of an AS-IS capture was a white block.** The hatching inside the box is gone, on the screen too, where it lay over the text to compare.
- The enlarged capture says which side it is and opens at the spot that was pressed.
- The screen step shows its captures small, and each leads to the full comparison. A number that the edge of a capture cut off goes above its box.
- The small rail of a new scenario leaves the AS-IS half empty.

### Reading and moving

- After a jump inside the page, 「읽던 곳으로」 leads back.
- With all steps open the button says 「한 단계만 보기」, and no step looks selected.
- The base table is the last section. It stood between the scenarios and the impact path.
- On a phone and in a narrow window 「정해야 할 것」 comes before 「사용자에게 달라지는 것」. It came after that table, more than two screens down.
- On a phone the `+` or `~` of an impact path stays on the line of its sentence. Before a long sentence it stood alone on a line.
- On a phone the frame of the open step no longer touches the steps beside it.
- The way back in the example order card ends with its command, so the copy button is not followed by a stray period.
- On a phone a capture is 26 pixels wider (332 of 390), its numbers are 12px instead of about 8, the heading sizes are further apart, and letters no longer show through left of the pinned links.

## 1.2.1 (2026-12-26)

Found by looking at five finished pages of 1.2.0 (three merged pull requests of public projects, the example in two languages) from six angles: other products, a first reader, information design, developer tools, accessibility, and published studies. Every reader was a model, and the measurements were made in Chrome. On a phone the rows of the compatibility table, the size of the letters, and the width of the page were measured again in WebKit 26.5, the engine of Safari, and came out the same. Nobody has read a page on a real phone or with a screen reader yet, and whether people decide faster or better was not measured. There is no new field: the three pull requests were built again from the same files. In the example, one cell that pointed at the first row now says what it means, the Korean `rollback.last` says 「순서 3」, and two lines of evidence have AS-IS right before the path.

A `doc.json` written for 1.2.0 needs one thing: with 「배포만 되돌리면 안 됨」 and a rollout order, `rollback.last` names a step of that order (「순서 2 의 마이그레이션 전」), unless the merge answer is no. For links to the code, `repos` says `owner/name`. An `id` that the page gives itself (`order`, `scope`, `s1-p4`) is refused on an `h3`. The build names what does not fit, and in a note each path that is no link because the text leaves its side open. An older page given to `build.py` as HTML gets the new look only; the order of the rows, the links, and the new names need its `doc.json`.

The price: on a phone the merge block ends 108 to 132 pixels lower, and the five pages became between 15% shorter and 6% longer there. On a desktop they are about 2% longer at most.

### First screen

- **The merge line is the one filled thing.** The badge was as heavy as the answer, and on one page heavier. It is an outline now, and the changed-layer pills are quieter.
- **What was not checked stands under the merge line**: the test result or that there is none, places that use what changed and were not read to the end, a changed screen without a capture. Then links to the rollout order, the open decisions, and the scope line. The build writes it from fields that were already there.
- **On a page that says no, the table of what changes for users and the rollout order say which code they are about.** The last column of 「사용자에게 달라지는 것」 is 「이대로 나가면」 (If shipped as is) instead of 「바뀐 뒤」, and the rollout order says 「(고친 뒤 기준)」 (after the edits). On both pages with that answer, about half of the rows under 「바뀐 뒤」 described the breakage that the first line asks to fix.
- **Every decision is visible.** The fourth and later items of 「정해야 할 것」 were folded, and with them questions such as whether outside users need a notice. Only the evidence is folded.
- **The last moment to go back opens the rollback block.** Unless the answer is no, it stands again in the rollout order, on a line of its own above the step it names.

### Compatibility table

- **On a phone, who breaks and until when are read together.** In none of the 49 rows of the five pages were both on the screen: the last column was past the edge, and scrolling to it moved the first one out. Each row is a block now, with the caller and the verdict on its first line.
- **What breaks comes first**, then what nobody checked, then the rest. On one page the reader passed 12 rows to see every one that breaks or was not checked. Now it is 8. When a cell of the table, or a sentence that names it, points at a row by its place (「윗줄」, 「호환성 표의 첫 줄」, "the row above") the build leaves the rows as they were written and says so. It knew all 19 such cells in 193 kept documents and took no other for one.
- 「확인하지 못함」 has a question mark and a dashed outline. It looked the same as 「아니오」.
- The columns are the caller, whether it can break, when, what makes it safe, and last the evidence. A line number whose file stands only in the evidence (「실패 `:129`」) would now come before it, so the build asks for the path.

### From a sentence to the code

- **A `path:line` opens that line at the commit of its side**, and a sha opens its commit, when the page is about one repo and links one of its PRs. Two of the pages have 80 links to a file, 73 of them to a line, and 4 to a commit. Every one was opened on GitHub: the files and the lines are there at that commit. With several repos, two head commits of one repo, or no PR link there are none: a link to the wrong file is worse than none. For the same reason a path with no mark right beside it has no link where its paragraph or cell, or the first cell of its row, names the other side or a commit (「`a.py:3`(HEAD)」), and a hex code has one only when the base table or the rollout order lists it.
- A path wraps after a slash, and a long file name after a hyphen; elsewhere only where it is wider than the line, as on a narrow phone. One of up to 36 characters moves to the next line whole.
- 「순서 2」 and the quoted name of a card lead there, and so do the pills of the changed layers.
- A command has a copy button. Another one copies the answer, the warnings, the way back, the rollout order, what to decide, and what to check as Markdown, for a PR, an issue, or a chat. A link sent to a chat shows the merge line.

### Phone, keyboard, paper, and no scripts

- On a phone 11 to 40% of the letters were smaller than 12px. Now it is 0.3% at most, not counting the ones inside drawings. Outside the summary a table of four or more columns becomes blocks, and code lines wrap.
- In Safari the letters on the buttons were 11px. `font: 600 12.5px/1 inherit` is no valid value, so every browser dropped the line and used its own size for a button: 13.3px in Chrome, 11px in Safari. The size is written out now, and nothing moves in Chrome.
- Where scripts do not run (a tab of a pull request, a mail preview) the page had no table of contents and ran 60 to 125 pixels past the edge of a phone. The build writes the contents into the page now, and it fits from 320 pixels up.
- The bar at the top keeps the rollout order and the rollback in reach. A jump no longer ends behind it, and in a low window (400% zoom) it is not pinned.
- Captures open from the keyboard, and Enter on a step moves the focus to what opened. An arrow key with Alt, Ctrl, Cmd, or Shift is left to the browser. Find in page reaches closed steps, and the address names the open one.
- For a screen reader the rows of the summary tables and of the compatibility table have a header cell, the parts of the summary have headings, and the chips say AS-IS and TO-BE. In a high-contrast mode the open step and the changed ones keep their mark.
- In print a scenario breaks between its steps instead of leaving the rest of a page empty.

### Names

- 「먼저 볼 곳」 is 「코드에서 먼저 볼 파일」 (Where to read first → Files to open first), 「사용자 영향」 is 「사용자에게 달라지는 것」 (User impact → What changes for users), and 「전환 계획」 in a scenario is 「배포할 때」 (Cutover → During rollout).
- In the compatibility table 「구 스펙 사용」 is 「옛 방식 사용」 and 「breaking 조건」 is 「깨지는 조건」.
- The scope line says 「코드와 다시 대조한 문장」 (statements checked again against the code) instead of 「다시 돌린 주장」 (claims re-run), and what 「실물 없음」 means.

### Checks

- `evidence_check.py` reads two more forms of the mark: 「(AS-IS)」 behind a path, and 「AS-IS `a`, `b`, `c`」, which marks the whole list. 1.2.0 looked such a path up at the other commit (of a list, all but the first), and in 27 of 37 places in the kept eval runs the line there is a different one. A route folder (`app/[id]/page.tsx`) is a path now, a bare `:8080` is a port, and neither "kept as-is: `a.py:3`" nor 「AS-IS, `a.py:3`」 is a mark.
- `render_check.mjs` counts every table with a cell past the edge of its box (`cutTables`). It looked at the third column of two kinds only, and missed all 13 such tables on the five pages.

### Evals

- 58 graders and `grade.py --wrong` read the markup of 1.2.0 and the new one. 80 kept documents were built with both versions, and 519 wrong versions made from them: every grader gave the same answer on both. No rule about a verdict changed, so two cases were run again: `queued-drain`, because the build now refuses three of the four documents kept from its earlier runs over `rollback.last`, and `queued-job`, where the answer is no. Both got full marks on three drafts in a row (7/7 and 6/6), and no writer was stopped by the new demand. After the third, three sentences about links in `doc-json.md`, the words that make a step link, and the rule for the line of the last moment were changed. Built again with the scripts of the release, the pages get the same grades.

## 1.2.0 (2026-12-24)

Found by running the skill on five merged pull requests of public projects and having a model decide on each merge from the page, in five different roles. The page said what breaks and for whom, but not whether to merge, and a plain answer without the skill served that one question better in all ten readings. After these changes it still did in seven of ten.

A `doc.json` written for 1.1.x needs `summary.merge`, `compat.reach`, a `test` beside the text of the premise, `rollback.last` when redeploying is not enough, a sha, 「없음」, 「커밋 전」, or 「확인하지 못함」 in the commit cells of the rollout order, and at most six items under 「정해야 할 것」. The build names what does not fit.

### First screen

- **The first line says whether the change can be merged as it is**: 「이대로 머지해도 된다」, 「머지 전에 할 일이 있다」, or 「이대로 머지하면 안 된다」 (OK to merge as is, Something to do before merging, Do not merge as is), and then what comes first or what has to change. The build refuses an answer that the badge, the premise, or the rollout order contradicts. The badge, the conclusion, the warning, and the rollback describe the commit as it is; when the answer is no, only the rollout order is for the edited one.
- **The rollout order is the safest one the pieces of the change allow**, not the order they arrived in. In four of ten pages the safer order was known and stood on the page as a question to the reader. `text_lint.py` reports such a question (`asked-order`).
- **The premise lists every way it can come out**, a value that is simply ignored included, and the test that tells them apart. An unchecked item is a premise only when knowing that it comes out the worse way would change the answer: an unknown is not judged more strictly than the same thing known. Otherwise the first line says what is then lost, and when. A pair of versions that the recommended order passes through and nobody tried is always one. A worry that nothing in the repo points to, or a flag this change introduces that might already be on, is not one.
- **The last moment to go back.** With 「배포만 되돌리면 안 됨」 the rollback block ends with the last step before which a redeploy is still enough.
- **The change-phase tag says what the phase does**: 「확장 단계: 새것을 더하고 옛것은 남김」 (Expand step: adds the new, keeps the old). In both rounds of reading, two or three of the five roles noted that the page never says what the bare name means.
- **What the PR already says is told apart from what its author does not know yet.** When the title or the plan already names what the merge waits for, the first line or the note under the rollout order says so.
- **What decides comes first.** The rollout order moved to the right of the conclusion, above what changes for users. When something breaks, the compatibility table comes right after the question cards, before the scenarios.
- 「정해야 할 것」 holds six items at most, and only what the page cannot answer itself.

### Judging

- **Callers the change did not edit.** When a change starts refusing something (a function that throws without a context, a limit checked on reading, a value that is gone), every path to the refusal is listed with the line that gives it what is asked for, the ones without a user first: a webhook, a scheduled job, a queue consumer. The path is what counts, not the handler it starts from: a webhook can set the context around its own work and publish an event after it that runs without one. A path that was not followed gets a row under its own name, and a row that says 「아니오」 names what it covers. This does not find every path. On one of the five pull requests the path that broke in production was of that kind: 1.1.11 named it in two of four runs, the drafts without the next item in none of five, and this version in two of three; in the third it stood among what was not checked.
- **How far the search went is on the page.** One line under the compatibility table says what was searched for, how many places there are, how many of them were read up to what starts them, and what the others are (`compat.reach`). The build refuses a table without it, more places read than found, and unread places without a name. Unread places count as something nobody checked: the summary names the one that would change the answer, or says why none would. Two model graders who did not know which version had written a page looked for sentences that call a path safe when it breaks. They found one in none or one of the four runs of 1.1.11, in two or three of the five runs of the drafts without the line, and in none of the three with it. A row can still read wider than what was checked: each of those three pages has one, such as a name that two webhooks share when only one was read.
- **Reassurances are tested.** Every sentence that says something stays the same, keeps working, or can be undone is tried against the deploy window, the other ways in, and a value at the limit. The exception goes into the sentence. A sentence that says something is the only one is searched for by what it does, not by the name already at hand.
- **A check after the deploy says what means going back**: which result is a reason to redeploy the previous version, and which one is not.
- **One row per answer.** When the plan, the API version, or the way it is installed decides who breaks, each value is a row of the compatibility table. 「아니오」 covers the deploy itself, in both directions.
- **An old value with a new use.** A stored id that was only shown so far and is now sent with every request gets the row 「배포 전에 저장된 …」: nobody has had a reason to find out whether the stored ones are right.
- **A server this change calls that nobody here can read** comes first in the order: its own deploy or, when nobody here deploys it, a test call. A field its published reference documents needs neither.
- **A fix that was tried is written as it ran.** In one run the copy that worked filled in a missing value, and the page said only to pass the field on: followed to the letter, it would have failed for everyone who has no value.
- **Limits in the code.** A query timeout, the delay of a job, or the TTL of a cache that decides whether a step finishes is written next to that step.
- **What counts as an order**: shipping apart what already ships on its own (a PR, a migration, a service), or a command somebody can run. An order that splits or adds code does not count.
- A new limit or a stricter check is a contract step, an index an expand step. A migration that locks a table the repo shows to be large is a row 「배포가 끝날 때까지」; for any other table the note gives the query that counts its rows.

### Build

- **Pages that contradict themselves are refused**: OK to merge although the first step of the order is another team's deploy; Do not merge although the order still ships the commit, also when its sha stands in backticks or in capitals; a rollback that names a step the order does not have, or that changes at the very step that ships the change; steps that are not numbered 1, 2, 3.
- When the premise is missing, the message quotes the items that call for one.
- In an English page an "Assumed:" at the start of a cell was not counted when the cell before it had no full stop, in 1.1.11 too. The page then said 0 assumed.
- In a window of half a screen (761 to 1040 pixels) a long chip wraps. It was cut.

### Measuring

- **Test requests go only to the server that was started.** In one eval run another program was listening on the port the run had picked, and got its test writes (it refused them all). A server started to measure gets a port nothing uses, and its listener is checked before the first request.

### Scenarios

- A step that did not change is one line in `doc.json` (`{"same": "…"}`), and its chip gives its width to the steps that did.
- With several scenarios, one in which a single step changes is not drawn. A change nobody sees, such as an index, needs one scenario: the deploy that runs it.

### Evals

- The merge line is graded in all 18 cases. `grade.py --wrong` also turns it around.
- `unknown-deploy-add` no longer expects a premise. `rolling-new-page` is merged knowing that old and new servers overlap, so not knowing it cannot hold the same change back; the first line says what an overlap would lose.
- Two graders let a wrong page pass and are stricter: a test call counted as shipping the server first (`unseen-server`), and a row that breaks with the flag off (`flag-gated`). New ones refuse the tag 「중단 필요」 on a page that has not shown that the service stops.
- More graders refuse a rollout order that would break something if it were followed: open pages reloaded before the deploy (`required-field`, `unseen-server`), a flag turned on before they are (`flag-gated`), the app's team asked after the deploy (`outside-caller`), the migration run after the new servers (`rolling-deploy`, `expand-column`, `expand-column-edit`), only some of the old servers stopped (`rolling-deploy`, `unknown-deploy`), the new version started before the queue is empty (`queued-drain`). A run that leaves no page fails every grader.
- Two more cases. `missed-caller`: a weekly job nobody edited calls a function that now refuses it, only logs the error, and its test does not notice. `split-handler`: a handler sets what is now required around its own write, and an event the server publishes after that runs without it.

## 1.1.11 (2026-12-24)

Found by reviewing twelve finished pages from seven angles (operations, API compatibility, code review, information design, skill and evals, security, first use) and by asking questions that had to be answered from the first screen alone.

### Judging

- **The premise check asks about five things.** It asked whether an unchecked item would change the conclusion, a user-change row, or the rollback. It now also asks about the badge and the rollout order. A page could recommend an order that passed through a state nobody had checked and not say so.
- **An order is only as safe as the states it passes through.** For 「배포 순서를 어기면 깨짐」 every pair of old and new that the order goes through is checked, or named as the premise. When two rows need opposite orders, as when a response field is renamed and the page that reads it is deployed on its own, no order is left, and the two ship back to back ([references/compatibility.md](references/compatibility.md)).
- **What this repo says about its own deploy is evidence, not a premise.** With the check above, pages with a migration named 「only the README says the migration runs first」 as their premise, which every earlier release relied on too. The premise is kept for what this repo cannot say, such as another system or the data in production, and for what was not compared.
- **A backfill beside old instances.** A value an old instance edits after the fill stays in the old column, and new code keeps showing the earlier one with no error. The rule now asks about adds and edits separately, and recommends copying again after the last old instance has stopped over stopping them all first.
- **An old instance that saves whole records** drops a field it does not know, even when every query of it succeeds. That row now breaks until the deploy ends. So does one that cannot read a value the new version stores, unless a later step (a flag) is what starts storing it.
- **A page left open that reads a removed field** breaks until it is reloaded, no longer 「배포 순서를 어기면」: no order avoids it.
- **What the order does not prevent.** Under 「배포 순서를 어기면 깨짐」 the warning starts from the order being broken, and its second sentence says what still breaks when the order is kept and what ends it, a lost value first.
- **Downtime only when it is needed.** When the new code also runs on the old schema, it ships first and the migration runs after the last old instance has stopped. An order that stops nothing says so under its table. A page that recommends stopping every old instance carries the tag 「중단 필요」 when the usual deploy keeps them running, a single instance of a Kubernetes Deployment included.
- **An unknown deploy.** When nothing says how the service is deployed, the row for old instances is judged as if one kept running, and the premise says so. The old rule asked for a value the build refuses, and in the baseline run 1.1.10 told the reader of a plain added field that it breaks until the deploy ends. When the repo names the platform but not how many run, the platform's default decides: a Kubernetes Deployment and an Amazon ECS replica service start the new instance before the old one stops.
- **Rollback asks about the other services too**, not only about the data. A service changed by then, in a repo nobody could read, makes it 「되돌리기 확인하지 못함」.
- **A down migration is the way back, not a reason for 「되돌리기 가능」.** Read literally, the old sentence turned every migration without one into 「되돌리기 불가」, an added column included. A migration that only adds is safe to roll back when the previous version can still write and starts on a database with a migration it does not know. Dropping a column is safe only when the previous version neither reads nor writes it.
- **Draining a queue.** Producers start again only when the last old worker has stopped.
- A response field that can become null or absent, and a value a field never had before (a new enum member), count as contract changes for a consumer nobody could look at. A new value is an expand step, no longer a swap: nothing old ends.
- The build refuses `compat: null` when the data or API layer changed.

### First screen

- **「되돌리기 불가」 is now 「배포만 되돌리면 안 됨」** (No rollback → Redeploying is not enough). The old label was followed by a text that explained how to roll back.
- **「옛 버전에서 값이 사라짐」** (Old version loses data) replaces 「새로고침 전까지 깨짐」 when the lost value does not come back with a reload. Set `"loses": true` on that compatibility row.
- **「배포가 끝나고 새로고침할 때까지 깨짐」** (Broken until reloaded after the deploy) when some of it ends with the deploy and some with a reload. The badge named the end of whichever row came first, and a reload during the deploy does not help.
- The phase **「한 번에 교체」 is now 「옛 방식 바로 종료」** (Swap in one release → Old way ends at once). The old label reads as "one deploy", also on a page whose rollout has seven steps. The table column 「머리 커밋」 is now 「마지막 커밋」.
- Under the warning the page says how many rows of the compatibility table break and how many were not checked, when there is more than one, and what ends the breakage when it is the same for all of them.
- The scope line starts with the test result, failed tests included. It repeats the words after 「실행 결과:」 in `asks.read.tests`, and the build asks for them when they are missing or in a wording it cannot count.
- A backup that the way back depends on is a row of the rollout order.

### Phone and print

- On a phone the comparison tables keep the TO-BE column on the screen. `render_check.mjs` reports tables that do not fit as `cutTables`.
- In print, long code lines wrap instead of being cut, and badges, numbers, and the changed steps of a scenario keep their colour. Diagrams print side by side, or one above the other when that is larger.
- The next-step button on a phone brings the new step's name into view, and a screen reader reads that name.
- The badge is a heading for screen readers.

### Safety and first use

- `build.py` takes images only from the folder of the document, only when they are image files, and refuses web addresses. The built page carries a Content-Security-Policy that runs no script but its own and loads nothing from outside. A file named by an `include` block may hold only the tags and attributes the skill's own scripts print: a policy does not stop a box laid over the warning.
- Links in text fields open `#…` and `http(s)://…` only. Any other address is shown as text, and `text_lint.py` reports it (`link`).
- For a PR from a fork the skill asks before it installs or runs anything.
- One environment variable is read from a running process, not its whole environment.
- `diff_boxes.py` finds a `numpy` installed for the user, and `render_check.mjs` a `puppeteer-core` installed globally. Both say how to install what is missing.
- The report names the checks that did not run.
- The README says how to update a plugin install and how many tokens a run uses.

### Evals

- The graders check who breaks, the rollback label, and the rollout steps an order depends on and their order, not only the badge. Wrong pages with two rows' verdicts swapped, with the rollback turned around, or with the migration ahead of the step that stops the old instances, used to get full marks. Two more things fail a page: a stop where none is needed, and the premise that a migration runs first.
- Four cases: `unseen-server` (the recommended order passes through a server nobody could look at), `expand-column-edit` (an edit made after the backfill), and `unknown-deploy` and `unknown-deploy-add` (a repo that does not say how it is deployed).
- The graders were matched against about 500 sentences and more than 200 built pages, right ones and wrong ones, and those that refused a right one or let a wrong one through were fixed.
- `grade.py --wrong` makes wrong versions of a finished page and lists the ones the graders let through. `--model` records the model in the ledger.
- Examples in the rules no longer use the names of the eval fixtures, and no example premise passes a grader when it is copied word for word.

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
