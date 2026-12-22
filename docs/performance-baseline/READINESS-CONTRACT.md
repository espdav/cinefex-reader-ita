# Mappa delle dipendenze e contratto di readiness

**Ambito:** codice applicativo su `main`, analisi statica del percorso Reader, catalogo e ReadingView. Documento di progettazione RD-13; non introduce modifiche al comportamento.

## 1. Flusso delle richieste

### Home e catalogo

1. I moduli di catalogo (`library.js`, `browse-view.js` e i relativi renderer) costruiscono copertine e anteprime.
2. `browse-view.js` usa `IntersectionObserver` con margine di 600 px per attivare le immagini delle schede quando si avvicinano al viewport. In assenza di IntersectionObserver usa il caricamento diretto.
3. `CinefexSources.image()` in `local-source.js` tenta la risoluzione locale usando i metadati disponibili e, se non trova un asset locale, usa l'URL remoto. Le miniature non bloccano la navigazione o la disponibilità del catalogo.
4. Le immagini del catalogo e le anteprime delle storie sono risorse secondarie rispetto alla struttura e ai controlli della pagina. Un errore di copertina non deve impedire l'apertura del fascicolo.

### Reader a pagine

1. La pagina indice del fascicolo carica `local-source.js`, i dati del fascicolo, `reader.js` e gli eventuali moduli specifici del formato.
2. `reader.js` crea o riutilizza un iframe per ciascuna pagina richiesta. Il contenuto dell'iframe è un documento HTML autonomo, con immagini e sfondi che compongono la pagina a dimensioni fisse.
3. `remote-media.js`, eseguito dentro l'iframe, invia `cinefexMediaLoading`, raccoglie gli URL `data-media-src` e `data-media-background`, quindi chiede al parent di risolvere gli asset locali.
4. Il parent (`local-source.js`) risponde tramite messaggi `cinefexResolveMedia`. La risoluzione locale usa le dimensioni e il CRC dichiarati, deduplica richieste in corso e conserva una cache LRU limitata; il fallback remoto resta disponibile secondo il tipo di URL.
5. Il frame crea URL Blob per le risorse locali risolte, oppure assegna l'URL remoto. Per gli sfondi crea un'immagine di prova. Attende il completamento delle immagini, i font quando dichiarati (`cinefexFontsReady`) e il completamento del documento, poi invia `cinefexMediaReady`.
6. `reader.js` associa i messaggi all'iframe sorgente. Al segnale `cinefexMediaReady` imposta `mediaReady` e completa il record tramite l'evento `load` dell'iframe. Il record diventa `ready`, alimenta la cache e consente la pianificazione del precaricamento.
7. La page cache mantiene fino a 7 frame e un budget stimato di circa 96 MiB. Dopo che la pagina corrente è pronta, può precaricare pagine successive e stati galleria; il numero anticipato dipende dalla connessione (fino a tre, uno su 3G). Le richieste speculative non devono ritardare la pagina corrente.
8. Il cambio pagina può mantenere temporaneamente il frame precedente; prima di rilasciarlo tenta di attendere la decodifica delle immagini del nuovo frame, con un limite temporale. Questo meccanismo è distinto dal segnale di readiness emesso dal documento.

### Fonti locali e ZIP

- `local-source.js` gestisce selezione/riconnessione della cartella, scansione dei file e degli archivi ZIP supportati.
- Gli asset locali sono accettati solo dopo verifica di dimensione e CRC32; l'estrazione ZIP verifica anche i dati dell'entry.
- Le richieste identiche in corso sono condivise; gli URL Blob vengono mantenuti in una cache LRU limitata e rilasciati quando non più utilizzati.
- Il percorso locale non deve essere duplicato nello scheduler nuovo. Precedenza, controlli byte/CRC32, deduplicazione e rilascio degli URL sono invarianti.

### ReadingView

