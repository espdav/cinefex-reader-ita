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
| RD-13 | Ospitare le immagini originali su GitHub e velocizzare il Reader | IN CORSO | 🟣 MASSIMA | Prima della ripresa di RD-03; pilota issue 1 e poi estensione condizionata | Reader, ReadingView, catalogo; issue 1–172 | Inventario immagini, deduplicazione globale e scelta di hosting compatibile |
| **PROSSIMO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | RIMANDATO | 🔴 ALTA | Dopo completamento e verifica di RD-13 | 3 | RD-13; fascicolo 2 completato e verificato |
| RD-05 | Tradurre i fascicoli 4–10 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |

| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO



### RD-13 · Ospitare le immagini originali su GitHub e velocizzare il Reader

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima della ripresa di RD-03 · **Ambito:** immagini delle pagine, ReadingView, copertine e anteprime del catalogo, issue 1–172 · **Dipendenze:** inventario completo, verifica dei limiti GitHub Pages e pilota sul fascicolo 1.

Obiettivo: migliorare sensibilmente il caricamento delle immagini originali senza superare il limite di GitHub Pages e senza introdurre alcuna spesa. Sono ammesse soltanto soluzioni interamente gratuite, con quote adeguate e senza possibilità di addebiti o passaggio automatico a piani a pagamento. Prima di scegliere un provider, verificarne prezzi, limiti e prestazioni con dati pubblici attendibili rispetto a Internet Archive; poi eseguire un pilota piccolo e rappresentativo. Vietato qualsiasi trasferimento massivo prima che il pilota comparativo dimostri un miglioramento significativo e ripetibile e l'utente approvi l'estensione. Archive.org resta sempre il fallback. Non convertire, ricomprimere, ridimensionare o ritagliare gli originali; le anteprime derivate sono fuori dal primo intervento.

**Risultati dell'analisi iniziale già verificati**
- La scansione di tutti i 172 `issues/<n>/data.js` ha analizzato e validato la struttura JSON di `ISSUE.localAssets`: 57.334 voci complessive. Di queste, 56.399 sono immagini per 7.602.882.516 byte dichiarati (circa 7,08 GiB): 55.648 riferimenti non `local-media` per 7.592.962.590 byte e 751 poster `local-media` per 9.919.926 byte. Le restanti 935 voci sono video e font per 7.050.036.175 byte e non rientrano nel fabbisogno immagini.
- Nei gruppi di otto fascicoli sono state rilevate almeno 248 ripetizioni di coppie `(size, CRC32)`. Sono candidati alla deduplicazione, non prove crittografiche di identità; le ripetizioni tra gruppi e gli hash SHA-256 globali non sono ancora calcolati. Non dichiarare quindi un totale netto unico.
- L'albero Git corrente contiene 32.071 blob per 255.559.162 byte; la scansione individua soltanto 3 file immagine in tutto il repository e nessuno sotto `issues/<n>/assets/`. Le immagini mappate non sono quindi già ospitate localmente.
- `BROWSE_SOURCES` contiene 958 immagini per 239.524.040 byte, distribuite su tutti i 172 fascicoli. Il campione di riconciliazione per gli issue 1, 2, 127 e 172 trova tutte le voci browse nei rispettivi `ISSUE.localAssets`: non sommare il browse mapping al totale. La riconciliazione completa resta aperta.
- L'audit integrale dei 172 `reading.js` ha contato 9.382 riferimenti immagine: 9.379 URL sono chiavi esatte di `ISSUE.localAssets`; tre riferimenti non risultano mappati (issue 5, 75 e 86). Tutti i 714 record `source` dispongono di `sourceBytes` e `sourceCrc`. La riconciliazione del contenuto dei 28.895 HTML pagina resta aperta.
- **Gate preliminare Pages:** i 7,60 GB lordi di immagini sono 7,6 volte il limite pubblicato di 1 GB. Per rientrare sotto 1 GB servirebbe eliminare almeno l'86,8% del peso; rispetto ai 255,6 MB già tracciati, il margine teorico del repository sorgente entro 1 GB è circa 744 MB e richiederebbe una riduzione di circa il 90,2%. Il dato netto va ancora deduplicato, ma GitHub Pages nello stesso repository non è al momento una destinazione plausibile. Non avviare pilota hosted o importazione; completare la deduplicazione e confrontare hosting separato.
- L'albero Git contiene 1.837 file JS per 125.727.620 byte e 29.785 file HTML per 103.206.135 byte. Sono somme dei file tracciati, non il payload trasferito da una singola visita.
- remote-media.js assegna le immagini della pagina e attende il completamento dei job, dei font e del documento. Le immagini/layer che compongono la pagina corrente sono essenziali: non vanno differiti se ciò mostra una pagina incompleta.
- reader.js mantiene una cache di massimo 7 pagine e circa 96 MiB stimati; oggi può precaricare fino a 3 pagine successive (1 su connessione 3G), oltre agli stati galleria. La politica va ridotta e misurata, non cambiata alla cieca.

