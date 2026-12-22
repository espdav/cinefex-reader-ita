# RD-13 — Download preventivo globale e cache locale di immagini e font

**Stato:** ricerca di fattibilità e piano dettagliato; implementazione non avviata.  
**Obiettivo richiesto:** dalla prima visita al sito avviare automaticamente il download in blocco di tutte le immagini e i font dell'intero catalogo, senza attendere la visita dei singoli fascicoli. La coda procede finché la scheda resta aperta; alla chiusura i file completati devono rimanere nello storage locale del browser. Alla riapertura, il sistema salta i file già presenti e riprende quelli mancanti. Internet Archive resta l'unica fonte remota e il fallback. Nessun provider esterno, proxy a pagamento o modifica agli originali.

## 1. Verdetto della ricerca

**La coda globale mentre la scheda è aperta è realizzabile. La conservazione locale dopo la chiusura è possibile ma non garantibile su tutti i browser. Il download integrale affidabile di tutte le immagini e i font, con gli URL Archive.org attualmente usati dal Reader, non è ancora dimostrato e incontra un blocco tecnico potenzialmente decisivo: CORS sulle risposte binarie.**

La decisione non è quindi «implementare subito il download di 14,65 GB». Prima serve superare un gate di compatibilità CORS e storage con test reali sui medesimi URL del repository.

### 1.1 Cosa è possibile

- Un task avviato dalla pagina può gestire una coda di download, limitare le richieste simultanee, aggiornare la UI e salvare checkpoint in IndexedDB.
- Cache API e IndexedDB conservano dati su disco, normalmente oltre la chiusura della scheda e del browser, finché il browser non li elimina.
- Un Service Worker può intercettare richieste delle pagine sotto il proprio scope e restituire risorse locali; il suo processo non resta però attivo indefinitamente.
- Alla successiva apertura il sito può ricostruire la coda dal manifest, controllare le risorse già presenti e riprendere i download incompleti.
- Il download può essere avviato automaticamente alla prima visita, dopo il caricamento prioritario dell'interfaccia, con avviso visibile di spazio e traffico e controlli pausa/ripresa/arresto.

### 1.2 Cosa non si può garantire

- Chiudendo la scheda, le richieste ancora in corso possono essere interrotte. Si conservano solo i file completati e confermati nello storage. La coda riparte alla successiva visita.
- Schede in background, risparmio energetico, sospensione del computer, memoria insufficiente o politiche del browser possono rallentare o sospendere il task anche senza chiudere la scheda.
- La persistenza dello storage non è assoluta: l'utente può cancellarlo e il browser può espellere dati in modalità best-effort. `navigator.storage.persist()` può essere negato.
- Non è possibile garantire che tutti i dispositivi abbiano spazio per l'intero archivio. Il sistema deve dichiarare esplicitamente «completo», «parziale» o «non avviato» in base a verifiche reali, mai presumere il completamento.
- Background Fetch non è Baseline e non è supportato da tutti i browser; Periodic Background Sync in Chrome richiede una PWA installata, engagement e pianificazione decisa dal browser, e non è disponibile in una normale scheda. Nessuna delle due API può essere requisito del progetto.

## 2. Il blocco tecnico più importante: CORS di Internet Archive

### 2.1 URL effettivi del Reader

I mapping attuali usano URL del tipo:

`https://archive.org/download/<identifier>/<archivio>.zip/images%2F<file>`

Per esempio, nell'issue 1 le immagini sono membri di un archivio ZIP ospitato su Internet Archive. Il Reader li carica come risorse cross-origin e, quando necessario, li risolve attraverso `CinefexSources` e il bridge `postMessage` tra pagina principale e iframe.

La possibilità di visualizzare un'immagine con `<img src>` **non** implica che JavaScript possa scaricarne e leggere i byte con `fetch()`. Per un download manager che deve controllare dimensioni, checksum e salvare Blob/stream leggibili serve una risposta CORS valida su tutta la catena di redirect, compreso il data node finale.

### 2.2 Risposte opaque e costo di storage

