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
| RD-13 | Download preventivo globale e cache locale di immagini e font Archive.org, compatibile con Android datati | IN CORSO | 🟣 MASSIMA | Prima della ripresa di RD-03; dopo i gate CORS/storage, dispositivi e pilota | Reader/PWA Android, ReadingView, catalogo; issue 1–172 | Manifest deduplicato immagini/font, misure prestazionali, quote browser, matrice hardware/browser |
| **PROSSIMO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | RIMANDATO | 🔴 ALTA | Dopo completamento e verifica di RD-13 | 3 | RD-13; fascicolo 2 completato e verificato |
| RD-05 | Tradurre i fascicoli 4–10 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |

| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO



### RD-13 · Download preventivo globale e cache locale di immagini e font Archive.org

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima della ripresa di RD-03; Fase 1 completata, ora Fase 2 storage e benchmark · **Ambito:** immagini e font dell'intero catalogo, issue 1–172 · **Dipendenze:** manifest candidato e confronto globale completati; restano gate storage, dispositivi e pilota.

Obiettivo: avviare automaticamente alla prima visita il download globale di tutte le immagini e i font, indipendentemente dai fascicoli visitati; quando si visita un fascicolo, prefetchare subito tutte le sue risorse mancanti. Le due code sono priorità distinte di un unico scheduler, con registro URL e storage condivisi: i download già in corso vengono riutilizzati, quelli verificati saltati e la priorità del fascicolo non azzera né interrompe la coda globale. I file completati restano nello storage locale dopo la chiusura e quelli mancanti vengono ripresi alla riapertura. I video sono esclusi integralmente: il loro sistema di download, resolver, player, seek e fallback resta totalmente invariato. Internet Archive resta fonte e fallback. Il dettaglio tecnico e la ricerca sono in [docs/IMAGE-DELIVERY-PLAN.md](docs/IMAGE-DELIVERY-PLAN.md).

