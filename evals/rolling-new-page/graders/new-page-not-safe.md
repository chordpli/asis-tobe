---
type: regex
pattern: '<tr>(?=<td>(?:(?!</td>).)*배포 중 새 화면(?:(?!</td>).)*(추가|저장|POST|넣|등록))(?!<td>(?:(?!</td>).)*(「?보통|기본값))[^\n]*<span class="yn no">아니오<'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
