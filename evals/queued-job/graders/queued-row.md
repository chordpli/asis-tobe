---
type: regex
pattern: '<tr>(?=[^\n]*배포 전에 쌓인)(?=[^\n]*(todoId|taskId))[^\n]*<span class="yn yes">예<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
