# RD-13 — Download globale e cache locale di immagini e font

**Stato:** inventario e manifest completati; prototipo isolato del pilota implementato e controllato staticamente; esecuzione browser del pilota ancora da fare.  
**Obiettivo:** al primo accesso avviare un prefetch globale best-effort di immagini e font, limitato dal budget configurabile e dalla quota effettiva del browser; non è garantita la conservazione contemporanea dell'intero catalogo. La visita di un articolo/fascicolo assegna priorità immediata alle sue risorse mancanti. Le due code condividono scheduler, stato e storage; nessun URL deve essere scaricato due volte. I file completi restano disponibili dopo la chiusura e la coda riprende i mancanti al successivo accesso. Quando il budget è raggiunto il prefetch globale si sospende, senza ciclo continuo di espulsione e riscaricamento.

## 1. Ambito e dati già verificati

- Inclusi esclusivamente 55.651 URL immagine e 4 URL font OTF unici: 55.655 risorse, 7.593.418.957 byte dichiarati (circa 7,0719 GiB), prima di deduplicazione per contenuto.
- Tutte le 172 copertine della home sono nel manifest candidato `data/rd13/manifest-candidate.json`.
- Esclusi 751 video, 751 poster `local-media` e qualsiasi modifica a `reader.js`, player, seek, Range o fallback video.
- CORS: 12/12 campioni leggibili, con byte/CRC32 conformi, su Chrome desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Un errore isolato Pixel non si è riprodotto. Il campione non certifica ogni URL, quindi il downloader deve gestire gli errori per singola risorsa e lasciare il fallback. Non ripetere la diagnostica manuale.
- IndexedDB: scrittura/lettura e persistenza del campione dopo chiusura/riapertura confermate su Lenovo e Pixel. `navigator.storage.persist()` è stato negato sul Pixel: nessuna garanzia di conservazione assoluta.
- Quota Storage API stimata disponibile su entrambi: 10.737.418.240 byte; non equivale allo spazio fisico libero. Spazio fisico comunicato dall'utente: Pixel 10a 32 GB liberi (96/128 GB usati), Lenovo TB-8705F 8,41 GB liberi (23,59/32 GB usati). Il catalogo lordo richiede 7.593.418.957 byte (~7,59 GB): il margine nominale sarebbe ~24,41 GB sul Pixel e ~0,82 GB sul Lenovo, prima di overhead e variazioni. Il Lenovo non è candidato al download globale completo; limitare il suo uso a pilota e cache selettiva/prioritaria. Il Pixel resta candidato al rollout progressivo dopo pilota, sempre subordinato ai controlli runtime e senza garanzia di persistenza (`persist()` negato). Non servono altre misure manuali.
- Distribuzione per fascicolo: 138–857 riferimenti, mediana 232; 24,55–91,98 MB dichiarati, mediana 43 MB.
- Audit del codice: `local-source.js` mantiene gli asset locali risolti in LRU RAM da 48 MiB; `remote-media.js` tratta richieste della pagina fino a 100 URL. Non riutilizzare questi meccanismi come coda bulk.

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

Usare inizialmente **IndexedDB**, già verificato sui due dispositivi reali. Conservare nella stessa transazione il Blob completo e i metadati di stato per URL. Ogni risorsa viene trattata singolarmente: dimensione massima dichiarata nel catalogo circa 9,3 MB, evitando buffer aggregati e archivi in memoria.

Prima del commit verificare risposta HTTP, MIME atteso, byte e CRC32. Una risorsa è servibile soltanto se Blob e metadati risultano entrambi registrati; un trasferimento interrotto o un errore non lascia uno stato «completo». Non memorizzare risposte opaque. Se la risposta non è CORS-readable, mantenere l'URL Archive.org e proseguire con le altre risorse.

Prima dell'avvio e durante il lavoro consultare `navigator.storage.estimate()`; lasciare un margine prudenziale, fermarsi su quota insufficiente o `QuotaExceededError` e non cancellare dati preesistenti. `usage` e `quota` descrivono lo storage stimato dell'origine, non la cache HTTP interna del browser né lo spazio fisico del dispositivo. Non subordinare il Reader a `persist()`: la richiesta negata non blocca il funzionamento, ma la UI deve descrivere la cache come best-effort.

**Budget differenziato per dispositivo:** il Pixel 10a dispone di 32 GB fisici liberi e può essere candidato al download globale progressivo dopo il pilota; la negazione di `persist()` impone comunque una cache best-effort, con fallback sempre disponibile. Il Lenovo TB-8705F dispone di 8,41 GB liberi: rispetto ai ~7,59 GB lordi del catalogo, resterebbero soltanto ~0,82 GB prima di overhead e variazioni. Non avviare quindi il bulk globale completo sul Lenovo. Dopo il pilota, limitarlo a risorse prioritarie/fascicoli visitati entro un budget conservativo, rispettando quota Storage API, margine configurato e arresto immediato su `QuotaExceededError`. Il Reader resta utilizzabile anche senza cache.

