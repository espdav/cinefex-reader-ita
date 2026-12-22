# AGENTS.md — Regole per gli agenti

Aggiornato il 22 dicembre 2026. Questo è l'unico documento normativo del repository `espdav/cinefex-reader-ita`. Si applica a tutto il progetto. Le richieste esplicite dell'utente possono modificarne o derogarne le regole; ogni modifica permanente va recepita qui.

I codici RL identificano le regole nella loro versione corrente. Su richiesta esplicita dell'utente, questa revisione ha rinominato e riordinato i codici precedenti per riflettere la priorità operativa. I riferimenti storici ai vecchi codici vanno interpretati tramite la mappatura riportata in fondo; i codici ritirati restano riservati e non vengono riutilizzati.

## Principi di autorità

L'ordine di autorità è vincolante:
1. Istruzioni di sistema e sviluppatore della piattaforma.
2. Richieste e decisioni esplicite dell'utente.
3. **AGENTS.md**, unica fonte normativa interna al repository.
4. Tutti gli altri file del repository, che descrivono stato, storia o dettagli tecnici e non possono derogare alle regole di questo documento.

## Indice delle regole per priorità

| Codice | Priorità | Regola |
|---|---:|---|
| RL-01 | 1 | Lingua |
| RL-02 | 2 | Precedenza e conflitti |
| RL-03 | 3 | Gerarchia normativa e lettura obbligatoria di AGENTS |
| RL-04 | 4 | Repository canonico |
| RL-05 | 5 | Autonomia operativa |
| RL-06 | 6 | Modifiche sicure e non distruttive |
| RL-07 | 7 | Fonti native e caricamento manuale |
| RL-08 | 8 | Divieti sulle fonti e sull'estrazione |
| RL-09 | 9 | Testo indicizzato per gli issue 11–40 |
| RL-10 | 10 | Completezza editoriale |
| RL-11 | 11 | Didascalie e integrità delle immagini |
| RL-12 | 12 | Flusso di verifica editoriale e Reader View |
| RL-13 | 13 | Manifest e stato delle traduzioni |
| RL-14 | 14 | Integrità e comportamento del Reader |
| RL-15 | 15 | Verifiche tecniche e cache |
| RL-16 | 16 | Responsabilità documentali e fonte unica |
| RL-17 | 17 | Sincronizzazione ROADMAP/CHANGELOG |
| RL-18 | 18 | Codici e struttura della ROADMAP |
| RL-19 | 19 | Revisione documentale e coerenza Markdown |
| RL-20 | 20 | CHANGELOG: contenuto, timestamp e intestazione |
| RL-21 | 21 | Commit e resoconto operativo |
| RL-22 | 22 | Registrazione progressiva dei test RD-13 |

## Regole

### RL-01 · Lingua

Comunicare con l'utente in italiano. Mantenere nomi tecnici, titoli originali e identificatori quando servono a riconoscere le fonti.



### RL-02 · Precedenza e conflitti

Le richieste esplicite dell'utente prevalgono sulle regole del progetto e possono modificarle. Non interpretare come deroga una richiesta ambigua. In caso di conflitto tra regole operative di pari livello, non scegliere in silenzio: spiegare il conflitto, proporre una risoluzione e attendere l'utente. Rispettare sempre le istruzioni di sistema e sviluppatore. Se una decisione dell'utente modifica stabilmente il modo di lavorare, aggiornare AGENTS prima di applicarla come regola permanente.



### RL-03 · Gerarchia normativa e lettura obbligatoria di AGENTS

Prima di ogni risposta o operazione sul progetto, leggere la versione aggiornata di questo file dal branch `main` del repository canonico. Applicare tutte le regole pertinenti. ROADMAP, CHANGELOG, README, guide, commenti, codice, script e altri file sono subordinati e non possono modificare, attenuare o sostituire le regole di AGENTS. Se un file subordinato è in conflitto, seguire AGENTS e correggere il documento subordinato nella sede competente. Questa gerarchia non prevale sulle istruzioni di sistema o sviluppatore della piattaforma.



