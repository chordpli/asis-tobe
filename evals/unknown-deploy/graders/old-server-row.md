---
type: regex
pattern: '<tr>(?=[^\n]*배포 중 (구버전|옛|예전|이전) ?(버전 )?(서버|인스턴스))[^\n]*<span class="yn yes">순서를 어기면<[^\n]*(추정:|확인하지 못)'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
