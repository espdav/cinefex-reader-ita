# RD-13 — Cache locale progressiva di immagini e video da Internet Archive

**Stato:** progettazione riformulata da zero; implementazione non avviata.  
**Principio:** Internet Archive resta l'unica fonte remota degli originali e il fallback permanente. Il browser conserva copie locali per velocizzare le visite successive; non si trasferiscono asset nel repository né su provider esterni.

## 1. Risposta di fattibilità

**Sì, per le immagini è tecnicamente realizzabile.** La combinazione più adatta è Service Worker + Cache API, con IndexedDB per registrare la coda e il suo avanzamento. Il Service Worker intercetta le richieste delle pagine controllate, comprese le richieste di immagini verso un dominio esterno, e può restituire una risposta già memorizzata. Se la cache non contiene l'immagine, la richiesta passa a Internet Archive; la risposta può essere memorizzata per gli accessi successivi.

La cache del browser non è RAM: è storage locale gestito dal browser. Non è illimitata e non è garantita. Il browser decide la quota, può espellere dati in condizioni di pressione dello spazio e può comportarsi diversamente in navigazione privata. `navigator.storage.estimate()` permette una stima; `navigator.storage.persist()` può chiedere una persistenza più forte, ma il browser può negarla.

**Il download dell'intera libreria non deve partire automaticamente alla prima visita.** Le dimensioni lorde note sono circa 14,65 GB tra immagini, video e font. È possibile progettare una coda che scarichi progressivamente mentre il sito resta aperto, ma deve essere attivata esplicitamente, avere limiti di spazio/banda, mostrare il progresso e potersi sospendere. Dopo l'attivazione potrà riprendere alle visite successive; non va promesso che continui dopo la chiusura del browser.

**I video non sono ancora approvati per la cache.** I player possono usare richieste HTTP Range e risposte 206 parziali. La gestione di seek e streaming richiede una logica specifica. I video resteranno su Archive.org finché un pilota separato non dimostrerà la correttezza della cache Range.

## 2. Cosa abbiamo verificato nel repository

- I 172 `data.js` contengono 57.334 voci `ISSUE.localAssets`.
- 56.399 immagini hanno 7.602.882.516 byte dichiarati (circa 7,08 GiB).
- 935 risorse video/font hanno 7.050.036.175 byte dichiarati.
- Totale lordo delle risorse mappate: 14.652.918.691 byte. Non è ancora un totale netto deduplicato.
- Issue 1: 154 immagini, 34.471.243 byte dichiarati; è il campione iniziale del pilota.
- `BROWSE_SOURCES` contiene 958 riferimenti per 239.524.040 byte, già inclusi nel mapping complessivo e non da sommare.
- L'audit dei 172 `reading.js` ha contato 9.382 riferimenti immagine: 9.379 corrispondono a URL in `ISSUE.localAssets`; tre eccezioni restano da riconciliare (issue 5, 75 e 86).
- L'applicazione usa già `CinefexSources` per le cartelle locali e gli archivi ZIP. Il nuovo sistema deve essere indipendente da quel meccanismo e non deve duplicare i suoi blob o alterare i mapping esistenti.
- Non risulta presente un Service Worker applicativo nel repository. La registrazione dovrà rispettare il percorso GitHub Pages `/cinefex-reader-ita/`.

## 3. Limiti tecnici che determinano il progetto

### 3.1 Immagini Archive.org e CORS

Un'immagine può essere visualizzata cross-origin anche quando JavaScript non può leggerne i byte. Un Service Worker che controlla la pagina può intercettare la richiesta. Per una richiesta `no-cors`, la risposta può essere opaque: `Cache.put()` consente di conservarla, ma il codice non può leggere status, header o body. `Cache.add()`/ `addAll()` non accettano questo tipo di risposta.

Conseguenza: non si può dichiarare verificata una risposta opaque usando CRC32 o byte length. Il pilota deve confermare il successo attraverso il caricamento e la decodifica effettiva dell'immagine, eliminando dalla cache gli elementi che falliscono. Se Archive.org consente una risposta CORS leggibile su determinati endpoint, si potrà usare anche la verifica dei metadati; non va presunto senza test.