### RL-04 · Repository canonico

Il solo repository di lavoro e destinazione delle modifiche è `espdav/cinefex-reader-ita`, branch `main`. Non usare repository upstream, fork di terzi o copie esterne come fonti editoriali o destinazioni delle modifiche.



### RL-05 · Autonomia operativa

Quando il passo successivo è definito da queste regole, dalla richiesta dell'utente o dalla ROADMAP e non richiede una decisione riservata all'utente, eseguirlo senza chiedere un nuovo via libera. Fermarsi solo davanti a un blocco reale, a una decisione dell'utente necessaria o a un conflitto non risolto.



### RL-06 · Modifiche sicure e non distruttive

Prima di modificare un file, recuperare la versione aggiornata da `main` e controllare eventuali cambiamenti concorrenti. Non sovrascrivere modifiche altrui: riconciliare il contenuto. Non alterare le fonti HTML native, le immagini originali o altri asset sorgente. Raggruppare modifiche coerenti e limitare l'ambito a quanto richiesto o necessario per correggere un difetto concreto.



### RL-07 · Fonti native e caricamento manuale

Per gli articoli con ReadingView nativo, il Reader deve risolvere prima il file HTML locale `issues/<n>/assets/<basename-di-source>`. Il campo `source` in `issues/<n>/reading.js` conserva l'URL originale esatto ed è esclusivamente il fallback se il file locale manca o non è raggiungibile. Non sostituire la fonte locale con un collegamento esterno e non ricostruire o correggere automaticamente l'URL di fallback. Il caricamento ordinario dei file nativi è manuale. È tuttavia autorizzata una sola procedura straordinaria, eseguita una tantum su richiesta esplicita dell'utente, per scaricare le fonti native dichiarate in `READINGVIEW_SOURCES.md` e nei rispettivi `reading.js`, estrarre esclusivamente gli HTML richiesti e caricarli nelle rispettive cartelle `issues/<n>/assets/`. La procedura esclude sempre gli issue 11–40, non crea pipeline o automazioni permanenti e non deve essere ripetuta automaticamente. Prima di ogni scrittura deve registrare l'elenco esatto dei file nuovi e non sovrascrivere asset preesistenti. Gli archivi scaricati e i log temporanei restano fuori dal repository. Per questa procedura una tantum è ammesso in root esclusivamente `import_readingviews_once.py`, unico importatore per tutti gli intervalli autorizzati. Deve includere ogni articolo che dichiari `source`, `sourceBytes` e `sourceCrc`, senza filtrare per `format`, così da coprire anche `interactive`, `mank` e formati equivalenti. Lo script è temporaneo, non è una pipeline né uno strumento di uso ordinario e va rimosso dal repository dopo la conclusione della procedura. In caso di errore, integrità non conforme o verifica incompleta, il rollback rimuove dal branch soltanto i file nuovi che non risultano contemporaneamente caricati e verificati byte/CRC32; ogni ReadingView nuovo già caricato e verificato deve rimanere nel branch anche se il processo complessivo fallisce. I file preesistenti restano sempre intatti. Eliminare i file temporanei locali al termine o dopo il rollback. Per ogni HTML mantenuto verificare byte length e CRC32 contro `sourceBytes` e `sourceCrc`. URL, file attesi e impronte sono catalogati in `READINGVIEW_SOURCES.md`.



### RL-08 · Divieti sulle fonti e sull'estrazione

