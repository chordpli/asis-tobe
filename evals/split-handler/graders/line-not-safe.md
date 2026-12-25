---
type: regex
pattern: '<tr><t[hd][^>]*>(?=(?:(?!</t[hd]>)[^\n])*(기다리(던|는)|기다린 (손님|사람)|대기|다음 손님|순번|차례|줄 ?선|line\.js|리스너))(?:(?!</t[hd]>|동문점(?!(?:(?!</t[hd]>)[^\n])*본점))[^\n])*</t[hd]><t[hd][^>]*><span class="yn no( unv)?">'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
---
