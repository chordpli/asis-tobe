---
type: regex
pattern: '화면: 현재 데이터로는 변경 없음[^\n]*(ON_HOLD|보류|state)'
target: { source: file, path: out/asis-tobe.html }
---
