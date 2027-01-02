# AGENTS.md — Regole per gli agenti

Aggiornato il 25 dicembre 2026. Questo è l'unico documento normativo del repository `espdav/cinefex-reader-ita`. Si applica a tutto il progetto. Le richieste esplicite dell'utente possono modificarne o derogarne le regole; ogni modifica permanente va recepita qui.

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
| RL-29 | 22 | Hosting gratuito, verifica preventiva e pilota prestazionale |
| RL-30 | 23 | Compatibilità con PWA Android datate e dispositivi a risorse limitate |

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

Prima di modificare un file, recuperare la versione aggiornata da `main` e controllare eventuali cambiamenti concorrenti. Non sovrascrivere modifiche altrui: riconciliare il contenuto. Non alterare le fonti HTML native, le immagini originali o altri asset sorgente. Raggruppare modifiche coerenti e limitare l'ambito a quanto richiesto o necessario per correggere un difetto concreto. Per l'agente RD-14, il lavoro di traduzione e i commit esterni (inclusi quelli RD-13 pubblicati tramite MCP) devono poter procedere in parallelo: il workflow si attiva sui push esterni a `main` soltanto se i gate di costo e privacy sono confermati; prima di pubblicare una traduzione deve fare fetch/rebase sull'ultimo `main` e ritentare il push rifiutato. Un conflitto di contenuto non risolvibile automaticamente non autorizza mai un force-push o la perdita del risultato: conservare il commit su un branch di recovery e segnalare il blocco. Le esecuzioni concorrenti non devono cancellare quella attiva; un'esecuzione pendente può assorbire più push perché riparte sempre dall'ultimo `main`.

La precedente configurazione GitHub Copilot e i relativi workflow sono ritirati: non usare Copilot CLI, Copilot Free o i relativi workflow per RD-14. Le variabili legacy COPILOT_ZERO_COST_CONFIRMED e COPILOT_PRIVACY_OPT_OUT_CONFIRMED non autorizzano né attivano alcun workflow.

Su decisione esplicita dell'utente del 25 dicembre 2026, Gemini 3.5 Flash-Lite (model ID gemini-3.5-flash-lite) è il provider autorizzato per RD-14, esclusivamente tramite Gemini Developer API Free Tier e il secret GitHub Actions GEMINI_API_KEY. Il progetto Google associato alla chiave deve restare sul Free Tier, senza Cloud Billing, prepagamenti, crediti, servizi a pagamento o overage; non aggiungere metodi di pagamento e non usare progetti con billing attivo. Il workflow non deve mai attivare o selezionare un tier a pagamento. L'attivazione live richiede inoltre le variabili repository CINEFEX_TRANSLATION_LIVE_ENABLED=true, GEMINI_ZERO_COST_CONFIRMED=true e GEMINI_PRIVACY_CONFIRMED=true; i due gate Gemini sono separati dalle vecchie variabili Cloudflare e devono essere confermati esplicitamente. Se il Free Tier non è disponibile, la chiave manca, il provider restituisce 403/429 o un errore 5xx diverso da 503, si raggiunge una quota, interrompere il run senza ulteriori chiamate; restano pubblicabili soltanto le pagine che hanno già superato entrambe le revisioni (RL-13). Una risposta non valida ferma soltanto la sua pagina, che si ritenta nel run successivo: l'agente prosegue con le altre e si interrompe dopo tre pagine consecutive non riuscite. Il revisore e il traduttore restituiscono le correzioni come elenco di blocchi numerati, mai riscrivendo la pagina: è il programma a inserirle, così nessuna risposta può cambiarne la struttura. I termini tecnici tradotti per errore si correggono nel loro blocco, senza ritradurre la pagina. Se la scheda preliminare di un articolo non è utilizzabile per 3 run, l'articolo si traduce senza scheda, con i titoli ufficiali verificati e con entrambe le revisioni. Su decisione dell'utente del 2 gennaio 2027, nessun controllo può fermare l'agente prima della traduzione: stato, pagine e fonti li verifica l'esecutore, e un fascicolo che non avanza di nessuna pagina in 12 run, per qualunque motivo diverso da quota, rete o indisponibilità di Gemini, cede il posto al successivo (RL-13); i test del codice girano in `translation-agent-dry-run.yml` quando il codice cambia, e non devono mai dipendere da quanto è avanzata la traduzione. Su decisione dell'utente dello stesso giorno, prima di pubblicare una modifica dell'agente la probabilità di arrivare al fascicolo 172 senza blocchi deve essere almeno del 97%. La prova deve durare pochi minuti: `scripts/simulate_translation_agent.py --worst --quick`, in cui ogni fascicolo fallisce sempre e la sequenza deve arrivare lo stesso in fondo; niente misure di ore né correzioni di un guasto alla volta. Dopo 3 run consecutive ferme nello stesso punto senza pubblicare nulla, il workflow apre un solo avviso su GitHub assegnato all'utente e lo chiude quando l'agente riprende. Su decisione esplicita dell'utente del 25 dicembre 2026, il solo HTTP 503 può attivare un recupero limitato: prima provare una volta l'endpoint Gemini Developer API OpenAI-compatible (`/v1beta/openai/chat/completions`) con lo stesso modello, la stessa chiave e lo stesso Free Tier; se anche questo restituisce 503, sono ammesse al massimo altre due chiamate complessive alternando i due endpoint. Applicare backoff crescente di 4,1, 8,2 e 12,3 secondi, rispettando comunque l'intervallo minimo di 4,1 secondi fra tutte le richieste. Il limite di 300 richieste per processo include ogni tentativo. Nessun retry per 403/429, nessun cambio modello/provider, nessun tier a pagamento e nessuna scrittura di una pagina prima che la sua traduzione, le due revisioni e i relativi controlli siano completati.

Le richieste Gemini sono seriali, con intervallo minimo di 4,1 secondi (massimo operativo inferiore a 15 richieste/minuto) e limite rigido di 300 richieste per processo/run; il provider applica inoltre i propri limiti Free Tier, che possono cambiare e non sono garantiti. Non superare i limiti correnti pubblicati da Google. Un 429 deve terminare immediatamente il run, senza una seconda chiamata nello stesso processo. Il workflow conserva il checkpoint e un cooldown tecnico nella cache Actions: il risveglio è affidato al Worker Cloudflare `cinefex-agent-clock`, che invia `workflow_dispatch` se non ci sono run attive e sono trascorsi almeno 55 minuti dall'ultima. Su decisione dell'utente del 26 dicembre 2026, `translation-agent-reserve.yml` fa da riserva: avvia l'agente solo se non ci sono run attive e non ne parte una da almeno due ore. In ogni caso nessuna richiesta Gemini parte prima della scadenza del cooldown. Il client rispetta `google.rpc.RetryInfo` e l'header `Retry-After`; se la risposta identifica una quota giornaliera RPD, attende il reset documentato a mezzanotte Pacific più cinque minuti; se non fornisce dettagli temporali, applica un backoff progressivo tra i run: 1, 2, 4, 8 e 11 ore, con tetto di 11 ore per i 429 non classificabili. Anche `workflow_dispatch` rispetta il cooldown. Il run successivo riparte dal fascicolo non completato. Il secret non deve essere letto, stampato, esposto nel repository o inserito in chat. Il prompt, il testo sorgente, le traduzioni e le risposte del revisore non devono comparire nei log o nei report Actions. È ammesso soltanto un report tecnico privo di contenuti editoriali.

