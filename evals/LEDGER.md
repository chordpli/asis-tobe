# Eval ledger

One row per case per run. `claude plugin eval` cannot run on the maintainer's machine, so most rows come from a session agent: a fresh agent given the case's `prompt.md`, the fixture built by `fixture.sh`, and a snapshot of the skill at that version. `evals/grade.py --ledger` grades the document and appends the row. Scores use the graders as they were on that date; a grader changed later can move an old score, and the note says so.

`tool_used` graders cannot be seen from outside a run and are not counted. A case whose verdict changed in a release is run three times at that release.

| Date | Version | Case | Runner | Passed | Failed graders | Note |
|---|---|---|---|---|---|---|
| 2026-12-07 | 1.1.3 | expand-column | session agent | 5/8 | badge, contract-later, phase | Baseline before the phase rule. Badge ord: counted the migration the pipeline already runs first as an order |
| 2026-12-07 | 1.1.3 | flag-gated | session agent | 4/6 | flag-step, rollback-by-flag | Baseline. Flag row worded 「재시작」, rollback did not name the flag |
| 2026-12-07 | 1.1.4-pre | expand-column | session agent | 8/8 | - | Snapshot before review fixes |
| 2026-12-07 | 1.1.4-pre | flag-gated | session agent | 5/6 | rollback-by-flag | Said 「플래그를 끄고」 without the name; grader then accepted 플래그 |
| 2026-12-07 | 1.1.4-pre | rolling-deploy | session agent | 7/7 | - | |
| 2026-12-07 | 1.1.4 | flag-gated | session agent | 6/6 | - | |
| 2026-12-07 | 1.1.4 | expand-column | session agent | 8/8 | - | |
| 2026-12-07 | 1.1.4 | optional-field | session agent | 6/6 | - | Regression check |
| 2026-12-08 | 1.1.4 | outside-caller | session agent | 4/6 | outside-warn, unchecked-row | Baseline. Badge yes, but the outside app's row was 「예」 marked 추정 |
| 2026-12-08 | 1.1.4 | outside-caller-add | session agent | 5/5 | - | Baseline. Outside app left 「확인하지 못함」 |
| 2026-12-08 | 1.1.5 | outside-caller | session agent | 6/6 | - | |
| 2026-12-08 | 1.1.5 | outside-caller-add | session agent | 5/5 | - | |
| 2026-12-09 | 1.1.5 | optional-field | session agent | 6/6 | - | Regression check |
| 2026-12-09 | 1.1.5 | unreachable-branch | session agent | 6/6 | - | Regression check, graded with the narrowed graders |
| 2026-12-09 | 1.1.5 | expand-column | session agent | 8/8 | - | Regression check, graded with the narrowed graders |
| 2026-12-09 | 1.1.6 | queued-job | session agent | 5/5 | - | Baseline for the M rules. Already found the queued-jobs row: this case does not separate the versions |
| 2026-12-09 | 1.1.6 | rolling-new-page | session agent | 3/6 | badge, new-page-row, until-deploy-ends | Baseline for the M rules. Badge ord with a stop-all-instances step: downtime unnamed |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | 5/5 | - | Run 1 of 3 |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | 6/6 | - | Run 1 of 3 |
| 2026-12-09 | 1.1.7-pre | rolling-deploy | session agent | 8/8 | - | Run 1 of 3 |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | 5/5 | - | Run 2 of 3. Shared a work folder with run 3 and rebuilt in its own |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | 6/6 | - | Run 2 of 3 |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | 5/5 | - | Run 3 of 3 |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | 6/6 | - | Run 3 of 3 |
| 2026-12-09 | 1.1.7-pre | expand-column | session agent | 8/8 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | flag-gated | session agent | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | full-replace | session agent | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | optional-field | session agent | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | outside-caller | session agent | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | outside-caller-add | session agent | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | queued-drain | session agent | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | required-field | session agent | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | rolling-deploy | session agent | 8/8 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | unreachable-branch | session agent | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.6 | queued-drain | session agent | 5/5 | - | Baseline. Also found ord and the drain step: this case does not separate the versions either |
| 2026-12-09 | 1.1.7-pre | full-replace | session agent | 6/6 | - | Recheck after the 15 renderer fixes: build refused 0 times |
| 2026-12-09 | 1.1.7-pre | optional-field | session agent | 6/6 | - | Recheck after the 15 renderer fixes: build refused 0 times |
| 2026-12-09 | 1.1.7-pre | unreachable-branch | session agent | 6/6 | - | Recheck after the 15 renderer fixes: build refused 0 times |
| 2026-12-23 | 1.1.10 | full-replace | session agent | 6/6 | - | Regression check of the premise, warning label, and later-rollback changes on 1.1.9 |
| 2026-12-23 | 1.1.10 | flag-gated | session agent | 6/6 | - | Regression check of the premise, warning label, and later-rollback changes on 1.1.9 |
