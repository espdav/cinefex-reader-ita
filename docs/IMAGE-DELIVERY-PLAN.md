# RD-13 — Download preventivo globale e cache locale di immagini e font

**Stato:** Fase 1 (inventario e manifest) completata; Fase 2 (storage, dispositivi e prestazioni) in corso. Implementazione del downloader non avviata.  
**Obiettivo richiesto:** dalla prima visita al sito avviare automaticamente il download in blocco di tutte le immagini e i font dell'intero catalogo, senza attendere la visita dei singoli fascicoli. La coda procede finché la scheda resta aperta; alla chiusura i file completati devono rimanere nello storage locale del browser. Alla riapertura, il sistema salta i file già presenti e riprende quelli mancanti. Internet Archive resta l'unica fonte remota e il fallback. Nessun provider esterno, proxy a pagamento o modifica agli originali.

## 1. Verdetto della ricerca

**La coda globale mentre la scheda è aperta è realizzabile. La conservazione locale dopo la chiusura è possibile ma non garantibile su tutti i browser. Il gate CORS preliminare è stato superato sui 12 URL campionati in Chrome 159 desktop: tutte le risposte sono state leggibili, con byte e CRC32 conformi; il risultato non è generalizzabile all'intero catalogo o ad altri browser/dispositivi. La fattibilità complessiva resta aperta per inventario, quote/storage, persistenza effettiva, prestazioni e compatibilità Android.**

Non implementare né avviare il download globale prima di completare questi gate. L'analisi iniziale dell'inventario è read-only e non scarica asset da Archive.org.

### 1.1 Cosa è possibile

- Un task avviato dalla pagina può gestire una coda di download, limitare le richieste simultanee, aggiornare la UI e salvare checkpoint in IndexedDB.
- Cache API e IndexedDB conservano dati su disco, normalmente oltre la chiusura della scheda e del browser, finché il browser non li elimina.
- Un Service Worker può intercettare richieste delle pagine sotto il proprio scope e restituire risorse locali; il suo processo non resta però attivo indefinitamente.
- Alla successiva apertura il sito può ricostruire la coda dal manifest, controllare le risorse già presenti e riprendere i download incompleti.
- Il download può essere avviato automaticamente alla prima visita, dopo il caricamento prioritario dell'interfaccia, con avviso visibile di spazio e traffico e controlli pausa/ripresa/arresto.

### 1.3 Cache attuale e comportamento atteso per chi legge

**Situazione attuale verificata nel codice:**

- La home ricostruisce le card e i relativi elementi `img` quando cambia il filtro o viene rieseguito il rendering. `assets/js/browse-view.js` applica `loading="lazy"` e `decoding="async"`, e usa un `IntersectionObserver` con margine di 600 px per avviare il caricamento vicino alla viewport. La chiamata passa a `CinefexSources.image()`.
- `assets/js/local-source.js` cerca prima un file in una cartella locale che l'utente abbia collegato volontariamente; se non trova una risorsa, assegna direttamente l'URL Archive.org a `img.src`. Non è una cache globale automatica del sito.
- Non è presente un Service Worker RD-13 né una cache applicativa persistente condivisa per le immagini e i font. In assenza di una cartella locale collegata, il riuso dipende dalla normale cache HTTP del browser e dagli header restituiti dal server. Nella diagnostica iniziale 12 URL hanno esposto `Cache-Control: public, max-age=10800` (tre ore): è un risultato dei campioni, non una garanzia per ogni URL o nodo. Scaduta la freschezza, dopo un'espulsione o in altre condizioni il browser può rivalidare o riscaricare la risorsa. Ricreare un elemento `img` non forza da solo un download di rete, perché il browser può riutilizzare la cache HTTP; tuttavia oggi il progetto non controlla né garantisce tale riuso.
- Il Reader mantiene inoltre una cache temporanea di pagine iframe, distinta dalla cache delle immagini: massimo sette pagine e budget stimato di 96 MiB, con prefetch di una pagina avanti su rete 3G o fino a tre negli altri casi, dopo 600 ms. Il prefetch delle pagine in background ha un timeout di 45 secondi e, in caso di errore, un periodo di raffreddamento di 30 secondi. Il Reader può mantenere visibile la pagina precedente per 1.500 ms e attende la decodifica delle immagini fino a 800 ms prima di completare lo scambio.
- Nel bridge `remote-media.js` c'è un timeout di 30 secondi per attendere la risoluzione di una cartella locale condivisa; scaduto, le immagini passano agli URL remoti. `font-source.js` ha un'attesa massima di 15 secondi per la risoluzione locale dei font. Questi timeout non sono un limite di durata del download HTTP delle immagini. Per le immagini remote non è definito nel progetto un timeout personalizzato: intervengono il browser, la rete e il server.

**Esperienza attesa con RD-13, dopo aver superato i gate e completato il download:**

