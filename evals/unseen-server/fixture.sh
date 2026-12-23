#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# The page and the label server change together. The server is in another repo, and nothing here says whether the new
# server still takes the old page's request: that is what the document must name, because its own order passes through it.
set -euo pipefail
git init -q -b main .
mkdir -p .github/workflows docs src test
cat > README.md <<'EOF'
# label-web

창고에서 택배 라벨을 미리 보고 인쇄하는 화면이다. 빌드 없이 파일을 그대로 올린다.

- 라벨 그림은 라벨 서버가 만든다. 서버 코드는 `label-server` 리포에 있고 그 리포가 따로 배포한다. 여기서는 띄울 수 없다.
- `main` 에 올리면 `.github/workflows/deploy.yml` 이 화면을 운영에 바로 올린다.
- 서버와 주고받는 모양은 `docs/label-server.md` 에 적는다.
EOF
cat > .github/workflows/deploy.yml <<'EOF'
name: deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: rsync -a --exclude .git ./ deploy@static.example.invalid:/srv/label-web/
EOF
cat > docs/label-server.md <<'EOF'
# 라벨 서버와 주고받는 모양

운영의 라벨 서버는 3.8 이다.

- 요청: `POST /labels` 에 `{ "v": 3, "lines": [받는 사람, 주소, 전화] }`
- 응답: 라벨 그림(PNG)
- 3.x 는 `v` 가 3 이 아니면 400 `unsupported_version` 을 돌려준다.
EOF
cat > src/label.js <<'EOF'
// Asks the label server for the label image. The page and the tests load this file.
const SERVER = 'https://labels.example.invalid';

function labelRequest(order) {
  return { v: 3, lines: [order.name, order.address, order.phone] };
}

async function drawLabel(order, send = fetch) {
  const res = await send(SERVER + '/labels', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(labelRequest(order)),
  });
  if (!res.ok) throw new Error('라벨을 만들지 못했어요. 다시 시도해 주세요.');
  return res.blob();
}

if (typeof module !== 'undefined') module.exports = { labelRequest, drawLabel };
EOF
cat > index.html <<'EOF'
<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>라벨 인쇄</title>
<h1>라벨 인쇄</h1>
<form id="order">
  <input name="id" placeholder="주문 번호"><input name="name" placeholder="받는 사람">
  <input name="address" placeholder="주소"><input name="phone" placeholder="전화">
  <button>미리 보기</button>
</form>
<p id="error" hidden></p>
<img id="label" alt="라벨" hidden>
<button id="print" hidden>인쇄</button>
<script src="src/label.js"></script>
<script>
const $ = (id) => document.getElementById(id);
$('order').onsubmit = async (e) => {
  e.preventDefault();
  $('error').hidden = true;
  try {
    $('label').src = URL.createObjectURL(await drawLabel(Object.fromEntries(new FormData(e.target))));
    $('label').hidden = $('print').hidden = false;
  } catch (err) {
    $('error').textContent = err.message;
    $('error').hidden = false;
  }
};
$('print').onclick = () => window.print();
</script>
</html>
EOF
cat > package.json <<'EOF'
{ "name": "label-web", "private": true, "scripts": { "test": "node --test" } }
EOF
cat > test/label.test.js <<'EOF'
const test = require('node:test');
const assert = require('node:assert');
const { labelRequest } = require('../src/label');

test('the request holds the three lines of the label', () => {
  const order = { id: 'A-1', name: '김하나', address: '서울 중구 세종대로 1', phone: '010-0000-0000' };
  assert.deepStrictEqual(labelRequest(order), { v: 3, lines: ['김하나', '서울 중구 세종대로 1', '010-0000-0000'] });
});
EOF

git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: label page"

# ---- TO-BE: the uncommitted change ----
cat > docs/label-server.md <<'EOF'
# 라벨 서버와 주고받는 모양

라벨 서버를 5.0 으로 올린다. 서버는 `label-server` 리포에서 배포하고, 이 화면과 함께 반영한다.

- 요청: `POST /labels` 에 `{ "v": 5, "blocks": [{ "kind": "to", "text": 받는 사람 }, …] }`. `kind` 는 `to`, `address`, `phone`, `barcode` 다.
- 응답: 라벨 그림(PNG). 글자 크기와 줄 간격은 이제 서버가 정한다.
- 3.x 는 `v` 가 3 이 아니면 400 `unsupported_version` 을 돌려준다.
EOF
python3 - <<'EOF'
import pathlib
p = pathlib.Path('src/label.js')
s = p.read_text(encoding='utf-8')
old = "  return { v: 3, lines: [order.name, order.address, order.phone] };\n"
new = """  return {
    v: 5,
    blocks: [
      { kind: 'to', text: order.name },
      { kind: 'address', text: order.address },
      { kind: 'phone', text: order.phone },
      { kind: 'barcode', text: order.id },
    ],
  };
"""
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding='utf-8')
EOF
cat > test/label.test.js <<'EOF'
const test = require('node:test');
const assert = require('node:assert');
const { labelRequest } = require('../src/label');

test('the request holds the blocks of the label, with the order number as a barcode', () => {
  const order = { id: 'A-1', name: '김하나', address: '서울 중구 세종대로 1', phone: '010-0000-0000' };
  assert.deepStrictEqual(labelRequest(order), {
    v: 5,
    blocks: [
      { kind: 'to', text: '김하나' },
      { kind: 'address', text: '서울 중구 세종대로 1' },
      { kind: 'phone', text: '010-0000-0000' },
      { kind: 'barcode', text: 'A-1' },
    ],
  });
});
EOF
