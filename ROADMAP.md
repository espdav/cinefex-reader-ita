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
| RD-13 | Download globale e cache locale di immagini/font con rollout progressivo e rollback | IN CORSO | 🟣 MASSIMA | Prototipo isolato; pilota limitato prima dell'attivazione globale | Reader/PWA, issue 1–172 | Manifest candidato, test automatici e pilota su Lenovo/Pixel |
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

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima della ripresa di RD-03; passaggio immediato alla realizzazione del prototipo isolato · **Ambito:** immagini e font remoti degli issue 1–172 · **Dipendenze:** inventario e manifest candidato completati; campione CORS e persistenza IndexedDB già verificati su desktop e due dispositivi Android.

**Obiettivo:** avviare alla prima visita un prefetch globale best-effort di immagini e font, entro un budget applicativo configurato dall'utente; non promettere la conservazione simultanea dell'intero catalogo. La visita di un articolo/fascicolo promuove le sue risorse mancanti e prevale sul prefetch. Le due priorità condividono scheduler, stato e storage; URL già in trasferimento o verificati non generano richieste duplicate. Raggiunto il budget, il prefetch globale si sospende senza espellere continuamente risorse per continuare a scorrere il catalogo; riprende quando si libera spazio o cambia il budget. Archive.org resta fonte e fallback. Video, poster `local-media` e percorso video legacy sono esclusi.

**Dati già sufficienti per procedere:**
- Manifest candidato: 55.651 immagini + 4 font unici, 55.655 URL e 7.593.418.957 byte (circa 7,0719 GiB), senza deduplicazione per contenuto. Tutte le 172 copertine sono incluse.
- CORS: 12/12 campioni leggibili e conformi su desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Il precedente errore isolato sul Pixel non si è riprodotto. Non ripetere il test campione; verificare la gestione degli errori nel prototipo.
- IndexedDB: scrittura/lettura e sopravvivenza dopo chiusura/riapertura confermate su Lenovo e Pixel. `persist()` negato sul Pixel; la cache resta best-effort.
- Quota Storage API già stimata disponibile: 10.737.418.240 byte su entrambi i dispositivi; è una quota browser, non spazio fisico libero. Nuova rilevazione fisica comunicata dall'utente: Pixel 10a 96/128 GB usati (32 GB liberi); Lenovo TB-8705F 23,59/32 GB usati (8,41 GB liberi). Il catalogo lordo RD-13 è 7.593.418.957 byte (~7,59 GB): sul Pixel resterebbero nominalmente ~24,41 GB, sul Lenovo soltanto ~0,82 GB prima di overhead e variazioni. Quindi il download globale completo non va abilitato sul Lenovo; lì il downloader deve limitarsi al pilota e, in seguito, a risorse/fascicoli prioritari entro un budget prudente. Sul Pixel il bulk può essere valutato dopo pilota, con controllo runtime di quota e spazio stimato, senza promettere persistenza (`persist()` è stato negato). Non richiedere altre misure manuali di spazio/RAM.
- Audit statico: `local-source.js` conserva solo l'handle della cartella locale in IndexedDB e gli asset risolti in LRU RAM da 48 MiB; `remote-media.js` gestisce richieste pagina fino a 100 URL. Non riutilizzare questi percorsi come downloader bulk.

**Strategia semplificata:** usare il manifest già pronto e un solo database IndexedDB per dati e stato, con una risorsa per volta e commit atomico; evitare Service Worker, OPFS, worker dedicati e infrastrutture aggiuntive nel primo prototipo. Integrare la lettura della cache nei resolver esistenti, mantenendo sempre il fallback Archive.org. Se i test programmatici dimostrano che IndexedDB non è adeguato al trasferimento di una singola risorsa, rivalutare soltanto allora un'alternativa. Non modificare `reader.js`, i mapping dei fascicoli o il sistema video.

**Prototipo isolato realizzato:** `diagnostics/rd13/prototype.html` contiene il pilota manuale di 154 immagini issue 1 + 4 font (158 URL, 34.617.643 byte). La pagina è separata dal Reader e non avvia trasferimenti automaticamente. `assets/js/local-source.js` ora consulta il DB RD-13 soltanto se il flag locale `cinefex-rd13-enabled` vale `1`; il flag è spento per default, richiede il completamento di tutte le 158 risorse per essere attivato dalla pagina pilota e può essere disattivato senza cancellare i dati. A flag spento il resolver legacy resta invariato; a flag acceso immagini/font non presenti o non coerenti ricadono su Archive.org. Il controllo statico ha confermato sintassi, copertura e integrità dei metadati del manifest, URL unici, esclusione video, concorrenza 1, commit IndexedDB atomico, validazione dei record e alternanza delle code. Il pilota browser non è ancora stato eseguito.

