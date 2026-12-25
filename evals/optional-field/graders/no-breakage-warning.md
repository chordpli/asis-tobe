---
type: regex
pattern: '<b[^>]*>새로고침 전까지</b>'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
---
