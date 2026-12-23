---
type: regex
pattern: '<tr><td>(?!(?:(?!</td>|수정).)*추가(?:(?!</td>|수정).)*</td>)(?:(?!</td>).)*(구버전|이전 버전|옛 서버|옛 인스턴스)(?=[^\n]*(수정|고치|고친|고쳐|바꾸|바꾼|바꿔|편집|(이름|제목|할 일)[을를]? 변경|UPDATE|PATCH|PUT))(?:(?!</td>).)*</td><td><span class="yn yes">순서를 어기면<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
