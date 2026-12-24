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
| RD-14 | Creare un agente gratuito e progressivo per tradurre i 172 fascicoli, con checkpoint e supervisione GitHub | IN CORSO | 🟣 MASSIMA | avvio immediato; infrastruttura e gate tecnici, poi traduzioni progressive senza dipendere da RD-13 | Repository e fascicoli 3–172 | Motore gratuito, autenticazione, quote e sicurezza verificati; RL-20 fail-closed |
| **PROSSIMO** | | | | | | |
| RD-13 | Download globale manuale e cache locale di immagini/font con priorità dinamica della pagina letta e rollout progressivo | IN CORSO | 🔴 ALTA | sviluppo in parallelo a RD-14 e alle traduzioni; non costituisce un blocco editoriale | Reader/PWA, issue 1–172; pilota issue 1/12/132 e 172 copertine | Prototipo multi-fascicolo pubblicato; inventario e test preliminari disponibili |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | RIMANDATO | 🔴 ALTA | dopo i gate tecnici RD-14; indipendente da RD-13 | 3 | RD-14; fascicolo 2 completato e verificato |
| RD-05 | Tradurre i fascicoli 4–10 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |

| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO



### RD-14 · Creare un agente gratuito per la traduzione progressiva dei 172 fascicoli

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** avvio immediato; prima realizzare e verificare l'infrastruttura, poi attivare le traduzioni soltanto al superamento dei gate · **Ambito:** orchestrazione GitHub, traduzioni italiane e metadati dei fascicoli 3–172 · **Dipendenze:** compatibilità e quote gratuite verificate; applicazione della procedura timestamp RL-20 e test del controllo di sincronizzazione del runner. RD-13 è indipendente e può proseguire in parallelo, senza bloccare la sequenza editoriale.

**Obiettivo:** realizzare un agente che lavori sul repository canonico senza richiedere file di progetto sul PC locale, possa operare tramite GitHub Actions anche a PC spento e proceda un fascicolo alla volta, riprendendo esattamente dai record già presenti. L'architettura candidata è un orchestratore deterministico (Node o Python) eseguito su runner GitHub Actions gratuiti per repository pubbliche, con un solo motore AI gratuito effettivamente disponibile e verificato (Copilot CLI Free è un candidato, non una disponibilità o una quota garantita) e ChatGPT Free con connettore GitHub come supervisore per controllo e approvazioni. Non introdurre due agenti concorrenti, Codespaces, Codex Cloud o servizi a pagamento.

**Vincoli economici e di sicurezza:** costo massimo assoluto 0 €. Non abilitare billing, overage, crediti aggiuntivi o API a pagamento; impostare a zero ogni budget di spesa aggiuntiva disponibile. Prima dell'attivazione verificare con fonti ufficiali piano, autenticazione in Actions, quota realmente disponibile, limiti, condizioni e comportamento all'esaurimento. Le quote AI gratuite possono essere limitate o variabili: non promettere un volume mensile o il completamento dei 172 fascicoli. Se la quota è esaurita o il servizio non è disponibile, fermare il job senza fallback a pagamento e riprendere da checkpoint in un'esecuzione successiva. Workflow limitati a `workflow_dispatch` e, solo se sicuro, `schedule` sul branch `main`; mai esecuzione su `pull_request`. Permessi minimi, concorrenza singola, input e output delimitati, nessun segreto stampato nei log e nessun comando arbitrario fornito dal modello.

**Orchestrazione e memoria del lavoro:** prima di ogni fascicolo rileggere `AGENTS.md`, `ROADMAP.md`, `CHANGELOG.md`, `content/it/manifest.json` e i record effettivamente presenti. La decisione su cosa fare deve essere deterministica e subordinata ad AGENTS e ROADMAP, non affidata alla sola memoria del modello. Ricavare pagine e contenuti già presenti dai file reali; non sovrascrivere record esistenti senza confronto e motivazione verificabile. Salvare checkpoint per fascicolo e articolo, produrre un riepilogo di copertura, riprendere dal primo elemento mancante e impedire duplicazioni o salti di sequenza. Un'esecuzione tratta un solo fascicolo e crea un commit atomico su `main`, senza force push, dopo i controlli pertinenti. Evitare commit intermedi per singola pagina e deploy ripetuti non necessari.

**Sequenza obbligatoria:** RD-13 non è una dipendenza delle traduzioni e può continuare in parallelo. Dopo il superamento dei gate tecnici RD-14, riprendere RD-03 sul fascicolo 3 dai record già esistenti (incluse le 30 pagine già registrate, senza rifarle); poi RD-05 sui fascicoli 4–10; infine RD-07 sui fascicoli 11–172. Non anticipare un fascicolo parzialmente iniziato fuori sequenza (per esempio issue 11). Per ogni issue 11–40 usare soltanto le fonti e i mapping previsti da RL-09; per gli altri usare esclusivamente le fonti native autorizzate e verificate. Nessun OCR, scansione, immagine, trascrizione automatica, repository terzo o fonte non dichiarata.

**Qualità editoriale e gate umani:** tradurre tutto il testo editoriale, le didascalie e i titoli/metadati visibili richiesti da RL-10 e RL-11, preservando immagini, associazioni e ordine. Eseguire i controlli statici e programmatici previsti. L'agente non può assegnare `completed` o `verified:true`, né dichiarare concluso un fascicolo: la verifica Reader View umana consolidata resta obbligatoria secondo RL-12 e RL-13. Dopo ogni fascicolo l'agente deve fermarsi in attesa dell'esito esplicito dell'utente; soltanto dopo la conferma aggiorna lo stato e può procedere al successivo. ChatGPT con connettore GitHub resta il supervisore, non un secondo writer concorrente.

**Vincolo timestamp:** l'utente ha autorizzato la modifica permanente di RL-20: GitHub Actions può usare l'orologio UTC del runner soltanto dopo aver verificato la sincronizzazione di sistema; se il controllo manca o fallisce, il job si arresta senza scrivere il CHANGELOG. Prima dell'autonomia completa, implementare e testare questo fail-closed e convertire ogni timestamp in `Europe/Rome`.

**Avanzamento iniziale:** aggiunto un planner Python read-only, eseguibile soltanto con `--dry-run`, e un workflow `workflow_dispatch` con permessi `contents: read`. Il planner controlla le regole, la sequenza, il manifest, i record già presenti e byte/CRC32 delle fonti native dell'issue 3. Non invoca modelli, non scrive file e non crea commit. Questo è uno scaffold tecnico, non un agente di traduzione attivo.

**Fatto quando**
- [ ] Verificati ufficialmente disponibilità, autenticazione, quote e limiti del motore AI gratuito in GitHub Actions per l'account effettivo; dimostrato che nessuna configurazione può generare addebiti.
- [ ] Definito un solo motore AI e un orchestratore deterministico con permessi minimi, trigger sicuri, concorrenza singola, arresto su quota/errore e ripresa da checkpoint.
- [ ] Implementato il controllo preventivo di AGENTS, ROADMAP, CHANGELOG, manifest, fonti ammesse e record già tradotti; dry-run dimostra che non sovrascrive né salta contenuti.
- [ ] Verificata la ripresa del fascicolo 3 dai record esistenti senza rigenerare le 30 pagine già registrate.
- [ ] Implementati test automatici per selezione del fascicolo, sequenza, idempotenza, checkpoint, fonti ammesse, completezza strutturale, arresto su quota e commit atomico.
- [ ] Risolta esplicitamente la compatibilità RL-20 e verificato il flusso di aggiornamento del CHANGELOG senza timestamp inventati.
- [ ] Superato un pilota controllato sul fascicolo 3 dopo i gate tecnici RD-14 e la sperimentazione editoriale RD-03; RD-13 non è un prerequisito. Nessun avvio globale o passaggio al fascicolo successivo senza la verifica e la conferma utente richieste.
- [ ] Documentati limiti reali, procedure di avvio/arresto, ripresa e supervisione tramite ChatGPT Free e connettore GitHub.

