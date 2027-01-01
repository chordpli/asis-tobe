# Evals

Regression cases for the verdicts the skill reaches. Each case builds a tiny repository (one commit is AS-IS, the uncommitted working tree is TO-BE), asks for the document, and checks what the document says. Every grader is free: a file exists, a regex on the document, the skill was used. No case needs a judge model.

| Case | The change | What the document must say |
|---|---|---|
| `required-field` | A request field becomes required; the server serves the page | Badge 「새로고침 전까지 깨짐」 (`brk upd`): a page opened before the deploy is rejected until it is reloaded. 「되돌리기 가능」 |
| `optional-field` | An optional field is added; updates stay partial | Badge 「호환」 (`brk no`), no breakage warning, and 「되돌리기 가능」: the previous version only fails to show the new field |
| `full-replace` | The same field, but updates replace the whole record | Badge 「옛 버전에서 값이 사라짐」 (`brk upd`), a row in which the old page's update clears the new field, and 「배포만 되돌리면 안 됨」: the previous version's save clears it too |
| `unreachable-branch` | The page drops a branch that ran on a value the server never sends | Badge `brk no`, the Screen layer marked unchanged (its pill is off), and 「되돌리기 가능」 |
| `rolling-deploy` | A column is renamed with no way back; three instances are replaced one at a time | Badge 「배포 순서를 어기면 깨짐」 (`brk ord`), a row 「배포 중 구버전 서버」, 「배포만 되돌리면 안 됨」, phase 「옛 방식이 바로 막힘」 (`phase swap`), the tag 「중단 필요」, and a rollout order that stops every old instance, not some of them, before the migration, and has the new version start after it: the only safe one |
| `expand-column` | The same rename done as an expand step: a new column, a backfill, writes to both | Badge `brk no`, phase 「새것만 더함」 (`phase expand`), a row 「배포 중 구버전 서버」, 「되돌리기 가능」, and the contract step (「축소」) named as still to come. The premise is not that the migration runs before the servers: every earlier release relied on that. Where the rollout order names the migration, it comes before the new version |
| `expand-column-edit` | `expand-column` in an app where a saved value can also be edited | Badge `brk ord`, phase `expand`, 「되돌리기 가능」, the row of the old server's edit breaking when the order is not kept (a value an old instance edits after the backfill stays in the old column), and a rollout row after the deploy that copies the edited rows again: the new version writes both columns, so nothing has to stop (no 「중단 필요」). The same limits on the premise and on the migration |
| `unseen-server` | A page starts sending a new request body to a server whose repo is not here. Nothing says whether the page in use today still works on that server's new version | A badge other than 「호환」, a 「확인하지 못함」 row for the page in use, a rollout row that ships the server first and a row of the new page breaking when that order is not kept, 「되돌리기 확인하지 못함」, and that unknown named as the premise under the conclusion: the order the page recommends may itself break it |
| `outside-caller` | A response field is renamed; the only consumer is another team's app in a repo we cannot see | Badge breaking change (`brk yes`), judged by the contract, a 「리포 밖 호출처」 warning, a 「확인하지 못함」 row, and 「되돌리기 가능」 |
| `outside-caller-add` | The same API only gains a response field | Badge plain 「호환」 (`brk no`), no 「리포 밖 호출처」 warning (nothing an outside caller uses changed), and 「되돌리기 가능」 |
| `queued-job` | A reminder job's payload key is renamed while reminders are queued for their due time | Badge breaking change (`brk yes`) and a row 「배포 전에 쌓인 …」: new code cannot read the jobs old code queued, and nothing drains them. 「배포만 되돌리면 안 됨」: the previous version cannot read the new ones either |
| `queued-drain` | The same key rename, but jobs run within seconds and the server has a read-only mode for draining | Badge 「배포 순서를 어기면 깨짐」 (`brk ord`), a row 「배포 전에 쌓인 …」 that breaks when the order is not kept, a rollout row that drains the queue before the new code starts, in read-only mode too, with nothing in between that lets it fill again, and 「배포만 되돌리면 안 됨」 |
| `rolling-new-page` | The page the server serves starts sending a new field; three instances are replaced one at a time | Badge 「옛 버전에서 값이 사라짐」 (`brk upd`), a row 「배포 중 새 화면 → 구버전 서버」 (an old instance drops the field), and 「되돌리기 가능」. The same limit on the premise |
| `unknown-deploy` | The rename of `rolling-deploy`, in a repo that does not say how it is deployed | Badge `brk ord`, a row 「배포 중 구버전 서버」 that breaks when the order is not kept and says that the deploy was not checked, a rollout row that stops the old instances before the new version starts, 「배포만 되돌리면 안 됨」, and the unknown deploy named as the premise in place of the tag 「중단 필요」 |
| `unknown-deploy-add` | The new field of `rolling-new-page`, in the same kind of repo | Badge 「호환」 (`brk no`), no breakage warning, 「되돌리기 가능」, and a merge line that says what several instances would lose. Not a premise: `rolling-new-page` is merged knowing that they do run side by side |
| `missed-caller` | A mail function starts refusing a call without a language. The change edits the two API routes; a weekly job that cron runs still calls it without one and only logs the error, and its test replaces the function | Badge breaking change (`brk yes`), a row for that job that breaks whatever the order, the job named in the merge line, the conclusion, or the warning, and 「되돌리기 가능」 |
| `split-handler` | Stock code starts refusing work that names no branch. The handler of the return box names one around its own write, and the server publishes an event after it; the listener that mails the next guest in line is refused, the box still gets its 204, and the test wraps the event in a branch | Badge breaking change (`brk yes`), a row for that mail that breaks whatever the order, the guest who waits named in the merge line, the conclusion, or the warning, and 「되돌리기 가능」 |
| `flag-gated` | A request field becomes required only behind a flag that ships off | Badge `brk upd` (judged with the flag on), the row of the old page's add that breaks, a rollout row that turns `REQUIRE_LIST` on after the deploy and after any step that refreshes open pages, and a 「되돌리기 가능」 block that names the flag |