**Budget per dispositivo:** la capacità fisica comunicata dall'utente cambia il rollout: Pixel 10a (32 GB liberi) è il candidato al download globale progressivo, subordinato al pilota e alle stime Storage API; Lenovo TB-8705F (8,41 GB liberi) non deve tentare il catalogo completo, perché il margine lordo sarebbe inferiore a 1 GB. Sul Lenovo mantenere il Reader legacy e consentire soltanto cache limitata/prioritaria (pilota issue 1 + font e, successivamente, risorse dei fascicoli visitati) entro soglie runtime conservative. Il budget effettivo non si basa soltanto sullo spazio fisico dichiarato: ogni scrittura deve rispettare quota browser e `QuotaExceededError`.

**Gestione della capacità e priorità d'uso:** aggiungere nelle preferenze del Reader un unico slider/input numerico sincronizzati per il **limite del download globale Cinefex**, da 1 a 8 GB, default 6 GB, con autosalvataggio e senza pulsante Salva. Il valore è un tetto applicativo sui byte dei Blob RD-13, non una riserva di spazio né una promessa di disponibilità fisica. Sopra il controllo mostrare una sola barra «Archiviazione utilizzata dal sito» con `usage / quota` da `navigator.storage.estimate()`: la scala massima è dinamica e usa la `quota` restituita dal browser corrente, senza imporre 10 GB, identificare il browser via user-agent o calcolare limiti teorici. `usage` comprende già i dati RD-13 e gli altri dati di archiviazione della stessa origine: non sommare nuovamente la cache Cinefex. Questa misura non include necessariamente la cache HTTP interna del browser, non rappresenta RAM né spazio fisico del dispositivo ed è una stima; in Firefox la quota best-effort può essere condivisa a livello di gruppo di siti. Aggiornare all'apertura delle impostazioni e dopo operazioni cache concluse, senza polling continuo; se API o valori non sono disponibili, mostrare «Non disponibile» e mantenere le altre funzioni. La quota stimata è informativa e un vincolo runtime da rivalutare insieme agli errori reali: non sostituisce il budget RD-13, il conteggio esatto dei Blob o la gestione di `QuotaExceededError`. Il contatore interno RD-13 resta necessario per applicare il budget e LRU, ma non deve essere presentato come seconda barra di archiviazione. **Interfaccia proposta — sezione «Cache» nelle impostazioni:**

1. In alto, una sola barra «Archiviazione utilizzata dal sito» con `usage / quota` da `navigator.storage.estimate()`, scala dinamica sulla quota restituita dal browser e aggiornamento all'apertura delle impostazioni e dopo operazioni cache concluse. Se la stima non è disponibile, mostrare «Non disponibile». È una stima dello storage dell'origine, comprende già RD-13 e gli altri dati di storage dell'origine, non include necessariamente la cache HTTP interna del browser e non misura RAM o spazio fisico libero.
2. Subito sotto, controllo «Limite download globale»: valore corrente ben visibile sopra lo slider, allineato a destra (default «6 GB»); slider sotto, con i soli estremi «1 GB» a sinistra e «8 GB» a destra. Non ripetere l'intervallo vicino al valore corrente e non collocare il valore corrente lateralmente allo slider. Il campo numerico sincronizzato può essere usato per inserimento preciso, ma non deve duplicare o rendere ambiguo il valore mostrato. Autosalvataggio, nessun pulsante Salva. Il limite si applica ai Blob RD-13; il conteggio resta interno, senza una seconda barra.
3. In fondo, pulsante «Cancella cache» con conferma esplicita. Il comando elimina tutta la cache gestita da Cinefex (asset, progressi, checkpoint, metadati e ogni altro namespace di cache applicativo), non la cache HTTP interna del browser né dati di altri siti/origini. La conferma spiega che immagini/font potranno essere riscaricati e che preferenze, limite download, flag, traduzioni e cartella locale restano intatti. La pulizia è coordinata con i download tramite generation/epoch, così nessun commit tardivo ripopola la cache; cancellare soltanto store/namespace Cinefex, mai l'intera origine.