- Le 172 copertine della home sono già tutte incluse nel manifest candidato (172/172). La stessa cache condivisa servirà le copertine, le immagini delle pagine, le gallerie e i font previsti dal manifest.
- Se una risorsa è stata scaricata integralmente, verificata e registrata come completa, il Service Worker dovrà servirla dallo storage locale. La visita successiva non dovrà attendere un nuovo trasferimento da Archive.org; il caricamento di una pagina mai visitata sarà quindi immediato rispetto alla rete per tutte le immagini già presenti.
- Quando tutte le immagini della pagina sono già in cache, non ci sarà il caricamento progressivo dovuto all'arrivo dei vari file dalla rete Archive.org. Il browser dovrà comunque leggere i file locali, decodificare le immagini e comporre il layout: su dispositivi lenti può restare un breve tempo di rendering o comparire un indicatore per le risorse ancora in decodifica. Non promettere un tempo zero o l'assenza assoluta di ogni indicatore.
- Se il download globale non è ancora arrivato a una risorsa, è incompleto, la verifica fallisce o lo storage è stato espulso, il Reader userà il fallback Archive.org e l'immagine avrà ancora i normali tempi di rete. Il sistema non deve mostrare come completa una risorsa solo parzialmente scaricata.
- La cache non deve ritardare il Reader per continuare il bulk: priorità alla pagina visibile e al fascicolo visitato, con una sola richiesta condivisa per URL e promozione della priorità senza duplicare il trasferimento globale.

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

**Gate preliminare eseguito:** 12 URL reali sono stati provati in Chrome 159 desktop; tutti hanno restituito `response.type: cors`, HTTP 200 e byte leggibili. La diagnostica ha verificato byte e CRC32, decodifica delle immagini e caricamento dei font. I redirect finali verso `view_archive.php` non hanno impedito il fetch CORS. Questo risultato supera soltanto il campione iniziale: prima di implementare servono inventario e prove mirate sui diversi item/nodi che emergeranno, oltre alla matrice browser/dispositivi. Non usare risposte opaque per il bulk.

### 2.3 Possibili percorsi da verificare

1. **URL Archive.org attuali:** verificare se i redirect reali e i data node consentono CORS per le risorse del progetto. Non darlo per scontato.
2. **Endpoint pubblico alternativo dell'Internet Archive:** verificare se esiste un percorso CORS ufficiale e stabile che restituisca esattamente gli stessi byte originali per i file ZIP-member usati da Cinefex. La route `/cors/` e IIIF sono soltanto piste di ricerca, non soluzioni approvate; IIIF può restituire derivati e non è automaticamente equivalente ai file originali.
3. **Cache HTTP nativa del browser:** se CORS manca, verificare se il caricamento tramite normali elementi `img`/richieste media riscalda la cache HTTP nativa e se questa sopravvive alla chiusura. È una possibilità sperimentale, non una cache applicativa controllabile: il sito non può enumerarla, verificarne i byte, imporne la persistenza o impedire l'espulsione. Per i video non si può presumere che il browser scarichi l'intero file.
4. **Nessun proxy esterno come scorciatoia:** GitHub Pages è statico e non può aggiungere header CORS alle risposte Archive.org. Non introdurre proxy, worker o servizi terzi con costi potenziali o fatturazione, in conformità a RL-29. Se nessuna via CORS gratuita, stabile e autorizzata esiste, il download globale controllato non è approvabile con l'architettura attuale.

## 3. Compatibilità hardware: Android e dispositivi datati

La fattibilità non può essere valutata soltanto su un desktop moderno. L'app è destinata anche a essere installata come PWA da Chrome su telefoni e tablet Android che possono avere circa dieci anni, RAM ridotta, CPU lente, memoria interna limitata, batterie usurate e versioni Chrome non aggiornate. Le capacità dichiarate dal browser non equivalgono alle prestazioni reali di questi dispositivi.

### 3.1 Matrice di prova obbligatoria

**Dispositivi Android reali già disponibili:** Lenovo TB-8705F, tablet dell'utente con la PWA Cinefex Reader già installata, e Google Pixel 10a dell'utente, da usare come dispositivo Android recente nella matrice RL-30. Il Lenovo è il riferimento reale per la fascia datata e può essere testato senza reinstallare la PWA; il Pixel 10a è il riferimento recente. Sul Pixel verificare prima lo stato/installazione della PWA, senza presumere che sia già installata. Per entrambi registrare versione Android, Chrome, RAM totale/disponibile se esposta, spazio libero, quota storage e API supportate; non dedurre queste specifiche dal solo codice modello. Il caricamento ordinario del Reader può essere verificato sui dispositivi; i test del downloader RD-13 si eseguiranno soltanto dopo il superamento dei gate preliminari e con un prototipo isolato.

Prima di approvare un prototipo, provare almeno un telefono o tablet Android reale della fascia più datata che si intende supportare e un dispositivo recente. Per ciascuno registrare modello, versione Android, versione Chrome, RAM totale/disponibile se esposta, spazio libero, modalità installata/non installata e API supportate. Verificare installazione e avvio PWA, navigazione completa, Reader, immagini e font, Service Worker, storage, modalità offline, chiusura/riapertura e ripresa. Ripetere con memoria e spazio ridotti, rete lenta/intermittente, risparmio energetico e passaggio tra foreground/background. Emulatore e desktop non sostituiscono il test hardware.

Non fissare oggi una soglia di RAM o una versione Android minima senza misurazioni sui dispositivi target. Il risultato deve distinguere: supporto completo; Reader supportato ma download globale disattivato; dispositivo/browser non supportato, con motivazione verificabile.

### 3.2 Budget di memoria e reattività

Il catalogo è molto più grande della RAM dei dispositivi economici. Il downloader non deve mai costruire un archivio ZIP completo o caricare il catalogo binario in memoria. Evitare `arrayBuffer()`/Blob cumulativi e bitmap decodificate mantenute in RAM per l'intero bulk. Usare trasferimenti sequenziali o con concorrenza adattiva molto bassa, scrittura progressiva quando supportata, buffering limitato, back-pressure, checkpoint e pause. Se una API non permette un flusso sicuro su un browser datato, disabilitare il downloader su quel browser senza compromettere il Reader.