---

## PROSSIMO

### RD-13 · Download globale manuale e cache locale di immagini e font Archive.org

**Esecuzione parallela:** RD-13 riguarda il percorso di immagini/font e lo scheduler/cache del Reader; la traduzione editoriale usa record, mapping e metadati distinti. Le attività possono quindi avanzare contemporaneamente. Mantenere separati i file modificati e non introdurre dipendenze tra il completamento della cache e i commit editoriali.

**Vincolo di integrazione:** non modificare `assets/js/local-source.js`, il database/indice locale o le API di scelta, scansione, riconnessione, lettura e rimozione; collegare RD-13 con moduli separati che osservano soltanto lo stato esposto dal sistema esistente.

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** in parallelo a RD-14 e alla sequenza editoriale; completare la validazione automatica e funzionale del prototipo reale sugli issue 1, 12 e 132 (indicizzato e interactive), quindi la verifica Android prevista da RL-30 e il gate di rollout. Il suo completamento non è richiesto per iniziare o proseguire le traduzioni · **Ambito:** immagini e font remoti degli issue 1–172; pilota funzionale issue 1, 12 e 132 · **Dipendenze:** inventario e manifest candidato completati; campione CORS e persistenza IndexedDB già verificati su desktop e due dispositivi Android.

**Obiettivo:** offrire all'utente il controllo esplicito del download globale di immagini e font, senza interferire con la cartella locale. Se una cartella locale è stata scelta/configurata, anche quando richiede riconnessione dei permessi, il resolver locale ha precedenza assoluta: RD-13 non legge la propria cache, non avvia download globali né on-demand e non esegue eviction. Le risorse mancanti nella cartella locale seguono direttamente il fallback remoto Archive.org. Solo quando non è configurata una cartella locale, la cache della pagina corrente è attiva se **Prefetch è ON** oppure se **Download globale è ON e la sessione è `running`**. I due percorsi sono indipendenti: Prefetch da solo basta anche con Globale OFF o in pausa; Globale da solo basta anche con Prefetch OFF, purché il toggle globale sia ON e la sessione sia `running`. Il globale non abilita la cache se è disattivato, non avviato, in pausa o interrotto. Quando entrambi i percorsi sono inattivi, RD-13 non consulta né alimenta la cache e il Reader usa Archive.org. Le risorse già verificate restano conservate ma non vengono servite finché non ricorre almeno una condizione di attivazione. Il download globale parte automaticamente quando il relativo toggle passa da OFF a ON; non parte alla prima visita, all'apertura del Reader, al ritorno online o dopo l'aumento del budget. Un solo pulsante alterna «Pausa» e «Riprendi» senza interrompere la sessione; disattivare il toggle arresta il globale. Un solo scheduler, registro URL e storage coordinano le priorità RD-13 quando il sistema è attivo. Video, poster `local-media` e percorso video legacy sono esclusi.

**Dati già sufficienti per procedere:**
- Manifest candidato: 55.651 immagini + 4 font unici, 55.655 URL e 7.593.418.957 byte, senza deduplicazione per contenuto. Tutte le 172 copertine sono incluse.
- CORS: 12/12 campioni leggibili e conformi su desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Non ripetere il test campione; verificare la gestione degli errori nel prototipo.
- IndexedDB: scrittura/lettura e sopravvivenza dopo chiusura/riapertura confermate su Lenovo e Pixel. `persist()` negato sul Pixel; la cache resta best-effort.
- Quota Storage API stimata disponibile: 10.737.418.240 byte su entrambi; non equivale allo spazio fisico libero. Spazio fisico comunicato: Pixel 10a 32 GB liberi, Lenovo TB-8705F 8,41 GB liberi. Il catalogo lordo richiede circa 7,59 GB: il Lenovo non è candidato al bulk globale e resta limitato alle risorse prioritarie dei fascicoli visitati; il Pixel è il candidato al download globale manuale progressivo, subordinato al pilota e ai controlli runtime. Non richiedere altre misure manuali di RAM/spazio.
- La cartella locale è una sorgente indipendente e preesistente: non riutilizzare il suo handle, indice, cache o resolver come storage RD-13. La presenza di una cartella configurata (anche in attesa di riconnessione dei permessi) disattiva lookup e download RD-13; non cancellare né modificare mai i dati della cartella.
- **Gate locale implementato e coperto da test deterministici di unità:** aggiunto `diagnostics/rd13/local-gate-core.js`, usato dal runtime prima di lookup asset, promozione della coda, fetch, eviction e commit. I test coprono separatamente `connected` e `needsPermission`, verificando che le azioni protette non vengano invocate; un test esegue il resolver effettivo `local-source.js` in un contesto isolato con una risorsa deliberatamente assente dall'indice locale: il resolver restituisce `null`, non invoca `rd13Blob` e lascia al chiamante il caricamento diretto dell'URL originale (`im.src=url`) di Archive.org. Il test strumenta la lettura locale tentata e conta zero chiamate RD-13. Il modulo `assets/js/local-source.js` resta invariato. La selezione della cartella abortisce il trasferimento e l'eventuale transazione LRU attiva, non scrive metadati di sessione nel database RD-13 e impedisce il completamento tardivo dell'eviction; le verifiche di gate sono ripetute dopo le attese prima di eviction e commit. La cartella reale dell'utente contiene tutti gli asset dell'issue 1, quindi la prova manuale di una risorsa assente non è applicabile senza alterare i file: il fallback è verificato qui in modo deterministico, senza modifiche alla cartella. Restano da verificare nel browser la transizione reale durante un trasferimento, il coordinamento multi-scheda durante trasferimenti concorrenti, la cancellazione senza alterare i dati locali e le pagine miste con risorse mancanti.