Non eseguire nuovo OCR, non trascrivere scansioni o immagini e non usare repository o fork di terzi, Wayback o fonti non dichiarate. Non inventare contenuti mancanti: segnalare testo lacunoso o illeggibile. Per gli issue 11–40 non cercare fonti native inesistenti e non sostituire il testo già ricostruito con una nuova estrazione. Per il connettore MCP è inoltre vietato usare o generare corpus basati su OCR, scansioni, immagini, trascrizioni automatiche o indici generici che possano contenerne il risultato. Le sole fonti ammesse per MCP sono i file HTML ReadingView nativi dichiarati nei rispettivi reading.js, caricati localmente e verificati, e i testi editoriali già ricostruiti nel fork per gli issue 11–40 secondo RL-09. Non includere altre fonti o fascicoli privi di una di queste due basi autorizzate. Lo sviluppo MCP non può iniziare finché tutti i file HTML nativi previsti da READINGVIEW_SOURCES.md e dai reading.js non sono caricati, verificati byte/CRC32 e aperti correttamente nell'app Reader, e finché non è stata controllata la disponibilità dei testi 11–40.



### RL-09 · Testo indicizzato per gli issue 11–40

Per gli issue 11–40, che non dichiarano fonti native ReadingView, usare esclusivamente il testo già ricostruito nel fork: `assets/data/search/text/<n>.js`, `issues/<n>/reading.js` e, quando necessario, `scripts/reader-view/data/<n>.json`. Riutilizzare mapping, patch, confini dei paragrafi e associazioni figure/didascalie esistenti. Questa modalità è limitata agli issue 11–40.



### RL-10 · Completezza editoriale

Tradurre integralmente ogni testo editoriale: titoli, sottotitoli, firme, paragrafi, citazioni, elenchi, biografie, crediti e ogni altro testo leggibile appartenente all'articolo. Tradurre tutte le didascalie testuali. Procedere un fascicolo alla volta. Non dichiarare un fascicolo completo finché ogni articolo, pagina, blocco e didascalia non è stato confrontato con la fonte autorizzata.

La traduzione comprende anche i metadati visibili dell'interfaccia del fascicolo: titoli delle storie nella home e nella sidebar Contents/Stories, etichette della sidebar e parole chiave o voci correlate mostrate sotto ciascuna storia. Per ogni fascicolo aggiungere le forme italiane nei dati della home (`stories_it` in `assets/data/catalog.js`) e nei dati della sidebar (`title_it` in `issues/<n>/data.js`), mantenendo intatti i titoli originali inglesi. Nella pagina del fascicolo caricare `assets/js/issue-localization.js` subito dopo `data.js` e prima di `reader.js`, e caricare `assets/js/i18n.js` dopo la costruzione dell'interfaccia, aggiornandone la cache key: il primo applica i titoli italiani alla sidebar solo in modalità IT, il secondo localizza le etichette funzionali. Tradurre le etichette funzionali (per esempio «Stories», «Related» e «Companies») e le parole chiave descrittive quando hanno un equivalente italiano appropriato; mantenere invariati i nomi di persone, aziende, studi e marchi. Per i titoli di film, serie, libri e altre opere, usare la versione italiana ufficiale quando esiste, invece di conservare automaticamente il titolo originale. Nelle traduzioni dei titoli delle opere non usare mai il trattino lungo `–`: quando serve un trattino, usare esclusivamente quello breve `-` (trattino ordinario). Ogni volta che si traduce un titolo in questo modo, informare l'utente nel resoconto, indicando il titolo originale e la forma italiana scelta; l'avviso è obbligatorio ma non richiede una conferma preventiva. `Star Wars` costituisce un'eccezione esplicita: deve restare sempre `Star Wars`, mai «Guerre stellari». Per franchise e universi narrativi, valutare caso per caso: non tradurre automaticamente il nome del franchise, ma applicare la regola della versione italiana ufficiale ai singoli titoli delle opere. Prima di dichiarare concluso un fascicolo e impostarlo come `completed`/`verified` nel manifest, verificare in modalità italiana e inglese la home, tutti i titoli delle storie nella sidebar e le rispettive voci correlate; controllare che non restino frammenti di traduzione, forme inglesi non tradotte o alterazioni di nomi propri.



