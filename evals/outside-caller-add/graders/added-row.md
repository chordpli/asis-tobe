---
type: regex
pattern: '<tr><t[hd][^>]*>(?:(?!</t[hd]>).)*(mobile-todo|앱|모바일|리포 밖)(?:(?!</t[hd]>).)*</t[hd]><t[hd][^>]*><span class="yn no">아니오<'
target: { source: file, path: out/asis-tobe.html }
---