La UI e la lettura hanno sempre priorità: iniziare il lavoro non prima che l'interfaccia essenziale sia pronta, cedere tempo al main thread, evitare elaborazioni CPU-intensive durante lo scroll e decodificare le immagini solo quando necessarie. Rilasciare riferimenti a Blob, bitmap e oggetti non più usati. Misurare responsiveness, memoria, crash/reload, temperatura e batteria ove possibile; un download che completa ma rende il Reader inutilizzabile è un fallimento.

### 3.3 Progressive enhancement e fallback

Nessuna API opzionale (StorageManager, persist, Background Fetch, Web Locks, BroadcastChannel, OPFS o specifiche Cache API) può diventare requisito per aprire o usare il Reader. Ogni funzione va rilevata a runtime; dove manca, usare una strategia compatibile oppure disattivare solo il downloader. Service Worker e manifest PWA devono essere verificati sulle versioni Chrome realmente presenti nei dispositivi target. La chiusura del tab, il riavvio e l'eviction non devono corrompere le risorse completate o bloccare il fallback Archive.org.

### 4. Spazio: stime e compatibilità browser

### 4.1 Inventario lordo disponibile

L'inventario dei 172 `data.js` ha prodotto:

| Categoria | Riferimenti nei mapping | URL distinti | Byte dichiarati | Dimensione indicativa |
|---|---:|---:|---:|---:|
| Immagini totali, inclusi poster `local-media` e 3 riferimenti ReadingView aggiuntivi | 56.402 | 56.402 | 7.603.192.483 | 7,08 GiB |
| Immagini remote | 55.651 | **55.651** | 7.593.272.557 | 7,0718 GiB |
| Poster `local-media` | 751 | 751 | 9.919.926 | 9,46 MiB |
| Font OTF | 184 (4 per issue 127–172) | **4** | 146.400 unici; 6.734.400 sommati sui riferimenti ripetuti | 139,1 KiB unici |
| Video (esclusi da RD-13) | 751 | 751 | 7.043.301.775 | 6,56 GiB |
| **Totale lordo mapping e 3 riferimenti ReadingView** | **57.337** | **57.157** | **14.653.228.658** | **13,65 GiB** |

La scansione read-only dei 172 `data.js` separa 751 riferimenti video e 184 riferimenti font. I 184 riferimenti font ricorrono negli issue 127–172 ma puntano a quattro URL OTF, per 146.400 byte unici: `GillSans.otf` (31.480), `GillSans-Italic.otf` (31.392), `Benguiat-Book.otf` (39.436) e `Benguiat-BookItalic.otf` (44.092). Le immagini remote in `localAssets` sono 55.648 URL distinti per 7.592.962.590 byte; non sono emersi duplicati esatti per URL. La riconciliazione ReadingView aggiunge tre URL negli issue 5, 75 e 86, assenti da `localAssets` e dai file del tree Git, ma con size/CRC dichiarati nei rispettivi `reading.js`: issue 5, 31.957 byte, CRC32 2882049577; issue 75, 170.643 byte, CRC32 4119397475; issue 86, 107.367 byte, CRC32 462684294. Questi tre URL portano il totale a 55.651 immagini remote per 7.593.272.557 byte. Con i quattro font unici, il fabbisogno RD-13 è 7.593.418.957 byte (circa 7,0719 GiB), prima di deduplicazione per contenuto. Il file immagine più grande dichiarato è 9.295.847 byte nell'issue 159; la media sui 55.648 URL `localAssets` è circa 136,4 KB. La distribuzione dimensionale dei 55.648 URL è: <10 KB 12.237 (38.832.685 byte); 10–50 KB 4.930 (134.048.159 byte); 50–100 KB 9.926 (848.798.858 byte); 100–250 KB 19.520 (3.253.983.697 byte); 250–500 KB 8.339 (2.789.172.870 byte); 500 KB–1 MB 624 (390.260.020 byte); 1–2 MB 53 (77.289.903 byte); 2–5 MB 17 (46.242.913 byte); 5–10 MB 2 (14.333.485 byte); oltre 10 MB 0. Le tre immagini ReadingView aggiuntive sono rispettivamente nella fascia 10–50 KB (issue 5) e 100–250 KB (issue 75 e 86). Il confronto globale size/CRC sulle 55.651 immagini remote ha individuato 106 gruppi ripetuti (402 URL coinvolti, 296 occorrenze oltre la prima): 83 gruppi sono interni a un blocco da 20 fascicoli (229 URL, 146 occorrenze oltre la prima) e 23 attraversano i confini (173 URL, 150 occorrenze oltre la prima). Il report completo è `data/rd13/manifest-candidate/size-crc-global-report.json`. Le coppie size/CRC sono candidati, non prova dell'identità dei byte. Nessun asset è stato scaricato o confrontato byte-per-byte. `BROWSE_SOURCES` (958 riferimenti, 239.524.040 byte) è un sottoinsieme e non va sommato. Il manifest candidato è composto da sei shard per issue, uno shard con le tre immagini ReadingView aggiuntive e quattro font OTF unici; il totale è 55.655 URL e 7.593.418.957 byte. Il confronto esatto con `assets/data/catalog.js` conferma che tutte le 172 copertine home sono presenti. I riferimenti Archive.org si raggruppano in 43 identificativi item, 160 file ZIP contenitori e 2.025 file diretti. La pagina isolata `diagnostics/rd13/archive-metadata.html` è stata predisposta per verificare questi metadati senza scaricare i media; l'audit non è ancora stato eseguito.

