---
type: regex
pattern: '<tr><td>(?:(?!</td>).)*(새|TO-BE|바뀐)(?:(?!</td>).)*(화면|페이지|요청)(?:(?!</td>).)*</td><td><span class="yn yes">순서를 어기면<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