### 3.2 Quote e persistenza

Le API Cache e IndexedDB condividono il sistema di storage del browser. La quota è specifica del browser/dispositivo e le stime non sono esatte. La persistenza può essere negata; la navigazione privata e le politiche di alcuni browser possono eliminare i dati. Il Reader deve quindi funzionare correttamente con cache vuota o cancellata, e non può considerare la cache come unica copia di una risorsa.

### 3.3 Download in background

La coda può procedere a bassa priorità mentre la pagina è aperta, senza bloccare la navigazione. Un Service Worker può essere terminato dal browser quando non serve; non è un processo sempre attivo. Background Fetch è sperimentale e con supporto limitato: non verrà usato come requisito del sistema. Il progetto memorizzerà la coda e riprenderà quando l'utente riapre il sito.

### 3.4 Video e richieste Range

Le richieste Range consentono al player di ottenere porzioni del video e saltare a punti diversi. Per rispondere dalla cache occorre conoscere e servire correttamente gli intervalli, restituendo status 206 e header Content-Range. Una risposta opaque non permette di leggere o ricostruire i byte necessari. Il supporto video resta quindi una fase separata e condizionata ai test su Archive.org.

## 4. Architettura proposta

1. **Service Worker circoscritto:** file ospitato sotto la directory del progetto e scope limitato a `/cinefex-reader-ita/`. Intercetta soltanto richieste GET agli host e percorsi Archive.org esplicitamente autorizzati.
2. **Cache Storage dedicata:** cache nominata e versionata, separata dalla cache dell'applicazione. Le chiavi sono gli URL originali esatti; niente riscrittura di `data.js`, `reading.js`, `BROWSE_SOURCES` o HTML.
3. **Cache on-demand:** ogni risorsa immagine caricata normalmente viene conservata dopo il passaggio dalla rete. Alle visite successive, se la risposta è disponibile e valida, viene servita localmente; altrimenti si usa Archive.org.
4. **Prefetch esplicito:** coda distinta dalla cache on-demand. L'utente potrà scegliere il fascicolo corrente o l'intero catalogo. Dopo l'abilitazione, il processo riprenderà nelle visite successive.
5. **Stato in IndexedDB:** elenco URL, completamenti, errori, tentativi e cursore di ripresa. Non conservare una seconda copia dei Blob in IndexedDB.
6. **Controllo dello spazio:** leggere quota e uso prima e durante la coda; mantenere margine libero, fermarsi prima dell'esaurimento e gestire `QuotaExceededError`. Richiedere persistenza soltanto dopo una scelta esplicita.
7. **Fallback invariato:** cache miss, risposta non valida, errore di rete o cache espulsa devono ricondurre al normale URL Archive.org. Nessuna pagina deve restare incompleta in attesa del prefetch.
8. **Video separati:** nessun caching video finché non è disponibile un percorso Range verificato. I font possono essere introdotti dopo il pilota immagini, con cache delle risposte complete.

## 5. Piano operativo

### Fase A — Verifica endpoint e browser
- [ ] Verificare immagini Archive.org rappresentative: redirect, CORS, risposte opaque, errori, caricamento e decodifica.
- [ ] Verificare che il Service Worker nello scope GitHub Pages intercetti le richieste delle pagine e degli iframe del Reader.
- [ ] Verificare quote, `estimate()`, `persist()`, Cache API e IndexedDB nei browser di riferimento.
- [ ] Testare endpoint video con HEAD e Range; classificare quelli compatibili e non compatibili.
- [ ] Riconciliare le tre eccezioni ReadingView e produrre l'elenco deduplicato degli URL candidati.