### 3.2 Quote documentate

Le quote sono per origin, non per singola cartella URL; la stima `navigator.storage.estimate()` e lo spazio realmente libero possono differire.

- **Firefox:** in modalità best-effort il limite documentato è il minore tra il 10% del disco e 10 GiB per gruppo di siti. Il totale lordo di tutte le risorse Cinefex, video inclusi, è circa 13,65 GiB; il sottoinsieme RD-13 immagini+font è circa 7,0719 GiB, prima di deduplicazione. La modalità persistent, se concessa, ha limiti più alti e richiede un trattamento esplicito della richiesta di persistenza.
- **Chrome ed Edge:** la quota massima teorica documentata può arrivare al 60% del disco, ma non equivale a spazio libero garantito; la disponibilità effettiva dipende dal dispositivo e dalle condizioni di storage. La modalità Incognito non è adatta a questo progetto.
- **Safari/WebKit:** per le app browser la quota per origin può arrivare a circa il 60% del disco sui sistemi documentati; le politiche di espulsione, i limiti effettivi e il comportamento su iOS vanno testati. I frame cross-origin possono avere quote separate; gli iframe Cinefex sono invece ospitati sullo stesso origin GitHub Pages.

Di conseguenza, l'archivio completo non sarà disponibile su tutti i dispositivi. Il software deve calcolare il fabbisogno netto del manifest, aggiungere un margine configurabile per app e database, confrontarlo con quota e spazio stimati e fermarsi prima di mettere a rischio i dati esistenti.

## 4. Architettura proposta, solo dopo il superamento del gate CORS

### 4.1 Manifest globale

Generare un manifest statico versionato a partire dai dati già presenti nel repository, non dalla navigazione dell'utente. Per ogni risorsa registrare:
- URL originale esatto, senza riscrittura;
- categoria (immagine, font, poster locale); escludere video e ogni altra risorsa non prevista;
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

Il download deve dare priorità al caricamento della pagina corrente, poi alle immagini e ai font essenziali del Reader, poi a tutto il resto. Il processo di bulk non deve occupare la banda in modo da rendere inutilizzabile il sito.

### 4.3 Storage immagini

Se le risposte sono CORS-readable:
- usare Cache API per coppie URL/Response, con namespace e versione dedicati;
- verificare status, MIME type, dimensione e checksum prima di segnare una risorsa come completa;
- non considerare una cache entry valida solo perché esiste;
- gestire aggiornamenti del manifest e invalidazione per versione;
- non duplicare i Blob anche in IndexedDB: lì conservare soltanto metadati e stato.

Se l'endpoint è CORS-readable ma la risposta è troppo grande per la gestione in memoria, valutare OPFS per scrittura a stream e lettura progressiva. La scelta Cache API/OPFS sarà fatta con un test rappresentativo, non in astratto.

### 4.4 Esclusione dei video

I video non fanno parte di RD-13. Il nuovo manifest e il download manager devono includere soltanto immagini e font. Il nuovo Service Worker non deve intercettare richieste video né leggere/scrivere risorse video nella cache RD-13. Il codice attuale del player e del percorso video, incluso `reader.js`, download, resolver, seek, richieste Range e fallback Archive.org, deve restare invariato. Non eseguire test di download o riproduzione video come parte del pilota RD-13: è sufficiente una verifica di non regressione che confermi che il percorso legacy non è stato toccato.

### 4.5 Service Worker

Il Service Worker, limitato a `/cinefex-reader-ita/`, ha un compito circoscritto:
- intercettare solo GET di immagini e font presenti nel manifest e appartenenti agli host autorizzati;
- servire la copia locale quando esiste ed è verificata;
- in caso di cache miss, errore, file incompleto o versione incompatibile, passare alla URL originale Archive.org;
- non intercettare in alcun caso le richieste video;
- non intercettare navigazioni, API, script arbitrari, richieste con credenziali o altri domini;
- non riscrivere i mapping esistenti in `data.js`, `reading.js`, `BROWSE_SOURCES` o HTML.

## 4.6 Due code coordinate: globale e priorità per fascicolo

Il download globale e il prefetch del fascicolo visitato non sono due downloader indipendenti: devono essere due produttori di priorità collegati a un solo scheduler, un solo registro di stato e uno storage condiviso.

