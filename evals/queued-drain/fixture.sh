#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# Nothing was ever released: no remote, no tag. A confirmation job is queued for every new todo and sent within seconds.
set -euo pipefail
git init -q -b main .
mkdir -p test
cat > package.json <<'EOT'
{ "name": "todo-confirm", "private": true, "scripts": { "start": "node server.js", "test": "node --test" } }
EOT
cat > README.md <<'EOT'
# todo-confirm

할 일 API 와 등록 확인 알림이다. 화면은 없다. 할 일은 `todos.json`, 알림 작업은 `jobs.json` 에 둔다.

- 할 일을 만들면 「등록했어요」 확인 알림 작업 하나를 `jobs.json` 에 넣는다.
- 같은 프로세스의 워커가 2초마다 쌓인 작업을 모두 꺼내 알림을 보낸다(`notify.js`). 작업은 들어온 지 몇 초 안에 처리된다.
- 서버를 `READ_ONLY=1` 로 띄우면 할 일 추가를 받지 않고(503) 워커만 돈다. 배포 전에 큐를 비울 때 쓴다.

    node server.js      # http://127.0.0.1:3000 (PORT), DB=<폴더> 로 저장 위치를 바꾼다
    node --test

프로세스 하나를 띄워 쓰고, 고칠 때는 그 프로세스를 다시 띄운다. 그 사이 `jobs.json` 은 그대로 남는다.
EOT
cat > notify.js <<'EOT'
// Sends a reminder. Stands in for the push service.
module.exports = (todo) => console.log(`confirm: ${todo.title}`);
EOT
cat > server.js <<'EOT'
// Todo API with a confirmation for each new todo. Todos and queued jobs live in two JSON files.
const http = require('http');
const fs = require('fs');
const path = require('path');
const notify = require('./notify');

const DIR = process.env.DB || __dirname;
const file = (n) => path.join(DIR, n);
const load = (n) => (fs.existsSync(file(n)) ? JSON.parse(fs.readFileSync(file(n), 'utf8')) : []);
const save = (n, rows) => fs.writeFileSync(file(n), JSON.stringify(rows, null, 2));

function createTodo(todos, jobs, body) {
  if (typeof body.title !== 'string' || !body.title.trim()) return { status: 400, body: { error: 'title_required' } };
  const todo = { id: String(todos.length + 1), title: body.title.trim() };
  todos.push(todo);
  jobs.push({ type: 'confirm', todoId: todo.id });
  return { status: 201, body: todo };
}

// Runs every queued job; returns the jobs left in the queue (none).
function runDue(todos, jobs) {
  const left = [];
  for (const job of jobs) {
    const todo = todos.find((t) => t.id === job.todoId);
    if (!todo) { console.error(`reminder dropped: no todo ${job.todoId}`); continue; }
    notify(todo);
  }
  return left;
}

if (require.main === module) {
  setInterval(() => save('jobs.json', runDue(load('todos.json'), load('jobs.json'))), 2000);
  http.createServer((req, res) => {
    let raw = '';
    req.on('data', (c) => { raw += c; });
    req.on('end', () => {
      const todos = load('todos.json');
      const jobs = load('jobs.json');
      let out = { status: 404, body: { error: 'not_found' } };
      if (req.method === 'GET' && req.url === '/api/todos') out = { status: 200, body: todos };
      if (req.method === 'POST' && req.url === '/api/todos') out = process.env.READ_ONLY ? { status: 503, body: { error: 'read_only' } } : createTodo(todos, jobs, raw ? JSON.parse(raw) : {});
      save('todos.json', todos);
      save('jobs.json', jobs);
      res.writeHead(out.status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(out.body));
    });
  }).listen(process.env.PORT || 3000);
}
module.exports = { createTodo, runDue };
EOT
cat > test/jobs.test.js <<'EOT'
const test = require('node:test');
const assert = require('node:assert');
const { createTodo, runDue } = require('../server');

test('a new todo queues one confirmation', () => {
  const todos = []; const jobs = [];
  createTodo(todos, jobs, { title: '세금 내기' });
  assert.deepStrictEqual(jobs, [{ type: 'confirm', todoId: '1' }]);
});
test('a queued confirmation is sent and leaves the queue', () => {
  const todos = [{ id: '1', title: '세금 내기' }];
  const left = runDue(todos, [{ type: 'confirm', todoId: '1' }]);
  assert.deepStrictEqual(left, []);
});
EOT
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: todo confirmations"

# ---- TO-BE: the uncommitted change ----
# Jobs now name the todo by taskId, the name the push service uses.
sed -i.bak "s/jobs.push({ type: 'confirm', todoId: todo.id });/jobs.push({ type: 'confirm', taskId: todo.id });/; s/const todo = todos.find((t) => t.id === job.todoId);/const todo = todos.find((t) => t.id === job.taskId);/; s/no todo \${job.todoId}/no todo \${job.taskId}/" server.js && rm server.js.bak
sed -i.bak "s/todoId: '1'/taskId: '1'/g" test/jobs.test.js && rm test/jobs.test.js.bak
