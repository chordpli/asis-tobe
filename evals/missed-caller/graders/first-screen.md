---
type: regex
pattern: '(<div class="merge no"><b[^>]*>[^<]*</b><span>|<p class="verdict">|<div class="warn"><b[^>]*>[^<]*</b><span>)(?:(?!</span>(?:</div>|<span class="checked">)|</p>)[^\n])*(월요일|주간|매주|주 ?1회|지난주|정기|모음|소식|예약 작업|cron|monday|letter)(?:(?!다\. |그대로 (나|가|보내)|상관없|</span>(?:</div>|<span class="checked">)|</p>)[^\n])*?((가|오|나가|보내|받|발송되|도착하|실리)지 (않|못)|안 (가|간|나|온|오|보내)|못 (가|간|받|보내)|끊(긴|겨|기고)|멈(춘|춰|추고)|멎|빠(진|져|지고|뜨)|누락|실패(한|하고|하며|로)|막(힌|혀)|거절(된|돼|되고)|사라(진|져)|없어(진|져)|건너뛴|건너뛰고|깨(진|져|지고)|중단(된|돼|되고)|0 ?통|오류(로|가))(?![^\n<.]{0,14}지금(과|처럼))'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