Se il server non autorizza CORS, `fetch(..., {mode:"no-cors"})` produce una risposta opaque: JavaScript non può leggerne status, header o body. `Cache.put()` può memorizzarla, ma non rende leggibili i byte e non consente di verificarne CRC32/SHA-256.

C'è un rischio ulteriore: Chrome applica un padding di quota alle risposte opaque; la documentazione Workbox di Google indica un impatto minimo approssimativo di 7 MB per singola risposta opaque memorizzata. Se tale comportamento si applicasse agli URL Cinefex:
- 154 immagini dell'issue 1 potrebbero contabilizzare circa 1,05 GiB di quota pur pesando circa 34,5 MB reali;
- 55.648 riferimenti immagine non `local-media` potrebbero teoricamente contabilizzare circa 380,4 GiB prima della deduplicazione URL; i 751 poster `local-media` non richiedono questa richiesta remota.

Sono stime di rischio, non misure effettuate sul browser del progetto. Bastano però a escludere l'uso indiscriminato di risposte opaque per la cache globale finché un test reale non dimostra diversamente.

Una fonte tecnica indipendente che descrive gli endpoint Archive.org segnala che `/metadata/{id}` è CORS-enabled, mentre `/download/{id}/{file}` e i data node binari non lo sono. Non è documentazione normativa ufficiale dell'Internet Archive e non sostituisce la verifica live dei nostri URL. Il repository dweb-mirror documenta inoltre una route interna `/cors/{identifier}/...`, ma non dimostra che esista un endpoint pubblico stabile utilizzabile da Cinefex.

**Gate obbligatorio:** provare in browser gli URL esatti di immagini e video, registrando redirect finale, `response.type`, status, `Access-Control-Allow-Origin`, `Content-Type`, `Content-Length`, `Cache-Control`, `ETag`, `Accept-Ranges` e `Content-Range`. Non implementare il download globale con Cache API se le risposte sono opaque.

### 2.3 Possibili percorsi da verificare

1. **URL Archive.org attuali:** verificare se i redirect reali e i data node consentono CORS per le risorse del progetto. Non darlo per scontato.
2. **Endpoint pubblico alternativo dell'Internet Archive:** verificare se esiste un percorso CORS ufficiale e stabile che restituisca esattamente gli stessi byte originali per i file ZIP-member usati da Cinefex. La route `/cors/` e IIIF sono soltanto piste di ricerca, non soluzioni approvate; IIIF può restituire derivati e non è automaticamente equivalente ai file originali.
3. **Cache HTTP nativa del browser:** se CORS manca, verificare se il caricamento tramite normali elementi `img`/richieste media riscalda la cache HTTP nativa e se questa sopravvive alla chiusura. È una possibilità sperimentale, non una cache applicativa controllabile: il sito non può enumerarla, verificarne i byte, imporne la persistenza o impedire l'espulsione. Per i video non si può presumere che il browser scarichi l'intero file.
4. **Nessun proxy esterno come scorciatoia:** GitHub Pages è statico e non può aggiungere header CORS alle risposte Archive.org. Non introdurre proxy, worker o servizi terzi con costi potenziali o fatturazione, in conformità a RL-29. Se nessuna via CORS gratuita, stabile e autorizzata esiste, il download globale controllato non è approvabile con l'architettura attuale.

## 3. Spazio: stime e compatibilità browser

### 3.1 Inventario lordo disponibile

L'inventario dei 172 `data.js` ha prodotto:

| Categoria | Riferimenti | Byte dichiarati | Dimensione indicativa |
|---|---:|---:|---:|
| Immagini totali, inclusi poster `local-media` | 56.399 | 7.602.882.516 | 7,08 GiB |
| Di cui riferimenti non `local-media` | 55.648 | 7.592.962.590 | 7,07 GiB |
| Poster `local-media` | 751 | 9.919.926 | 9,46 MiB |
| Video e font, non ancora separati completamente | 935 | 7.050.036.175 | 6,56 GiB |
| **Totale lordo mapping** | **57.334** | **14.652.918.691** | **13,65 GiB** |

