# Compatibility table and badge (step 6)

Read this before filling the compatibility table and choosing the badge. Always read the first two sections, "Old server during the deploy", and "Data lost by shipping": they apply to every change. Read the other sections for the kinds of old consumer this change has. Cover only call sites already found; exhaustive risk hunting is a separate review, not this document.

## The table and the badge

`호출처 | 깨질 수 있나 | 구 스펙 사용(근거) | breaking 조건 | 안전해지는 시점` (call site | can it break | uses old spec (evidence) | breaking condition | when it becomes safe).

One summary badge: the worst value in the 「깨질 수 있나」 ("can it break") column. From worst to mildest:

| Column value | Badge | When |
|---|---|---|
| 예 | `.brk yes`, 「breaking change」 | An old call site stays broken whatever order you ship in. Nothing short of replacing that call site fixes it. |
| 순서를 어기면 | `.brk ord`, 「배포 순서를 어기면 깨짐」 ("breaks if rollout order is violated") | There is an order of merges and deploys that avoids the breakage. |
| 새로고침 전까지 | `.brk upd`, 「새로고침 전까지 깨짐」 ("broken until refreshed") | No order avoids it and none is needed. An old consumer already running is broken only until it is refreshed, by itself or by its user, such as a browser tab reloaded after the deploy. The badge names what refreshes it: 「재시작 전까지 깨짐」 for a client process, 「업데이트 전까지 깨짐」 for an installed app. |
| 아니오 | `.brk no`, 「호환」 ("compatible") | Breaks in no order. |

Two more values do not count toward the badge: 「해당 없음」 for a row that does not apply (「배포된 버전: 없음」, a single instance that restarts), and 「확인하지 못함」 for call sites you could not look at. The template badge is a `{{yes|ord|upd|no}}` placeholder with no default; it remains if you do not choose. `structure_lint.py` reports a badge that is not the worst row of the table.

## Every change: what the old consumer reads and sends

- Do not leave old clients out of the call sites. Whenever a public response changes, include a row for the code already in users' hands and run `git grep` on its sha: 「스토어 배포 빌드」 ("store release build") for an installed app, 「열려 있던 AS-IS 화면」 ("an AS-IS page still open") for a web page.
- A released consumer (step 4) reads a field being removed or changed: `ord` or worse (server first breaks that consumer).
- The request side counts as much as the response side. The old consumer breaks when the new server rejects a request it sends (a field became required, validation got stricter, an endpoint was removed). It also breaks when the server answers with a different meaning (the same body now does something else). Either way: `upd` or worse. List the requests the old consumer sends (`git grep` the calls on the AS-IS sha) next to what the new server requires.
- A request the new server accepts can still destroy data. The old consumer does not know the fields this change adds. If it reads a record, changes one thing, and sends the whole record back, the new server may take the missing field as "clear it" and answer 200 (Kleppmann, *Designing Data-Intensive Applications*, ch. 4: old code rewriting a record that new code wrote). For every update request the old consumer sends, read the new handler: does a missing field keep the stored value (a partial update) or replace it with empty or a default (a full replace)? When both versions are running, measure it instead: set the new field with the new consumer, edit the same record with the old one, read it back. A value lost this way is a breakage with no error on screen: `upd` or worse, like a rejected request. The row's 「breaking 조건」 cell says 「200 이지만 <필드>가 지워진다」 ("200, but <field> is cleared"), and the warning block says what the person loses, because nothing on their screen tells them.
- `no` only when no released version reads the field, with the step 4 `git grep` result (0 hits) as evidence.

## A web page the server itself serves

The old consumer is a browser tab opened before the deploy. Always add a row 「열려 있던 AS-IS 화면」 with what that page reads and sends (`git grep` on the AS-IS sha) and whether each still works. If something breaks only until the tab is reloaded, the row says 「새로고침 전까지」 with 「새로고침하면 풀린다」 as the safe point. The badge is then `upd`, unless another row is worse. The warning block, labelled 「새로고침 전까지」, says who sees what until they reload.

## Installed apps (mobile, desktop)

If keeping the order still cannot prevent the breakage, the value is `yes`: legacy builds stay on phones until users update.

- Forced update can raise the minimum version: `ord`, and add 「최소 버전 올리기」 ("raise the minimum version") to the order.
- No forced update: `yes`.
- Mechanism exists but blocking is unknown: `yes`, marked 「추정:」, stating what confirmation would make it `ord`.

Check blocking two ways. (1) `git grep` the mechanism's files at the released sha from step 4. (2) See in code what the mechanism compares versions by, and put that value for legacy and new builds side by side. Equal values cannot be separated. Example: [adapters.md](adapters.md) ("Minimum version example").

## Old server during the deploy

Old server code can also run next to the new one. When the deploy replaces instances one at a time (a rolling deploy), or more than one instance or worker serves the same data, old code keeps reading and writing after the migration has run, until the last old instance stops. This is the rollback question (SKILL.md step 6) asked earlier: a previous version that cannot start on the migrated data, or cannot read it, also fails during the deploy.

Find how the service is deployed ([adapters.md](adapters.md), "Deploy method"). Add a row 「배포 중 구버전 서버」 ("old server during the deploy"):

- 「순서를 어기면」 when old instances would fail and a deploy that stops them first avoids it. That stop is then a row of its own in the rollout order.
- 「아니오」 when you showed the previous version running on the migrated data.
- 「해당 없음」 with the evidence when one instance restarts and nothing runs beside it.
- 「확인하지 못함」 when you cannot tell how it is deployed.

## Nothing was ever released

No remote, tag, deploy workflow, or build list (state which you checked): write the row 「배포된 버전: 없음. <확인한 것>」. The badge then rests on the call sites inside the repo: `no` only if no existing response field is removed or retyped and no request the old page sends is rejected, cleared, or changes meaning. A consumer that ships in the same unit as the server (e.g. a page embedded in the server binary) rules out a half-deployed state, not a tab that was already open. Callers outside the repo are 「확인하지 못함」. The row 「배포 중 구버전 서버」 then follows what the repo itself says about how it runs: a README or a code comment that states one process gives 「해당 없음」 with that line as evidence, and a repo that says nothing gives 「확인하지 못함」, unless you showed the previous version running on the migrated data (then 「아니오」, as in "Old server during the deploy"). Either way put what the rollback check found in the condition cell, so whoever sets up the deploy knows whether old and new can run side by side.

## Data lost by shipping

Shipping itself may lose or hide data users already have, with no spec change behind it: AS-IS kept its data in memory and the deploy restarts it, a cache or queue is emptied, existing rows are not carried over. This is not a compatibility break when restarting AS-IS by itself ends the same way, so the badge stays where the spec puts it. An old page's request that fails only because its record is gone is a 「아니오」 row that says so. It is still the first thing the reader must know: write it in a `.warn` block labelled 「기존 데이터」, whatever the badge.