### 2.3 Integrazione e fallback

- Integrare il lookup persistente nei resolver esistenti di immagini e font, senza introdurre un secondo percorso di visualizzazione.
- Mantenere inalterati URL originali, `data.js`, `reading.js`, `BROWSE_SOURCES`, HTML e codice video.
- Il resolver prova la risorsa locale solo se risulta completa e verificata; altrimenti usa l'URL Archive.org originale.
- Feature flag centrale, disattivato per default durante prototipo e pilota. Con flag spento il Reader deve comportarsi esattamente come oggi.
- Nel primo prototipo evitare Service Worker, OPFS, Dedicated Worker, Web Locks e BroadcastChannel: introdurli solo se un limite misurato rende insufficiente la soluzione minima. Nessun framework browser o pipeline di test nuova.

### 2.4 Budget configurabile, priorità di visita ed espulsione LRU

Il download globale RD-13 ha un tetto applicativo configurabile nelle preferenze del Reader: **1–8 GB, default 6 GB**, con un unico slider e input numerico sincronizzati e salvataggio automatico (debounce breve, senza pulsante Salva). Usare GB decimali (1 GB = 1.000.000.000 byte). Conservare il solo valore scalare nelle preferenze localStorage; non usare localStorage per i dati binari. Il budget è applicato alla somma esatta dei `Blob.size` RD-13: il conteggio interno resta indispensabile per il downloader e LRU, ma non viene mostrato come seconda misura di archiviazione.

La UI mostra una sola barra **«Archiviazione utilizzata dal sito»**, con `usage / quota` restituiti da `navigator.storage.estimate()`. La scala massima è dinamica e corrisponde alla `quota` stimata dal browser in uso: non impostare un tetto fisso di 10 GB, non derivare la quota dal nome/user-agent del browser e non calcolare limiti teorici del disco. `usage` comprende già i dati RD-13 insieme agli altri dati di archiviazione dell'origine; non sommare nuovamente il conteggio RD-13. La quota è specifica dell'implementazione e può variare: in Firefox il limite best-effort può essere condiviso tra gli origin dello stesso gruppo di siti. I valori sono stime, non misure esatte; non comprendono necessariamente la cache HTTP interna del browser e non indicano RAM o spazio fisico libero del dispositivo.

Aggiornare la barra all'apertura delle impostazioni e dopo operazioni cache concluse (download, eviction o cancellazione), senza polling continuo. Se `navigator.storage.estimate()` manca, fallisce o non restituisce valori utilizzabili, mostrare «Non disponibile» per la barra e continuare normalmente con budget interno, cache e Reader. La stima è informativa e ausiliaria per il controllo runtime: non sostituisce il conteggio esatto RD-13 né la gestione di `QuotaExceededError`; `usageDetails` può essere ignorato e non deve diventare una dipendenza.

**Interfaccia proposta — sezione «Cache» nelle impostazioni**

1. **Archiviazione utilizzata dal sito.** Una sola barra `usage / quota` da `navigator.storage.estimate()`, con scala dinamica sulla quota restituita dal browser. Aggiornarla all'apertura delle impostazioni e dopo operazioni cache concluse, senza polling. Se API, chiamata o valori non sono disponibili, mostrare «Non disponibile». È una stima dello storage dell'origine: comprende già RD-13 e gli altri dati di storage dell'origine, non include necessariamente la cache HTTP interna del browser e non rappresenta RAM o spazio fisico libero.
2. **Limite download globale.** Mostrare il valore corrente (per esempio «6 GB») ben visibile sopra lo slider e allineato a destra. Sotto lo slider mostrare soltanto gli estremi: «1 GB» all'estremità sinistra e «8 GB» all'estremità destra. Non ripetere «1–8 GB» accanto al valore corrente e non collocare il valore corrente lateralmente allo slider: posizione e gerarchia devono rendere immediatamente chiaro che 6 GB è la selezione attuale e 1/8 GB sono i limiti. Un campo numerico sincronizzato può consentire l'inserimento preciso, ma deve restare chiaramente associato al valore corrente e non duplicarlo in modo confuso. Autosalvataggio, nessun pulsante Salva. Il limite si applica alla somma esatta dei `Blob.size` RD-13; il conteggio resta interno per budget/LRU e non appare come una seconda barra.
3. **Cancella cache.** Pulsante in fondo alla sezione, con conferma esplicita: «Cancellare la cache di Cinefex Reader? Verranno eliminate tutte le immagini e i font salvati per la lettura offline e i relativi dati di download. Le risorse potranno essere scaricate nuovamente durante l'utilizzo del Reader. Le impostazioni, le traduzioni e la cartella locale non verranno modificate. La cache HTTP gestita dal browser non verrà cancellata.»

