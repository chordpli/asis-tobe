---
type: regex
pattern: '<tr><td>(?:(?!</td>).)*(mobile-todo|앱|모바일|리포 밖)(?:(?!</td>).)*</td><td><span class="yn no">아니오<'
target: { source: file, path: out/asis-tobe.html }
---