### RL-11 · Didascalie e integrità delle immagini

Le didascalie devono restare associate alle rispettive immagini nella posizione e nell'ordine originali. Nei record JSON usare il campo `captions`, non il testo editoriale. Non spostare didascalie tra figure o pagine. Immagini originali, URL, dimensioni, gruppi e asset devono restare inalterati.



### RL-12 · Flusso di verifica editoriale e Reader View

Durante la traduzione eseguire controlli statici e programmatici su contenuti, mapping e renderer. La verifica umana/browser si esegue una sola volta, dopo aver completato l'intero fascicolo, campionando tutte le tipologie di contenuto presenti. Controllare resa italiana, ordine, assenza di testo inglese duplicato, didascalie, figure e modalità inglese. Non introdurre controlli umani pagina per pagina. Se la verifica browser non è stata possibile, il fascicolo resta non verificato. Non dichiarare completato un fascicolo sulla sola base dei controlli statici.



### RL-13 · Manifest e stato delle traduzioni

`content/it/manifest.json` è la fonte tecnica autorevole per stato dei fascicoli, pagine tradotte e verifica. La copertura e lo stato preliminare devono essere sincronizzati dai record JSON effettivamente presenti tramite `python scripts/sync_translation_status.py --write`; il controllo `--check` deve essere eseguito nella pipeline Pages. Lo script ricava gli identificatori di pagina dai file validi, imposta `in_progress` quando esistono record e `not_started` quando non ne esistono, e ricalcola `completed_issues`. Non può mai assegnare `completed` o `verified: true`: il completamento richiede tutti i controlli editoriali e tecnici e la conferma esplicita dell'utente dopo la verifica umana/browser finale. Dopo tale conferma, aggiornare subito manifest, `verified: true` e `completed_issues`; non attendere una nuova richiesta. Il badge «Non Tradotto»/«Traduzione in corso» deriva dal manifest e cambia automaticamente; per i fascicoli completati e verificati il badge scompare automaticamente. La modalità inglese non mostra badge.



### RL-14 · Integrità e comportamento del Reader

Il renderer deve sostituire una sola volta i blocchi inglesi corrispondenti, mantenere ordine e confini dei paragrafi, usare heading/byline tradotti quando presenti e collocare ogni didascalia nella figura originale. Deve conservare i collegamenti HTTP(S), `mailto:` e gli schemi interni supportati (`ns://Page/`, `ns://Video/`, `reader://state/`), instradando questi ultimi al lettore invece di appiattirli in testo. Preservare immagini, asset, layout e comportamento della modalità inglese.



### RL-15 · Verifiche tecniche e cache

Validare JSON, riferimenti del manifest, mapping delle pagine, dipendenze e sintassi degli script modificati. Per modifiche al Reader View eseguire `python scripts/verify-reader-view.py` e i test Python pertinenti; per modifiche alla ricerca verificare risultati italiani e layout, senza alterare il percorso inglese quando non richiesto. I controlli statici non attestano il caricamento effettivo nel browser. Quando cambia uno script condiviso, aggiornare la query/cache key `reading-view.js?v=...` negli `issues/<n>/index.html` interessati, senza toccare fascicoli non coinvolti. Se lo switch scompare, controllare prima gli errori JavaScript di parsing in Console: un SyntaxError nel file condiviso impedisce l'esecuzione dell'intero modulo. Dopo la correzione, invalidare la cache degli indici interessati e verificare nel browser con aggiornamento forzato. Non modificare la logica di visibilità o l'integrazione dei controlli senza una causa riproducibile. Non inserire test browser automatizzati nella pipeline di pubblicazione GitHub Pages. Per RD-13, ammetterli esclusivamente in un workflow separato e su richiesta quando una verifica statica o un test isolato non può dimostrare un comportamento rilevante e il beneficio atteso supera chiaramente costi di installazione, esecuzione e manutenzione. Preferire prima analisi dirette del repository e test unitari/integration isolati; mantenere il browser automatizzato limitato agli archetipi e agli scenari realmente distinti. Non introdurre una matrice esaustiva né ripetere test invariati.