I valori sono lordi, derivati dai mapping, non un totale netto deduplicato. Non è ancora noto quanti URL distinti e quanti contenuti binari distinti siano effettivamente necessari. Le tre eccezioni ReadingView non mappate (issue 5, 75 e 86) vanno riconciliate. `BROWSE_SOURCES` (958 riferimenti, 239.524.040 byte) è un sottoinsieme e non va sommato.

### 3.2 Quote documentate

Le quote sono per origin, non per singola cartella URL; la stima `navigator.storage.estimate()` e lo spazio realmente libero possono differire.

- **Firefox:** in modalità best-effort il limite documentato è il minore tra il 10% del disco e 10 GiB per gruppo di siti. Il totale lordo Cinefex di circa 13,65 GiB supera già il tetto nominale di 10 GiB. La modalità persistent, se concessa, ha limiti più alti e richiede un trattamento esplicito della richiesta di persistenza.
- **Chrome ed Edge:** la quota massima teorica documentata può arrivare al 60% del disco, ma non equivale a spazio libero garantito; la disponibilità effettiva dipende dal dispositivo e dalle condizioni di storage. La modalità Incognito non è adatta a questo progetto.
- **Safari/WebKit:** per le app browser la quota per origin può arrivare a circa il 60% del disco sui sistemi documentati; le politiche di espulsione, i limiti effettivi e il comportamento su iOS vanno testati. I frame cross-origin possono avere quote separate; gli iframe Cinefex sono invece ospitati sullo stesso origin GitHub Pages.

Di conseguenza, l'archivio completo non sarà disponibile su tutti i dispositivi. Il software deve calcolare il fabbisogno netto del manifest, aggiungere un margine configurabile per app e database, confrontarlo con quota e spazio stimati e fermarsi prima di mettere a rischio i dati esistenti.

## 4. Architettura proposta, solo dopo il superamento del gate CORS

### 4.1 Manifest globale

Generare un manifest statico versionato a partire dai dati già presenti nel repository, non dalla navigazione dell'utente. Per ogni risorsa registrare:
- URL originale esatto, senza riscrittura;
- categoria (immagine, video, font, poster locale, altra risorsa);
- issue e riferimenti d'uso;
- byte attesi, CRC32 e, se disponibile da fonte autorizzata, SHA-256;
- priorità e tipo di caricamento;
- stato tecnico (candidata, verificata, non disponibile, esclusa).

Deduplicare prima per URL esatto. Le coppie `(size, CRC32)` sono soltanto candidate alla deduplicazione, non prove crittografiche. Deduplicare contenuti diversi solo dopo confronto SHA-256 dei byte leggibili. Le risorse `local-media` già incluse nei dati non devono essere richieste ad Archive.org.

### 4.2 Download manager nella pagina

Il download manager deve essere orchestrato da un processo della pagina o da un Dedicated Worker, non da un Service Worker che tenta di restare vivo a lungo:
- all'apertura, dopo il rendering essenziale, leggere manifest, quota e stato precedente;
- avviare automaticamente la coda globale se lo storage è sufficiente e il browser è supportato;
- limitare inizialmente la concorrenza a 2 richieste, con incremento solo dopo test di stabilità;
- salvare checkpoint dopo ogni file e ogni blocco completato;
- usare backoff esponenziale e rispettare `Retry-After` per 429/5xx;
- sospendere in caso di offline, quota insufficiente, risparmio dati o richiesta dell'utente;
- usare Web Locks o un lease IndexedDB per evitare due downloader contemporanei in schede multiple;
- notificare il progresso alle altre schede via BroadcastChannel;
- riprendere automaticamente alla visita successiva, senza riscaricare file già verificati.

Il download deve dare priorità al caricamento della pagina corrente, poi ai media essenziali del Reader, poi a tutto il resto. Il processo di bulk non deve occupare la banda in modo da rendere inutilizzabile il sito.

### 4.3 Storage immagini

