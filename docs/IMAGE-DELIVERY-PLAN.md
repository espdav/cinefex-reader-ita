# RD-13 — Download globale e cache locale di immagini e font

> **Aggiornamento del 26 dicembre 2026.** Il runtime di produzione è in `assets/js/media-cache/` (`loader.js` con interruttore centrale `ENABLED`, `storage.js`, `engine.js`, `ui.js`, `page-bridge.js`). Non riusa il codice del prototipo, a differenza di quanto indicato nella Fase 6: il prototipo tiene in RAM l'intero catalogo e rilegge tutto il database a ogni trasferimento, cosa incompatibile con RL-30 su 55.655 risorse, e deve restare isolato. Le sezioni seguenti restano come contesto di progetto; stato e gate aperti sono nella ROADMAP, il comportamento attuale nelle [specifiche](RD-13-SPECIFICHE.md).

**Stato:** inventario, manifest, primitive RD-13, anteprima UX simulata e ingresso top-level al Reader reale issue 1 disponibili; namespace Reader prototipo/produzione separati. Runtime di produzione, impostazioni e suite Node sono completi e pubblicati; restano le prove manuali indicate nella ROADMAP.

**Obiettivo:** il download globale di immagini e font parte soltanto su comando esplicito dell'utente. La visita di un articolo/fascicolo avvia il download on-demand delle risorse mancanti soltanto se il relativo interruttore è attivo, indipendentemente dallo stato globale. Le due priorità condividono scheduler, registro URL e storage, senza duplicare trasferimenti. Il globale conserva uno stato persistente (non avviato, attivo, in pausa, interrotto o completato); dopo chiusura/crash un'attività precedentemente attiva viene ripristinata in pausa e richiede «Riprendi». Il budget e la quota effettiva del browser limitano i trasferimenti senza garantire la conservazione dell'intero catalogo.

## 1. Ambito e dati già verificati

- Inclusi esclusivamente 55.651 URL immagine e 4 URL font OTF unici: 55.655 risorse, 7.593.418.957 byte dichiarati (circa 7,0719 GiB), prima di deduplicazione per contenuto.
- Tutte le 172 copertine della home sono nel manifest candidato `data/rd13/manifest-candidate.json`.
- Esclusi 751 video, 751 poster `local-media` e qualsiasi modifica a `reader.js`, player, seek, Range o fallback video.
- CORS: 12/12 campioni leggibili, con byte/CRC32 conformi, su Chrome desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Un errore isolato Pixel non si è riprodotto. Il campione non certifica ogni URL, quindi il downloader deve gestire gli errori per singola risorsa e lasciare il fallback. Non ripetere la diagnostica manuale.
- IndexedDB: scrittura/lettura e persistenza del campione dopo chiusura/riapertura confermate su Lenovo e Pixel. `navigator.storage.persist()` è stato negato sul Pixel: nessuna garanzia di conservazione assoluta.
- Quota Storage API stimata disponibile su entrambi: 10.737.418.240 byte; non equivale allo spazio fisico libero. Spazio fisico comunicato dall'utente: Pixel 10a 32 GB liberi (96/128 GB usati), Lenovo TB-8705F 8,41 GB liberi (23,59/32 GB usati). Il catalogo lordo richiede 7.593.418.957 byte (~7,59 GB): il margine nominale sarebbe ~24,41 GB sul Pixel e ~0,82 GB sul Lenovo, prima di overhead e variazioni. Il Lenovo non è candidato al download globale completo; limitare il suo uso a pilota e cache selettiva/prioritaria. Il Pixel resta candidato al rollout progressivo dopo pilota, sempre subordinato ai controlli runtime e senza garanzia di persistenza (`persist()` negato). Non servono altre misure manuali.
- Distribuzione per fascicolo: 138–857 riferimenti, mediana 232; 24,55–91,98 MB dichiarati, mediana 43 MB.
- Audit del codice: `local-source.js` conserva una LRU RAM preesistente da 48 MiB per i file scelti dall'utente; il percorso RD-13 non vi inserisce Blob. Il ponte `local-source.js`/`remote-media.js` è stato corretto per una richiesta URL per messaggio, applicazione sequenziale e revoca degli URL temporanei dopo il caricamento: non aggrega più fino a 100 Blob.

Non occorrono ulteriori inventari, confronti di CRC globali, audit metadata Archive.org, test CORS ripetuti, misure manuali di RAM libera/spazio fisico o benchmark preliminari aggiuntivi. I dati disponibili sono sufficienti per iniziare un prototipo isolato con protezioni runtime.

## 2. Architettura minima

### 2.1 Un solo scheduler e due priorità

- Coda globale: tutte le risorse del manifest, in ordine deterministico.
- Coda fascicolo: alla visita, promuove tutte le risorse mancanti di quel fascicolo.
- Un solo registro per URL esatto, un solo trasferimento per risorsa e uno storage condiviso. La seconda coda si aggancia al lavoro già in corso.
- Concorrenza iniziale pari a **1**; la lettura e il rendering hanno sempre priorità. Nessun aumento della concorrenza senza un problema concreto che lo richieda.
- Pausa/ripresa, backoff per errori temporanei, rispetto di `Retry-After` quando presente e sospensione offline.
- Nessuna deduplicazione tra URL diversi basata soltanto su size/CRC32.

