---
type: regex
pattern: '<b>(되돌리기 불가|배포만 되돌리면 안 됨)</b><span>[^\n]*(작업(?! 트리)|큐|알림|jobs)'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