Il comando elimina **tutta la cache gestita direttamente da Cinefex**, non soltanto i download RD-13: asset, progressi, checkpoint, metadati e ogni altro store/namespace di cache applicativo eventualmente introdotto. Non promettere né tentare di cancellare la cache HTTP interna di Chrome/Firefox o dati appartenenti ad altri siti/origini: una pagina web non dispone di un comando legittimo per svuotare indiscriminatamente tali dati. Preservare sempre preferenze (inclusi budget e flag RD-13), traduzioni, cartella locale e dati non classificati come cache. Coordinare la pulizia con download e scritture concorrenti tramite generation/epoch; ogni trasferimento iniziato prima della cancellazione deve scartare il commit se l'epoch è cambiato. Cancellare soltanto store/namespace Cinefex esplicitamente posseduti; vietati `caches.delete()` indiscriminato, `navigator.storage` usato per svuotare l'origine, `localStorage.clear()` e `indexedDB.deleteDatabase()`.

**Priorità di visita**
- Alla visita di un articolo, promuovere le risorse immagine/font associate a quell'articolo; alla visita del fascicolo fuori da un articolo, promuovere tutte le risorse del fascicolo. Riutilizzare soltanto associazioni deterministiche già disponibili nei dati del Reader; se non è possibile isolare in modo affidabile l'articolo, usare la coda dell'intero fascicolo, senza inventare mapping.
- Le risorse del contenuto attivo sono protette dall'espulsione per la durata della visita/uso. La coda globale è subordinata e si sospende quando il budget non consente altre risorse; non deve sottrarre spazio al contenuto richiesto né innescare cicli di download/espulsione. Il prefetch globale procede in ordine deterministico finché raggiunge il budget, poi resta sospeso: non espelle asset soltanto per continuare a scaricare risorse successive. Lo spazio si libera tramite LRU quando un contenuto visitato richiede risorse mancanti, oppure quando l'utente aumenta il budget.
- Prima di aggiungere una risorsa, calcolare lo spazio applicativo necessario dal byte dichiarato nel manifest. Se il budget sarebbe superato, espellere le risorse RD-13 complete meno recentemente usate (LRU), escluse quelle protette/attive, fino a rientrare nel tetto. Aggiornare lastAccess con scritture parsimoniose o raggruppate, non per ogni singolo accesso se ciò produce overhead eccessivo.
- La risorsa nuova è servibile soltanto dopo fetch CORS leggibile, verifica HTTP/MIME/byte/CRC32 e commit completo. Le risorse espulse non sono perse editorialmente: vengono recuperate da Archive.org quando richieste di nuovo.
- La quota effettiva del browser è un limite indipendente dal budget. Controllare estimate() prima e durante i trasferimenti, mantenere un margine conservativo e gestire sempre QuotaExceededError. In caso di errore, interrompere il bulk; se possibile espellere ulteriori asset non attivi e tentare una sola volta la scrittura, altrimenti usare il fallback remoto. Non promettere spazio fisico disponibile né persistenza assoluta.
- Coordinare pulizia, eviction e download concorrenti con un contatore generation/epoch nel meta store. La cancellazione incrementa l'epoch e svuota asset e progressi nella stessa transazione, conservando nel meta store il record di epoch aggiornato; ogni download cattura l'epoch all'avvio e lo ricontrolla prima del commit, scartando il risultato se è cambiato. Nessun download tardivo può ricreare dati dopo la pulizia.
- Per evitare perdita non necessaria di asset già presenti, l'eviction può essere eseguita in transazioni brevi per gruppi limitati; la risorsa in ingresso resta comunque invisibile fino al proprio commit atomico. Un errore dopo l'eviction lascia al massimo una cache più piccola, mai record parziali o contenuti corrotti; il fallback Archive.org mantiene la lettura.

## 3. Piano minimo di implementazione

### Stato implementazione — prototipo isolato