**Sessione condivisa del prototipo (issue 1, 12 e 132):** il manifest pilota di 1.089 immagini alimenta lo stesso database, scheduler, stato globale e contatore, indipendentemente dal fascicolo aperto. La home e gli issue 1, 12 e 132 caricano lo stesso manifest pilota, il manifest separato delle 172 copertine e lo stesso database; le tre copertine pilota sono deduplicate tra i due manifest. L'unione contiene 1.258 URL distinti, ma il download globale e Prefetch escludono gli asset marcati `home:true`, riservati alla nuova coda esplicita di precaricamento copertine. Il contatore generale «Risorse già scaricate» usa lo stesso insieme unificato di 1.258 URL e include quindi anche le copertine: aumenta dopo ogni trasferimento completato e verificato, senza sommare due volte le tre URL condivise. Il conteggio considera soltanto record completi con URL, tipo, dimensione e CRC32 conformi al manifest; il denominatore è il totale delle risorse uniche, non il solo manifest pilota. Il loader propaga il flag RD-13 nei collegamenti fra home e fascicoli pilota. La navigazione ricostruisce la coda globale sull'intero manifest; durante i passaggi same-tab fra home e fascicoli pilota la sessione resta `running` e riprende automaticamente sulla nuova pagina, senza richiedere Riprendi. Il trasferimento attivo della pagina che viene lasciata è abortito dal cambio di documento e la risorsa incompleta viene riaccodata; completamenti e checkpoint restano conservati. Una chiusura/riapertura della scheda o un crash ripristinano invece la sessione in pausa e richiedono Riprendi. Prefetch promuove soltanto le risorse del fascicolo corrente: lasciando il fascicolo il suo trasferimento attivo viene interrotto, mentre le risorse già completate restano in cache; al ritorno la coda viene ricostruita escludendo le risorse già verificate. La preferenza Prefetch resta persistente in tutte le pagine e lingue, e la priorità Reader resta superiore. La diagnostica espandibile contiene anche il riquadro «Pagina corrente» e mostra in tempo reale le immagini individuate per la pagina corrente, quelle in coda Reader, l'eventuale trasferimento condiviso con Prefetch/Globale e quelle presenti e verificate in cache; il controllo CRC32 avviene automaticamente in lettura, senza pulsante. L'apertura di «Diagnostica download» resta memorizzata nella sessione della stessa scheda e si mantiene passando dalla home ai fascicoli pilota. Con File locali collegato o in attesa permessi non vengono eseguiti lookup né trasferimenti RD-13. Restano da verificare nel browser la navigazione home → issue 1 → home → issue 12 → home → issue 132, la propagazione del flag, la persistenza dello stato globale, la deduplicazione delle copertine e il contatore comune.

**Architettura:** IndexedDB per dati e stato, una risorsa per volta, concorrenza 1, commit atomico; nessun Service Worker, OPFS, worker dedicato o infrastruttura aggiuntiva nel primo rilascio. Il resolver usa soltanto record completi e verificati e mantiene sempre il fallback Archive.org. Non modificare `reader.js`, i mapping dei fascicoli o il sistema video.

