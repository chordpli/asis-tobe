---
type: regex
pattern: '<tr>(?=<td>(?:(?!</td>).)*(AS-IS|옛|이전|구버전|기존|열려 있|열어 둔|배포 전))(?=[^\n]*(REQUIRE_LIST|플래그))(?=[^\n]*(추가|등록|POST))[^\n]*<span class="yn yes">새로고침 전까지<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
