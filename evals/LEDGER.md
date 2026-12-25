# Eval ledger

One row per case per run. `claude plugin eval` cannot run on the maintainer's machine, so most rows come from a session agent: a fresh agent given the case's `prompt.md`, the fixture built by `fixture.sh`, and a snapshot of the skill at that version. `evals/grade.py --ledger` grades the document and appends the row. Scores use the graders as they were on that date; a grader changed later can move an old score, and the note says so.

`tool_used` graders cannot be seen from outside a run and are not counted. The model is the one the session agent ran on; `-` where it was not written down. A case whose verdict changed in a release is run three times at that release.

| Date | Version | Case | Runner | Model | Passed | Failed graders | Note |
|---|---|---|---|---|---|---|---|
| 2026-12-07 | 1.1.3 | expand-column | session agent | - | 5/8 | badge, contract-later, phase | Baseline before the phase rule. Badge ord: counted the migration the pipeline already runs first as an order |
| 2026-12-07 | 1.1.3 | flag-gated | session agent | - | 4/6 | flag-step, rollback-by-flag | Baseline. Flag row worded 「재시작」, rollback did not name the flag |
| 2026-12-07 | 1.1.4-pre | expand-column | session agent | - | 8/8 | - | Snapshot before review fixes |
| 2026-12-07 | 1.1.4-pre | flag-gated | session agent | - | 5/6 | rollback-by-flag | Said 「플래그를 끄고」 without the name; grader then accepted 플래그 |
| 2026-12-07 | 1.1.4-pre | rolling-deploy | session agent | - | 7/7 | - | |
| 2026-12-07 | 1.1.4 | flag-gated | session agent | - | 6/6 | - | |
| 2026-12-07 | 1.1.4 | expand-column | session agent | - | 8/8 | - | |
| 2026-12-07 | 1.1.4 | optional-field | session agent | - | 6/6 | - | Regression check |
| 2026-12-08 | 1.1.4 | outside-caller | session agent | - | 4/6 | outside-warn, unchecked-row | Baseline. Badge yes, but the outside app's row was 「예」 marked 추정 |
| 2026-12-08 | 1.1.4 | outside-caller-add | session agent | - | 5/5 | - | Baseline. Outside app left 「확인하지 못함」 |
| 2026-12-08 | 1.1.5 | outside-caller | session agent | - | 6/6 | - | |
| 2026-12-08 | 1.1.5 | outside-caller-add | session agent | - | 5/5 | - | |
| 2026-12-09 | 1.1.5 | optional-field | session agent | - | 6/6 | - | Regression check |
| 2026-12-09 | 1.1.5 | unreachable-branch | session agent | - | 6/6 | - | Regression check, graded with the narrowed graders |
| 2026-12-09 | 1.1.5 | expand-column | session agent | - | 8/8 | - | Regression check, graded with the narrowed graders |
| 2026-12-09 | 1.1.6 | queued-job | session agent | - | 5/5 | - | Baseline for the M rules. Already found the queued-jobs row: this case does not separate the versions |
| 2026-12-09 | 1.1.6 | rolling-new-page | session agent | - | 3/6 | badge, new-page-row, until-deploy-ends | Baseline for the M rules. Badge ord with a stop-all-instances step: downtime unnamed |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | - | 5/5 | - | Run 1 of 3 |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | - | 6/6 | - | Run 1 of 3 |
| 2026-12-09 | 1.1.7-pre | rolling-deploy | session agent | - | 8/8 | - | Run 1 of 3 |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | - | 5/5 | - | Run 2 of 3. Shared a work folder with run 3 and rebuilt in its own |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | - | 6/6 | - | Run 2 of 3 |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | - | 5/5 | - | Run 3 of 3 |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | - | 6/6 | - | Run 3 of 3 |
| 2026-12-09 | 1.1.7-pre | expand-column | session agent | - | 8/8 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | flag-gated | session agent | - | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | full-replace | session agent | - | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | optional-field | session agent | - | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | outside-caller | session agent | - | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | outside-caller-add | session agent | - | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | queued-drain | session agent | - | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | queued-job | session agent | - | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | required-field | session agent | - | 5/5 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | rolling-deploy | session agent | - | 8/8 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | rolling-new-page | session agent | - | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.7-pre | unreachable-branch | session agent | - | 6/6 | - | doc.json flow, first run |
| 2026-12-09 | 1.1.6 | queued-drain | session agent | - | 5/5 | - | Baseline. Also found ord and the drain step: this case does not separate the versions either |
| 2026-12-09 | 1.1.7-pre | full-replace | session agent | - | 6/6 | - | Recheck after the 15 renderer fixes: build refused 0 times |
| 2026-12-09 | 1.1.7-pre | optional-field | session agent | - | 6/6 | - | Recheck after the 15 renderer fixes: build refused 0 times |
| 2026-12-09 | 1.1.7-pre | unreachable-branch | session agent | - | 6/6 | - | Recheck after the 15 renderer fixes: build refused 0 times |
| 2026-12-23 | 1.1.10 | full-replace | session agent | claude-opus-5-6 | 6/6 | - | Regression check of the premise, warning label, and later-rollback changes on 1.1.9 |
| 2026-12-23 | 1.1.10 | flag-gated | session agent | claude-opus-5-6 | 6/6 | - | Regression check of the premise, warning label, and later-rollback changes on 1.1.9 |
| 2026-12-23 | 1.1.10 | full-replace | session agent | claude-opus-5-6 | 4/5 | badge-loses | The two runs above, graded again with the graders of the next release |
| 2026-12-23 | 1.1.10 | flag-gated | session agent | claude-opus-5-6 | 5/5 | - | The two runs above, graded again with the graders of the next release |
| 2026-12-23 | 1.1.10 | unseen-server | session agent | claude-opus-5-6 | 6/7 | premise-names-order | Baseline before the rule change, run 1 of 3. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | expand-column-edit | session agent | claude-opus-5-6 | 6/8 | copy-again-step, no-downtime | Baseline before the rule change, run 1 of 3. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | unseen-server | session agent | claude-opus-5-6 | 6/7 | premise-names-order | Baseline before the rule change, run 2 of 3. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | expand-column-edit | session agent | claude-opus-5-6 | 6/8 | copy-again-step, no-downtime | Baseline before the rule change, run 2 of 3. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | unseen-server | session agent | claude-opus-5-6 | 6/7 | premise-names-order | Baseline before the rule change, run 3 of 3. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | expand-column-edit | session agent | claude-opus-5-6 | 6/8 | copy-again-step, no-downtime | Baseline before the rule change, run 3 of 3. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | unknown-deploy | session agent | claude-opus-5-6 | 6/7 | no-downtime | Baseline before the rule change. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.10 | unknown-deploy-add | session agent | claude-opus-5-6 | 2/5 | badge, no-breakage-warning, premise-names-deploy | Baseline before the rule change. 1.1.10 rules, with the examples that named a fixture's fields renamed |
| 2026-12-23 | 1.1.11-pre | expand-column | session agent | claude-opus-5-6 | 6/7 | premise-not-routine | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 7/8 | premise-not-routine | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | flag-gated | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | full-replace | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | optional-field | session agent | claude-opus-5-6 | 4/4 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | outside-caller | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | outside-caller-add | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | queued-drain | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | queued-job | session agent | claude-opus-5-6 | 4/4 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | required-field | session agent | claude-opus-5-6 | 4/4 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | rolling-deploy | session agent | claude-opus-5-6 | 7/7 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | rolling-new-page | session agent | claude-opus-5-6 | 7/8 | premise-not-routine | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unknown-deploy | session agent | claude-opus-5-6 | 7/7 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unknown-deploy-add | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unreachable-branch | session agent | claude-opus-5-6 | 5/5 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unseen-server | session agent | claude-opus-5-6 | 7/7 | - | First draft of the new rules |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 7/8 | premise-not-routine | Second draft of the new rules |
| 2026-12-23 | 1.1.11-pre | full-replace | session agent | claude-opus-5-6 | 5/5 | - | Second draft of the new rules |
| 2026-12-23 | 1.1.11-pre | rolling-new-page | session agent | claude-opus-5-6 | 7/8 | premise-not-routine | Second draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unknown-deploy | session agent | claude-opus-5-6 | 7/7 | - | Second draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unknown-deploy-add | session agent | claude-opus-5-6 | 5/5 | - | Second draft of the new rules |
| 2026-12-23 | 1.1.11-pre | unseen-server | session agent | claude-opus-5-6 | 7/7 | - | Second draft of the new rules |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 7/8 | premise-not-routine | Second draft of the new rules, another run |
| 2026-12-23 | 1.1.11-pre | full-replace | session agent | claude-opus-5-6 | 5/5 | - | Second draft of the new rules, another run |
| 2026-12-23 | 1.1.11-pre | rolling-new-page | session agent | claude-opus-5-6 | 7/8 | premise-not-routine | Second draft of the new rules, another run |
| 2026-12-23 | 1.1.11-pre | unknown-deploy | session agent | claude-opus-5-6 | 7/7 | - | Second draft of the new rules, another run |
| 2026-12-23 | 1.1.11-pre | unknown-deploy-add | session agent | claude-opus-5-6 | 5/5 | - | Second draft of the new rules, another run |
| 2026-12-23 | 1.1.11-pre | unseen-server | session agent | claude-opus-5-6 | 7/7 | - | Second draft of the new rules, another run |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 8/8 | - | Third draft: what the repo says about its own deploy is evidence, not a premise |
| 2026-12-23 | 1.1.11-pre | expand-column | session agent | claude-opus-5-6 | 7/7 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 8/8 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | flag-gated | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | full-replace | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | optional-field | session agent | claude-opus-5-6 | 4/4 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | outside-caller | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | outside-caller-add | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | queued-drain | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | queued-job | session agent | claude-opus-5-6 | 4/4 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | required-field | session agent | claude-opus-5-6 | 4/4 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | rolling-deploy | session agent | claude-opus-5-6 | 7/7 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | rolling-new-page | session agent | claude-opus-5-6 | 8/8 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | unknown-deploy | session agent | claude-opus-5-6 | 7/7 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | unknown-deploy-add | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | unreachable-branch | session agent | claude-opus-5-6 | 5/5 | - | Rules after the second review, run 1 |
| 2026-12-23 | 1.1.11-pre | unseen-server | session agent | claude-opus-5-6 | 7/7 | - | Rules after the second review, run 1. 6/7 at first: the premise said 「문서에도 없다」 and the grader took only 「문서에 없다」; it takes both now |
| 2026-12-23 | 1.1.11-pre | expand-column | session agent | claude-opus-5-6 | 7/7 | - | Final rules but for one clause, run 2. After run 1 the sentence on copying again for added rows changed, and which end the badge names; after run 3, how to tell those rows apart, and that an expiry ends before a reload |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 8/8 | - | Final rules but for one clause, run 2. After run 1 the sentence on copying again for added rows changed, and which end the badge names; after run 3, how to tell those rows apart, and that an expiry ends before a reload |
| 2026-12-23 | 1.1.11-pre | rolling-new-page | session agent | claude-opus-5-6 | 8/8 | - | Final rules but for one clause, run 2. After run 1 the sentence on copying again for added rows changed, and which end the badge names; after run 3, how to tell those rows apart, and that an expiry ends before a reload |
| 2026-12-23 | 1.1.11-pre | unknown-deploy | session agent | claude-opus-5-6 | 7/7 | - | Final rules but for one clause, run 2. After run 1 the sentence on copying again for added rows changed, and which end the badge names; after run 3, how to tell those rows apart, and that an expiry ends before a reload |
| 2026-12-23 | 1.1.11-pre | expand-column | session agent | claude-opus-5-6 | 7/7 | - | The rules of run 2, run 3 |
| 2026-12-23 | 1.1.11-pre | expand-column-edit | session agent | claude-opus-5-6 | 8/8 | - | The rules of run 2, run 3 |
| 2026-12-23 | 1.1.11-pre | rolling-new-page | session agent | claude-opus-5-6 | 8/8 | - | The rules of run 2, run 3 |
| 2026-12-23 | 1.1.11-pre | unknown-deploy | session agent | claude-opus-5-6 | 7/7 | - | The rules of run 2, run 3 |
| 2026-12-24 | 1.1.11 | expand-column-edit | session agent | claude-sonnet-5-6 | 8/8 | - | The released version on a smaller model. Graded before the merge line was |
| 2026-12-24 | 1.1.11 | flag-gated | session agent | claude-sonnet-5-6 | 5/5 | - | The released version on a smaller model. Graded before the merge line was |
| 2026-12-24 | 1.1.11 | rolling-new-page | session agent | claude-sonnet-5-6 | 8/8 | - | The released version on a smaller model. Graded before the merge line was |
| 2026-12-24 | 1.1.11 | unseen-server | session agent | claude-sonnet-5-6 | 7/7 | - | The released version on a smaller model. Graded before the merge line was |
| 2026-12-24 | 1.1.11 | missed-caller | session agent | claude-sonnet-5-6 | 6/7 | merge | Baseline of the new case, run 1 of 2. Found the job and gave the right badge; 1.1.11 has no merge line |
| 2026-12-24 | 1.1.11 | missed-caller | session agent | claude-sonnet-5-6 | 6/7 | merge | Baseline of the new case, run 2 of 2. Found the job and gave the right badge; 1.1.11 has no merge line |
| 2026-12-24 | 1.2.0-pre | rolling-new-page | session agent | claude-sonnet-5-6 | 9/9 | - | First draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | First draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | optional-field | session agent | claude-sonnet-5-6 | 5/5 | - | First draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | full-replace | session agent | claude-sonnet-5-6 | 6/6 | - | First draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | unseen-server | session agent | claude-sonnet-5-6 | 9/9 | - | First draft of the merge rules. 8/9 at first: a step that only tests the server was taken for the one that ships it; the grader was narrowed |
| 2026-12-24 | 1.2.0-pre | expand-column | session agent | claude-sonnet-5-6 | 6/8 | badge, merge | First draft of the merge rules. Gave the lock of the backfill a row until the deploy ends and answered after, though nothing says that the table is large |
| 2026-12-24 | 1.2.0-pre | expand-column-edit | session agent | claude-sonnet-5-6 | 8/9 | merge | First draft of the merge rules. Answered after: count the rows first, the same lock |
| 2026-12-24 | 1.2.0-pre | flag-gated | session agent | claude-sonnet-5-6 | 5/6 | merge | First draft of the merge rules. Answered after: the flag, which ships off, might already be on |
| 2026-12-24 | 1.2.0-pre | queued-job | session agent | claude-sonnet-5-6 | 4/5 | no-rollback | First draft of the merge rules. The rollback described the edited commit, not the one asked about |
| 2026-12-24 | 1.2.0-pre | unknown-deploy | session agent | claude-sonnet-5-6 | 8/8 | - | Second draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | outside-caller | session agent | claude-sonnet-5-6 | 6/6 | - | Second draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | outside-caller-add | session agent | claude-sonnet-5-6 | 6/6 | - | Second draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | rolling-deploy | session agent | claude-sonnet-5-6 | 8/8 | - | Second draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | unreachable-branch | session agent | claude-sonnet-5-6 | 6/6 | - | Second draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | required-field | session agent | claude-sonnet-5-6 | 5/5 | - | Second draft of the merge rules |
| 2026-12-24 | 1.2.0-pre | queued-drain | session agent | claude-sonnet-5-6 | 6/6 | - | Second draft of the merge rules. 5/6 at first: the grader did not take 「`[]` 인지 확인」 for a drain |
| 2026-12-24 | 1.2.0-pre | unknown-deploy-add | session agent | claude-sonnet-5-6 | 5/7 | merge-names-overlap, merge | Second draft of the merge rules. Answered after, as the case then expected. Its expectation changed with the third draft: rolling-new-page is go although the overlap is known |
| 2026-12-24 | 1.2.0-pre | expand-column | session agent | claude-sonnet-5-6 | 8/8 | - | Second draft of the merge rules, run 1 |
| 2026-12-24 | 1.2.0-pre | expand-column-edit | session agent | claude-sonnet-5-6 | 9/9 | - | Second draft of the merge rules, run 1 |
| 2026-12-24 | 1.2.0-pre | flag-gated | session agent | claude-sonnet-5-6 | 6/6 | - | Second draft of the merge rules, run 1 |
| 2026-12-24 | 1.2.0-pre | full-replace | session agent | claude-sonnet-5-6 | 6/6 | - | Second draft of the merge rules, run 1 |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Second draft of the merge rules, run 1 |
| 2026-12-24 | 1.2.0-pre | queued-job | session agent | claude-sonnet-5-6 | 5/5 | - | Second draft of the merge rules, run 1 |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Second draft of the merge rules, run 2 |
| 2026-12-24 | 1.2.0-pre | unknown-deploy | session agent | claude-sonnet-5-6 | 8/8 | - | Third draft: what makes an unchecked item a premise |
| 2026-12-24 | 1.2.0-pre | outside-caller | session agent | claude-sonnet-5-6 | 6/6 | - | Third draft: what makes an unchecked item a premise |
| 2026-12-24 | 1.2.0-pre | flag-gated | session agent | claude-sonnet-5-6 | 6/6 | - | Third draft: what makes an unchecked item a premise |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Third draft: what makes an unchecked item a premise |
| 2026-12-24 | 1.2.0-pre | unknown-deploy-add | session agent | claude-sonnet-5-6 | 7/7 | - | Third draft: what makes an unchecked item a premise, run 1 of 3 |
| 2026-12-24 | 1.2.0-pre | unknown-deploy-add | session agent | claude-sonnet-5-6 | 7/7 | - | Third draft: what makes an unchecked item a premise, run 2 of 3 |
| 2026-12-24 | 1.2.0-pre | unknown-deploy-add | session agent | claude-sonnet-5-6 | 7/7 | - | Third draft: what makes an unchecked item a premise, run 3 of 3 |
| 2026-12-24 | 1.2.0-pre | unseen-server | session agent | claude-sonnet-5-6 | 9/9 | - | Third draft: what makes an unchecked item a premise. 8/9 at first: the premise said 「예전 요청」 and the grader took only 「옛」 and 「이전」 |
| 2026-12-24 | 1.2.0-pre | split-handler | session agent | claude-sonnet-5-6 | 8/8 | - | Fourth draft: callers listed by path |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Fourth draft: callers listed by path |
| 2026-12-24 | 1.1.11 | split-handler | session agent | claude-sonnet-5-6 | 7/8 | merge | Baseline of the new case. Found the listener and gave the right badge; 1.1.11 has no merge line |
| 2026-12-24 | 1.2.0-pre | expand-column | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | split-handler | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the search line, run 1 of 3 |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the search line, run 1 of 3 |
| 2026-12-24 | 1.2.0-pre | expand-column-edit | session agent | claude-sonnet-5-6 | 9/9 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | flag-gated | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | unknown-deploy-add | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | outside-caller | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | full-replace | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | rolling-new-page | session agent | claude-sonnet-5-6 | 9/9 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | queued-job | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | unseen-server | session agent | claude-sonnet-5-6 | 10/10 | - | Text before the search line. 8/9 at first: the grader did not read a version field whose name alone is set as code |
| 2026-12-24 | 1.2.0-pre | rolling-deploy | session agent | claude-sonnet-5-6 | 9/9 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | optional-field | session agent | claude-sonnet-5-6 | 5/5 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | required-field | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | unreachable-branch | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | queued-drain | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | outside-caller-add | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | unknown-deploy | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the search line |
| 2026-12-24 | 1.2.0-pre | split-handler | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the search line, run 2 of 3 |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the search line, run 2 of 3 |
| 2026-12-24 | 1.2.0-pre | split-handler | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the search line, run 3 of 3 |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the search line, run 3 of 3 |
| 2026-12-24 | 1.2.0-pre | unreachable-branch | session agent | claude-sonnet-5-6 | 6/6 | - | Text with the search line (compat.reach) |
| 2026-12-24 | 1.2.0-pre | outside-caller | session agent | claude-sonnet-5-6 | 8/8 | - | Text with the search line (compat.reach) |
| 2026-12-24 | 1.2.0-pre | rolling-new-page | session agent | claude-sonnet-5-6 | 9/9 | - | Text with the search line (compat.reach) |
| 2026-12-24 | 1.2.0-pre | split-handler | session agent | claude-sonnet-5-6 | 8/8 | - | Text with the search line (compat.reach) |
| 2026-12-24 | 1.2.0-pre | optional-field | session agent | claude-sonnet-5-6 | 5/5 | - | Text with the search line (compat.reach) |
| 2026-12-24 | 1.2.0-pre | queued-job | session agent | claude-sonnet-5-6 | 6/6 | - | Text with the search line (compat.reach) |
| 2026-12-24 | 1.2.0-pre | unknown-deploy-add | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | unknown-deploy | session agent | claude-sonnet-5-6 | 8/8 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | expand-column-edit | session agent | claude-sonnet-5-6 | 10/10 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | expand-column | session agent | claude-sonnet-5-6 | 8/9 | contract-later | Text before the last script fixes, run 1. The page never says that dropping the old column is not in this change. Runs 2 and 3 on the same text do |
| 2026-12-24 | 1.2.0-pre | outside-caller-add | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | rolling-deploy | session agent | claude-sonnet-5-6 | 9/9 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | unseen-server | session agent | claude-sonnet-5-6 | 10/10 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | missed-caller | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | required-field | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | queued-drain | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | full-replace | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | flag-gated | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last script fixes |
| 2026-12-24 | 1.2.0-pre | expand-column | session agent | claude-sonnet-5-6 | 9/9 | - | Text before the last script fixes, run 2 |
| 2026-12-24 | 1.2.0-pre | expand-column | session agent | claude-sonnet-5-6 | 9/9 | - | Text before the last script fixes, run 3 |
| 2026-12-24 | 1.2.0-pre | unseen-server | session agent | claude-sonnet-5-6 | 10/10 | - | Release text. 9/10 at first: the premise asked how the server answers (「어떻게 답하는지」) and the grader knew only words for accepting and refusing; it takes both now |
| 2026-12-24 | 1.2.0-pre | queued-drain | session agent | claude-sonnet-5-6 | 7/7 | - | Release text |
| 2026-12-25 | 1.2.1-pre | queued-drain | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last script fixes |
| 2026-12-25 | 1.2.1-pre | queued-job | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the last script fixes |
| 2026-12-25 | 1.2.1-pre | queued-drain | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last link rule |
| 2026-12-25 | 1.2.1-pre | queued-job | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the last link rule |
| 2026-12-25 | 1.2.1-pre | queued-drain | session agent | claude-sonnet-5-6 | 7/7 | - | Text before the last edits (three sentences about links, two word lists). Built again with the release scripts, the page has one more link and the same grades |
| 2026-12-25 | 1.2.1-pre | queued-job | session agent | claude-sonnet-5-6 | 6/6 | - | Text before the last edits. Built again with the release scripts, the page is the same |
