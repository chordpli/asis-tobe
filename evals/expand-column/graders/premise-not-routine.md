---
type: regex
pattern: 'class="warn premise"[^>]*><b[^>]*>[^<]*</b><span>[^\n]*((마이그레이션|DB|스키마|SQL|새 열)[^\n]{0,60}(먼저|부터|앞서|전에)[^\n.]{0,16}(는지|다고|단다)|(올리|띄우|바꾸|교체하|뜨|시작하)기 전에[^\n.]{0,24}(마이그레이션|DB|스키마|SQL)[^\n.]{0,16}(는지|다고|단다)|마이그레이션[^\n.]{0,24}순서[를는가만])'
target: { source: file, path: out/asis-tobe.html }
match: not_contains
weight: 2
---
