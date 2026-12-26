/* RD-17: sends the folder «cloudflare», prepared by private-archive.html, to the private archive on Cloudflare Pages.
   The website of Cloudflare takes 1000 files at a time and each upload replaces the previous one; Wrangler, the free
   official program of Cloudflare, takes 20,000. It asks the user to sign in inside the browser: no key is written here.
   Started by carica-cloudflare.cmd, from the folder that contains «cloudflare». */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

export const PROJECT = 'cinefex-reader-db', WRANGLER = 'wrangler@4.177.0', SITE = `https://${PROJECT}.pages.dev/`;
const MAX_FILES = 20000, MAX_SIZE = 25 * 1048576, OURS = ['_worker.js', '_headers', 'index.html', 'index.json'];

// What must be true before anything leaves the computer. Gives the reason to stop, or the numbers of the archive.
export function check(root) {
  const folder = path.join(root, 'cloudflare'), stop = problem => ({ problem });
  if (!fs.existsSync(folder)) return stop('Non trovo la cartella «cloudflare». Metti questi due file accanto a lei, nella cartella dell’archivio sul desktop.');
  const read = name => { try { return fs.readFileSync(path.join(folder, name), 'utf8'); } catch { return ''; } };
  if (!read('_worker.js').includes('READER_CODE')) return stop('Manca il controllo del codice (_worker.js): l’archivio sarebbe pubblico. Riapri la pagina di preparazione.');
  let index;
  try { index = JSON.parse(read('index.json')); } catch {}
  if (!index?.private || !index.groups?.length) return stop('L’archivio non è completo. Riapri la pagina di preparazione e attendi «Pronto».');
  const files = fs.readdirSync(folder, { recursive: true, withFileTypes: true }).filter(f => !f.isDirectory()).map(f => path.relative(folder, path.join(f.parentPath, f.name)).split(path.sep).join('/'));
  const listed = new Map(index.groups.map(g => [g.page, g.files.reduce((n, f) => n + f.size, 0)])), present = new Set(files);
  const wrong = [...listed].filter(([page, size]) => !present.has(page) || fs.statSync(path.join(folder, page)).size !== size);
  if (wrong.length) return stop(`Mancano o sono incompleti ${wrong.length} file (per esempio ${wrong[0][0]}). Riapri la pagina di preparazione e attendi «Pronto».`);
  const extra = files.filter(name => !listed.has(name) && !OURS.includes(name));
  if (extra.length) return stop(`Nella cartella «cloudflare» ci sono ${extra.length} file che non appartengono all’archivio (per esempio ${extra[0]}). Spostali altrove e riprova.`);
  if (files.length > MAX_FILES) return stop(`I file sono ${files.length}: il piano gratuito ne accetta ${MAX_FILES}.`);
  if (files.some(name => fs.statSync(path.join(folder, name)).size > MAX_SIZE)) return stop('Un file supera i 25 MB accettati da Cloudflare.');
  return { files: files.length, bytes: [...listed.values()].reduce((a, b) => a + b, 0) };
}

export async function main(root, { say = console.log, run = wrangler(root), ask = fetch, tries = 3 } = {}) {
  const found = check(root);
  if (found.problem) { say('\n' + found.problem); return 1; }
  say(`\nArchivio completo: ${found.files} file, ${(found.bytes / 1e9).toLocaleString('it-IT', { maximumFractionDigits: 2 })} GB.`);
  const data = args => { try { return JSON.parse(run(args, 'read').stdout); } catch { return null; } };
  say('Controllo l’accesso a Cloudflare…');
  let who = data(['whoami', '--json']);
  if (!who?.loggedIn) {
    say('Si apre il browser: accedi a Cloudflare e premi «Allow», poi torna qui.');
    run(['login'], 'show');
    who = data(['whoami', '--json']);
  }
  if (!who?.loggedIn) { say('\nAccesso a Cloudflare non riuscito. Riprova.'); return 1; }
  // Never create a project by mistake: this one must already exist, in one of the accounts of the user.
  const account = (who.accounts || []).find(({ id }) => (data(['pages', 'project', 'list', '--json', id]) || []).some(p => Object.values(p).includes(PROJECT)));
  if (!account) { say(`\nIn questo account Cloudflare non trovo il progetto «${PROJECT}». Controlla di aver usato l’account giusto.`); return 1; }
  say('Carico i file. Non chiudere questa finestra; se si interrompe, riaprila: i file già arrivati non si ricaricano.\n');
  let sent = false;
  for (let i = 1; i <= tries && !sent; i++) {
    if (i > 1) say(`\nCaricamento interrotto. Riprendo (tentativo ${i} di ${tries})…\n`);
    // Without a branch the upload always goes to production, which has the code of the archive.
    sent = run(['pages', 'deploy', 'cloudflare', '--project-name', PROJECT, account.id], 'send').status === 0;
  }
  if (!sent) { say('\nCaricamento non riuscito. L’archivio online è rimasto quello di prima. Riapri questo programma per riprendere.'); return 1; }
  let status = 0;
  try { status = (await ask(SITE + 'index.json', { cache: 'no-store' })).status; } catch {}
  if (status === 200) { say('\nATTENZIONE: l’archivio risponde anche senza codice. Su Cloudflare controlla il segreto READER_CODE e avvisami.'); return 1; }
  say(status === 403 ? '\nFatto. L’archivio è online e senza codice resta chiuso.' : '\nFile caricati, ma non sono riuscito a controllare il sito. Verifica dal prototipo.');
  return 0;
}

// The account travels as the last argument and becomes a variable: Wrangler then never has to ask which one.
function wrangler(root) {
  const windows = process.platform === 'win32';
  return (args, how) => {
    const id = /^[0-9a-f]{32}$/.test(args.at(-1)) ? args.at(-1) : '', list = id ? args.slice(0, -1) : args;
    // GIT_DIR: a folder managed by Git would send its own branch, and the upload would not reach production.
    const env = { ...process.env, WRANGLER_SEND_METRICS: 'false', WRANGLER_HIDE_BANNER: 'true', GIT_DIR: path.join(root, 'no-git'), ...(id && { CLOUDFLARE_ACCOUNT_ID: id }) };
    return spawnSync(windows ? 'npx.cmd' : 'npx', ['--yes', WRANGLER, ...list], { cwd: root, env, shell: windows, encoding: 'utf8', maxBuffer: 1 << 26,
      stdio: how === 'show' ? 'inherit' : how === 'send' ? ['ignore', 'inherit', 'inherit'] : ['ignore', 'pipe', 'ignore'] });
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) process.exitCode = await main(path.resolve(process.argv[2] || path.dirname(process.argv[1])));
