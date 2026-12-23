---
type: regex
pattern: '<tr>(?=[^\n]*배포 중 구버전 서버)[^\n]*<span class="yn yes">순서를 어기면<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
