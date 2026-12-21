# CHANGELOG — Registro operativo per agenti

Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.


## 21 dicembre 2026 · Conferma definitiva del fascicolo 1

- Il fascicolo 1 è già stato confrontato con la fonte autorizzata: la traduzione italiana di tutti i contenuti editoriali e delle didascalie è completa al 100%.
- La verifica umana/browser consolidata era già stata eseguita e confermata dall'utente. Non va ripetuta né registrata come attività ancora da fare.
- Il manifest era già coerente sullo stato: issue 1 `status: completed`, `verified: true`, `completed_issues: 1`. I 56 identificatori in `translated_pages` corrispondono esattamente ai 56 record JSON presenti in `content/it/issues/1/pages/`.
- Correzione del metadato di destinazione nel manifest: `target_file` indicava il vecchio percorso inesistente `assets/data/search/it/text/{issue}.js`; i record attuali sono invece file per pagina in `content/it/issues/{issue}/pages/{page}.json`. Il percorso è stato uniformato nel campo per tutti i fascicoli, senza cambiare stati, copertura o contenuti delle traduzioni.
- Procedura di verifica: controlli statici e programmatici previsti da RL-13 durante il lavoro; una sola verifica umana/browser consolidata a fascicolo completo secondo RL-10. Per il fascicolo 1 entrambe le fasi sono già concluse. Non eseguire una nuova verifica umana.


## 21 dicembre 2026 · Conferma dello switch su tutti i fascicoli

- L'utente ha verificato che lo switch Page / Fit text / Reader view è funzionante su tutti i fascicoli del catalogo.
- La conferma riguarda la presenza e il funzionamento dello switch; non equivale alla verifica del caricamento e della correttezza dei contenuti di ogni Reading View, che resta soggetta ai criteri RL-10 e allo stato del singolo fascicolo.
- Non intervenire sulla logica dello switch in assenza di una nuova anomalia riproducibile.

## Modifiche operative

### Correzione del SyntaxError nel loader delle traduzioni

- **Causa verificata:** in `assets/js/reading-view.js`, `loadItalianTranslations()` apriva un blocco `try` senza `catch` o `finally`. Il parser JavaScript interrompeva l'intero file con `SyntaxError: Missing catch or finally after try`; di conseguenza lo switch Page / Fit text / Reader view non veniva mai creato in nessun fascicolo.
- **Correzione:** aggiunto il `catch` che azzera la Promise del manifest e rilancia l'errore. In caso di errore di caricamento, un tentativo successivo può ripartire senza lasciare in cache una Promise rifiutata.
- **Ambito:** script condiviso; non sono stati modificati i file dei singoli fascicoli. Questa è la causa concreta dell'assenza dello switch; la precedente ipotesi relativa a `CinefexReading` non era la diagnosi corretta.

### Ripristino dell'inizializzazione condivisa del Reader View

- **Problema:** un'integrazione opzionale per lo stato di lettura veniva inizializzata prima di pubblicare `window.CinefexReader`; se il modulo `CinefexReading` non era disponibile, l'eccezione interrompeva `reader.js` e il successivo `reading-view.js` non poteva creare lo switch.
- **Correzione:** pubblicata l'API del lettore prima dell'integrazione e resa quest'ultima condizionale alla presenza di `window.CinefexReading`. Il selettore Page / Fit text / Reader view non dipende più dal modulo opzionale di stato.
- **Ambito:** modifica allo script condiviso `assets/js/reader.js`, quindi valida per tutti i fascicoli. È un fix difensivo della sequenza di inizializzazione; il ripristino visivo nel browser resta da confermare.


### Reader View: fonti locali e rimozione dei controlli browser automatici