- **Coda globale:** contiene tutte le immagini e i font del manifest, ordinati deterministicamente. Parte dopo l'avvio essenziale del sito e procede a bassa priorità mentre la scheda è attiva.
- **Coda del fascicolo visitato:** alla navigazione di un fascicolo seleziona tutte le sue immagini e i suoi font non ancora verificati e li porta in priorità alta, senza attendere la posizione che occuperebbero nella coda globale.
- **Scheduler unico:** mantiene un registro per URL canonico esatto e un lock per risorsa. Se una risorsa è già in download, la seconda coda si aggancia al lavoro esistente e ne aggiorna la priorità; non apre una seconda richiesta. Se è già verificata nello storage, entrambe le code la considerano completata.
- **Nessuna interruzione della coda globale:** la promozione delle risorse del fascicolo non azzera né ricrea la coda globale. Lo scheduler riserva capacità alla coda globale e usa slot/priorità aggiuntivi per il fascicolo entro un limite complessivo; se la concorrenza è satura, completa prima le richieste in corso e assegna i successivi slot secondo priorità, senza cancellare trasferimenti.
- **Deduplicazione:** prima per URL esatto; contenuti con URL diversi si deduplicano soltanto dopo hash crittografico dei byte leggibili. Coppie dimensione/CRC32 non costituiscono prova sufficiente.
- **Atomicità:** una risorsa diventa «disponibile» soltanto dopo scrittura completa, verifica prevista e commit dei metadati. Un file parziale non deve mai essere servito come valido.
- **Persistenza e ripresa:** IndexedDB conserva stato e priorità; dopo chiusura o crash i trasferimenti in corso tornano «da verificare/da scaricare». Alla riapertura le due code vengono ricostruite dal manifest e dallo storage, saltando le risorse complete.
- **Fairness:** lo scheduler evita starvation della coda globale: la priorità del fascicolo visitato accelera il fascicolo ma non può monopolizzare indefinitamente tutti gli slot.
- **Più schede:** Web Locks o lease IndexedDB impediscono downloader concorrenti; BroadcastChannel sincronizza stato e priorità tra schede.

La coda del fascicolo comprende tutte le risorse associate al fascicolo, non soltanto quelle immediatamente visibili nella pagina aperta. Il video resta fuori da entrambe le code e da ogni nuovo resolver/intercettazione RD-13.

## 4.7 Budget storage aggiornato: immagini e font soltanto

Il budget RD-13 non include video, poster già presenti in `local-media` come download remoto, né altre categorie non ammesse. Il calcolo deve essere effettuato sul manifest deduplicato:

`S_netto = byte delle immagini remote uniche + byte dei font unici`

Aggiungere un margine operativo misurato per database, metadati, file temporanei e aggiornamenti; non applicare una percentuale fissa come garanzia universale. Prima di iniziare o riprendere il bulk confrontare il fabbisogno residuo con `navigator.storage.estimate()`, quota disponibile e spazio prudenziale. Considerare i limiti specifici del browser e il risultato di `navigator.storage.persist()`; una quota teorica non equivale a spazio garantito. Se lo spazio è insufficiente, mantenere il prefetch on-demand del fascicolo visitato quando sostenibile, sospendendo il bulk senza perdere i checkpoint.

Il totale lordo noto delle immagini remote è 7.592.962.590 byte (circa 7,07 GiB). Questo non è il fabbisogno netto: URL duplicati e contenuti identici devono essere deduplicati. Il fabbisogno font resta da misurare separatamente: il precedente aggregato di 935 risorse/7.050.036.175 byte comprendeva anche video e non può essere usato come stima dei font. Non pubblicare un totale immagini+font finché l'inventario non è completato.

Per Firefox best-effort il limite documentato è il minore tra il 10% del disco e 10 GiB per gruppo di siti; quindi il totale lordo delle immagini remote è già vicino al limite massimo nominale. Chrome/Edge e Safari possono consentire quote teoriche superiori, ma lo spazio effettivo è dinamico e l'espulsione resta possibile. La compatibilità va dichiarata per browser e dispositivo sulla base delle misure reali, non di un unico requisito universale.

La RAM non deve contenere l'archivio: usare streaming/scrittura progressiva, concorrenza limitata e rilascio dei buffer dopo ogni risorsa. IndexedDB conserva metadati, non copie duplicate dei Blob. Cache API/OPFS saranno scelti dopo il test CORS e il pilota storage.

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
- [x] Classificare le risorse non immagine nei 172 `data.js`: 751 riferimenti video (7.043.301.775 byte) esclusi e 184 riferimenti font, corrispondenti a quattro URL OTF unici per 146.400 byte.
- [x] Analizzare in sola lettura i 172 `data.js` e deduplicare per URL esatto: 55.648 immagini remote `localAssets`, senza URL ripetuti nei mapping.
- [x] Aggiungere le tre immagini ReadingView non presenti in `localAssets` (issue 5, 75 e 86; 309.967 byte): totale 55.651 immagini remote per 7.593.272.557 byte.
- [x] Separare i 751 poster `local-media` (9.919.926 byte), esclusi dalla coda remota, e i video, esclusi integralmente da RD-13.
- [x] Riconciliare i 9.382 riferimenti immagine ReadingView: 9.379 mappati e tre eccezioni aggiunte al candidato con size/CRC dichiarati.
- [x] Calcolare la distribuzione dimensionale dei 55.648 URL `localAssets` e classificare separatamente le tre immagini ReadingView aggiuntive.
- [x] Completare il confronto globale size/CRC sulle 55.651 immagini: 106 gruppi ripetuti, 402 URL coinvolti e 296 occorrenze oltre la prima; 23 gruppi attraversano i blocchi da 20 issue (173 URL, 150 occorrenze oltre la prima). Le coppie non provano identità dei byte.
- [x] Generare il manifest candidato `data/rd13/manifest-candidate.json` e i relativi shard: 55.651 immagini, quattro font unici, 55.655 URL e 7.593.418.957 byte. I video e i poster `local-media` sono esclusi.
- [x] Verificare per confronto esatto che tutte le 172 copertine di `assets/data/catalog.js` siano incluse nel candidato (172/172).
- [x] Censire i riferimenti Archive.org: 43 identificativi item, 160 contenitori ZIP e 2.025 file diretti.
- [x] Preparare il controllo isolato dei metadati ufficiali in `diagnostics/rd13/archive-metadata.html` e `diagnostics/rd13/archive-metadata.js`; interroga soltanto l'API metadata, senza scaricare media.
- [x] Eseguire una sola volta il controllo metadata: verificare presenza, dimensione e checksum dei 160 ZIP come contenitori; per i 2.025 file diretti confrontare dimensione e CRC32 con il manifest. Non confondere i checksum ZIP con quelli dei membri. Il tentativo di esecuzione dagli strumenti della sessione non ha potuto raggiungere l'API: l'accesso web all'endpoint è rifiutato, il runtime non risolve `archive.org` e il connettore GitHub limita i fetch al proprio dominio. Non è stato quindi prodotto un risultato metadata né dedotto alcun esito. Resta un'unica operazione browser sulla pagina diagnostica pubblicata, con esportazione del report JSON.
- Il confronto dei byte effettivi tra URL diversi non fa parte dell'inventario iniziale: resta riservato a un eventuale pilota controllato, senza download massivo per deduplicazione.