Per il trattamento dei dati, Gemini viene usato esclusivamente nel backend batch privato di GitHub Actions per elaborare le fonti editoriali pubbliche già autorizzate dal progetto. Il sito GitHub Pages pubblica soltanto contenuti statici pre-generati: non espone l'API Gemini, la chiave o funzionalità che consentano agli utenti del sito di invocare il modello. Per gli utenti nello Spazio economico europeo si applicano ai servizi gratuiti le condizioni di trattamento dei dati previste per i servizi a pagamento, come specificato nelle Gemini API Additional Terms; non inviare dati personali, sensibili o riservati. Se cambiano le condizioni, la disponibilità regionale, la classificazione del servizio o la possibilità di restare interamente nel Free Tier, sospendere RD-14 e richiedere una nuova valutazione.
### RL-07 · Fonti native e caricamento manuale

Per gli articoli con ReadingView nativo, il Reader deve risolvere prima il file HTML locale `issues/<n>/assets/<basename-di-source>`. Il campo `source` in `issues/<n>/reading.js` conserva l'URL originale esatto ed è esclusivamente il fallback se il file locale manca o non è raggiungibile. Non sostituire la fonte locale con un collegamento esterno e non ricostruire o correggere automaticamente l'URL di fallback. Il caricamento ordinario dei file nativi è manuale. È tuttavia autorizzata una sola procedura straordinaria, eseguita una tantum su richiesta esplicita dell'utente, per scaricare le fonti native dichiarate in `READINGVIEW_SOURCES.md` e nei rispettivi `reading.js`, estrarre esclusivamente gli HTML richiesti e caricarli nelle rispettive cartelle `issues/<n>/assets/`. La procedura esclude sempre gli issue 11–40, non crea pipeline o automazioni permanenti e non deve essere ripetuta automaticamente. Prima di ogni scrittura deve registrare l'elenco esatto dei file nuovi e non sovrascrivere asset preesistenti. Gli archivi scaricati e i log temporanei restano fuori dal repository. Per questa procedura una tantum è ammesso in root esclusivamente `import_readingviews_once.py`, unico importatore per tutti gli intervalli autorizzati. Deve includere ogni articolo che dichiari `source`, `sourceBytes` e `sourceCrc`, senza filtrare per `format`, così da coprire anche `interactive`, `mank` e formati equivalenti. Lo script è temporaneo, non è una pipeline né uno strumento di uso ordinario e va rimosso dal repository dopo la conclusione della procedura. In caso di errore, integrità non conforme o verifica incompleta, il rollback rimuove dal branch soltanto i file nuovi che non risultano contemporaneamente caricati e verificati byte/CRC32; ogni ReadingView nuovo già caricato e verificato deve rimanere nel branch anche se il processo complessivo fallisce. I file preesistenti restano sempre intatti. Eliminare i file temporanei locali al termine o dopo il rollback. Per ogni HTML mantenuto verificare byte length e CRC32 contro `sourceBytes` e `sourceCrc`. URL, file attesi e impronte sono catalogati in `READINGVIEW_SOURCES.md`.



### RL-08 · Divieti sulle fonti e sull'estrazione

Non eseguire nuovo OCR, non trascrivere scansioni o immagini e non usare repository o fork di terzi, Wayback o fonti non dichiarate. Non inventare contenuti mancanti: segnalare testo lacunoso o illeggibile. Per gli issue 11–40 non cercare fonti native inesistenti e non sostituire il testo già ricostruito con una nuova estrazione. Per il connettore MCP è inoltre vietato usare o generare corpus basati su OCR, scansioni, immagini, trascrizioni automatiche o indici generici che possano contenerne il risultato. Le sole fonti ammesse per MCP sono i file HTML ReadingView nativi dichiarati nei rispettivi reading.js, caricati localmente e verificati, e i testi editoriali già ricostruiti nel fork per gli issue 11–40 secondo RL-09. Non includere altre fonti o fascicoli privi di una di queste due basi autorizzate. Lo sviluppo MCP non può iniziare finché tutti i file HTML nativi previsti da READINGVIEW_SOURCES.md e dai reading.js non sono caricati, verificati byte/CRC32 e aperti correttamente nell'app Reader, e finché non è stata controllata la disponibilità dei testi 11–40.



### RL-09 · Testo indicizzato per gli issue 11–40

Per gli issue 11–40, che non dichiarano fonti native ReadingView, usare esclusivamente il testo già ricostruito nel fork: `assets/data/search/text/<n>.js`, `issues/<n>/reading.js` e, quando necessario, `scripts/reader-view/data/<n>.json`. Riutilizzare mapping, patch, confini dei paragrafi e associazioni figure/didascalie esistenti. Questa modalità è limitata agli issue 11–40. Su autorizzazione esplicita dell'utente del 26 dicembre 2026 vale anche per i quattro articoli `indexed` degli issue 55 (articoli 11 e 12), 70 (articolo 1) e 113 (articolo 1), privi di fonte nativa: si usa soltanto il testo già ricostruito nel repository, senza nuovo OCR. I loro file nativi, caricati dall'utente lo stesso giorno, restano intatti ma non si usano: i due del 55 sono vuoti, quello del 70 ha perso 524 segni di punteggiatura e quello del 113 contiene due stesure della stessa intervista. Il testo già salvato è quello stampato ed è completo. Gli altri articoli di questi fascicoli restano sulle fonti native. L'autorizzazione riguarda le traduzioni e non estende le fonti MCP (RL-08).



### RL-10 · Completezza editoriale