- **Decisione:** il file HTML caricato nel fork è la fonte primaria; l'URL originale già dichiarato in `reading.js` è il solo fallback. Nessun URL esterno viene corretto automaticamente e nessuna fonte viene scaricata in CI.
- **Loader:** `assets/js/reading-view.js` cerca prima `issues/<n>/assets/<filename>` e solo se non è disponibile tenta `article.source`. La verifica byte length/CRC32 continua a impedire l'uso di contenuti diversi da quelli dichiarati.
- **CI:** rimossi Playwright, Chromium, server HTTP di test, test browser globale e preparazione/download automatico delle fonti. Restano audit statico Reader View e test Python pertinenti.
- **Script rimossi:** `scripts/test-reader-browser.py`, `scripts/prepare-readingview-sources.py`, il relativo test di preparazione e il validatore di riconciliazione completa del CHANGELOG.
- **Cache:** aggiornato il riferimento a `reading-view.js` nei fascicoli dal 4 al 172; gli indici dei fascicoli 1–3 restano intatti perché verificati dall'utente.
- **Documentazione:** AGENTS definisce upload manuale, priorità locale, fallback originale e registro operativo sintetico. La ROADMAP non considera più Playwright o download automatici come criteri.

## Contesto storico

## 21 dicembre 2026 · Sincronizzazione della registrazione del caricamento locale

**Commit:** 93e25eb30415c2621abf89c206d177f8a24b689b  
**Perché:** completare la registrazione del commit che aveva introdotto il caricamento locale delle fonti native e aggiornare lo stato effettivo della pipeline Pages. La sincronizzazione precedente aveva duplicato la voce del commit 3d20001; le due osservazioni dello stesso run sono ora consolidate nel suo esito finale.

**File e modifiche**
- CHANGELOG.md: registrato il commit fbe83f0124bcae7a39019e7658f4ed3814077089 con il risultato reale della pipeline; eliminata la seconda voce duplicata di 3d20001 e mantenuta la sua informazione finale.
- CHANGELOG.md: aggiunta questa voce distinta per la sincronizzazione documentale.

**GitHub Actions:** il run [50910257966](https://github.com/espdav/cinefex-reader-ita/actions/runs/50910257966) si è concluso con `failure`. I controlli CHANGELOG e Reader View statico e i 6 test Python sono riusciti; la preparazione delle fonti si è fermata su 10 URL ZIP degli issue 41–44, nei quali il percorso interno HTML contiene separatori codificati `%2F`. Sono state validate 495 fonti, di cui 487 scaricate. I test browser e il deploy sono stati saltati.

## 21 dicembre 2026 · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 98b84865aa5eb77136431698986f79686b4ff46a  
**Perché:** il primo fix per i percorsi ZIP decodificava correttamente i separatori %2F, ma il controllo di sicurezza del nome manteneva un confronto troppo restrittivo e non intercettava un singolo backslash codificato. La correzione rende esplicito il controllo del carattere separatore Windows.

**File e modifiche**
- scripts/prepare-readingview-sources.py: corretto il controllo dei backslash nel nome HTML, mantenendo la decodifica dell'intero percorso prima dell'estrazione del basename.
- scripts/reader-view/test_source_preparation.py: il test di regressione copre un backslash codificato nel nome.
- AGENTS.md: precisato che anche un singolo backslash rende non sicuro il nome.
- ROADMAP.md: specificato che i casi di codifica e i separatori non sicuri hanno copertura unitaria.
- CHANGELOG.md: registrati il commit precedente, il fix e lo stato osservato della relativa CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) risultava `failure` al momento della sincronizzazione; il suo esito sarà aggiornato dopo la conclusione.

## 21 dicembre 2026 · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** correggere il controllo di sicurezza che, nella prima implementazione del parsing degli URL ZIP, non riconosceva un singolo backslash codificato nel nome. Il primo test CI ha individuato la regressione prima del recupero delle fonti.

**File e modifiche**
- scripts/prepare-readingview-sources.py: controllo del backslash reso esplicito tramite il carattere `chr(92)`, così da rifiutare anche un singolo separatore Windows.
- AGENTS.md: chiarito che i nomi non sicuri includono un singolo backslash e che i casi devono avere test di regressione.
- ROADMAP.md: mantenuta aperta RD-09 e precisato che la preparazione, il browser test e la pubblicazione devono ancora concludersi.
- CHANGELOG.md: registrati il commit precedente e il risultato della prima esecuzione CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) è terminato con `failure`: CHANGELOG e audit statico erano superati, ma uno dei 10 test unitari falliva perché il controllo del backslash non riconosceva un singolo carattere. La correzione è stata introdotta in questo commit.