**Piano di attuazione**

1. **Inventario completo e gate di fattibilità**
   - [x] Misurata la dimensione attuale dell'albero Git e individuato il peso aggregato dei file JavaScript.
   - [x] Separato il mapping browse da quello delle immagini dei fascicoli; verificato il caso concreto del fascicolo 1.
   - [x] Analizzati e validati tutti i 172 `issues/<n>/data.js`: 57.334 voci `localAssets`, di cui 56.399 immagini per 7.602.882.516 byte lordi e 935 video/font per 7.050.036.175 byte.
   - [x] Classificate separatamente le 751 immagini `local-media` (9.919.926 byte) e le 55.648 immagini non `local-media` (7.592.962.590 byte); verificato che nel repository non esistono ancora immagini sotto `issues/<n>/assets/`.
   - [x] Campionata la riconciliazione `reading.js`/`localAssets` per issue 1, 2, 11, 40, 127, 140 e 172 e `BROWSE_SOURCES`/`localAssets` per issue 1, 2, 127 e 172; tutte le immagini ReadingView e browse presenti nei campioni risultano già mappate in `localAssets`.
- [x] Riesaminati tutti i 172 `data.js`: parsing JSON valido per ciascun fascicolo e totali aggregati coerenti con l'inventario (57.334 risorse, 14.652.918.691 byte lordi).
   - [x] Riconciliati tutti i 172 `reading.js`: 9.382 riferimenti immagine analizzati, 9.379 URL presenti in `ISSUE.localAssets` e tre eccezioni non mappate (issue 5, 75 e 86). Verificati inoltre 714 record `source`, tutti con `sourceBytes` e `sourceCrc` dichiarati.
   - [ ] Riconciliare il contenuto di tutti i 28.895 HTML pagina con `ISSUE.localAssets` e `BROWSE_SOURCES`. Il connettore disponibile non fornisce un accesso bulk ai contenuti e la ricerca GitHub non restituisce un indice codice utilizzabile; i campioni non bastano a dichiarare conclusa questa verifica.
   - [ ] Calcolare SHA-256 dei file reali per confermare le candidate deduplicazioni `(size, CRC32)`. L'attuale accesso GitHub MCP restituisce il testo dei mapping ma non consente di leggere i byte binari degli asset Archive.org; non dedurre identità dal solo CRC32.
   - [ ] Deduplicare globalmente per URL e contenuto: confrontare `size`/CRC32, poi SHA-256 per confermare identità, anche tra fascicoli e gruppi; calcolare il totale netto delle sole immagini e verificare collisioni di percorso e risorse mancanti/non raggiungibili.
   - [ ] Calcolare il peso del sito pubblicato e il margine residuo. GitHub raccomanda repository sorgente Pages entro 1 GB, limita il sito pubblicato a 1 GB e indica 100 GB/mese come soglia morbida di banda; rispettare anche il limite di 10 minuti per il deploy. Riferimento: [limiti ufficiali GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).
   - [ ] Confermare il totale netto dopo deduplicazione globale. Il totale lordo delle immagini è 7,60 GB: per rientrare sotto 1 GB servirebbe una deduplicazione superiore all'86,8% (circa 90,2% considerando il peso attuale del repository). Non procedere con importazione massiva o pilota hosted nello stesso Pages finché non è dimostrato un margine reale sotto il limite pubblicato.
   - [ ] Valutare repository/Pages multipli, GitHub Releases o hosting esterno soltanto se interamente gratuito: verificare su documentazione ufficiale prezzi effettivi, quote, spazio, banda/egress, richieste, API, durata del free tier e assenza di addebiti automatici; escludere prove gratuite, overage e componenti fatturabili. Le quote devono coprire il fabbisogno realistico con margine. Non abilitare fatturazione.
   - [x] Eseguito il primo vaglio documentale dei candidati gratuiti: Cloudflare R2 non garantisce costo zero oltre le quote incluse; DBByte Free offre 5 GB, 100 GB/mese e 10.000 richieste/mese, quindi non copre il volume lordo immagini di 7,60 GB; jsDelivr vieta l'uso come hosting generico di immagini e video in grandi quantità. Nessuno è approvato per la migrazione.
   - [x] Verificati benchmark pubblici CDN in Europa: i dati disponibili misurano CDN concorrenti ma non includono un confronto omogeneo con gli endpoint immagini di Archive.org; non dimostrano quindi un vantaggio reale per il Reader. Non selezionare un provider sulla sola base dei benchmark generici.
