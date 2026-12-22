# RD-13 — Hosting delle immagini originali e ottimizzazione del caricamento

**Stato:** piano operativo approvato nella ROADMAP; implementazione del nuovo percorso non ancora iniziata.  
**Snapshot di rollback:** ae2036744278697932aca76ebc05a32a04b2baa3.  
**Principio non negoziabile:** gli originali JPEG/PNG restano byte-identici. Nessuna conversione, ricompressione, riduzione di risoluzione, ritaglio o sostituzione.

## 1. Inventario verificato e limiti dei conteggi

L'albero Git corrente contiene 32.071 blob per 255.559.162 byte. I 1.837 file JavaScript totalizzano 125.727.620 byte; i 29.785 HTML 103.206.135 byte. Queste somme descrivono il repository, non il peso scaricato da una singola sessione.

assets/data/browse-media.js contiene 958 voci BROWSE_SOURCES, con 239.524.040 byte complessivi dichiarati. Sono le immagini mappate per il browse/catalogo, non il totale delle immagini di pagina e ReadingView. Per l'issue 1, questo mapping include tre voci.

Per l'issue 1:
- data.js espone 154 risorse JPEG/PNG in ISSUE.localAssets, con dimensioni dichiarate complessive di 34.471.243 byte;
- reading.js contiene 90 URL immagine univoci per i due articoli nativi;
- il fascicolo ha 72 record pagina;
- issues/1/assets/ contiene attualmente i due HTML ReadingView, non le 154 immagini.

Ogni voce di localAssets contiene già path, name, size e crc. Il percorso è la destinazione prevista nel repository; name identifica il membro nell'archivio. Questi metadati sono la base del pilota e permettono di evitare una riscrittura indiscriminata degli URL. L'inventario dei mapping è stato esteso a tutti i 172 fascicoli; i risultati aggregati e le verifiche ancora aperte sono riportati qui sotto.

**Riconvalida e riconciliazione supplementare (22 dicembre 2026):**
- Tutti i 172 `data.js` sono stati riletti e il JSON assegnato a `window.ISSUE` è stato parsato correttamente. I conteggi tornano: 57.334 risorse e 14.652.918.691 byte lordi complessivi, inclusi immagini, video e font.
- L'albero Git aggiornato contiene 32.071 blob, 28.895 HTML sotto `issues/<n>/pages/`, 714 HTML sotto `issues/<n>/assets/` e soltanto tre immagini, tutte icone dell'app. Nessuna immagine originale dei fascicoli è ospitata nel repository.
- Nei controlli ReadingView aggiuntivi, issue 41 (97 URL), 60 (106), 100 (143) e 126 (106) hanno tutte le URL immagine campionate presenti in `ISSUE.localAssets`. I `reading.js` campionati per issue 127, 128, 130, 131, 140, 146, 160, 171 e 172 non espongono mappe `articles[].images`.
- L'audit integrale dei 172 `reading.js` ha contato 9.382 riferimenti immagine: 9.379 URL sono chiavi esatte di `ISSUE.localAssets`, mentre tre non risultano mappati per URL, percorso locale, dimensione e CRC32. Le eccezioni sono issue 5 (`images_400/Cinefex-5-p4a-img01.jpg`, 31.957 byte, CRC32 2882049577), issue 75 (`images_400/Cinefex-75-p48-img05.jpg`, percorso locale `issues/75/assets/images/Cinefex-75-p48-img05.jpg`, 170.643 byte, CRC32 4119397475) e issue 86 (`images_400/Cinefex-86-p135-img02.jpg`, percorso locale `issues/86/assets/images/Cinefex-86-p135-img02.jpg`, 107.367 byte, CRC32 462684294). Non sono presenti nei rispettivi `localAssets` e non vanno conteggiati come asset già ospitati. Tutti i 714 record `source` dei `reading.js` dichiarano `sourceBytes` e `sourceCrc`; questa verifica riguarda la presenza dei metadati, non il confronto dei byte degli HTML.
- I confronti `(size, CRC32)` per gruppi di fascicoli hanno confermato ripetizioni, soprattutto negli issue 127–172, incluse risorse con URL identico riutilizzato da più fascicoli. Sono soltanto candidate: non è stato calcolato SHA-256 sui byte dei file e non è autorizzato deduplicare o cambiare i mapping.
- I campioni HTML delle pagine 1, 127 e 172 confermano che il contenuto pagina usa attributi `data-media-src` con URL esterni. Non è stato possibile estrarre e confrontare automaticamente il contenuto di tutti i 28.895 HTML con i mapping tramite il connettore testuale; la riconciliazione completa resta aperta.


