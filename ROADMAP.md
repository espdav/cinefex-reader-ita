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
| RD-13 | Cache locale progressiva di immagini e video da Internet Archive | IN CORSO | 🟣 MASSIMA | Prima della ripresa di RD-03; pilota controllato issue 1 | Reader, ReadingView, catalogo; issue 1–172 | Verifica Service Worker, Cache API, quote browser e compatibilità Archive.org |
| **PROSSIMO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | RIMANDATO | 🔴 ALTA | Dopo completamento e verifica di RD-13 | 3 | RD-13; fascicolo 2 completato e verificato |
| RD-05 | Tradurre i fascicoli 4–10 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |

| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO



### RD-13 · Cache locale progressiva di immagini e video da Internet Archive

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima della ripresa di RD-03; dopo il pilota controllato issue 1 · **Ambito:** immagini, video e font richiesti dal Reader; issue 1–172 · **Dipendenze:** fattibilità browser, compatibilità degli endpoint Archive.org e quota locale disponibile.

Obiettivo: mantenere Internet Archive come unica fonte remota e fallback, ma conservare progressivamente nel browser le risorse già richieste o scaricate esplicitamente dall'utente. Il Reader deve continuare a funzionare anche con cache vuota, parziale, espulsa o disattivata. Il download dell'intero archivio non deve partire silenziosamente alla prima visita: dopo un'attivazione esplicita, il sistema potrà riprendere automaticamente nelle visite successive, entro limiti di spazio, banda e compatibilità.

**Esito della verifica di fattibilità**
- La Cache API e i Service Worker consentono di intercettare richieste delle pagine controllate e memorizzare risposte per riutilizzarle nelle visite successive. Il sito è servito via HTTPS da GitHub Pages; occorre rispettare lo scope del progetto `/cinefex-reader-ita/`.
- La cache browser è storage persistente gestito dal browser, non RAM e non un archivio garantito. Quote, spazio residuo, espulsione, navigazione privata e criteri di persistenza variano per browser e dispositivo. Si devono consultare `navigator.storage.estimate()`, richiedere `persist()` solo dopo consenso e tollerare sempre `QuotaExceededError` e cancellazioni.
- Le immagini Archive.org possono essere caricate come normali immagini cross-origin senza rendere leggibili a JavaScript i relativi byte. Un Service Worker può intercettare queste richieste; se la risposta è opaque, `Cache.put()` può conservarla, ma il codice non può leggere status, header o contenuto e non può verificarne CRC32. `Cache.add()` non è adatto alle risposte opaque. La compatibilità effettiva degli URL e dei redirect Archive.org va provata prima di attivare il prefetch.
- Il download massivo mentre la scheda resta aperta è realizzabile con una coda controllata dalla pagina e stato persistito in IndexedDB. Non è invece garantito che un normale task JavaScript o Service Worker continui dopo la chiusura della scheda o del browser. Background Fetch non è una base interoperabile: è sperimentale/di disponibilità limitata e non è implementato in modo uniforme; non farne una dipendenza.
- I video richiedono un trattamento separato: i player possono usare richieste HTTP Range e risposte 206. Una cache che conserva soltanto una risposta completa o opaque non basta automaticamente a servire correttamente seek e streaming. Non precaricare né servire video dalla Cache API finché il comportamento Range degli endpoint Archive.org e la possibilità di ricostruire risposte 206 non sono dimostrati.

**Dimensioni note, da considerare lorde**
- Inventario dei 172 `data.js`: 57.334 risorse, di cui 56.399 immagini per 7.602.882.516 byte dichiarati (circa 7,08 GiB) e 935 risorse video/font per 7.050.036.175 byte. Totale lordo: 14.652.918.691 byte. Non è ancora un totale netto deduplicato.
- Issue 1: 154 immagini mappate, 34.471.243 byte dichiarati; campione iniziale gestibile per il pilota.
- `BROWSE_SOURCES`: 958 riferimenti per 239.524.040 byte, sottoinsieme del mapping più ampio, non da sommare.
- Audit dei 172 `reading.js`: 9.382 riferimenti immagine; 9.379 URL presenti in `ISSUE.localAssets`, tre eccezioni negli issue 5, 75 e 86. Queste eccezioni vanno riconciliate prima di includere le relative risorse nella coda.

