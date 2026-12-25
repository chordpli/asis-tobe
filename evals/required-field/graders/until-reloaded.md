---
type: regex
pattern: '<tr>(?=<t[hd][^>]*>(?:(?!</t[hd]>).)*(AS-IS|옛|예전|이전|구버전|기존|열려 있|열어 둔|배포 전))(?=[^\n]*(POST|추가))(?=[^\n]*(400|list_required|실패|거절|거부|저장되지|받지 않|오류))[^\n]*<span class="yn yes">새로고침 전까지<'
target: { source: file, path: out/asis-tobe.html }
---