**Dispositivi Android reali di riferimento:** Lenovo TB-8705F, tablet dell'utente con la PWA già installata, e Google Pixel 10a dell'utente, da usare come dispositivo Android recente nella matrice RL-30. Il Lenovo resta la piattaforma reale primaria per i benchmark sul dispositivo datato; il Pixel 10a copre il confronto con hardware recente. Sul Lenovo non serve reinstallare la PWA: verificare direttamente il caricamento già installato. Sul Pixel verificare prima lo stato/installazione della PWA, senza presumere che sia già installata. Per entrambi registrare versione Android e Chrome, RAM e spazio disponibili, quota/API esposte; non dedurre questi valori dal modello. I due dispositivi non sostituiscono eventuali prove aggiuntive necessarie per definire l'effettivo limite di supporto fino a circa dieci anni. La soluzione deve inoltre essere valutata su telefoni e tablet Android fino a circa dieci anni di età, installati come PWA da Chrome e con RAM/CPU/storage limitati. La compatibilità non si presume da test desktop o emulatori. Il Reader deve restare reattivo e funzionare anche se il downloader o un'API opzionale non sono supportati; il download globale non può bloccare la lettura né materializzare l'intero archivio in RAM. La matrice hardware/browser, i limiti di memoria, concorrenza, spazio, batteria e stabilità restano gate separati. **CORS:** la diagnostica su Chrome 159 desktop e sul Lenovo TB-8705F (Android 10, Chrome 159) ha restituito 12/12 campioni CORS-readable, HTTP 200, byte e CRC32 conformi; tutte le immagini sono state decodificate e i quattro font caricati. È un superamento sui 12 URL e sui due ambienti provati, non una garanzia per l'intero catalogo o altri browser/nodi. Non usare risposte opaque per il bulk. **Storage desktop:** su Chrome 159 desktop `navigator.storage.persist()` è stato concesso. **Storage Lenovo:** `navigator.storage.estimate()` ha indicato circa 10 GiB disponibili (10.737.418.240 byte) su una quota stimata di 10.740.943.298 byte; dopo i test l'uso stimato era 3.525.058 byte. IndexedDB ha superato scrittura/lettura e il campione da 19.041 byte (CRC32 `c94f3693`) è rimasto disponibile dopo la chiusura completa e riapertura del browser. Cache API ha accettato una risposta opaque di prova, poi eliminata; questo test non autorizza l'uso di risposte opaque nel bulk. `persist()` non è stato richiesto sul Lenovo e il suo esito resta sconosciuto. La quota disponibile supera nominalmente il fabbisogno lordo stimato di 7.593.418.957 byte (circa 7,0719 GiB) di circa 2,93 GiB, ma è una stima e non considera con certezza overhead, altre risorse o variazioni della quota: non è ancora prova sufficiente per autorizzare il download globale. Il tempo dei 12 campioni desktop resta un singolo dato non estrapolabile. **Storage Pixel 10a (diagnostica):** Android 10, Chrome 159. La prima esecuzione aveva restituito 11/12 Fetch CORS; nella nuova esecuzione, senza cancellare i dati di prova, tutti i 12 campioni sono riusciti (8/8 immagini e 4/4 font), HTTP 200, byte e CRC32 conformi, immagini decodificate e font caricati. Anche `Cinefex-1-p56-img01.png`, precedentemente fallita, ha restituito 230.548 byte e CRC32 `85566253` conforme, con decodifica 1728×1536. Il risultato mostra che il fallimento non si è riprodotto, ma non ne identifica la causa né dimostra stabilità sull'intero catalogo. `navigator.storage.estimate()` ha riportato uso 1.396.719 byte, quota 10.738.814.959 byte e disponibilità stimata 10.737.418.240 byte. IndexedDB scrittura/lettura OK su un campione di 19.041 byte (`c94f3693`); la sopravvivenza dopo chiusura/riapertura non è stata verificata sul Pixel. Cache API ha accettato una risposta opaque di prova, poi cancellata: ciò non autorizza risposte opaque nel bulk. `navigator.storage.persist()` non è stato richiesto nella nuova esecuzione; il precedente esito negato resta valido e lo storage è best-effort. RAM e spazio fisico libero non rilevati. Il campione CORS ora è positivo, ma i gate di stabilità, persistenza, margine reale di storage e compatibilità hardware restano aperti: nessun download globale autorizzato.

**Riconciliazione statica del manifest e margine nominale (23 dicembre 2026):** verificati tutti i sei shard immagini/font e lo shard delle tre eccezioni ReadingView, insieme ai quattro record font canonici. La fusione per URL esatto produce 55.651 immagini e 4 font (55.655 URL), per 7.593.418.957 byte; i metadati dei font canonici coincidono con quelli degli shard e non sono emersi conflitti per URL. I due dispositivi hanno riportato 10.737.418.240 byte disponibili stimati: sottraendo il fabbisogno lordo resta un margine puramente nominale di 3.143.999.283 byte (2,93 GiB; 29,28%). La distribuzione per fascicolo va da 138 a 857 riferimenti (mediana 232) e da 24,55 a 91,98 MB dichiarati (mediana 43,00 MB). Questi valori sono ricavati dai metadati, non da scritture bulk: quota e spazio fisico non sono garantiti, e overhead IndexedDB, altre attività dell'origine e variazioni della quota non sono misurati. Il gate storage resta quindi aperto.

