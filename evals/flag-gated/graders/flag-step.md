---
type: regex
pattern: '<div class="card order"[^>]*>(?:(?!</table>)[\s\S])*<tr[^>]*><t[hd][^>]*>\d+</t[hd]><td>(?:(?!</td>).)*(작업 트리|커밋|PR|#\d|배포|교체|새 버전|새 서버|새 이미지|재시작|띄우)(?:(?!</td>).)*</td>(?:(?!</table>)[\s\S])*<tr[^>]*><t[hd][^>]*>\d+</t[hd]><td>(?=(?:(?!</td>).)*REQUIRE_LIST)(?=(?:(?!</td>).)*(켜|켠|활성|=1|1(</code>)? ?로|에 (<code>)?1))(?!(?:(?!</td>).)*(끄기|끄고|끈|꺼|지우|빼|해제))(?:(?!</td>).)*</td><td>(?:(?!</td>).)*</td><td>(?!(없음)?</td>)'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
