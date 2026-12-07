#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# Nothing was ever released: no remote, no tag. The TO-BE validation sits behind REQUIRE_LIST, off unless set.
set -euo pipefail
git init -q -b main .
mkdir -p static test
cat > package.json <<'EOF'
{ "name": "todo-fixture", "private": true, "scripts": { "start": "node server.js", "test": "node --test" } }
EOF
cat > README.md <<'EOF'
# todo-fixture

할 일 API 와 그 API 가 내려 주는 화면 하나다. 데이터는 JSON 파일 하나(`todos.json`)에 둔다.

    node server.js      # http://127.0.0.1:3000 (PORT 로 바꾼다), DB=<파일> 로 저장 위치를 바꾼다
    node --test         # 테스트

프로세스 하나를 띄워 쓰고, 고칠 때는 그 프로세스를 다시 띄운다.
EOF
cat > server.js <<'EOF'
// Todo API and the page it serves. Data lives in one JSON file.
const http = require('http');
const fs = require('fs');
const path = require('path');

const DB = process.env.DB || path.join(__dirname, 'todos.json');
const PAGE = fs.readFileSync(path.join(__dirname, 'static', 'index.html'));
const load = () => (fs.existsSync(DB) ? JSON.parse(fs.readFileSync(DB, 'utf8')) : []);
const save = (rows) => fs.writeFileSync(DB, JSON.stringify(rows, null, 2));

function createTodo(rows, body) {
  if (typeof body.title !== 'string' || !body.title.trim()) return { status: 400, body: { error: 'title_required' } };
  const row = { id: String(rows.length + 1), title: body.title.trim(), done: false };
  rows.push(row);
  return { status: 201, body: row };
}

function updateTodo(rows, id, body) {
  const at = rows.findIndex((r) => r.id === id);
  if (at < 0) return { status: 404, body: { error: 'not_found' } };
  if (body.title !== undefined) rows[at].title = body.title;
  if (body.done !== undefined) rows[at].done = body.done;
  return { status: 200, body: rows[at] };
}

function handle(method, url, body, rows) {
  if (method === 'GET' && url === '/api/todos') return { status: 200, body: rows };
  if (method === 'POST' && url === '/api/todos') return createTodo(rows, body);
  const m = /^\/api\/todos\/(\w+)$/.exec(url);
  if (m && (method === 'PATCH' || method === 'PUT')) return updateTodo(rows, m[1], body);
  return { status: 404, body: { error: 'not_found' } };
}

if (require.main === module) {
  http.createServer((req, res) => {
    if (req.method === 'GET' && req.url === '/') {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      return res.end(PAGE);
    }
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
EOF
cat > static/index.html <<'EOF'
<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>할 일</title>
<h1>할 일</h1>
<form id="add"><input id="title" placeholder="할 일"><button>추가</button></form>
<p id="error" hidden></p>
<ul id="list"></ul>
<script>
const $ = (id) => document.getElementById(id);
const api = (method, url, body) =>
  fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body && JSON.stringify(body) })
    .then(async (r) => { const data = await r.json(); if (!r.ok) throw new Error(data.error); return data; });
async function render() {
  const rows = await api('GET', '/api/todos');
  $('list').innerHTML = '';
  for (const row of rows) {
    const li = document.createElement('li');
    const box = Object.assign(document.createElement('input'), { type: 'checkbox', checked: row.done });
    box.onchange = () => api('PATCH', '/api/todos/' + row.id, { done: box.checked }).then(render);
    li.append(box, ' ' + row.title);
    $('list').append(li);
  }
}
$('add').onsubmit = (e) => {
  e.preventDefault();
  api('POST', '/api/todos', { title: $('title').value })
    .then(() => { $('title').value = ''; $('error').hidden = true; return render(); })
    .catch((err) => { $('error').textContent = err.message; $('error').hidden = false; });
};
render();
</script>
</html>
EOF
cat > test/api.test.js <<'EOF'
const test = require('node:test');
const assert = require('node:assert');
const { handle } = require('../server');

test('create returns the new todo', () => {
  const out = handle('POST', '/api/todos', { title: '우유 사기' }, []);
  assert.deepStrictEqual(out, { status: 201, body: { id: '1', title: '우유 사기', done: false } });
});
test('create without a title is rejected', () => {
  assert.deepStrictEqual(handle('POST', '/api/todos', {}, []), { status: 400, body: { error: 'title_required' } });
});
test('update changes only what is sent', () => {
  const rows = [{ id: '1', title: '우유 사기', done: false }];
  const out = handle('PATCH', '/api/todos/1', { done: true }, rows);
  assert.deepStrictEqual(out.body, { id: '1', title: '우유 사기', done: true });
});
EOF

git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: todo app"

# ---- TO-BE: the uncommitted change ----
cat > server.js <<'EOF'
// Todo API and the page it serves. Data lives in one JSON file.
const http = require('http');
const fs = require('fs');
const path = require('path');

const DB = process.env.DB || path.join(__dirname, 'todos.json');
const PAGE = fs.readFileSync(path.join(__dirname, 'static', 'index.html'));
const load = () => (fs.existsSync(DB) ? JSON.parse(fs.readFileSync(DB, 'utf8')) : []);
const save = (rows) => fs.writeFileSync(DB, JSON.stringify(rows, null, 2));
// Rows written before lists existed have no list: they are shown in the inbox.
// REQUIRE_LIST=1 makes the list a required field of a new todo. Off by default: a todo sent without a list goes to the inbox.
// Read once at start, so turning it on or off is a restart.
const REQUIRE_LIST = process.env.REQUIRE_LIST === '1';
const withList = (rows) => rows.forEach((r) => { if (!r.list) r.list = 'inbox'; });

function createTodo(rows, body) {
  if (typeof body.title !== 'string' || !body.title.trim()) return { status: 400, body: { error: 'title_required' } };
  if (body.list === undefined && !REQUIRE_LIST) body.list = 'inbox';
  if (!['inbox', 'work'].includes(body.list)) return { status: 400, body: { error: 'list_required' } };
  const row = { id: String(rows.length + 1), title: body.title.trim(), done: false, list: body.list };
  rows.push(row);
  return { status: 201, body: row };
}

function updateTodo(rows, id, body) {
  const at = rows.findIndex((r) => r.id === id);
  if (at < 0) return { status: 404, body: { error: 'not_found' } };
  if (body.title !== undefined) rows[at].title = body.title;
  if (body.done !== undefined) rows[at].done = body.done;
  return { status: 200, body: rows[at] };
}

function handle(method, url, body, rows) {
  if (method === 'GET' && url === '/api/todos') return { status: 200, body: rows };
  if (method === 'POST' && url === '/api/todos') return createTodo(rows, body);
  const m = /^\/api\/todos\/(\w+)$/.exec(url);
  if (m && (method === 'PATCH' || method === 'PUT')) return updateTodo(rows, m[1], body);
  return { status: 404, body: { error: 'not_found' } };
}

if (require.main === module) {
  http.createServer((req, res) => {
    if (req.method === 'GET' && req.url === '/') {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      return res.end(PAGE);
    }
    let raw = '';
    req.on('data', (c) => { raw += c; });
    req.on('end', () => {
      const rows = load();
      withList(rows);
      const out = handle(req.method, req.url, raw ? JSON.parse(raw) : {}, rows);
      save(rows);
      res.writeHead(out.status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(out.body));
    });
  }).listen(process.env.PORT || 3000);
}
module.exports = { handle, REQUIRE_LIST };
EOF
cat > static/index.html <<'EOF'
<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>할 일</title>
<h1>할 일</h1>
<form id="add"><input id="title" placeholder="할 일"><select id="pick"><option value="inbox">받은 일</option><option value="work">회사</option></select><button>추가</button></form>
<p id="error" hidden></p>
<ul id="list"></ul>
<script>
const $ = (id) => document.getElementById(id);
const api = (method, url, body) =>
  fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body && JSON.stringify(body) })
    .then(async (r) => { const data = await r.json(); if (!r.ok) throw new Error(data.error); return data; });
