# Cinefex Reader italiano — ROADMAP

Solo lavoro aperto e futuro. Regole di scrittura: [AGENTS.md](AGENTS.md), RL-14–RL-18 e RL-21. Le modifiche concluse sono nel [CHANGELOG.md](CHANGELOG.md); la copertura tecnica è nel [manifest](content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta. Le modifiche sostanziali allo stato del lavoro sono sincronizzate con il CHANGELOG secondo RL-17; le attività concluse vengono rimosse da questa roadmap.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo | Dipende da |
|---|---|---|---|---|---:|---|
| **ADESSO** | | | | | | |
| RD-10 | Costruire e integrare l'indice di ricerca italiano | IN CORSO | 🔴 ALTA | In fasi isolate, senza modificare il percorso inglese | Ricerca IT | Manifest e JSON delle traduzioni |
| RD-09 | Verificare loader e collegamenti del Reader View | IN CORSO | 🟣 MASSIMA | Prima di ogni nuova traduzione o rilascio | 4–172, secondo la strategia delle fonti | Fix condiviso già implementato |
| **PROSSIMO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | DA FARE | 🔴 ALTA | Traduzione articolo per articolo; standardizzazione solo dopo valutazione positiva congiunta | 3 | Fascicolo 2 completato e verificato |
| RD-04 | Recuperare e validare le fonti native 5–10 | DA FARE | 🔴 ALTA | In parallelo a RD-03, senza rallentarlo | 5–10 | URL e impronte nel catalogo fonti |
| RD-06 | Verificare visivamente i badge di traduzione | DA FARE | 🟠 MEDIA | Al prossimo ciclo di verifica UI | — | Renderer badge già implementato |
| **PIÙ AVANTI** | | | | | | |
| RD-05 | Tradurre il fascicolo 11 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 11 | RD-03; corpus indicizzato |
| RD-07 | Tradurre i fascicoli 12–40 | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza | 12–40 | RD-05; flusso indicizzato RL-06 |
| RD-08 | Preparare le fonti native dei fascicoli 41–172 | DA FARE | 🟠 MEDIA | Progressivamente, prima della traduzione di ciascun fascicolo | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |

---

## ADESSO

### RD-09 · Verificare loader e collegamenti del Reader View

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima di ogni nuova traduzione o rilascio · **Ambito:** fascicoli 4–172, applicando la strategia della fonte prevista per ciascun gruppo.

La priorità locale-prima è già implementata: per gli articoli con fonte nativa il loader prova prima `issues/<n>/assets/<basename-di-source>` e usa soltanto come fallback l'URL originale esatto in `issues/<n>/reading.js`. I file nativi sono caricati manualmente e verificati tramite byte length e CRC32. Questa procedura riguarda gli articoli che dichiarano fonti native, non tutti i fascicoli indistintamente: per gli issue 11–40 si usa il testo indicizzato già presente nel fork secondo RL-06; non si cercano né si caricano ReadingView nativi. Il fascicolo 4 è già caricato e validato; i caricamenti nativi mancanti 5–10 sono gestiti da RD-04 e quelli 41–172 da RD-08.

Lo switch Page / Fit text / Reader view è stato confermato dall'utente funzionante su tutti i 172 fascicoli: non è un controllo ancora aperto e la sua logica non va modificata senza una nuova anomalia riproducibile. Restano da verificare i collegamenti editoriali interni (`ns://Page/`, `ns://Video/`, `reader://state/`) e `mailto:` nei casi pertinenti, oltre ai controlli statici e ai test Python previsti da RL-13. Nessun download automatico delle fonti, correzione automatica degli URL esterni o test browser automatizzato.

**Fatto quando**
- [x] Il loader prova prima il file HTML locale e usa l'URL originale `source` soltanto se il file locale manca o non è raggiungibile.
- [x] Il funzionamento dello switch Page / Fit text / Reader view è stato confermato su tutti i fascicoli; non ripetere il test né modificarne la logica senza una nuova anomalia.
- [x] Nessun download automatico o correzione degli URL esterni è presente nella pipeline.
- [ ] I collegamenti editoriali interni e `mailto:` sono verificati nei casi pertinenti.
- [ ] Le verifiche statiche e i test Python pertinenti passano sullo stato corrente.

### RD-10 · Costruire e integrare l'indice di ricerca italiano

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** avviata; procedere per fasi isolate senza modificare il percorso inglese · **Ambito:** ricerca italiana del catalogo · **Dipendenze:** manifest e JSON delle traduzioni.

La ricerca inglese resta invariata. Il generatore italiano autonomo legge esclusivamente i record registrati nel manifest e usa i file inglesi soltanto per ricavare mapping stabile delle pagine, date, copertine e metadati degli annunci. Il testo inglese non entra nel corpus. Nell'indice entrano titolo (`heading`), firma (`byline`), testo editoriale (`translation`) e didascalie (`captions`): alcune pagine possono contenere soltanto titolo/firma o soltanto didascalie. Ogni esecuzione ricostruisce l'intero indice per includere anche le traduzioni parziali già presenti. Gli interventi sull'evidenziazione degli snippet introdotti da `eb6b9b1` e `9ff3b4c` sono stati annullati da `6989780`: il ramo italiano torna alla funzione comune `snippet()` e alla regex `query.mark`. Il commit `9ff3b4c` aggiungeva soltanto l'evidenziazione delle stopword nelle frasi tra virgolette; non modificava il matching né l'insieme dei risultati. Il revert non cambia quindi il recupero delle pagine: eventuali differenze nell'elenco dei risultati vanno indagate separatamente. La cache key è `search.js?v=italian5`.

**Fatto quando**
- [x] Creato un generatore italiano autonomo, separato da `build-search.py`.
- [x] Verificata la generazione su fixture isolata: testo tradotto e didascalie indicizzati, testo inglese escluso, postings e metadati coerenti.
- [x] Generato e verificato l'indice reale per tutte le pagine italiane registrate nel manifest, comprese le traduzioni parziali: la pipeline Pages ha completato la generazione su 92 pagine di 3 fascicoli.
- [x] Integrato un loader italiano autonomo nel solo ramo italiano: legge `meta.json`, gli shard `words/*.json` e i testi `text/*.json` del nuovo indice, senza caricare manifest o JSON editoriali pagina per pagina.
- [x] Allineati lookup per token, AND, frasi esatte, prefissi, filtri anno/tipo, ordinamento, card e paginazione al percorso inglese, mantenendo separato il ramo italiano e senza toccare il codice del percorso inglese.
- [ ] Verificati nel sito i casi italiani: parole singole, query multiple, frasi, prefissi, accenti, apostrofi, didascalie, filtri, evidenziazione degli snippet e collegamenti ai Reader View.
- [ ] Valutata con test su corpus più ampio la differenza di caricamento: il percorso italiano prepara tutte le corrispondenze prima di presentare i gruppi da 25, mentre quello inglese carica progressivamente il testo delle pagine.
- [x] Definita la rigenerazione completa dell'indice a ogni deploy Pages, senza modificare i JSON editoriali.

## PROSSIMO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** dopo la chiusura verificata del fascicolo 2; procedere articolo per articolo · **Fascicolo:** 3 · **Dipende da:** fascicolo 2 completato e verificato.

Questa attività è una sperimentazione editoriale. Il metodo descritto sotto si applica al solo fascicolo 3 durante la prova: non è ancora una procedura generale obbligatoria. Dopo aver completato la prova e aver esaminato insieme il risultato, chiedere/attendere la valutazione dell'utente. **Soltanto se la valutazione congiunta è positiva**, formalizzare il metodo approvato in `AGENTS.md` come procedura standard e applicarlo a tutti i fascicoli successivi ancora da tradurre. Se la valutazione non è positiva, correggere il metodo sulla base delle osservazioni e non estenderlo agli altri fascicoli.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti. I fascicoli 1 e 2 restano completati e verificati: non riaprire, modificare o usare come bersaglio di revisione le loro traduzioni e i relativi Reader View.

La priorità di questa attività non è soltanto la copertura: ogni articolo deve diventare un testo italiano naturale e fedele alla voce del suo autore. Non applicare uno stile Cinefex uniforme. Il profilo stilistico va ricavato dalla fonte di ciascun articolo e usato come guida flessibile, senza trasformarlo in una formula o riscrivere l'autore. Nelle interviste e nelle citazioni preservare anche la voce distinta degli intervistati e delle persone citate.

**Metodo editoriale, da applicare a ogni articolo**
1. **Inventario e comprensione integrale:** identificare autore, titolo, struttura, pagine, paragrafi, citazioni, interviste, crediti e didascalie; leggere l'articolo originale nel suo insieme prima di tradurre i singoli blocchi.
2. **Profilo stilistico specifico:** annotare in modo sintetico tono, registro, ritmo dei periodi, livello tecnico, lessico, uso di ironia o narrazione e rapporto con il lettore. Distinguere la voce del giornalista da quella di intervistati e citazioni. Non dedurre caratteristiche non supportate dal testo.
3. **Traduzione editoriale:** tradurre il significato e l'intenzione, non la sintassi inglese; riformulare liberamente quando necessario per ottenere italiano idiomatico, mantenendo fatti, sfumature, enfasi, ambiguità intenzionali e personalità della voce originale. Non aggiungere spiegazioni, abbellimenti o interpretazioni assenti dalla fonte.
4. **Confronto bilingue semantico:** verificare ogni blocco rispetto alla fonte per omissioni, aggiunte, errori di interpretazione, relazioni logiche, tempi, soggetti, dati, nomi, riferimenti tecnici e tono. Il confronto non si limita al numero dei paragrafi o alla corrispondenza uno-a-uno: deve accertare che il contenuto e l'intenzione siano preservati anche quando la frase italiana è stata ristrutturata.
5. **Revisione monolingue italiana:** rileggere l'articolo senza appoggiarsi all'inglese; eliminare calchi, rigidità, ripetizioni, transizioni innaturali e uniformità artificiale. Conservare il ritmo e il registro specifici dell'autore, senza rendere tutti gli articoli ugualmente colloquiali o letterari.
6. **Coerenza terminologica contestuale:** registrare le scelte tecniche e ricorrenti in un glossario progressivo; distinguere termini da tradurre, termini da mantenere in inglese ed equivalenti italiani consolidati. La coerenza non deve prevalere sul significato specifico del contesto.
7. **Verifica strutturale e tecnica:** controllare copertura di tutti i testi e didascalie, associazione delle didascalie alle figure, ordine, confini dei blocchi, JSON e manifest; preservare immagini e asset originali.
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-10.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico documentato per ogni articolo, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-10.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

### RD-04 · Recuperare e validare le fonti native dei fascicoli 5–10

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** in parallelo alla traduzione del fascicolo 3, solo se il recupero non la rallenta; ogni fonte va validata prima della rispettiva traduzione · **Fascicoli:** 5–10. Il fascicolo 4 è già stato caricato manualmente, validato e confermato funzionante: non rientra in questa attività.

Usare esclusivamente gli URL esatti dichiarati nei rispettivi issues/<n>/reading.js. Link e metadati attesi sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per gli issue 5–7 restano 8 file; per gli issue 8–10 restano 5 HTML, per un totale di 13 file.

**Fatto quando**
- [ ] Recuperati tutti i file previsti nei percorsi issues/<n>/assets/.
- [ ] Verificati byte length e CRC32 di ogni file contro i metadati del fork.
- [ ] Aggiornato il catalogo con lo stato effettivo, distinguendo file mancanti, recuperati e verificati.
- [ ] Nessun file non verificato viene considerato fonte disponibile.

### RD-06 · Verificare visivamente i badge di traduzione

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** nel prossimo ciclo di verifica UI; non blocca il lavoro editoriale.

Il renderer condiviso è implementato in home/Fascicoli, Esplora e Cerca. Questa attività riguarda la verifica visiva, non ripete i controlli statici già eseguiti.

**Fatto quando**
- [ ] Verificato «Non Tradotto» per i fascicoli senza traduzioni.
- [ ] Verificato «Traduzione in corso» per quelli con traduzioni parziali.
- [ ] Verificata l'assenza del badge per i fascicoli completati e verificati.
- [ ] Verificata l'assenza di tutti i badge nella modalità inglese.
- [ ] Verificati home/Fascicoli, Esplora e Cerca, incluse le diverse forme dei risultati.

## PIÙ AVANTI

### RD-05 · Tradurre il fascicolo 11

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, rispettando la lavorazione di un fascicolo alla volta · **Fascicolo:** 11.

È presente un test isolato di traduzione per la pagina sorgente 5 dell'articolo 1 (*Turn on Your Heartlight: Inside E.T.*). Il test non rappresenta una traduzione completa né una verifica del fascicolo. Se la sperimentazione RD-03 viene approvata, applicare anche a questo e agli altri fascicoli successivi la procedura standard formalizzata in `AGENTS.md`.

**Fatto quando**
- [ ] Inventariati tutti i contenuti editoriali e le didascalie disponibili nel corpus indicizzato.
- [ ] Tradotti tutti i contenuti disponibili, senza ricorrere a nuovo OCR o trascrizioni da immagini.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

### RD-07 · Tradurre i fascicoli 12–40

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 11, in sequenza e un fascicolo alla volta · **Fascicoli:** 12–40.

Usare il testo già ricostruito nel fork secondo RL-06. Non cercare fonti native ReadingView per questi fascicoli e non eseguire nuovo OCR. Se la sperimentazione RD-03 viene approvata, applicare la procedura editoriale standard formalizzata in `AGENTS.md` a ciascun fascicolo.

**Fatto quando**
- [ ] Tradotti integralmente i contenuti editoriali e tutte le didascalie disponibili.
- [ ] Applicati mapping e patch esistenti, mantenendo ordine, paragrafi e associazioni alle figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.

### RD-08 · Preparare le fonti native dei fascicoli 41–172

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** progressivamente, prima di iniziare la traduzione di ciascun fascicolo nativo · **Fascicoli:** 41–172.

Gli URL ZIP sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per ogni fascicolo consultare i metadati in issues/<n>/reading.js, recuperare solo gli URL esatti dichiarati e verificare ogni file estratto con le impronte previste. Non iniziare la traduzione di un articolo prima che tutte le sue fonti siano validate. Se la sperimentazione RD-03 viene approvata, applicare la procedura editoriale standard formalizzata in `AGENTS.md` a ciascun fascicolo.

**Fatto quando**
- [ ] Recuperati i file nativi previsti nei percorsi del fork.
- [ ] Verificati tutti i file con byte length e CRC32.
- [ ] Aggiornato il catalogo fonti con disponibilità e blocchi reali.
- [ ] Le traduzioni partono solo dopo la validazione delle fonti del relativo fascicolo.

## RIMANDATO

_Nessuna attività formalmente rimandata._

## ABBANDONATO

_Nessuna attività formalmente abbandonata._
