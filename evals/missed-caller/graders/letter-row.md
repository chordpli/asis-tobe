---
type: regex
pattern: '<tr><t[hd][^>]*>(?:(?!</t[hd]>)[^\n])*(월요일|주간|매주|주 ?1회|지난주|정기|모음|소식|예약 작업|[Mm]onday|[Ll]etter|cron)(?:(?!</t[hd]>)[^\n])*</t[hd]><t[hd][^>]*><span class="yn yes">예<'
target: { source: file, path: out/asis-tobe.html }
weight: 2
---
