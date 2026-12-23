# RD-13 — Download globale e cache locale di immagini e font

**Stato:** inventario e manifest completati; prototipo isolato corretto per la macchina a stati globale e le code indipendenti; prototipo UX interattivo allineato al design system pronto; test deterministici iniziali disponibili; verifiche storage/epoch/fallback e pilota browser ancora da completare.  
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
- **Requisito di sicurezza non ancora soddisfatto dal resolver attuale:** `assets/js/local-source.js` cerca nella cartella quando `root` è disponibile, ma se il file non viene trovato prosegue verso `rd13Blob()`; se `needsPermission` è true e `root` è assente, può consultare RD-13 direttamente. La cache potrebbe quindi essere usata al posto del fallback Archive.org, pur senza modificare i file locali. Non considerare sicura l'integrazione/attivazione RD-13 finché il gate non è implementato e testato.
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

La sezione «Cache» deve stare nel dialogo «Informazioni su questo lettore», subito dopo i disclaimer e prima di «Visualizzazione predefinita»; nel codice corrente la posizione è tra `.about-project` e `.view-preference` in `assets/js/reader-info.js`. La stessa gerarchia e disposizione devono essere riprodotte nell'anteprima isolata del prototipo, prima di trasferire la UI nel Reader.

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
7. Posizione: subito dopo i disclaimer e prima di «Visualizzazione predefinita». Prototipo interattivo in `diagnostics/rd13/ux-preview.html`, che riutilizza il CSS reale di `assets/css/reader-info.css` e i token di `assets/css/theme.css`; gli stati e i comandi sono simulati e non accedono alla cache o alla cartella locale reali.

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



### 2.6 Risorse conservate e conferma di cancellazione

La modalità cartella locale non cancella la cache RD-13. Tutte le risorse immagini/font già scaricate, complete e verificate restano in IndexedDB insieme ai metadati e ai progressi; i trasferimenti in corso vengono abortiti prima del commit e non diventano risorse disponibili. RD-13 non può consultare o usare queste risorse finché la cartella locale è configurata o in attesa di riconnessione. Se la cartella viene rimossa, le risorse conservate possono tornare utilizzabili secondo gli interruttori e lo stato globale (che richiede sempre ripresa/avvio esplicito).

La UI mantiene sempre visibile la barra «Risorse già scaricate», anche in modalità locale. Mostra il conteggio delle risorse RD-13 complete e verificate rispetto al manifest; in modalità locale è un riepilogo statico e non avanza. Non aggiungere testo secondario sotto la barra. La barra «Archiviazione utilizzata dal sito» resta separata e continua a mostrare `usage/quota` dell'origine browser.

Il solo comando di cancellazione è «Cancella cache», sempre visibile in ogni stato e senza descrizione o microcopy aggiuntivo. Alla pressione, una conferma esplicita comunica: «Saranno eliminate tutte le risorse già scaricate, se presenti, insieme ai dati della cache. La cartella locale e i suoi file non verranno modificati.» Confermando, si eliminano tutte le risorse RD-13 (anche quelle già complete/verificate), i metadati, code, progressi e checkpoint, con invalidazione generation/epoch per impedire commit tardivi. Preferenze, budget, flag, traduzioni, handle, indice, permessi e contenuti locali restano intatti.

## 3. Piano di implementazione

### Stato attuale — prototipo isolato

Il prototipo `diagnostics/rd13/prototype.html` usa un manifest di 154 immagini dell'issue 1 e quattro font condivisi (158 URL; 34.617.643 byte dichiarati). Il test confronta il manifest con entrambi i ReadingView nativi e garantisce che ogni URL immagine dichiarato dagli articoli sia incluso. Il confronto automatico con entrambi gli articoli nativi in `issues/1/reading.js` conferma che tutti i 90 URL immagine dichiarati nei due ReadingView sono inclusi; i restanti 64 URL immagine del manifest coprono gli altri asset immagine dell'issue. Il test controlla inoltre unicità URL, integrità dichiarata e assenza di video.

Le primitive di storage e trasferimento sono state estratte rispettivamente in `diagnostics/rd13/storage-core.js` e `diagnostics/rd13/transfer-core.js`. Il commit atomico asset+contabilità usa una singola transazione IndexedDB; il generation persistente impedisce commit obsoleti dopo la pulizia; la cancellazione del prototipo preserva preferenze e flag. La lettura dello stream è limitata a una risorsa e interrompe il body oltre il tetto per-asset. La logica dello scheduler è stata estratta in `diagnostics/rd13/core.js` e ora distingue la sessione globale dalle richieste prioritarie: pausa e interruzione bloccano soltanto la coda globale; la priorità dell'issue 1 continua anche a globale non avviato, in pausa o interrotto; l'interruzione conserva la coda on-demand e consente un nuovo avvio esplicito. Lo stato globale è salvato nello store `meta`; all'apertura un precedente stato `running` viene convertito e salvato come `paused`, senza ripresa automatica. Il checkpoint dei trasferimenti è ricostruito dai record asset completi e verificati. Il resolver `assets/js/local-source.js` resta opt-in con flag spento per default e fallback Archive.org. Nessuna modifica al percorso video.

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

### Fase 2 — Prototipo UX interattivo