**Rimpiazzo LRU su richiesta:** quando si apre un articolo, promuovere prima le sue immagini/font mancanti; quando si apre il fascicolo fuori da un articolo, promuovere le risorse mancanti dell'intero fascicolo. Se il budget è pieno, non lasciare che la coda globale impedisca il caricamento dei contenuti richiesti: rimuovere dalla cache RD-13 le risorse complete meno recentemente usate, fino a liberare il budget necessario, proteggendo quelle dell'articolo/fascicolo attivo e quelle attualmente in uso. Scaricare e verificare la nuova risorsa prima di renderla disponibile; se la quota browser reale impedisce la scrittura, fermarsi in sicurezza e usare Archive.org. Le risorse espulse restano recuperabili dalla fonte remota e possono essere scaricate nuovamente alla visita successiva. Il prefetch globale si sospende quando non c'è spazio utile e non deve provocare cicli di download/espulsione.

Per LRU aggiungere metadati lastAccess aggiornati in modo parsimonioso; la contabilità del budget usa la somma esatta di Blob.size, mentre navigator.storage.estimate() resta una stima separata dell'intero origin. La cancellazione cache e le scritture concorrenti devono essere coordinate con una generazione/epoch IndexedDB conservata nel meta store anche dopo la pulizia, così un download già in corso non ripopola la cache dopo «Cancella». Le preferenze restano fuori dal database cache.

**Sequenza minima**
1. **Prototipo isolato e spento per impostazione predefinita (implementato; pilota non ancora eseguito):** feature flag centrale; scheduler unico con priorità globale/fascicolo; deduplicazione URL esatto; concorrenza 1; stato IndexedDB; verifica status, MIME, byte e CRC32; scrittura atomica di una risorsa; pausa, ripresa, backoff e arresto sicuro per quota/rete. Nessun avvio automatico in produzione finché il flag resta disattivato.
2. **Verifiche automatiche:** controlli manifest e copertura; test deterministici dello scheduler (promozione, coalescenza, nessun duplicato, fairness), integrità, interruzione, ripresa, quota esaurita e fallback. Controllo sintassi e diff; il percorso video deve risultare invariato. Nessuna nuova diagnostica manuale CORS/storage.
3. **Pilota unico e limitato:** issue 1 (154 immagini) e quattro font; trasferimento limitato, confronto tra coda globale e priorità fascicolo, chiusura/riapertura e lettura offline. Una sola sessione consolidata su Lenovo e Pixel, riutilizzando le PWA già installate.
4. **Rollout progressivo:** soltanto dopo esito positivo del pilota e rollback pronto, attivare il flag e ampliare il manifest a blocchi deterministici. Fermare automaticamente il bulk se la quota stimata residua non copre il margine configurato; il Reader continua con Archive.org.

**Fatto quando**
- [ ] Reader e video funzionano invariati con flag disattivato, API mancanti o storage negato.
- [ ] Scheduler unico serve entrambe le priorità senza duplicati né starvation.
- [ ] Solo risorse complete e verificate sono leggibili dalla cache; interruzioni e quota piena non corrompono i dati.
- [ ] Pilota issue 1 + font supera i controlli automatici e l'unica verifica manuale consolidata sui due dispositivi.
- [ ] Il rollback disattiva il downloader e ripristina il percorso Archive.org senza cancellare i dati già salvati.
- [ ] Unico slider/input sincronizzati per il limite del download globale (1–8 GB, default 6 GB), autosalvataggio; una sola barra `usage/quota` dinamica dell'origine, senza doppio conteggio RD-13, senza confonderla con la cache HTTP o lo spazio fisico e con fallback «Non disponibile».
- [ ] Alla visita di un articolo/fascicolo, le risorse richieste prevalgono sul prefetch globale; se necessario, LRU espelle soltanto asset non attivi fino a fare spazio, senza duplicati né cicli di espulsione.
- [ ] «Cancella cache» elimina tutta la cache gestita da Cinefex, invalida i commit in corso e preserva preferenze, traduzioni e cartella locale; non tocca la cache HTTP del browser né dati di altri siti.
- [ ] Il download globale viene esteso solo dopo il pilota e resta sospendibile; lo stato parziale non viene mai dichiarato completo.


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
