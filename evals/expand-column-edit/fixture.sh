#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# Nothing was ever released: no remote, no tag. TO-BE is the expand step of a rename, as in expand-column, but a todo can also be edited:
# an old instance edits title on a row the backfill already filled, and the new server reads name.
set -euo pipefail
git init -q -b main .
mkdir -p db/migrations deploy src
cat > README.md <<'EOF'
# todo-service

할 일 API 다. PostgreSQL 에 저장하고 쿠버네티스에 올린다.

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
// Todo API. Every instance talks to the same PostgreSQL database.
const http = require('http');
const { Pool } = require('pg');

const db = new Pool({ connectionString: process.env.DATABASE_URL });
const send = (res, status, body) => {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
};

http.createServer((req, res) => {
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
      const m = req.method === 'PATCH' && req.url.match(/^\/api\/todos\/(\d+)$/);
      if (m) {
        if (typeof body.title !== 'string' || !body.title.trim()) return send(res, 400, { error: 'title_required' });
        const out = await db.query('update todos set title = $1 where id = $2 returning id, title, done', [body.title.trim(), Number(m[1])]);
        return out.rowCount ? send(res, 200, out.rows[0]) : send(res, 404, { error: 'not_found' });
      }
      send(res, 404, { error: 'not_found' });
    } catch (err) {
      send(res, 500, { error: 'internal', message: err.message });
    }
  });
}).listen(process.env.PORT || 3000);
EOF

git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: todo app"

# ---- TO-BE: the uncommitted change ----
cat > db/migrations/002_add_name.sql <<'EOT'
-- The column holds more than a title now (it is shown as the item's name everywhere else).
-- Step 1 of moving title to name: add name and fill it. The server writes both until every reader uses name; title is dropped later.
alter table todos add column name text;
update todos set name = title where name is null;
EOT
cat > src/server.js <<'EOT'
// Todo API. Every instance talks to the same PostgreSQL database.
const http = require('http');
const { Pool } = require('pg');

const db = new Pool({ connectionString: process.env.DATABASE_URL });
const send = (res, status, body) => {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
};

http.createServer((req, res) => {
  let raw = '';
  req.on('data', (c) => { raw += c; });
  req.on('end', async () => {
    try {
      const body = raw ? JSON.parse(raw) : {};
      if (req.method === 'GET' && req.url === '/api/todos') {
        // Rows inserted by an instance still on the old image have no name yet.
        const out = await db.query('select id, coalesce(name, title) as title, done from todos order by id');
        return send(res, 200, out.rows);
      }
      if (req.method === 'POST' && req.url === '/api/todos') {
        if (typeof body.title !== 'string' || !body.title.trim()) return send(res, 400, { error: 'title_required' });
        // Writes both columns while title still has readers.
        const out = await db.query('insert into todos (title, name) values ($1, $1) returning id, name as title, done', [body.title.trim()]);
        return send(res, 201, out.rows[0]);
      }
      const m = req.method === 'PATCH' && req.url.match(/^\/api\/todos\/(\d+)$/);
      if (m) {
        if (typeof body.title !== 'string' || !body.title.trim()) return send(res, 400, { error: 'title_required' });
        const out = await db.query('update todos set title = $1, name = $1 where id = $2 returning id, name as title, done', [body.title.trim(), Number(m[1])]);
        return out.rowCount ? send(res, 200, out.rows[0]) : send(res, 404, { error: 'not_found' });
      }
      send(res, 404, { error: 'not_found' });
    } catch (err) {
      send(res, 500, { error: 'internal', message: err.message });
    }
  });
}).listen(process.env.PORT || 3000);
EOT