**Completata, da riallineare alla nuova decisione di layout:** `diagnostics/rd13/ux-preview.html` è il prototipo interattivo della sezione Cache, collegato dalla pagina tecnica `diagnostics/rd13/prototype.html`. La nuova disposizione richiesta è: «Visualizzazione predefinita», «File locali», «Cache». La sezione Cache deve essere immediatamente sotto File locali; il prototipo simula la sezione locale senza accedere alla directory reale.

L'anteprima mostra:
- barra unica «Archiviazione utilizzata dal sito» con `usage/quota` reale quando disponibile e fallback «Non disponibile»;
- budget globale 1–8 GB, default 6 GB, slider e input numerico sincronizzati e autosalvataggio;
- stato/progresso globale e controlli contestuali Avvia/Pausa/Riprendi/Interrompi;
- «Cancella cache» con conferma, limitata al database pilota RD-13;
- stato alternativo di cartella locale configurata, simulato esplicitamente e senza accedere/modificare la cartella reale: RD-13 appare disattivato e i comandi globali non sono utilizzabili.

Il prototipo simula Avvia/Pausa/Riprendi/Interrompi, i toggle indipendenti, il budget sincronizzato, la modalità cartella locale e la conferma di cancellazione. La barra storage usa `navigator.storage.estimate()` se disponibile; i conteggi sono dimostrativi. La simulazione non apre/modifica directory, IndexedDB o preferenze. Non modifica il Reader di produzione né il percorso video.

### Fase 3 — Pilota manuale unico e limitato

Usare le 154 immagini dell'issue 1 (incluse tutte le immagini dei due articoli nativi, 90 URL ReadingView) e i quattro font. Eseguire una sessione consolidata su Lenovo TB-8705F e una su Pixel 10a, riutilizzando le PWA installate. Verificare:
- avvio, pausa, ripresa e interruzione globale; nessun avvio automatico dopo riapertura;
- chiusura/riapertura, conservazione dei record completi e ripresa dal checkpoint su comando;
- senza cartella locale: visita issue/articolo mentre globale è in pausa/interrotto e continuità della priorità on-demand;
- con cartella locale: risorse trovate nella cartella, fallback Archive.org per quelle mancanti e totale assenza di lookup, scritture, eviction e download RD-13;
- scelta della cartella durante un trasferimento RD-13: arresto senza commit e globale in pausa;
- «Cancella cache» non altera la cartella locale né i suoi permessi;
- lettura offline delle risorse disponibili e reattività del Reader.

Non ripetere CORS, test IndexedDB isolati o controlli di persistenza già superati.

### Fase 4 — Implementazione della UX e del sistema definitivo

Trasferire nel Reader la sezione Cache approvata in fase 2, nel dialogo `assets/js/reader-info.js`, immediatamente sotto la sezione «File locali». Mantenere invariati markup, controlli, handler e funzionamento di File locali; aggiungere la Cache dopo di essa.

Integrare:
- barra unica `usage/quota`, scala dinamica e fallback «Non disponibile»;
- slider e input sincronizzati 1–8 GB, default 6 GB, autosalvataggio;
- stato/progresso globale e comandi contestuali Avvia/Pausa/Riprendi/Interrompi;
- cancellazione cache RD-13 con conferma e generation/epoch;
- persistenza dei checkpoint e ripristino in pausa dopo riapertura.

Integrare il gate esclusivamente nel ramo RD-13 prima di qualsiasi lookup cache: se `connected` o `needsPermission`, RD-13 deve restituire immediatamente senza consultare IndexedDB, senza enqueue, download globale/on-demand, scrittura o eviction; il chiamante prosegue direttamente con Archive.org. Non modificare le funzioni del sistema File locali (scelta, scansione, indice, handle, permessi, lettura e rimozione). Se la cartella viene scelta durante un trasferimento, abortire senza commit e conservare i dati completi/checkpoint. Quando la cartella viene rimossa, l'on-demand può tornare operativo; il globale non riparte e richiede comando esplicito. «Cancella cache» elimina soltanto il database RD-13 e non modifica la cartella locale.

Il globale resta non avviato per default. Implementare LRU soltanto per richieste on-demand quando non è configurata una cartella locale e per riduzioni del budget; il globale si ferma al tetto senza eviction ciclica.

### Fase 5 — Rollout progressivo e differenziato

Solo dopo test automatici, anteprima UX, pilota e rollback verificato:
- abilitare il controllo globale manuale sul Pixel 10a soltanto quando non è configurata una cartella locale;
- mantenere sul Lenovo TB-8705F il bulk globale disabilitato;
- se la cartella locale viene selezionata, sospendere immediatamente RD-13 e non riprenderlo automaticamente alla sua rimozione;
- prima/durante ogni scrittura controllare budget, quota e margine; su quota insufficiente fermare il bulk e mantenere il fallback;
- conservare completati/checkpoint e rollback immediato tramite flag centrale.

Il download globale non deve essere dichiarato completo finché tutte le risorse del manifest non sono verificate.

### Fase 6 — Verifica finale consolidata

Nella sessione manuale prevista prima dell'abilitazione globale verificare su entrambi i dispositivi Reader, immagini/font, controlli globali ammessi, priorità on-demand soltanto senza cartella locale, precedenza e fallback della cartella locale, pausa/ripresa, chiusura/riapertura, offline, cancellazione e fallback. Non reinstallare la PWA. Se il Lenovo non supera il percorso downloader, disabilitare il bulk su quel dispositivo e mantenere il Reader utilizzabile.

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
