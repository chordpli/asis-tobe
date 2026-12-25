---
type: regex
pattern: '<tr><t[hd][^>]*>(?!(?:(?!</t[hd]>|수정).)*추가(?:(?!</t[hd]>|수정).)*</t[hd]>)(?:(?!</t[hd]>).)*(구버전|이전 버전|옛 서버|옛 인스턴스)(?=[^\n]*(수정|고치|고친|고쳐|바꾸|바꾼|바꿔|편집|(이름|제목|할 일)[을를]? 변경|UPDATE|PATCH|PUT))(?:(?!</t[hd]>).)*</t[hd]><t[hd][^>]*><span class="yn yes">순서를 어기면<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