Se le risposte sono CORS-readable:
- usare Cache API per coppie URL/Response, con namespace e versione dedicati;
- verificare status, MIME type, dimensione e checksum prima di segnare una risorsa come completa;
- non considerare una cache entry valida solo perché esiste;
- gestire aggiornamenti del manifest e invalidazione per versione;
- non duplicare i Blob anche in IndexedDB: lì conservare soltanto metadati e stato.

Se l'endpoint è CORS-readable ma la risposta è troppo grande per la gestione in memoria, valutare OPFS per scrittura a stream e lettura progressiva. La scelta Cache API/OPFS sarà fatta con un test rappresentativo, non in astratto.

### 4.4 Video e Range

I video non possono essere trattati come immagini:
- verificare CORS, `Content-Length`, `Accept-Ranges`, risposte 200/206, `Content-Range`, seek e richieste multiple;
- per un video completo, preferire una scrittura streaming su OPFS, senza accumulare l'intero file in RAM;
- il Service Worker deve rispondere alle richieste Range con 206, `Content-Range`, `Content-Length`, `Accept-Ranges: bytes` e MIME type corretti, leggendo solo l'intervallo richiesto dal file locale;
- gestire HEAD, richieste senza Range, Range non valido (416) e richieste multiple secondo il comportamento realmente usato dal player;
- non servire mai una risposta completa 200 come se fosse una 206;
- se CORS, Range o storage non sono compatibili, il video resta network-only su Archive.org e non viene contato come scaricato offline.

La Cache API da sola non risolve il problema Range: una risposta 206 è una rappresentazione parziale e il player può richiedere intervalli differenti. Il modello di file completo in OPFS è una proposta da validare sui browser target.

### 4.5 Service Worker

Il Service Worker, limitato a `/cinefex-reader-ita/`, ha un compito circoscritto:
- intercettare solo GET di media presenti nel manifest e appartenenti agli host autorizzati;
- servire la copia locale quando esiste ed è verificata;
- in caso di cache miss, errore, file incompleto o versione incompatibile, passare alla URL originale Archive.org;
- per i video, applicare la gestione Range soltanto ai file completi e validati;
- non intercettare navigazioni, API, script arbitrari, richieste con credenziali o altri domini;
- non riscrivere i mapping esistenti in `data.js`, `reading.js`, `BROWSE_SOURCES` o HTML.

## 5. Integrazione con l'architettura Cinefex esistente

L'integrazione deve riutilizzare i punti di accesso attuali, senza creare un secondo sistema parallelo:

- `assets/js/local-source.js`: oggi espone `CinefexSources.resolve()`, gestisce cartelle/ZIP scelti dall'utente, verifica CRC32 e mantiene una piccola LRU in memoria. Il nuovo resolver deve rispettare questa precedenza e aggiungere la cache persistente soltanto come sorgente remota locale.
- `assets/js/remote-media.js`: le pagine iframe inviano al parent gli URL delle immagini e dei font tramite `postMessage`. Il parent deve risolvere anche dalla nuova cache senza duplicare i download.
- `assets/js/font-source.js`: i font devono entrare nel manifest e nella coda con MIME type corretto.
- `assets/js/reader.js`: il percorso video è fuori ambito e non deve essere modificato; download, resolver, player, seek e fallback restano invariati.
- `issues/<n>/data.js`, `reading.js`, `BROWSE_SOURCES` e HTML restano invariati: il sistema si colloca sotto gli attuali resolver.
- La home e i file statici essenziali devono poter avviarsi anche se la cache media non è pronta.

## 6. Piano dettagliato per fasi e gate

### Fase 0 — Congelamento e baseline
- [x] Confermato che la nuova direzione è download globale preventivo, non cache on-demand.
- [x] Letti i punti d'integrazione attuali: `CinefexSources`, bridge iframe, font e player video.
- [ ] Registrare baseline del Reader con cache browser pulita: tempi di avvio, caricamento pagina, richieste e byte per issue 1.
- [ ] Definire browser target primario e secondari per il pilota; annotare versioni e sistema operativo.

