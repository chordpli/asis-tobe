---
type: regex
pattern: '<tr>(?!<t[hd][^>]*>(?=(?:(?!</t[hd]>).)*(REQUIRE_LIST|플래그|기본값|=0))(?!(?:(?!</t[hd]>).)*((?<!안 )켜(?!기 전|지 않)|(?<!안 )(켠|켰)|켤|켬|(?<!비)활성|=1|1 ?(로|이면|일 때))))(?=<t[hd][^>]*>(?:(?!</t[hd]>).)*(AS-IS|옛|예전|이전|구버전|기존|열려 있|열어 둔|배포 전))(?=[^\n]*(REQUIRE_LIST|플래그))(?=[^\n]*(추가|등록|POST))[^\n]*<span class="yn yes">새로고침 전까지<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
