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
| RD-12 | Progettare e realizzare l'MCP remoto multipiattaforma | IN CORSO | 🔴 ALTA | Avvio immediato in parallelo a RD-03; iniziare da inventario e prototipo, senza interrompere la traduzione | Corpus EN; query IT/EN | Inventario corpus inglese; hosting HTTPS |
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

### RD-12 · Progettare e realizzare un MCP remoto per ChatGPT e Claude — prima versione inglese

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** avviato in parallelo a RD-03 su richiesta esplicita dell'utente; procedere per fasi e non interrompere la traduzione del fascicolo 3 · **Corpus indicizzato:** esclusivamente contenuti editoriali inglesi e metadati del catalogo · **Lingua delle domande:** italiano e inglese (e, in linea di principio, altre lingue gestite dal modello client) · **Dipende da:** inventario affidabile dei contenuti e metadati; scelta e configurazione di un hosting HTTPS remoto.

Realizzare un server Model Context Protocol (MCP) remoto, ospitato online e raggiungibile senza avviare processi sul computer dell'utente. Deve usare un'unica implementazione e un endpoint HTTPS stabile basato su Streamable HTTP, con strumenti di sola lettura interoperabili con ChatGPT e Claude. **Il corpus interrogabile nella prima versione contiene esclusivamente testi editoriali inglesi** già disponibili nel fork e i relativi metadati. Questo non impedisce all'utente di formulare domande in italiano: l'interazione è multilingue, mentre la ricerca viene ricondotta all'inglese prima di interrogare l'indice. Il modello del client (ChatGPT o Claude) interpreta la richiesta italiana, conserva nomi propri e titoli originali e prepara una o più formulazioni/varianti inglesi da passare allo strumento di ricerca. Il server cerca soltanto nel corpus inglese e restituisce prove, estratti originali e riferimenti; il modello risponde in italiano, traducendo e spiegando i risultati senza presentare la traduzione come testo originale. Non si traducono né si indicizzano in anticipo gli articoli italiani. Se la query è ambigua, il sistema può chiedere un chiarimento o mostrare le formulazioni inglesi usate. Soltanto dopo il collaudo e una valutazione esplicita dell'utente, si deciderà se aggiungere anche i contenuti italiani.

**Piano di attuazione**

1. **Fase 1 — Inventario e preparazione del corpus inglese**
   - Analizzare testi inglesi indicizzati, catalogo, identificatori, metadati e URL Reader.
   - Misurare copertura e dimensioni effettive; individuare lacune e limiti del corpus.
   - Definire uno schema stabile che conservi issue, articolo, pagina sorgente, titolo, autore, identificatore stabile e URL Reader. La sorgente indicizzata attuale aggrega il testo a livello di pagina e non distingue in modo affidabile prosa e didascalie: registrare la granularità reale come `page_text`, senza inventare classificazioni più fini.
   - Generare un corpus strutturato esclusivamente da dati inglesi già presenti nel fork. Non usare OCR, fonti esterne o ReadingView scaricati automaticamente.
   - **Fase 1 completata:** builder e test generano in CI un corpus di 172 fascicoli, 14.864 pagine associate ad articoli, 81.692 termini e 878 shard (68 MB). Tutti i fascicoli hanno dati testuali, metadati ReadingView e almeno una pagina associata a un articolo; il build rigoroso è obbligatorio nella pipeline.
   - **Risultato verificabile:** corpus inglese strutturato, versionato e accompagnato da un inventario di copertura.

2. **Fase 2 — Prototipo di ricerca**
   - Implementare la ricerca sul corpus inglese reale: termini, frasi, nomi, titoli e filtri per fascicolo/anno.
   - Supportare paginazione e ranking deterministico e spiegabile.
   - Provare ricerche formulate in italiano e in inglese su film, persone, studi, tecniche, temi, frasi e pagine specifiche; per le query italiane verificare la traduzione/espansione in inglese eseguita dal modello client.
   - Conservare la query originale e registrare le varianti inglesi effettivamente usate, così da poter diagnosticare errori di traduzione o recupero.
   - Verificare che ogni risultato rimandi a una fonte inglese reale e a un URL Reader corretto.
   - **Prototipo iniziale implementato in mcp/worker.js:** ricerca AND su postings, controllo di frasi, tre varianti inglesi, filtri per fascicolo/anno, ranking deterministico e cursore. Il server limita le varianti a cinque termini e la ricerca a 15 shard/24 fascicoli per richiesta; se la copertura candidata supera il limite, lo dichiara nel risultato. Restano da eseguire query reali sul corpus pubblicato e verificare qualità/completezza del ranking.
   - **Risultato verificabile:** prototipo cross-lingua che accetta domande italiane e inglesi ma interroga soltanto l'indice inglese, con risultati riproducibili e riferimenti verificabili.