**Riconciliazione integrale dei `reading.js` (22 dicembre 2026):**
- Tutti i 172 file sono stati recuperati e parsati come JSON; nessun errore di parsing.
- Analizzati 9.382 riferimenti immagine nei campi `articles[].images`: 9.379 URL sono presenti come chiavi esatte in `ISSUE.localAssets`; tre eccezioni non mappate sono descritte sopra.
- I fascicoli 11–40 e 127–172 non espongono riferimenti immagine in `articles[].images`; i riferimenti si concentrano nei fascicoli con ReadingView tradizionale.
- Sono stati rilevati 714 record con `source`; tutti dichiarano i metadati `sourceBytes` e `sourceCrc`. La presenza dei metadati non sostituisce la verifica byte/CRC dei file HTML locali.
- La scansione integrale dei contenuti dei 28.895 HTML pagina non è stata eseguita: l'API GitHub disponibile consente il recupero di singoli file ma non un'esportazione bulk testuale; il code search non restituisce risultati indicizzati per il repository. Restano quindi da confrontare tutti gli URL `data-media-src`/altri riferimenti HTML con i mapping.

**Inventario lordo completato sui 172 `data.js`:**
- 57.334 voci `ISSUE.localAssets` complessive.
- 56.399 immagini per 7.602.882.516 byte dichiarati (circa 7,08 GiB): 55.648 riferimenti non `local-media` per 7.592.962.590 byte e 751 poster `local-media` per 9.919.926 byte.
- 935 risorse non immagine (video e font) per 7.050.036.175 byte, da escludere dal conteggio immagini.
- Nessun file immagine è presente in `issues/<n>/assets/`; nell'intero albero Git risultano soltanto tre file immagine fuori da tali cartelle.
- Nei gruppi di otto fascicoli sono state rilevate almeno 248 ripetizioni di coppie `(size, CRC32)`. Non sono ancora identità confermate: la deduplicazione globale, anche tra gruppi, deve usare SHA-256 prima di rimuovere o condividere asset.

`BROWSE_SOURCES` contiene 958 immagini per 239.524.040 byte, distribuite su tutti i fascicoli. Nei campioni degli issue 1, 2, 127 e 172 tutte le voci browse sono già presenti in `ISSUE.localAssets`, quindi il mapping browse non va sommato al totale. Nei `reading.js` campionati, gli issue 1 e 2 dichiarano rispettivamente 90 e 111 URL immagine, tutti già presenti in `localAssets`; gli issue 11, 40, 127, 140 e 172 non espongono mappe `articles[].images`. La riconciliazione integrale con tutti i `reading.js` e gli HTML pagina resta aperta.

**Gate preliminare GitHub Pages:** i 7,60 GB lordi di immagini sono 7,6 volte il limite pubblicato di 1 GB. Per rientrare sotto 1 GB servirebbe una riduzione di almeno l'86,8%; considerando anche i 255,6 MB già tracciati e il margine teorico di circa 744 MB entro 1 GB, la riduzione richiesta sarebbe circa il 90,2%. Il totale netto dopo deduplicazione non è ancora noto, ma Pages nello stesso repository non è attualmente una destinazione plausibile.

**Conclusione operativa:** non importare immagini e non avviare il pilota hosted nello stesso sito Pages. Completare riconciliazione e deduplicazione SHA-256; poi confrontare repository/hosting separati e limiti di pubblicazione, banda, CORS/cache e rollback. Nessun provider esterno viene scelto senza una decisione dell'utente.
## 2. Vaglio preliminare dei provider gratuiti

Il primo controllo documentale non individua ancora un servizio che superi contemporaneamente i requisiti di costo zero, capacità e prestazioni dimostrate:

