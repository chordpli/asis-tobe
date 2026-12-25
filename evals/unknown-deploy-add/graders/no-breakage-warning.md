---
type: regex
pattern: '<b[^>]*>(배포가 끝날 때까지|값이 사라짐|배포 순서|배포하면 깨짐)</b>'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
---