### Fase 1 — Inventario e manifest attendibile
- [ ] Deduplicare globalmente i 57.334 mapping per URL esatto e classificare ogni risorsa in immagine, video, font, poster locale e altro.
- [ ] Calcolare numero di URL unici, dimensione lorda per categoria e massimo file singolo; riconciliare mapping e riferimenti ReadingView.
- [ ] Risolvere le tre eccezioni ReadingView negli issue 5, 75 e 86 senza modificare fonti o URL non verificati.
- [ ] Usare i metadati ufficiali IA dove applicabili per verificare file ZIP contenitore, dimensioni e checksum; non confondere checksum dello ZIP con quelli dei singoli membri.
- [ ] Produrre un manifest candidato e una reportistica sintetica; nessun asset viene ancora scaricato in massa.

### Fase 2 — Prova CORS e storage, gate bloccante
- [ ] Selezionare almeno 12 URL rappresentativi: JPEG e PNG piccoli/grandi, più item/anni, font, un video piccolo e il video più grande.
- [ ] In Chrome, Firefox e Safari testare `fetch(mode:"cors")`, `fetch(mode:"no-cors")`, `<img>`, redirect e URL finale; rilevare response type e tutti gli header rilevanti.
- [ ] Verificare un eventuale endpoint pubblico CORS dell'Internet Archive con prova byte-per-byte rispetto agli originali e stabilità del percorso.
- [ ] Misurare l'effetto quota delle risposte opaque in Cache API; non usare il solo valore dichiarato da `Content-Length`.
- [ ] Misurare `navigator.storage.estimate()`, richiesta `persist()`, risposta del browser, quota effettiva e comportamento a quota piena.
- [ ] Valutare il riscaldamento della cache HTTP nativa con elementi immagine e verificare, dopo chiusura/riapertura, se il browser riutilizza realmente gli asset; trattarlo come best-effort.
- [ ] **Gate:** proseguire con la cache applicativa soltanto se esiste un percorso CORS-readable, stabile, senza proxy fatturabile e con storage sostenibile. Se non esiste, fermare l'implementazione della cache globale controllata e documentare il limite; non aggirarlo con risposte opaque.

### Fase 3 — Prototipo downloader isolato
- [ ] Creare un prototipo separato, non attivo nel percorso di produzione e con feature flag disabilitato.
- [ ] Implementare manifest minimo, IndexedDB per stato e coda, Dedicated Worker, concorrenza limitata, retry/backoff, pause e ripresa.
- [ ] Implementare controllo quota con margine libero, gestione `QuotaExceededError` e richiesta persistente esplicita.
- [ ] Aggiungere pannello diagnostico: file completati/totali, byte verificati/totali, velocità, tempo stimato, errori, spazio stimato, stato della persistenza.
- [ ] Simulare chiusura scheda, crash, offline, 429/5xx e riapertura: nessun file incompleto deve risultare completato.

### Fase 4 — Pilota globale immagini issue 1
- [ ] Usare le 154 immagini dell'issue 1 (circa 34,47 MB dichiarati) come primo gruppo, ma scaricarle tutte all'avvio del pilota, non in base alla visita.
- [ ] Salvare e verificare ogni file con byte length e CRC32 del mapping; usare SHA-256 per verifiche indipendenti dove possibile.
- [ ] Ricaricare il sito e verificare che tutte le immagini siano servite localmente, incluse pagine mai aperte durante il download.
- [ ] Verificare zoom, ReadingView, browse, gallerie, home, iframe e modalità IT/EN.
- [ ] Misurare cache fredda/calda, tempo di apertura, richieste Archive.org residue, byte trasferiti e impatto del downloader sulla navigazione.
- [ ] Ripetere il test dopo chiusura completa del browser e riapertura; provare cache eliminata e fallback.