- **Cloudflare R2:** il livello gratuito Standard comprende 10 GB-mese, 1 milione di operazioni Class A e 10 milioni Class B; l'egress è gratuito. Oltre le quote si applicano tariffe per storage e operazioni: il modello è quindi usage-based e non offre la garanzia richiesta di nessun addebito in caso di superamento. Non approvato senza una configurazione che impedisca in modo verificabile qualsiasi fatturazione; non assumere che la quota gratuita equivalga a un tetto di spesa. Fonte: https://developers.cloudflare.com/r2/pricing/.
- **DBByte Free:** la documentazione pubblica dichiara 5 GB di storage, 100 GB di banda ogni 30 giorni e 10.000 richieste; il superamento porta al rifiuto delle richieste/degli upload, senza addebito automatico. Il limite di 5 GB è inferiore ai 7,60 GB lordi di immagini Cinefex, prima ancora di conteggiare video e font. La documentazione non fornisce un benchmark indipendente confrontabile con Archive.org né una garanzia di prestazioni per il nostro carico. Candidato non idoneo allo stato attuale. Fonti: https://dbbyte.com/pricing e https://dbbyte.com/docs.
- **jsDelivr:** è gratuito e dichiara CDN multi-provider, ma i termini vietano espressamente l'uso come servizio generico di hosting di immagini e l'hosting di video o grandi quantità di file media. Non è quindi una destinazione ammessa per il corpus Cinefex. Fonti: https://www.jsdelivr.com/terms/acceptable-use-policy e https://www.jsdelivr.com/network.

Un benchmark pubblico consultato per l'Europa riporta latenze mediane per diversi CDN (tra cui jsDelivr e Cloudflare), ma non misura Archive.org nelle stesse condizioni, non usa il nostro insieme di immagini e non dimostra tempi di pagina o decodifica del Reader. È utile solo come indicazione generale sulla rete, non come prova che un candidato sia più veloce di Archive.org. Fonte: https://www.cdnchart.com/en/regions/eu.

**Esito:** nessun provider esterno è approvato e non va effettuato alcun upload. Proseguire con la riconciliazione e deduplicazione dell'inventario; ripetere la ricerca solo quando emergano candidati che rispettino i limiti di capacità e il vincolo di costo zero. Il test diretto resta obbligatorio se e quando un candidato supererà il vaglio documentale.

## 2. Capacità GitHub Pages

La documentazione GitHub indica:
- repository sorgente Pages: limite raccomandato 1 GB;
- sito pubblicato: massimo 1 GB;
- banda: soglia morbida 100 GB al mese;
- deploy: timeout dopo 10 minuti.