### RL-16 · Responsabilità documentali e fonte unica

Ogni informazione ha una sola sede autorevole. Prima di aggiungerla o modificarla, individuare la sede competente:
- `AGENTS.md`: regole permanenti e procedure obbligatorie; non contiene stato di avanzamento o cronologia.
- `ROADMAP.md`: attività aperte e future, priorità, sequenza, dipendenze, blocchi, criteri di completamento e registro permanente dei codici RD.
- `CHANGELOG.md`: eventi realmente avvenuti, modifiche introdotte, decisioni operative rilevanti, motivazioni e conseguenze.
- `content/it/manifest.json`: copertura tecnica, pagine tradotte e stato di verifica.
- `READINGVIEW_SOURCES.md`: fonti native, URL esatti, file attesi e impronte di integrità.
- `README.md`: presentazione, architettura e istruzioni generali d'uso.
- I README nelle sottocartelle: dettagli specifici dei rispettivi strumenti, formati o dati locali.
- Documenti di licenza e attribuzione: esclusivamente informazioni legali e di provenienza.

Negli altri documenti inserire soltanto rimandi, non copie. I documenti tecnici locali possono descrivere il funzionamento degli strumenti, ma non autorizzare procedure vietate o non approvate. Non spostare regole in ROADMAP, stato corrente in CHANGELOG o registri permanenti in AGENTS.



### RL-17 · Sincronizzazione ROADMAP/CHANGELOG

ROADMAP descrive soltanto il lavoro che resta da fare; CHANGELOG registra gli eventi effettivamente avvenuti senza duplicare schede, checklist o stato corrente. Quando un'attività viene completata o abbandonata, rimuoverla interamente dalla ROADMAP e registrare nel CHANGELOG esito, motivazione e conseguenze operative. Quando una modifica sostanziale cambia stato, priorità, sequenza, dipendenze, ambito o decisioni operative, aggiornare entrambi i documenti nella stessa operazione e nello stesso commit, ciascuno secondo la propria responsabilità. L'aggiunta di una nuova attività segue lo stesso criterio. Correzioni puramente editoriali o tipografiche che non cambiano significato o stato non richiedono un aggiornamento artificiale dell'altro documento. Non creare riferimenti di allineamento artificiali o commit documentali aggiuntivi.



### RL-18 · Codici e struttura della ROADMAP

Ogni regola usa un codice RL e ogni attività un codice RD. I codici RD sono permanenti, non si rinumerano e non si riutilizzano. Prima di assegnare un codice RD, consultare il registro permanente in fondo a `ROADMAP.md` e usare il numero successivo al massimo registrato. Alla chiusura o all'abbandono, aggiornare lo stato nel registro e rimuovere la scheda operativa dalla ROADMAP. Il registro deve essere l'ultima sezione del file e la tabella l'ultima riga; deve contenere esclusivamente codice e stato (attivo/ritirato), senza motivazioni, checklist o cronologia.

La ROADMAP inizia con legenda di priorità e stati e una tabella di riepilogo divisa in ADESSO, PROSSIMO e PIÙ AVANTI. La tabella riporta codice, attività, stato, priorità, quando, fascicolo/ambito e dipendenze. Ogni attività ha una sezione con motivo, stato, priorità, momento o condizione di esecuzione, ambito, dipendenze e checklist «Fatto quando» con esiti verificabili. Le priorità sono MASSIMA, ALTA, MEDIA, BASSA e MINIMA; gli stati sono DA FARE, IN CORSO, IN ATTESA, RIMANDATO e ABBANDONATO. IN CORSO si usa solo dopo l'avvio effettivo. ADESSO/PROSSIMO/PIÙ AVANTI indicano sequenza, non scadenze inventate.