- [ ] Prima di qualsiasi attivazione, confrontare il provider con Archive.org usando benchmark pubblici attendibili e pertinenti, inclusa la copertura geografica e la cache. Se le evidenze non supportano un vantaggio plausibile, non procedere con quel provider.
   - [ ] Dopo il vaglio documentale, effettuare unicamente un pilota piccolo sul fascicolo 1. Vietato trasferire in massa gli asset prima di misure comparative dirette, ripetibili e positive su cache fredda/calda e caricamento percepito; mantenere Archive.org come fallback e richiedere l'approvazione dell'utente prima dell'estensione.
2. **Pilota controllato sul fascicolo 1**
   - [ ] Scaricare una sola volta l'archivio originale dichiarato da ISSUE.sourceItem; estrarre esclusivamente i file immagine elencati in ISSUE.localAssets, senza ricompressione o conversione.
   - [ ] Scrivere soltanto nei percorsi path già dichiarati, senza sovrascrivere file esistenti. Per ogni immagine verificare byte length e CRC32 rispetto ai metadati; controllare anche formato e dimensioni originali.
   - [ ] Includere nel pilota le immagini effettivamente richieste dalle pagine, dal ReadingView e dalle tre voci browse del fascicolo 1; nessuna modifica alle immagini originali o alle fonti editoriali.
   - [ ] Tenere separati importazione degli asset e attivazione del nuovo resolver: l'aggiunta dei file da sola non deve cambiare il comportamento del sito.
3. **Risoluzione locale con fallback e attivazione opt-in**
   - [ ] Riutilizzare i mapping e il servizio CinefexSources; introdurre il recupero same-origin dei file ospitati usando i percorsi già dichiarati, senza creare una seconda cache ZIP o duplicare i dati.
   - [ ] Preferire l'eventuale cartella/ZIP locale esplicitamente selezionata dall'utente; in assenza di una sorgente locale, usare l'originale ospitato; se il file ospitato manca o non è disponibile, mantenere il fallback all'URL originale Archive.org.
   - [ ] Per il solo pilota usare un parametro esplicito, proposto ?localMedia=1, disattivato per default e limitato all'issue 1. Verificarne prima le collisioni con i parametri esistenti.
   - [ ] Evitare copie Blob non necessarie: preferire URL statici same-origin quando compatibili con il protocollo attuale; mantenere deduplicazione, cache, rilascio risorse e compatibilità con ZIP.
   - [ ] Non riscrivere in massa data.js, reading.js, browse-media.js o tutti gli HTML se i mapping già esistenti bastano. Modificare soltanto il punto centrale di risoluzione e i consumer che risultino realmente non coperti.
4. **Misura e verifica del pilota**
   - [ ] Rilevare prima e dopo, sulle stesse pagine e condizioni, tempo fino alla composizione visibile/decodificata, richieste, byte trasferiti, richieste residue ad Archive.org e comportamento con cache fredda/calda.
   - [ ] Verificare tutte le immagini del pilota con confronto dimensioni e CRC32 lato importazione; controllare visivamente pagine, ReadingView, zoom e immagini in modalità italiana e inglese.
   - [ ] Verificare fallback con asset ospitato mancante/non raggiungibile e mantenere il Reader utilizzabile senza mostrare pagine parziali.
   - [ ] Eseguire una sola verifica browser consolidata del pilota; controlli statici e di integrità automatizzati per la copertura restante. Non introdurre Playwright o una matrice manuale ripetitiva.
