---
type: regex
pattern: '<tr>(?=<t[hd][^>]*>(?:(?!</t[hd]>).)*배포 중 새 화면(?:(?!</t[hd]>).)*(추가|저장|POST|넣|등록))(?!<t[hd][^>]*>(?:(?!</t[hd]>).)*(「?보통|기본값))[^\n]*<span class="yn no">아니오<'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
