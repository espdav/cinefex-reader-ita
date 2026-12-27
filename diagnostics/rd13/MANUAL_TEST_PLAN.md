# RD-13 — Piano delle verifiche manuali

Questo documento traduce in una procedura unica i gate manuali definiti per RD-13 nella [ROADMAP](../../ROADMAP.md) e nelle [specifiche](../../docs/RD-13-SPECIFICHE.md), negli aggiornamenti del 23 dicembre 2026 e nel requisito Android RL-30 di [AGENTS.md](../../AGENTS.md). Non introduce nuovi requisiti di prodotto e non sostituisce la ROADMAP.

## Verifica della versione di produzione — DA ESEGUIRE

Il runtime di produzione è codice nuovo: i test 1–6, svolti sul prototipo, non lo coprono. Una sola sessione breve, dopo la pubblicazione, su PC e sui due Android. Aprire il sito **senza** `?rd13-prototype=1`.

1. Con tutte le opzioni spente, sfogliare un fascicolo: deve comportarsi come prima.
2. In «Informazioni» → «Spazio di archiviazione» attivare «Precaricamento dei fascicoli visitati» e aprire un fascicolo diverso da 1, 12 e 132, per esempio il 130: il conteggio delle risorse deve salire mentre si legge, in Page e in Reading Mode.
3. Attivare «Download globale del catalogo» per circa un minuto, cambiare fascicolo, premere «Pausa» e poi «Riprendi». Non serve scaricare l'intero catalogo. Con Prefetch spento, in pausa le immagini devono arrivare da Archive.org e il conteggio non deve salire. Alla fine disattivarlo.
4. Chiudere e riaprire il sito, tornare sullo stesso fascicolo e sfogliarlo: le pagine già scaricate devono apparire più rapidamente. Offline, le immagini scaricate devono essere visibili se la pagina è già aperta.
5. In «Diagnostica download» annotare «Tempo medio per file»: Archive.org al passo 2, cache al passo 4. Ripetere una volta con un altro fascicolo.
   Per il download unico: su PC, negli strumenti del browser (Rete), con Prefetch attivo aprire una pagina nuova. La seconda richiesta della stessa immagine deve risultare servita dalla cache del browser. L'immagine deve comparire gradualmente come prima.
6. Verificare che un video parta come prima. Su PC collegare e poi rimuovere la cartella locale: con la cartella collegata le opzioni devono essere disattivate.
7. Con Prefetch acceso premere «Cancella cache»: il conteggio deve tornare a zero e ricominciare subito a salire.
8. Con il solo «Precaricamento copertine» acceso, aprire un fascicolo nuovo e sfogliare alcune pagine: anche le loro immagini devono restare salvate (regola del 27 dicembre 2026).

**Esito atteso:** tempi della cache nettamente inferiori in entrambe le misure, nessuna regressione. Questi valori chiudono il pilota prestazionale RD-13.

## Regole comuni (test 1–6 sul prototipo)

- **STATO: COMPLETATI.** Il 26 dicembre 2026 l'utente ha comunicato «Sì» per tutti i test PC 1–5, senza note; il test Android 6 era già stato completato su Lenovo TB-8705F e Pixel 10a. Le procedure seguenti sono conservate come riferimento storico: non ripetere questi test.
- Per ciascun test registrare uno dei tre esiti: **Sì — nessun problema**, **Problemi**, **Non eseguito**.
- Raccogliere in un unico rapporto errori, messaggi, contatori, passaggi non riusciti e riferimenti agli screenshot.
- Non ripetere le verifiche già superate: Prefetch isolato, Globale isolato, pausa/ripresa isolata, stop, ricaricamento ordinario, lettura locale di immagini presenti, inattività RD-13 con cartella collegata, fallback Archive.org dopo scollegamento, localizzazione EN/IT, CORS 12/12 e sopravvivenza IndexedDB dopo riapertura.
- Non ripetere inventari, misurazioni di quota/spazio, diagnostiche CORS o test IndexedDB già registrati nella ROADMAP.
- Non provocare artificialmente errori di rete, quota, permessi o integrità; non creare o cancellare file nella cartella locale.
- Il bulk globale su Android è progressivo e subordinato ai gate di rollout; non scaricare l'intero catalogo durante il test. Per il Lenovo TB-8705F usare un budget massimo dedicato di 6 GB, lasciando margine rispetto agli 8,41 GB liberi rilevati; il limite è un tetto, non un obiettivo da raggiungere. Il Pixel 10a resta soggetto agli stessi controlli di integrità, quota e fallback.
- La cartella locale configurata o in attesa di riconnessione dei permessi mantiene RD-13 completamente inattivo. Non modificare gli handler, i controlli, il database, l'indice o i file di «File locali».
- Un test non eseguito o non riproducibile non equivale a un test superato.
- Se si verifica un problema che potrebbe compromettere dati o impedire la lettura, interrompere quel test e annotare l'accaduto.

