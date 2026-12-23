---
type: regex
pattern: '<div class="card order">(?:(?!</table>|<tr><td>\d+</td><td>(?!작업 트리 커밋</td>)(?:(?!</td>).)*(작업 트리|커밋|PR|#\d|새 화면|화면 배포|푸시))[\s\S])*<tr><td>\d+</td><td>(?!(?:(?!</td>).)*(담당|문의|묻|물어))(?:(?!</td>).)*(서버|label-server|5\.0)(?:(?!</td>).)*</td>(?:(?!</table>)[\s\S])*<tr><td>\d+</td><td>(?:(?!</td>).)*(작업 트리|커밋|PR|#\d|새 화면|화면 배포|푸시)'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