### 2.2 Storage e verifica

Usare inizialmente **IndexedDB**, già verificato sui due dispositivi reali. Conservare nella stessa transazione il Blob completo e i metadati di stato per URL. Ogni risorsa viene trattata singolarmente: dimensione massima dichiarata nel catalogo circa 9,3 MB: il trasferimento usa streaming con un tetto di 10 MiB per singola risorsa, una sola risorsa attiva e nessun buffer aggregato o archivio in memoria. Asset oltre soglia o streaming non disponibile restano sul fallback Archive.org. Gli asset RD-13 non entrano in una cache RAM applicativa e non vengono precaricate bitmap decodificate. Il ponte media è ora progressivo: il frame richiede un solo URL per messaggio; il documento host risolve e restituisce un solo Blob. Il frame applica i risultati locali in sequenza e revoca l'URL temporaneo dopo il caricamento; i fallback Archive.org possono continuare a caricarsi in parallelo. `local-source.js` serializza anche le richieste immagine originate dagli eventi di cambio sorgente e revoca gli URL temporanei dopo load/error, con annullamento della coda quando un'immagine viene sostituita. Il percorso video non è stato modificato.

Prima del commit verificare risposta HTTP, MIME atteso, byte e CRC32. Una risorsa è servibile soltanto se Blob e metadati risultano entrambi registrati; un trasferimento interrotto o un errore non lascia uno stato «completo». Non memorizzare risposte opaque. Se la risposta non è CORS-readable, mantenere l'URL Archive.org e proseguire con le altre risorse.

Prima dell'avvio e durante il lavoro consultare `navigator.storage.estimate()`; lasciare un margine prudenziale, fermarsi su quota insufficiente o `QuotaExceededError` e non cancellare dati preesistenti. `usage` e `quota` descrivono lo storage stimato dell'origine, non la cache HTTP interna del browser né lo spazio fisico del dispositivo. Non subordinare il Reader a `persist()`: la richiesta negata non blocca il funzionamento, ma la UI deve descrivere la cache come best-effort.

**Budget differenziato per dispositivo:** il Pixel 10a dispone di 32 GB fisici liberi e può essere candidato al download globale progressivo dopo il pilota; la negazione di `persist()` impone comunque una cache best-effort, con fallback sempre disponibile. Il Lenovo TB-8705F dispone di 8,41 GB liberi: rispetto ai ~7,59 GB lordi del catalogo, resterebbero soltanto ~0,82 GB prima di overhead e variazioni. Non avviare quindi il bulk globale completo sul Lenovo. Dopo il pilota, limitarlo a risorse prioritarie/fascicoli visitati entro un budget conservativo, rispettando quota Storage API, margine configurato e arresto immediato su `QuotaExceededError`. Il Reader resta utilizzabile anche senza cache.

### 2.3 Integrazione, precedenza della cartella locale e fallback

- Integrare il lookup persistente nei resolver esistenti di immagini e font, senza introdurre un secondo percorso di visualizzazione.
- Mantenere inalterati URL originali, `data.js`, `reading.js`, `BROWSE_SOURCES`, HTML e codice video.
- **Requisito di sicurezza, poi soddisfatto con un gate separato (descrizione della situazione iniziale):** `assets/js/local-source.js` cerca nella cartella quando `root` è disponibile, ma se il file non viene trovato prosegue verso `rd13Blob()`; se `needsPermission` è true e `root` è assente, può consultare RD-13 direttamente. La cache potrebbe quindi essere usata al posto del fallback Archive.org, pur senza modificare i file locali. Non considerare sicura l'integrazione/attivazione RD-13 finché il gate non è implementato e testato.
- **Comportamento richiesto:** se `connected` oppure `needsPermission`, il ramo RD-13 deve terminare senza lookup e lasciare che il chiamante usi direttamente l'URL Archive.org originale. Questo gate va isolato al ramo RD-13; non modificare la scelta, scansione, indice, handle, permessi, lettura o fallback propri del sistema File locali.
- Quando viene scelta/riconnessa una cartella locale, sospendere il globale e abortire ogni trasferimento RD-13 attivo prima del commit. Conservare checkpoint e asset RD-13 già completi senza modificarli. Dopo la rimozione della cartella, le richieste on-demand possono tornare disponibili; il globale resta in pausa e richiede «Riprendi» esplicito.
- La cancellazione RD-13 opera esclusivamente sul database/namespace RD-13. Non tocca handle, indice, permessi, contenuti, cache o file della cartella locale.
- Feature flag centrale, disattivato per default durante prototipo e pilota. Con flag spento il Reader deve comportarsi esattamente come oggi.
- Nel primo prototipo evitare Service Worker, OPFS, Dedicated Worker, Web Locks e BroadcastChannel: introdurli solo se un limite misurato rende insufficiente la soluzione minima. Nessun framework browser o pipeline di test nuova.

### 2.4 Budget, controllo manuale globale, priorità on-demand ed eviction LRU

Il download globale RD-13 è **manuale**: non parte alla prima visita né all'apertura del Reader. L'utente lo avvia dalla sezione «Cache» delle impostazioni. Sono disponibili avvio, pausa, ripresa e interruzione; il checkpoint è persistente. Dopo chiusura/crash/riapertura il globale si presenta in pausa e richiede un comando esplicito per riprendere. L'aumento del budget non avvia né riprende il download.