## 1. PC — Priorità Reader e navigazione con scheduler condiviso

**Preparazione**

1. Sul PC aprire la [home con prototipo RD-13](https://espdav.github.io/cinefex-reader-ita/?rd13-prototype=1) e aprire «Diagnostica download». Se necessario, usare anche l'[issue 1 con prototipo](https://espdav.github.io/cinefex-reader-ita/issues/1/index.html?rd13-prototype=1).
2. Verificare che non sia configurata una cartella locale attiva.
3. Attivare «Precaricamento dei fascicoli visitati».
4. Attivare il toggle «Download globale»: il passaggio a ON deve avviare automaticamente la sessione. Non deve esserci un pulsante separato «Avvia».
5. Attivare «Precaricamento copertine» se necessario per osservare tutte le code concorrenti.

**Priorità Reader**

6. Nell'issue 1 aprire una pagina e osservare nella diagnostica l'attività della pagina corrente.
7. Mentre Prefetch, copertine e Globale hanno lavoro in coda o un trasferimento attivo, cambiare pagina rapidamente.
8. Ripetere il controllo in Modalità Pagina, Reading Mode e Fit. In Reading Mode scorrere il testo e verificare che siano promosse soltanto le immagini associate alla pagina originale sotto il punto di lettura.
9. Verificare che l'ordine sia strettamente Reader → Prefetch del fascicolo corrente → copertine → Globale; fuori dal Reader, copertine → Globale. Se l'URL attivo coincide con quello richiesto dal Reader, il trasferimento deve essere condiviso; se è diverso e di priorità inferiore, deve essere interrotto e riaccodato senza commit parziale.
10. Verificare che il Reader visuale continui a caricare da Archive.org senza attendere la cache, che resti un solo trasferimento attivo e che URL identici non generino doppioni.
11. Ripetere il controllo essenziale sugli issue 12 (renderer indicizzato) e 132 (interactive), nelle modalità pertinenti, senza trasformarlo in un download massivo.
12. Ripetere i controlli funzionali essenziali in EN e IT.

**Navigazione e stato condiviso**

13. Con il Globale in esecuzione e la diagnostica aperta, seguire questa sequenza nella stessa scheda: home → issue 1 → home → issue 12 → home → issue 132.
14. Verificare che lo stato globale resti `running` durante la navigazione same-tab, che la diagnostica resti aperta, che la coda venga ricostruita per il contesto corrente e che Prefetch del fascicolo lasciato non continui come coda attiva.
15. Verificare che completati e checkpoint restino disponibili, che i trasferimenti interrotti vengano riaccodati secondo le preferenze ancora attive e che richieste obsolete non vengano completate o conteggiate.

**Esito atteso:** priorità Reader rispettata nei tre issue pilota e nelle modalità previste; navigazione same-tab e stato globale coerenti; una sola risorsa attiva, deduplicazione e nessun blocco della lettura.

## 2. PC — Precaricamento delle 172 copertine

1. Dalla home individuare il toggle indipendente «Precaricamento copertine».
2. Attivarlo e verificare che il contatore dedicato mostri l'avanzamento sul totale di 172, contando soltanto record completi e verificati.
3. Non è necessario attendere tutte le 172 copertine se il comportamento della coda è già osservabile.
4. Disattivare il toggle durante un trasferimento: deve arrestarsi soltanto la coda copertine, senza eliminare risorse già completate.
5. Riattivarlo: il contatore deve essere ricalcolato e la coda deve contenere soltanto le copertine mancanti, senza duplicati.
6. Verificare che la coda copertine resti subordinata al Reader e indipendente da Prefetch e Globale.
7. Controllare che le copertine siano disponibili nei quattro punti previsti: home, Browse/Esplora, Search e sidepanel Contents.
8. Verificare che le URL condivise con il manifest pilota siano conteggiate una sola volta nel totale generale.

**Esito atteso:** contatore coerente su 172, toggle indipendente, arresto/ripresa corretti, nessuna cancellazione dei completati o duplicazione.

## 3. PC — File locali, transizione durante trasferimento e cancellazione cache

1. Verificare che la sezione «File locali» conservi descrizione dinamica, stato e controlli esistenti: «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org». Non spostarli, modificarli o usarli per funzioni RD-13.
2. Avviare un trasferimento RD-13 e, mentre è effettivamente in corso, selezionare o riconnettere la cartella locale tramite il controllo esistente.
3. Verificare che la selezione/riconnessione sospenda il Globale e abortisca il trasferimento RD-13 prima del commit; i record già completati restano conservati e il trasferimento interrotto non viene registrato come completo.
4. Con cartella collegata, verificare che RD-13 resti completamente inattivo: nessun lookup, enqueue, fetch, scrittura o eviction. Il Reader deve continuare a funzionare.
5. Se lo stato «permessi da riconnettere» è già disponibile, verificare lo stesso gate anche in tale stato. Non revocare appositamente i permessi per crearlo.
6. Se si presenta naturalmente una pagina con risorse miste locali e remote, verificare che quelle mancanti usino direttamente il fallback Archive.org senza consultare o alimentare RD-13. Non creare artificialmente risorse mancanti: il fallback del resolver è già coperto da test deterministici.
7. Verificare che il comando «Cancella cache» sia chiaramente quello RD-13. Dopo aver identificato il comando e letto l'eventuale conferma, eseguirlo una sola volta.
8. Verificare che vengano eliminate esclusivamente le risorse e i metadati RD-13; cartella, file, handle, indice e permessi locali devono restare intatti. Verificare inoltre l'azzeramento dei dati diagnostici/contatori previsto e che le code non ripartano automaticamente dopo la cancellazione.
9. Per riattivare una coda copertine eventualmente cancellata, usare il ciclo esplicito OFF → ON previsto dall'interfaccia. Non riavviare il Globale senza un comando esplicito.

**Esito atteso:** transizione locale sicura anche durante un trasferimento, gate assoluto sia per `connected` sia per `needsPermission`, cancellazione confinata al namespace RD-13 e nessun effetto collaterale su File locali.

## 4. PC — Chiusura della scheda durante un trasferimento globale

1. Con cartella locale non configurata, Globale in esecuzione e diagnostica aperta, attendere che sia mostrata una risorsa effettivamente in trasferimento.
2. Annotare lo stato e chiudere la scheda del Reader durante il trasferimento.
3. Riaprire il prototipo e la diagnostica.
4. Verificare che la sessione globale sia ripristinata in pausa e richieda «Riprendi», senza riavviarsi automaticamente.
5. Verificare che risorse completate e checkpoint siano conservati e che la risorsa interrotta non sia registrata come completa.
6. Riprendere soltanto dopo aver verificato che Reader e diagnostica siano regolari.

**Esito atteso:** riapertura corretta, Globale in pausa, checkpoint conservati e nessun asset parziale considerato valido.

## 5. PC — Errori RD-13 e fallback Archive.org

1. Durante l'uso normale, osservare se si presenta spontaneamente un errore RD-13 (rete, CORS, HTTP, MIME, dimensione, CRC32, IndexedDB o quota).
2. Non provocare errori artificiali, non modificare URL, permessi o quote e non cancellare dati per forzare un errore.
3. Se un errore naturale si presenta, verificare che sia mostrato nel box rosso RD-13 sotto «Archiviazione utilizzata dal sito».
4. Verificare che il Reader continui a visualizzare la risorsa tramite il percorso remoto Archive.org e che nessun dato incompleto venga committato o conteggiato.
5. Verificare che gli errori appartenenti a «File locali» restino nei messaggi della loro sezione e non vengano duplicati nel box RD-13.
6. Se durante la sessione non si presenta alcun errore naturale, registrare **Non eseguito** per questo test: l'assenza di errori non dimostra il comportamento del fallback in errore.

**Esito atteso:** errore RD-13 isolato e visibile nel box rosso, Reader sempre utilizzabile via Archive.org, nessun commit incompleto. Nessun errore artificiale.

## 6. Android — Sessione consolidata RL-30 su Lenovo TB-8705F e Pixel 10a

**STATO: COMPLETATO.** Il rapporto manuale ricevuto il 26 dicembre 2026 registra 13/13 esiti positivi sul Lenovo TB-8705F e 12/12 sul Pixel 10a, senza errori o blocchi. Il gate Android RL-30 è già spuntato nella ROADMAP e registrato nel CHANGELOG. La procedura seguente è conservata come riferimento storico: non ripetere le prove e non avviare un nuovo bulk.

Eseguire una sola sessione consolidata per ciascun dispositivo, usando la PWA già installata. Non reinstallare la PWA e non estendere il test ad altri dispositivi o browser.

**Su ciascun dispositivo:**

1. Aprire il Reader e navigare nell'issue 1.
2. Verificare apertura e navigazione delle pagine, immagini e font.
3. Eseguire prima un pilota limitato. Sul Lenovo verificare inoltre che il download globale progressivo sia configurato con tetto massimo di 6 GB; non occorre né si deve consumare tutto il budget durante la sessione. L'eventuale attivazione del bulk reale resta subordinata ai gate di rollout e all'approvazione prevista.
4. Verificare che il Reader resti utilizzabile durante il trasferimento.
5. Mettere in pausa e riprendere il pilota.
6. Chiudere la PWA e riaprirla.
7. Verificare che le risorse già completate siano conservate e che quelle interrotte non siano considerate complete.
8. Disconnettere la rete soltanto per la verifica offline delle risorse già completate, quindi ripristinarla; non cancellare cache o dati.
9. Verificare il fallback remoto Archive.org per le risorse non disponibili localmente dopo il ripristino della rete.
10. Se una cartella locale è già configurata sul dispositivo, verificare che abbia precedenza e che RD-13 resti inattivo; non modificare o cancellare i dati locali.
11. Controllare che non compaiano errori o blocchi del Reader.

**Vincoli specifici:**
- **Lenovo TB-8705F:** è candidato al bulk globale progressivo con un budget massimo di 6 GB. Il limite è conservativo rispetto agli 8,41 GB liberi rilevati e lascia circa 2,4 GB di margine teorico; non è una garanzia di spazio fisico disponibile, che può variare. Verificare che il limite venga rispettato e che quota/errore arrestino il downloader senza compromettere il Reader.
- **Pixel 10a:** resta candidato al download globale manuale progressivo. Per entrambi i dispositivi, il superamento della sessione non autorizza da solo il bulk: restano necessari tutti i gate di rollout e l'approvazione esplicita.
- Se il dispositivo datato non supera la sessione, mantenere il Reader utilizzabile e disattivare il downloader su quel dispositivo; non ampliare la matrice di test.

**Esito atteso:** per entrambi i dispositivi, sessione unica con navigazione, immagini/font, pilota limitato, pausa/ripresa, chiusura/riapertura, disponibilità offline delle risorse complete, fallback remoto e comportamento della cartella locale.

## Rapporto unico

I cinque test PC sono già registrati come superati sulla base del rapporto dell'utente del 26 dicembre 2026; il test Android 6 è già superato e non va ripetuto. Questo schema resta come formato storico per eventuali future sessioni autorizzate:

- **Sì:** test eseguito e nessun problema.
- **Problemi:** test eseguito, ma è stata rilevata almeno un'anomalia.
- **Non eseguito:** test non svolto o non completabile; usare questo esito anche quando un evento naturale necessario (per esempio un errore) non si presenta.

Aggiungere in fondo note libere con:
- numero del test e dispositivo;
- modalità Reader o percorso verificato;
- messaggio di errore esatto, se presente;
- contatore/stato diagnostico osservato;
- passaggio in cui si è verificato il problema;
- riferimento o screenshot, se disponibile.

Il rapporto PC ricevuto il 26 dicembre 2026 ha registrato tutti e cinque gli esiti positivi e nessuna nota. ROADMAP e CHANGELOG ne riportano l'esito. Non ripetere i test superati e non dichiarare RD-13 completata finché il gate rollback/flag e l'approvazione del rollout non risultano dimostrati.

## Limiti della prova

Questa sequenza non richiede test inter-scheda per certificare una preemption Reader tra schede diverse: il lease impedisce writer concorrenti, ma non garantisce l'arbitraggio immediato della priorità Reader tra schede. Non ripete CORS, IndexedDB, inventari, misurazioni di quota/spazio o le verifiche PC isolate già superate. Il test di errore usa soltanto eventi naturali. La promozione/rollback finale resta un gate distinto della ROADMAP.
