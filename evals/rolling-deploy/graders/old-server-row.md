---
type: regex
pattern: '<t[dh][^>]*>\s*(<[^>]+>\s*)*배포 중 구버전 서버'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
