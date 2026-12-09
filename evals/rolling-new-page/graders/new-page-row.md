---
type: regex
pattern: '<t[dh][^>]*>\s*(<[^>]+>\s*)*배포 중 새 화면'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
