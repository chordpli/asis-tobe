---
type: regex
pattern: '<tr><t[hd][^>]*>(?:(?!</t[hd]>).)*(새|TO-BE|바뀐)(?:(?!</t[hd]>).)*(화면|페이지|요청)(?:(?!</t[hd]>).)*</t[hd]><t[hd][^>]*><span class="yn yes">순서를 어기면<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
