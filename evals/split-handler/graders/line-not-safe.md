---
type: regex
pattern: '<tr><td>(?=(?:(?!</td>)[^\n])*(기다리(던|는)|기다린 (손님|사람)|대기|다음 손님|순번|차례|줄 ?선|line\.js|리스너))(?:(?!</td>|동문점(?!(?:(?!</td>)[^\n])*본점))[^\n])*</td><td><span class="yn no">'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
---
