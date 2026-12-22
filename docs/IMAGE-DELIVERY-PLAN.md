# RD-13 — Download globale e cache locale di immagini e font

**Stato:** inventario e manifest completati; campione CORS e persistenza IndexedDB verificati; implementazione non ancora iniziata.  
**Obiettivo:** al primo accesso avviare il download preventivo delle immagini e dei font di tutto il catalogo. La visita di un fascicolo assegna priorità immediata alle sue risorse mancanti. Le due code condividono scheduler, stato e storage; nessun URL deve essere scaricato due volte. I file completi restano disponibili dopo la chiusura e la coda riprende i mancanti al successivo accesso.

## 1. Ambito e dati già verificati

- Inclusi esclusivamente 55.651 URL immagine e 4 URL font OTF unici: 55.655 risorse, 7.593.418.957 byte dichiarati (circa 7,0719 GiB), prima di deduplicazione per contenuto.
- Tutte le 172 copertine della home sono nel manifest candidato `data/rd13/manifest-candidate.json`.
- Esclusi 751 video, 751 poster `local-media` e qualsiasi modifica a `reader.js`, player, seek, Range o fallback video.
- CORS: 12/12 campioni leggibili, con byte/CRC32 conformi, su Chrome desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Un errore isolato Pixel non si è riprodotto. Il campione non certifica ogni URL, quindi il downloader deve gestire gli errori per singola risorsa e lasciare il fallback. Non ripetere la diagnostica manuale.
- IndexedDB: scrittura/lettura e persistenza del campione dopo chiusura/riapertura confermate su Lenovo e Pixel. `navigator.storage.persist()` è stato negato sul Pixel: nessuna garanzia di conservazione assoluta.
- Quota stimata disponibile su entrambi: 10.737.418.240 byte. Margine nominale rispetto al catalogo lordo: 3.143.999.283 byte (2,93 GiB; 29,28%). È una stima browser, non spazio fisico garantito; non serve un'altra rilevazione manuale.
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

Prima dell'avvio e durante il lavoro consultare `navigator.storage.estimate()`; lasciare un margine configurabile, fermarsi su quota insufficiente o `QuotaExceededError` e non cancellare dati preesistenti. Non subordinare il Reader a `persist()`: la richiesta negata non blocca il funzionamento, ma la UI deve descrivere la cache come best-effort.

### 2.3 Integrazione e fallback

- Integrare il lookup persistente nei resolver esistenti di immagini e font, senza introdurre un secondo percorso di visualizzazione.
- Mantenere inalterati URL originali, `data.js`, `reading.js`, `BROWSE_SOURCES`, HTML e codice video.
- Il resolver prova la risorsa locale solo se risulta completa e verificata; altrimenti usa l'URL Archive.org originale.
- Feature flag centrale, disattivato per default durante prototipo e pilota. Con flag spento il Reader deve comportarsi esattamente come oggi.
- Nel primo prototipo evitare Service Worker, OPFS, Dedicated Worker, Web Locks e BroadcastChannel: introdurli solo se un limite misurato rende insufficiente la soluzione minima. Nessun framework browser o pipeline di test nuova.

## 3. Piano minimo di implementazione

### Passo A — Prototipo isolato, flag disattivato

1. Aggiungere il modulo RD-13 senza cambiare il percorso legacy.
2. Implementare database IndexedDB, scheduler condiviso, priorità globale/fascicolo e deduplicazione per URL.
3. Implementare trasferimento singolo, verifica, commit atomico, pausa/ripresa, backoff e controllo quota.
4. Integrare il resolver in modalità opt-in; mantenere il fallback remoto in ogni ramo d'errore.
5. Aggiungere stato essenziale: inattivo, in corso, in pausa, parziale, completo, errore quota/rete.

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