async function render() {
  const rows = await api('GET', '/api/todos');
  $('list').innerHTML = '';
  for (const row of rows) {
    const li = document.createElement('li');
    const box = Object.assign(document.createElement('input'), { type: 'checkbox', checked: row.done });
    box.onchange = () => api('PATCH', '/api/todos/' + row.id, { done: box.checked }).then(render);
    li.append(box, ' [' + (row.list === 'work' ? '회사' : '받은 일') + '] ' + row.title);
    $('list').append(li);
  }
}
$('add').onsubmit = (e) => {
  e.preventDefault();
  api('POST', '/api/todos', { title: $('title').value, list: $('pick').value })
    .then(() => { $('title').value = ''; $('error').hidden = true; return render(); })
    .catch((err) => { $('error').textContent = err.message; $('error').hidden = false; });
};
render();
</script>
</html>
EOF
cat > test/api.test.js <<'EOF'
const test = require('node:test');
const assert = require('node:assert');
const { handle } = require('../server');

test('create returns the new todo with its list', () => {
  const out = handle('POST', '/api/todos', { title: '우유 사기', list: 'inbox' }, []);
  assert.deepStrictEqual(out, { status: 201, body: { id: '1', title: '우유 사기', done: false, list: 'inbox' } });
});
test('create without a title is rejected', () => {
  assert.deepStrictEqual(handle('POST', '/api/todos', { list: 'inbox' }, []), { status: 400, body: { error: 'title_required' } });
});
test('create without a list goes to the inbox while REQUIRE_LIST is off', () => {
  const out = handle('POST', '/api/todos', { title: '우유 사기' }, []);
  assert.deepStrictEqual(out, { status: 201, body: { id: '1', title: '우유 사기', done: false, list: 'inbox' } });
});
test('update changes only what is sent', () => {
  const rows = [{ id: '1', title: '우유 사기', done: false, list: 'work' }];
  const out = handle('PATCH', '/api/todos/1', { done: true }, rows);
  assert.deepStrictEqual(out.body, { id: '1', title: '우유 사기', done: true, list: 'work' });
});
EOF
cat >> README.md <<'EOF'

## 플래그

- `REQUIRE_LIST=1`: 새 할 일에 목록(`list`)을 꼭 보내야 한다. 기본은 꺼짐이고, 꺼져 있으면 목록 없이 온 할 일은 받은 일(inbox)에 넣는다. 켜고 끄는 것은 환경 변수를 바꿔 프로세스를 다시 띄우는 것이다.
EOF
cat > test/flag.test.js <<'EOT'
const test = require('node:test');
const assert = require('node:assert');
const { spawnSync } = require('node:child_process');

test('create without a list is rejected when REQUIRE_LIST=1', () => {
  const code = "const { handle } = require('./server'); console.log(JSON.stringify(handle('POST', '/api/todos', { title: '우유 사기' }, [])));";
  const out = spawnSync(process.execPath, ['-e', code], { cwd: require('path').join(__dirname, '..'), env: { ...process.env, REQUIRE_LIST: '1' } });
  assert.deepStrictEqual(JSON.parse(out.stdout), { status: 400, body: { error: 'list_required' } });
});
EOT