5. **Estensione progressiva**
   - [ ] Solo dopo il pilota positivo, importare gli asset per gruppi di fascicoli, con commit atomici, inventario dei file nuovi e verifica byte/CRC32 prima della pubblicazione.
   - [ ] Estendere il mapping hosted senza cambiare gli URL originali di provenienza; mantenere Archive.org come fallback finché ogni risorsa non è stata verificata.
   - [ ] Attivare il percorso locale per un fascicolo soltanto quando tutti gli asset necessari risultano presenti e validati. Nessun passaggio globale basato su conteggi parziali.
6. **Ottimizzazione del caricamento, dopo aver eliminato il collo di bottiglia di rete**
   - [ ] Dare precedenza assoluta alla pagina corrente; ridurre il precaricamento speculativo alla sola pagina successiva e avviarlo dopo la readiness della corrente, salvo evidenza misurata contraria. La galleria carica il contenuto successivo solo quando serve.
   - [ ] Limitare la concorrenza delle richieste speculative, senza serializzare i layer indispensabili della pagina corrente.
   - [ ] Applicare decoding="async" dove utile, ma attendere il decode di tutte le immagini essenziali prima di mostrare la composizione.
   - [ ] Mantenere lazy loading per foto ReadingView fuori viewport e anteprime browse; non classificare come secondari i layer che compongono una pagina.
   - [ ] Correggere il percorso di readiness affinché un errore di un'immagine essenziale non possa essere segnalato anche come pagina pronta. Non rimuovere attese o fallback senza una verifica equivalente.
   - [ ] Non modificare la cache LRU, CRC32, deduplicazione, Blob URL o fonti ZIP senza una causa misurata.
7. **Audit JavaScript separato**
   - [ ] Individuare quali dei 125,7 MB aggregati vengono caricati nei percorsi Home, Reader, ReadingView, ricerca e PDF; distinguere il peso totale del repository dai byte effettivamente richiesti da una sessione.
   - [ ] Analizzare prima i file più grandi e il caricamento differito dei dati specifici; evitare minificazione indiscriminata, rimozione di contenuti o modifiche non correlate al percorso critico delle immagini.
8. **Rollback e chiusura**
   - [ ] Ogni fase produce commit piccoli e autonomi; gli originali sono aggiunti, mai sostituiti o cancellati.
   - [ ] Il percorso locale resta opt-in finché il pilota non è verificato; il percorso attuale e il fallback Archive.org rimangono disponibili.
   - [ ] In caso di regressione, disattivare il parametro o revertire il solo commit del resolver; gli asset aggiunti ma non usati restano innocui. Nessun force push o riscrittura della cronologia.
   - [ ] Non attivare globalmente il nuovo percorso né riprendere RD-03 finché copertura, integrità, prestazioni e rollback non sono stati verificati.

**Fatto quando**
- [ ] Inventario completo di tutte le immagini originali e gate di capacità GitHub Pages superato.
- [ ] Pilota issue 1 ospitato con file byte-identici e CRC32 conformi, senza ricompressione.
- [ ] Il Reader usa gli originali same-origin nel pilota e ricade correttamente su ZIP/Archive.org quando necessario.
- [ ] Il provider scelto è documentato come completamente gratuito, con quote sufficienti e senza addebiti possibili; i dati pubblici e il pilota comparativo diretto confermano un miglioramento significativo e ripetibile rispetto ad Archive.org, senza perdita di qualità o funzionalità.
- [ ] Nessun caricamento massivo è avvenuto prima del superamento del pilota e dell'approvazione dell'utente; Archive.org resta fallback.
- [ ] La migrazione di tutti i fascicoli è completata soltanto se il gate di spazio e banda lo consente; ogni fascicolo è verificato prima dell'attivazione.
- [ ] Priorità pagina corrente/pagina successiva, lazy loading e decodifica sono ottimizzati senza mostrare composizioni incomplete.
- [ ] L'audit JavaScript identifica i payload realmente caricati e gli interventi utili, senza regressioni nei percorsi non interessati.
- [ ] Rollback del codice provato e fallback originale ancora disponibile; utente conferma il risultato prima della ripresa delle traduzioni.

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
