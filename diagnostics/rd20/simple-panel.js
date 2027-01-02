/* RD-20 prototype, «Leggere senza internet»: one choice instead of the separate options of the cache, and one sentence that
   says what is happening. It takes the place of «Spazio di archiviazione» in this prototype and comes
   after «Modalità offline», the section drawn by assets/js/offline.js. In this prototype
   it has a choice and a copy of its own.
   It only asks the engines for what they already do: levels are combinations of their options. */
(function (root, factory) {
  const api = factory(root);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CinefexRD20Panel = api;
})(typeof globalThis === 'undefined' ? this : globalThis, root => {
  'use strict';
  const GB = 1e9, WHOLE = 7.6 * GB, LEVELS = { texts: [0, 0, 0], issues: [1, 1, 0], all: [1, 1, 1] }, NAMES = ['covers', 'prefetch', 'global'];
  const levelOf = s => s.global ? 'all' : s.prefetch || s.covers ? 'issues' : 'texts';

  // Once: the separate options chosen until now become a level. Nothing chosen yet: the suggested one.
  function convert({ read, write }) {
    if (read('simple') === '1') return;
    const old = NAMES.map(name => read(name)), paused = old[2] === '1' && read('globalState') === 'paused' && !read('limit');
    const level = old.every(value => value == null || value === '') ? 'issues' : levelOf({ covers: old[0] === '1', prefetch: old[1] === '1', global: old[2] === '1' });
    LEVELS[level].forEach((value, i) => write(NAMES[i], String(value)));
    if (paused) write('held', '1');
    write('simple', '1');
  }
  // The limit that used to be chosen by hand, in GB. Never below what is already stored: changing level deletes nothing.
  function budget(level, { stored = 0, free = Infinity } = {}) {
    if (level === 'all') return 8;
    return Math.min(8, Math.max(1, Math.ceil(stored / GB), Math.min(4, Math.floor((stored + free) / 4 / GB))));
  }

  // What is happening, in words. `button`: what the only button of the line does, null for none.
  function describe({ level, s, offline, held = false, metered = false, background = null, videos = null, issue = null, trouble = null, italian = true }) {
    const t = (it, en) => italian ? it : en, n = value => value.toLocaleString(italian ? 'it-IT' : 'en-US'), say = (title, more = '', rest = {}) => ({ title, more, done: 0, total: 0, button: null, error: false, ...rest });
    const working = background?.state === 'running', preparing = offline.state === 'preparing' || offline.state === 'checking';
    const closing = working ? t('Puoi chiudere il Reader: continua da solo.', 'You can close the Reader: it goes on by itself.') : t('Puoi continuare a leggere.', 'You can go on reading.');
    if (s.clearing) return say(t('Sto liberando spazio…', 'Freeing space…'));
    if (s.folder.blocked && level !== 'texts') return say(t('In uso la tua cartella locale', 'Your local folder is in use'), t('Immagini e video arrivano da lì, quindi non scarico altro.', 'Images and videos come from there, so nothing else is downloaded.'));
    if (preparing && offline.total) return say(t(`Sto preparando i testi: ${n(Math.round(offline.done / 1e6))} MB su ${n(Math.round(offline.total / 1e6))}`, `Preparing the texts: ${n(Math.round(offline.done / 1e6))} of ${n(Math.round(offline.total / 1e6))} MB`), t('Puoi continuare a leggere.', 'You can go on reading.'), { done: offline.done, total: offline.total });
    if (offline.state === 'full') return say(t('Spazio insufficiente per i testi', 'Not enough space for the texts'), t('Libera spazio sul dispositivo: riprovo da solo.', 'Free some space on the device: it tries again by itself.'), { error: true });
    const text = { metered: t('In attesa del Wi-Fi per i testi', 'Waiting for Wi-Fi to get the texts') }[offline.state];
    if (text) return say(text, t('Sono circa 55 MB.', 'They are about 55 MB.'), { button: 'now' });
    if (level !== 'texts') {
      if (trouble) return say(trouble === 'denied' ? t('Archivio privato non accessibile', 'Private archive not accessible') : t('Archivio privato da aggiornare', 'Private archive to be updated'), t('Uso Archive.org, più lento.', 'Using Archive.org, which is slower.'), { error: true });
      if (held) return say(t('In pausa', 'Paused'), t('Ciò che hai già scaricato resta disponibile.', 'What you have already downloaded stays available.'), { button: 'resume' });
      const left = issue?.number ? s.queued.prefetch : 0, downloading = { button: 'pause' };
      if (left && s.error?.code !== 'NETWORK') return say(t(`Sto scaricando il fascicolo ${issue.number}: ${n(issue.total - left)} file su ${n(issue.total)}`, `Downloading issue ${issue.number}: ${n(issue.total - left)} of ${n(issue.total)} files`), closing, { ...downloading, done: issue.total - left, total: issue.total });
      if (s.error) return s.error.code === 'NETWORK'
        ? say(t('Connessione assente o lenta', 'No connection, or a slow one'), t('Riprendo da solo appena torna.', 'It goes on by itself as soon as it is back.'))
        : say(t('Un download non è riuscito', 'A download failed'), t('Puoi continuare a leggere. Il motivo è nei «Dettagli».', 'You can go on reading. The reason is in “Details”.'), { error: true, button: level === 'all' ? 'resume' : null });
      if (s.limit && level === 'all' || s.coversLimited) return say(t('Spazio esaurito', 'No space left'), t('Ho scaricato tutto quello che ci stava. Libera spazio per continuare.', 'Everything that fits has been downloaded. Free some space to go on.'), { button: level === 'all' ? 'resume' : null });
      if (s.queued.covers) return say(t(`Sto scaricando le copertine: ${n(s.coversDone)} su ${n(s.coversTotal)}`, `Downloading the covers: ${n(s.coversDone)} of ${n(s.coversTotal)}`), closing, { ...downloading, done: s.coversDone, total: s.coversTotal });
      if (level === 'all' && s.globalState !== 'completed') {
        if (metered) return say(t('In attesa del Wi-Fi', 'Waiting for Wi-Fi'), t('Il resto della rivista è molto grande per i dati mobili.', 'The rest of the magazine is very large for mobile data.'), { button: 'now' });
        if (s.globalState === 'running') return say(t(`Sto scaricando tutta la rivista: ${n(s.completed)} file${s.total ? ' su ' + n(s.total) : ''}`, `Downloading the whole magazine: ${n(s.completed)}${s.total ? ' of ' + n(s.total) : ''} files`), closing, { ...downloading, done: s.completed, total: s.total || 0 });
        return say(t('In pausa', 'Paused'), t('Ciò che hai già scaricato resta disponibile.', 'What you have already downloaded stays available.'), { button: 'resume' });
      }
      if (videos?.on && metered && videos.done < videos.total) return say(t('In attesa del Wi-Fi per i video', 'Waiting for Wi-Fi to get the videos'), '', { button: 'now' });
      if (videos?.on && ['running', 'background', 'waiting'].includes(videos.state) && videos.done < videos.total) return say(t(`Sto scaricando i video: ${n(videos.done)} su ${n(videos.total)}`, `Downloading the videos: ${n(videos.done)} of ${n(videos.total)}`), closing, { ...downloading, done: videos.done, total: videos.total });
      if (videos?.on && videos.state === 'full') return say(t('Spazio esaurito per i video', 'No space left for the videos'));
    }
    if (offline.state === 'waiting' || offline.state === 'failed') return say(t('Testi non ancora pronti', 'Texts not ready yet'), t('Riprovo da solo tra poco.', 'It tries again by itself shortly.'));
    if (offline.state === 'off' || offline.state === 'unsupported') return say(offline.state === 'off' ? t('Lettura senza internet spenta', 'Reading without internet is off') : t('Questo browser non può aprire il Reader senza internet', 'This browser cannot open the Reader without internet'), offline.state === 'off' ? t('Puoi riaccenderla qui sopra, in «Modalità offline».', 'You can turn it on again above, in “Offline mode”.') : '');
    if (preparing) return say(t('Controllo in corso…', 'Checking…'));
    return level === 'all' ? say(t('Tutto pronto', 'Everything is ready'), t('Tutta la rivista si legge anche senza internet.', 'The whole magazine can be read without internet.'))
      : level === 'texts' ? say(t('Testi pronti', 'Texts ready'), t('Senza internet le immagini non si vedono.', 'Without internet the images are not shown.'))
      : issue?.number && issue.total ? say(t(`Fascicolo ${issue.number} pronto`, `Issue ${issue.number} ready`), t('Si legge anche senza internet.', 'It can be read without internet.'))
      : say(t('Tutto pronto', 'Everything is ready'), t('I fascicoli che apri si scaricano da soli.', 'The issues you open are downloaded by themselves.'));
  }

  const STYLE = `#readerInfo .rp{border-top:1px solid var(--line);margin-top:24px;padding-top:22px}#readerInfo .rp [hidden]{display:none!important}
#readerInfo .rp fieldset{border:0;margin:14px 0 0;padding:0}#readerInfo .rp legend{padding:0 0 6px;font-size:14px;color:var(--muted)}
#readerInfo .rp label{display:grid;grid-template-columns:20px minmax(0,1fr);gap:0 10px;align-items:center;margin:0;padding:9px 0;font:15px/1.35 Arial,sans-serif;letter-spacing:normal;text-transform:none;color:var(--ink);cursor:pointer}
#readerInfo .rp label small{grid-column:2;font-size:12.5px;color:var(--muted)}#readerInfo .rp label input{width:18px;height:18px;margin:0;accent-color:var(--red,#a6382b)}#readerInfo .rp label:has(input:disabled){opacity:.5;cursor:default}
#readerInfo .rp .rp-video{margin-top:6px;border-top:1px solid var(--line);padding-top:13px}
#readerInfo .rp .rp-now{margin:14px 0;padding:14px;border:1px solid var(--line);border-radius:6px}#readerInfo .rp .rp-now strong{display:block;font-size:15px;line-height:1.35}#readerInfo .rp .rp-now p{margin:4px 0 0;font-size:13px;color:var(--muted)}#readerInfo .rp .rp-now.error strong{color:var(--red,#a6382b)}
#readerInfo .rp progress{display:block;width:100%;height:5px;margin:12px 0 0;accent-color:var(--red,#a6382b)}
#readerInfo .rp button{font:13px Arial,sans-serif;padding:10px 13px;border:1px solid var(--line);border-radius:4px;color:var(--ink);background:transparent;cursor:pointer}#readerInfo .rp button:disabled{opacity:.5;cursor:default}
#readerInfo .rp .rp-actions,#readerInfo .rp .rp-tools{display:flex;flex-wrap:wrap;gap:8px}#readerInfo .rp details{margin-top:16px;font-size:13px}#readerInfo .rp summary{cursor:pointer;color:var(--muted);padding:6px 0}
#readerInfo .rp dl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:7px 16px;margin:10px 0 14px}#readerInfo .rp dt,#readerInfo .rp dd{margin:0;padding:0;font:13px/1.4 Arial,sans-serif;letter-spacing:normal;text-transform:none}#readerInfo .rp dt{color:var(--muted)}#readerInfo .rp dd{text-align:right;color:var(--ink);overflow-wrap:anywhere}`;

  function mount(engine, { origin = 'Archive.org' } = {}) {
    const dialog = document.querySelector('#readerInfo'), before = dialog?.querySelector('.view-preference'), offline = window.CinefexOffline, more = engine.simple || null;
    if (!before || !offline || dialog.querySelector('.rp')) return;
    const italian = () => { try { return localStorage.getItem('cinefex-language') === 'it'; } catch { return false; } }, t = (it, en) => italian() ? it : en;
    const style = document.createElement('style'); style.textContent = STYLE; document.head.append(style);
    const box = document.createElement('section'); box.className = 'rp';
    box.innerHTML = `<h3></h3><fieldset><legend></legend>${Object.keys(LEVELS).map(name => `<label><input type="radio" name="rpLevel" value="${name}"><span></span><small></small></label>`).join('')}<label class="rp-video"><input type="checkbox"><span></span></label></fieldset>
      <div class="rp-now" role="status"><strong></strong><p></p><progress></progress></div><div class="rp-actions"><button type="button" data-b="run"></button><button type="button" data-b="free"></button></div>
      <details><summary></summary><dl></dl><div class="rp-tools"><button type="button" data-b="copy"></button></div></details>`;
    before.before(box);
    const $ = name => box.querySelector(name), put = (el, text) => { if (el.textContent !== text) el.textContent = text; }, button = name => $(`[data-b=${name}]`);
    const radios = [...box.querySelectorAll('[type=radio]')], video = $('.rp-video input'), tools = $('.rp-tools'), source = document.querySelector('#rd20Source');
    if (source) tools.prepend(source); // «File locali» is left as it is in the normal Reader.
    const size = n => n >= 1e9 ? (n / 1e9).toLocaleString(italian() ? 'it-IT' : 'en-US', { maximumFractionDigits: 1 }) + ' GB' : Math.round(n / 1e6) + ' MB';
    let space = null, total = 0, busy = false, scheduled = false, timer = null, copied = false, now = null;
    const whole = () => more?.size() || WHOLE;
    function state() {
      const s = { ...engine.snapshot(), total }, films = more?.videos;
      return { level: levelOf(s), s, offline: offline.status(), held: more ? more.held() : false, metered: !!more?.metered(), background: more?.background(), trouble: more?.trouble(), issue: more?.issue() || null,
        videos: films?.usable() ? { on: films.on(), ...films.status() } : null, italian: italian() };
    }
    function rows(x) {
      const { s } = x, yes = t('sì', 'yes'), no = t('no', 'no'), list = [
        [t('Testi', 'Texts'), { ready: t('pronti', 'ready'), off: t('spenti', 'off'), unsupported: t('non supportati', 'not supported') }[x.offline.state] || t('in preparazione', 'being prepared')],
        [t('Immagini salvate', 'Stored images'), `${s.completed.toLocaleString()}${total ? ' / ' + total.toLocaleString() : ''} (${size(s.bytes)})`],
      ];
      if (x.videos?.total) list.push([t('Video salvati', 'Stored videos'), `${x.videos.done} / ${x.videos.total} (${size(x.videos.bytes)})`]);
      list.push([t('Spazio usato dal Reader', 'Space used by the Reader'), space ? `${size(space.usage)} ${t('su', 'of')} ${size(space.quota)}` : '–']);
      if (more) list.push([t('Continua a Reader chiuso', 'Goes on with the Reader closed'), more.supported() ? yes : no]);
      list.push([t('Fonte delle immagini', 'Source of the images'), origin]);
      if (s.skipped) list.push([t('File non disponibili', 'Unavailable files'), String(s.skipped)]);
      if (s.error) list.push([t('Ultimo problema', 'Last problem'), `${s.error.code}${s.error.detail ? ': ' + s.error.detail : ''}`]);
      return list;
    }
    function render() {
      scheduled = false;
      if (!dialog.open) return;
      const x = state(), texts = more ? size(x.offline.size || 10e6) + t(' · nella prova: fascicoli 1, 12 e 132', ' · in this trial: issues 1, 12 and 132') : '240 MB', free = { texts: [texts, texts], issues: ['circa 45 MB a fascicolo', 'about 45 MB an issue'], all: ['circa ' + size(whole()), 'about ' + size(whole())] };
      const names = { texts: t('Solo i testi', 'Texts only'), issues: t('Testi e fascicoli che apro', 'Texts and the issues I open'), all: t('Tutta la rivista', 'The whole magazine') };
      put($('h3'), t('Leggere senza internet', 'Reading without internet')); put($('legend'), t('Cosa tenere su questo dispositivo', 'What to keep on this device'));
      for (const radio of radios) {
        const [name, note] = radio.parentElement.querySelectorAll('span,small');
        put(name, names[radio.value]); put(note, free[radio.value][italian() ? 0 : 1] + ({ issues: t(' · consigliata', ' · suggested'), all: more ? t(' · nella prova: fascicoli 1, 12 e 132', ' · in this trial: issues 1, 12 and 132') : '' }[radio.value] || ''));
        radio.checked = radio.value === x.level; radio.disabled = busy || !x.s.ready || x.s.clearing;
      }
      $('.rp-video').hidden = !x.videos; put($('.rp-video span'), t('Anche i video', 'Videos too'));
      video.checked = !!x.videos?.on && x.level !== 'texts'; video.disabled = x.level === 'texts' || busy;
      now = describe(x);
      $('.rp-now').classList.toggle('error', now.error); put($('.rp-now strong'), now.title); put($('.rp-now p'), now.more); $('.rp-now p').hidden = !now.more;
      const bar = $('progress'); bar.hidden = !now.total; if (now.total) { bar.max = now.total; bar.value = now.done; bar.setAttribute('aria-label', now.title); }
      button('run').hidden = !now.button || (now.button === 'pause' && !more && x.level !== 'all');
      put(button('run'), { pause: t('Pausa', 'Pause'), resume: t('Riprendi', 'Resume'), now: t('Scarica adesso', 'Download now') }[now.button] || '');
      put(button('free'), t('Libera spazio', 'Free space')); button('free').disabled = busy || x.s.clearing || !x.s.ready || !(x.s.completed || x.videos?.done);
      put($('summary'), t('Dettagli', 'Details')); put(button('copy'), copied ? t('Copiato', 'Copied') : t('Copia rapporto', 'Copy report'));
      if ($('details').open) { const list = rows(x), text = JSON.stringify(list); if ($('dl').dataset.now !== text) { $('dl').dataset.now = text; $('dl').replaceChildren(...list.flatMap(([a, b]) => { const dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = a; dd.textContent = b; return [dt, dd]; })); } }
    }
    const draw = () => { if (!scheduled && dialog.open) { scheduled = true; setTimeout(render, 200); } };
    async function measure() { try { const e = await navigator.storage.estimate(); space = Number.isFinite(e.usage) && e.quota > 0 ? e : null; } catch { space = null; } draw(); }
    const adjust = level => engine.setBudget(budget(level, { stored: engine.snapshot().bytes, free: space ? space.quota - space.usage : Infinity }));
    async function choose(level) {
      const s = engine.snapshot(), old = levelOf(s);
      await measure();
      const missing = whole() - s.bytes, free = space ? space.quota - space.usage : Infinity;
      if (level === 'all' && missing > free && !confirm(t(`Servono circa ${size(missing)}, ma lo spazio libero è ${size(free)}. Scarico quello che ci sta?`, `About ${size(missing)} are needed, but ${size(free)} are free. Download what fits?`))) { render(); return; }
      more?.hold(false); adjust(level);
      const set = [engine.setCovers, engine.setPrefetch, engine.setGlobal], was = LEVELS[old], is = LEVELS[level], on = [s.covers, s.prefetch, s.global];
      is.forEach((value, i) => { if (!!value !== !!on[i]) set[i].call(engine, !!value); });
      if (was !== is) draw();
    }
    for (const radio of radios) radio.onchange = () => choose(radio.value);
    video.onchange = () => { more.videos.set(video.checked); draw(); };
    button('run').onclick = () => {
      const what = now?.button;
      if (what === 'now') { more?.allow(); offline.now(); } else if (what === 'pause') { if (more) more.hold(true); else engine.pause(); } else if (what === 'resume') { more?.hold(false); engine.resume(); }
      draw();
    };
    button('free').onclick = async () => {
      if (!confirm(t('Elimino immagini e video salvati. I testi restano e la tua cartella locale non viene toccata.', 'Stored images and videos will be deleted. The texts stay, and your local folder is not touched.') + (levelOf(engine.snapshot()) === 'all' ? t(' La scelta torna a «Testi e fascicoli che apro».', ' The choice goes back to “Texts and the issues I open”.') : ''))) return;
      busy = true; render();
      try { if (levelOf(engine.snapshot()) === 'all') engine.setGlobal(false); await engine.clear(); adjust(levelOf(engine.snapshot())); } finally { busy = false; measure(); }
    };
    button('copy').onclick = async () => {
      const x = state(), s = x.s, text = [`Cinefex Reader · ${new Date().toISOString()}`, navigator.userAgent, `${t('Scelta', 'Choice')}: ${x.level}${x.videos?.on ? ' + video' : ''}`, `${now?.title} ${now?.more}`, ...rows(x).map(r => r.join(': ')),
        `Browser: ${x.background?.state || '–'} · Video: ${x.videos?.state || '–'} · ${s.globalState} ${s.limit}`, more?.summary?.() || '', ...Object.entries(s.metrics).map(([name, m]) => `${name}: ${Object.entries(m).map(([k, v]) => k + ' ' + v).join(', ')}`)].filter(Boolean).join('\n');
      try { await navigator.clipboard.writeText(text); copied = true; draw(); setTimeout(() => { copied = false; draw(); }, 2500); } catch { prompt(t('Copia il rapporto', 'Copy the report'), text); }
    };
    $('details').ontoggle = draw;
    engine.subscribe(draw); more?.subscribe(draw); offline.subscribe(draw);
    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    function opened() {
      clearInterval(timer);
      if (!dialog.open) return;
      render(); measure(); engine.refresh();
      const ask = () => { if (!total) engine.total().then(value => { total = value; draw(); }, () => {}); };
      ask(); if (engine.snapshot().covers && !engine.snapshot().coversTotal) engine.listCovers().catch(() => {});
      timer = setInterval(() => { engine.refresh(); ask(); measure(); }, 2000);
    }
    new MutationObserver(opened).observe(dialog, { attributes: true, attributeFilter: ['open'] });
    opened();
    if (more) measure().then(() => adjust(levelOf(engine.snapshot())));
  }
  return { levelOf, convert, budget, describe, mount, LEVELS };
});