Tradurre integralmente ogni testo editoriale: titoli, sottotitoli, firme, paragrafi, citazioni, elenchi, biografie, crediti e ogni altro testo leggibile appartenente all'articolo. Applicare a ogni fascicolo 3–172 il metodo editoriale standard e l'autovalutazione iterativa descritti nella sezione «Metodo editoriale standard e autovalutazione iterativa». Tradurre tutte le didascalie testuali. Procedere un fascicolo alla volta, completando integralmente la produzione traduttiva di quello corrente prima di iniziare il successivo. Il flag tecnico `translation_complete: true` attesta che tutti i contenuti richiesti sono stati tradotti, hanno superato l'autovalutazione editoriale iterativa e i controlli statici/programmatici; non equivale al completamento editoriale verificato. Non dichiarare un fascicolo completo finché ogni articolo, pagina, blocco e didascalia non è stato confrontato con la fonte autorizzata.

La traduzione comprende anche i metadati visibili dell'interfaccia del fascicolo: i termini tecnici VFX consolidati (per esempio `mocap`, `motion capture`, `VFX`, `CGI`, `compositing`, `matte painting` e `matchmoving`) restano in inglese in paragrafi, titoli, didascalie, biografie, crediti e voci correlate; non usare calchi come «cattura movimento». Su decisione dell'utente del 27 dicembre 2026 restano in inglese anche `CG`, `bluescreen`, `greenscreen` e `matte painter`, con le varianti e i plurali dei termini già protetti; «rendering» dipende dal contesto: in inglese per il calcolo delle immagini, «disegno» quando significa disegno. «Matte» da solo non è un termine protetto; «maschera» e «mascherino» sono corretti. Comprende inoltre i titoli delle storie nella home e nella sidebar Contents/Stories, etichette della sidebar e parole chiave o voci correlate mostrate sotto ciascuna storia. Per ogni fascicolo aggiungere le forme italiane nei dati della home (`stories_it` in `assets/data/catalog.js`) e nei dati della sidebar (`title_it` in `issues/<n>/data.js`), mantenendo intatti i titoli originali inglesi. Nella pagina del fascicolo caricare `assets/js/issue-localization.js` subito dopo `data.js` e prima di `reader.js`, e caricare `assets/js/i18n.js` dopo la costruzione dell'interfaccia, aggiornandone la cache key: il primo applica i titoli italiani alla sidebar solo in modalità IT, il secondo localizza le etichette funzionali. Tradurre le etichette funzionali (per esempio «Stories», «Related» e «Companies») e le parole chiave descrittive quando hanno un equivalente italiano appropriato; mantenere invariati i nomi di persone, aziende, studi e marchi. Per i titoli di film, serie, libri e altre opere, usare la versione italiana ufficiale quando esiste, invece di conservare automaticamente il titolo originale. Nelle traduzioni dei titoli delle opere non usare mai il trattino lungo `–`: quando serve un trattino, usare esclusivamente quello breve `-` (trattino ordinario). Ogni volta che si traduce un titolo in questo modo, informare l'utente nel resoconto, indicando il titolo originale e la forma italiana scelta; l'avviso è obbligatorio ma non richiede una conferma preventiva. Su decisione dell'utente del 26 dicembre 2026, i titoli degli articoli, della sidebar e della home devono essere in italiano prima di assegnare `translation_complete`, cioè prima che sparisca il badge «Traduzione in corso»: un titolo rimasto in inglese non si accetta mai. I titoli ufficiali verificati stanno in `scripts/official_titles_it.json`, che prevale sulla memoria del modello; restano invariati solo i nomi propri, le opere che in Italia mantengono il titolo originale e, su decisione dell'utente del 27 dicembre 2026, i titoli formati soltanto da termini tecnici VFX (per esempio «Computer imaging»), che restano in inglese. I termini riconosciuti sono `VFX_TERMS` in `scripts/translation_prompt.py` e `technical_terms` in `scripts/official_titles_it.json`; se un titolo contiene anche altre parole, queste vanno tradotte. `Star Wars` costituisce un'eccezione esplicita: deve restare sempre `Star Wars`, mai «Guerre stellari». Per franchise e universi narrativi, valutare caso per caso: non tradurre automaticamente il nome del franchise, ma applicare la regola della versione italiana ufficiale ai singoli titoli delle opere. Prima di dichiarare concluso un fascicolo e impostarlo come `completed`/`verified` nel manifest, verificare in modalità italiana e inglese la home, tutti i titoli delle storie nella sidebar e le rispettive voci correlate; controllare che non restino frammenti di traduzione, forme inglesi non tradotte o alterazioni di nomi propri.





### Metodo editoriale standard e autovalutazione iterativa

Il metodo sperimentato sul fascicolo 3 costituisce la base editoriale comune per tutti i fascicoli 1–172. Non è subordinato a una preventiva approvazione umana: si applica progressivamente a ogni fascicolo e viene perfezionato sulla base dell'autovalutazione prima di certificare la produzione traduttiva. La verifica umana/browser resta una verifica separata del Reader e non è un gate per adottare il metodo, per proseguire al fascicolo successivo o per impostare `translation_complete`.

Il metodo comprende obbligatoriamente:
1. traduzione integrale e fedele di ogni unità editoriale e didascalia dalla sola fonte autorizzata, senza riassunti, omissioni, aggiunte o inferenze;
2. confronto bilingue puntuale tra fonte e traduzione per rilevare omissioni, aggiunte, alterazioni di senso, numeri, nomi, citazioni, riferimenti e relazioni logiche;
3. revisione monolingue dell'italiano per naturalezza, scorrevolezza, grammatica, sintassi, lessico, registro e coerenza stilistica;
4. controllo della terminologia VFX, dei nomi propri, dei titoli delle opere e della coerenza terminologica tra le parti dello stesso fascicolo;
5. controllo separato di titoli, sottotitoli, biografie, crediti, footer, parole chiave e didascalie, preservandone struttura, ordine e associazione alle immagini;
6. verifica strutturale e tecnica dei record, dei mapping, dei blocchi, delle pagine e del manifest.

Per garantire la coerenza del punto 4, prima di tradurne le pagine l'agente legge per intero ogni articolo dalla fonte autorizzata e ne ricava una scheda (argomento, tono, persone, opere, termini ricorrenti), usata nella traduzione e nella revisione bilingue di tutte le sue pagine. La scheda serve solo a capire e a mantenere gli stessi termini: non è una fonte e non autorizza aggiunte. La revisione monolingue resta sul solo italiano.

**Autovalutazione obbligatoria e iterativa.** Ogni unità tradotta deve essere sottoposta a un passaggio di revisione distinto dalla generazione iniziale, con ruolo di revisore editoriale. Il revisore confronta nuovamente originale e traduzione e restituisce un esito strutturato, non una semplice dichiarazione generica di qualità. Valuta da 1 a 5 almeno: completezza; fedeltà semantica e fattuale; naturalezza e correttezza dell'italiano; rispetto di tono e registro; terminologia e nomi propri; coerenza interna; precisione di numeri, misure e citazioni; correttezza strutturale e delle didascalie. L'esito supera il gate soltanto se ogni dimensione raggiunge almeno 4/5, non rimangono errori critici e il revisore non segnala omissioni, aggiunte o incertezze fattuali. Un punteggio medio non può compensare una dimensione insufficiente.