Quando non è configurata una cartella locale, la coda on-demand dei contenuti visitati è indipendente dal comando globale ma subordinata al proprio interruttore: se il prefetch è attivo, alla visita di un articolo/fascicolo le risorse mancanti vengono promosse automaticamente, anche se il globale è in pausa o interrotto. Scheduler, registro URL e storage restano condivisi: se una risorsa è già in trasferimento la richiesta prioritaria si aggancia al trasferimento, senza duplicarlo; se è completa e verificata viene riutilizzata. La pausa/interruzione globale agisce soltanto sulla coda globale. Con una cartella locale configurata o in attesa di riconnessione, l'intera coda RD-13 è disattivata.

**Semantica dei comandi**
- **Avvia:** avvia una sessione globale dal punto salvato, senza riscaricare risorse complete e verificate. L'etichetta resta sempre «Avvia»; il pulsante è disabilitato dopo l'avvio della sessione.
- **Pausa:** sospende la sola coda globale e salva lo stato necessario alla ripresa; non blocca le richieste on-demand quando il prefetch è attivo e non esiste una cartella locale.
- **Riprendi:** compare al posto di «Pausa» soltanto nello stato in pausa e riprende esplicitamente dal checkpoint. «Pausa» e «Riprendi» non sono mai mostrati insieme.
- **Interrompi:** termina la sessione globale corrente e rimuove l'intenzione di proseguire automaticamente; conserva asset completi e checkpoint/progressi recuperabili. Un nuovo avvio resta esplicito.
- **Chiusura/crash:** ogni trasferimento incompleto viene scartato o lasciato non servibile; i record completi restano validi. Alla riapertura lo stato globale è «In pausa».
- **Budget raggiunto/quota insufficiente:** il globale si sospende in sicurezza e mostra lo stato; non effettua eviction per continuare il catalogo.


Mostrare stato e avanzamento globale (risorse complete e verificate rispetto al manifest, includendo quelle già acquisite dalla coda on-demand) come informazione operativa distinta dalla barra di archiviazione, soltanto quando RD-13 è attivo e non è configurata una cartella locale. Non usare il progresso globale come indicatore di spazio occupato e non aggiungere una seconda barra storage.

La sezione «Cache» deve stare immediatamente sotto «File locali» nel dialogo «Informazioni su questo lettore». L'ordine effettivo è «Visualizzazione predefinita», «File locali», «Cache». Non spostare né modificare la sezione File locali: la Cache viene aggiunta dopo di essa. L'anteprima isolata riproduce questo ordine.

Quando una cartella locale è configurata o richiede riconnessione, la sezione mostra lo stato «Cartella locale attiva: RD-13 disattivato». Budget e controlli globali sono non operativi; resta possibile «Cancella cache», con conferma, limitata al database RD-13. La barra `usage/quota` continua a descrivere lo storage dell'origine e non deve essere presentata come memoria della cartella locale. La barra separata «Risorse già scaricate» resta visibile e rappresenta soltanto il conteggio delle risorse RD-13 complete/verificate conservate; non è una barra di storage e non avanza finché RD-13 è inattivo.

Il budget applicativo è configurabile nelle preferenze: **1–8 GB, default 6 GB**, slider e input numerico sincronizzati, GB decimali (1 GB = 1.000.000.000 byte), autosalvataggio senza pulsante Salva. Il valore è applicato alla somma esatta dei `Blob.size` RD-13; conservarlo come preferenza scalare in localStorage, mai i dati binari.

La UI mostra una sola barra **«Archiviazione utilizzata dal sito»**, con `usage / quota` restituiti da `navigator.storage.estimate()`. La scala massima è dinamica e corrisponde alla quota del browser: nessun limite fisso, nessun rilevamento user-agent e nessuna stima dello spazio fisico. `usage` comprende già RD-13 e gli altri dati dell'origine: non sommare nuovamente il conteggio Blob. La misura non include necessariamente la cache HTTP interna, non rappresenta RAM o spazio fisico libero e può essere condivisa secondo le regole del browser. Aggiornare all'apertura delle impostazioni e dopo operazioni cache concluse, senza polling. Se API/chiamata/valori non sono disponibili, mostrare «Non disponibile» senza compromettere Reader o downloader. La stima è informativa e ausiliaria: non sostituisce contabilità interna né gestione di `QuotaExceededError`.