**Audit statico dei punti d'integrazione RD-13 (23 dicembre 2026):** `assets/js/local-source.js` usa IndexedDB per conservare l'handle della cartella locale selezionata, ma le immagini risolte dalla cartella sono tenute in una cache LRU in RAM limitata a 48 MiB; non è una cache persistente degli asset Archive.org. `assets/js/remote-media.js` raccoglie gli URL delle immagini della pagina e invia al resolver una richiesta che può contenere fino a 100 URL; il resolver li elabora con `Promise.all`. È un percorso circoscritto alle risorse della pagina e non va riutilizzato come coda bulk: un batch globale potrebbe creare picchi di Blob e memoria. `font-source.js` risolve i quattro font attraverso il percorso legacy. Il nuovo downloader dovrà restare separato dal resolver locale e dal percorso video, usare uno scheduler a concorrenza strettamente limitata e scritture/checkpoint per singola risorsa, rendendo servibile un asset soltanto dopo verifica e commit dei metadati. Nessun codice applicativo è stato modificato.

**Limiti di osservabilità del dispositivo:** le API web standard non espongono in modo affidabile lo spazio fisico libero del telefono né la RAM attualmente disponibile. `navigator.storage.estimate()` restituisce stime di quota e uso dell'origine, non lo spazio libero del filesystem; i valori possono essere approssimati/mascherati. `navigator.deviceMemory`, quando supportata, restituisce una classe approssimata di RAM installata, non RAM libera, ed è non standard/a disponibilità limitata. Di conseguenza, lo spazio fisico libero va rilevato una sola volta dalle impostazioni Android del dispositivo prima del pilota; la memoria disponibile può essere annotata dal sistema Android se esposta, mentre i dati browser restano indicatori ausiliari. Fonti: [MDN StorageManager.estimate()](https://developer.mozilla.org/en-US/docs/Web/API/StorageManager/estimate), [MDN Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API), [MDN Navigator.deviceMemory](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/deviceMemory).

**Fase 1 — inventario e manifest: COMPLETATA.** L'audit dei metadati ufficiali Archive.org è rinviato come controllo supplementare non bloccante; nessuna verifica remota di presenza/checksum è presunta. **Fase 2 — storage, dispositivi e prestazioni: IN CORSO.**

**Inventario aggiornato (172/172 `data.js`):** 56.402 riferimenti immagine complessivi, di cui 55.651 URL remoti (55.648 da `localAssets` più 3 immagini ReadingView aggiuntive negli issue 5, 75 e 86) e 751 poster `local-media`. I 55.651 URL remoti sono tutti distinti per URL esatto: 7.593.272.557 byte dichiarati (7,0718 GiB); il file singolo più grande è 9.295.847 byte nell'issue 159 e la media è circa 136,4 KB. Sui 55.648 URL di `localAssets`, la distribuzione per dimensione è: <10 KB 12.237; 10–50 KB 4.930; 50–100 KB 9.926; 100–250 KB 19.520; 250–500 KB 8.339; 500 KB–1 MB 624; 1–2 MB 53; 2–5 MB 17; 5–10 MB 2; oltre 10 MB 0. Le tre immagini ReadingView aggiuntive ricadono rispettivamente nelle fasce 10–50 KB (issue 5) e 100–250 KB (issue 75 e 86). Il confronto globale delle coppie (size, CRC32) sulle 55.651 immagini remote ha individuato 106 gruppi ripetuti, con 402 URL coinvolti (296 occorrenze oltre la prima): 83 gruppi ricadono in un singolo blocco da 20 fascicoli (229 URL, 146 occorrenze oltre la prima) e 23 attraversano i confini dei blocchi (173 URL, 150 occorrenze oltre la prima). Le coppie non dimostrano identità dei byte e non sono state usate per deduplicare contenuti. I poster `local-media` sono 751 per 9.919.926 byte e restano fuori dal download remoto. I 184 riferimenti font sono 4 URL OTF unici per 146.400 byte, ripetuti negli issue 127–172; i 751 riferimenti video (7.043.301.775 byte) restano esclusi. Fabbisogno remoto immagini+font: **7.593.418.957 byte (circa 7,0719 GiB)** prima di qualsiasi deduplicazione per contenuto. Non sono stati scaricati i file per confrontare byte di URL diversi; coppie size/CRC uguali non sono considerate identità. Le tre immagini ReadingView aggiuntive hanno dimensione/CRC in `reading.js`, ma i rispettivi file locali dichiarati non risultano nel tree Git e vanno incluse nel manifest remoto. Il manifest candidato è stato generato in `data/rd13/manifest-candidate.json` con sei shard per gli intervalli di issue, uno shard per le tre eccezioni ReadingView e quattro font OTF unici: 55.651 immagini, 4 font, 55.655 URL e 7.593.418.957 byte. La copertura è stata confrontata con `assets/data/catalog.js`: tutte le 172 copertine della home sono già presenti nel candidato (172/172). Il confronto globale dei metadati non ha rilevato conflitti per URL esatto. Sono stati censiti 43 identificativi Archive.org, 160 contenitori ZIP e 2.025 file diretti; la verifica dei metadati ufficiali è stata predisposta nella pagina isolata `diagnostics/rd13/archive-metadata.html`, ma deve ancora essere eseguita.

