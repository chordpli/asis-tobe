---
type: regex
pattern: '<tr><t[hd][^>]*>(?:(?!</t[hd]>).)*배포 중 새 화면(?=(?:(?!</t[hd]>).)*(추가|저장|POST|넣|등록|만들)|(?!(?:(?!</t[hd]>).)*(목록|조회|읽|보기|GET)))(?:(?!</t[hd]>).)*</t[hd]><t[hd][^>]*><span class="yn yes">배포가 끝날 때까지<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
