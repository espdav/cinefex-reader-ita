# Cinefex Reader italiano — ROADMAP

Contiene le attività aperte e future e il registro permanente dei codici RD. Regole di scrittura: [AGENTS.md](https://github.com/espdav/cinefex-reader-ita/blob/main/AGENTS.md), RL-16–RL-19. Le modifiche concluse sono nel [CHANGELOG.md](https://github.com/espdav/cinefex-reader-ita/blob/main/CHANGELOG.md); la copertura tecnica è nel [manifest](https://github.com/espdav/cinefex-reader-ita/blob/main/content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](https://github.com/espdav/cinefex-reader-ita/blob/main/READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta. Le modifiche sostanziali allo stato del lavoro sono sincronizzate con il CHANGELOG secondo RL-17; le attività concluse vengono rimosse da questa roadmap.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo/ambito | Dipendenze |
|---|---|---|---|---|---|---|
| **ADESSO** | | | | | | |
| RD-13 | Migliorare in sicurezza i tempi di caricamento delle immagini senza perdita di qualità | IN CORSO | 🟣 MASSIMA | Prima di riprendere la traduzione del fascicolo 3 | App italiana e inglese; immagini | Baseline e verifiche comparative |
| **PROSSIMO** | | | | | | |
| RD-03 | Riprendere la revisione editoriale per autore e completare la traduzione del fascicolo 3 | RIMANDATO | 🔴 ALTA | Solo dopo completamento e verifica di RD-13 | 3 | RD-13; fascicolo 2 completato e verificato |
| RD-05 | Tradurre i fascicoli 4–10 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |
| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO

### RD-13 · Migliorare in sicurezza i tempi di caricamento delle immagini senza perdita di qualità

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** ADESSO; completare e verificare integralmente prima di riprendere la traduzione del fascicolo 3 (RD-03) · **Ambito:** intera applicazione, modalità italiana e inglese, home/catalogo, Reader, gallerie, immagini editoriali e ReadingView · **Dipendenze:** baseline misurabile dell'applicazione attuale; nessuna modifica alle fonti editoriali o agli asset originali.

Questa attività diventa la priorità operativa assoluta e precede la ripresa della traduzione del fascicolo 3. Il sito attuale funziona e la sua stabilità è un requisito da preservare: l'obiettivo non giustifica regressioni, immagini mancanti, composizioni incomplete, perdita di qualità o differenze tra italiano e inglese. Procedere per passi piccoli, isolati, misurabili e reversibili. Non sostituire il sistema esistente finché il nuovo comportamento non abbia superato verifiche comparative; il comportamento attuale deve rimanere disponibile come percorso di riferimento per tutta la sperimentazione.

L'audit preliminare ha individuato in `assets/js/remote-media.js` un'attesa aggregata delle richieste immagini (`Promise.all(jobs)`) prima dell'invio di `cinefexMediaReady`; `assets/js/reader.js` usa tale segnale nel percorso di preparazione/cache delle pagine. Questo è un candidato collo di bottiglia da misurare nel browser, non una giustificazione per rimuovere direttamente l'attesa: alcune pagine sono composte da più immagini/livelli e devono essere visualizzate integre. L'audit ha inoltre rilevato logiche già esistenti in `local-source.js` per fonti locali/ZIP, integrità e cache, in `reader.js` per page cache e precaricamento e in `reading-view.js` per caricamento differito tramite osservazione della visibilità. Queste capacità sono patrimonio da preservare e integrare, non da riscrivere preventivamente.

La ricognizione statica completa, eseguita sul checkout integrale di `main` con `scripts/analyze_image_inventory.py`, copre 29.575 file HTML (4 root, 172 indici, 28.895 pagine e 504 ReadingView), tutti i 172 fascicoli e 786 articoli. Lo scanner ha contato 57.334 voci `localAssets` complessive (57.154 URL distinti; 56.399 voci/URL riferiti a immagini), correggendo il conteggio preliminare di 57.370. Sono state rilevate 188.739 occorrenze di riferimenti immagine e 74.755 URL esatti distinti tra URL HTTPS, schemi logici e percorsi relativi; le sole immagini HTTPS sono 169.626 occorrenze e 55.656 URL distinti. Dimensioni, duplicati, strutture e limiti sono documentati in `docs/performance-baseline/STATIC-INVENTORY.md`. Le 958 URL di `BROWSE_SOURCES` restano un sottoinsieme del catalogo, non il totale delle immagini. Non confondere occorrenze, URL distinti e file fisici.

**Principi inderogabili di sicurezza**
- Il comportamento pubblicato attuale è il riferimento di confronto e deve restare ripristinabile per tutta l'attività.
- Nessuna sostituzione generalizzata, riscrittura completa o modifica simultanea di più sottosistemi critici.
- Ogni cambiamento funzionale deve essere piccolo, isolato, con un commit atomico e verifiche pertinenti prima del successivo.
- Le nuove funzionalità devono essere introdotte inizialmente disattivate; il percorso legacy resta quello predefinito finché non è autorizzata e verificata una promozione.
- Predisporre un selettore centralizzato di modalità, indipendente dalla lingua e condiviso da tutti i componenti. L'eventuale modalità sperimentale deve essere attivabile esplicitamente per prove controllate, senza esporre per errore il nuovo percorso a tutti gli utenti. Evitare due implementazioni distinte IT/EN.
- Il fallback al percorso legacy deve essere definito prima dell'integrazione e deve coprire errori di inizializzazione, risoluzione e caricamento del nuovo percorso, senza lasciare la pagina in stato bloccato o incompleto.
- Non avviare in parallelo due pipeline che scarichino la stessa immagine solo per confrontarle: le misurazioni passive non devono alterare banda, cache o comportamento.
- Prima di ogni modifica recuperare la versione corrente dei file da `main`, controllare le modifiche concorrenti e mantenere intatti asset e fonti preesistenti.
- Nessun force push. Il rollback avviene con ripristino esplicito tramite commit inverso/correzione atomica su `main`, poi verifica del deploy GitHub Pages e del comportamento reale; non basta constatare che il codice è stato ripristinato.
- Non rimuovere il percorso legacy, le cache o i fallback finché il nuovo sistema non è stabilizzato e la decisione di rimozione non è trattata in un passaggio separato.
- Non inserire test browser automatizzati nella pipeline di pubblicazione Pages. Per RD-13 sono ammessi soltanto in un workflow separato, manualmente avviabile e circoscritto, se analisi statiche e test isolati non bastano e il vantaggio netto giustifica manutenzione e tempi. Preferire prima verifiche sul repository e test unitari; usare il browser automatizzato solo per comportamenti reali non dimostrabili altrimenti.

**Piano di attuazione**

1. **Baseline e inventario, senza modificare il comportamento**
   - Mappare tutti i punti che producono, risolvono, precaricano, decodificano e visualizzano immagini: home/catalogo, Reader a pagine, iframe, gallerie, fonti locali e ZIP, ReadingView e immagini ingrandite.
   - Contare immagini uniche e occorrenze, raggruppare per fascicolo, formato, origine e modalità d'uso; distinguere immagini editoriali, copertine, miniature e asset UI. Registrare byte dichiarati e, dove possibile senza download massivo, dimensioni effettive.
   - **Collector manuale declassato:** `docs/performance-baseline/collector.js` resta disponibile solo come strumento diagnostico secondario. Non è più il gate della baseline e non si chiederà all'utente di incollarlo nella Console o ripetere sessioni. I suoi contatori `actionEvents`/`pageChanges` non sono una fonte affidabile per ricostruire tutte le interazioni o l'identità del fascicolo.
   - **Inventario statico completo:** lo scanner offline `scripts/analyze_image_inventory.py` è stato eseguito con successo sul checkout integrale del commit `f39559d7d73f2a59d073c0437577c28401687313`. Ha analizzato tutti i 29.575 HTML, i 172 fascicoli, le mappe media e i file condivisi; conteggi, distribuzioni per schema, duplicati, dimensioni dichiarate, firme strutturali e limiti sono nel report `docs/performance-baseline/STATIC-INVENTORY.md`. L'output grezzo è stato verificato come JSON valido nell'artefatto temporaneo del workflow, senza inserirlo nel repository; il workflow usa-e-getta viene rimosso, mentre lo scanner resta riutilizzabile. L'inventario statico è completo: non occorre ripetere la scansione per scegliere i casi browser.
   - **Harness browser iniziale:** il workflow GitHub Actions separato da Pages è stato creato, si avvia su richiesta e automaticamente su push limitati ai file del Reader/test e usa Chromium headless sul checkout servito localmente. Due run legacy (51149652339 e 51150091663) sono riusciti sui tre archetipi 40 (`indexed`), 126 (`native`) e 172 (`interactive` + `mank`): per ciascuno hanno verificato la pagina iniziale e la successiva, con tutte le immagini dichiarate caricate, nessun errore media e nessuna eccezione JavaScript. Il secondo run ha popolato la cache dei binari Playwright; il beneficio sui tempi sarà misurabile soltanto dai run successivi. Questo è uno smoke test di avvio/navigazione, non ancora una baseline prestazionale né la validazione completa del contratto.
   - **Estensioni ancora necessarie:** riutilizzare la stessa suite per galleria, zoom, ReadingView, errori essenziali, fallback e comportamento responsive. Aggiungere solo scenari che coprano differenze reali; evitare combinazioni ridondanti. Per confronti prestazionali usare condizioni controllate e metriche di composizione integra, senza trattare i tempi dei runner GitHub come prestazioni dei dispositivi degli utenti.
   - **Scelta proporzionata degli strumenti:** riutilizzare Python e `unittest`, già presenti nel progetto e nella pipeline Pages, per verifiche statiche e test deterministici. Il repository non ha `package.json`, lockfile Node, moduli JavaScript isolati né una suite JS: introdurre Node.js/`node:test` o rifattorizzare gli IIFE solo per creare un secondo ambiente di test aggiungerebbe manutenzione senza un beneficio dimostrato. Per i soli test end-to-end che richiedono DOM reale, iframe, layout, decodifica o interazioni, preferire Playwright per Python, integrato con `unittest` e installato esclusivamente nel workflow RD-13; non introdurre Puppeteer/WebDriver o servizi browser esterni. Il workflow browser resta separato da Pages e non ne rallenta la pubblicazione.
   - **Ruolo dei connector MCP:** usare GitHub MCP per leggere sorgenti, consultare workflow, recuperare log e artefatti e analizzare i risultati in ChatGPT. MCP non sostituisce un motore browser: l'esecuzione di Chromium avviene nel runner Actions, mentre ChatGPT interpreta i risultati. Non costruire un MCP dedicato per questa attività.
   - **Separazione dei test:** test deterministici con fixture e risorse simulate per errori, timeout, priorità, deduplicazione e invalidazione; test browser con risorse reali per caricamento, frame, decodifica e tempi. Non confondere risultati simulati con prestazioni di rete reali e non avviare due pipeline concorrenti per confrontare lo stesso asset.
   - **Inventario e casi:**
   - Rilevare separatamente tempo al documento, tempo alla composizione visibile integra e completamento delle risorse secondarie; distinguere immagini essenziali, speculative e fuori schermo. La raccolta deve essere passiva, limitata e priva di dati personali.
   - Conservare JSON integrali per sessione e una sintesi comparabile; non cambiare ancora priorità, cache o segnali di readiness. La baseline si considera sufficiente quando copre gli archetipi e le transizioni critiche, non quando è stato eseguito ogni possibile incrocio di test.

**Prime misure browser — home desktop, 22 dicembre 2026**
- Cache fredda (home-desktop-cold, rilevazione delle 18:03:32.889Z): navigazione 3.075 ms, DOMContentLoaded 584 ms, Load 3.075 ms, 62 risorse e 173 elementi immagine nel DOM; 37 immagini avevano dimensioni naturali disponibili.
- Cache calda (home-desktop-warm, rilevazione delle 18:07:23.408Z): navigazione 738 ms, DOMContentLoaded 536 ms, Load 738 ms, 63 risorse e 173 elementi immagine nel DOM; 37 immagini avevano dimensioni naturali disponibili.
- La durata della navigazione risulta inferiore di circa il 76% nella seconda prova. È un confronto osservato, non ancora una dimostrazione causale dell'effetto cache: rete e server possono variare. Il campo transferSize (1.617 byte in entrambe le prove) appartiene alla sola risorsa di navigazione principale e non rappresenta il trasferimento complessivo della pagina.
- Le 173 immagini DOM non equivalgono a 173 immagini scaricate: 136 elementi avevano src vuoto e dimensioni naturali nulle, coerentemente con elementi lazy non ancora attivati; non vanno conteggiati come errori. Per le immagini Archive.org i byte Resource Timing sono esposti come zero, quindi non sono utilizzabili per dedurre il volume trasferito.
- I due JSON integrali sono conservati in docs/performance-baseline/2026-12-22-home-desktop-cold.json e docs/performance-baseline/2026-12-22-home-desktop-warm.json. La prova warm precedente delle 18:05:55.737Z, con metriche di navigazione identiche alla cold, è stata esclusa perché non rappresentava una nuova navigazione.
- La baseline runtime è soltanto parziale: manca ancora la misurazione dei fascicoli campione e la copertura desktop/mobile prevista dal piano.

- Fascicolo 40 desktop, cache calda (rilevazione 22 dicembre 2026 alle 18:11:41.892Z): navigazione 5.079 ms, DOMContentLoaded 341 ms, Load 5.079 ms; 38 risorse complessive e due frame. Nella pagina principale sono presenti 5 elementi immagine, 3 con dimensioni naturali; l'iframe della prima pagina contiene un'immagine con dimensioni naturali. Le immagini Archive.org misurate hanno durate di circa 3.360–4.637 ms. I byte Resource Timing cross-origin risultano zero e non consentono di stimare il trasferimento. I placeholder con `src` vuoto non sono errori. Il dato conferma che le immagini remote possono incidere sull'attesa, ma non identifica da solo `Promise.all(jobs)` come causa né misura direttamente il momento di visibilità della composizione. Dopo la correzione richiesta dall'utente, il campo `test` del JSON riporta coerentemente `issue-40-desktop-warm`; il file è archiviato in `docs/performance-baseline/2026-12-22-issue-40-desktop-warm.json`.

- Fascicolo 40 desktop, cache fredda (rilevazione 22 dicembre 2026 alle 18:24:58.708Z): navigazione 10.742 ms, DOMContentLoaded 539 ms, Load 10.742 ms; 43 risorse complessive e cinque frame, di cui tre iframe con pagine 000–002 e uno `about:blank`. La pagina principale registra 5 elementi immagine (3 con dimensioni naturali); i tre iframe di pagina contengono ciascuno un'immagine completa e con dimensioni naturali. Le immagini Archive.org misurate durano 3.160–6.687 ms; la più lenta è quella della pagina 49 (6.687 ms). Il terzo iframe pagina parte a 11.378 ms nella timeline delle risorse, dato da considerare insieme alla composizione dei frame. I byte Resource Timing cross-origin sono zero e non stimano il trasferimento; due elementi con `src` vuoto sono placeholder, non errori. Il confronto numerico con la prova warm precedente (5.079 ms, due frame e 38 risorse) non è direttamente conclusivo: la cattura cold include cinque frame e una diversa composizione di risorse. Non attribuire quindi la differenza alla sola cache né dedurre da `loadEvent` il momento di visibilità della pagina. Il JSON integrale è archiviato in `docs/performance-baseline/2026-12-22-issue-40-desktop-cold.json`.

- **Sessione desktop issue 40 del 22 dicembre 2026, rilevazione parziale:** il JSON `docs/performance-baseline/2026-12-22-issue-40-desktop-session-partial.json` è valido e conservato integralmente. Riporta DCL 625 ms, Load 9.970 ms, 42 risorse e tre frame osservati; nel riepilogo risultano 7 immagini, 5 caricate e nessun errore. Le due pagine iframe osservate (000 e 001) contengono ciascuna un'immagine caricata; la seconda è fuori area visibile nello snapshot (dimensioni renderizzate 0×0). La risorsa Archive.org più lenta registrata dura 7.818 ms; i byte Resource Timing cross-origin sono zero e non misurano il trasferimento. Il collector non ha registrato eventi semantici di azione o cambio pagina, ma i suoi listener sono incompleti: i contatori a zero non dimostrano che l'utente non abbia interagito. La rilevazione resta uno snapshot passivo parziale, non sufficiente come baseline prestazionale né per validare il contratto di readiness.

2. **Mappa delle dipendenze e contratto di readiness**
   - [x] Ricostruito il flusso tra `reader.js`, iframe, `remote-media.js`, `local-source.js`, `reading-view.js`, renderer editoriali e catalogo; responsabilità e sequenze sono documentate in `docs/performance-baseline/READINESS-CONTRACT.md`.
   - [x] Definita una classificazione conservativa: immagini e sfondi della pagina corrente sono essenziali per la sua composizione; pagine speculative, anteprime, miniature, gallerie non selezionate e immagini ReadingView fuori viewport sono secondarie. Se la struttura non consente una distinzione certa, la risorsa resta essenziale.
   - [x] Definiti stati separati per documento disponibile, risorse essenziali caricate e decodificate, composizione visibile integra e risorse secondarie completate. La semantica legacy di `cinefexMediaReady` resta invariata durante la fase di analisi.
   - [x] Individuata una criticità del percorso legacy: un errore immagine può emettere `cinefexMediaError` e poi `cinefexMediaReady`; il gestore del Reader può quindi marcare pronta una pagina che contiene risorse mancanti. Documentata come rischio da risolvere nel prototipo isolato, senza modificare il percorso attuale.
   - [ ] Validare il contratto con test deterministici dei componenti e, solo per gli aspetti che richiedono un browser reale, con la suite automatizzata isolata sugli archetipi selezionati; fino a tale verifica non modificare il comportamento legacy di readiness.
   - Se non è possibile classificare con certezza gli elementi di una pagina, mantenere il comportamento conservativo attuale.

3. **Prototipo isolato e disattivato: componenti aggiuntivi, non una seconda applicazione**
   - **Vincolo architetturale:** non clonare il sito, non duplicare le cartelle dei 172 fascicoli, le pagine HTML, i dati, le immagini, i ReadingView o gli asset. Non creare copie parallele di `reader.js`, `remote-media.js` o `local-source.js`. L'applicazione, le superfici, i contenuti e le risorse restano unici e condivisi.
   - Aggiungere soltanto i moduli sperimentali strettamente necessari, in una cartella dedicata (per esempio `assets/js/image-loader/`), dopo aver definito responsabilità e interfacce. La cartella è un confine logico del nuovo codice, non una copia del Reader.
   - **Punti d'integrazione già individuati:**
     - `assets/js/reader.js`, funzione privata `createPageCache()`: possiede gli iframe delle pagine, il ciclo di vita, la pagina attiva, il precaricamento, la cache (limite 7 pagine e budget stimato 96 MiB), la pagina precedente mantenuta durante il cambio e la decisione `record.ready`. È il punto centrale per selezione della modalità e consumo dello stato di readiness; conservare queste responsabilità e non costruire una seconda cache di pagine.
     - `assets/js/remote-media.js`, eseguito dentro ciascun iframe pagina: raccoglie `data-media-src` e `data-media-background`, chiede al parent la risoluzione delle risorse locali, assegna le sorgenti, attende le richieste e comunica `cinefexMediaLoading`, `cinefexMediaError` e `cinefexMediaReady`. È il confine naturale per esporre in modo incrementale gli stati delle risorse della singola pagina. Estendere il protocollo con modifiche circoscritte; non duplicare lo script né avviare una seconda pipeline che richieda gli stessi URL.
     - `assets/js/local-source.js`: resta l'unica implementazione autorevole per cartelle locali/ZIP, verifica byte e CRC32, deduplicazione in-flight, cache LRU e URL Blob. Il prototipo deve riutilizzare `CinefexSources.resolve()`, `image()` e il bridge già presente; non replicare estrazione ZIP, indicizzazione, cache o gestione dei Blob.
     - `assets/js/reading-view.js`: continua a usare il servizio condiviso `CinefexSources.image()` per le immagini editoriali differite. Non modificare questo percorso finché i test non dimostrano che rientra nel collo di bottiglia oggetto della sperimentazione.
   - **Un solo coordinamento per ogni livello:** distinguere lo scheduler delle pagine/iframe già presente in `createPageCache()` dallo scheduling delle risorse dentro una pagina. Prima di introdurre una nuova coda, dimostrare quale livello non è sufficiente; non aggiungere un secondo scheduler che duplichi priorità, richieste o precaricamento già gestiti.
   - Introdurre un selettore centralizzato: legacy predefinito, sperimentale esplicito, indipendente dalla lingua e non persistente. Verificare i parametri URL già in uso. Il parent deve trasmettere la modalità ai frame in modo esplicito e verificabile; non affidarsi a supposizioni sulla propagazione automatica dei parametri negli iframe.
   - **Attivazione manuale prevista:** mantenere `?imageLoader=experimental` come proposta, da confermare dopo il controllo delle collisioni. Senza parametro, tutti i fascicoli e tutte le superfici devono seguire il percorso legacy. Rimuoverlo deve ripristinare il comportamento standard senza pulizie o impostazioni persistenti.
   - Limitare inizialmente la modalità sperimentale agli archetipi 40, 126 e 172; gli altri fascicoli continuano a usare il percorso legacy. I dati e gli asset di tutti i fascicoli restano comunque condivisi e non vengono copiati.
   - Definire un'interfaccia stabile tra loader e Reader: identificazione del frame/pagina e della sua generazione, stati distinti per risorse essenziali, composizione integra, secondarie ed errore essenziale. Una navigazione successiva deve rendere obsoleti gli esiti precedenti senza annullare richieste condivise ancora necessarie.
   - Prevedere un pannello diagnostico soltanto in modalità sperimentale, con modalità effettiva, identificativo pagina/frame, stati readiness e errori; non raccogliere dati personali né generare richieste aggiuntive.
   - Definire e testare il fallback prima di affidare al prototipo la visualizzazione: errori di inizializzazione, protocollo, risoluzione o caricamento devono lasciare disponibile il percorso legacy e non mostrare una composizione incompleta.
   - Prima di scrivere il codice, produrre una mappa finale dei moduli nuovi e dei soli punti di modifica ai file esistenti. Se per isolare il prototipo fosse necessario duplicare un intero sottosistema, fermarsi e ridisegnare l'interfaccia anziché copiare il codice.
4. **Scheduler e priorità delle richieste**
   - Prima stabilire, tramite misure e mappa delle responsabilità, se l'ottimizzazione riguarda lo scheduler delle pagine in `reader.js`, le risorse della singola pagina in `remote-media.js` o entrambi. Non presumere che serva una seconda coda.
   - Solo se necessario, introdurre una coda condivisa con limiti di concorrenza misurati, deduplicazione delle richieste e priorità per la pagina corrente; integrare o sostituire in modo circoscritto la responsabilità esistente, senza mantenere due scheduler concorrenti per lo stesso livello.
   - Dare precedenza alle risorse necessarie per completare la composizione della pagina visibile; poi alle immagini visibili, alle pagine immediatamente successive e infine a gallerie/risorse lontane.
   - Consentire di annullare o de-prioritizzare richieste obsolete quando l'utente cambia pagina rapidamente, senza cancellare risorse condivise ancora necessarie.
   - Adattare il precaricamento a rete, risparmio dati e memoria soltanto sulla base di segnali affidabili e fallback conservativi. Non aumentare indiscriminatamente il numero di pagine anticipate.

5. **Readiness e caricamento progressivo senza pagine incomplete**
   - Separare la disponibilità del documento dal completamento di tutte le richieste secondarie, ma rendere visibile la pagina soltanto quando tutti gli elementi necessari alla sua composizione sono pronti.
   - Consentire il caricamento in background delle risorse non indispensabili alla pagina corrente e delle pagine successive.
   - Preservare ordine, sovrapposizione, ritagli, didascalie, proporzioni e sincronizzazione dei livelli. Nessun flash di immagini mancanti, pagina bianca o composizione parziale.
   - Mantenere un timeout/errore esplicito e un recupero controllato; una richiesta secondaria fallita non deve bloccare indefinitamente la navigazione, mentre una risorsa essenziale mancante non deve essere dichiarata come caricamento riuscito.

6. **Cache, fonti locali e decodifica**
   - Riutilizzare `CinefexSources` come unica autorità per la risoluzione locale/ZIP, i controlli di integrità, la deduplicazione e le cache esistenti; il prototipo non deve introdurre un secondo indice, archivio ZIP, cache Blob o registro di URL. Non indebolire CRC/byte validation né cambiare la precedenza delle fonti.
   - Misurare e poi ottimizzare cache in memoria e cache del browser, URL Blob, rilascio delle risorse e gestione della memoria. Non introdurre persistenza aggiuntiva senza una valutazione di quota, privacy, invalidazione e comportamento offline.
   - Valutare `decoding="async"`, `fetchpriority`, dimensioni esplicite e decodifica anticipata solo per gli elementi per cui i test dimostrano un beneficio. Non applicare lazy loading all'immagine principale o agli elementi necessari alla composizione.
   - Evitare richieste duplicate e decodifiche ripetute; rilasciare URL temporanei solo quando non sono più utilizzati da alcun elemento.

7. **Formati e varianti, soltanto se giustificati**
   - Considerare questa fase solo se, dopo scheduler/cache/decodifica, le misure dimostrano che il peso dei file è ancora un collo di bottiglia.
   - Originali, URL e metadati restano intatti. Qualsiasi variante è aggiuntiva, generata in modo lossless, verificata con confronto pixel-per-pixel e servita con fallback affidabile all'originale.
   - Non applicare compressione lossy, ridimensionamento distruttivo o sostituzione massiva. Le immagini con testo, dettagli fini, trasparenze o composizioni richiedono controlli specifici.
   - Verificare che hosting e browser supportino realmente la strategia scelta; non presumere capacità di trasformazione dinamica su GitHub Pages.

8. **Collaudo progressivo e promozione**
   - Selezionare dal vero inventario un campione minimo di archetipi, evitando duplicazioni: un percorso ordinario/multilivello, un caso ReadingView e un caso speciale solo se introduce una logica di caricamento diversa. Galleria, zoom e navigazione rapida vanno inclusi in sessioni integrate, non trasformati in campagne separate.
   - Automatizzare i controlli statici sull'intero catalogo e i test unitari/integration dei componenti con fixture deterministiche; eseguirli rapidamente prima dei test end-to-end.
   - Usare Playwright/Chromium solo per gli scenari che richiedono DOM, iframe, composizione, immagini decodificate o interazioni reali. Il workflow è separato da Pages, on-demand e limitato ai tre archetipi; produce un report JSON sintetico, log e screenshot solo in caso di fallimento o quando servono a diagnosticare un difetto.
   - Eseguire legacy e prototipo in sessioni isolate e sequenziali, con condizioni dichiarate e cache controllata; confrontare metriche pertinenti (tempo a composizione integra, errori essenziali, risorse secondarie, memoria ove misurabile), non il solo `loadEvent`. Ripetere le misure di prestazione solo quanto basta per distinguere un miglioramento stabile dalla variabilità di rete.
   - Usare emulazione mobile soltanto per verificare layout e interazioni responsive; non presentarla come misura delle prestazioni di un dispositivo fisico. Un controllo manuale è ammesso solo come ultima risorsa per un dubbio visivo non risolvibile automaticamente.
   - Promuovere il nuovo percorso come predefinito solo dopo tutti i gate e il confronto positivo; mantenere il percorso legacy disponibile per un periodo di stabilizzazione.

9. **Rollback e chiusura**
   - Prima di ogni attivazione, provare la disattivazione del flag e il ripristino effettivo del percorso legacy.
   - Definire per ogni fase sintomi di regressione e soglie di arresto: immagini mancanti/alterate, composizione incompleta, peggioramento dei tempi, errori di rete/console, memoria eccessiva, differenze IT/EN o problemi su mobile.
   - Se un controllo fallisce, fermare la progressione, disattivare la modalità sperimentale o ripristinare il commit precedente; non accumulare ulteriori modifiche sopra una regressione.
   - Dopo il rollback, attendere il completamento del deploy e verificare sul sito pubblicato che il comportamento sia tornato equivalente alla baseline.
   - Rimuovere il vecchio percorso soltanto con una modifica separata, dopo stabilizzazione documentata, prove di rollback concluse e nessuna regressione nota.

10. **Chiusura documentale e ritiro della regola temporanea**
   - Soltanto dopo che tutti i criteri «Fatto quando» di RD-13 sono soddisfatti, le verifiche finali sono superate e RD-13 è formalmente completata, rimuovere da `AGENTS.md` la regola temporanea RL-22 sulla registrazione progressiva dei test RD-13 e la relativa voce nell'indice.
   - Non rimuovere RL-22 prima della chiusura effettiva di RD-13: la regola resta obbligatoria durante tutta la raccolta, sperimentazione, verifica e stabilizzazione.
   - Registrare nel CHANGELOG il completamento di RD-13 e il contestuale ritiro della regola temporanea; aggiornare la ROADMAP secondo le regole di chiusura delle attività.


**Fatto quando**
- [ ] Esiste una baseline automatizzata e ripetibile del percorso legacy, con test deterministici dei componenti e misure browser sui soli archetipi distinti; nessuna sessione manuale è richiesta per raccogliere i dati ordinari.
- [x] L'inventario statico copre tutti i 172 fascicoli e documenta immagini uniche, occorrenze, origini, dimensioni dichiarate, punti di caricamento e archetipi, esplicitando limiti e copertura.
- [x] Il flusso delle richieste e il contratto di readiness sono documentati; le immagini necessarie a una composizione sono distinte dalle risorse secondarie. La validazione browser del contratto resta un gate separato.
- [ ] Il prototipo è isolato, inizialmente disattivato e non modifica il comportamento legacy predefinito.
- [ ] Il prototipo aggiunge soltanto moduli circoscritti: nessuna copia dell'applicazione, dei fascicoli, delle pagine, dei dati o degli asset; cache, fonti e servizi condivisi restano unici.
- [ ] Il selettore di modalità è unico e condiviso; italiano e inglese usano lo stesso codice e le stesse regole.
- [ ] Il fallback al percorso legacy è verificato in caso di errore del nuovo sistema.
- [ ] Scheduler e priorità riducono le attese senza sottrarre risorse alla pagina corrente o generare richieste duplicate.
- [ ] La pagina visibile non viene mostrata con livelli o immagini essenziali mancanti; il caricamento secondario non blocca inutilmente la navigazione.
- [ ] Fonti locali/ZIP, precedenza delle fonti, byte/CRC32, gallerie, zoom e ReadingView mantengono il comportamento corretto.
- [ ] Nessun originale, URL sorgente, ReadingView o asset editoriale è stato alterato; eventuali varianti sono aggiuntive e lossless.
- [ ] Test statici/unitari pertinenti coprono l'intero catalogo; una suite browser automatizzata separata verifica soltanto gli archetipi e le transizioni non dimostrabili altrimenti; l'intervento manuale resta eccezionale e motivato.
- [ ] Le misure prima/dopo dimostrano un miglioramento riproducibile senza perdita di qualità, completezza, affidabilità o compatibilità.
- [ ] La disattivazione e il rollback Git/deploy sono stati provati e riportano il sito pubblicato al comportamento della baseline.
- [ ] Il nuovo percorso è stato stabilizzato mantenendo disponibile il legacy; ogni eventuale rimozione del legacy è stata rinviata a un intervento separato.
- [ ] Solo dopo il completamento e la verifica di RD-13 viene ripresa RD-03, cioè la traduzione del fascicolo 3.
- [ ] Dopo il soddisfacimento di tutti i criteri di completamento e la chiusura formale di RD-13, RL-22 è rimossa da `AGENTS.md` e il ritiro è registrato nel CHANGELOG.

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** procedere articolo per articolo · **Fascicolo:** 3 · **Dipende da:** fascicolo 2 completato e verificato.

Questa attività è una sperimentazione editoriale. Il metodo descritto sotto si applica al solo fascicolo 3 durante la prova: non è ancora una procedura generale obbligatoria. Dopo aver completato la prova e aver esaminato insieme il risultato, chiedere/attendere la valutazione dell'utente. **Soltanto se la valutazione congiunta è positiva**, formalizzare il metodo approvato in `AGENTS.md` come procedura standard e applicarlo a tutti i fascicoli successivi ancora da tradurre. Se la valutazione non è positiva, correggere il metodo sulla base delle osservazioni e non estenderlo agli altri fascicoli.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti. I fascicoli 1 e 2 restano completati e verificati: non riaprire, modificare o usare come bersaglio di revisione le loro traduzioni e i relativi Reader View.

La priorità di questa attività non è soltanto la copertura: ogni articolo deve diventare un testo italiano naturale e fedele alla voce del suo autore. Non applicare uno stile Cinefex uniforme. Il profilo stilistico va ricavato dalla fonte di ciascun articolo e usato come guida flessibile, senza trasformarlo in una formula o riscrivere l'autore. Nelle interviste e nelle citazioni preservare anche la voce distinta degli intervistati e delle persone citate.

**Metodo editoriale, da applicare a ogni articolo**
1. **Inventario e comprensione integrale:** identificare autore, titolo, struttura, pagine, paragrafi, citazioni, interviste, crediti e didascalie; leggere l'articolo originale nel suo insieme prima di tradurre i singoli blocchi.
2. **Profilo stilistico specifico:** annotare in modo sintetico tono, registro, ritmo dei periodi, livello tecnico, lessico, uso di ironia o narrazione e rapporto con il lettore. Distinguere la voce del giornalista da quella di intervistati e citazioni. Non dedurre caratteristiche non supportate dal testo.
3. **Traduzione editoriale:** tradurre il significato e l'intenzione, non la sintassi inglese; riformulare liberamente quando necessario per ottenere italiano idiomatico, mantenendo fatti, sfumature, enfasi, ambiguità intenzionali e personalità della voce originale. Non aggiungere spiegazioni, abbellimenti o interpretazioni assenti dalla fonte.
4. **Confronto bilingue semantico:** verificare ogni blocco rispetto alla fonte per omissioni, aggiunte, errori di interpretazione, relazioni logiche, tempi, soggetti, dati, nomi, riferimenti tecnici e tono. Il confronto non si limita al numero dei paragrafi o alla corrispondenza uno-a-uno: deve accertare che il contenuto e l'intenzione siano preservati anche quando la frase italiana è stata ristrutturata.
5. **Revisione monolingue italiana:** rileggere l'articolo senza appoggiarsi all'inglese; eliminare calchi, rigidità, ripetizioni, transizioni innaturali e uniformità artificiale. Conservare il ritmo e il registro specifici dell'autore, senza rendere tutti gli articoli ugualmente colloquiali o letterari.
6. **Coerenza terminologica contestuale:** registrare le scelte tecniche e ricorrenti in un glossario progressivo, come appunto di lavoro temporaneo; distinguere termini da tradurre, termini da mantenere in inglese ed equivalenti italiani consolidati. La coerenza non deve prevalere sul significato specifico del contesto.
7. **Verifica strutturale e tecnica:** controllare copertura di tutti i testi e didascalie, associazione delle didascalie alle figure, ordine, confini dei blocchi, JSON e manifest; preservare immagini e asset originali.
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-12.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico di lavoro per ogni articolo, conservato in appunti temporanei, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate in appunti temporanei e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-12.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

## PROSSIMO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** procedere articolo per articolo · **Fascicolo:** 3 · **Dipende da:** fascicolo 2 completato e verificato.

Questa attività è una sperimentazione editoriale. Il metodo descritto sotto si applica al solo fascicolo 3 durante la prova: non è ancora una procedura generale obbligatoria. Dopo aver completato la prova e aver esaminato insieme il risultato, chiedere/attendere la valutazione dell'utente. **Soltanto se la valutazione congiunta è positiva**, formalizzare il metodo approvato in `AGENTS.md` come procedura standard e applicarlo a tutti i fascicoli successivi ancora da tradurre. Se la valutazione non è positiva, correggere il metodo sulla base delle osservazioni e non estenderlo agli altri fascicoli.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti. I fascicoli 1 e 2 restano completati e verificati: non riaprire, modificare o usare come bersaglio di revisione le loro traduzioni e i relativi Reader View.

La priorità di questa attività non è soltanto la copertura: ogni articolo deve diventare un testo italiano naturale e fedele alla voce del suo autore. Non applicare uno stile Cinefex uniforme. Il profilo stilistico va ricavato dalla fonte di ciascun articolo e usato come guida flessibile, senza trasformarlo in una formula o riscrivere l'autore. Nelle interviste e nelle citazioni preservare anche la voce distinta degli intervistati e delle persone citate.

**Metodo editoriale, da applicare a ogni articolo**
1. **Inventario e comprensione integrale:** identificare autore, titolo, struttura, pagine, paragrafi, citazioni, interviste, crediti e didascalie; leggere l'articolo originale nel suo insieme prima di tradurre i singoli blocchi.
2. **Profilo stilistico specifico:** annotare in modo sintetico tono, registro, ritmo dei periodi, livello tecnico, lessico, uso di ironia o narrazione e rapporto con il lettore. Distinguere la voce del giornalista da quella di intervistati e citazioni. Non dedurre caratteristiche non supportate dal testo.
3. **Traduzione editoriale:** tradurre il significato e l'intenzione, non la sintassi inglese; riformulare liberamente quando necessario per ottenere italiano idiomatico, mantenendo fatti, sfumature, enfasi, ambiguità intenzionali e personalità della voce originale. Non aggiungere spiegazioni, abbellimenti o interpretazioni assenti dalla fonte.
4. **Confronto bilingue semantico:** verificare ogni blocco rispetto alla fonte per omissioni, aggiunte, errori di interpretazione, relazioni logiche, tempi, soggetti, dati, nomi, riferimenti tecnici e tono. Il confronto non si limita al numero dei paragrafi o alla corrispondenza uno-a-uno: deve accertare che il contenuto e l'intenzione siano preservati anche quando la frase italiana è stata ristrutturata.
5. **Revisione monolingue italiana:** rileggere l'articolo senza appoggiarsi all'inglese; eliminare calchi, rigidità, ripetizioni, transizioni innaturali e uniformità artificiale. Conservare il ritmo e il registro specifici dell'autore, senza rendere tutti gli articoli ugualmente colloquiali o letterari.
6. **Coerenza terminologica contestuale:** registrare le scelte tecniche e ricorrenti in un glossario progressivo, come appunto di lavoro temporaneo; distinguere termini da tradurre, termini da mantenere in inglese ed equivalenti italiani consolidati. La coerenza non deve prevalere sul significato specifico del contesto.
7. **Verifica strutturale e tecnica:** controllare copertura di tutti i testi e didascalie, associazione delle didascalie alle figure, ordine, confini dei blocchi, JSON e manifest; preservare immagini e asset originali.
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-12.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico di lavoro per ogni articolo, conservato in appunti temporanei, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate in appunti temporanei e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-12.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

## PROSSIMO

### RD-05 · Tradurre i fascicoli 4–10

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, in sequenza e un fascicolo alla volta · **Fascicoli:** 4–10.

Tradurre i fascicoli 4–10 utilizzando i ReadingView HTML nativi dichiarati nei rispettivi `issues/<n>/reading.js` e catalogati in `READINGVIEW_SOURCES.md`. Le fonti locali sono già state caricate e sottoposte ai controlli byte/CRC32; prima della traduzione di ciascun articolo verificare che il file locale corrisponda ai metadati e che la fonte sia quella effettivamente dichiarata. Non sostituire le fonti con estrazioni, OCR o trascrizioni da immagini. Applicare la procedura editoriale standard formalizzata in `AGENTS.md`.

**Fatto quando**
- [ ] Inventariati, per ciascun fascicolo 4–10, tutti gli articoli, i contenuti editoriali e le didascalie presenti nei ReadingView nativi.
- [ ] Verificati i file HTML locali rispetto a `sourceBytes` e `sourceCrc` e usati come fonti primarie.
- [ ] Tradotti integralmente tutti i contenuti editoriali e tutte le didascalie, senza omissioni.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata per ciascun fascicolo.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

### RD-07 · Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo RD-05, in sequenza e un fascicolo alla volta · **Fascicoli:** 11–172.

La fonte da usare dipende dalla tipologia effettivamente dichiarata in ciascun `issues/<n>/reading.js`; non uniformare i fascicoli né dedurre la fonte dal solo intervallo numerico.

- **Fascicoli 11–40:** usare esclusivamente il testo già ricostruito nel fork secondo RL-09. Non cercare fonti native ReadingView e non eseguire nuovo OCR.
- **Fascicoli 41–126:** usare i ReadingView HTML nativi in formato ordinario, dichiarati nei rispettivi `reading.js`, caricati localmente e verificati rispetto a `sourceBytes` e `sourceCrc`.
- **Fascicoli 127–172:** verificare fascicolo per fascicolo i ReadingView nativi in formato `interactive` e la loro effettiva compatibilità come fonte editoriale. I metadati non sono necessariamente omogenei in tutto l'intervallo: per esempio, l'issue 172 dichiara il formato speciale `mank`, non `interactive`. Per ogni formato speciale verificare struttura, contenuto testuale, didascalie e possibilità di confronto integrale prima di autorizzarne l'uso come fonte. Se una fonte interactive o speciale non è adeguata o non è verificabile, sospendere quel fascicolo e segnalarlo; non sostituirla con OCR, scansioni o fonti non dichiarate.

Applicare a tutti i fascicoli la procedura editoriale standard formalizzata in `AGENTS.md`, mantenendo distinta la modalità di acquisizione della fonte. Procedere sempre un fascicolo alla volta.

**Fatto quando**
- [ ] Per ogni fascicolo 11–172 è identificata e verificata la fonte autorizzata in base ai metadati effettivi del relativo `reading.js`.
- [ ] Per gli issue 11–40 sono usati esclusivamente i testi già ricostruiti nel fork, con mapping, patch e associazioni esistenti.
- [ ] Per gli issue 41–126 i ReadingView HTML nativi ordinari sono verificati e usati integralmente come fonte.
- [ ] Per gli issue 127–172 è completata la verifica individuale dei formati `interactive` e speciali, incluso `mank` dove presente; nessun formato è considerato idoneo per semplice appartenenza all'intervallo.
- [ ] Tradotti integralmente i contenuti editoriali e tutte le didascalie della fonte autorizzata, senza omissioni.
- [ ] Applicati mapping e patch necessari, mantenendo ordine, paragrafi e associazioni alle figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

### RD-12 · Progettare e realizzare un MCP remoto multipiattaforma su fonti editoriali ufficiali

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** dopo le priorità di traduzione RD-03, RD-05 e RD-07; il gate delle fonti è già superato · **Ambito:** ReadingView HTML nativi disponibili nel fork e testi editoriali già ricostruiti per gli issue 11–40 · **Dipende da:** priorità operative di traduzione; gate delle fonti completato.

L'MCP dovrà interrogare esclusivamente il materiale editoriale autorizzato già presente nel fork: (1) i file HTML nativi ReadingView dichiarati nei rispettivi `issues/<n>/reading.js`, caricati in `issues/<n>/assets/` e verificati; (2) per gli issue 11–40, i testi editoriali già ricostruiti e disponibili nel fork secondo RL-09. Non usare altri indici testuali generici come fonte sostitutiva, né testi derivati da OCR, scansioni, immagini, trascrizioni automatiche, repository esterni o fonti non dichiarate. Il gate di disponibilità delle fonti riportato sotto è stato superato. La progettazione tecnica e la generazione del corpus potranno iniziare quando RD-12 raggiungerà la propria priorità operativa.

La funzione prevista da RD-12 è un servizio MCP remoto esterno al sito, non una funzione conversazionale integrata nella barra di ricerca (obiettivo distinto di RD-11). Il connettore dovrà funzionare da remoto, senza richiedere l'avvio di un server sul computer dell'utente, ed essere compatibile con ChatGPT e Claude sulle superfici effettivamente supportate. Un'unica implementazione MCP read-only, con endpoint HTTPS stabile e trasporto remoto standard, dovrà offrire ricerca e recupero di articoli, pagine e metadati. L'utente potrà formulare domande in italiano o inglese; il client potrà tradurre/espandere la query, ma le prove restituite dovranno sempre provenire dal corpus autorizzato e riportare fascicolo, articolo, pagina, lingua, estratto e link Reader verificabile.

**Gate delle fonti — superato**
- [x] Tutti i file HTML nativi previsti da `READINGVIEW_SOURCES.md` e dai rispettivi `reading.js` sono caricati nei percorsi locali previsti.
- [x] Byte length e CRC32 di tutti i file nativi sono conformi ai metadati `sourceBytes` e `sourceCrc`: audit 1–172 concluso con 505/505 record conformi.
- [x] L'utente ha verificato nell'app Reader l'apertura delle fonti native e ha confermato di non aver rilevato link corrotti.
- [x] L'utente ha verificato nel Reader i testi degli issue 11–40: risultano disponibili e leggibili; test umano superato.
- Il gate è completato. Se durante la successiva costruzione del corpus emerge una discrepanza concreta di fonte o associazione, sospendere l'inclusione del record interessato e verificarlo prima di procedere.

**Piano di attuazione, da avviare secondo la sequenza operativa della roadmap**

1. **Inventario e schema delle sole fonti ammesse**
   - Leggere direttamente i ReadingView HTML locali verificati per gli issue con fonte nativa.
   - Riutilizzare esclusivamente i testi editoriali già presenti nel fork per gli issue 11–40, rispettando RL-09 e i mapping esistenti.
   - Conservare la struttura originale: fascicolo, articolo, autore, pagine, paragrafi, titoli, didascalie e collegamenti; mantenere distinte le didascalie dal testo editoriale quando la fonte lo consente.
   - Registrare la provenienza di ogni record e la versione della fonte; escludere esplicitamente qualsiasi input non autorizzato.
2. **Ricerca**
   - Implementare ricerca lessicale e per frasi, nomi, titoli e filtri per fascicolo/anno, con paginazione e ranking spiegabile.
   - Provare domande in italiano e inglese su film, persone, studi, tecniche, temi e pagine specifiche.
   - Verificare che ogni risultato abbia una corrispondenza reale nel testo autorizzato e un URL Reader corretto; dichiarare lacune e copertura parziale.
3. **Server MCP**
   - Implementare strumenti read-only per ricerca catalogo, recupero articolo, pagina e metadati fascicolo.
   - Definire schemi, limiti, paginazione, errori, estratti e riferimenti delle fonti.
   - Usare Streamable HTTP o altro trasporto remoto standard effettivamente supportato dai due client; validare con MCP Inspector.
4. **Hosting e pubblicazione**
   - Valutare l'hosting serverless HTTPS, senza considerare Cloudflare o altri provider già approvati.
   - Pubblicare il corpus con versionamento e aggiornamento atomico; mantenere una versione valida per rollback.
   - Misurare quote, costi, CPU, memoria, letture, caching e rate limiting prima di scegliere il piano.
5. **Collegamento ai client**
   - Collaudare ChatGPT web e le possibilità reali dell'app mobile senza promettere il supporto MCP mobile diretto non documentato.
   - Collaudare Claude web e app mobile sullo stesso account, verificando discovery ed esecuzione degli strumenti.
   - Registrare requisiti di piano, autenticazione e differenze tra superfici.
6. **Collaudo**
   - Provare gli otto scenari d'uso previsti: film, tecniche VFX, persone/studi, recupero articolo, articoli collegati, pagina specifica, ricerca tematica e confronto temporale.
   - Eseguire ogni scenario in italiano e inglese, controllando accuratezza, completezza rispetto alle fonti disponibili, estratti, link e gestione dei risultati mancanti.
   - Valutare con l'utente l'utilità e la qualità del connettore prima di qualsiasi estensione.

**Vincoli architetturali**
- I dettagli di implementazione qui elencati sono preliminari: quando RD-12 sarà avviata, trasferire i contratti tecnici stabili in una guida dedicata, senza duplicare le regole di AGENTS. Il perimetro del corpus è chiuso alle due categorie di fonti indicate: ReadingView HTML nativi locali verificati e testi editoriali già presenti nel fork per gli issue 11–40.
- È vietato creare o usare un corpus analizzato tramite OCR, anche se il risultato è già presente in un indice o in un file intermedio.
- Nessun recupero automatico di ReadingView: il caricamento resta manuale secondo RL-07.
- Nessun contenuto italiano verrà aggiunto automaticamente al corpus: un'eventuale estensione richiederà una decisione esplicita dell'utente.
- Gli strumenti restano read-only; non devono accedere a dati privati o scrivere nel repository.
- Il sito GitHub Pages e la ricerca tradizionale restano indipendenti dal server MCP.

**Fatto quando**
- [x] Tutti gli HTML nativi previsti da `READINGVIEW_SOURCES.md` sono caricati nel fork e superano byte length e CRC32.
- [x] Tutti gli HTML nativi si aprono correttamente nell'app Reader; verifica umana confermata dall'utente.
- [x] I testi editoriali degli issue 11–40 sono disponibili e leggibili nel Reader; verifica umana confermata dall'utente.
- [ ] È definito e verificabile l'elenco delle sole fonti ammesse, senza dipendenze da contenuti OCR o da indici generici non autorizzati.
- [ ] Il corpus MCP è generato esclusivamente dai ReadingView HTML nativi verificati e dai testi già disponibili degli issue 11–40.
- [ ] Ricerca e quattro strumenti MCP read-only sono implementati e collaudati con MCP Inspector.
- [ ] Hosting remoto HTTPS, pubblicazione versionata, sicurezza, limiti e rollback sono verificati.
- [ ] Connessione ed esecuzione sono collaudate su ChatGPT web e sulle superfici Claude supportate; le limitazioni mobile sono documentate.
- [ ] Gli otto scenari sono superati in italiano e inglese con riferimenti e link Reader verificabili.
- [ ] Copertura, provenienza, aggiornamento, costi e manutenzione sono documentati e l'utente ha valutato positivamente il connettore.

## PIÙ AVANTI

### RD-13 · Migliorare i tempi di caricamento delle immagini senza perdita di qualità

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo le priorità operative correnti · **Ambito:** modalità italiana e inglese dell'app, tutte le immagini del Reader e del catalogo interessate dal caricamento.

Ridurre i tempi di attesa e la quantità di dati trasferiti dove possibile, senza degradare la qualità visiva delle immagini. L'intervento dovrà partire da misurazioni e dall'analisi del caricamento effettivo: individuare immagini, pagine o percorsi più lenti e distinguere i problemi di trasferimento, dimensionamento, caching e priorità di caricamento. Valutare soluzioni compatibili con le immagini originali e con i diversi schermi, come varianti responsive adatte alla dimensione visualizzata, formati moderni con fallback, caricamento differito delle immagini fuori schermo e caching efficace. Non modificare o sostituire gli asset originali e non applicare compressioni con perdita che riducano la qualità percepibile.

**Fatto quando**
- [ ] Rilevati tempi e dimensioni di caricamento iniziali per percorsi rappresentativi dell'app italiana e inglese, su desktop e mobile.
- [ ] Individuate le cause principali dei ritardi, distinguendo rete, peso, dimensioni, formato, caching e priorità.
- [ ] Definiti interventi misurabili che mantengano la qualità visiva originale; ogni eventuale variante è confrontata con l'originale alla dimensione d'uso.
- [ ] Implementate le ottimizzazioni senza alterare o eliminare gli asset immagine originali.
- [ ] Verificati caricamento progressivo, immagini fuori schermo, fallback dei formati e comportamento con cache fredda e calda.
- [ ] Confrontati i tempi prima/dopo nelle stesse condizioni per entrambe le lingue e per desktop/mobile, documentando i risultati.
- [ ] Confermata con controllo visivo che non vi siano perdita di dettaglio, artefatti, ritagli o variazioni indesiderate.

### RD-11 · Valutare una ricerca conversazionale assistita da LLM integrata nel sito

**Stato:** DA FARE · **Priorità:** ⚪ MINIMA · **Quando:** idea futura, senza bloccare traduzioni, Reader View o ricerca attuale · **Ambito:** ricerca intelligente bilingue del catalogo, compatibile con GitHub Pages.

Questa attività riguarda una funzione conversazionale integrata nel sito Cinefex Reader. È distinta da RD-12, che riguarda un servizio MCP remoto destinato a client AI esterni. Valutare il collegamento dell'intero corpus Cinefex disponibile nel repository a un modello linguistico gratuito (ad esempio Gemini tramite API e relativo piano gratuito, nei limiti effettivi del servizio). L'obiettivo è trasformare la barra di ricerca in un'interfaccia conversazionale capace di interpretare domande in linguaggio naturale e restituire risultati verificabili, non sostituire l'indice testuale né alterare la ricerca tradizionale.

Per «addestrare» il modello si intende inizialmente rendergli consultabili i contenuti inglesi e italiani tramite indicizzazione/recupero contestuale (RAG), non presumere un fine-tuning gratuito. Il modello deve rispondere usando il corpus disponibile e citare sempre le fonti interne: fascicolo, articolo, pagina, riferimento e link al Reader View, con estratti fedeli al testo indicizzato. Deve dichiarare quando il corpus non contiene elementi sufficienti e non inventare collegamenti o riferimenti.

**Vincolo architetturale fondamentale:** GitHub Pages ospita soltanto file statici. Una chiave API non deve mai essere inserita nel JavaScript o nei file pubblici del repository. Per chiamare il modello occorre valutare un proxy/backend esterno o una funzione serverless con segreti protetti e piano gratuito compatibile; verificare limiti, quote, condizioni d'uso, disponibilità geografica, CORS, protezione da abuso e sostenibilità nel tempo. Se non esiste una soluzione gratuita e sicura compatibile con il sito statico, mantenere la ricerca attuale e rinviare la funzione AI. Il progetto deve continuare a funzionare anche quando il provider è indisponibile o la quota è esaurita.

**Esempi di richieste da supportare**
- **Cercare un film:** «Trova gli articoli di Cinefex su *Jurassic Park*.»
- **Approfondire una tecnica VFX:** «Cerca i passaggi che parlano di miniature, animatronica o matte painting.»
- **Cercare persone o studi:** «In quali numeri si parla di Dennis Muren?» oppure «Trova i riferimenti a Industrial Light & Magic.»
- **Recuperare un articolo:** «Trova l'articolo su *Blade Runner* e indicami numero, pagine e link.»
- **Esplorare temi collegati:** «Quali altri articoli sono associati a questo titolo nel catalogo?»
- **Trovare una pagina specifica:** «Apri il numero 100 a pagina 12 e mostrami il riferimento e l'estratto indicizzato.»
- **Preparare una ricerca tematica:** «Raccogli i risultati Cinefex su effetti pratici e CGI nei film degli anni '90, con le fonti.»
- **Confrontare nel tempo:** «Come cambiano i riferimenti alla motion capture nei diversi numeri?»

**Fatto quando**
- [ ] Verificata la fattibilità di un provider LLM con API gratuita, quote e condizioni compatibili con l'uso previsto; Gemini è un candidato da valutare, non una scelta già approvata.
- [ ] Individuata un'architettura sicura per GitHub Pages, con proxy/serverless e chiavi API non esposte al client; documentati costi, limiti e fallback.
- [ ] Definito un corpus bilingue EN/IT consultabile, con metadati e riferimenti stabili a fascicolo, articolo, pagina, estratto e Reader View.
- [ ] Progettato il recupero contestuale (RAG) e la generazione di risposte vincolate alle fonti, senza fine-tuning presunto o uso di contenuti non presenti nel repository.
- [ ] Definiti limiti di richiesta, gestione quote, privacy, errori, indisponibilità del provider e protezione da abuso.
- [ ] Prototipate e verificate le otto tipologie di domande riportate sopra, controllando accuratezza, citazioni e link.
- [ ] Integrata la funzione come modalità aggiuntiva della barra di ricerca, mantenendo disponibile e indipendente la ricerca tradizionale italiana e inglese.
- [ ] Verificato il funzionamento del sito statico su GitHub Pages e il fallback quando l'API non è disponibile.

## Registro permanente dei codici RD

Questo registro conserva esclusivamente gli identificatori assegnati e il loro stato. Non è una cronologia né una raccolta di schede concluse: le motivazioni e gli esiti delle attività completate restano nel CHANGELOG. Le righe ritirate non si eliminano mai e non autorizzano il riutilizzo del codice.

| Codice | Stato |
|---|---|
| RD-01 | RITIRATO |
| RD-02 | RITIRATO |
| RD-03 | ATTIVO |
| RD-04 | RITIRATO |
| RD-05 | ATTIVO |
| RD-06 | RITIRATO |
| RD-07 | ATTIVO |
| RD-08 | RITIRATO |
| RD-09 | RITIRATO |
| RD-10 | RITIRATO |
| RD-11 | ATTIVO |
| RD-12 | ATTIVO |
| RD-13 | ATTIVO |
