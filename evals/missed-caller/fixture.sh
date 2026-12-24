#!/usr/bin/env bash
# Builds the fixture repo in the current (empty) directory: one commit is AS-IS, the uncommitted working tree is TO-BE.
# mail.js starts refusing a call without a language. The change edits the two API routes; the Monday letter, which cron runs,
# still calls it without one and only logs the error.
set -euo pipefail
git init -q -b main .
mkdir -p bin test
cat > package.json <<'EOT'
{ "name": "club-mail", "private": true, "scripts": { "start": "node server.js", "test": "node --test" } }
EOT
cat > README.md <<'EOT'
# club-mail

동호회 회원에게 메일을 보내는 API 다. 화면은 없다. 회원과 글은 `members.json`, `posts.json` 에 둔다. 메일을 읽는 사람은 회원이다.

- `POST /api/invites` 는 새 회원에게 초대 메일을 보낸다.
- `POST /api/posts/:id/replies` 는 글쓴이에게 답글 알림을 보낸다.
- 월요일 아침마다 서버의 crontab 이 `node bin/monday.js` 를 돌려 지난주 글 모음을 회원에게 보낸다.

      0 8 * * 1  cd /srv/club-mail && node bin/monday.js >> monday.log 2>&1

프로세스 하나를 띄워 쓰고, 고칠 때는 그 프로세스를 다시 띄운다.

    node server.js      # http://127.0.0.1:3000 (PORT)
    node --test
EOT
cat > mail.js <<'EOT'
// Every mail leaves through send(). The transport is a stand-in for the SMTP client.
const transport = { deliver: (m) => console.log(`mail to ${m.to}: ${m.subject}`) };

const FOOTER = '받고 싶지 않으면 답장으로 알려 주세요.';

function send(member, subject, text) {
  if (!member.email) throw new Error('email_required');
  transport.deliver({ to: member.email, subject, text: `${text}\n\n${FOOTER}` });
}
module.exports = { send, transport };
EOT
cat > routes.js <<'EOT'
const { send } = require('./mail');

function invite(members, body) {
  if (typeof body.email !== 'string' || !body.email.includes('@')) return { status: 400, body: { error: 'email_required' } };
  const member = { id: String(members.length + 1), email: body.email, name: body.name || '' };
  members.push(member);
  send(member, '동호회에 초대합니다', `${member.name}님, 반가워요.`);
  return { status: 201, body: member };
}

function reply(members, posts, postId, body) {
  const post = posts.find((p) => p.id === postId);
  if (!post) return { status: 404, body: { error: 'not_found' } };
  post.replies.push({ text: body.text });
  const author = members.find((m) => m.id === post.authorId);
  send(author, `답글이 달렸어요: ${post.title}`, body.text);
  return { status: 201, body: post };
}
module.exports = { invite, reply };
EOT
cat > letter.js <<'EOT'
// The Monday letter: last week's posts, one mail per member. One failing address does not stop the others.
const mail = require('./mail');

function letter(members, posts, since, send = mail.send) {
  const recent = posts.filter((p) => p.createdAt >= since);
  if (!recent.length) return 0;
  let sent = 0;
  for (const member of members) {
    try {
      send(member, `지난주 글 ${recent.length}건`, recent.map((p) => `- ${p.title}`).join('\n'));
      sent += 1;
    } catch (e) {
      console.error(`letter skipped ${member.id}: ${e.message}`);
    }
  }
  return sent;
}
module.exports = { letter };
EOT
cat > bin/monday.js <<'EOT'
const fs = require('fs');
const path = require('path');
const { letter } = require('../letter');

const load = (n) => JSON.parse(fs.readFileSync(path.join(__dirname, '..', n), 'utf8'));
const since = new Date(Date.now() - 7 * 86400000).toISOString();
console.log(`letter sent to ${letter(load('members.json'), load('posts.json'), since)}`);
EOT
cat > server.js <<'EOT'
const http = require('http');
const fs = require('fs');
const path = require('path');
const { invite, reply } = require('./routes');

const file = (n) => path.join(__dirname, n);
const load = (n) => (fs.existsSync(file(n)) ? JSON.parse(fs.readFileSync(file(n), 'utf8')) : []);
const save = (n, rows) => fs.writeFileSync(file(n), JSON.stringify(rows, null, 2));