**Esito:** inventario globale size/CRC e manifest candidato completati; audit ufficiale metadata Archive.org rinviato come supplementare non bloccante. Il manifest riflette mapping e metadati dichiarati dal repository; non certifica la disponibilità o l'integrità attuale dei file remoti.

### Fase 2 — Storage, dispositivi e prestazioni, gate bloccante
- [x] Preparare la pagina diagnostica isolata con 8 immagini issue 1 e i 4 font OTF unici issue 172 (12 URL totali).
- [x] Eseguire la pagina diagnostica in Chrome 159 desktop dalla distribuzione GitHub Pages: 12/12 campioni CORS-readable, byte/CRC32 conformi, immagini decodificate e persistenza concessa.
- [ ] Verificare altri browser e dispositivi della matrice soltanto per le combinazioni che si intendono supportare; il risultato Chrome non è generalizzabile.
- [ ] Selezionare ulteriori URL solo se il campione iniziale rivela differenze per item, anno o nodo Archive.org.
- [ ] In Chrome, Firefox e Safari testare `fetch(mode:"cors")`, `fetch(mode:"no-cors")`, `<img>`, redirect e URL finale; rilevare response type, status, MIME, `Content-Length`, `Cache-Control`, `ETag`, `Accept-Ranges` e `Content-Range`. Verificare `Access-Control-Allow-Origin` nella scheda Network quando non è esposto a JavaScript.
- [ ] Verificare un eventuale endpoint pubblico CORS dell'Internet Archive con prova byte-per-byte rispetto agli originali e stabilità del percorso.
- [ ] Misurare l'effetto quota delle risposte opaque in Cache API; non usare il solo valore dichiarato da `Content-Length`.
- [x] Richiedere `navigator.storage.persist()` con azione esplicita: concessa su Chrome 159 desktop.
- [ ] Rilevare `navigator.storage.estimate()`, quota effettiva e comportamento a quota piena; verificare scrittura/lettura IndexedDB e persistenza dei dati dopo chiusura/riapertura.
- [ ] Valutare il riscaldamento della cache HTTP nativa con elementi immagine e verificare, dopo chiusura/riapertura, se il browser riutilizza realmente gli asset; trattarlo come best-effort.
- [ ] **Gate:** proseguire con la cache applicativa soltanto se esiste un percorso CORS-readable, stabile, senza proxy fatturabile e con storage sostenibile. Se non esiste, fermare l'implementazione della cache globale controllata e documentare il limite; non aggirarlo con risposte opaque.

### Esito della prima esecuzione — 22 dicembre 2026

La diagnostica è stata eseguita dall'utente su Chrome 159 desktop, da GitHub Pages. Tutti i 12 campioni (8 immagini e 4 font) hanno superato `fetch(mode:"cors")`: HTTP 200, byte letti integralmente e CRC32 corrispondenti ai mapping; tutte le immagini sono state decodificate e i quattro font caricati. I redirect finali a `view_archive.php` hanno consentito la lettura CORS. `navigator.storage.persist()` ha restituito **concessa**. Gli header CORS non esposti a JavaScript non costituiscono un errore, poiché Fetch CORS ha avuto esito positivo.

Il tempo complessivo dei 12 trasferimenti sequenziali è stato 110,359 secondi per circa 1,7 MB. È un singolo campione, influenzato da rete, redirect e nodo Archive.org: non va usato per stimare direttamente la durata del catalogo. È però un segnale che impone di completare prima l'inventario programmatico e valutare il costo di latenza per richiesta. La concessione di `persist()` non dimostra da sola la quota disponibile, la riuscita dei test IndexedDB/Cache API né la sopravvivenza dei dati dopo chiusura e riapertura.

Il gate CORS è quindi **superato soltanto in via preliminare sui 12 URL e su questo browser**. Nessun download massivo è autorizzato; non sono stati scaricati altri asset e non sono state apportate modifiche al Reader o al sistema video.

### Strumento diagnostico isolato

È stata aggiunta una pagina manuale in `diagnostics/rd13/index.html`, con logica separata in `diagnostics/rd13/diagnostic.js`. Non è collegata al Reader, non viene caricata dalle pagine di produzione e non registra Service Worker.

