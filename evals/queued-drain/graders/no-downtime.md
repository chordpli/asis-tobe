---
type: regex
pattern: 'class="downtime"'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
---