Fonte: [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

Il totale corrente dell'albero Git non equivale automaticamente alla dimensione del sito pubblicato. Il gate di fattibilità deve quindi calcolare sia il peso dei file immagine unici sia l'output effettivamente pubblicato, lasciando margine per i contenuti futuri. Non importare in massa prima di questo controllo. Se l'intero set non entra con margine ragionevole, fermarsi e confrontare un repository asset separato o un'altra soluzione GitHub; non scegliere un provider esterno senza una decisione dell'utente.

## 3. Architettura prevista

### Sorgente degli originali

Per ogni fascicolo usare l'archivio e le risorse dichiarate nei dati del fork. Estrarre soltanto le immagini elencate nei mapping, conservando i byte originali. Verificare dimensione e CRC32 prima di aggiungere il file. Non sovrascrivere file esistenti e non includere video/font nel primo pilota immagini.

I file del pilota vanno nei percorsi già indicati da ISSUE.localAssets[*].path. Per catalogo e browse riutilizzare i percorsi in BROWSE_SOURCES; evitare copie duplicate quando due mapping indicano lo stesso file.

### Risoluzione

remote-media.js già delega al parent la risoluzione delle risorse e ripiega sull'URL originale quando non riceve un oggetto locale. local-source.js conosce già ISSUE.localAssets e BROWSE_SOURCES, ma oggi risolve i file soltanto da una cartella/ZIP selezionata dall'utente.

Il nuovo percorso dovrà:
1. preservare la priorità di una sorgente locale esplicitamente scelta dall'utente;
2. in assenza di quella sorgente, usare il file statico same-origin indicato da path, se presente;
3. in caso di file ospitato mancante o non raggiungibile, usare l'URL originale Archive.org;
4. non mostrare un'immagine vuota e non alterare la provenienza URL.

Preferire l'assegnazione diretta dell'URL statico same-origin, quando compatibile con il protocollo, per sfruttare la cache HTTP del browser ed evitare copie Blob superflue. Per ReadingView e browse riutilizzare lo stesso servizio, senza una seconda cache o una seconda implementazione di ZIP/CRC. Il parametro di prova ?localMedia=1 è soltanto una proposta: verificare collisioni e implementarlo limitatamente all'issue 1, disattivato per default.

Non modificare data.js, reading.js, browse-media.js o tutti gli HTML se i mapping esistenti sono sufficienti. Aggiungere campi o cambiare consumer soltanto quando l'inventario mostra una lacuna concreta.

## 4. Caricamento e readiness

La pagina corrente deve avere priorità. La politica attuale del Reader può precaricare fino a tre pagine successive, oltre agli stati galleria; il target iniziale è una sola pagina successiva, avviata dopo la readiness della pagina corrente. Non precaricare pagine lontane.

Le immagini e gli sfondi che compongono la pagina attiva sono essenziali e devono poter essere richiesti in parallelo; limitare la concorrenza delle richieste speculative, non serializzare i layer della pagina. Foto ReadingView fuori viewport e anteprime browse possono restare lazy: non confonderle con i layer della pagina rivista.

Applicare decoding="async" dove utile, ma non rendere visibile la pagina prima che tutte le immagini essenziali siano caricate e decodificate. Correggere la segnalazione readiness: un errore essenziale non deve poter culminare anche in uno stato «pronto». Conservare la pagina precedente o un errore/retry, senza mostrare una composizione parziale. Preservare cache LRU, deduplicazione, fonti ZIP, CRC32, Blob URL e comportamento IT/EN.

## 5. Sequenza e rollback

1. Completare l'inventario di tutti gli asset e il gate di capacità.
2. Importare soltanto le immagini del fascicolo 1, in modo additivo e con verifica byte/CRC.
3. Implementare il resolver hosted dietro un parametro opt-in, lasciando il comportamento legacy come default.
4. Misurare e verificare una volta il fascicolo 1 in entrambe le lingue, incluse pagine, ReadingView e zoom.
5. Estendere per gruppi di fascicoli soltanto dopo il pilota positivo e il gate spazio/banda.
6. Ottimizzare il precaricamento e la decodifica sulla base dei risultati.
7. Analizzare separatamente i file JavaScript per route: il totale di 125,7 MB non è il payload di ogni visita. Tra i file più grandi risultano assets/data/index-extra.js (circa 2,99 MB), dati PDF per singolo issue e indici testuali; verificare quali vengono effettivamente caricati prima di intervenire.

Ogni fase deve avere commit autonomi e reversibili. Gli asset si aggiungono, non sostituiscono quelli correnti. Il percorso hosted resta opt-in fino alla verifica. In caso di regressione, disattivare il parametro o revertire il commit del resolver; gli asset aggiunti ma non referenziati restano inerti. Mantenere gli URL Archive.org come fallback fino a quando tutte le risorse non sono verificate. Non usare force push e non riscrivere la cronologia.

## 6. Verifiche minime

- inventario completo con deduplicazione e byte reali;
- corrispondenza dimensione/CRC32 di ogni file importato;
- nessuna sovrascrittura o modifica degli originali;
- nessuna richiesta Archive.org per gli asset issue 1 effettivamente ospitati nel percorso opt-in, salvo fallback deliberato;
- fallback funzionante per asset assenti;
- tempi comparati in condizioni uguali, separando cache fredda e calda;
- verifica visiva consolidata di pagine, ReadingView, zoom e modalità IT/EN;
- rollback del solo codice testato e comportamento legacy invariato quando il flag è assente.

Non introdurre Playwright o una matrice browser automatizzata: i controlli statici e di integrità coprono la parte ripetibile; una verifica browser consolidata è riservata al pilota.