### RL-19 · Revisione documentale e coerenza Markdown

Prima di modificare documenti, leggere le versioni aggiornate dei file direttamente interessati e mantenere coerenti le loro responsabilità secondo RL-16–RL-18. Per una modifica circoscritta, esaminare i file coinvolti e i rimandi direttamente pertinenti; non estendere il lavoro a un audit generale o a una riconciliazione storica se non richiesti o necessari a risolvere un conflitto concreto. Per un audit generale della documentazione, controllare l'intero inventario dei Markdown tracciati. Tutti i Markdown devono rispettare AGENTS: le guide locali descrivono dettagli tecnici specifici e rimandano alle regole generali senza copiarle. Se una guida descrive una capacità storica non autorizzata per il lavoro corrente, deve dichiararlo chiaramente. Non cancellare informazioni tecniche ancora utili. Usare date in italiano, titoli brevi, frasi dirette, terminologia coerente e una sola informazione per punto; evitare ripetizioni, formule vaghe e informazioni non verificabili.



### RL-20 · CHANGELOG: contenuto, timestamp e intestazione

CHANGELOG è destinato esclusivamente agli agenti che proseguiranno il progetto. Registra in modo conciso decisioni operative rilevanti, modifiche realmente introdotte, motivazioni e conseguenze sufficienti a evitare regressioni o ripetizioni; non è un resoconto per l'utente, non duplica la ROADMAP e non richiede una ricostruzione esaustiva della cronologia. Aggiornarlo dopo operazioni effettive su GitHub e quando una nuova decisione dell'utente cambia il modo di lavorare.

Prima di scrivere qualsiasi nuova voce, acquisire l'ora corrente tramite la sorgente `time` disponibile, che restituisce un timestamp ISO 8601 con offset locale. Convertire/riportare il valore nel fuso `Europe/Rome` e usare la data e l'ora effettive del momento dell'evento, in CET o CEST secondo la data. Non dedurre l'ora dal contesto, dall'orario del messaggio, da un valore precedente, dall'ora del commit o da un default. È vietato usare `19:00`, `00:00` o qualsiasi altra ora convenzionale come segnaposto. Se la sorgente dell'ora non è disponibile o non restituisce un valore interpretabile, non inventare il timestamp e non pubblicare la voce finché l'ora non è verificabile.

Le voci devono essere ordinate in modo strettamente decrescente: la più recente subito dopo l'intestazione permanente, le precedenti a seguire. Inserire ogni voce nella posizione cronologica corretta, mai semplicemente in coda. Quando si corregge una voce storica, usare un timestamp verificabile dai metadati del commit che ha introdotto l'evento o da un'altra fonte temporale autorevole; se l'ora storica non è ricostruibile, non inventarla e mantenere la sola data, collocandola dopo le voci con ora verificata dello stesso giorno. Non riordinare né alterare i contenuti della sezione `Cronologia precedente`.

Non riconciliare l'intera cronologia salvo richiesta esplicita, non raccogliere tutti i run CI, non inseguire hash mancanti e non creare controlli o commit aggiuntivi per mantenere il log formalmente completo. Non generare log automatici o report grezzi.

`CHANGELOG.md` deve mantenere in apertura, prima di ogni voce cronologica, il titolo `# CHANGELOG — Registro operativo per agenti` e il seguente paragrafo introduttivo, senza spostarli, riscriverli o rimuoverli:

> Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

Inserire ogni nuova voce soltanto dopo titolo e paragrafo.



### RL-21 · Commit e resoconto operativo

Raggruppare modifiche coerenti in commit atomici su `main`, senza force push. Prima del commit eseguire i controlli pertinenti ai file e al comportamento modificati; non introdurre verifiche superflue. Nel resoconto indicare file cambiati, attività completate, controlli effettivamente eseguiti, blocchi residui e hash del commit. Non dichiarare verifiche o risultati non effettuati.