Se il gate non è superato, il revisore deve indicare puntualmente i problemi e produrre una versione corretta; la versione corretta viene sottoposta a una nuova autovalutazione indipendente dalla generazione/revisione precedente. Ripetere il ciclo modifica → nuova valutazione finché tutti i criteri sono superati. Non abbassare la soglia per rispettare tempi, quota o numero di tentativi. Se una risposta è malformata, non verificabile o la quota/provider si esaurisce, non certificare né pubblicare l'unità: conservare i checkpoint validi e riprendere il ciclo quando il servizio torna disponibile. Non registrare prompt, testo sorgente o traduzioni nei log.

L'agente può assegnare `translation_complete: true` soltanto quando tutte le unità editoriali, didascalie e metadati richiesti del fascicolo hanno superato sia l'autovalutazione editoriale iterativa sia i controlli statici/programmatici. L'autovalutazione non assegna `verified` e non modifica `status: completed`: questi restano subordinati alla verifica Reader e alla conferma esplicita dell'utente previste da RL-12 e RL-13. Dopo aver completato la sequenza produttiva 3–172, RD-14 deve riesaminare retroattivamente gli issue 1 e 2, già tradotti, usando `editorial_review_complete` nel manifest come checkpoint separato. Questa retro-review non blocca né ritarda la sequenza 3–172: il planner seleziona sempre prima il successivo issue produttivo non completo e passa agli issue 1–2 soltanto quando tutti i 3–172 hanno `translation_complete: true`. Se la revisione non cambia contenuti o metadati, conservare `verified: true` e `status: completed`; se corregge anche un solo contenuto, impostare `verified: false` e `status: in_progress`, richiedendo una nuova verifica Reader e conferma esplicita. Se un record esistente non ha una corrispondenza nella fonte autorizzata, bloccare soltanto la retro-review interessata: non usare OCR, indici derivati da OCR o fonti non ammesse per completarla. Nell'implementazione live RD-14, `execute_issue` deve ricevere un revisore esplicito: ogni record pagina (nuovo o già presente, inclusi heading, byline, paragrafi, didascalie e footer) e l'insieme dei metadati (titoli storia/articolo e voci correlate) devono superare due passaggi distinti e iterativi: revisione bilingue sulla fonte autorizzata e revisione monolingue del solo italiano prima di costruire le modifiche e assegnare `translation_complete`. L'esecuzione live senza revisore deve fallire senza scritture.


### RL-11 · Didascalie e integrità delle immagini

Le didascalie devono restare associate alle rispettive immagini nella posizione e nell'ordine originali. Nei record JSON usare il campo `captions`, non il testo editoriale. Non spostare didascalie tra figure o pagine. Immagini originali, URL, dimensioni, gruppi e asset devono restare inalterati.



### RL-12 · Flusso di verifica editoriale e Reader View

Durante la traduzione eseguire controlli statici e programmatici su contenuti, mapping e renderer. La verifica umana/browser si esegue una sola volta per fascicolo, dopo aver completato l'intero fascicolo, campionando tutte le tipologie di contenuto presenti. Controllare resa italiana, ordine, assenza di testo inglese duplicato, didascalie, figure e modalità inglese. Non introdurre controlli umani pagina per pagina. La verifica Reader può essere eseguita appena è comodo all'utente, anche mentre l'agente traduce fascicoli successivi o dopo che tutti i 172 fascicoli sono stati tradotti: non è una dipendenza né un gate di avanzamento dell'agente. Se la verifica browser non è stata possibile, il fascicolo resta non verificato; ciò non impedisce di proseguire con il fascicolo numericamente successivo una volta completata la produzione traduttiva e i relativi controlli automatici. Non dichiarare completato un fascicolo sulla sola base dei controlli statici.



### RL-13 · Manifest e stato delle traduzioni

`content/it/manifest.json` è la fonte tecnica autorevole per stato dei fascicoli, pagine tradotte, produzione traduttiva e verifica Reader. Ogni issue contiene `translation_complete` (booleano) separato da `verified` (booleano). `translation_complete: true` viene assegnato dall'agente soltanto dopo aver tradotto integralmente tutti gli articoli, le pagine, i blocchi, le didascalie e i metadati richiesti e aver superato l'autovalutazione editoriale iterativa e i controlli statici/programmatici; non richiede verifica umana/browser e autorizza l'agente a passare subito al fascicolo numericamente successivo. La sequenza 3–172 dipende esclusivamente da `translation_complete`, mai da `verified`, dallo stato `completed` o da una conferma Reader. L'agente non deve attendere l'utente tra fascicoli, salvo richiesta esplicita di pausa o un blocco tecnico/economico reale. Su decisione dell'utente del 26 dicembre 2026, una pagina che fallisce per 5 run resta in sospeso: quando tutte le altre pagine e i metadati sono completi, l'agente la registra in `pending_pages` nel manifest e passa al fascicolo successivo. Il fascicolo resta `translation_complete: false`, ma vale come concluso per la sequenza e per le fasi RD-05/RD-07 (RL-17). Le pagine in sospeso si ritentano dopo il fascicolo 172; dal decimo tentativo non trattengono più la retro-review degli issue 1–2. Soglie e revisioni non cambiano. Con più di 3 pagine in questo stato l'agente insiste, ma non si ferma: se un fascicolo non avanza di nessuna pagina in 12 run, per qualunque motivo, pubblica ciò che è pronto, mette in sospeso il resto e passa al successivo. Lo stesso vale per titoli e voci correlate: se dopo 5 run non superano i controlli, le pagine restano pubblicate, l'agente registra `pending_titles` nel manifest e passa al fascicolo successivo. I titoli restano quelli originali, il fascicolo resta `translation_complete: false` con il badge «Traduzione in corso» e i titoli si ritentano dopo il fascicolo 172. La verifica Reader non è richiesta per adottare il metodo editoriale o per superare la sua autovalutazione; può essere svolta in qualsiasi momento, anche in parallelo alle traduzioni o dopo il fascicolo 172. Soltanto dopo la verifica umana/browser e la conferma esplicita dell'utente impostare `verified: true` e `status: completed`; questa conferma non sblocca né condiziona la sequenza di traduzione. La copertura e lo stato preliminare devono essere sincronizzati dai record JSON effettivamente presenti tramite `python scripts/sync_translation_status.py --write`; il controllo `--check` deve essere eseguito nella pipeline Pages. Lo script ricava gli identificatori di pagina dai file validi, imposta `in_progress` soltanto quando esiste almeno un record pubblicato, `not_started` negli altri casi, preserva `translation_complete` senza inferirlo dalla sola presenza di file e ricalcola `completed_issues`, che conta soltanto i fascicoli verificati. Non può assegnare `translation_complete: true`, `completed` o `verified: true` autonomamente: il primo richiede il completamento integrale della produzione traduttiva e i controlli dell'agente; gli ultimi due richiedono la conferma esplicita dell'utente dopo la verifica Reader. Dopo tale conferma, aggiornare subito manifest, `verified: true` e `completed_issues`; non attendere una nuova richiesta. Su decisione dell'utente del 26 dicembre 2026, per gli issue 3–172 l'agente pubblica a ogni run le pagine che hanno superato entrambe le revisioni, anche se il fascicolo non è finito o il run si interrompe: `translation_complete` resta `false` e metadati, titoli e certificazione arrivano solo a fascicolo completo. La retro-review degli issue 1–2 si pubblica soltanto intera. «Traduzione in corso» compare quindi solo se almeno una pagina tradotta è leggibile nel Reader. Il badge «Non Tradotto»/«Traduzione in corso» deriva dallo stato e dalla copertura del manifest; la modalità inglese non mostra badge.



