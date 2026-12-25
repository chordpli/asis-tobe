---
type: regex
pattern: '<tr>(?=<t[hd][^>]*>(?:(?!</t[hd]>).)*(AS-IS|옛|예전|이전|구버전|기존|열려 있|열어 둔|배포 전))(?=[^\n]*(PUT|체크|완료|수정))(?=[^\n]*(<code>due</code>|마감))[^\n]*<span class="yn yes">새로고침 전까지<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