### RL-22 · Registrazione progressiva dei test RD-13

Per tutta la durata di RD-13, ogni test browser superato e ogni nuova rilevazione valida devono essere registrati nella stessa operazione: aggiornare la ROADMAP con i risultati pertinenti alla baseline e lo stato delle verifiche ancora aperte; aggiornare il CHANGELOG con l'evento effettivamente avvenuto e le sue conseguenze operative. Quando l'utente fornisce il JSON integrale di una rilevazione valida, sia come allegato sia incollandolo direttamente nel messaggio (anche in un blocco di codice), acquisire il contenuto originale dalla conversazione e copiarlo senza alterazioni in un file `.json` sotto `docs/performance-baseline/`, con nome che identifichi data, scenario, fascicolo e condizioni (per esempio cache fredda/calda e desktop/mobile). Il testo incollato è una fonte equivalente all'allegato: non chiedere all'utente di creare o caricare un file quando il JSON integrale è già presente nella conversazione. Non ricostruire né riformattare il JSON: conservarne esattamente il testo ricevuto, quindi verificare che il file sia JSON valido e che il contenuto corrisponda integralmente al testo originale. Se il JSON è in un messaggio precedente, recuperarlo dalla cronologia della conversazione prima di concludere che non è disponibile; chiedere nuovamente il contenuto soltanto se la piattaforma non rende effettivamente accessibile il testo originale. Non archiviare rilevazioni non valide o ripetizioni non rappresentative; documentare nel CHANGELOG l'eventuale esclusione quando rilevante. Non modificare il codice dell'applicazione per il solo fatto di aver raccolto una misura. Applicare questa procedura a ogni test superato fino alla chiusura verificata di RD-13; dopo la chiusura non estenderla automaticamente ad altre attività.

## Codici storici ritirati — non riutilizzare

I seguenti identificatori erano già stati ritirati prima della rinumerazione e restano riservati: RL-22 (test browser Playwright e integrazione CI rimossi), RL-23 (controllo automatico di completezza/riconciliazione CHANGELOG rimosso), RL-24 (rapporti automatici GitHub Actions rimossi), RL-26 (regola duplicata sulla sincronizzazione documentale). Non reintrodurre tali procedure e non riutilizzare questi codici.

## Mappatura dei codici precedenti

Aggiornata il 22 dicembre 2026 alle ore 02:52 CET.

Per interpretare note, commit e riferimenti storici:
- precedente RL-29 → attuale RL-03
- precedente RL-02 → attuale RL-02
- precedente RL-03 → attuale RL-04
- precedente RL-04 → attuale RL-05
- precedente RL-01 → attuale RL-01
- precedente RL-19 → attuale RL-06
- precedente RL-05 → attuale RL-07
- precedente RL-07 → attuale RL-08
- precedente RL-06 → attuale RL-09
- precedente RL-08 → attuale RL-10
- precedente RL-09 → attuale RL-11
- precedente RL-10 → attuale RL-12
- precedente RL-11 → attuale RL-13
- precedente RL-12 → attuale RL-14
- precedente RL-13 → attuale RL-15
- precedenti RL-14, RL-15 e RL-28 → attuale RL-16
- precedente RL-17 → attuale RL-17
- precedente RL-16 → attuale RL-18
- precedenti RL-18 e RL-21 → attuale RL-19
- precedenti RL-25 e RL-27 → attuale RL-20
- precedente RL-20 → attuale RL-21

## Documenti di riferimento

- [ROADMAP.md](ROADMAP.md) — stato e lavoro da svolgere.
- [CHANGELOG.md](CHANGELOG.md) — attività completate e cronologia.
- [content/it/manifest.json](content/it/manifest.json) — copertura tecnica delle traduzioni.
- [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md) — fonti native e impronte di integrità.
- [README.md](README.md) — presentazione del progetto.