### Fase B — Pilota immagini issue 1
- [ ] Implementare il prototipo con flag disattivato per default.
- [ ] Aggiungere cache on-demand delle immagini senza modificare il percorso legacy.
- [ ] Aggiungere prefetch esplicito delle 154 immagini dell'issue 1, con concorrenza bassa, pausa/ripresa e checkpoint.
- [ ] Confermare caricamento/decodifica di ogni immagine; rimuovere dalla cache le risposte che falliscono.
- [ ] Misurare tempi, richieste e byte con cache fredda e calda, anche mentre l'utente cambia pagina.
- [ ] Verificare zoom, ReadingView, browse, iframe, modalità IT/EN, perdita di rete, cache cancellata e riapertura con coda incompleta.
- [ ] Eseguire una verifica browser consolidata e confrontare il risultato con il comportamento attuale.

### Fase C — Video e font
- [ ] Separare font e video dal percorso immagini.
- [ ] Se CORS rende leggibili i byte video, valutare cache del file completo e risposte Range 206 ricostruite.
- [ ] Se i byte restano opaque o il comportamento Range non è dimostrabile, lasciare il video direttamente su Archive.org.
- [ ] Non avviare prefetch massivo dei video.

### Fase D — Estensione controllata
- [ ] Dopo un pilota positivo, estendere la cache on-demand a tutti i fascicoli.
- [ ] Rendere il prefetch dell'intera libreria un'azione esplicita, non un effetto automatico della prima visita.
- [ ] Abilitare l'intero catalogo soltanto se spazio stimato, quote, margine, traffico e test dimostrano sostenibilità.
- [ ] Mantenere sempre Archive.org come fonte e fallback, anche dopo il completamento della cache.

## 6. Sicurezza e rollback

- Il flag della nuova funzione resta disattivato per default fino alla verifica del pilota.
- Il Service Worker accetta soltanto GET e URL Archive.org nella allowlist; non intercetta navigazioni, API, credenziali o richieste di altri domini.
- La cache ha namespace Cinefex dedicato; pulizia e rollback non devono cancellare cache di altri siti.
- Ogni fase viene introdotta con commit atomici su `main`, senza force push. Il percorso legacy deve restare utilizzabile senza dipendere dal nuovo sistema.
- In caso di regressione: disattivare il flag, ripristinare il pass-through di rete, rimuovere la registrazione del Service Worker e, solo se richiesto, cancellare la cache Cinefex. Verificare il ritorno al caricamento diretto da Archive.org.
- I dati già scaricati possono restare inerti dopo il rollback; non è necessario cancellarli automaticamente.

## 7. Criteri di completamento

- [ ] Cache on-demand immagini issue 1 corretta e trasparente, con fallback Archive.org.
- [ ] Prefetch esplicito, riprendibile e controllabile, senza bloccare la navigazione.
- [ ] Cache calda sensibilmente più rapida della cache fredda e del percorso di rete, misurata in condizioni confrontabili.
- [ ] Nessun errore o peggioramento nella resa di pagine, zoom, ReadingView, browse e modalità IT/EN.
- [ ] Quote, persistenza, cancellazione e navigazione privata gestite senza promesse di conservazione assoluta.
- [ ] Video serviti dalla cache soltanto se Range e integrità sono dimostrati; in caso contrario restano su Archive.org.
- [ ] Rollback provato e comportamento legacy ripristinabile.
- [ ] Estensione al catalogo autorizzata soltanto dopo i risultati del pilota.

## 8. Riferimenti tecnici

- [MDN — Service Worker API](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers)
- [MDN — Cache API](https://developer.mozilla.org/en-US/docs/Web/API/Cache)
- [MDN — Cache.put e risposte opaque](https://developer.mozilla.org/en-US/docs/Web/API/Cache/put)
- [MDN — Quote ed espulsione dello storage](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)
- [MDN — StorageManager.estimate](https://developer.mozilla.org/en-US/docs/Web/API/StorageManager/estimate)
- [MDN — Background Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Background_Fetch_API)
- [MDN — HTTP Range requests](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Range_requests)
- [web.dev — Range requests nei Service Worker](https://web.dev/articles/sw-range-requests)
- [Chromium — ritiro della proposta di deprecazione di Background Fetch](https://groups.google.com/a/chromium.org/g/blink-dev/c/CpXXaJh5Rq8)
