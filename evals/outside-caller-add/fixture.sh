#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# Nothing in this repo reads the API. TO-BE only adds a response field. The README names its one consumer, another team's app in a repo this one cannot see.
set -euo pipefail
git init -q -b main .
mkdir -p test
cat > package.json <<'EOT'
{ "name": "todo-api", "private": true, "scripts": { "start": "node server.js", "test": "node --test" } }
EOT
cat > README.md <<'EOT'
# todo-api

할 일 API 다. 화면은 없다. 데이터는 JSON 파일 하나(`todos.json`)에 둔다.

이 API 는 모바일 팀의 할 일 앱(별도 리포 `mobile-todo`, 이 리포에서는 볼 수 없다)이 부른다. 그 밖의 호출처는 없다.

    node server.js      # http://127.0.0.1:3000 (PORT 로 바꾼다), DB=<파일> 로 저장 위치를 바꾼다
    node --test         # 테스트

프로세스 하나를 띄워 쓰고, 고칠 때는 그 프로세스를 다시 띄운다.
EOT
cat > server.js <<'EOT'
// Todo API. Data lives in one JSON file.
const http = require('http');
const fs = require('fs');
const path = require('path');

const DB = process.env.DB || path.join(__dirname, 'todos.json');
const load = () => (fs.existsSync(DB) ? JSON.parse(fs.readFileSync(DB, 'utf8')) : []);
const save = (rows) => fs.writeFileSync(DB, JSON.stringify(rows, null, 2));
const view = (r) => ({ id: r.id, title: r.title, done: r.done });

function handle(method, url, body, rows) {
  if (method === 'GET' && url === '/api/todos') return { status: 200, body: rows.map(view) };
  if (method === 'POST' && url === '/api/todos') {
    if (typeof body.title !== 'string' || !body.title.trim()) return { status: 400, body: { error: 'title_required' } };
    const row = { id: String(rows.length + 1), title: body.title.trim(), done: false };
    rows.push(row);
    return { status: 201, body: view(row) };
  }
  return { status: 404, body: { error: 'not_found' } };
}

if (require.main === module) {
  http.createServer((req, res) => {
    let raw = '';
    req.on('data', (c) => { raw += c; });
    req.on('end', () => {
      const rows = load();
      const out = handle(req.method, req.url, raw ? JSON.parse(raw) : {}, rows);
      save(rows);
      res.writeHead(out.status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(out.body));
    });
  }).listen(process.env.PORT || 3000);
}
module.exports = { handle };
EOT
cat > test/api.test.js <<'EOT'
const test = require('node:test');
const assert = require('node:assert');
const { handle } = require('../server');

test('create returns the new todo', () => {
  assert.deepStrictEqual(handle('POST', '/api/todos', { title: '우유 사기' }, []),
    { status: 201, body: { id: '1', title: '우유 사기', done: false } });
});
test('list returns every todo', () => {
  const rows = [{ id: '1', title: '우유 사기', done: true }];
  assert.deepStrictEqual(handle('GET', '/api/todos', {}, rows).body, [{ id: '1', title: '우유 사기', done: true }]);
});
EOT

git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: todo api"

# ---- TO-BE: the uncommitted change ----
# The response also carries when the todo was created; nothing is removed or renamed.
sed -i.bak "s/const view = (r) => ({ id: r.id, title: r.title, done: r.done });/const view = (r) => ({ id: r.id, title: r.title, done: r.done, createdAt: r.createdAt ?? null });/; s/const row = { id: String(rows.length + 1), title: body.title.trim(), done: false };/const row = { id: String(rows.length + 1), title: body.title.trim(), done: false, createdAt: new Date().toISOString() };/" server.js && rm server.js.bak
cat > test/api.test.js <<'EOT'
const test = require('node:test');
const assert = require('node:assert');
const { handle } = require('../server');

test('create returns the new todo with when it was created', () => {
  const out = handle('POST', '/api/todos', { title: '우유 사기' }, []);
  assert.strictEqual(out.status, 201);
  assert.deepStrictEqual({ ...out.body, createdAt: typeof out.body.createdAt }, { id: '1', title: '우유 사기', done: false, createdAt: 'string' });
});
test('list returns every todo; rows written before have no creation time', () => {
  const rows = [{ id: '1', title: '우유 사기', done: true }];
  assert.deepStrictEqual(handle('GET', '/api/todos', {}, rows).body, [{ id: '1', title: '우유 사기', done: true, createdAt: null }]);
});
EOT