Creato `diagnostics/rd13/prototype.html`, pagina indipendente dal Reader con manifest statico di 154 immagini issue 1 e quattro font (158 URL; 34.617.643 byte dichiarati). Offre avvio manuale, priorità issue 1, pausa, ripresa e arresto. Usa IndexedDB dedicato, un solo trasferimento alla volta, verifica HTTP/MIME/byte/CRC32 e commit atomico di Blob e metadati; ricostruisce i completati solo da record coerenti, applica retry/backoff agli errori temporanei e si arresta su quota insufficiente. La coda issue ha priorità con fairness (massimo cinque risorse consecutive prima di servire la coda globale). Il lookup cache è integrato in `assets/js/local-source.js` dietro il flag `cinefex-rd13-enabled`, spento per default; la pagina pilota consente di attivarlo soltanto dopo 158/158 record completi e di disattivarlo senza cancellare i dati. A flag spento il Reader segue il percorso legacy; a flag acceso, solo immagini/font esatti con record completi e metadati coerenti vengono serviti da IndexedDB, mentre ogni miss/errore ricade su Archive.org. Nessun download automatico e nessuna modifica al percorso video.

Controlli statici già eseguiti: sintassi JavaScript valida; 154 immagini e 4 font; 158 URL unici; tutti i 154 record immagine corrispondono a `issues/1/data.js`; totale 34.617.643 byte; video assenti; commit atomico, verifica dei record e fairness presenti. Questi controlli non sostituiscono il pilota browser, ancora da eseguire.

### Passo A — Prototipo isolato, flag disattivato

1. Aggiungere il modulo RD-13 senza cambiare il percorso legacy.
2. Implementare database IndexedDB, scheduler condiviso, priorità globale/fascicolo e deduplicazione per URL.
3. Implementare trasferimento singolo, verifica, commit atomico, pausa/ripresa, backoff e controllo quota.
4. Integrare il resolver in modalità opt-in; mantenere il fallback remoto in ogni ramo d'errore.
5. Aggiungere stato essenziale: inattivo, in corso, in pausa, parziale, completo, errore quota/rete.
6. Integrare nelle impostazioni un'unica barra `usage/quota` dinamica dell'origine e un unico slider/input per il budget download 1–8 GB (default 6 GB), con autosalvataggio; aggiornare la barra all'apertura e dopo operazioni cache, con fallback «Non disponibile» se Storage API manca o fallisce. Non mostrare un secondo contatore RD-13 come barra.

### Passo B — Verifiche automatiche

Eseguire una sola volta i controlli pertinenti:
- manifest: 55.655 URL attesi, categorie ammesse, byte/CRC presenti, nessun video o poster locale;
- scheduler: priorità fascicolo, coalescenza, nessuna richiesta duplicata, fairness della coda globale;
- storage: commit atomico, CRC/byte errati, interruzione, ripresa, quota piena e record incompleto non servibile;
- fallback: flag spento, API assente, CORS fallito e storage non disponibile;
- sintassi dei file modificati e diff che confermi l'assenza di modifiche al percorso video.

Usare test deterministici con fetch/storage simulati dove possibile. Non ripetere test manuali già eseguiti.

### Passo C — Unico pilota limitato

Usare le 154 immagini dell'issue 1 (circa 34,47 MB dichiarati) e i quattro font. Verificare una volta:
- coda globale e promozione del fascicolo condividono i trasferimenti;
- tutte le risorse del fascicolo sono incluse, anche se le pagine non vengono aperte;
- chiusura/riapertura conserva i file completati e riprende i mancanti;
- le risorse completate vengono lette localmente e quelle mancanti usano Archive.org;
- la lettura resta reattiva.

Fare una sola sessione manuale consolidata sul Lenovo TB-8705F e una sul Pixel 10a, riutilizzando le PWA già installate. Non ripetere diagnostica CORS, test IndexedDB isolati o controlli di persistenza già superati.

### Passo D — Rollout progressivo

Solo dopo i controlli automatici, il pilota sui due dispositivi e il rollback pronto:
- attivare il flag;
- ampliare il catalogo in blocchi deterministici, senza richieste concorrenti;
- controllare la quota residua prima di ogni blocco;
- fermarsi senza perdere i file verificati se spazio/rete non bastano;
- mostrare chiaramente stato parziale e controlli pausa/ripresa/arresto.

Il download globale non deve essere dichiarato completo finché tutte le risorse del manifest non sono verificate.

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
- Il rollback è verificato e il percorso Archive.org è ripristinato.
- Solo allora si abilita e si amplia il download globale progressivo.

## 6. Vincoli permanenti

- Internet Archive resta l'unica fonte remota e il fallback.
- Solo immagini e font: video completamente esclusi.
- Nessuna modifica alle immagini originali, ai mapping editoriali o ai titoli.
- Nessun provider, proxy o servizio con costi potenziali.
- Nessun download massivo prima del pilota.
- Reader sempre prioritario; cache e downloader sono miglioramenti opzionali, mai prerequisiti per leggere.
