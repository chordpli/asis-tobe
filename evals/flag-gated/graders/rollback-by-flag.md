---
type: regex
pattern: '<b[^>]*>되돌리기 가능</b>(<span class="by">[^\n]*\n *)?<span(?! class="by")[^>]*>[^\n]{0,200}(REQUIRE_LIST|플래그)(?![^\n]{0,10}(상관|관계)없이)[^\n]{0,20}(비우|빈 값|원래 값|원래대로|되돌리|없애|=(</code>)? ?로|끄|꺼|끈|끔|내리|해제|빼|지우|없이|=0|0(</code>)? ?으로)(?![^\n.]{0,8}(돌아가지|되돌려지지|안 된|안 (되(?!던)|돌아)))'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