**Piano di attuazione**

1. **Verifica preliminare e specifica**
   - [x] Verificata la disponibilità tecnica generale di Service Worker, Cache API, IndexedDB e Storage API.
   - [x] Rilevati i limiti di persistenza e quota browser; accertato che non si può promettere un download illimitato o permanente.
   - [x] Separato il problema delle immagini da quello dei video con richieste Range.
   - [ ] Verificare su endpoint Archive.org rappresentativi immagini, redirect, errori, header CORS, richieste no-cors e comportamento effettivo della Cache API; non presumere che tutti gli item si comportino allo stesso modo.
   - [ ] Verificare per i video supporto Range, risposte 206, Content-Range, Content-Length e CORS; documentare quali file sono riproducibili dalla cache e quali devono restare network-only.
   - [ ] Definire il catalogo delle risorse scaricabili deduplicato per URL esatto, distinguendo immagini, video, font e altri file; riconciliare le tre eccezioni ReadingView.

2. **Architettura di cache immagini**
   - [ ] Introdurre un Service Worker limitato allo scope del progetto GitHub Pages, senza intercettare navigazioni o richieste estranee.
   - [ ] Usare un nome Cache Storage dedicato e versionato; intercettare soltanto richieste GET verso host e percorsi Archive.org esplicitamente ammessi.
   - [ ] Applicare cache-first soltanto agli URL già presenti e validati nella cache; in caso di miss, errore o risposta non utilizzabile, richiedere direttamente Archive.org.
   - [ ] Per risposte opaque, usare un flusso di conferma dal client basato su caricamento/decodifica dell'immagine e rimuovere dalla cache gli elementi che falliscono; non dichiarare verificati CRC32 o byte che il browser non può leggere.
   - [ ] Mantenere invariati gli URL originali in `data.js`, `reading.js`, `BROWSE_SOURCES` e HTML. La cache deve essere trasparente ai consumer esistenti, compreso `CinefexSources` e il caricamento nelle pagine iframe.

3. **Download progressivo e controllo utente**
   - [ ] Attivare il prefetch soltanto dopo una scelta esplicita dell'utente; consentire di disattivarlo, sospenderlo, riprenderlo e cancellare esclusivamente la cache Cinefex.
   - [ ] Prevedere modalità distinte: cache automatica on-demand delle risorse visualizzate; prefetch del fascicolo corrente; prefetch dell'intero catalogo come azione separata e chiaramente quantificata.
   - [ ] Dopo l'attivazione esplicita, riprendere nelle visite successive la coda incompleta. Non promettere attività continua a scheda/browser chiusi: la coda riparte quando il sito viene riaperto.
   - [ ] Salvare in IndexedDB stato, URL completati, tentativi e cursore della coda; evitare di memorizzare i blob in duplicato.
   - [ ] Limitare concorrenza e priorità (pagina corrente prima, poi successiva, poi prefetch); usare retry con backoff e pause su errori, offline o quota insufficiente.
   - [ ] Prima e durante il download leggere `navigator.storage.estimate()`; mantenere un margine libero configurato, interrompere in modo pulito su quota insufficiente e gestire `QuotaExceededError`. Richiedere `navigator.storage.persist()` soltanto dopo consenso e trattare un rifiuto come condizione normale.
   - [ ] Mostrare progresso reale (risorse e byte quando conoscibili), spazio stimato, stato cache, pausa/ripresa e messaggi chiari per risorse non verificabili o non disponibili.