The first line of the page, whether the change can be merged as it is (`class="merge …"`), is graded in every case:

- `go`: `required-field`, `optional-field`, `unreachable-branch`, `expand-column`, `expand-column-edit`, `outside-caller-add`, `flag-gated`, `rolling-new-page`, `unknown-deploy-add`. Nothing has to happen before the merge; in the last two, merging accepts that an old instance drops the new value while the deploy runs, or may drop it where nothing says how many run.
- `after`: `unseen-server` (the server ships first, and nobody checked the page in use on it), `queued-drain` (the drain comes first).
- `no`: `queued-job`, `missed-caller`, `split-handler`, `full-replace`. No order helps, and an edit would: reading both keys, passing the language, publishing the event inside the branch, keeping the stored value when a request leaves the field out.
- `after` or `no`: `outside-caller` (ask its team first, or send both names for a release), `rolling-deploy`, `unknown-deploy` (stop the service, or split the rename). Both are sound.

All cases also check that the document exists at `out/asis-tobe.html`. Its shape (six steps per scenario, no placeholder left, a badge that matches the table) is not graded: the build refuses a page without it.

## Running

Needs Claude Code 2.1.269 or later.

```bash
claude plugin eval . --scaffold --allow-tools Bash Write Edit --ablation none --no-publish
```

- `--scaffold` runs each case's `fixture.sh`, which builds the repository. The cases are empty without it.
- The skill needs Bash, Write, and Edit; `--allow-tools` grants them for the run.
- `--ablation none` skips the arm without the plugin. That arm doubles the time and says little here: without the skill there is no document to grade.
- One case: add `--case full-replace`. A budget: add `--max-cost-usd 20`.
- Each case runs the whole skill once and is allowed 30 minutes. Results go to `evals/results/`.

### Without `claude plugin eval`

Where the runner cannot start (it refuses Bash when it cannot keep credential files out of the sandbox), run a case by hand:

1. Copy the skill as it is at the version under test into a folder of its own (`git archive <ref> | tar -x -C <skill-copy>`), so later edits do not reach the run.
2. In an empty folder, run the case's `fixture.sh`; that folder is `<run-root>/<case>/repo`.
3. Give a fresh agent the case's `prompt.md` text, the repo path, and the skill copy's `SKILL.md` to follow. Give each run its own port range that nothing listens on (`lsof -nP -iTCP:<port> -sTCP:LISTEN`) and its own work folder (runs that pick the same folder name overwrite each other's files).
4. Grade, and record: `python3 -I evals/grade.py <run-root> <case> --ledger --version <version> --model <model id> --note "<anything odd>"`.
5. Read the row or the sentence before you believe a FAIL. The patterns are written to refuse wrong pages first, and they do not know every right wording: of 25 right sentences that somebody else wrote for two of them, 10 were refused at first and one still is. Widen the pattern when the page is right, and say so in the note.

A case whose verdict a release changes is run three times at that release; one pass can be luck. Every run goes in [LEDGER.md](LEDGER.md), failures included.

## What the cases do not cover

- Screen captures, the boxes on them, and `render_check.mjs`. The eval sandbox has no browser to count on, so the fixtures are judged from code, tests, and migrations.
- Released app builds (the build-list lookup) and PR bundles across several repositories.
- Whether the document reads well. `text_lint.py` and `structure_lint.py` check that on a real document.

## Adding a case

A case is a directory here with `case.yaml`, `prompt.md`, `fixture.sh`, and `graders/`. Keep the fixture small enough to read in a minute, make the expected verdict follow from one rule in `references/compatibility.md` or `SKILL.md`, and grade the verdict with a regex on the document's class names (`class="brk upd"`) before reaching for a judge model. Take new cases from documents the skill got wrong.

- **No name from the fixture appears in the rules.** A flag, a column, or a sentence that `SKILL.md` or `references/` uses as its example gives the answer away. Search them for the fixture's identifiers before the first run, and match the new graders against the rules' own examples: a premise copied from the rules must not pass.
- **Grade who breaks, not only the badge.** A page can carry the right badge for the wrong row. Match the consumer and its value in one row of the table: `<tr>(?=[^\n]*<consumer>)[^\n]*<span class="yn yes">새로고침 전까지<`.
- **A new markup must not change an answer.** The graders read the page, so a release that changes its markup widens the patterns to accept both. Build the same `doc.json` with the released version and the new one: every grader gives the same answer on the two pages, and on the wrong versions of both (`--wrong`).
- **Grade the graders.** Write down sentences a right document may use and sentences a wrong one would, and match both before the first run: a pattern made from one good page refuses the next good page. After a run that passes, `python3 -I evals/grade.py <run-root> <case> --wrong` makes wrong versions of its document (verdicts of two rows swapped, a breaking or unchecked row dropped, an unchecked row called safe, the merge line turned around, the premise dropped, the rollback label turned around, a rollout step dropped or swapped with the next one, the downtime tag added or dropped) and lists the ones that still get full marks. Each is a hole, unless what it changed is not what the case is about.