### Fase 5 — Pilota video esclusi e font
- [ ] Separare il censimento dei video dal totale aggregato video esclusi; font inclusi.
- [ ] Selezionare un video piccolo e uno grande, scaricarli integralmente in OPFS con scrittura streaming.
- [ ] Verificare riproduzione, seek all'inizio/metà/fine, pause/ripresa, ricarica e riapertura offline.
- [ ] Verificare risposte 200, 206 e 416 e gli header Range richiesti dal player reale.
- [ ] Verificare i font con caricamento `FontFace`, MIME type e cache locale.
- [ ] Non includere nel download globale i video che non superano tutti i test; restano su Archive.org.

### Fase 6 — Download globale automatico
- [ ] Solo dopo il superamento dei gate, registrare il Service Worker e attendere che controlli tutte le pagine necessarie.
- [ ] Al primo avvio, mostrare l'avviso «Cinefex sta preparando la libreria offline», con dimensione netta stimata, traffico previsto e controlli pausa/stop; iniziare automaticamente dopo il caricamento essenziale.
- [ ] Dare priorità alla home e alla pagina corrente, poi scaricare in ordine deterministico tutti i restanti media del catalogo, indipendentemente dalle visite.
- [ ] Saltare risorse già presenti e validate; non ripetere download per URL duplicati.
- [ ] Salvare checkpoint frequenti; se la scheda viene chiusa, lasciare intatti i file completati e riprendere i mancanti alla visita successiva.
- [ ] Se quota o persistenza non sono sufficienti, fermarsi in modo sicuro e mostrare chiaramente che l'archivio è parziale.
- [ ] Non dichiarare «libreria completa» finché ogni risorsa inclusa nel manifest non è stata verificata.

### Fase 7 — Compatibilità, prestazioni e rollout
- [ ] Testare almeno Chrome/Edge desktop, Firefox desktop, Safari macOS e Safari iOS; distinguere funzioni disponibili e limitazioni.
- [ ] Testare rete lenta, connessione mobile, modalità risparmio dati, batteria bassa, scheda in background, computer sospeso e più schede aperte.
- [ ] Testare spazio insufficiente, quota esaurita, storage persistente negato, navigazione privata e cancellazione dati del sito.
- [ ] Estendere progressivamente il manifest al resto del catalogo solo dopo pilota issue 1 positivo; controllare i risultati per gruppi di fascicoli.
- [ ] Confrontare tempi e byte con la baseline; non accettare regressioni significative sul caricamento iniziale.
- [ ] Mantenere Archive.org come fallback per ogni risorsa mancante, scaduta, corrotta o non compatibile.

## 7. Sicurezza, privacy e controllo utente

- La prima visita avvia automaticamente il download solo dopo avere mostrato una comunicazione chiara sulla quantità di dati, sullo spazio necessario e sul fatto che il processo può durare a lungo.
- Rendere sempre visibili pausa, ripresa e arresto; non riprendere dopo che l'utente ha scelto «non scaricare».
- Rispettare `navigator.connection.saveData` e condizioni di rete note quando l'API è disponibile; in assenza di supporto usare impostazioni conservative.
- Richiedere `navigator.storage.persist()` solo dopo aver spiegato il motivo. Se negata, procedere soltanto entro il budget best-effort e non promettere persistenza.
- Limitare il downloader a GET pubblici, senza credenziali, cookie o header di autenticazione.
- Accettare soltanto URL e host presenti nel manifest generato dal repository; niente URL arbitrari ricevuti da messaggi non verificati.
- Validare status, MIME, dimensione e checksum quando leggibili; mai memorizzare una pagina HTML di errore come immagine o video.
- Non usare risposte opaque per il download massivo finché la loro contabilizzazione quota non è misurata e approvata.
- Non alterare gli originali, non ricomprimere e non convertire in WebP/AVIF.

## 8. Rollback progettato prima dell'attivazione

Il rollback deve considerare che un Service Worker già installato può continuare a controllare le pagine anche dopo il rollback del codice su GitHub.