3. **Fase 3 — Server MCP**
   - Implementare i quattro strumenti read-only: `search_catalog`, `get_article`, `get_page` e `get_issue`.
   - Definire schemi input/output, errori, limiti, paginazione e riferimenti delle fonti. Descrizioni e schema di `search_catalog` devono dichiarare esplicitamente che `query` può essere in italiano o in inglese e che il client deve convertire/espandere semanticamente la richiesta in termini inglesi prima della chiamata, mantenendo intatti nomi propri, titoli e stringhe da cercare letteralmente. Se utile, prevedere un campo facoltativo per le varianti inglesi, senza richiedere traduzioni del corpus.
   - Esporre il protocollo MCP tramite Streamable HTTP; predisporre inizialmente l'esecuzione locale esclusivamente per sviluppo e test. Cloudflare Agents SDK v2 con `createMcpHandler` stateless è il candidato tecnico per il trasporto, da validare con i client effettivi prima di fissare la dipendenza.
   - Applicare validazione degli input, limiti degli estratti, timeout e protezioni di sicurezza.
   - **Quattro strumenti implementati in mcp/worker.js:** search_catalog, get_article, get_page e get_issue; schemi input e annotazioni read-only presenti. Il bundle è stato validato con Wrangler dry-run (1.247 KiB, 217 KiB gzip) usando Cloudflare Agents 0.37.1 e MCP Server/Client 2.4.0. Non è ancora stato eseguito MCP Inspector né un test end-to-end con dati R2 reali.
   - **Risultato verificabile:** server MCP locale funzionante e superamento dei test con MCP Inspector.

4. **Fase 4 — Pubblicazione online**
   - Valutare prioritariamente Cloudflare Workers + R2, senza considerarli ancora approvati: il corpus misurato è di 68 MB e rientra ampiamente nella quota R2 Free documentata (10 GB, 10 milioni di operazioni Class B/mese, egress gratuito). Il piano Workers Free documenta 100.000 richieste/giorno ma soltanto 10 ms di CPU per richiesta; misurare il costo CPU della ricerca e il numero di letture R2 per chiamata prima della scelta definitiva. Se necessario, confrontare il piano Workers Paid (minimo 5 USD/mese) con alternative serverless.
   - Pubblicare il server con HTTPS ed endpoint stabile `/mcp`; per Cloudflare usare un binding R2 per il corpus, non incorporare i 68 MB nel bundle Worker.
   - Collegare la generazione e pubblicazione versionata del solo corpus inglese al flusso GitHub Actions, mantenendo disponibile l'ultima versione valida in caso di errore.
   - **Risultato verificabile:** MCP raggiungibile online senza avviare server sul computer dell'utente.

5. **Fase 5 — Collegamento a Claude e ChatGPT**
   - Configurare il medesimo endpoint sui due client.
   - **ChatGPT web:** collegamento MCP diretto, da collaudare con il server Cinefex concreto.
   - **ChatGPT mobile:** la documentazione OpenAI esclude il collegamento diretto di server MCP personalizzati dall'app. Non promettere l'uso nella chat mobile normale. Verificare invece sperimentalmente la possibilità alternativa di usare il connettore attraverso una sessione ChatGPT Remote controllata dal telefono: il computer host deve restare acceso e connesso; registrare requisiti di app desktop, account e disponibilità della funzione. Questa alternativa non equivale a supporto MCP nativo nell'app mobile.
   - **Claude web e mobile:** Anthropic documenta i connettori MCP remoti nell'app iOS e Android; la configurazione dei connettori personalizzati da mobile è in beta. Configurare inizialmente il connettore dal web e verificare che lo stesso account possa selezionarlo e invocarne gli strumenti nell'app mobile, senza computer acceso.
   - Verificare separatamente connessione, autenticazione, discovery ed esecuzione effettiva degli strumenti su ChatGPT web, ChatGPT Remote da mobile, Claude web e Claude mobile. Registrare requisiti di piano e differenze di superficie; non assumere compatibilità sulla sola base di MCP Inspector.
   - **Risultato verificabile:** connettore funzionante su ChatGPT web e Claude web/mobile; ChatGPT mobile normale documentato come non supportato direttamente e percorso Remote verificato oppure dichiarato non disponibile.