4. **Pilota immagini sull'issue 1**
   - [ ] Implementare prima un prototipo isolato e disattivato per default; nessuna modifica al percorso attuale quando il flag è assente.
   - [ ] Provare cache on-demand e prefetch esplicito sulle 154 immagini mappate dell'issue 1, con concorrenza bassa e senza alterare gli originali.
   - [ ] Misurare cache fredda e calda: tempo di caricamento/decodifica, richieste Archive.org, byte trasferiti, errori, uso storage e impatto sulla navigazione mentre la coda procede.
   - [ ] Verificare ricarica, cambio pagina, zoom, ReadingView, browse, modalità IT/EN, perdita di rete, quota esaurita, cache cancellata e riapertura del sito con coda incompleta.
   - [ ] Effettuare una verifica browser consolidata e confrontare il comportamento con il Reader attuale. Il prefetch non deve rallentare né bloccare la pagina corrente.

5. **Video e font**
   - [ ] Trattare i font separatamente, con cache delle risposte complete solo dopo verifica degli endpoint e del fallback.
   - [ ] Progettare un pilota video separato basato su Range: cache di risposta completa e generazione di 206 solo se i byte sono leggibili e i metadati verificabili; altrimenti mantenere il video network-only su Archive.org.
   - [ ] Non precaricare l'intero archivio video per default. Rendere eventuale download completo esplicito e limitato alle quote reali del browser.

6. **Estensione progressiva**
   - [ ] Dopo il pilota positivo, estendere per fascicolo e categorie, con deduplicazione URL, checkpoint e limiti configurabili.
   - [ ] Consentire il prefetch dell'intero catalogo soltanto se la stima netta, lo spazio disponibile del browser e i test su più condizioni dimostrano sostenibilità; il valore lordo noto è circa 14,65 GB e può superare la quota disponibile.
   - [ ] Conservare sempre il percorso diretto Archive.org come fallback, anche quando il download viene interrotto o la cache viene espulsa.

7. **Sicurezza e rollback**
   - [ ] Feature flag disattivato per default; il Reader legacy resta il percorso effettivo fino all'approvazione del pilota.
   - [ ] Service Worker con allowlist stretta, soli GET, nessun accesso a credenziali, nessuna riscrittura di URL, nessuna cache di pagine HTML o risorse non autorizzate.
   - [ ] Cache Cinefex isolata per nome/versione; eliminazione limitata alle sole cache create dal progetto, mai alle cache di altri siti o applicazioni.
   - [ ] Ogni fase in commit atomici su `main`, senza force push. Per rollback: disattivare il flag, ripristinare il pass-through di rete, rimuovere la registrazione Service Worker e cancellare soltanto la cache Cinefex su richiesta; verificare il ritorno al comportamento Archive.org.
   - [ ] Il rollback del codice non deve richiedere la cancellazione dei dati locali dell'utente; la cache residua è inerte se il Worker non la usa.

**Fatto quando**
- [ ] Le immagini dell'issue 1 vengono servite dalla cache locale dopo il primo caricamento, senza cambiare URL o qualità, e Archive.org continua a funzionare come fallback.
- [ ] Il prefetch esplicito è riprendibile, limitato, osservabile e non interferisce con la navigazione.
- [ ] Le quote e le politiche di persistenza sono gestite senza assumere spazio illimitato o conservazione garantita.
- [ ] Il comportamento dei video Range è verificato; i file non compatibili restano serviti direttamente da Archive.org.
- [ ] Il pilota dimostra un miglioramento misurabile della cache calda senza regressioni sulla cache fredda o sulla pagina corrente.
- [ ] Rollback provato e percorso legacy ripristinabile con una modifica reversibile.
- [ ] L'estensione al catalogo avviene soltanto dopo verifica tecnica, misure e approvazione dell'utente.


## PROSSIMO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** RIMANDATO · **Priorità:** 🔴 ALTA · **Quando:** soltanto dopo completamento e verifica di RD-13 · **Fascicolo:** 3 · **Dipende da:** RD-13; fascicolo 2 completato e verificato.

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