**Interfaccia proposta — sezione «Cache»**
1. Barra unica «Archiviazione utilizzata dal sito» con `usage/quota` da Storage API; sempre visibile anche quando entrambe le funzioni sono disattivate.
2. Due interruttori indipendenti: «Prefetch dei fascicoli visitati» (on-demand) e «Download globale del catalogo». Disattivare uno non cambia l'altro; disattivare il globale termina la sessione ma conserva la cache. La riattivazione non avvia il download.
3. Con globale attivo: limite «Limite download» 1–8 GB, default 6 GB; valore sopra lo slider, estremi sotto, input sincronizzato e autosalvataggio.
4. Il pulsante si chiama sempre «Avvia» ed è disabilitato dopo l'avvio. Durante l'esecuzione è disponibile «Pausa»; nello stato in pausa compare «Riprendi» al suo posto. «Pausa» e «Riprendi» sono mutuamente esclusivi. «Interrompi» resta disponibile durante esecuzione e pausa; dopo l'interruzione si può avviare una nuova sessione.
5. Stato e progresso compatti, senza dettagli tecnici. «Cancella cache» separato, in fondo e con conferma.
6. La cartella locale attiva mantiene RD-13 disattivato; messaggio breve, senza spiegazioni tecniche.
7. Posizione: immediatamente sotto «File locali». L'anteprima `diagnostics/rd13/ux-preview.html` riguarda soltanto le impostazioni e simula dinamicamente la sezione File locali senza modificarne l'implementazione reale: «Scegli/Cambia/Riconnetti cartella», «Controlla di nuovo la cartella» e «Usa Archive.org» cambiano stato, descrizione e visibilità dei controlli. Durante l'operazione i tre pulsanti sono disabilitati e compare il progresso. Con cartella collegata o permessi pendenti i toggle RD-13 sono visibili ma disabilitati, budget e comandi globali sono nascosti, mentre la barra risorse scaricate resta visibile. Il box RD-13 verde/rosso è subito sotto la barra «Archiviazione utilizzata dal sito». Tutto resta simulato e non accede a directory, IndexedDB o preferenze reali. Avvio incrementa progressivamente le risorse scaricate; cancellazione azzera cache e progressi, e un successivo avvio ricostruisce il conteggio da zero.

**Variazione del budget**
- Aumento: aggiorna il tetto ma non avvia/riprende il globale; l'utente decide se premere Avvia/Riprendi.
- Riduzione: sospendere il globale e adeguare la cache al nuovo tetto eliminando progressivamente soltanto risorse complete non attive in ordine LRU. Proteggere contenuti attivi e risorse in uso. Se non è possibile rientrare subito nel tetto, mantenere il globale sospeso e segnalare lo stato, senza compromettere la lettura.
- La coda globale non espelle asset soltanto per continuare il prefetch. L'eviction è riservata alle richieste on-demand o all'adeguamento dopo riduzione del budget.

**Priorità on-demand e LRU**
- Soltanto senza cartella locale configurata: alla visita di un articolo, promuovere le sue immagini/font se l'associazione è deterministica; altrimenti usare l'intero fascicolo. Alla visita del fascicolo fuori da un articolo, promuovere tutte le sue risorse.
- Le risorse del contenuto attivo sono protette dall'eviction. Prima di aggiungere asset on-demand, calcolare i byte necessari e liberare budget tramite LRU di asset completi non attivi.
- Una risorsa nuova è servibile soltanto dopo fetch CORS leggibile, verifica HTTP/MIME/byte/CRC32 e commit completo. Le risorse espulse sono recuperabili da Archive.org.
- Quota browser e budget RD-13 sono limiti distinti. Gestire `QuotaExceededError`, fermare in sicurezza e ricadere su Archive.org se non è possibile scrivere.
- Coordinare pulizia, eviction e download con generation/epoch nel meta store. Ogni trasferimento cattura l'epoch all'avvio e lo ricontrolla prima del commit; dopo «Cancella cache» nessun risultato tardivo può ripopolare gli store.
- L'eviction può avvenire in transazioni brevi per gruppi limitati; mai rendere visibile un record incompleto. Un errore può lasciare cache più piccola, non dati corrotti.

**Profilo dispositivi:** il Pixel 10a è il candidato al rollout globale manuale progressivo, subordinato al pilota e ai controlli runtime, soltanto in assenza di una cartella locale configurata. Sul Lenovo TB-8705F non abilitare il bulk globale; mantenere i download on-demand dei fascicoli visitati entro limiti conservativi solo quando non è configurata una cartella locale. Non ripetere misure manuali di spazio/RAM né diagnostiche CORS/IndexedDB già superate.



### 2.5 Modalità UX con cartella locale collegata

Quando la cartella locale è configurata o attende la riconnessione dei permessi, la sezione Cache passa alla modalità locale:
- La barra «Archiviazione utilizzata dal sito» resta sempre visibile e continua a mostrare soltanto `usage/quota` di `navigator.storage.estimate()` per l'origine browser. Non comprende la directory locale e non deve sommarne i file.
- Mostrare un indicatore «Cartella locale collegata» e il nome della cartella.
- I toggle «Prefetch dei fascicoli visitati» e «Download globale del catalogo» restano visibili ma disabilitati, con motivazione breve. Non modificarne le preferenze memorizzate.
- Nascondere budget, slider/input e tutti i pulsanti Avvia/Pausa/Riprendi/Interrompi. Mantenere visibile la barra delle risorse già scaricate come riepilogo statico delle risorse RD-13 complete e verificate ancora conservate: etichetta «Risorse già scaricate», conteggio `complete/manifest` e barra proporzionale. In modalità locale il conteggio non avanza e non deve essere presentato come trasferimento in corso.
- Mantenere sempre e soltanto il pulsante «Cancella cache», senza testo descrittivo accanto o sotto, in ogni stato RD-13 e con cartella locale collegata/in attesa di riconnessione. La conferma deve avvertire esplicitamente: «Saranno eliminate tutte le risorse già scaricate, se presenti, insieme ai dati della cache. La cartella locale e i suoi file non verranno modificati.» Cancella esclusivamente risorse immagini/font RD-13, namespace/database, metadati, code, progressi e checkpoint; non modifica file, handle, indice o permessi locali.
- I comandi per cambiare/riconnettere/rimuovere la cartella restano nella sezione «File locali», separata dalla Cache.

