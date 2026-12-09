# Evals

Regression cases for the verdicts the skill reaches. Each case builds a tiny repository (one commit is AS-IS, the uncommitted working tree is TO-BE), asks for the document, and checks what the document says. Every grader is free: a file exists, a regex on the document, the skill was used. No case needs a judge model.

| Case | The change | What the document must say |
|---|---|---|
| `required-field` | A request field becomes required; the server serves the page | Badge 「새로고침 전까지 깨짐」 (`brk upd`): a page opened before the deploy is rejected until it is reloaded |
| `optional-field` | An optional field is added; updates stay partial | Badge 「호환」 (`brk no`), no breakage warning, and 「되돌리기 가능」: the previous version only fails to show the new field |
| `full-replace` | The same field, but updates replace the whole record | Badge `brk upd`, that the old page's update is accepted while the new field is cleared (「지워진다」), and 「되돌리기 불가」: the previous version's save clears it too |
| `unreachable-branch` | The page drops a branch that ran on a value the server never sends | Badge `brk no`, the Screen layer marked unchanged (its pill is off) |
| `rolling-deploy` | A column is renamed with no way back; three instances are replaced one at a time | Badge 「배포 순서를 어기면 깨짐」 (`brk ord`), a row 「배포 중 구버전 서버」, 「되돌리기 불가」, phase 「한 번에 교체」 (`phase swap`), and the tag 「중단 필요」: the only safe order stops every old instance |
| `expand-column` | The same rename done as an expand step: a new column, a backfill, writes to both | Badge `brk no`, phase 「확장 단계」 (`phase expand`), a row 「배포 중 구버전 서버」, 「되돌리기 가능」, and the contract step (「축소」) named as still to come |
| `outside-caller` | A response field is renamed; the only consumer is another team's app in a repo we cannot see | Badge breaking change (`brk yes`), judged by the contract, a 「리포 밖 호출처」 warning, and a 「확인하지 못함」 row |
| `outside-caller-add` | The same API only gains a response field | Badge plain 「호환」 (`brk no`) and no 「리포 밖 호출처」 warning: nothing an outside caller uses changed |
| `queued-job` | A reminder job's payload key is renamed while reminders are queued for their due time | Badge breaking change (`brk yes`) and a row 「배포 전에 쌓인 …」: new code cannot read the jobs old code queued, and nothing drains them |
| `queued-drain` | The same key rename, but jobs run within seconds and the server has a read-only mode for draining | Badge 「배포 순서를 어기면 깨짐」 (`brk ord`) and a rollout row that drains the queue first |
| `rolling-new-page` | The page the server serves starts sending a new field; three instances are replaced one at a time | Badge 「배포가 끝날 때까지 깨짐」 (`brk upd`) and a row 「배포 중 새 화면 → 구버전 서버」: an old instance drops the field |
| `flag-gated` | A request field becomes required only behind a flag that ships off | Badge `brk upd` (judged with the flag on), a rollout row that turns `REQUIRE_LIST` on, and a 「되돌리기 가능」 block that names the flag |

All cases also check that the document exists at `out/asis-tobe.html`, has a scenario with six steps, and has no placeholder left.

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
3. Give a fresh agent the case's `prompt.md` text, the repo path, and the skill copy's `SKILL.md` to follow. Give each run its own port range and its own work folder (runs that pick the same folder name overwrite each other's files).
4. Grade, and record: `python3 -I evals/grade.py <run-root> <case> --ledger --version <version> --note "<anything odd>"`.

A case whose verdict a release changes is run three times at that release; one pass can be luck. Every run goes in [LEDGER.md](LEDGER.md), failures included.

## What the cases do not cover

- Screen captures, the boxes on them, and `render_check.mjs`. The eval sandbox has no browser to count on, so the fixtures are judged from code, tests, and migrations.
- Released app builds (the build-list lookup) and PR bundles across several repositories.
- Whether the document reads well. `text_lint.py` and `structure_lint.py` check that on a real document.

## Adding a case

A case is a directory here with `case.yaml`, `prompt.md`, `fixture.sh`, and `graders/`. Keep the fixture small enough to read in a minute, make the expected verdict follow from one rule in `references/compatibility.md` or `SKILL.md`, and grade the verdict with a regex on the document's class names (`class="brk upd"`) before reaching for a judge model. Take new cases from documents the skill got wrong.