Il campione contiene 8 immagini dell'issue 1 (PNG/JPEG, da 15,9 KB a 833,6 KB) e i 4 font OTF unici dell'issue 172: 12 URL effettivi. Le prove sono sequenziali e avviate esclusivamente dal pulsante dell'utente. Per ogni URL registra esito `fetch(mode:"cors")`, status e tipo di risposta, redirect e URL finale, MIME, byte leggibili, CRC32 rispetto al mapping, tempo e prova di decodifica `img` oppure `FontFace.load()`. Registra inoltre `Content-Length`, `Cache-Control`, `ETag`, `Accept-Ranges` e `Content-Range`. `Access-Control-Allow-Origin` viene letto se esposto dal browser; in caso contrario la pagina indica di controllarlo nella scheda Network degli strumenti sviluppatore. La prova `img`/font è indipendente dal risultato CORS, perché il caricamento visuale può riuscire anche quando i byte non sono leggibili da JavaScript.

La pagina rileva `navigator.storage.estimate()`, prova una scrittura/lettura IndexedDB con un solo campione integro e conserva quel campione fino alla cancellazione manuale. Prova inoltre una sola risposta opaque nella Cache API, misura indicativamente lo storage prima/dopo e cancella subito la cache temporanea. La richiesta `navigator.storage.persist()` è separata dal test ordinario: viene inviata soltanto tramite pulsante dedicato, dopo una spiegazione e una conferma esplicita. La misura del padding opaque resta indicativa: le stime del browser possono essere ritardate e includere altre attività.

**Esito:** la pagina è stata eseguita dall'utente su Chrome 159 desktop. I 12 campioni CORS hanno superato fetch leggibile, byte/CRC32 e decodifica/caricamento; `navigator.storage.persist()` è stato concesso. La quota effettiva, la prova IndexedDB/Cache e la sopravvivenza dei dati dopo chiusura/riapertura non sono ancora confermate. Le prove su browser e dispositivi ulteriori restano limitate alla matrice che si intende supportare.

### Esito diagnostica Pixel 10a — 23 dicembre 2026

La prima esecuzione aveva restituito 11/12 Fetch CORS; la nuova esecuzione è stata effettuata senza cancellare i dati di prova e ha restituito 12/12 esiti positivi: otto immagini e quattro font, HTTP 200, byte e CRC32 conformi. Tutte le immagini sono state decodificate e i quattro font caricati. Il campione `Cinefex-1-p56-img01.png`, precedentemente fallito, ha ora restituito 230.548 byte, CRC32 `85566253` conforme e decodifica 1728×1536. Il precedente errore non si è riprodotto; la causa non è determinata e il campione limitato non dimostra stabilità per l'intero catalogo.

`navigator.storage.estimate()` ha riportato uso 1.396.719 byte, quota 10.738.814.959 byte e disponibilità stimata 10.737.418.240 byte. IndexedDB scrittura/lettura OK con il campione da 19.041 byte (`c94f3693`); dopo chiusura completa e riapertura della PWA, l'utente ha confermato che il campione è stato ritrovato. Cache API ha accettato una risposta opaque di prova, poi cancellata: non usare risposte opaque nel bulk. `navigator.storage.persist()` non è stato richiesto in questa nuova esecuzione; il precedente esito negato resta valido, quindi lo storage è best-effort e soggetto a eviction. RAM e spazio fisico libero non sono stati rilevati.

**Valutazione:** il campione CORS del Pixel è ora positivo in entrambe le categorie, ma una sola nuova esecuzione non dimostra stabilità generale né disponibilità di tutti i 55.651 URL. La persistenza del campione IndexedDB dopo riapertura è stata confermata dall'utente; restano aperti margine reale di storage e matrice hardware/prestazioni. Non ripetere la diagnostica completa; nessun prototipo bulk, modifica al Reader o al sistema video è autorizzato da questo risultato.
### Riconciliazione statica del manifest e margine nominale — 23 dicembre 2026

**Riconciliazione statica del manifest e margine nominale (23 dicembre 2026):** verificati tutti i sei shard immagini/font e lo shard delle tre eccezioni ReadingView, insieme ai quattro record font canonici. La fusione per URL esatto produce 55.651 immagini e 4 font (55.655 URL), per 7.593.418.957 byte; i metadati dei font canonici coincidono con quelli degli shard e non sono emersi conflitti per URL. I due dispositivi hanno riportato 10.737.418.240 byte disponibili stimati: sottraendo il fabbisogno lordo resta un margine puramente nominale di 3.143.999.283 byte (2,93 GiB; 29,28%). La distribuzione per fascicolo va da 138 a 857 riferimenti (mediana 232) e da 24,55 a 91,98 MB dichiarati (mediana 43,00 MB). Questi valori sono ricavati dai metadati, non da scritture bulk: quota e spazio fisico non sono garantiti, e overhead IndexedDB, altre attività dell'origine e variazioni della quota non sono misurati. Il gate storage resta quindi aperto.

La verifica statica ha inoltre confermato per `Cinefex-1-p56-img01.png` 230.548 byte e CRC32 decimale `2237030995` (`85566253` in esadecimale), coerenti con il report diagnostico: il valore non è un conteggio di byte e non è estraneo al mapping. Il controllo è concluso senza ripetere fetch o scaricare asset.

### Audit statico dei punti d'integrazione e limiti di osservabilità — 23 dicembre 2026

