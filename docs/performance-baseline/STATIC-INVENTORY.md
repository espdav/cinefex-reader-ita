# Inventario statico Cinefex Reader — prima ricognizione

**Ambito:** branch main, 22 dicembre 2026. Analisi read-only dei metadati dei 172 fascicoli, dei file condivisi e di pagine HTML rappresentative. Nessun download di immagini, nessun OCR e nessuna modifica alle fonti editoriali.

## Copertura verificata

Sono stati recuperati e analizzati tutti i 172 file issues/<n>/data.js e tutti i 172 file issues/<n>/reading.js (344 file JSON incorporati in assegnazioni JavaScript). I dati strutturali risultano coerenti con l'albero GitHub:

- 172 fascicoli.
- 28.895 record pagina in data.js e 28.895 file issues/<n>/pages/*.html.
- 504 file HTML ReadingView in issues/<n>/assets/.
- 786 articoli dichiarati nei reading.js.
- Formati degli articoli: 505 native, 72 indexed, 208 interactive, 1 mank.
- 7.159 record pagina marcati come galleria, concentrati nei fascicoli 127–172.
- 57.370 voci complessive nelle mappe localAssets, sommate fascicolo per fascicolo. È un totale di associazioni locali, non un conteggio di URL globalmente uniche: le ripetizioni tra fascicoli devono essere deduplicate separatamente.
- BROWSE_SOURCES contiene 958 URL distinti per la superficie catalogo, con circa 239,52 MB dichiarati. Questo è un sottoinsieme specifico del catalogo, non il totale delle immagini del Reader.

## Archetipi emersi

| Fascicoli | Struttura dei contenuti | Note operative |
|---|---|---|
| 1–10 | ReadingView native | Pagine statiche a livelli; fonti native dichiarate nei metadati. |
| 11–40 | ReadingView indexed | Usare il testo già ricostruito nel fork; non cercare fonti native né eseguire OCR. |
| 41–54 | ReadingView native | Formato ordinario con fonti HTML native. |
| 55 | native + indexed | Fascicolo misto: non classificare l'intero fascicolo in base a un solo articolo. |
| 56–69 | ReadingView native | Formato ordinario. |
| 70 | native + indexed | Fascicolo misto. |
| 71–112 | ReadingView native | Formato ordinario, con numero di pagine e articoli variabile. |
| 113 | native + indexed | Fascicolo misto. |
| 114–126 | ReadingView native | Formato ordinario. |
| 127–171 | ReadingView interactive | Pagine/gallerie interattive; le gallerie sono una parte sostanziale della struttura, non una semplice variante grafica. |
| 172 | interactive + mank | Formato misto; mank va trattato come archetipo distinto. |

I fascicoli 55, 70 e 113 contengono articoli di formati diversi. Il fascicolo 172 contiene quattro articoli interactive e un articolo mank.

## Dove risiedono i riferimenti e i metadati

- issues/<n>/data.js: record pagina, preview, gruppi/stati, gallerie e mappa localAssets. Le voci localAssets associano URL a percorso locale, byte dichiarati e CRC32; il campo size qui è la dimensione in byte del file, non la dimensione in pixel.
- issues/<n>/reading.js: formato articolo, riferimenti alle pagine, URL source, sourceBytes, sourceCrc, immagini e gallerie ReadingView. Nei metadati delle immagini interattive sono presenti anche dimensioni dichiarate [larghezza, altezza].
- issues/<n>/pages/*.html: sorgenti effettive della composizione pagina. I campioni ispezionati mostrano immagini con data-media-src, immagini sovrapposte con posizionamento CSS, sfondi tramite data-media-background e miniature collegate a stati reader://state/...
- assets/data/catalog.js e assets/data/browse-media.js: copertine/anteprime della home e mappa locale del catalogo; la mappa browse dichiara byte e CRC32, non dimensioni pixel.
- HTML/CSS condivisi: icone, sfondi e risorse dell'interfaccia.

Le dimensioni CSS dichiarate nelle pagine descrivono il riquadro di composizione, non necessariamente i pixel dell'immagine originale. Le dimensioni intrinseche vanno ricavate dai metadati ReadingView quando presenti o dalla rilevazione del browser; non vanno confuse con i byte dichiarati in localAssets.

## Percorsi di caricamento individuati

1. **Home e catalogo:** catalog.js/browse-media.js forniscono copertine e riferimenti; library.js e browse-view.js creano le anteprime e ne differiscono il caricamento tramite lazy loading/visibilità.
2. **Reader a pagine:** reader.js crea e riutilizza iframe per le pagine, mantiene visibile la pagina precedente durante il cambio e gestisce una cache limitata (massimo 7 pagine e budget stimato di circa 96 MiB). Il precaricamento anticipa fino a tre pagine, riducendosi su connessioni lente.
3. **Immagini remote e sfondi:** remote-media.js raccoglie immagini e sfondi marcati, chiede al parent la risoluzione locale, assegna le sorgenti e attende Promise.all(jobs), le fonti (cinefexFontsReady, quando presenti) e il completamento del documento prima di inviare cinefexMediaReady. Il timeout della risoluzione locale è di 30 secondi. L'attesa aggregata è quindi un punto concreto da misurare, ma non va rimossa senza classificare gli elementi essenziali della composizione.
4. **Fonti locali/ZIP:** local-source.js risolve file locali, controlla byte/CRC32, deduplica richieste in corso e gestisce URL Blob e cache LRU di circa 48 MiB. Questi controlli sono requisiti da preservare.
5. **ReadingView:** reading-view.js carica la fonte HTML dichiarata, ne verifica byte e CRC32 e usa IntersectionObserver per le immagini del testo; le immagini ingrandite e le gallerie seguono un percorso dedicato.
6. **Fascicoli speciali:** font-source.js carica quattro font del fascicolo 172 e pubblica cinefexFontsReady; le pagine interactive possono includere un'immagine di sfondo e più miniature/stati collegati.

## Limiti della ricognizione attuale

La ricognizione dei metadati è completa per tutti i 172 fascicoli; non è ancora completo il conteggio globale delle occorrenze effettive nei 28.895 HTML pagina e nei 504 HTML ReadingView. I campioni HTML confermano strutture con più livelli, sfondi e miniature, ma non consentono di dedurre i totali dell'intero corpus. Non sono ancora stati calcolati in modo esaustivo:

- URL globalmente uniche e gruppi di duplicati tra fascicoli e tra fonti;
- numero totale di occorrenze per URL e distribuzione per pagina/articolo;
- dimensioni pixel dichiarate per ogni immagine e distinzione tra dimensioni originali e dimensioni CSS;
- conteggi completi delle dipendenze iframe/immagini per ogni pagina;
- archetipi HTML basati sulla firma effettiva di ogni singola pagina.

Per completare questi conteggi senza richieste browser o download di asset è stato predisposto scripts/analyze_image_inventory.py. Lo script legge localmente i file del checkout, attraversa i metadati, tutti gli HTML pagina e ReadingView, CSS, catalogo e mappe media; genera un unico JSON con riferimenti, duplicati, dimensioni dichiarate, strutture e pattern di caricamento. Non esegue richieste di rete e non modifica il repository.

Esecuzione dal root del checkout:

    python scripts/analyze_image_inventory.py --root . --output docs/performance-baseline/image-inventory.json

Lo script è stato compilato e provato su un piccolo fixture sintetico che include duplicati, immagini, sfondi, iframe, dimensioni e fonti ReadingView. **Non è stato ancora eseguito sull'intero checkout** in questa sessione: l'ambiente di lavoro non dispone di una copia locale del repository e il tentativo di clone diretto non ha raggiunto GitHub. Perciò questo documento non presenta stime parziali come conteggi globali definitivi.

## Raccoglitore browser passivo

docs/performance-baseline/collector.js è uno snippet indipendente da incollare nella Console DevTools della pagina principale di un fascicolo per una sola sessione integrata. Registra automaticamente navigazione, cambi pagina, azioni riconoscibili di galleria/zoom/ReadingView, caricamento immagini, frame, messaggi di readiness e Resource Timing. Alla fine produce un solo JSON con segmenti temporali e snapshot dei frame.

Il raccoglitore non esegue fetch, non intercetta richieste, non cambia il comportamento dell'applicazione e non salva valori digitati dall'utente. I byte Resource Timing cross-origin possono restare a zero in assenza di Timing-Allow-Origin: non devono essere interpretati come trasferimenti nulli. Il browser resta necessario per tempi reali, resa visiva e conferma della completezza della composizione; non deve essere usato per ricostruire informazioni già presenti nei file.

**Stato:** prima ricognizione dei metadati completata; inventario esaustivo delle pagine HTML e baseline integrata browser ancora da completare. Nessuna modifica al codice applicativo.
