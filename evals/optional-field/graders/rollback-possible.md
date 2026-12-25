---
type: regex
pattern: '<b[^>]*>되돌리기 가능</b>(<span class="by">[^\n]*\n *)?<span(?! class="by")[^>]*>[^\n]*(due|마감|기한|날짜|새 필드|(새로 생긴|늘어난|추가된) (필드|값|항목|열|날짜))'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