1. `reading-view.js` intercetta le pagine gestite dal ReadingView e carica la fonte articolo dichiarata in `reading.js`: prima il file locale `issues/<n>/assets/<basename>`, poi il fallback URL quando consentito.
2. Il testo sorgente viene verificato con `sourceBytes` e `sourceCrc`; le eventuali fonti supplementari sono caricate e verificate allo stesso modo.
3. In modalità italiana vengono caricati manifest e record di traduzione pertinenti; il renderer costruisce il testo e associa le didascalie alle figure.
4. `reader-content.js` e `interactive-content.js` hanno rami specifici per formati diversi, incluso il rendering dedicato `mank`.
5. Le fotografie editoriali sono gestite con osservazione della visibilità e decodifica asincrona. Le immagini fuori viewport non sono un prerequisito per mostrare il testo dell'articolo. Quando una figura entra nel viewport diventa parte della composizione visibile e va considerata nel relativo stato di caricamento.
6. La modalità fit può caricare un'immagine pagina dedicata; l'immagine ingrandita è invece necessaria al contenuto zoomato, non alla readiness iniziale della pagina Reader.

## 2. Classificazione delle risorse

| Superficie | Risorse essenziali per lo stato visibile | Risorse secondarie |
|---|---|---|
| Pagina Reader corrente | Tutte le immagini `img[data-media-src]` e gli sfondi `[data-media-background]` appartenenti al canvas della pagina corrente; font che incidono sulla composizione quando previsti. | Nessuna risorsa del canvas viene declassata automaticamente sulla sola base del numero o dell'ordine. Elementi chiaramente nascosti e non partecipanti al layout possono essere esclusi solo con prova strutturale. |
| Pagine Reader non correnti | Diventano essenziali solo quando quella pagina viene selezionata e deve essere mostrata. | I frame anticipati, le pagine successive e gli stati galleria non selezionati sono speculativi. |
| Tray e miniature galleria | La miniatura selezionata è necessaria al controllo galleria quando è mostrato. | Le altre miniature non devono bloccare la pagina corrente. |
| Home/catalogo/sidebar | Struttura, testo, navigazione e controlli. | Copertine, anteprime, poster e miniature caricate lazy. Un loro errore non deve bloccare la navigazione. |
| ReadingView articolo | Fonte HTML e dati necessari a costruire il testo; immagini e didascalie della figura che si trova nel viewport corrente per una composizione completa di quella zona. | Figure fuori viewport, gallerie non aperte, immagini zoom non richieste e risorse di pagine successive. |
| ReadingView fit/zoom | L'immagine della pagina fit quando la modalità fit è attiva; l'immagine richiesta quando il dialog zoom è aperto. | Immagini di altri articoli o altri riferimenti non visualizzati. |
| Fonti locali/ZIP | Per una risorsa essenziale: corrispondenza di dimensione e CRC32 prima di considerarla risolta. | La scansione completa della cartella e risorse non richieste non devono bloccare la pagina corrente. |

**Regola conservativa:** nei file pagina del Reader, la struttura HTML/CSS descrive un canvas fisso con livelli e sfondi posizionati. Lo scanner statico ha trovato molte pagine con più immagini, sfondi e livelli; pertanto tutte le immagini e gli sfondi dichiarati nel frame attivo sono essenziali fino a quando un classificatore strutturale affidabile non dimostri il contrario. Non assumere che la prima immagine, l'evento `load` dell'iframe o il completamento del documento equivalgano alla composizione integra.

Le immagini dei frame non correnti sono speculative rispetto alla pagina attiva: possono essere caricate in background, ma devono essere rivalutate come essenziali se l'utente naviga verso quel frame.

## 3. Contratto di readiness proposto

Gli stati sono distinti e monotoni per una singola revisione di caricamento. Un errore essenziale porta a uno stato di errore, non a uno stato pronto. Una nuova navigazione o un cambio di sorgente crea una nuova revisione e invalida i risultati della precedente.

