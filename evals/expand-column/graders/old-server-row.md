---
type: regex
pattern: '<tr>(?=[^\n]*배포 중 구버전 서버)[^\n]*<span class="yn no">아니오<'
target: { source: file, path: out/asis-tobe.html }
---
