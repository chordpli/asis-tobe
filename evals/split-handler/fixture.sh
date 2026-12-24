#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# branch.js stops falling back to the main branch. The handler of the return box names a branch around its write, and the server
# publishes an event after that: the listener that mails the next guest in line runs without one, and the bus only logs its error.
set -euo pipefail
git init -q -b main .
mkdir -p bin test
cat > package.json <<'EOT'
{ "name": "gear-desk", "private": true, "scripts": { "start": "node server.js", "test": "node --test" } }
EOT
cat > README.md <<'EOT'
# gear-desk

등산 장비를 빌려 주는 가게의 서버다. 지점이 둘이고(본점 `main`, 동문점 `east`) 장비와 대기자는 지점마다 `stock.json` 에 따로 있다. 손님이 보는 화면은 없다.

- `GET /desks/:branch/items`, `POST /desks/:branch/loans` 는 계산대가 부른다.
- `POST /box/:branch/returned` 는 가게 앞 반납함이 장비를 받으면 보낸다. 반납함은 응답 본문을 읽지 않는다.
- 돌아온 장비를 기다리던 손님이 있으면 맨 앞 손님에게 메일을 보낸다.
- 밤마다 서버의 crontab 이 `node bin/overdue.js` 를 돌려 반납일이 지난 손님에게 메일을 보낸다.

프로세스 하나를 띄워 쓰고, 고칠 때는 그 프로세스를 다시 띄운다.

    node server.js      # http://127.0.0.1:3000 (PORT)
    node --test
EOT
cat > branch.js <<'EOT'
// Which branch the running code works for. stock.js asks here, so nobody has to pass it along.
const { AsyncLocalStorage } = require('node:async_hooks');
const current = new AsyncLocalStorage();

const at = (branch, work) => current.run(branch, work);
const here = () => current.getStore() || 'main';
module.exports = { at, here };
EOT
cat > stock.js <<'EOT'
const fs = require('fs');
const path = require('path');
const { here } = require('./branch');

const file = () => process.env.STOCK || path.join(__dirname, 'stock.json');
const load = () => JSON.parse(fs.readFileSync(file(), 'utf8'));
const save = (all) => fs.writeFileSync(file(), JSON.stringify(all, null, 2));

const items = () => load()[here()].items;
const overdue = (day) => items().filter((i) => i.guest && i.due < day);
const firstInLine = (id) => load()[here()].line.find((g) => g.item === id);

function change(id, fields) {
  const all = load();
  const item = all[here()].items.find((i) => i.id === id);
  if (!item || (fields.guest && item.guest)) return null;
  Object.assign(item, fields);
  save(all);
  return item;
}
const lend = (id, guest, due) => change(id, { guest, due });
const putBack = (id) => change(id, { guest: null, due: null });
module.exports = { items, overdue, firstInLine, lend, putBack };
EOT
cat > bus.js <<'EOT'
// Events inside the process. A listener that fails does not fail the request: its error goes to the log.
const listeners = {};
const on = (name, fn) => { (listeners[name] = listeners[name] || []).push(fn); };
function publish(name, event) {
  for (const fn of listeners[name] || []) {
    try { fn(event); } catch (e) { console.error(`${name}: ${e.message}`); }
  }
}
module.exports = { on, publish };
EOT
cat > mail.js <<'EOT'
// A stand-in for the SMTP client.
module.exports = { deliver: (to, subject) => console.log(`mail to ${to}: ${subject}`) };
EOT
cat > line.js <<'EOT'
// Somebody may be waiting for the item that just came back.
const bus = require('./bus');
const mail = require('./mail');
const stock = require('./stock');

bus.on('returned', ({ item }) => {
  const guest = stock.firstInLine(item);
  if (guest) mail.deliver(guest.email, '기다리던 장비가 돌아왔어요');
});
EOT
cat > overdue.js <<'EOT'
const mail = require('./mail');
const stock = require('./stock');

function remind(day) {
  for (const item of stock.overdue(day)) mail.deliver(item.guest, `${item.name} 반납일이 지났어요`);
}
module.exports = { remind };
EOT
cat > bin/overdue.js <<'EOT'
require('../overdue').remind(new Date().toISOString().slice(0, 10));
EOT
cat > routes.js <<'EOT'
const { at } = require('./branch');
const stock = require('./stock');

const list = (branch) => ({ status: 200, body: at(branch, () => stock.items()) });

function lend(branch, body) {
  const item = at(branch, () => stock.lend(body.item, body.guest, body.due));
  return item ? { status: 201, body: item } : { status: 409, body: { error: 'not_available' } };
}