| Stato | Significato | Condizione minima |
|---|---|---|
| `document-available` | Il documento del frame esiste ed è stato analizzato. | DOM disponibile; gli script di bootstrap possono registrare le risorse e i loro ruoli. Non implica che le immagini siano state assegnate o caricate. |
| `essential-resources-loaded` | Tutte le risorse essenziali sono state risolte e caricate senza errori. | Ogni immagine essenziale ha dimensioni naturali valide; ogni sfondo essenziale è stato verificato con un'immagine di prova; ogni risorsa locale ha superato byte/CRC32. |
| `composition-ready` | La composizione della pagina corrente può essere mostrata senza livelli essenziali mancanti. | Stato precedente raggiunto, font necessari pronti e decodifica delle immagini essenziali completata; almeno un ciclo di rendering successivo alla decodifica. |
| `secondary-complete` | Sono terminate anche le risorse non necessarie alla prima visualizzazione. | Tutte le risorse secondarie richieste per la revisione corrente sono concluse o hanno un esito di errore registrato. Questo stato non deve bloccare `composition-ready`. |
| `essential-error` | Una risorsa essenziale non è disponibile o non supera la verifica. | Errore di rete, URL locale non risolto, immagine non decodificabile, byte/CRC non corrispondenti o timeout. Non emettere `composition-ready`; mostrare recupero/ritenta o fallback esplicito. |

### Invarianti

- La readiness è riferita alla revisione e alla pagina attiva, non a tutte le risorse dell'intero fascicolo.
- Le risorse essenziali della pagina corrente hanno precedenza sulle risorse secondarie e speculative.
- Nessuna risorsa essenziale può essere considerata riuscita soltanto perché la sua Promise si è risolta: occorre controllare l'esito e la decodifica.
- Un errore secondario viene registrato ma non blocca la composizione già integra.
- Una risorsa non classificabile resta essenziale. Se la sua classificazione non è certa, si mantiene il percorso conservativo.
- I cambi rapidi di pagina invalidano i risultati della revisione obsoleta; una richiesta condivisa può essere annullata solo se non serve più ad alcun consumatore.
- Le fonti locali conservano precedenza, verifica byte/CRC32, deduplicazione e limiti di memoria.
- Il nuovo contratto deve funzionare allo stesso modo in italiano e inglese.
- `cinefexMediaReady` mantiene la semantica legacy finché il nuovo protocollo non è integrato in un percorso sperimentale disattivato e compatibile.

## 4. Limite attuale del percorso legacy

L'analisi del codice ha individuato una criticità concreta da coprire nel prototipo, senza correggere ora il comportamento pubblicato:

1. In `remote-media.js`, il gestore `loaded()` risolve anche dopo un evento `error` dell'immagine, dopo aver notificato `cinefexMediaError`.
2. `Promise.all(jobs)` può quindi completarsi anche se una o più immagini essenziali sono fallite. Il ramo `catch` generale notifica l'errore e invia comunque `cinefexMediaReady`.
3. Il parent `reader.js` registra il messaggio di errore sul record, ma quando riceve `cinefexMediaReady` imposta `mediaReady` e chiama `record.loaded()`; il record può così diventare `ready` anche se `record.failed` è già vero.
4. Il flag `ready` e il segnale `cinefexMediaReady` non distinguono quindi una composizione integra da un caricamento terminato con risorse mancanti.

Questa sequenza è una conclusione statica sul codice, non una misura browser. Va riprodotta/controllata nella sessione integrata e trattata nel prototipo isolato con uno stato di errore essenziale separato. Non cambiare ora la semantica legacy, perché potrebbe introdurre regressioni e alterare la baseline.

## 5. Cosa resta da verificare

- Ordine reale degli eventi `load`, `error`, `cinefexMediaLoading`, `cinefexMediaReady` e messaggi del parent durante una sessione.
- Tempo tra documento disponibile, immagini essenziali caricate, decodifica, composizione visibile e completamento secondario.
- Comportamento dei cambi rapidi e delle richieste obsolete, inclusi frame già in precaricamento.
- Font speciali dell'issue 172 e risorse locali/ZIP nel caso in cui siano effettivamente usate.
- Classificazione di eventuali elementi nascosti, sovrapposti o non partecipanti al canvas: in assenza di prova restano essenziali.
- Verifica mobile rappresentativa e coerenza IT/EN.

**Stato:** mappa statica e contratto di readiness documentati; non implementati e non ancora validati nel browser. Nessuna modifica al codice applicativo.