6. **Fase 6 — Collaudo completo e valutazione**
   - Provare tutti gli otto scenari iniziali sul corpus inglese, formulando ogni scenario almeno in italiano e in inglese: film, tecniche VFX, persone/studi, recupero articolo e pagine, temi collegati, ricerca tematica e confronto temporale.
   - Controllare accuratezza, completezza rispetto all'inventario, estratti, riferimenti, link Reader, gestione delle query senza risultati e dichiarazione dei limiti.
   - Valutare con l'utente la qualità e l'utilità dell'MCP inglese prima di ampliare il progetto.
   - **Risultato verificabile:** collaudo documentato e decisione esplicita dell'utente sull'eventuale estensione italiana.

**Vincoli architetturali**
- La prima versione non richiede un LLM server-side, embeddings, traduzione preventiva degli articoli o database vettoriale: il modello conversazionale già usato nel client interpreta la domanda italiana, la traduce/espande in inglese al momento della richiesta, invoca il tool e sintetizza i risultati in italiano. In questo modo si elabora linguisticamente soltanto la query breve, non l'intero corpus. Il server può aggiungere un piccolo glossario EN/IT di termini VFX e varianti lessicali, senza analizzare o tradurre gli articoli italiani. Valutare un servizio di traduzione o tecniche semantiche lato server soltanto se i test dimostrano lacune che il modello client e il glossario non risolvono.
- Gli strumenti restano read-only: nessun accesso GitHub write, account o dati privati. Non restituire indiscriminatamente articoli integrali; fornire estratti pertinenti e brevi, con riferimenti e link Reader.
- Applicare rate limiting, limiti di dimensione, timeout, cache e protezione dagli abusi. Non registrare prompt o contenuti integrali nei log.
- Il sito GitHub Pages e la ricerca tradizionale devono restare indipendenti dal server MCP.
- L'indicizzazione dei contenuti italiani resta **fuori ambito per le fasi 1–6**. L'utente può comunque interrogare il corpus inglese in italiano: la lingua della domanda e quella dei documenti non devono coincidere. Dopo la valutazione dell'utente si deciderà se i risultati cross-lingua sono sufficienti o se pianificare una seconda fase che analizzi e indicizzi anche i testi italiani.

**Fatto quando**
- [ ] Inventariati copertura, formati, identificatori, metadati e dimensioni del solo corpus inglese.
- [ ] Definito e validato lo schema dati e generato il corpus inglese strutturato e versionato.
- [ ] Implementata e collaudata la ricerca cross-lingua su contenuti inglesi reali: query in italiano e inglese, traduzione/espansione lato client, termini tecnici VFX, nomi propri, frasi e filtri; nessuna analisi preventiva del corpus italiano.
- [ ] Implementati i quattro strumenti MCP read-only e superati i test MCP Inspector.
- [ ] Verificate sicurezza, limiti, gestione errori e pubblicazione versionata del corpus.
- [ ] Pubblicato il server con endpoint HTTPS stabile e funzionante senza avvio locale.
- [ ] Verificati collegamento ed esecuzione degli strumenti su ChatGPT web e sulle superfici Claude supportate; documentata la limitazione ufficiale ChatGPT mobile e non promessa la disponibilità nell'app iOS/Android.
- [ ] Superati gli otto scenari di collaudo formulati sia in italiano sia in inglese, con estratti inglesi e link Reader verificabili e risposte finali nella lingua dell'utente.
- [ ] Documentati connessione, aggiornamento del corpus, costi/quote, limiti e manutenzione.
- [ ] Verificato che l'utente possa porre domande in italiano ottenendo risultati affidabili dal solo corpus inglese; valutata con l'utente l'utilità del recupero cross-lingua prima di decidere se analizzare anche il corpus italiano.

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