**Risoluzione risorse e casi operativi:** ogni richiesta prova prima la cartella locale. Se il file è presente e leggibile, lo apre direttamente senza copiarlo in RD-13. Se manca, è corrotto o non è accessibile, usa direttamente il relativo URL Archive.org, senza lookup cache RD-13, enqueue on-demand, download globale, scrittura o eviction. Una pagina può quindi combinare asset locali e remoti. Offline, gli asset locali presenti restano leggibili; quelli mancanti non sono disponibili. Un file locale corrotto può essere recuperato da Archive.org se la rete è disponibile. Permessi scaduti o da riconnettere mantengono RD-13 inattivo: il Reader può usare Archive.org per proseguire e mostra «Riconnetti cartella». La selezione di una nuova cartella aggiorna indice e handle senza modificare i file della precedente. La scelta/riconnessione durante un trasferimento RD-13 abortisce il trasferimento prima del commit e conserva risorse complete e checkpoint. La rimozione esplicita della cartella ripristina il percorso Archive.org; il prefetch può tornare operativo secondo la preferenza memorizzata, ma il globale resta fermo e richiede «Riprendi»/«Avvia» esplicito. Chiusura, crash e riapertura non riavviano mai automaticamente il globale. Più schede devono condividere il gate di modalità locale per impedire che una scheda continui a usare RD-13 mentre un'altra ha selezionato la cartella. La cartella non viene mai copiata, modificata o cancellata da RD-13.

**Riferimenti visivi:** `docs/images/rd13-cache-active.svg` mostra la sezione Cache in modalità RD-13 attiva; `docs/images/rd13-cache-local-folder.svg` mostra la proposta precedente con cartella locale; `docs/images/rd13-cache-local-folder-v3.svg` mostra la proposta aggiornata con barra delle risorse già scaricate e conferma esplicita della cancellazione. Sono mockup statici di riferimento, non screenshot del browser collegato a dati reali.



### 2.6 Errori RD-13 e casi d'uso del box di stato

**Errori RD-13 e casi d'uso del box di stato**

Il prototipo tecnico registra gli errori in un elenco diagnostico con nome della risorsa e messaggio; non esiste ancora un catalogo centralizzato di codici o una classificazione UI definitiva. Le condizioni già esplicitamente gestite nelle primitive e nel prototipo sono:
- **Rete e risposta remota:** errore Fetch/CORS o rete; risposta HTTP non riuscita (429 e 5xx ritentabili); risposta opaca/non leggibile; tipo MIME assente o non ammesso.
- **Trasferimento e integrità:** streaming non disponibile; limite massimo per risorsa superato; numero di byte ricevuti diverso da quello dichiarato; CRC32 non conforme; risorsa di dimensione non valida; risorsa oltre il limite di memoria per singolo asset.
- **Spazio e persistenza:** quota stimata insufficiente (QuotaExceededError); apertura/lettura IndexedDB fallita; transazione IndexedDB fallita o interrotta; scrittura atomica non completata; pulizia cache interrotta.
- **Concorrenza e annullamento:** sessione globale interrotta; trasferimento abortito; generazione della cache cambiata durante un trasferimento, quindi commit obsoleto rifiutato. L'annullamento intenzionale non va presentato come errore.
- **Controlli e record:** dimensione o parametri non validi; record assente, incompleto o non conforme. Un record non valido viene ignorato e la risorsa viene richiesta alla fonte remota.
- **Operazioni del prototipo:** apertura del database, avvio, priorità issue, pausa/ripresa/interruzione, attivazione/disattivazione della cache Reader e cancellazione possono fallire e sono già instradate alla lista diagnostica con il nome dell'operazione.

La sezione File locali possiede già le proprie condizioni: permesso negato o da riconnettere; cartella non trovata/non accessibile; nessun file immagine o clip riconosciuto; ZIP non valido, non supportato o da estrarre; dimensione/estrazione non valida; CRC o contenuto del file non conforme; file mancante o illeggibile. Questi eventi restano gestiti esclusivamente dalla sezione File locali e dai suoi messaggi esistenti: non devono essere copiati nel box RD-13 né modificare i suoi controlli. Con cartella configurata o permessi pendenti, RD-13 non esegue lookup, enqueue, trasferimenti o scritture.