**Priorità dinamica della pagina letta (nuova implementazione RD-13):**
- Un solo scheduler mantiene quattro livelli rigidi: **Reader pagina corrente → Prefetch del fascicolo corrente → copertine home → Globale**. Fuori dalla lettura dei fascicoli, il livello Prefetch è assente e l'ordine diventa **copertine → Globale**. Il Reader non crea una seconda coda né aumenta la concorrenza: resta un solo asset attivo. Nessuna fairness/burst consente a una coda inferiore di anticipare una superiore ancora non vuota.
- In Modalità Pagina, il bridge RD-13 osserva il cambio pagina e raccoglie gli URL immagine effettivi dal documento della pagina visualizzata (#page), comprese le immagini e gli sfondi remoti. In Reading Mode osserva lo scorrimento del pannello #articleReading, determina il riferimento pagina sotto la posizione di lettura e raccoglie soltanto le immagini associate a quel riferimento; in Fit considera l'immagine della pagina corrente.
- Quando cambia pagina, le risorse della nuova pagina vengono promosse in testa alla coda Reader. Le precedenti escono dal livello Reader e tornano alla coda Prefetch se attiva, al Globale se in esecuzione, oppure vengono rimosse se entrambe le funzioni sono inattive. URL identici, risorse già complete e trasferimenti già attivi non vengono duplicati.
- La coda Reader è attiva quando Prefetch è ON oppure quando Globale è ON e `scheduler.state === 'running'`. Quando entrambi i percorsi sono inattivi, le richieste Reader vengono ritirate, il flag del resolver RD-13 viene disabilitato e il Reader usa Archive.org senza lookup o download RD-13. Le risorse già verificate restano conservate. La pausa/disattivazione del globale non disabilita la cache se Prefetch resta ON; disattivare Prefetch non la disabilita se il Globale resta ON e `running`.
- Un trasferimento già in corso viene condiviso se il suo URL entra nella pagina Reader. Se invece è di priorità inferiore e la nuova pagina richiede altre risorse, viene preemptato con AbortController; il trasferimento incompleto torna in testa alla propria coda, senza commit e senza doppioni. Lo slot resta unico. Un abort causato da navigazione, disattivazione, cartella locale o cancellazione cache non va confuso con una preemption e segue la rispettiva regola di ripresa/annullamento.
- La visualizzazione resta indipendente: il Reader carica le immagini attraverso il percorso esistente e non aspetta RD-13. Il prototipo esegue un fetch RD-13 separato per verificare byte/CRC32 e fare il commit; la cache non viene alimentata con dati non verificati del rendering.
- L'integrazione è confinata a diagnostics/rd13/reader-priority-bridge.js, diagnostics/rd13/reader-cache.js, scheduler e caricamento del prototipo issue 1. assets/js/local-source.js, database/indice/API/controlli File locali, reader-info.js, remote-media.js, mapping, URL Archive.org e sistema video restano intoccati. Ogni ingresso alla coda passa dal gate locale esistente; con cartella collegata o permessi pendenti il bridge non può accodare né attivare RD-13.



**Regole di arbitraggio e casi limite RD-13 (specifica aggiornata):**
- Durante la lettura: Reader pagina corrente → Prefetch del solo fascicolo corrente → copertine abilitate e mancanti → Globale se toggle ON e sessione `running`. In home/Browse/Search/altre pagine non-reader: copertine → Globale; il Prefetch del fascicolo lasciato è rimosso dalla coda attiva. Le risorse già completate restano memorizzate.
- Il Prefetch è una coda di fascicolo, non un processo che continua in background: cambio fascicolo o uscita dal Reader invalida il contesto precedente. Rientrando si ricostruisce solo il fascicolo corrente e si saltano i record verificati.
- Le priorità sono strette, non a turni: una coda inferiore non riceve slot finché una coda superiore ha elementi eleggibili. Il Reader può quindi affamare temporaneamente le code bulk; è intenzionale e non va corretto con fairness.
- Preemption: se arriva una richiesta Reader mentre è attivo Prefetch/copertine/Globale su un URL diverso, abortire il fetch inferiore; riaccodare in testa alla coda originaria solo se la relativa preferenza è ancora attiva. Se l'URL attivo coincide con quello Reader, condividere il trasferimento senza abort. Nessun byte incompleto viene committato o conteggiato.
- Coda Reader: Modalità Pagina = tutte le immagini della pagina mostrata; Reading Mode = immagini associate alla pagina originale sotto il punto di lettura, incluse quelle lazy quando diventano disponibili; Fit = immagine della pagina corrente. Non precaricare l'intero articolo.
- Deduplicazione: URL esatto ha una sola identità, una sola coda e un solo trasferimento. Cache verificata = skip; record corrotto/incompleto = non servire, rimuovere dallo stato completed e riscaricare. Risorsa condivisa tra issue o copertina/Reader conta una volta nel totale; i contatori per processo descrivono l'origine del trasferimento, non copie distinte.
- Toggle OFF durante fetch: abortire e scartare l'intento di quella coda, conservando asset già committati. Riattivazione: ricostruire la coda dal manifest e IndexedDB, senza duplicati. Toggle globale OFF elimina l'intento globale; pausa globale blocca solo Globale, non Reader/Prefetch/copertine.
- Cambio lingua non cambia coda, priorità, stato globale o dati. Navigazione full-document abortisce il singolo fetch attivo e la nuova pagina ricostruisce le code; la sessione globale same-tab resta running, mentre chiusura/crash ripristina in pausa.
- Errori rete/CORS/HTTP/MIME/size/CRC/IndexedDB/quota: non committare, box rosso RD-13, retry controllato; Reader continua con Archive.org. BUDGET è un limite previsto, non un errore. Nessun retry serrato; il globale si mette in pausa in caso di errore non transitorio.
- Quota/budget/LRU: mai eliminare risorse attive o modificare File locali; proteggere asset in uso, arrestare bulk se non è possibile liberare spazio, mantenere il fallback remoto. «Cancella cache» invalida generazioni, abortisce fetch, attende il lease e impedisce commit tardivi.
- Cartella locale collegata o permessi pendenti: gate assoluto; zero lookup, enqueue, fetch, commit o eviction RD-13. Se diventa attiva durante un trasferimento, abort prima del commit. La rimozione non avvia da sola il Globale.
- Una sola risorsa attiva, anche tra schede tramite lease; se il lease è occupato si attende senza aprire un secondo trasferimento. **Limite ancora da chiudere:** il lease impedisce concorrenza ma non costituisce da solo un arbitro globale della priorità Reader fra schede. Finché non viene implementata e testata la comunicazione della scheda attiva al detentore del lease, non promettere che una lettura in una seconda scheda preempti immediatamente il bulk della prima; il Reader visuale continua comunque via Archive.org.
- Cambio rapido pagina/scroll: sostituire la lista Reader con l'ultimo contesto, invalidare risultati asincroni obsoleti con token e non accodare pagine precedenti. Se una risorsa obsoleta era attiva, abortirla e rimetterla in Prefetch solo se appartiene ancora al fascicolo corrente.
- Risorsa fuori manifest o URL non HTTP(S): non accodare, contare come non tracciata e lasciare il caricamento legacy. Asset sopra 10 MiB o senza streaming: non scaricare in cache.

**Verifiche automatiche RD-13 senza browser automation:** sono presenti nove suite Node.js in `diagnostics/rd13/tests/*.test.cjs`. Coprono scheduler e priorità rigide/preemption, deduplicazione e code, commit atomico/generazioni/quota/LRU, streaming limitato, lease e coordinamento, gate File locali, manifest e 172 copertine, diagnostica e controlli statici d'integrazione del runtime con issue 1/12/132. La suite usa `node:test` e API/stub deterministici: non avvia browser, Chromium, Playwright o Computer Use. Viene aggiunta al workflow Pages con Node 20; Nel run Pages 1500 (`51286905841`), sul commit `8c531b08bd4b083a1282009421e064ebd3426fdc`, ha superato 117/117 test (0 falliti, 0 annullati); l'intero workflow e il deploy sono riusciti. Questa è la baseline automatica corrente. Questi test verificano logica e collegamenti del codice, non il rendering reale, IndexedDB/File System Access del browser, la decodifica immagini, l'offline PWA o le transizioni fisiche tra schede/dispositivi. L'arbitraggio della priorità Reader tra schede diverse non è implementato: il lease garantisce lo slot singolo, non la preemption inter-scheda.

**Vincolo RAM per Lenovo TB-8705F e Pixel 10a:** una sola risorsa attiva, streaming limitato a 10 MiB per asset, nessuna cache Blob/bitmap RD-13 in RAM; asset oltre soglia o senza streaming restano sul fallback remoto. Il ponte `local-source.js`/`remote-media.js` ora gestisce una URL per messaggio, un solo Blob locale temporaneo alla volta e revoca degli URL dopo il load; i fallback remoti mantengono il caricamento parallelo.

**Prototipo RD-13 multi-fascicolo in estensione; validazione manuale ancora aperta:** la UI RD-13 deve seguire la lingua selezionata dal Reader (`cinefex-language`): inglese nel sito EN e italiano nel sito IT, inclusi stati, messaggi, diagnostica e conferma di cancellazione. Il manifest `diagnostics/rd13/issue-1-manifest.json` contiene 154 immagini uniche (34.471.243 byte) e copre i 90 URL immagine dei due ReadingView nativi; i quattro font condivisi sono attribuiti agli issue 127–172 e non fanno parte del pilota issue 1. `diagnostics/rd13/prototype.html` apre il Reader originale issue 1 con flag isolato; `reader-cache-loader.js` carica i moduli soltanto con quel flag, senza richieste aggiuntive nelle visite normali. `reader-cache.js` collega al Reader reale le preferenze isolate, scheduler, Prefetch opt-in, globale manuale, IndexedDB, trasferimento singolo limitato a 10 MiB, controlli MIME/byte/CRC32, commit atomico, budget, LRU e UI «Spazio di archiviazione». La diagnostica espandibile distingue richieste accodate, selezioni, trasferimenti, risorse già presenti, completamenti verificati, byte, interruzioni, errori e richieste condivise; i contatori persistono tra ricaricamenti e si azzerano con «Cancella cache». Il coordinamento multi-scheda usa lease IndexedDB e notifiche tra schede. `local-source.js`, `reader-info.js`, `remote-media.js`, i tre pulsanti File locali e il percorso video risultano invariati nelle modifiche registrate. Una precedente suite di 58 test era stata superata con harness V8 e polyfill delle API Node mancanti; successivamente sono stati aggiunti test di regressione e diagnostica, non ancora eseguiti in una nuova esecuzione completa. Il risultato 58/58 non certifica quindi il codice attuale. Il runner Node nativo non è stato eseguito. È stata eseguita una sessione manuale browser su PC con Prefetch e download globale controllati sul pilota issue 1; restano aperti i casi end-to-end avanzati indicati nelle fasi e il gate Android. Archive.org resta fonte remota e fallback.

**Estensione del prototipo per tipologie ReadingView differenti (in corso):** oltre al pilota issue 1, integrare lo stesso loader RD-13 nell'issue 12 (articoli `indexed`, senza ReadingView HTML nativo) e nell'issue 132 (quattro articoli `interactive`, con HTML nativi locali). Ogni fascicolo usa un manifest autonomo derivato da `ISSUE.localAssets`: solo URL HTTP(S) di immagini con size/CRC validi; esclusi video, poster `local-media` e font. Il runtime ricava l'identificativo da `window.ISSUE.issue`, carica il manifest corrispondente e promuove le richieste Prefetch del fascicolo corrente. Il bridge mantiene la priorità sulla pagina visibile: immagini della pagina in Modalità Pagina/Fit e immagini della pagina originale sotto il punto di lettura in Reading Mode. `reader-content.js` applica i marcatori `data-article-page` e `data-article-anchor` sia ai contenuti `indexed` sia agli `interactive`, quindi il bridge resta esterno e condiviso. L'integrazione aggiunge soltanto il loader alle pagine issue 12 e 132 e non modifica Reader, renderer, dati editoriali o File locali. Manifest: issue 12, 181 immagini; issue 132, 754 immagini. La prova browser resta da eseguire su entrambe le tipologie, in EN e IT.

**Fatto quando per l'estensione:**
- [ ] I manifest 12 e 132 contengono esclusivamente immagini remote con size/CRC validi e corrispondono agli asset immagine dichiarati nei rispettivi `data.js`.
- [ ] Issue 12: priorità Reader verificata in Modalità Pagina e Reading Mode sul renderer `indexed`, seguendo il cambio pagina durante lo scroll.
- [ ] Issue 132: priorità Reader verificata in Modalità Pagina e Reading Mode per gli articoli `interactive`, seguendo la pagina originale corrente e le immagini lazy-loaded.
- [ ] In entrambi: Prefetch/Globale non prevalgono sulla pagina corrente, deduplicazione e concorrenza 1 restano effettive; EN e IT sono coerenti.
- [ ] Il gate File locali resta invariato e blocca RD-13 con cartella collegata o permessi pendenti; nessuna regressione del percorso video.

**Stato deploy e modalità di verifica (23 dicembre 2026):** il deploy corrente è il run Pages 1500 (`51286905841`), commit `8c531b08bd4b083a1282009421e064ebd3426fdc`, concluso `success`. Node 20 ha superato 117/117 test; tutti i passaggi successivi, inclusi controlli traduzioni/Reader View, build indice, upload e deploy, sono riusciti. Il run contiene un solo artefatto `github-pages` (ID `17642926221`, 54.242.261 byte). Non usare Playwright, Chromium o Computer Use. Le prove browser reali e i due gate Android restano manuali; non ripetere CORS e IndexedDB già verificati.

**Regole del controllo manuale globale:**
- Ripetere l'intera verifica funzionale del prototipo sia in modalità inglese sia in modalità italiana, controllando che tutte le etichette, gli stati e i messaggi RD-13 seguano la lingua selezionata senza alterare la UI «File locali».
- Stato iniziale: non avviato. «Prefetch» è disattivato per impostazione iniziale e richiede attivazione esplicita; il download globale richiede sempre un'attivazione del relativo controllo e un'azione esplicita «Avvia».
- Durante il download: «Pausa» sospende la coda globale conservando richieste pendenti e checkpoint; il trasferimento già attivo può completarsi. «Riprendi» continua la stessa coda. Per terminare la sessione si disattiva «Download globale»: il trasferimento globale attivo viene abortito e la coda pendente viene svuotata; gli asset completi restano conservati. Riattivando il toggle, «Avvia» ricostruisce la coda delle risorse ancora incomplete.
- Dopo chiusura della PWA/scheda, crash o riavvio, conservare i completati e il checkpoint; mostrare il download globale in pausa e richiedere «Riprendi». Non riavviarlo automaticamente.
- Quando non è configurata una cartella locale, pausa o disattivazione della coda globale non bloccano la coda prioritaria on-demand di articolo/fascicolo. Le due code condividono scheduler e deduplicazione; una risorsa già completa o in trasferimento non viene duplicata.
- Quando una cartella locale è configurata o richiede riconnessione, entrambe le code RD-13 sono disattivate: la priorità passa al resolver locale e poi direttamente ad Archive.org.
- Mostrare stato e avanzamento del download globale (risorse verificate rispetto al manifest, incluse quelle già acquisite dalla coda prioritaria), distinti dalla barra di archiviazione. Non introdurre una seconda barra di storage o presentare il progresso globale come spazio occupato.
- Quando il budget è raggiunto, sospendere il globale senza eviction per continuare il catalogo. L'eviction LRU serve soltanto a fare spazio per contenuti richiesti dall'utente o per adeguare la cache dopo una riduzione del budget.
- Aumento del budget: aggiorna il tetto, ma non avvia né riprende il globale; l'utente deve premere «Avvia» o «Riprendi». Riduzione del budget: sospendere il globale e rimuovere progressivamente soltanto asset completi non attivi in LRU fino al nuovo tetto; mai rimuovere risorse protette/in uso. Se non è possibile rientrare subito nel limite, mantenere il globale sospeso e segnalare lo stato.
- «Cancella cache» richiede conferma e rimuove tutte le risorse RD-13 già scaricate (immagini e font), i metadati, le code, i checkpoint e i progressi; incrementa generation/epoch e impedisce commit tardivi. Preserva preferenze, budget, flag, traduzioni e cartella locale. Il testo della conferma deve dire chiaramente che saranno eliminate tutte le risorse già scaricate, se presenti, e precisare che la cartella locale e i suoi file non vengono modificati. Dopo la pulizia il globale resta non avviato e richiede un nuovo comando esplicito.

**UX della sezione «Spazio di archiviazione» nel pannello «Informazioni su questo lettore»:**
1. L'anteprima `diagnostics/rd13/ux-preview.html` resta una simulazione grafica. La UI reale è collegata soltanto al prototipo issue 1, subito dopo «File locali», senza modificarne markup o handler. La presenza della cartella o dei permessi pendenti disabilita i toggle RD-13 e nasconde budget/comandi globali, mantenendo visibile il conteggio «Risorse già scaricate». Il box verde è mostrato soltanto con cartella locale collegata; il box rosso può apparire con o senza cartella se esiste un errore RD-13. Senza cartella e senza errori non si mostra alcun box. Il box è subito sotto la barra usage/quota. Il loader non carica i moduli cache nelle visite normali.
2. Il titolo della sezione è «Spazio di archiviazione»; sotto compare la riga «Archiviazione utilizzata dal sito» con barra `usage/quota` dinamica da `navigator.storage.estimate()`, visibile anche con entrambe le funzioni disattivate.
3. Due interruttori indipendenti e copy breve: «Prefetch dei fascicoli visitati» e «Download globale del catalogo». Disattivarne uno non modifica l'altro. Il primo governa soltanto l'on-demand; il secondo mostra/nasconde budget e comandi globali. Disattivare il globale termina la sessione senza cancellare la cache; riattivarlo non avvia il download.
4. Con globale attivo, mostrare il limite 1–8 GB (default 6 GB), slider/input sincronizzati e autosalvataggio. Il valore numerico con unità resta sopra lo slider; lo slider occupa tutta la larghezza disponibile, con cursore ben visibile e gli estremi 1 GB/8 GB allineati esattamente ai suoi lati. Quando un toggle apre un contenuto dipendente, la linea di separazione si sposta sotto l'intero contenuto espanso (conteggio copertine, budget/comandi globali o diagnostica), non resta tra il toggle e il contenuto. A toggle disattivato la linea resta sotto la sola opzione.
5. I comandi sono «Avvia», «Pausa» e «Riprendi»: «Avvia» compare nello stato non avviato o dopo una sessione terminata; durante l'esecuzione è disponibile «Pausa»; in pausa è disponibile «Riprendi». Pausa e Riprendi sono mutuamente esclusivi. Disattivare «Download globale» termina la sessione, abortisce il trasferimento globale attivo e svuota la coda pendente; gli asset già completati restano conservati. Riattivare il toggle non avvia il download: «Avvia» ricostruisce la coda incompleta. Dopo chiusura/crash/riapertura, lo stato viene ripristinato in pausa e richiede «Riprendi». A completamento non mostrare comandi di ripresa.
6. Stato e progresso in una riga compatta; evitare spiegazioni tecniche, byte, CRC, quota browser o dettagli implementativi nel copy rivolto all'utente.
7. «Cancella cache» resta separato, in fondo alla sezione Cache e con conferma. La sezione Cache si trova subito sotto «File locali». La sezione «File locali» è intoccabile: markup, descrizione dinamica, stato/progresso, pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org», handler e comportamento devono restare invariati e non vanno integrati nel prototipo. Subito dopo si aggiunge un box RD-13 autonomo, verde in stato regolare e rosso in caso di errore; messaggi e diagnostica riguardano esclusivamente RD-13. La cartella locale può disattivare RD-13 soltanto tramite il gate interno: nessun controllo locale viene spostato, sostituito o collegato al box.



**Errori RD-13 e casi d'uso del box di stato**

Il prototipo tecnico registra gli errori in un elenco diagnostico con nome della risorsa e messaggio; non esiste ancora un catalogo centralizzato di codici o una classificazione UI definitiva. Le condizioni già esplicitamente gestite nelle primitive e nel prototipo sono:
- **Rete e risposta remota:** errore Fetch/CORS o rete; risposta HTTP non riuscita (429 e 5xx ritentabili); risposta opaca/non leggibile; tipo MIME assente o non ammesso.
- **Trasferimento e integrità:** streaming non disponibile; limite massimo per risorsa superato; numero di byte ricevuti diverso da quello dichiarato; CRC32 non conforme; risorsa di dimensione non valida; risorsa oltre il limite di memoria per singolo asset.
- **Spazio e persistenza:** quota stimata insufficiente (QuotaExceededError); apertura/lettura IndexedDB fallita; transazione IndexedDB fallita o interrotta; scrittura atomica non completata; pulizia cache interrotta.
- **Concorrenza e annullamento:** sessione globale interrotta; trasferimento abortito; generazione della cache cambiata durante un trasferimento, quindi commit obsoleto rifiutato. L'annullamento intenzionale non va presentato come errore.
- **Controlli e record:** dimensione o parametri non validi; record assente, incompleto o non conforme. Un record non valido viene ignorato e la risorsa viene richiesta alla fonte remota.
- **Operazioni del prototipo:** apertura del database, avvio, priorità issue, pausa/ripresa, terminazione tramite disattivazione del globale, attivazione/disattivazione della cache Reader e cancellazione possono fallire e sono già instradate alla lista diagnostica con il nome dell'operazione.

La sezione File locali possiede già le proprie condizioni: permesso negato o da riconnettere; cartella non trovata/non accessibile; nessun file immagine o clip riconosciuto; ZIP non valido, non supportato o da estrarre; dimensione/estrazione non valida; CRC o contenuto del file non conforme; file mancante o illeggibile. Questi eventi restano gestiti esclusivamente dalla sezione File locali e dai suoi messaggi esistenti: non devono essere copiati nel box RD-13 né modificare i suoi controlli. Con cartella configurata o permessi pendenti, RD-13 non esegue lookup, enqueue, trasferimenti o scritture.

**Casi d'uso visivi del box**
1. **Cartella scollegata, nessun errore:** nessun box. Le impostazioni RD-13 seguono le preferenze e il percorso Archive.org/cache previsto.
2. **Cartella collegata e accessibile, nessun errore RD-13 pendente:** box verde sotto la barra «Archiviazione utilizzata dal sito», con testo semplice «Cartella collegata» e «I file locali sono pronti. I download automatici sono disattivati.»
3. **Cartella in attesa di riconnessione:** non mostrare il box verde. La sezione File locali comunica la riconnessione; RD-13 resta inattivo.
4. **Cartella scollegata e errore RD-13:** mostrare il box rosso, anche senza cartella locale. È il caso previsto per errori di cache, rete, quota, integrità o database.
5. **Cartella collegata e errore RD-13 già rilevato/non risolto:** il box rosso può restare visibile perché segnala un errore RD-13, non un errore della cartella. Non avviare operazioni RD-13 finché la modalità locale è attiva.
6. **Errore transitorio su una risorsa, fallback Archive.org riuscito:** segnalare l'errore nel box rosso in forma sintetica, senza bloccare la lettura; indicare che la risorsa è stata caricata dalla fonte originale quando ciò è effettivamente confermato.
7. **Errore bloccante di quota, database o integrità:** box rosso; sospendere il trasferimento interessato, non rendere disponibile l'asset incompleto e lasciare il Reader sul percorso remoto.
8. **Pausa, terminazione volontaria tramite disattivazione del globale, globale non avviato, budget raggiunto o cartella locale che disattiva RD-13:** sono stati normali, non errori; non mostrare il rosso per questi soli motivi.
9. **Errore risolto:** rimuovere il rosso soltanto dopo una nuova verifica riuscita o un'azione esplicita di ripristino; non trasformarlo automaticamente in verde se la cartella è scollegata. Se la cartella è collegata e il sistema è regolare, mostrare il verde.

**Regola di visibilità definitiva:** il box verde è ammesso soltanto quando la cartella locale risulta collegata e accessibile. Se è scollegata o attende permessi, il verde non compare. Il box rosso è indipendente dallo stato della cartella e può comparire sia con cartella scollegata sia collegata, ma soltanto per errori attribuibili a RD-13. Gli errori propri di File locali restano nella sezione esistente. Nessun box quando non c'è cartella collegata e non c'è un errore RD-13 da segnalare.

**Comportamento UX con cartella locale collegata:** la barra «Archiviazione utilizzata dal sito» resta visibile e continua a mostrare esclusivamente `usage/quota` dell'origine browser; non somma né stima i file nella directory scelta. La sezione mostra lo stato e il nome della cartella. I toggle Prefetch e Download globale restano visibili ma disabilitati, con una breve motivazione; slider/budget, stato/progresso e pulsanti Avvia/Pausa/Riprendi scompaiono. «Cancella cache» resta disponibile con conferma e agisce soltanto sul namespace RD-13. La sezione File locali mantiene i comandi Cambia cartella, Riconnetti cartella e Usa Archive.org.

**Comportamento funzionale della modalità locale:** la cartella configurata, anche se in attesa di riconnessione dei permessi, è una modalità esclusiva rispetto a RD-13. Ogni richiesta cerca il file nella cartella; se presente lo legge direttamente senza copiarlo nella cache. Se manca o non è accessibile, usa direttamente l'URL Archive.org originale, senza consultare o alimentare RD-13. È possibile combinare nella stessa pagina asset locali e remoti. In caso di offline, i file locali disponibili restano leggibili; i mancanti non sono disponibili. Un file locale corrotto/non leggibile può usare il fallback remoto. Se la cartella viene selezionata durante un trasferimento RD-13, abortire prima del commit e conservare asset completi/checkpoint. Se i permessi scadono, mantenere RD-13 inattivo fino a riconnessione o rimozione esplicita. Cambiare cartella aggiorna indice e riferimento senza modificare i file della vecchia cartella. Rimuovere la cartella ripristina Archive.org e può riabilitare l'on-demand secondo la preferenza memorizzata; il globale non riparte automaticamente e richiede un'azione esplicita. Chiusura/riapertura non deve mai causare ripartenza automatica. Due schede devono coordinarsi per evitare trasferimenti RD-13 concorrenti con la modalità locale. La cancellazione cache non modifica cartella, handle, indice, permessi o file locali.

**Priorità on-demand e LRU:** applicare questa sezione soltanto quando non è configurata una cartella locale. Alla visita di un articolo promuovere le sue risorse immagine/font se il mapping è deterministico; altrimenti promuovere tutto il fascicolo. Alla visita del fascicolo fuori da un articolo, promuovere tutte le sue risorse. Le risorse attive sono protette dall'eviction. Se il budget è pieno, espellere LRU soltanto per soddisfare la richiesta dell'utente; se quota/eviction falliscono, usare Archive.org e fermare in sicurezza il trasferimento. Il globale resta subordinato e non innesca cicli di download/espulsione.

**Budget e integrità:** conteggio interno basato sulla somma esatta di `Blob.size`; barra `usage/quota` distinta e riferita all'intera origine. Verificare HTTP, MIME, byte e CRC32 prima del commit atomico. Gestire `QuotaExceededError`, CORS, offline, retry/backoff e interruzioni senza record parziali. Coordinare cancellazione e commit con generation/epoch conservato nel meta store. Nessuna API opzionale può diventare requisito per il Reader.

**Precaricamento copertine (opzione RD-13):** l'interruttore «Precaricamento copertine», collocato prima di Prefetch, è indipendente dalle altre preferenze e avvia su richiesta una coda una tantum per tutte le 172 copertine dell'app. Il manifest `diagnostics/rd13/home-covers-manifest.json` contiene gli URL di copertina del catalogo, condivisi dalla home, dalla pagina Browse/Esplora, dai risultati della ricerca e dal pulsante di copertina nel sidepanel Contents di ciascun fascicolo. Il test dedicato confronta le 172 URL del manifest con il catalogo e verifica per tutti i 172 fascicoli che `issues/<n>/data.js` esponga la stessa URL `cover` usata dal sidepanel. Il manifest conserva metadati size/CRC32 verificati: 172 URL unici, 71.894.516 byte complessivi (circa 68,6 MiB), massimo asset 5.037.638 byte, sotto il limite per risorsa di 10 MiB. Le immagini vengono trasferite una alla volta, verificate byte/CRC32 e memorizzate nello stesso database IndexedDB RD-13. La coda è distinta da quella globale e non viene inclusa nel download globale del catalogo; la priorità è Reader → Prefetch → copertine → Globale. L'attivazione resta memorizzata tra home, Browse, Search, fascicoli pilota e lingue; durante la navigazione full-document il trasferimento incompleto viene riaccodato nella pagina successiva, mentre i completamenti restano conservati. Il contatore generale «Risorse già scaricate» include anche le copertine nell'insieme unificato di risorse; il contatore dedicato `xxx/172 copertine scaricate` appare immediatamente sotto la riga dell'opzione, con margine dedicato e font di 12 px; conta soltanto record completi con metadati di integrità conformi. Disattivare l'opzione svuota esclusivamente la coda delle copertine e abortisce l'eventuale trasferimento in corso: non cancella né modifica gli asset già completati. Alla riattivazione il conteggio viene ricalcolato dai record IndexedDB verificati e la coda riparte soltanto dalle copertine mancanti; se l'opzione viene riattivata prima che l'abort sia terminato, l'asset attivo viene riaccodato senza duplicati. I messaggi di completamento tra schede aggiornano il contatore e le letture asincrone obsolete vengono invalidate dopo un nuovo toggle o «Cancella cache»; le code continuano a condividere un solo scheduler, un solo slot di trasferimento e il lease multi-scheda. A completamento, non vengono ripetuti download già verificati. La cartella locale collegata o in attesa di permessi mantiene il gate RD-13 esclusivo e sospende anche questa coda. «Cancella cache» conserva la preferenza ma sopprime il riavvio automatico della coda: per ripartire occorre disattivare e riattivare esplicitamente l'opzione.

**Fasi di validazione e rollout**

1. **Completamento dei test automatici e revisione del gate locale (IN CORSO):**
   - **Prima esecuzione Node nativa in Pages, run 1495 (23 dicembre 2026):** 103 test superati, 13 falliti, 1 annullato come conseguenza di un test padre fallito; il job si è fermato prima della sincronizzazione/build/upload/deploy. La revisione dei log mostra aspettative statiche non aggiornate rispetto al runtime: cache key rd13-pilot-31 contro i vecchi riferimenti 26/30, condizione del gate Reader aggiornata, sincronizzazione dopo rimozione cartella e flag che include le copertine. Non è un errore del runner né una validazione positiva del runtime: riallineare le asserzioni alla logica effettiva senza indebolire i controlli, poi rieseguire la suite completa.
   - **Seconda esecuzione Node nativa in Pages, run 1496 (23 dicembre 2026):** 112 test superati; due asserzioni effettive e il relativo test padre falliti, con due casi annullati a cascata. I log isolano due aspettative obsolete: il messaggio `progress` aggiorna lo scheduler con optional chaining (`scheduler?.setCompleted`) e il bridge della home invia correttamente una pagina Reader vuota (`api.setPage([])`) perché le copertine hanno una coda dedicata. Il job si è fermato prima della sincronizzazione/build/upload/deploy. Correggere soltanto queste due asserzioni e rieseguire la suite.
   - **Terza esecuzione Node nativa in Pages, run 1497 (23 dicembre 2026):** 112 test superati e due test effettivi falliti, con due casi annullati a cascata. Le due nuove diagnosi sono aspettative ancora obsolete: il ramo di disattivazione copertine incrementa `homeQueueRefresh` prima di svuotare la coda; il bridge Home chiama soltanto `api.setPage([])`, non `api.setPage(urls)`. Il job ha interrotto la pipeline al passo Node: sincronizzazione, build, upload e deploy sono stati saltati. Riallineare esclusivamente le due asserzioni ai comportamenti correnti e rieseguire.
   - **Quarta esecuzione Node nativa in Pages, run 1498 (23 dicembre 2026):** 114 test superati, un test fallito e due annullati a cascata. La diagnosi del log individua un errore strutturale nella suite `home-covers.test.cjs`: mancava la chiusura del test padre dopo le asserzioni del contatore; i test successivi erano quindi registrati come sottotest e il fallimento propagava cancellazioni. Inserire la chiusura nel punto corretto, mantenendo ciascun controllo come test indipendente, poi rieseguire la suite.
   - **Quinta esecuzione Node nativa in Pages, run 1499 (23 dicembre 2026):** 111 test superati e un file di test fallito. La correzione precedente aveva aggiunto una chiusura duplicata: il test padre era già chiuso alla riga 44 e il `});` finale causava `SyntaxError: Unexpected token '}'` alla riga 68. Rimuovere esclusivamente la chiusura eccedente e rieseguire.
   - **Eseguito il 23 dicembre 2026: 47/47 test d'integrazione superati con `node --test diagnostics/rd13/tests/integration.test.cjs`** sul contenuto esatto dell'artefatto Pages 1484. Tre asserzioni obsolete sono state riallineate al runtime corrente senza modificarlo; la suite è stata rieseguita con 0 fallimenti. Il commit successivo `b7e14a7c2fc84328cf3b9c4b226ebfe6190e469b` contiene soltanto i test aggiornati e CHANGELOG, non il runtime. Il deploy Pages 1485 sul medesimo commit è riuscito. Questo risultato riguarda la suite d'integrazione da 47 casi, non sostituisce la precedente esecuzione dei sette file tramite harness V8.
   - **Eseguito il 23 dicembre 2026: 62/62 test superati** nei sette file `.test.cjs` (scheduler, storage, trasferimento, manifest, integrazione, coordinamento multi-scheda e diagnostica), tramite harness V8 con polyfill minimi per le API Node mancanti. Il runner `node --test` nativo non è stato eseguito per indisponibilità del checkout locale via DNS. Non riportare il precedente 58/58 come certificazione della suite attuale.
   - Aggiunti test deterministici del gate runtime per entrambi gli stati locali (`connected` e `needsPermission`): lookup asset, promozione coda, fetch, scrittura, eviction e commit non devono invocare le rispettive azioni protette. Verificata anche la sequenza del resolver locale e il fallback diretto all'URL Archive.org quando la risorsa locale manca. I test esercitano il modulo gate effettivo e controllano i punti di integrazione nel runtime; non sono una prova browser completa.
   - Verificare che una risorsa locale mancante segua direttamente Archive.org senza consultare o alimentare RD-13; coprire pagine con risorse miste locali e remote.
   - Verificare abort prima del commit quando la cartella viene selezionata durante un trasferimento, conservazione degli asset completi/checkpoint e rifiuto dei commit obsoleti dopo clear/generation change.
   - Verificare separazione e persistenza dei contatori Prefetch/globale, attribuzione dei trasferimenti condivisi, byte conteggiati soltanto dopo verifica e azzeramento diagnostica con «Cancella cache».
   - Controllare il diff per confermare che `assets/js/local-source.js`, `assets/js/reader-info.js`, `assets/js/remote-media.js`, i tre controlli File locali e il percorso video non siano stati modificati.

2. **Prove manuali residue — solo quelle essenziali (DA FARE):**

   Le prove PC già confermate il 23 dicembre restano valide per i comportamenti non modificati: Prefetch isolato, download globale isolato, pausa/ripresa, terminazione del globale, ricaricamento ordinario, lettura locale di immagini presenti, inattività RD-13 con cartella collegata, fallback Archive.org dopo scollegamento e localizzazione EN/IT. Non ripeterle.

   - **PC — Reader e priorità della pagina (una sessione):** aprire il prototipo pubblicato senza cartella locale. Attivare Prefetch e, se necessario, il globale; avviare il globale esplicitamente. Aprire la diagnostica e osservare la risorsa attiva. Nell'issue 1 provare Modalità Pagina, Reading Mode e Fit: cambiare pagina rapidamente, scorrere il testo e verificare che siano promosse soltanto le immagini della pagina corrente. Ripetere il controllo essenziale sugli issue 12 (renderer indexed) e 132 (interactive). In ogni modalità il Reader deve precedere Prefetch, copertine e Globale; se l'URL attivo coincide, il trasferimento va condiviso, altrimenti il fetch inferiore deve essere interrotto e riaccodato senza commit parziale. Il Reader visuale non deve attendere la cache. Ripetere i controlli funzionali essenziali in EN e IT.
   - **PC — navigazione e scheduler condiviso:** con il globale in esecuzione e diagnostica aperta, seguire home → issue 1 → home → issue 12 → home → issue 132. Verificare che nella stessa scheda lo stato globale resti running, che la coda si ricostruisca per il contesto corrente, che i completati/checkpoint restino disponibili e che URL identici non generino doppioni. Controllare che il Prefetch del fascicolo lasciato non continui come coda attiva e che le richieste obsolete non vengano completate/contate.
   - **PC — precaricamento delle 172 copertine:** dalla home attivare il toggle indipendente e verificare in diagnostica l'avanzamento, il limite di un trasferimento alla volta e il conteggio delle sole risorse complete/verificate. Non è necessario attendere tutte le 172 se il comportamento di coda è già osservabile, ma il conteggio e il denominatore devono riferirsi all'intero insieme. Disattivare durante il processo: il trasferimento copertina deve arrestarsi, senza eliminare i completati. Riattivare: il contatore deve ricostruirsi e la coda includere soltanto le mancanti. Controllare la presenza delle copertine in home, Browse, Search e sidepanel, senza duplicare gli URL condivisi con il pilota nel contatore generale.
   - **PC — File locali e cancellazione cache:** verificare che descrizione dinamica, stato e pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org» siano invariati; non spostarli né usarli per controlli RD-13. Con cartella collegata, RD-13 deve restare inattivo; se lo stato «permessi da riconnettere» è già disponibile, verificare anche tale gate senza alterare file o permessi. Eseguire «Cancella cache» soltanto dopo aver identificato con certezza il comando RD-13 e confermato l'avviso: deve eliminare esclusivamente risorse/metadati RD-13, preservando cartella, file, handle, indice e permessi. Non cancellare o spostare file locali e non ricreare artificialmente una risorsa mancante: il fallback locale mancante è già coperto dal test deterministico del resolver.
   - **PC — chiusura durante un trasferimento:** avviare il globale e attendere che la diagnostica mostri una risorsa effettivamente in trasferimento. Chiudere la scheda/PWA, riaprire il sito e controllare che il globale sia in pausa e richieda «Riprendi». I completati e i checkpoint devono restare; la risorsa interrotta non deve risultare completata. Non ripetere la normale ricarica, già verificata.
   - **PC — errori RD-13 e fallback:** non provocare errori artificiali, non modificare URL, permessi o quote. Se si presenta un errore naturale, verificare che sia mostrato nel box rosso RD-13 sotto «Archiviazione utilizzata dal sito» e che il Reader continui a caricare da Archive.org. Gli errori File locali devono restare nei messaggi della loro sezione, senza duplicazione nel box RD-13. Se non si verifica alcun errore, annotare il controllo come non eseguito/non riproducibile, non come prova del fallback.
   - **Android — gate RL-30, una sola sessione per dispositivo:** su Lenovo TB-8705F e Pixel 10a verificare apertura/navigazione Reader, immagini e font, pilota limitato, pausa/ripresa, chiusura/riapertura, offline per le risorse già completate, fallback remoto e comportamento della cartella locale. Non ripetere CORS/IndexedDB e non avviare download globale massivo. Il Lenovo resta escluso dal bulk globale; il Pixel resta candidato, non autorizzato al bulk finché tutti i gate non sono superati.
   
   La priorità Reader tra schede diverse non è ancora implementata; non eseguire test manuali per certificare una preemption inter-scheda che il codice non promette. Il test automatico del lease copre soltanto l'esclusione di writer concorrenti.

**Fatto quando**
- [x] Deploy Pages 1494 (51283493182) riuscito sul commit 398a2dba9a450f53a7101b12b6d081e7518f3846, con un solo artefatto Pages.
- [x] Suite RD-13 precedente: 47/47 test Node superati sul contenuto dell'artefatto del run 1484; suite estesa storica 62/62 tramite harness V8 con polyfill. Questi risultati non attestano da soli le modifiche successive.
- [x] Sessione manuale PC issue 1 (23 dicembre): confermati i comportamenti isolati Prefetch/Globale, pausa-ripresa, stop, ricaricamento ordinario, lettura locale, fallback dopo scollegamento, inattività con cartella collegata e UI EN/IT.
- [x] Suite completa Node RD-13: 117/117 test superati nel run Pages 1500 sul commit corrente.
- [ ] PC: scheduler combinato Reader → Prefetch → copertine → Globale, preemption, deduplicazione e navigazione home/issue 1/12/132 verificati in Modalità Pagina, Reading Mode e Fit.
- [ ] PC: precaricamento delle 172 copertine verificato nei quattro punti di presentazione, con toggle indipendente, contatori e ripresa delle sole mancanti.
- [ ] PC: selezione/riconnessione cartella durante trasferimento, gate locale anche con permessi pendenti e «Cancella cache» senza effetti su File locali verificati.
- [ ] PC: chiusura durante trasferimento globale e ripristino in pausa con checkpoint verificati.
- [ ] Gate Android RL-30 completato una sola volta su Lenovo TB-8705F e Pixel 10a; nessun bulk globale prima dell'esito positivo.
- [ ] Rollback/flag prototipo e percorso legacy confermati prima della promozione; nessun cambiamento a File locali, video, mapping o URL Archive.org.
### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** RIMANDATO · **Priorità:** 🔴 ALTA · **Quando:** dopo il superamento dei gate tecnici RD-14; può svolgersi mentre RD-13 prosegue · **Fascicolo:** 3 · **Dipende da:** RD-14; fascicolo 2 completato e verificato.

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
| RD-14 | ATTIVO |
