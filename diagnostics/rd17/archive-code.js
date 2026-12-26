/* RD-17: the code of the private archive, on the page of the prototype. It is kept in this browser only. */
(() => {
  'use strict';
  const KEY = 'cinefex-rd17-code', INDEX = 'https://cinefex-reader-db.pages.dev/index.json', LETTERS = 'abcdefghjkmnpqrstuvwxyz23456789';
  const $ = id => document.getElementById(id), field = $('code'), plain = text => text.toLowerCase().replace(/[\s-]/g, '');
  const saved = () => { try { return localStorage.getItem(KEY) || ''; } catch { return ''; } };
  let turn = 0;
  async function ask(code) {
    try { return (await fetch(INDEX + (code ? '?k=' + encodeURIComponent(code) : ''), { cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer' })).status; } catch { return 0; }
  }
  async function check() {
    const mine = ++turn, code = saved(), say = text => { if (mine === turn) $('archive').textContent = text; };
    say('Controllo l’archivio…');
    const open = await ask('');
    if (open === 0) return say('L’archivio non risponde. Riprova tra poco.');
    if (open === 200) return say('L’archivio è ancora pubblico: chiunque può leggerlo, anche senza codice.');
    if (open !== 403) return say(`L’archivio ha risposto con un errore (${open}).`);
    if (!code) return say('L’archivio è privato. Inserisci il codice su questo dispositivo.');
    const status = await ask(code);
    say(status === 200 ? 'L’archivio è privato e il codice è corretto.' : status === 403 ? 'L’archivio è privato, ma questo codice non è accettato.' : 'L’archivio non risponde. Riprova tra poco.');
  }
  $('see').onclick = () => { const hidden = field.type === 'password'; field.type = hidden ? 'text' : 'password'; $('see').textContent = hidden ? 'Nascondi' : 'Mostra'; };
  $('make').onclick = () => {
    // 24 letters chosen without bias: far too many combinations to be guessed.
    let code = '';
    while (code.length < 24) for (const n of crypto.getRandomValues(new Uint8Array(32))) if (n < LETTERS.length * 8 && code.length < 24) code += LETTERS[n % LETTERS.length];
    field.value = code.match(/.{4}/g).join('-'); field.type = 'text'; $('see').textContent = 'Nascondi'; field.select();
    $('archive').textContent = 'Codice creato, non ancora salvato. Copialo su Cloudflare, poi premi «Salva e verifica».'; turn++;
  };
  $('save').onclick = () => {
    const code = plain(field.value);
    if (code.length < 20) { turn++; $('archive').textContent = 'Il codice deve avere almeno 20 caratteri.'; return; }
    try { localStorage.setItem(KEY, code); } catch { turn++; $('archive').textContent = 'Questo browser non permette di salvare il codice.'; return; }
    check();
  };
  $('forget').onclick = () => { try { localStorage.removeItem(KEY); } catch {} field.value = ''; check(); };
  field.value = saved();
  check();
})();