**Casi d'uso visivi del box**
1. **Cartella scollegata, nessun errore:** nessun box. Le impostazioni RD-13 seguono le preferenze e il percorso Archive.org/cache previsto.
2. **Cartella collegata e accessibile, nessun errore RD-13 pendente:** box verde sotto la barra «Archiviazione utilizzata dal sito», con testo semplice «Cartella collegata» e «I file della cartella sono pronti. I download della cache sono disattivati.»
3. **Cartella in attesa di riconnessione:** non mostrare il box verde. La sezione File locali comunica la riconnessione; RD-13 resta inattivo.
4. **Cartella scollegata e errore RD-13:** mostrare il box rosso, anche senza cartella locale. È il caso previsto per errori di cache, rete, quota, integrità o database.
5. **Cartella collegata e errore RD-13 già rilevato/non risolto:** il box rosso può restare visibile perché segnala un errore RD-13, non un errore della cartella. Non avviare operazioni RD-13 finché la modalità locale è attiva.
6. **Errore transitorio su una risorsa, fallback Archive.org riuscito:** segnalare l'errore nel box rosso in forma sintetica, senza bloccare la lettura; indicare che la risorsa è stata caricata dalla fonte originale quando ciò è effettivamente confermato.
7. **Errore bloccante di quota, database o integrità:** box rosso; sospendere il trasferimento interessato, non rendere disponibile l'asset incompleto e lasciare il Reader sul percorso remoto.
8. **Pausa, interruzione volontaria, globale non avviato, budget raggiunto o cartella locale che disattiva RD-13:** sono stati normali, non errori; non mostrare il rosso per questi soli motivi.
9. **Errore risolto:** rimuovere il rosso soltanto dopo una nuova verifica riuscita o un'azione esplicita di ripristino; non trasformarlo automaticamente in verde se la cartella è scollegata. Se la cartella è collegata e il sistema è regolare, mostrare il verde.

**Regola di visibilità definitiva:** il box verde è ammesso soltanto quando la cartella locale risulta collegata e accessibile. Se è scollegata o attende permessi, il verde non compare. Il box rosso è indipendente dallo stato della cartella e può comparire sia con cartella scollegata sia collegata, ma soltanto per errori attribuibili a RD-13. Gli errori propri di File locali restano nella sezione esistente. Nessun box quando non c'è cartella collegata e non c'è un errore RD-13 da segnalare.

### 2.6 Risorse conservate e conferma di cancellazione

La modalità cartella locale non cancella la cache RD-13. Tutte le risorse immagini/font già scaricate, complete e verificate restano in IndexedDB insieme ai metadati e ai progressi; i trasferimenti in corso vengono abortiti prima del commit e non diventano risorse disponibili. RD-13 non può consultare o usare queste risorse finché la cartella locale è configurata o in attesa di riconnessione. Se la cartella viene rimossa, le risorse conservate possono tornare utilizzabili secondo gli interruttori e lo stato globale (che richiede sempre ripresa/avvio esplicito).

La UI mantiene sempre visibile la barra «Risorse già scaricate», anche in modalità locale. Mostra il conteggio delle risorse RD-13 complete e verificate rispetto al manifest; in modalità locale è un riepilogo statico e non avanza. Non aggiungere testo secondario sotto la barra. La barra «Archiviazione utilizzata dal sito» resta separata e continua a mostrare `usage/quota` dell'origine browser.

Il solo comando di cancellazione è «Cancella cache», sempre visibile in ogni stato e senza descrizione o microcopy aggiuntivo. Alla pressione, una conferma esplicita comunica: «Saranno eliminate tutte le risorse già scaricate, se presenti, insieme ai dati della cache. La cartella locale e i suoi file non verranno modificati.» Confermando, si eliminano tutte le risorse RD-13 (anche quelle già complete/verificate), i metadati, code, progressi e checkpoint, con invalidazione generation/epoch per impedire commit tardivi. Preferenze, budget, flag, traduzioni, handle, indice, permessi e contenuti locali restano intatti.

## 3. Piano di implementazione

### Stato attuale — prototipo isolato

Il prototipo diagnostico `diagnostics/rd13/prototype.html` usa un manifest di 154 immagini dell'issue 1 e quattro font condivisi (158 URL; 34.617.643 byte dichiarati). È stato aggiunto `diagnostics/rd13/reader-entry.html`, che reindirizza in top-level al Reader reale issue 1 con il parametro `rd13-prototype=1`; non crea iframe né copie dei file del fascicolo. Il test confronta il manifest con entrambi i ReadingView nativi e garantisce che ogni URL immagine dichiarato dagli articoli sia incluso. Il confronto automatico con entrambi gli articoli nativi in `issues/1/reading.js` conferma che tutti i 90 URL immagine dichiarati nei due ReadingView sono inclusi; i restanti 64 URL immagine del manifest coprono gli altri asset immagine dell'issue. Il test controlla inoltre unicità URL, integrità dichiarata e assenza di video.

Le primitive di storage e trasferimento sono state estratte rispettivamente in `diagnostics/rd13/storage-core.js` e `diagnostics/rd13/transfer-core.js`. Il commit atomico asset+contabilità usa una singola transazione IndexedDB; il generation persistente impedisce commit obsoleti dopo la pulizia; la cancellazione del prototipo preserva preferenze e flag. La lettura dello stream è limitata a una risorsa e interrompe il body oltre il tetto per-asset. La logica dello scheduler è stata estratta in `diagnostics/rd13/core.js` e ora distingue la sessione globale dalle richieste prioritarie: pausa e interruzione bloccano soltanto la coda globale; la priorità dell'issue 1 continua anche a globale non avviato, in pausa o interrotto; l'interruzione conserva la coda on-demand e consente un nuovo avvio esplicito. Lo stato globale è salvato nello store `meta`; all'apertura un precedente stato `running` viene convertito e salvato come `paused`, senza ripresa automatica. Il checkpoint dei trasferimenti è ricostruito dai record asset completi e verificati. Il resolver `assets/js/local-source.js` mantiene il fallback Archive.org. La modalità Reader prototipo usa il database `cinefex-rd13-reader-prototype-v1` e il flag `cinefex-rd13-reader-prototype-enabled`; la produzione usa `cinefex-rd13-production-v1` e `cinefex-rd13-production-enabled`; la diagnostica standalone mantiene il proprio namespace. Tutti i flag sono spenti per default. Il gate della cartella locale resta prima di qualsiasi lookup RD-13. Nessuna modifica al percorso video.