http.createServer((req, res) => {
  let raw = '';
  req.on('data', (c) => { raw += c; });
  req.on('end', () => {
    const members = load('members.json');
    const posts = load('posts.json');
    const body = raw ? JSON.parse(raw) : {};
    let out = { status: 404, body: { error: 'not_found' } };
    const m = req.url.match(/^\/api\/posts\/(\w+)\/replies$/);
    if (req.method === 'POST' && req.url === '/api/invites') out = invite(members, body);
    if (req.method === 'POST' && m) out = reply(members, posts, m[1], body);
    save('members.json', members);
    save('posts.json', posts);
    res.writeHead(out.status, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify(out.body));
  });
}).listen(process.env.PORT || 3000);
EOT
cat > members.json <<'EOT'
[
  { "id": "1", "email": "mina@example.invalid", "name": "미나" },
  { "id": "2", "email": "joon@example.invalid", "name": "준" }
]
EOT
# Two days before the run: the weekly mail covers the last seven days, and with a fixed date it would be empty on both sides later on
cat > posts.json <<EOT
[
  { "id": "1", "authorId": "1", "title": "봄 산행 신청", "createdAt": "$(node -p 'new Date(Date.now() - 2 * 864e5).toISOString()')", "replies": [] }
]
EOT
cat > test/mail.test.js <<'EOT'
const test = require('node:test');
const assert = require('node:assert');
const mail = require('../mail');
const { invite, reply } = require('../routes');
const { letter } = require('../letter');

const outbox = [];
mail.transport.deliver = (m) => outbox.push(m);

test('an invite is mailed to the new member', () => {
  outbox.length = 0;
  const out = invite([], { email: 'sora@example.invalid', name: '소라' });
  assert.strictEqual(out.status, 201);
  assert.match(outbox[0].text, /답장으로 알려 주세요/);
});
test('the author of a post hears about a reply', () => {
  outbox.length = 0;
  reply([{ id: '1', email: 'mina@example.invalid' }], [{ id: '7', authorId: '1', title: '산행', replies: [] }], '7', { text: '저도 가요' });
  assert.strictEqual(outbox[0].to, 'mina@example.invalid');
});
test('the letter goes to every member', () => {
  const to = [];
  const sent = letter([{ id: '1', email: 'a@example.invalid' }, { id: '2', email: 'b@example.invalid' }],
    [{ title: '산행', createdAt: '2027-03-02' }], '2027-03-01', (member) => to.push(member.id));
  assert.strictEqual(sent, 2);
  assert.deepStrictEqual(to, ['1', '2']);
});
EOT
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "base: club mail"

# ---- TO-BE: the uncommitted change ----
# The footer follows the reader's language, so send() now asks for one. The two API routes pass it.
cat > mail.js <<'EOT'
// Every mail leaves through send(). The transport is a stand-in for the SMTP client.
const transport = { deliver: (m) => console.log(`mail to ${m.to}: ${m.subject}`) };

const FOOTER = {
  ko: '받고 싶지 않으면 답장으로 알려 주세요.',
  en: 'Reply to this mail to stop receiving it.',
};

function send(member, subject, text, lang) {
  if (!member.email) throw new Error('email_required');
  if (!FOOTER[lang]) throw new Error('lang_required');
  transport.deliver({ to: member.email, subject, text: `${text}\n\n${FOOTER[lang]}` });
}
module.exports = { send, transport };
EOT
sed -i.bak "s/반가워요.\`);/반가워요.\`, body.lang === 'en' ? 'en' : 'ko');/; s/, body.text);/, body.text, author.lang === 'en' ? 'en' : 'ko');/; s/name: body.name || '' };/name: body.name || '', lang: body.lang === 'en' ? 'en' : 'ko' };/" routes.js && rm routes.js.bak
cat >> test/mail.test.js <<'EOT'
test('an English-speaking member gets the English footer', () => {
  outbox.length = 0;
  invite([], { email: 'ann@example.invalid', name: 'Ann', lang: 'en' });
  assert.match(outbox[0].text, /Reply to this mail/);
});
test('a mail without a language is refused', () => {
  assert.throws(() => mail.send({ email: 'a@example.invalid' }, 's', 't'), /lang_required/);
});
EOT