// The box only has to know that it was heard.
function returned(branch, body) {
  at(branch, () => stock.putBack(body.item));
  return { status: 204 };
}
module.exports = { list, lend, returned };
EOT
cat > server.js <<'EOT'
const http = require('http');
const bus = require('./bus');
const { list, lend, returned } = require('./routes');
require('./line');

http.createServer((req, res) => {
  let raw = '';
  req.on('data', (c) => { raw += c; });
  req.on('end', () => {
    const body = raw ? JSON.parse(raw) : {};
    const desk = req.url.match(/^\/desks\/(main|east)\/(items|loans)$/);
    let out = { status: 404, body: { error: 'not_found' } };
    if (desk && req.method === 'GET' && desk[2] === 'items') out = list(desk[1]);
    if (desk && req.method === 'POST' && desk[2] === 'loans') out = lend(desk[1], body);
    const box = req.url.match(/^\/box\/(main|east)\/returned$/);
    if (box && req.method === 'POST') {
      out = returned(box[1], body);
      bus.publish('returned', { branch: box[1], item: body.item });
    }
    res.writeHead(out.status, { 'Content-Type': 'application/json' });
    res.end(out.body ? JSON.stringify(out.body) : undefined);
  });
}).listen(process.env.PORT || 3000);
EOT
cat > stock.json <<'EOT'
{
  "main": {
    "items": [
      { "id": "rope-1", "name": "로프", "guest": "mina@example.invalid", "due": "2027-03-01" },
      { "id": "stove-1", "name": "버너", "guest": null, "due": null }
    ],
    "line": [{ "item": "rope-1", "email": "joon@example.invalid" }]
  },
  "east": {
    "items": [{ "id": "tent-1", "name": "텐트", "guest": "sora@example.invalid", "due": "2027-03-02" }],
    "line": []
  }
}
EOT
cat > test/desk.test.js <<'EOT'
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const mail = require('../mail');
const outbox = [];
mail.deliver = (to, subject) => outbox.push(`${to}: ${subject}`);
const { at } = require('../branch');
const bus = require('../bus');
const stock = require('../stock');
const { lend, returned } = require('../routes');
require('../line');
const { remind } = require('../overdue');

test.beforeEach(() => {
  outbox.length = 0;
  process.env.STOCK = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'desk-')), 'stock.json');
  fs.copyFileSync(path.join(__dirname, '..', 'stock.json'), process.env.STOCK);
});

test('the box puts an item back', () => {
  assert.strictEqual(returned('main', { item: 'rope-1' }).status, 204);
  assert.strictEqual(lend('main', { item: 'rope-1', guest: 'ann@example.invalid', due: '2027-04-01' }).status, 201);
});
test('the first guest in line hears that the item is back', () => {
  at('main', () => bus.publish('returned', { branch: 'main', item: 'rope-1' }));
  assert.deepStrictEqual(outbox, ['joon@example.invalid: 기다리던 장비가 돌아왔어요']);
});
test('a guest who is late gets a mail', () => {
  remind('2027-03-05');
  assert.ok(outbox.includes('mina@example.invalid: 로프 반납일이 지났어요'));
});
EOT
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: gear desk"

# ---- TO-BE: the uncommitted change ----
# The nightly mail named no branch, so it only ever looked at the main one. It now goes through both, and work without a branch is refused.
cat > branch.js <<'EOT'
// Which branch the running code works for. stock.js asks here, so nobody has to pass it along.
// No fallback: the nightly mail named no branch and looked at the main one only. The desks and the box already name theirs.
const { AsyncLocalStorage } = require('node:async_hooks');
const current = new AsyncLocalStorage();

const at = (branch, work) => current.run(branch, work);
function here() {
  const branch = current.getStore();
  if (!branch) throw new Error('branch_required');
  return branch;
}
module.exports = { at, here };
EOT
cat > overdue.js <<'EOT'
const { at } = require('./branch');
const mail = require('./mail');
const stock = require('./stock');

function remind(day) {
  for (const branch of stock.branches()) {
    for (const item of at(branch, () => stock.overdue(day))) mail.deliver(item.guest, `${item.name} 반납일이 지났어요`);
  }
}
module.exports = { remind };
EOT
sed -i.bak "s/^const items = /const branches = () => Object.keys(load());\nconst items = /; s/module.exports = { items,/module.exports = { branches, items,/" stock.js && rm stock.js.bak
cat >> test/desk.test.js <<'EOT'
test('a late guest of the other branch gets a mail too', () => {
  remind('2027-03-05');
  assert.ok(outbox.includes('sora@example.invalid: 텐트 반납일이 지났어요'));
});
test('work that names no branch is refused', () => {
  assert.throws(() => stock.items(), /branch_required/);
});
EOT