Sono stati aggiunti test Node built-in in `diagnostics/rd13/tests/` per manifest, scheduler, commit atomico e rollback, generation/clear, quota, selezione LRU con risorse protette, validità dei record, lettura stream limitata e consegna progressiva al frame. La suite Node completa nel checkout e il pilota browser restano da eseguire; la selezione LRU è testata come primitiva, mentre l'eviction IndexedDB e la sua integrazione col budget restano nella fase di sistema definitivo. La UI di produzione non è implementata.

### Fase 1 — Test automatici deterministici del prototipo

Test deterministici già aggiunti (Node built-in, senza dipendenze esterne):
- copertura: tutti i 90 URL immagine dei due ReadingView dell'issue 1 presenti nel manifest, 154 immagini totali, quattro font, URL unici e nessun video;
- scheduler: avvio esplicito, priorità on-demand indipendente, pausa, interruzione limitata al globale, ricostruzione dopo stop, ripristino in pausa, deduplicazione e fairness.

Completare la suite Node nel checkout e aggiungere test deterministici per il gate della cartella locale:
- cartella collegata e file presente: il resolver locale continua a funzionare esattamente come prima;
- cartella collegata e file assente/corrotto: nessun lookup RD-13; fallback diretto Archive.org;
- cartella scelta ma permessi da riconnettere (`needsPermission`): nessun lookup RD-13 anche con `root` assente; fallback diretto Archive.org;
- in entrambi gli stati locali: nessun enqueue on-demand/globale, scrittura o eviction;
- selezione della cartella durante un trasferimento: abort senza commit, checkpoint conservato e globale in pausa;
- clear cache elimina soltanto il database RD-13 e preserva database, handle, indice, permessi e file locali;
- test di non regressione sulle funzioni locali esistenti: scelta, scansione, indicizzazione, riconnessione, lettura diretta e rimozione.

Eseguire con `node --test diagnostics/rd13/tests/*.test.cjs`, senza framework browser aggiuntivi e senza ripetere diagnostiche manuali già eseguite. La suite completa nel checkout non è ancora dichiarata eseguita.

### Fase 2 — Prototipo end-to-end del Reader reale (IN CORSO)

L'anteprima diagnostics/rd13/ux-preview.html resta uno strumento di design e non costituisce il prototipo funzionale richiesto. L'ingresso tecnico è stato creato in `diagnostics/rd13/reader-entry.html`: reindirizza al documento reale `issues/1/index.html?rd13-prototype=1` come navigazione top-level, senza iframe, così le API di scelta cartella conservano il contesto di attivazione utente. Il Reader reale riutilizza dati, ReadingView, CSS, asset e moduli condivisi; non vengono copiati né clonati HTML, fascicolo, reader.js, reader-content.js, reading-view.js, dataset o sistema File locali. Il runtime RD-13 e le impostazioni reali non sono ancora collegati.

Prima di introdurre il wrapper verificare come vengono caricati gli script, come il Reader risolve le risorse e come il dialogo informazioni comunica con eventuali frame. L'ingresso nascosto non deve compromettere user activation richiesta dalla File System Access API. La modalità prototipo deve essere attivata da un contesto esplicito e non deve diventare raggiungibile dalla navigazione pubblica o dal catalogo.

Isolare rigorosamente:
- database IndexedDB Reader prototipo `cinefex-rd13-reader-prototype-v1`, distinto dal database diagnostico standalone e da quello di produzione;
- flag centrale Reader prototipo `cinefex-rd13-reader-prototype-enabled`, separato da `cinefex-rd13-production-enabled`; preferenze e budget prototipo devono avere chiavi dedicate e non leggere o sovrascrivere preferenze di produzione;
- manifest e scope delle risorse limitati all'issue 1 e ai quattro font;
- cancellazione cache limitata al namespace prototipo.

Il Reader deve essere realmente funzionante: navigazione completa, ReadingView, immagini, font, video legacy, File locali reali, impostazioni, trasferimenti e fallback. Il prototipo non deve simulare né duplicare le funzioni. Il sistema video resta invariato.

**Primo gate della fase:** completare la suite Node e i test di isolamento/gate locale prima di attivare il runtime. Il codice di ingresso e la separazione iniziale dei namespace sono presenti; non costituiscono ancora un prototipo RD-13 end-to-end.

### Fase 3 — Impostazioni reali e integrazione RD-13

Integrare la sezione Cache effettiva nel dialogo assets/js/reader-info.js, subito dopo «File locali», nell'ordine «Visualizzazione predefinita» → «File locali» → «Cache». Collegare i controlli direttamente a scheduler, IndexedDB, quota e stato reali: barra «Archiviazione utilizzata dal sito», barra «Risorse già scaricate», toggle indipendenti, budget 1–8 GB default 6, stato/progresso, Avvia/Pausa/Riprendi/Interrompi e «Cancella cache» con conferma. Nessuna simulazione residua nel percorso prototipo.