## 21 dicembre 2026 · Sincronizzazione manuale della cronologia e stato della verifica

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** registrare il commit che corregge il test di sicurezza e distinguere il fallimento del primo tentativo dal nuovo controllo ancora in corso.

**File e modifiche**
- CHANGELOG.md: registrati il commit 98b84865aa5eb77136431698986f79686b4ff46a e il run 50915448560, con la causa del fallimento e il successivo fix.
- AGENTS.md: precisata la copertura obbligatoria dei test di regressione del preparatore.
- ROADMAP.md: aggiornato il criterio tecnico di RD-09 senza dichiarare completato il ripristino.

**GitHub Actions:** il run [50915569507](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915569507) è `in_progress` all'ultima consultazione. CHANGELOG e audit statico sono superati; la preparazione delle fonti native è in corso. Test browser e deploy non sono ancora iniziati.

## Commit corrente — hash da registrare nel successivo aggiornamento documentale

**Data:** 21 dicembre 2026  
**Perché:** sincronizzare manualmente la cronologia e lo stato osservato della pipeline senza interrompere il run Pages in corso.

**File e modifiche**
- AGENTS.md: aggiunta la copertura test di regressione per il parsing sicuro dei percorsi ZIP.
- ROADMAP.md: precisato che preparazione, test browser e deploy restano da completare.
- CHANGELOG.md: registrati i commit 98b84865aa5eb77136431698986f79686b4ff46a e 16a1ad015507b310e95342844e8eebe1834cc207, con gli esiti CI osservati.

**Controlli:** consultati commit e run GitHub. Aggiornamento esclusivamente documentale con [skip ci]; il run 50915569507 prosegue sul commit applicativo precedente.

### Invalidazione della cache Reader View per il fascicolo 3

- **Causa:** il fix del parser in `assets/js/reading-view.js` era già presente, ma `issues/3/index.html` continuava a richiamare lo script con il vecchio cache key `complete3`. Il browser poteva quindi riutilizzare la copia JavaScript precedente, che conteneva il `SyntaxError` e impediva la creazione dello switch.
- **Correzione:** aggiornato il riferimento del solo fascicolo 3 a `complete5`, così il browser richiede la versione corrente dello script condiviso.
- **Confronto upstream:** il modulo originale contiene la stessa inizializzazione dei controlli; la differenza rilevante nel fork è il loader delle traduzioni italiane. Non modificare la logica originale di visibilità dello switch senza una nuova causa riproducibile.

### Conferma browser del ripristino dello switch e degli articoli del fascicolo 4

- **Conferma utente:** dopo il commit `4766c1282166a06813595871b9844e55e97d62e5`, lo switch Page / Fit text / Reader view è nuovamente visibile e funzionante; gli articoli del fascicolo 4 si caricano correttamente nel Reader View.
- **Causa tecnica dello switch assente:** il `SyntaxError: Missing catch or finally after try` in `assets/js/reading-view.js` impediva al browser di analizzare ed eseguire l'intero modulo condiviso. La correzione del blocco `try` aveva risolto il sorgente, ma il fascicolo 3 conservava il riferimento cache `complete3`; l'invalidazione a `complete5` ha forzato il caricamento dello script corretto.
- **Confronto con il progetto originale:** lo switch Page / Fit text / Reader view appartiene anche al Reader originale; non è una personalizzazione introdotta dal fork. Va mantenuta l'implementazione originale condivisa, senza ricostruire lo switch come componente nuovo.
- **Procedura fonti native:** il loader prova prima il file locale `issues/<n>/assets/<basename-di-source>`; solo se manca o non è raggiungibile usa il valore originale e non alterato di `source` in `issues/<n>/reading.js`. Byte length e CRC32 sono controllati contro `sourceBytes` e `sourceCrc`. I file vengono caricati manualmente; nessun recupero automatico o correzione di URL esterni.
- **Conseguenza operativa:** quando si modifica uno script condiviso, aggiornare il cache key soltanto negli indici interessati. Se lo switch manca, verificare prima gli errori di parsing JavaScript, quindi cache key e sequenza degli script; non cambiare arbitrariamente la logica di visibilità. La verifica positiva dei fascicoli 3 e 4 non equivale alla verifica di tutti i fascicoli 4–172.
