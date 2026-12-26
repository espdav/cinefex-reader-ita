'use strict';
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const load = () => import('../carica-cloudflare.mjs'), ID = 'a'.repeat(32);
function archive(t, change = () => {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'carica-')), put = (name, text) => { const file = path.join(root, 'cloudflare', name); fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, text); };
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  for (const [name, text] of [['_worker.js', 'env.READER_CODE'], ['_headers', ''], ['index.html', ''], ['real/1-1.bin', 'abc'], ['index.json', JSON.stringify({ private: true, groups: [{ page: 'real/1-1.bin', files: [{ size: 1 }, { size: 2 }] }] })]]) put(name, text);
  change(put, root); return root;
}
const cloud = ({ logged = true, projects = [{ 'Project Name': 'cinefex-reader-db' }], fails = 0 } = {}) => { const calls = []; return { calls, run(args) {
  calls.push(args.join(' '));
  if (args[0] === 'login') { logged = true; return { status: 0 }; }
  if (args[0] === 'whoami') return { status: 0, stdout: JSON.stringify({ loggedIn: logged, accounts: [{ id: ID }] }) };
  if (args[1] === 'project') return { status: 0, stdout: JSON.stringify(projects) };
  return { status: fails-- > 0 ? 1 : 0 };
} }; };
test('an archive open, incomplete, damaged or with foreign files is never sent', async t => {
  const { check, main } = await load();
  assert.deepEqual(check(archive(t)), { files: 5, bytes: 3 });
  for (const [change, reason] of [[put => put('_worker.js', 'other'), /pubblico/], [(p, root) => fs.rmSync(path.join(root, 'cloudflare/index.json')), /non è completo/], [put => put('real/1-1.bin', 'ab'), /incompleti/], [put => put('mine.txt', 'x'), /non appartengono/], [(p, root) => fs.rmSync(path.join(root, 'cloudflare'), { recursive: true }), /Non trovo/]]) {
    const root = archive(t, change), c = cloud(); assert.match(check(root).problem, reason); assert.equal(await main(root, { say() {}, run: c.run }), 1); assert.deepEqual(c.calls, []);
  }
});
test('signs in when needed, sends to production, resumes, and checks that the archive stays closed', async t => {
  const { main } = await load(), root = archive(t), said = [], closed = async () => ({ status: 403 }), c = cloud({ logged: false, fails: 2 });
  assert.equal(await main(root, { say: s => said.push(s), run: c.run, ask: closed }), 0); assert.ok(c.calls.includes('login'));
  const sent = c.calls.filter(s => s.startsWith('pages deploy')); assert.equal(sent.length, 3); assert.equal(sent[0], `pages deploy cloudflare --project-name cinefex-reader-db ${ID}`); assert.match(said.at(-1), /resta chiuso/);
  assert.equal(await main(root, { say() {}, run: cloud({ fails: 9 }).run, ask: closed }), 1);
  assert.equal(await main(root, { say: s => said.push(s), run: cloud().run, ask: async () => ({ status: 200 }) }), 1); assert.match(said.at(-1), /ATTENZIONE/);
});
test('without the project in the account nothing is sent and nothing is created', async t => {
  const { main } = await load(), c = cloud({ projects: [{ 'Project Name': 'altro' }] }); assert.equal(await main(archive(t), { say() {}, run: c.run }), 1); assert.ok(!c.calls.some(s => s.includes('deploy') || s.includes('create')));
});
