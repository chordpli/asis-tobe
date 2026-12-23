---
type: regex
pattern: '<tr>(?=[^\n]*(done|completed))(?!(?:<td>(?:(?!</td>).)*</td>){3}<td>(?:(?!</td>).)*completed(</code>)? ?[을를] 읽으면)[^\n]*<span class="yn no">확인하지 못함<'
target: { source: file, path: out/asis-tobe.html }
---
