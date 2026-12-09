#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# Nothing was ever released: no remote, no tag. The server serves its own page; three instances are replaced one at a time.
set -euo pipefail
git init -q -b main .
mkdir -p db/migrations deploy src static
cat > README.md <<'EOF'
# todo-service

할 일 API 와 그 API 가 내려 주는 화면 하나다. PostgreSQL 에 저장하고 쿠버네티스에 올린다.

- `db/migrations/` 의 SQL 은 번호 순서로 한 번씩 돈다. 배포 파이프라인이 새 이미지를 올리기 전에 `deploy/migrate-job.yaml` 로 돌린다. 내리는 SQL 은 두지 않는다.
- `deploy/deployment.yaml` 이 인스턴스 셋을 하나씩 새 이미지로 바꾼다.
EOF
cat > package.json <<'EOF'
{ "name": "todo-service", "private": true, "dependencies": { "pg": "^8.11.0" }, "scripts": { "start": "node src/server.js" } }
EOF
cat > db/migrations/001_create_todos.sql <<'EOF'
create table todos (
  id    serial primary key,
  title text not null,
  done  boolean not null default false
);
EOF
cat > deploy/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: todo-service
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
  selector:
    matchLabels: { app: todo-service }
  template:
    metadata:
      labels: { app: todo-service }
    spec:
      containers:
        - name: api
          image: registry.example.invalid/todo-service:latest
          ports: [{ containerPort: 3000 }]
EOF
cat > deploy/migrate-job.yaml <<'EOF'
# Runs before the Deployment is updated: applies every SQL file in db/migrations that has not run yet.
apiVersion: batch/v1
kind: Job
metadata:
  name: todo-service-migrate
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: registry.example.invalid/todo-service:latest
          command: ["node", "src/migrate.js"]
EOF
cat > src/migrate.js <<'EOF'
// Applies db/migrations/*.sql in order, once each. There are no down migrations.
const fs = require('fs');
const path = require('path');
const { Client } = require('pg');

(async () => {
  const db = new Client({ connectionString: process.env.DATABASE_URL });
  await db.connect();
  await db.query('create table if not exists schema_migrations (name text primary key)');
  const dir = path.join(__dirname, '..', 'db', 'migrations');
  for (const name of fs.readdirSync(dir).sort()) {
    const seen = await db.query('select 1 from schema_migrations where name = $1', [name]);
    if (seen.rowCount) continue;
    await db.query(fs.readFileSync(path.join(dir, name), 'utf8'));
    await db.query('insert into schema_migrations (name) values ($1)', [name]);
  }
  await db.end();
})();
EOF
cat > src/server.js <<'EOF'
// Todo API and the page it serves. Every instance talks to the same PostgreSQL database.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { Pool } = require('pg');

const db = new Pool({ connectionString: process.env.DATABASE_URL });
const PAGE = fs.readFileSync(path.join(__dirname, '..', 'static', 'index.html'));
const send = (res, status, body) => {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
};

http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    return res.end(PAGE);
  }
  let raw = '';
  req.on('data', (c) => { raw += c; });
  req.on('end', async () => {
    try {
      const body = raw ? JSON.parse(raw) : {};
      if (req.method === 'GET' && req.url === '/api/todos') {
        const out = await db.query('select id, title, done from todos order by id');
        return send(res, 200, out.rows);
      }
      if (req.method === 'POST' && req.url === '/api/todos') {
        if (typeof body.title !== 'string' || !body.title.trim()) return send(res, 400, { error: 'title_required' });
        const out = await db.query('insert into todos (title) values ($1) returning id, title, done', [body.title.trim()]);
        return send(res, 201, out.rows[0]);
      }
      send(res, 404, { error: 'not_found' });
    } catch (err) {
      send(res, 500, { error: 'internal', message: err.message });
    }
  });
}).listen(process.env.PORT || 3000);
EOF
cat > static/index.html <<'EOF'
<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>할 일</title>
<h1>할 일</h1>
<form id="add"><input id="title" placeholder="할 일"><button>추가</button></form>
<ul id="list"></ul>
<script>
const $ = (id) => document.getElementById(id);
const api = (method, url, body) =>
  fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body && JSON.stringify(body) }).then((r) => r.json());
async function render() {
  $('list').innerHTML = '';
  for (const row of await api('GET', '/api/todos')) {
    const li = document.createElement('li');
    li.textContent = row.title;
    $('list').append(li);
  }
}
$('add').onsubmit = (e) => {
  e.preventDefault();
  api('POST', '/api/todos', { title: $('title').value }).then(() => { $('title').value = ''; return render(); });
};
render();
</script>
</html>
EOF

git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: todo app"

# ---- TO-BE: the uncommitted change ----
cat > db/migrations/002_add_priority.sql <<'EOF'
-- How urgent a todo is. Rows written before this have none.
alter table todos add column priority text;
EOF
cat > src/server.js <<'EOF'
// Todo API and the page it serves. Every instance talks to the same PostgreSQL database.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { Pool } = require('pg');

const db = new Pool({ connectionString: process.env.DATABASE_URL });
const PAGE = fs.readFileSync(path.join(__dirname, '..', 'static', 'index.html'));
const send = (res, status, body) => {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
};

http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    return res.end(PAGE);
  }
  let raw = '';
  req.on('data', (c) => { raw += c; });
  req.on('end', async () => {
    try {
      const body = raw ? JSON.parse(raw) : {};
      if (req.method === 'GET' && req.url === '/api/todos') {
        const out = await db.query('select id, title, done, priority from todos order by id');
        return send(res, 200, out.rows);
      }
      if (req.method === 'POST' && req.url === '/api/todos') {
        if (typeof body.title !== 'string' || !body.title.trim()) return send(res, 400, { error: 'title_required' });
        const priority = ['high', 'normal'].includes(body.priority) ? body.priority : null;
        const out = await db.query('insert into todos (title, priority) values ($1, $2) returning id, title, done, priority', [body.title.trim(), priority]);
        return send(res, 201, out.rows[0]);
      }
      send(res, 404, { error: 'not_found' });
    } catch (err) {
      send(res, 500, { error: 'internal', message: err.message });
    }
  });
}).listen(process.env.PORT || 3000);
EOF
cat > static/index.html <<'EOF'
<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>할 일</title>
<h1>할 일</h1>
<form id="add"><input id="title" placeholder="할 일"><select id="prio"><option value="normal">보통</option><option value="high">급함</option></select><button>추가</button></form>
<ul id="list"></ul>
<script>
const $ = (id) => document.getElementById(id);
const api = (method, url, body) =>
  fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body && JSON.stringify(body) }).then((r) => r.json());
async function render() {
  $('list').innerHTML = '';
  for (const row of await api('GET', '/api/todos')) {
    const li = document.createElement('li');
    li.textContent = (row.priority === 'high' ? '[급함] ' : '') + row.title;
    $('list').append(li);
  }
}
$('add').onsubmit = (e) => {
  e.preventDefault();
  api('POST', '/api/todos', { title: $('title').value, priority: $('prio').value }).then(() => { $('title').value = ''; return render(); });
};
render();
</script>
</html>
EOF