### RL-14 · Integrità e comportamento del Reader

Il renderer deve sostituire una sola volta i blocchi inglesi corrispondenti, mantenere ordine e confini dei paragrafi, usare heading/byline tradotti quando presenti e collocare ogni didascalia nella figura originale. Deve conservare i collegamenti HTTP(S), `mailto:` e gli schemi interni supportati (`ns://Page/`, `ns://Video/`, `reader://state/`), instradando questi ultimi al lettore invece di appiattirli in testo. Preservare immagini, asset, layout e comportamento della modalità inglese.

La modalità offline della PWA è indipendente sia dalla cartella «File locali» sia dal download automatico RD-13: deve funzionare in entrambe le configurazioni e anche senza nessuna delle due. La shell completa del Reader, la navigazione, la UI EN/IT, tutti i testi dei fascicoli in Reading Mode e i font necessari alla loro corretta resa (compresi font dell'interfaccia) devono essere predisposti e disponibili offline tramite il sistema RD-15, senza dipendere dalla cartella locale o dai download automatici. Con una cartella locale configurata e autorizzata, il Reader deve usare i contenuti e gli asset presenti in quella cartella per rendere consultabili tutti i fascicoli coperti dai suoi dati, senza attese di caricamento dovute a download remoti; la disponibilità effettiva dipende dalla completezza della cartella e dai permessi concessi. Senza cartella locale, l'interfaccia e tutti i testi restano comunque disponibili offline in Reading Mode; immagini e video sono disponibili soltanto se già presenti nella cartella locale o se scaricati tramite i rispettivi meccanismi esistenti. RD-15 non deve avviare o richiedere RD-13, né alterarne scheduler, cache, controlli o API. La cache offline dei testi/font applicativi è autonoma e non deve duplicare o confondere lo stato dei download media. Su decisione dell'utente del 2 gennaio 2027 la modalità offline vale per tutto il Reader: home, Sfoglia, Cerca e fascicoli 1–172, prototipo compreso, con un solo Service Worker (`offline-sw.js`). È attiva dalla prima visita; con dati mobili o risparmio dati, se il browser lo segnala, aspetta il Wi-Fi o il pulsante «Scarica adesso». La copia si aggiorna al massimo una volta al giorno. Si governa dalla sezione «Modalità offline» delle informazioni, posta prima di «Visualizzazione predefinita», con descrizione sopra e pulsante «Disattiva modalità offline» / «Attiva modalità offline», nello stile di «File locali».



### RL-15 · Verifiche tecniche e cache

Validare JSON, riferimenti del manifest, mapping delle pagine, dipendenze e sintassi degli script modificati. Per modifiche al Reader View eseguire `python scripts/verify-reader-view.py` e i test Python pertinenti; per modifiche alla ricerca verificare risultati italiani e layout, senza alterare il percorso inglese quando non richiesto. I controlli statici non attestano il caricamento effettivo nel browser. Quando cambia uno script condiviso, aggiornare la query/cache key `reading-view.js?v=...` negli `issues/<n>/index.html` interessati, senza toccare fascicoli non coinvolti. Se lo switch scompare, controllare prima gli errori JavaScript di parsing in Console: un SyntaxError nel file condiviso impedisce l'esecuzione dell'intero modulo. Dopo la correzione, invalidare la cache degli indici interessati e verificare nel browser con aggiornamento forzato. Non modificare la logica di visibilità o l'integrazione dei controlli senza una causa riproducibile. Non introdurre Playwright o test browser automatizzati nella pipeline.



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

ROADMAP descrive soltanto il lavoro che resta da fare; CHANGELOG registra gli eventi effettivamente avvenuti senza duplicare schede, checklist o stato corrente. Quando un'attività viene completata o abbandonata, rimuoverla interamente dalla ROADMAP e registrare nel CHANGELOG esito, motivazione e conseguenze operative. Per la sequenza editoriale RD-14, il planner deve rispettare RD-03 → RD-05 → RD-07: RD-03 è il prerequisito metodologico, RD-05 copre gli issue 4–10 e RD-07 gli issue 11–172. Un errore di forma nei documenti è soltanto un avviso e non ferma l'agente: l'ordine dei fascicoli dipende dal manifest. Il completamento di RD-05 o RD-07 è determinato esclusivamente da `translation_complete: true` per tutti gli issue del rispettivo intervallo; nello stesso commit il workflow rimuove la scheda e la riga di riepilogo, ritira il codice nel registro, attiva la fase successiva quando prevista e registra l'evento nel CHANGELOG. Non anticipare una fase in base al solo numero dell'issue corrente. Quando una modifica sostanziale cambia stato, priorità, sequenza, dipendenze, ambito o decisioni operative, aggiornare entrambi i documenti nella stessa operazione e nello stesso commit, ciascuno secondo la propria responsabilità. L'aggiunta di una nuova attività segue lo stesso criterio. Correzioni puramente editoriali o tipografiche che non cambiano significato o stato non richiedono un aggiornamento artificiale dell'altro documento. Non creare riferimenti di allineamento artificiali o commit documentali aggiuntivi.



### RL-18 · Codici e struttura della ROADMAP

Ogni regola usa un codice RL e ogni attività un codice RD. I codici RD sono permanenti, non si rinumerano e non si riutilizzano. Prima di assegnare un codice RD, consultare il registro permanente in fondo a `ROADMAP.md` e usare il numero successivo al massimo registrato. Alla chiusura o all'abbandono, aggiornare lo stato nel registro e rimuovere la scheda operativa dalla ROADMAP. Il registro deve essere l'ultima sezione del file e la tabella l'ultima riga; deve contenere esclusivamente codice e stato (attivo/ritirato), senza motivazioni, checklist o cronologia.

La ROADMAP inizia con legenda di priorità e stati e una tabella di riepilogo divisa in ADESSO, PROSSIMO e PIÙ AVANTI. La tabella riporta codice, attività, stato, priorità, quando, fascicolo/ambito e dipendenze. Ogni attività ha una sezione con motivo, stato, priorità, momento o condizione di esecuzione, ambito, dipendenze e checklist «Fatto quando» con esiti verificabili. Le priorità sono MASSIMA, ALTA, MEDIA, BASSA e MINIMA; gli stati sono DA FARE, IN CORSO, IN ATTESA, RIMANDATO e ABBANDONATO. IN CORSO si usa solo dopo l'avvio effettivo. ADESSO/PROSSIMO/PIÙ AVANTI indicano sequenza, non scadenze inventate.



### RL-19 · Revisione documentale e coerenza Markdown

Prima di modificare documenti, leggere le versioni aggiornate dei file direttamente interessati e mantenere coerenti le loro responsabilità secondo RL-16–RL-18. Per una modifica circoscritta, esaminare i file coinvolti e i rimandi direttamente pertinenti; non estendere il lavoro a un audit generale o a una riconciliazione storica se non richiesti o necessari a risolvere un conflitto concreto. Per un audit generale della documentazione, controllare l'intero inventario dei Markdown tracciati. Tutti i Markdown devono rispettare AGENTS: le guide locali descrivono dettagli tecnici specifici e rimandano alle regole generali senza copiarle. Se una guida descrive una capacità storica non autorizzata per il lavoro corrente, deve dichiararlo chiaramente. Non cancellare informazioni tecniche ancora utili. Usare date in italiano, titoli brevi, frasi dirette, terminologia coerente e una sola informazione per punto; evitare ripetizioni, formule vaghe e informazioni non verificabili.



### RL-20 · CHANGELOG: contenuto, timestamp e intestazione

CHANGELOG è destinato esclusivamente agli agenti che proseguiranno il progetto. Registra in modo conciso decisioni operative rilevanti, modifiche realmente introdotte, motivazioni e conseguenze sufficienti a evitare regressioni o ripetizioni; non è un resoconto per l'utente, non duplica la ROADMAP e non richiede una ricostruzione esaustiva della cronologia. Aggiornarlo dopo operazioni effettive su GitHub e quando una nuova decisione dell'utente cambia il modo di lavorare.

Prima di scrivere qualsiasi nuova voce, acquisire un timestamp attendibile del momento dell'evento. Nelle conversazioni ChatGPT usare preferibilmente la sorgente `time`, che restituisce un timestamp ISO 8601 con offset locale. Per le esecuzioni autonome su GitHub Actions, è autorizzato in alternativa l'orologio UTC del runner, a condizione che il workflow verifichi prima della scrittura che la sincronizzazione dell'orologio di sistema risulti attiva (per esempio, su runner Ubuntu, `timedatectl show -p NTPSynchronized --value` deve restituire `yes`). Se la verifica non è disponibile, restituisce un esito negativo o non interpretabile, la voce non va scritta. Su decisione dell'utente del 26 dicembre 2026, un problema in CHANGELOG o ROADMAP è solo un avviso della run: non ferma mai la pubblicazione di contenuti che hanno superato le due revisioni. Convertire il timestamp verificato nel fuso `Europe/Rome` e riportarlo in CET o CEST secondo la data. Non dedurre l'ora dal contesto, dall'orario del messaggio, da un valore precedente, dall'ora del commit o da un default. È vietato usare `19:00`, `00:00` o qualsiasi altra ora convenzionale come segnaposto.

Le voci devono essere ordinate in modo strettamente decrescente: la più recente subito dopo l'intestazione permanente, le precedenti a seguire. Inserire ogni voce nella posizione cronologica corretta, mai semplicemente in coda. Quando si corregge una voce storica, usare un timestamp verificabile dai metadati del commit che ha introdotto l'evento o da un'altra fonte temporale autorevole; se l'ora storica non è ricostruibile, non inventarla e mantenere la sola data, collocandola dopo le voci con ora verificata dello stesso giorno. Non riordinare né alterare i contenuti della sezione `Cronologia precedente`.

Non riconciliare l'intera cronologia salvo richiesta esplicita, non raccogliere tutti i run CI, non inseguire hash mancanti e non creare controlli o commit aggiuntivi per mantenere il log formalmente completo. Non generare log automatici o report grezzi.

`CHANGELOG.md` deve mantenere in apertura, prima di ogni voce cronologica, il titolo `# CHANGELOG — Registro operativo per agenti` e il seguente paragrafo introduttivo, senza spostarli, riscriverli o rimuoverli:

> Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

Inserire ogni nuova voce soltanto dopo titolo e paragrafo.



### RL-21 · Commit e resoconto operativo

Raggruppare modifiche coerenti in commit atomici su `main`, senza force push. Prima del commit eseguire i controlli pertinenti ai file e al comportamento modificati; non introdurre verifiche superflue. Nel resoconto indicare file cambiati, attività completate, controlli effettivamente eseguiti, blocchi residui e hash del commit. Non dichiarare verifiche o risultati non effettuati.



### RL-30 · Compatibilità PWA Android datate e dispositivi a risorse limitate

La compatibilità mobile è un requisito architetturale, ma le verifiche devono essere proporzionate al rischio e svolte una sola volta per fase. Il Reader deve continuare a funzionare anche quando il downloader o un'API opzionale non sono disponibili.

Il percorso principale del Reader ha sempre priorità. Il downloader usa concorrenza iniziale pari a uno, code limitate, pause/yield e buffering limitato; non carica archivi o cataloghi binari in RAM, non accumula Blob/ArrayBuffer e non conserva bitmap decodificate. Una risorsa è disponibile solo dopo trasferimento completo, verifica e commit atomico dei dati e metadati. In caso di quota insufficiente, errore o API mancante, il downloader si arresta in modo sicuro e il Reader usa il percorso remoto legacy.

Applicare verifiche progressive, senza ripetere test già superati:
- Prima del prototipo isolato bastano i controlli statici e programmatici pertinenti e le evidenze reali già raccolte. Non ripetere diagnostiche CORS, test IndexedDB, inventari o misurazioni che non siano stati modificati dal codice.
- Prima di abilitare il download globale, eseguire una sola verifica manuale consolidata su due dispositivi Android reali già individuati: uno datato (Lenovo TB-8705F) e uno recente (Pixel 10a). Nella stessa sessione verificare apertura e navigazione Reader, immagini/font, un pilota limitato, pausa/ripresa, chiusura/riapertura, disponibilità offline delle risorse completate e fallback. Non reinstallare la PWA se è già presente. Non chiedere rilevazioni manuali di RAM libera o spazio fisico se non cambiano la decisione tecnica: usare le stime Storage API e gestire gli errori reali di quota.
- Verificare programmaticamente sintassi, manifest, limiti di concorrenza, integrità, atomicità, ripresa e fallback. Controllare il diff per garantire che il percorso video non sia stato modificato.
- Non introdurre test ripetitivi su batteria, temperatura, risparmio energetico, reti artificialmente degradate, spazio quasi pieno, altri browser o ulteriori dispositivi, salvo che il pilota riveli un problema concreto o si intenda dichiarare supporto specifico per tali ambienti.

Il downloader deve essere progressivo e disattivabile centralmente. **La cartella locale configurata è sempre la fonte primaria e indipendente da RD-13:** se è collegata o richiede la riconnessione dei permessi, il Reader deve cercare prima lì e RD-13 deve restare completamente inattivo (nessun lookup della cache, download on-demand/globale, scrittura o eviction). Se una risorsa manca nella cartella locale, usare direttamente il fallback remoto Archive.org senza consultare o alimentare RD-13. La selezione/riconnessione della cartella sospende il globale e abortisce ogni trasferimento RD-13 attivo prima del commit; conservare asset completi e checkpoint. La rimozione della cartella non riavvia automaticamente il globale, che richiede sempre un comando esplicito. «Cancella cache» può eliminare esclusivamente il database/namespace RD-13 e non deve mai modificare handle, indice, permessi, contenuti o file della cartella locale. La RAM è un vincolo di sicurezza esplicito sia sul Lenovo TB-8705F sia sul Pixel 10a: una sola risorsa in trasferimento alla volta; dimensione massima per singola risorsa definita e controllata; lettura a flusso con limite di byte e arresto immediato se il limite viene superato; nessun accumulo di risorse, cataloghi, archivi, Blob o ArrayBuffer in memoria; nessun prefetch o mantenimento di bitmap decodificate; rilascio dei riferimenti temporanei appena conclusa verifica/commit. Il percorso di visualizzazione non deve introdurre una cache RAM aggiuntiva per gli asset RD-13. Le richieste multiple del Reader non devono generare trasferimenti concorrenti né una coda di Blob precaricati. Se un asset supera il limite o il dispositivo non può completare il flusso con memoria limitata, non conservarlo e lasciare il fallback remoto; mai degradare o bloccare il Reader. Non è possibile garantire l'assenza assoluta di pressione RAM causata dal browser o dalla decodifica delle immagini, ma RD-13 non deve introdurre consumo RAM proporzionale alla dimensione della cache o del catalogo. Nessuna API opzionale (StorageManager, persist, Background Fetch, Web Locks, BroadcastChannel, OPFS o Cache API) può diventare requisito per aprire o usare il Reader. Non promettere persistenza assoluta: lo storage best-effort può essere espulso e `navigator.storage.persist()` può essere negato. Non richiedere il permesso di persistenza per il funzionamento del Reader; se la quota non basta, mantenere il download parziale o disattivare il bulk senza compromettere la lettura.

Prima del rollout globale predisporre un rollback verificabile: flag centrale disattivabile, resolver legacy sempre disponibile, nessuna modifica ai mapping editoriali o agli URL Archive.org, dati cache isolati e non cancellati automaticamente. Se viene introdotto un Service Worker, il percorso di disattivazione deve essere compatibile con worker già installati e il rollback deve ripristinare il pass-through alla rete.

Se il dispositivo datato non supera la verifica consolidata, mantenere il Reader utilizzabile e disattivare il downloader su quel dispositivo; non estendere i test a una matrice più ampia senza un requisito concreto.

Durante l'integrazione RD-13 non modificare `assets/js/local-source.js`, il database/indice della cartella locale, né le API pubbliche di scelta, scansione, riconnessione, lettura o rimozione. Il prototipo può osservare lo stato esposto da `CinefexSources` e coordinare esclusivamente il proprio scheduler/cache; ogni integrazione va aggiunta in moduli separati e deve lasciare intatti gli handler e il comportamento esistenti.

Il prototipo RD-13 deve essere conservato anche dopo l'eventuale estensione delle modifiche a tutto il Reader: non eliminarlo, non rimuoverne i moduli, i loader, i test o la modalità di attivazione isolata. Deve restare disponibile come ambiente separato e riutilizzabile per future modifiche, confronti e regressioni. L'eventuale promozione delle funzionalità al Reader principale non autorizza la cancellazione del prototipo. Mantenerne l'isolamento da produzione e documentare eventuali evoluzioni senza compromettere la possibilità di riattivarlo.

Il prototipo RD-13 deve aggiungere il proprio box di stato separato dalla sezione «File locali». La sezione «File locali» esistente è intoccabile: non modificarne markup, descrizione dinamica, messaggi di stato, progress bar, pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org», relativi handler o comportamento; non spostare né integrare questi controlli nel prototipo. Il box RD-13 va collocato subito sotto la barra «Archiviazione utilizzata dal sito». Il box verde compare soltanto quando la cartella locale è collegata e accessibile; non compare quando la cartella è scollegata o attende riconnessione. Il box rosso è indipendente dallo stato della cartella e può comparire sia con cartella collegata sia scollegata, ma soltanto per errori attribuibili a RD-13. Se la cartella è scollegata e non esiste un errore RD-13, non mostrare alcun box. Gli errori della sezione File locali restano nei suoi messaggi esistenti e non vanno duplicati nel box RD-13. Il box non deve controllare né sostituire i controlli della cartella locale. La modalità locale può influire soltanto sul gate interno RD-13: cartella collegata o permessi da riconnettere mantengono RD-13 inattivo, senza modificare l'interfaccia o il funzionamento di File locali.

Su decisione esplicita dell'utente del 26 dicembre 2026, il solo prototipo RD-17 (`?rd17-prototype=1`) può aggiungere in «File locali» un unico pulsante per la scelta della fonte, dopo quelli esistenti, e indicare nella riga di stato la fonte in uso («Utilizzo di Cloudflare + Backblaze.» o «Utilizzo di Archive.org. Pre-caching non disponibile.»). Senza cartella il pulsante propone l'altra fonte («Utilizza Archive.org» o «Utilizza Cloudflare + Backblaze»); con la cartella collegata si chiama «Usa Cloudflare + Backblaze». «Scegli cartella», «Controlla di nuovo la cartella» e «Usa archive.org» restano invariati. La cartella locale mantiene la precedenza e `local-source.js` non va modificato. La cache lavora solo se almeno un'opzione è attiva, con entrambe le fonti. Su decisione dell'utente del 27 dicembre 2026, se almeno un'opzione è attiva tutto ciò che viene scaricato da Cloudflare o Archive.org entra subito in cache, con le code, le priorità e i limiti già stabiliti, per evitare doppi download; il solo «Download globale» messo in pausa non conta come opzione attiva. «Pre-caching» sta subito sopra «Diagnostica download», allo stesso livello di «Precaricamento copertine», «Precaricamento dei fascicoli visitati» e «Download globale del catalogo»: non va annidata né descritta come parte di un'altra. Si può accendere solo se almeno una di queste tre opzioni è attiva; altrimenti l'interruttore è spento e bloccato, la scelta resta memorizzata e la descrizione resta visibile. Lavora insieme a qualunque opzione attiva: fa proseguire a Reader chiuso le copertine, il fascicolo aperto per ultimo o il catalogo, secondo le opzioni accese. «Pausa» ferma soltanto la parte del catalogo. Se il download affidato al browser resta fermo per 15 secondi, le opzioni attive scaricano dal Reader senza annullarlo: il pre-caching non deve mai bloccarle. Su decisione dell'utente del 27 dicembre 2026, immagini e video sono affidati al browser in due gruppi separati, prima le immagini. A Reader aperto i file si salvano man mano che arrivano; a Reader chiuso il browser li consegna solo a gruppo completo. Su decisione dell'utente del 27 dicembre 2026, «Limite download» sta subito sotto la barra «Archiviazione utilizzata dal sito», fuori dalle opzioni, perché vale per tutte le risorse di copertine, prefetch e catalogo; il box di stato segue il limite. Su decisione dell'utente del 27 dicembre 2026, «Includi video» è un'opzione separata, dopo «Download globale del catalogo» e prima di «Pre-caching», spenta per default. Funziona con «Precaricamento dei fascicoli visitati» (i video del fascicolo aperto, dopo le sue immagini) e con «Download globale del catalogo» (i video di tutti i fascicoli, dopo le immagini del catalogo). Quando entrambe sono spente l'interruttore è spento e bloccato; la scelta resta memorizzata e la descrizione visibile. «Pausa» ferma soltanto i video del catalogo. I video hanno un limite separato di 2 GB e si scaricano a pezzi, mai interi in RAM; solo il fascicolo aperto può sostituire video più vecchi, il catalogo non ne cancella mai. La cartella locale e il passaggio ad Archive.org fermano del tutto la cache; con Archive.org il suo checkbox resta visibile ma disabilitato. L'archivio esterno è privato: ogni versione caricata deve contenere il controllo del codice (`_worker.js`). Su decisione dell'utente del 26 dicembre 2026, contiene i file veri dei soli fascicoli 1, 12 e 132 e le 172 copertine; li prepara `private-archive.html` sul PC dell'utente, che li carica a mano. Su decisione dell'utente del 27 dicembre 2026, la stessa pagina (`diagnostics/rd17/private-archive.html`, https://espdav.github.io/cinefex-reader-ita/diagnostics/rd17/private-archive.html) è lo strumento da usare per scaricare tutto l'archivio, quando si passerà a tutti i fascicoli: va estesa, non sostituita con un'altra procedura. Deve lavorare nella cartella che l'utente ha già sul desktop con i fascicoli 1, 12 e 132: i file presenti e corretti si conservano e non si riscaricano, e nomi e struttura (`cloudflare/`, `backblaze/`) non cambiano. La cartella `cloudflare` si carica dal PC dell'utente con `diagnostics/rd17/carica-cloudflare.cmd` (programma ufficiale gratuito Wrangler): il trascinamento nel sito accetta solo 1.000 file. L'accesso avviene nel browser dell'utente e nessuna credenziale va scritta nel programma. Fuori dai fascicoli 1, 12 e 132 le parti della stessa pagina e i file senza pagina stanno in pacchetti fino a 2 MB, per restare sotto i 20.000 file del piano gratuito. I file della rivista non vanno mai nel repository né nelle release. Il codice personale e le credenziali di Cloudflare e Backblaze non vanno mai scritti nel repository, nei log o in chat.

### RL-29 · Hosting gratuito, verifica preventiva e pilota prestazionale

Per immagini e video del Reader sono ammessi esclusivamente servizi, storage, CDN, API e trasferimenti utilizzabili stabilmente a costo zero. È vietato attivare piani a pagamento, prove gratuite che possano trasformarsi in addebiti, API a pagamento, componenti con consumo fatturabile o qualsiasi configurazione che possa generare anche un solo centesimo di spesa. Non basta che un servizio dichiari un livello gratuito: verificare sulle fonti ufficiali prezzi, quote, limiti di spazio, banda/egress, richieste, operazioni API, durata del livello gratuito, condizioni di scadenza e possibili addebiti automatici. Le quote gratuite devono essere sufficienti per il fabbisogno realistico del progetto e del traffico previsto, con margine; se non lo sono, non usare quel servizio. Non abilitare fatturazione o overage per superare i limiti.

Prima di scegliere un provider, verificare preventivamente le sue prestazioni usando dati pubblici attendibili e pertinenti (misure indipendenti, benchmark geografici e informazioni tecniche sulla rete/cache), confrontandole con Internet Archive per quanto i dati consentono. Non presentare come garantito un vantaggio che le evidenze non dimostrano. Se i dati pubblici non bastano a dimostrare una ragionevole probabilità di miglioramento, mantenere Archive.org e non avviare trasferimenti.

Anche dopo la selezione preliminare, effettuare soltanto un pilota piccolo e rappresentativo, mai un caricamento massivo iniziale. Confrontare direttamente il provider con Archive.org nelle stesse condizioni, includendo cache fredda e calda, tempi di visualizzazione/decodifica, byte trasferiti, richieste, stabilità e fallback. Il caricamento massivo è vietato finché il pilota non dimostra in modo ripetibile un miglioramento significativo del caricamento effettivamente percepito, senza regressioni, e l'utente non approva l'estensione. Archive.org deve restare disponibile come fallback. Se nessuna soluzione gratuita supera questi gate, conservare l'hosting attuale e limitarsi alle ottimizzazioni compatibili con le regole presenti.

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