La cartella locale resta la fonte primaria indipendente. Se connected o needsPermission, nessun lookup RD-13, enqueue, download on-demand/globale, scrittura o eviction; un miss locale passa direttamente ad Archive.org. Il gate va applicato soltanto al ramo RD-13. Non modificare scelta, scansione, indice, handle, permessi, riconnessione, lettura, cambio o rimozione della cartella. Se viene selezionata durante un trasferimento, abortire prima del commit, conservare asset completi/checkpoint e lasciare il globale in pausa.

**Vincolo UI File locali / box RD-13:** la sezione «File locali» e i suoi tre pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org» sono fuori ambito e intoccabili. Non modificare descrizione dinamica, stato, progress bar, markup, handler, ordine o comportamento e non integrare quei pulsanti nel prototipo. Aggiungere dopo la sezione esistente un box di stato RD-13 indipendente: il verde compare soltanto quando la cartella locale è collegata e accessibile; il rosso può comparire con o senza cartella se esiste un errore RD-13. Senza cartella e senza errori non mostrare alcun box. Il box comunica soltanto lo stato RD-13; non sostituisce i messaggi dinamici di File locali e non ne eredita i controlli. La presenza/riconnessione della cartella influenza esclusivamente il gate interno RD-13.

### Fase 4 — Rollback verificabile

Usare un flag centrale distinto per prototipo e produzione. Con flag prototipo spento, il Reader torna al percorso Archive.org legacy. Il rollback non deve cancellare automaticamente database, asset, preferenze o checkpoint; deve disattivare immediatamente lookup e scheduler RD-13 e non richiedere modifiche ai fascicoli. Verificare anche la riattivazione esplicita e l'assenza di avvii automatici. Nessun Service Worker nel primo rilascio.

### Fase 5 — Verifica end-to-end dell'issue 1

Completare prima i controlli automatici: suite Node, gate locale, isolamento dei namespace, integrità, atomicità, ripresa, quota, fallback e diff video. Poi una sola verifica browser consolidata del prototipo completo: lettura normale, immagini/font, ReadingView, video invariato, trasferimento reale, pausa/ripresa/interruzione, chiusura/riapertura, cache offline, cartella locale reale, permessi da riconnettere, file mancanti/corrotti, fallback Archive.org, cancellazione isolata e rollback. Per i dispositivi Android applicare la sessione unica prevista da RL-30; non ripetere test CORS/IndexedDB già superati.

### Fase 6 — Promozione della stessa implementazione sul sito principale

Soltanto dopo il superamento dei gate e la verifica completa dell'issue 1, promuovere sul sito principale la stessa implementazione già provata, senza riscriverla o duplicarla. L'attivazione resta centrale, controllata e progressiva. Il globale manuale è candidato sul Pixel 10a soltanto senza cartella locale; sul Lenovo il bulk globale resta disabilitato. Il percorso Archive.org e il rollback devono restare disponibili.

## 4. Rollback obbligatorio ma semplice

- Un flag centrale disattiva immediatamente coda e lookup della nuova cache.
- Il percorso Archive.org originale resta sempre disponibile e non viene riscritto.
- I dati RD-13 sono isolati in un database/versione dedicata; il rollback non li cancella automaticamente.
- Il commit di rollback ripristina il comportamento legacy senza richiedere modifiche ai 172 fascicoli.
- Se durante l'implementazione si introducesse un Service Worker (non previsto nel primo prototipo), occorre anche un percorso compatibile che lo disattivi e lo disregistri; evitare questa complessità finché non è indispensabile.

## 5. Criteri di completamento

- Flag disattivato o API non disponibili: Reader, immagini, font e video seguono il percorso legacy.
- Un solo scheduler coordina globale e fascicolo, senza duplicati o starvation.
- Nessuna risorsa incompleta o non verificata viene servita dalla cache.
- Quota insufficiente, errori CORS/rete o chiusura scheda non corrompono i dati e non bloccano il Reader.
- Il pilota issue 1 + font supera controlli automatici e unica verifica consolidata su Lenovo e Pixel.
- Con cartella locale configurata, il resolver locale prevale, RD-13 resta completamente inattivo e i mancanti usano direttamente Archive.org.
- La cancellazione RD-13 non modifica handle, indice, permessi o contenuti della cartella locale.
- Il rollback è verificato e il percorso Archive.org è ripristinato.
- Solo allora si rende disponibile il download globale manuale progressivo, esclusivamente senza cartella locale configurata: nessun avvio automatico e comandi espliciti.

## 6. Vincoli permanenti

- Internet Archive resta l'unica fonte remota e il fallback.
- Solo immagini e font: video completamente esclusi.
- Nessuna modifica alle immagini originali, ai mapping editoriali o ai titoli.
- Nessun provider, proxy o servizio con costi potenziali.
- Nessun download massivo prima del pilota.
- Reader sempre prioritario; cache e downloader sono miglioramenti opzionali, mai prerequisiti per leggere.
- La cartella locale è una fonte indipendente e prioritaria; RD-13 non può mai modificarla, sostituirla o interferire con essa.