**Checklist**
- [x] Ricerca documentale su Service Worker, Cache API, storage browser, Background Fetch e Range.
- [x] Esaminati i punti d'integrazione attuali: `CinefexSources`, iframe `remote-media.js`, `font-source.js` e player in `reader.js`.
- [x] Separare in tutti i 172 fascicoli le risorse font dai video: 751 riferimenti video esclusi; 184 riferimenti font, 4 URL OTF unici e 146.400 byte unici.
- [x] Analizzati in sola lettura tutti i 172 `data.js`: 55.648 riferimenti immagine remoti in `localAssets`, nessun URL ripetuto all'interno dei fascicoli e nessuna duplicazione esatta rilevata tra fascicoli; nessun asset scaricato.
- [x] Deduplicati gli URL remoti esatti: 55.648 URL da `localAssets` più 3 URL ReadingView aggiuntivi, per 55.651 immagini remote e 7.593.272.557 byte dichiarati.
- [x] Riconciliati i 9.382 riferimenti immagine ReadingView: 9.379 corrispondono a `localAssets`; le tre eccezioni degli issue 5, 75 e 86 hanno size/CRC in `reading.js`, ma i file locali dichiarati non esistono nel tree Git e vanno incluse come risorse remote.
- [x] Calcolare la distribuzione dimensionale dei 55.648 URL immagini `localAssets` e rilevare i gruppi size/CRC ripetuti entro i blocchi da 20 fascicoli: 83 gruppi, 229 URL coinvolti e 146 occorrenze oltre la prima; classificare separatamente le tre immagini ReadingView aggiuntive.
- [x] Completare il confronto globale size/CRC tra tutti i 172 fascicoli: 106 gruppi ripetuti, 402 URL coinvolti e 296 occorrenze oltre la prima; 23 gruppi attraversano i confini dei blocchi (173 URL, 150 occorrenze oltre la prima). Report: `data/rd13/manifest-candidate/size-crc-global-report.json`. CRC32 e dimensioni non provano identità dei byte.
- [x] Generare il manifest candidato `data/rd13/manifest-candidate.json` con sei shard immagini, tre immagini ReadingView aggiuntive e quattro font OTF unici: 55.655 URL, 7.593.418.957 byte. Video e poster `local-media` esclusi. Nessun asset è stato scaricato.
- [x] Verificare programmaticamente che tutte le 172 copertine della home (`assets/data/catalog.js`) siano incluse nel manifest candidato: 172/172 URL presenti.
- [x] Censire i contenitori Archive.org per il controllo dei metadati: 43 identificativi, 160 ZIP e 2.025 file diretti; preparare la pagina isolata di audit, senza scaricare media.
- [x] Riclassificare l'audit dei metadati ufficiali Archive.org come controllo supplementare non bloccante: pagina isolata predisposta, ma non eseguita; non sono verificati presenza, dimensione o checksum remoti. Nessun ulteriore deploy dedicato. L'eventuale riconciliazione potrà essere ripresa tramite uno script temporaneo in browser o altro canale affidabile, senza scaricare media.
- [ ] Verificare i byte di URL diversi soltanto in un eventuale pilota controllato: nessun download di catalogo per deduplicazione contenutistica.
- [x] Analizzare staticamente i punti d'integrazione esistenti: IndexedDB in `local-source.js` conserva l'handle della cartella locale, mentre gli asset risolti restano in una LRU RAM da 48 MiB; `remote-media.js` invia fino a 100 URL e li risolve con `Promise.all`. Questi percorsi non sono una cache persistente remota e non vanno riutilizzati per il bulk.
- [ ] Definire manifest e registro di stato condivisi per le due code: globale e priorità del fascicolo visitato.
- [ ] Verificare che lo scheduler unico agganci i download già in corso, salti i file verificati e non interrompa la coda globale.
- [x] Creare la pagina diagnostica isolata `diagnostics/rd13/` con 12 URL reali, test CORS/redirect/byte/CRC32, decodifica immagini, FontFace e storage.
- [x] Eseguire la diagnostica su Chrome 159 desktop: 12/12 Fetch CORS leggibili, HTTP 200, byte/CRC32 conformi, immagini decodificate e persistenza `navigator.storage.persist()` concessa.
- [ ] Verificare CORS e storage su ulteriori browser/dispositivi soltanto dove necessario per la matrice di supporto; il risultato Chrome non viene generalizzato a Firefox, Safari o Android.
- [x] Eseguire la diagnostica RD-13 sul Lenovo TB-8705F con PWA già installata: Android 10, Chrome 159, 12/12 Fetch CORS riusciti, immagini decodificate, font caricati, IndexedDB scrittura/lettura OK, campione sopravvissuto alla chiusura completa del browser, Cache API opaque di prova OK e cancellata; quota stimata 10.740.943.298 byte, disponibili stimati 10.737.418.240 byte. RAM e spazio fisico libero non rilevati; `persist()` non richiesto.
- [x] Eseguire la diagnostica RD-13 sul Google Pixel 10a: Android 10, Chrome 159. Prima esecuzione 11/12; nuova esecuzione senza cancellare i dati di prova 12/12 (8 immagini + 4 font), HTTP 200, byte/CRC32 conformi, immagini decodificate e font caricati. `Cinefex-1-p56-img01.png`: 230.548 byte, CRC32 `85566253`, decodifica 1728×1536. Uso stimato 1.396.719 byte, quota 10.738.814.959 byte, disponibilità stimata 10.737.418.240 byte. IndexedDB scrittura/lettura OK (19.041 byte, `c94f3693`); dopo chiusura completa e riapertura, il campione è stato ritrovato. Cache API opaque di prova OK e cancellata. `persist()` non richiesto nella nuova esecuzione; resta valido il precedente esito negato. RAM e spazio fisico non rilevati.
- [ ] Completare la matrice minima di compatibilità PWA con prove reali sul Lenovo TB-8705F e sul Pixel 10a; non presumere le specifiche non ancora rilevate.
- [ ] Verificare installazione PWA, avvio, navigazione, Reader, immagini/font, storage, Service Worker e fallback sui dispositivi della matrice.
- [ ] Misurare reattività e pressione memoria durante il download; verificare che la UI resti fluida, senza picchi dovuti a Blob/ArrayBuffer/bitmap e senza blocchi del thread principale.
- [ ] Verificare pausa/ripresa, chiusura scheda, riavvio, batteria/risparmio energetico, rete mobile/Wi-Fi e storage quasi esaurito sui dispositivi meno potenti.
- [ ] Definire concorrenza adattiva con modalità conservativa (un trasferimento alla volta sui dispositivi limitati), back-pressure e rilascio delle risorse decodificate.
- [ ] Completare la valutazione storage: sul Lenovo quota stimata e test IndexedDB/Cache API sono stati rilevati; il campione IndexedDB è sopravvissuto alla chiusura/riapertura. Sul Pixel 10a quota stimata e test IndexedDB/Cache API sono stati rilevati, ma restano da verificare spazio fisico libero, RAM, comportamento a quota piena e margine reale del catalogo. La sopravvivenza del campione dopo chiusura completa e riapertura è stata confermata. `persist()` è stato negato sul Pixel e non richiesto sul Lenovo; la sola concessione desktop non dimostra persistenza sugli altri ambienti. La riconciliazione statica indica un margine nominale di 3.143.999.283 byte (2,93 GiB; 29,28%) rispetto ai 10 GiB stimati su entrambi i dispositivi, ma non prova spazio fisico o quota effettivamente scrivibile. Le API web standard non espongono lo spazio fisico libero né la RAM attualmente disponibile: rilevare lo spazio dalle impostazioni Android e annotare la RAM di sistema solo se esposta; `navigator.deviceMemory`, se disponibile, è una stima grossolana della RAM installata.
- [ ] Valutare i tempi osservati (110,359 s per 12 campioni sequenziali, circa 1,7 MB) senza estrapolazioni: l'analisi statica per fascicolo è ora disponibile (138–857 riferimenti, mediana 232; 24,55–91,98 MB dichiarati, mediana 43,00 MB). Progettare un campione prestazionale più rappresentativo solo se necessario.
- [x] Verificare staticamente nel manifest candidato `Cinefex-1-p56-img01.png`: dimensione 230.548 byte e CRC32 decimale `2237030995` (esadecimale `85566253`), coincidenti con i metadati diagnostici; il valore non è estraneo al mapping. Nessun download aggiuntivo.
- [ ] Prototipo isolato con scheduler condiviso, coda globale automatica, priorità per fascicolo visitato, deduplicazione, checkpoint, pause, ripresa e controllo quota.
- [ ] Pilota immagini issue 1: tutte le 154 immagini scaricate dalla coda globale; aprire contemporaneamente l'issue 1 per verificare promozione, assenza di richieste duplicate e continuità del bulk.
- [ ] Verificare che la visita di un fascicolo scarichi subito tutte le sue immagini/font mancanti, incluse quelle non ancora visualizzate.
- [ ] Pilota font: verifica MIME, FontFace, integrità, cache e riapertura.
- [ ] Verificare che il percorso video legacy sia rimasto invariato, senza integrazione RD-13.
- [ ] Test browser, prestazioni, chiusura scheda, ripresa e rollback di un Service Worker già installato.
- [ ] Estensione al catalogo solo dopo superamento di tutti i gate e verifica del margine storage.

**Fatto quando**
- [ ] Il download globale parte alla prima visita senza dipendere dalla navigazione e copre tutte le immagini e i font previsti dal manifest; la visita di un fascicolo attiva il prefetch prioritario senza interrompere il bulk.
- [ ] Le due code condividono un solo stato per URL, non duplicano trasferimenti e garantiscono avanzamento anche alla coda globale.
- [ ] I file completati restano disponibili dopo la chiusura nei browser supportati e la coda riprende quelli mancanti.
- [ ] Immagini e font sono verificati; il percorso video legacy non subisce modifiche.
- [ ] Il caricamento caldo migliora senza rallentare la navigazione e Archive.org resta fallback.
- [ ] Su tutti i dispositivi dichiarati supportati, il Reader resta reattivo e stabile anche con downloader attivo; i dispositivi incompatibili continuano a usare il Reader senza cache globale.
- [ ] Il rollback ripristina il percorso legacy anche con Service Worker già installato.


## PROSSIMO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** RIMANDATO · **Priorità:** 🔴 ALTA · **Quando:** soltanto dopo completamento e verifica di RD-13 · **Fascicolo:** 3 · **Dipende da:** RD-13; fascicolo 2 completato e verificato.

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
