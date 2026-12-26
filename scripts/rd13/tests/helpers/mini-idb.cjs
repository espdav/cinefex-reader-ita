'use strict';
// Minimal transactional IndexedDB for Node: only what assets/js/media-cache/storage.js uses.
// Set FAKE_IDB to the path of `fake-indexeddb` to run the same tests on a full implementation.
// Transactions run strictly one after another, so two tabs sharing a database stay isolated.
class Tx {
  constructor(db, names) {
    this.db = db; this.names = names; this.pending = 0; this.over = false; this.started = false; this.waiting = [];
    db.queue.push(this); this.check(); if (db.queue[0] === this) this.start();
  }
  start() { this.started = true; this.work = new Map(this.names.map(n => [n, new Map(this.db.data[n])])); for (const job of this.waiting.splice(0)) setImmediate(job); this.check(); }
  soon(job) { if (this.started) setImmediate(job); else this.waiting.push(job); }
  leave() { const q = this.db.queue, i = q.indexOf(this); q.splice(i, 1); if (i === 0) q[0]?.start(); }
  objectStore(name) { if (!this.names.includes(name)) throw Error('Store not in transaction'); return new Store(this, name); }
  request(action) {
    if (this.over) throw Error('Transaction finished');
    const r = {}; this.pending++;
    this.soon(() => {
      if (this.over) return;
      r.result = action(); this.pending--;
      r.onsuccess?.({ target: r }); this.check();
    });
    return r;
  }
  check() { setImmediate(() => { if (!this.started || this.over || this.pending) return; this.over = true; for (const n of this.names) this.db.data[n] = this.work.get(n); this.leave(); this.oncomplete?.(); }); }
  abort() { if (this.over) throw Error('Transaction finished'); this.over = true; this.leave(); setImmediate(() => this.onabort?.()); }
}
class Store {
  constructor(tx, name) { this.tx = tx; this.name = name; }
  get map() { return this.tx.work.get(this.name); }
  get(key) { return this.tx.request(() => { const v = this.map.get(key); return v && { ...v }; }); }
  getKey(key) { return this.tx.request(() => this.map.has(key) ? key : undefined); }
  put(value) { return this.tx.request(() => { if (this.name === 'assets' && this.tx.db.failPut) { this.tx.abort(); return; } this.map.set(value.url ?? value.key, { ...value }); }); }
  delete(key) { return this.tx.request(() => { this.map.delete(key); }); }
  clear() { return this.tx.request(() => { this.map.clear(); }); }
  openCursor() {
    const r = {}; let rows = null, i = 0;
    const step = () => { this.tx.pending++; this.tx.soon(() => { if (this.tx.over) return; rows ||= [...this.map.values()]; r.result = i < rows.length ? { value: { ...rows[i] }, continue: () => { i++; step(); } } : null; this.tx.pending--; r.onsuccess?.({ target: r }); this.tx.check(); }); };
    step(); return r;
  }
}
class MiniDB { constructor() { this.data = { assets: new Map(), meta: new Map() }; this.queue = []; } transaction(names) { return new Tx(this, [].concat(names)); } }

let serial = 0;
async function openDatabase(Storage) {
  if (!process.env.FAKE_IDB) return new MiniDB();
  const { IDBFactory } = require(process.env.FAKE_IDB);
  return Storage.open('test-' + ++serial, new IDBFactory());
}
module.exports = { openDatabase };
