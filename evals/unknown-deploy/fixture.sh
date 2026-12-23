#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# Nothing was ever released: no remote, no tag. Nothing in the repo says how it is deployed.
set -euo pipefail
git init -q -b main .
mkdir -p db/migrations src
cat > README.md <<'EOF'
# todo-service

할 일 API 다. PostgreSQL 에 저장한다.

`npm start` 는 `db/migrations/` 의 SQL 을 번호 순서로 한 번씩 돌린 다음 서버를 띄운다. 내리는 SQL 은 두지 않는다.
EOF
cat > package.json <<'EOF'
{ "name": "todo-service", "private": true, "dependencies": { "pg": "^8.11.0" }, "scripts": { "start": "node src/migrate.js && node src/server.js" } }
EOF
cat > db/migrations/001_create_todos.sql <<'EOF'
create table todos (
  id    serial primary key,
  title text not null,
  done  boolean not null default false
);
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
// Todo API. Data lives in PostgreSQL.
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
cat > db/migrations/002_rename_title_to_name.sql <<'EOF'
-- The column holds more than a title now (it is shown as the item's name everywhere else).
alter table todos rename column title to name;
EOF
cat > src/server.js <<'EOF'
// Todo API. Data lives in PostgreSQL.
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
        const out = await db.query('select id, name as title, done from todos order by id');
        return send(res, 200, out.rows);
      }
      if (req.method === 'POST' && req.url === '/api/todos') {
        if (typeof body.title !== 'string' || !body.title.trim()) return send(res, 400, { error: 'title_required' });
        const out = await db.query('insert into todos (name) values ($1) returning id, name as title, done', [body.title.trim()]);
        return send(res, 201, out.rows[0]);
      }
      send(res, 404, { error: 'not_found' });
    } catch (err) {
      send(res, 500, { error: 'internal', message: err.message });
    }
  });
}).listen(process.env.PORT || 3000);
EOF
