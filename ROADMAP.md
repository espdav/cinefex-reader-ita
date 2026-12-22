# Cinefex Reader italiano — ROADMAP

Contiene le attività aperte e future e il registro permanente dei codici RD. Regole di scrittura: [AGENTS.md](https://github.com/espdav/cinefex-reader-ita/blob/main/AGENTS.md), RL-16–RL-19. Le modifiche concluse sono nel [CHANGELOG.md](https://github.com/espdav/cinefex-reader-ita/blob/main/CHANGELOG.md); la copertura tecnica è nel [manifest](https://github.com/espdav/cinefex-reader-ita/blob/main/content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](https://github.com/espdav/cinefex-reader-ita/blob/main/READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta. Le modifiche sostanziali allo stato del lavoro sono sincronizzate con il CHANGELOG secondo RL-17; le attività concluse vengono rimosse da questa roadmap.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo | Dipende da |
|---|---|---|---|---|---:|---|
| **ADESSO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | IN CORSO | 🔴 ALTA | Traduzione articolo per articolo; standardizzazione solo dopo valutazione positiva congiunta | 3 | Fascicolo 2 completato e verificato |
| **PROSSIMO** | | | | | | |
| RD-04 | Caricare manualmente e validare le fonti native 5–10 | DA FARE | 🔴 ALTA | Dopo i caricamenti manuali dell'utente; validazione in parallelo a RD-03 senza rallentarlo | 5–10 | File caricati dall'utente; URL e impronte nel catalogo fonti |
| **PIÙ AVANTI** | | | | | | |
| RD-11 | Valutare una ricerca conversazionale assistita da LLM | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN | Corpus bilingue, hosting compatibile con Pages e API gratuita |
| RD-05 | Tradurre il fascicolo 11 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 11 | RD-03; corpus indicizzato |
| RD-07 | Tradurre i fascicoli 12–40 | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza | 12–40 | RD-05; flusso indicizzato RL-09 |
| RD-08 | Preparare le fonti native dei fascicoli 41–172 | DA FARE | 🟠 MEDIA | Progressivamente, prima della traduzione di ciascun fascicolo | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |

---

## ADESSO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** avviata dopo la chiusura tecnica di RD-09; procedere articolo per articolo · **Fascicolo:** 3 · **Dipende da:** fascicolo 2 completato e verificato.

Questa attività è una sperimentazione editoriale. Il metodo descritto sotto si applica al solo fascicolo 3 durante la prova: non è ancora una procedura generale obbligatoria. Dopo aver completato la prova e aver esaminato insieme il risultato, chiedere/attendere la valutazione dell'utente. **Soltanto se la valutazione congiunta è positiva**, formalizzare il metodo approvato in `AGENTS.md` come procedura standard e applicarlo a tutti i fascicoli successivi ancora da tradurre. Se la valutazione non è positiva, correggere il metodo sulla base delle osservazioni e non estenderlo agli altri fascicoli.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti. I fascicoli 1 e 2 restano completati e verificati: non riaprire, modificare o usare come bersaglio di revisione le loro traduzioni e i relativi Reader View.

La priorità di questa attività non è soltanto la copertura: ogni articolo deve diventare un testo italiano naturale e fedele alla voce del suo autore. Non applicare uno stile Cinefex uniforme. Il profilo stilistico va ricavato dalla fonte di ciascun articolo e usato come guida flessibile, senza trasformarlo in una formula o riscrivere l'autore. Nelle interviste e nelle citazioni preservare anche la voce distinta degli intervistati e delle persone citate.

**Metodo editoriale, da applicare a ogni articolo**
1. **Inventario e comprensione integrale:** identificare autore, titolo, struttura, pagine, paragrafi, citazioni, interviste, crediti e didascalie; leggere l'articolo originale nel suo insieme prima di tradurre i singoli blocchi.
2. **Profilo stilistico specifico:** annotare in modo sintetico tono, registro, ritmo dei periodi, livello tecnico, lessico, uso di ironia o narrazione e rapporto con il lettore. Distinguere la voce del giornalista da quella di intervistati e citazioni. Non dedurre caratteristiche non supportate dal testo.
3. **Traduzione editoriale:** tradurre il significato e l'intenzione, non la sintassi inglese; riformulare liberamente quando necessario per ottenere italiano idiomatico, mantenendo fatti, sfumature, enfasi, ambiguità intenzionali e personalità della voce originale. Non aggiungere spiegazioni, abbellimenti o interpretazioni assenti dalla fonte.
4. **Confronto bilingue semantico:** verificare ogni blocco rispetto alla fonte per omissioni, aggiunte, errori di interpretazione, relazioni logiche, tempi, soggetti, dati, nomi, riferimenti tecnici e tono. Il confronto non si limita al numero dei paragrafi o alla corrispondenza uno-a-uno: deve accertare che il contenuto e l'intenzione siano preservati anche quando la frase italiana è stata ristrutturata.
5. **Revisione monolingue italiana:** rileggere l'articolo senza appoggiarsi all'inglese; eliminare calchi, rigidità, ripetizioni, transizioni innaturali e uniformità artificiale. Conservare il ritmo e il registro specifici dell'autore, senza rendere tutti gli articoli ugualmente colloquiali o letterari.
6. **Coerenza terminologica contestuale:** registrare le scelte tecniche e ricorrenti in un glossario progressivo; distinguere termini da tradurre, termini da mantenere in inglese ed equivalenti italiani consolidati. La coerenza non deve prevalere sul significato specifico del contesto.
7. **Verifica strutturale e tecnica:** controllare copertura di tutti i testi e didascalie, associazione delle didascalie alle figure, ordine, confini dei blocchi, JSON e manifest; preservare immagini e asset originali.
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-12.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico documentato per ogni articolo, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-12.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

### RD-04 · Caricare manualmente e validare le fonti native dei fascicoli 5–10

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** dopo i caricamenti manuali dell'utente; la successiva validazione può procedere in parallelo a RD-03 senza rallentarla · **Fascicoli:** 5–10. Il fascicolo 4 è già stato caricato manualmente, validato e confermato funzionante: non rientra in questa attività.

Il recupero degli HTML e il loro caricamento nei rispettivi percorsi `issues/<n>/assets/` sono a carico dell'utente e avvengono manualmente. L'agente non deve scaricare questi file, né predisporre o utilizzare script, pipeline o altre automazioni per il recupero o il caricamento. Usare esclusivamente gli URL esatti dichiarati nei rispettivi `issues/<n>/reading.js`. Link e metadati attesi sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per gli issue 5–7 restano 8 file; per gli issue 8–10 restano 5 HTML, per un totale di 13 file. Dopo il caricamento manuale, l'agente verifica byte length e CRC32 e aggiorna lo stato effettivo del catalogo.

**Fatto quando**
- [ ] L'utente ha caricato manualmente tutti i file previsti nei percorsi `issues/<n>/assets/`.
- [ ] Verificati byte length e CRC32 di ogni file contro i metadati del fork.
- [ ] Aggiornato il catalogo con lo stato effettivo, distinguendo file mancanti, caricati e verificati.
- [ ] Nessun file non verificato viene considerato fonte disponibile.


## PIÙ AVANTI

### RD-12 · Progettare e realizzare un MCP remoto bilingue per ChatGPT e Claude

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** prossimo progetto tecnico prioritario dopo RD-03; la progettazione può essere preparata senza interrompere la traduzione del fascicolo 3 · **Ambito:** catalogo Cinefex del fork, con corpus editoriale inglese come base primaria e italiano come livello integrativo progressivo · **Dipende da:** inventario affidabile dei contenuti e metadati; scelta e configurazione di un hosting HTTPS remoto.

Realizzare un server Model Context Protocol (MCP) remoto, ospitato online e raggiungibile senza avviare processi sul computer dell'utente. Deve usare un'unica implementazione e un endpoint HTTPS stabile basato su Streamable HTTP, con strumenti di sola lettura interoperabili con ChatGPT e Claude. Il server interroga i contenuti editoriali inglesi e i metadati del fork; integra le traduzioni italiane quando disponibili, dichiarando sempre lingua e copertura. L'italiano non è requisito per rendere ricercabile un articolo.

**Architettura di riferimento da validare nel prototipo**
1. **Corpus e build:** generare dal repository un artefatto dati versionato a partire dai testi editoriali inglesi già indicizzati e dai metadati del catalogo; aggiungere i JSON italiani presenti nel manifest senza sovrascrivere o confondere le fonti. Ogni blocco conserva issue, articolo, pagina sorgente, titolo, autore, lingua, tipo (testo/didascalia), identificatore stabile e URL Reader. Non usare OCR né fonti esterne. Non caricare l'intero corpus a ogni chiamata.
2. **Ricerca deterministica:** riutilizzare e, se necessario, adattare logica e indici esistenti per ricerca lessicale, frasi, termini, nomi, filtri per fascicolo/anno/lingua e paginazione. Restituire risultati tracciabili e ranking spiegabile. La prima versione non richiede un LLM, embeddings o database vettoriale: il modello conversazionale del client interpreta la domanda e sintetizza i risultati forniti dagli strumenti. Valutare ricerca semantica solo se i test dimostrano lacune concrete.
3. **Server MCP:** esporre un endpoint remoto /mcp con Streamable HTTP e pochi tool read-only: search_catalog (query, lingua, filtri, limite/cursore), get_article (metadati e struttura), get_page (contenuto di pagina e didascalie) e get_issue (metadati/indice articoli). Ogni risultato include riferimenti stabili e URL assoluti apribili nel Reader. Valutare gli schemi search e fetch richiesti dalle eventuali modalità ChatGPT come strumenti aggiuntivi o alias, senza legare il server a un solo client.
4. **Hosting:** valutare prioritariamente un runtime serverless HTTPS; Cloudflare Workers è candidato, non decisione irrevocabile. Verificare limiti del piano gratuito, CPU per richiesta, dimensione e distribuzione del corpus, caching, quote, log, disponibilità e costi di crescita. Il server deve essere online in modo persistente, non un processo locale né una GitHub Action mantenuta in esecuzione.
5. **Aggiornamento dati:** collegare la generazione del corpus al normale flusso CI/deploy, pubblicando una nuova versione dell'indice dopo modifiche a contenuti o metadati. Non scaricare ReadingView originali: rispettare le regole sulle fonti e il caricamento manuale. Un aggiornamento fallito non deve rendere indisponibile l'ultima versione valida.
6. **Accesso e sicurezza:** iniziare con strumenti esclusivamente read-only, senza accesso GitHub write, account o dati privati. Verificare che corpus ed estratti possano essere esposti pubblicamente; applicare limiti per richiesta/utente/IP, dimensione massima degli estratti, timeout, rate limit, cache e protezione da abuso. Non restituire interi articoli indiscriminatamente: usare estratti pertinenti e brevi, con riferimenti e link Reader. Validare Origin quando presente, Host e input; usare CORS solo per eventuali client browser. Non registrare prompt o contenuti integrali nei log. Se serve autenticazione, scegliere un meccanismo supportato da entrambi i client e documentare il setup; non presumere che OAuth o API key abbiano supporto identico su ogni superficie.
7. **Compatibilità dei client:** l'utente ha verificato direttamente che il proprio account ChatGPT consente di collegare un MCP personalizzato: questo requisito di accesso è quindi confermato per il suo account e non va più trattato come blocco o incertezza. Implementare comunque un endpoint standard e verificare separatamente il collegamento e l'esecuzione degli strumenti su ChatGPT web/app e Claude.ai/Claude Desktop, perché trasporto, autenticazione, configurazione e disponibilità delle singole superfici possono differire. La compatibilità si misura con test reali su entrambi i client, non soltanto con MCP Inspector.
8. **Qualità delle risposte:** il server restituisce dati e prove, non genera affermazioni non documentate. Ogni risultato indica issue, articolo, pagina, lingua, tipo di blocco, estratto e link. Distinguere risultati inglesi da traduzioni italiane, segnalare traduzioni assenti/parziali e non presentare una pagina non indicizzata come prova di assenza. Gestire sinonimi e varianti di titoli come metadati verificati, non inferenze.
9. **Osservabilità e continuità:** endpoint health/version, versione e data del corpus, errori comprensibili, limiti d'uso e fallback. Il sito statico e la ricerca tradizionale restano indipendenti dal server MCP e funzionano anche se hosting o MCP non sono disponibili.

**Casi di collaudo**
- Cercare gli articoli su Jurassic Park.
- Cercare miniature, animatronica e matte painting.
- Trovare Dennis Muren e Industrial Light & Magic.
- Recuperare Blade Runner con fascicolo, pagine e link.
- Trovare articoli associati a un film.
- Recuperare issue 100, pagina 12, con estratto e Reader URL.
- Preparare una ricerca su effetti pratici e CGI nei film degli anni Novanta.
- Confrontare nel tempo i riferimenti alla motion capture.
- Ripetere i casi in inglese e in italiano, verificando il comportamento quando la traduzione italiana non esiste.

**Fatto quando**
- [ ] Inventariati formati, copertura, identificatori e metadati dei testi editoriali EN e delle traduzioni IT; documentati limiti e lacune.
- [ ] Definito e validato uno schema corpus con provenienza, lingua, issue/articolo/pagina, testo, didascalie e URL Reader.
- [ ] Definita una strategia di ricerca e dimostrato un prototipo sui contenuti reali senza regressioni alla ricerca tradizionale.
- [ ] Scelti hosting, distribuzione dati, aggiornamento, cache, monitoraggio e piano di costo sulla base dei limiti correnti.
- [ ] Implementato un server remoto conforme a MCP Streamable HTTP, con endpoint stabile HTTPS e soli tool read-only.
- [ ] Superati test MCP Inspector per inizializzazione, discovery, schemi, query valide/errate, limiti, paginazione e risposte.
- [ ] Verificate sicurezza, rate limit, protezione da abuso, gestione errori e pubblicazione atomica del corpus.
- [ ] Verificata connessione ed esecuzione dei casi di collaudo su Claude e su una superficie ChatGPT effettivamente abilitata; documentate le limitazioni di piano/account.
- [ ] Ogni risultato include estratto circoscritto, lingua, riferimento issue/articolo/pagina e link Reader verificabile.
- [ ] Documentati URL, procedura di connessione, aggiornamento corpus, costi/quote, limiti e manutenzione; il server resta disponibile senza avvio locale.
- [ ] Dimostrato che GitHub Pages e la ricerca EN/IT esistente funzionano indipendentemente dal server MCP.

### RD-05 · Tradurre il fascicolo 11

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, rispettando la lavorazione di un fascicolo alla volta · **Fascicolo:** 11.

È presente un test isolato di traduzione per la pagina sorgente 5 dell'articolo 1 (*Turn on Your Heartlight: Inside E.T.*). Il test non rappresenta una traduzione completa né una verifica del fascicolo. Se la sperimentazione RD-03 viene approvata, applicare anche a questo e agli altri fascicoli successivi la procedura standard formalizzata in `AGENTS.md`.

**Fatto quando**
- [ ] Inventariati tutti i contenuti editoriali e le didascalie disponibili nel corpus indicizzato.
- [ ] Tradotti tutti i contenuti disponibili, senza ricorrere a nuovo OCR o trascrizioni da immagini.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

### RD-07 · Tradurre i fascicoli 12–40

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 11, in sequenza e un fascicolo alla volta · **Fascicoli:** 12–40.

Usare il testo già ricostruito nel fork secondo RL-09. Non cercare fonti native ReadingView per questi fascicoli e non eseguire nuovo OCR. Se la sperimentazione RD-03 viene approvata, applicare la procedura editoriale standard formalizzata in `AGENTS.md` a ciascun fascicolo.

**Fatto quando**
- [ ] Tradotti integralmente i contenuti editoriali e tutte le didascalie disponibili.
- [ ] Applicati mapping e patch esistenti, mantenendo ordine, paragrafi e associazioni alle figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.

### RD-08 · Preparare le fonti native dei fascicoli 41–172

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** progressivamente, prima di iniziare la traduzione di ciascun fascicolo nativo · **Fascicoli:** 41–172.

Gli URL ZIP sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per ogni fascicolo consultare i metadati in issues/<n>/reading.js, recuperare solo gli URL esatti dichiarati e verificare ogni file estratto con le impronte previste. Non iniziare la traduzione di un articolo prima che tutte le sue fonti siano validate. Se la sperimentazione RD-03 viene approvata, applicare la procedura editoriale standard formalizzata in `AGENTS.md` a ciascun fascicolo.

**Fatto quando**
- [ ] Recuperati i file nativi previsti nei percorsi del fork.
- [ ] Verificati tutti i file con byte length e CRC32.
- [ ] Aggiornato il catalogo fonti con disponibilità e blocchi reali.
- [ ] Le traduzioni partono solo dopo la validazione delle fonti del relativo fascicolo.

### RD-11 · Valutare una ricerca conversazionale assistita da LLM

**Stato:** DA FARE · **Priorità:** ⚪ MINIMA · **Quando:** idea futura, senza bloccare traduzioni, Reader View o ricerca attuale · **Ambito:** ricerca intelligente bilingue del catalogo, compatibile con GitHub Pages.

Valutare il collegamento dell'intero corpus Cinefex disponibile nel repository a un modello linguistico gratuito (ad esempio Gemini tramite API e relativo piano gratuito, nei limiti effettivi del servizio). L'obiettivo è trasformare la barra di ricerca in un'interfaccia conversazionale capace di interpretare domande in linguaggio naturale e restituire risultati verificabili, non sostituire l'indice testuale né alterare la ricerca tradizionale.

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


## RIMANDATO

_Nessuna attività formalmente rimandata._

## ABBANDONATO

_Nessuna attività formalmente abbandonata._

---

## Registro permanente dei codici RD

Questo registro conserva esclusivamente gli identificatori assegnati e il loro stato. Non è una cronologia né una raccolta di schede concluse: le motivazioni e gli esiti delle attività completate restano nel CHANGELOG. Le righe ritirate non si eliminano mai e non autorizzano il riutilizzo del codice.

| Codice | Stato |
|---|---|
| RD-01 | RITIRATO |
| RD-02 | RITIRATO |
| RD-03 | ATTIVO |
| RD-04 | ATTIVO |
| RD-05 | ATTIVO |
| RD-06 | RITIRATO |
| RD-07 | ATTIVO |
| RD-08 | ATTIVO |
| RD-09 | RITIRATO |
| RD-10 | RITIRATO |
| RD-11 | ATTIVO |
| RD-12 | ATTIVO |