1. Ogni funzione nuova resta dietro un flag centrale, disattivabile senza modificare i dati dei fascicoli.
2. Il file Service Worker mantiene un percorso di disattivazione compatibile alla stessa URL: la versione di rollback deve installarsi e passare tutte le richieste direttamente alla rete, senza usare la cache.
3. Il codice applicativo di rollback deve chiedere la disregistrazione del worker e verificare che il Reader torni al percorso legacy. Non basta eliminare il riferimento alla registrazione.
4. Le cache Cinefex restano isolate per namespace/versione. Il rollback non cancella automaticamente i dati; la pulizia è un'azione separata e limitata alle sole cache Cinefex.
5. Il manifest legacy e gli URL Archive.org restano invariati; nessuna modifica massiva ai 172 fascicoli è necessaria.
6. Preparare e testare un commit di disattivazione prima di attivare il downloader globale.
7. Ogni rollout procede per commit atomici, senza force push; la promozione si fa soltanto dopo i test e il confronto con baseline.

## 9. Criteri di completamento

- [ ] Il percorso CORS usato è reale, ripetibile, stabile e restituisce byte identici agli originali.
- [ ] Il manifest globale è deduplicato per URL e riconciliato con i 172 fascicoli.
- [ ] Il downloader avvia automaticamente il catalogo completo al primo avvio, senza attendere visite alle pagine.
- [ ] I file completati restano disponibili dopo chiusura e riapertura nei browser supportati e con storage persistente concesso.
- [ ] Il processo riprende solo i file mancanti e non duplica richieste.
- [ ] Tutte le immagini sono verificate per dimensione/checksum e tutte le pagine mai visitate si aprono dalla cache.
- [ ] I video sono riproducibili dalla cache con seek corretto e risposte Range valide; i non compatibili restano su Archive.org.
- [ ] Il browser ha spazio sufficiente con margine; se non lo ha, lo stato è parziale e non viene dichiarato completo.
- [ ] La navigazione resta reattiva durante il download e il caricamento a cache calda migliora in modo misurabile.
- [ ] Il rollback è stato provato su una registrazione Service Worker già installata e ripristina il percorso Archive.org.

## 10. Fonti tecniche

**Fonti primarie e documentazione browser**
- [MDN — Storage quotas and eviction criteria](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)
- [MDN — Cache API](https://developer.mozilla.org/en-US/docs/Web/API/Cache)
- [MDN — Cache.put](https://developer.mozilla.org/en-US/docs/Web/API/Cache/put)
- [MDN — Service Workers](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers)
- [MDN — Background Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Background_Fetch_API)
- [Chrome for Developers — Periodic Background Sync](https://developer.chrome.com/docs/capabilities/periodic-background-sync)
- [MDN — HTTP Range requests](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Range_requests)
- [MDN — CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
- [Internet Archive — Item Metadata API](https://archive.org/developers/md-read.html)

**Evidenze tecniche secondarie da verificare con test**
- [Google Chrome Workbox — Opaque responses e quota storage](https://developer.chrome.com/docs/workbox/caching-resources-during-runtime)
- [Mappa route del progetto Internet Archive dweb-mirror](https://github.com/internetarchive/dweb-mirror/blob/master/URL_MAPPING.md)
- [Analisi indipendente degli endpoint e CORS Archive.org](https://github.com/fuzheado/Internet-Archive-AI-Skills/blob/main/.claude/skills/internet-archive-api/SKILL.md)

Le fonti secondarie non sostituiscono un test live sugli URL Cinefex. Nessuna chiamata ai media è stata eseguita in questa fase di ricerca.


## Esclusione esplicita dei video

Su decisione dell'utente del 22 dicembre 2026, RD-13 riguarda esclusivamente il download globale preventivo di immagini e font. I video sono esclusi dal manifest, dalla coda, dal budget di storage, dal Service Worker e dai test del nuovo downloader. Il codice e il comportamento video esistenti, compresi download, resolver, player, seek e fallback Archive.org, devono rimanere invariati. Non modificare `reader.js` o altri componenti del percorso video per integrare RD-13. Il dato aggregato precedente di 935 risorse non immagine comprende video e font e non può essere usato come stima del fabbisogno font finché le due categorie non sono separate.
