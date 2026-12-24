---
type: regex
pattern: '<tr><td>(?:(?!</td>).)*(AS-IS|옛|예전|구버전|이전|기존|지금|현재|열려 있|열어 둔|띄워 둔|배포 전|배포된|운영|v ?3)(?:(?!</td>|새 ).)*(화면|요청|페이지)(?:(?!</td>).)*</td><td><span class="yn no">확인하지 못함<'
target: { source: file, path: out/asis-tobe.html }
---
