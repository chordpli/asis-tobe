---
type: regex
pattern: '<b[^>]*>리포 밖 호출처</b>'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