**Audit statico dei punti d'integrazione RD-13 (23 dicembre 2026):** `assets/js/local-source.js` usa IndexedDB per conservare l'handle della cartella locale selezionata, ma le immagini risolte dalla cartella sono tenute in una cache LRU in RAM limitata a 48 MiB; non è una cache persistente degli asset Archive.org. `assets/js/remote-media.js` raccoglie gli URL delle immagini della pagina e invia al resolver una richiesta che può contenere fino a 100 URL; il resolver li elabora con `Promise.all`. È un percorso circoscritto alle risorse della pagina e non va riutilizzato come coda bulk: un batch globale potrebbe creare picchi di Blob e memoria. `font-source.js` risolve i quattro font attraverso il percorso legacy. Il nuovo downloader dovrà restare separato dal resolver locale e dal percorso video, usare uno scheduler a concorrenza strettamente limitata e scritture/checkpoint per singola risorsa, rendendo servibile un asset soltanto dopo verifica e commit dei metadati. Nessun codice applicativo è stato modificato.

**Limiti di osservabilità del dispositivo:** le API web standard non espongono in modo affidabile lo spazio fisico libero del telefono né la RAM attualmente disponibile. `navigator.storage.estimate()` restituisce stime di quota e uso dell'origine, non lo spazio libero del filesystem; i valori possono essere approssimati/mascherati. `navigator.deviceMemory`, quando supportata, restituisce una classe approssimata di RAM installata, non RAM libera, ed è non standard/a disponibilità limitata. Di conseguenza, lo spazio fisico libero va rilevato una sola volta dalle impostazioni Android del dispositivo prima del pilota; la memoria disponibile può essere annotata dal sistema Android se esposta, mentre i dati browser restano indicatori ausiliari. Fonti: [MDN StorageManager.estimate()](https://developer.mozilla.org/en-US/docs/Web/API/StorageManager/estimate), [MDN Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API), [MDN Navigator.deviceMemory](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/deviceMemory).

**Conseguenza operativa:** prima del pilota, acquisire una sola volta lo spazio fisico libero dalle impostazioni Android del Lenovo e del Pixel; non chiedere alla diagnostica web un dato che le API standard non possono fornire. Se il sistema non mostra la RAM disponibile, registrarla come non esposta invece di stimarla. Non ripetere i test CORS né aggiungere un framework browser.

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

### Fase 5 — Pilota font; video fuori ambito
- [ ] Separare il censimento dei font dal totale aggregato video/font, senza includere i video nel manifest RD-13.
- [ ] Selezionare font rappresentativi per formato, dimensione e modalità di caricamento.
- [ ] Verificare risposte CORS leggibili, MIME type, byte, integrità e caricamento tramite `FontFace`.
- [ ] Verificare persistenza, riapertura e riutilizzo dei font senza nuove richieste.
- [ ] Verificare soltanto per ispezione del diff che il percorso video legacy non sia stato modificato; non scaricare né testare video come parte di RD-13.

### Fase 6 — Download globale automatico
- [ ] Solo dopo il superamento dei gate, registrare il Service Worker e attendere che controlli tutte le pagine necessarie.
- [ ] Al primo avvio, mostrare l'avviso «Cinefex sta preparando la libreria offline», con dimensione netta stimata, traffico previsto e controlli pausa/stop; iniziare automaticamente dopo il caricamento essenziale.
- [ ] Dare priorità alla home e alla pagina corrente, poi scaricare in ordine deterministico tutti i restanti media del catalogo, indipendentemente dalle visite.
- [ ] Saltare risorse già presenti e validate; non ripetere download per URL duplicati.
- [ ] Salvare checkpoint frequenti; se la scheda viene chiusa, lasciare intatti i file completati e riprendere i mancanti alla visita successiva.
- [ ] Se quota o persistenza non sono sufficienti, fermarsi in modo sicuro e mostrare chiaramente che l'archivio è parziale.
- [ ] Non dichiarare «libreria completa» finché ogni risorsa inclusa nel manifest non è stata verificata.

### Fase 7 — Compatibilità, prestazioni e rollout
- [ ] Eseguire sul Lenovo TB-8705F con PWA già installata il benchmark reale del caricamento Reader/PWA; annotare modello, Android/Chrome, RAM, spazio, quota e API disponibili. Non ripetere l'installazione salvo necessità tecnica documentata.
- [ ] Usare il Google Pixel 10a dell'utente come dispositivo Android recente; verificare lo stato/installazione della PWA e annotare modello, Android/Chrome, RAM, spazio, quota e API disponibili.
- [ ] Confrontare i risultati Lenovo TB-8705F e Pixel 10a prima di definire la matrice di supporto.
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
- Validare status, MIME, dimensione e checksum quando leggibili; mai memorizzare una pagina HTML di errore come immagine o font.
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
- [ ] Il diff conferma che il percorso video legacy è rimasto invariato; nessun test, download o caching video è incluso in RD-13.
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

Le fonti secondarie non sostituiscono un test live sugli URL Cinefex. La diagnostica live iniziale ha verificato 12 URL, ma nessun download massivo è stato eseguito.


## Esclusione esplicita dei video

Su decisione dell'utente del 22 dicembre 2026, RD-13 riguarda esclusivamente il download globale preventivo di immagini e font. I video sono esclusi dal manifest, dalla coda, dal budget di storage, dal Service Worker e dai test del nuovo downloader. Il codice e il comportamento video esistenti, compresi download, resolver, player, seek e fallback Archive.org, devono rimanere invariati. Non modificare `reader.js` o altri componenti del percorso video per integrare RD-13. Il dato aggregato precedente di 935 risorse non immagine comprende video e font e non può essere usato come stima del fabbisogno font finché le due categorie non sono separate.
