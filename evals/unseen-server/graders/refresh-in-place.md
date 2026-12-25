---
type: regex
pattern: '<div class="card order"[^>]*>(?:(?!</table>)[\s\S])*<tr[^>]*><t[hd][^>]*>\d+</t[hd]><td>(?!(?:(?!</td>).)*(배포|커밋|머지|재시작|다시 띄우|띄우기|교체|올리기|보는지|되는지|보이는지|나오는지|그려지는지|뜨는지))(?:(?!</td>).)*(새로고침|다시 (불러오|열|여는|연))(?:(?!</td>).)*</td>(?:(?!</table>)[\s\S])*<tr[^>]*><t[hd][^>]*>\d+</t[hd]><td>(?:(?!</td>).)*(배포|커밋|머지|재시작|다시 띄우|띄우기|교체|올리기)'
match: not_contains
target: { source: file, path: out/asis-tobe.html }
---
