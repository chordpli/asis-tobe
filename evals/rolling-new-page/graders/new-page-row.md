---
type: regex
pattern: '<tr><td>(?:(?!</td>).)*배포 중 새 화면(?=(?:(?!</td>).)*(추가|저장|POST|넣|등록|만들)|(?!(?:(?!</td>).)*(목록|조회|읽|보기|GET)))(?:(?!</td>).)*</td><td><span class="yn yes">배포가 끝날 때까지<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
