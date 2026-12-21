# Cinefex Reader italiano — ROADMAP

Solo lavoro aperto e futuro. Regole di scrittura: [AGENTS.md](AGENTS.md), RL-14–RL-18 e RL-21. Le modifiche concluse sono nel [CHANGELOG.md](CHANGELOG.md); la copertura tecnica è nel [manifest](content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta. ROADMAP e CHANGELOG si aggiornano sempre insieme, nello stesso commit; le rispettive responsabilità restano distinte secondo RL-17.

**Ultimo allineamento documentale:** 22 dicembre 2026 · chiarita la sincronizzazione bidirezionale obbligatoria con CHANGELOG.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo | Dipende da |
|---|---|---|---|---|---:|---|
| **ADESSO** | | | | | | |
| RD-09 | Verificare loader e collegamenti del Reader View | IN CORSO | 🟣 MASSIMA | Prima di ogni nuova traduzione o rilascio | 4–172, secondo la strategia delle fonti | Fix condiviso già implementato |
| RD-02 | Audit e verifica finale del fascicolo 2 | IN CORSO | 🔴 ALTA | Ora; prima di avviare il fascicolo 3 | 2 | Traduzioni dei tre articoli presenti |
| **PROSSIMO** | | | | | | |
| RD-03 | Tradurre il fascicolo 3 | DA FARE | 🔴 ALTA | Subito dopo la chiusura verificata del fascicolo 2 | 3 | RD-02 |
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

### RD-02 · Audit e verifica finale del fascicolo 2

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** adesso; precede l'avvio del fascicolo 3 · **Fascicolo:** 2 · **Dipende da:** traduzioni dei tre articoli presenti.

Il confronto editoriale dei tre articoli è già stato completato: non va ripetuto. Le sessioni di lavoro hanno attestato per l'articolo 1 dieci sezioni native, 72 paragrafi e 27 didascalie; per l'articolo 2 dodici sezioni con testi, interviste, didascalie, biografia e crediti, confrontati con l'HTML; per l'articolo 3 sono presenti i record italiani di tutte le 12 sezioni native. L'utente conferma che i controlli editoriali sono conclusi. Resta soltanto la verifica umana/browser consolidata prevista da RL-10; fino al suo esito il manifest resta `in_progress` e `verified: false`.

**Fatto quando**
- [x] Confronto editoriale completato per tutti e tre gli articoli e tutte le sezioni native.
- [x] Verificati testi editoriali, titoli, byline, crediti e didascalie.
- [x] Verificate posizione e associazione delle didascalie alle figure originali; corretti anche i mapping delle pagine 34/37 e la didascalia della pagina 41.
- [x] Completati i controlli editoriali e strutturali registrati durante la lavorazione.
- [ ] Eseguita la verifica umana/browser consolidata, in italiano e in inglese, secondo RL-10.
- [ ] Aggiornato il manifest a completed e verified: true solo dopo il superamento di tutti i controlli.

## PROSSIMO

### RD-03 · Tradurre il fascicolo 3

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** immediatamente dopo la chiusura verificata del fascicolo 2 · **Fascicolo:** 3 · **Dipende da:** RD-02.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in reading.js siano ancora coerenti.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini e ordine.
- [ ] Creati e validati i record italiani e aggiornato il manifest.
- [ ] Superati i controlli tecnici e la verifica browser consolidata a fine fascicolo.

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

È presente un test isolato di traduzione per la pagina sorgente 5 dell'articolo 1 (*Turn on Your Heartlight: Inside E.T.*). Il test non rappresenta una traduzione completa né una verifica del fascicolo.

**Fatto quando**
- [ ] Inventariati tutti i contenuti editoriali e le didascalie disponibili nel corpus indicizzato.
- [ ] Tradotti tutti i contenuti disponibili, senza ricorrere a nuovo OCR o trascrizioni da immagini.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

### RD-07 · Tradurre i fascicoli 12–40

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 11, in sequenza e un fascicolo alla volta · **Fascicoli:** 12–40.

Usare il testo già ricostruito nel fork secondo RL-06. Non cercare fonti native ReadingView per questi fascicoli e non eseguire nuovo OCR.

**Fatto quando**
- [ ] Tradotti integralmente i contenuti editoriali e tutte le didascalie disponibili.
- [ ] Applicati mapping e patch esistenti, mantenendo ordine, paragrafi e associazioni alle figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.

### RD-08 · Preparare le fonti native dei fascicoli 41–172

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** progressivamente, prima di iniziare la traduzione di ciascun fascicolo nativo · **Fascicoli:** 41–172.

Gli URL ZIP sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per ogni fascicolo consultare i metadati in issues/<n>/reading.js, recuperare solo gli URL esatti dichiarati e verificare ogni file estratto con le impronte previste. Non iniziare la traduzione di un articolo prima che tutte le sue fonti siano validate.

**Fatto quando**
- [ ] Recuperati i file nativi previsti nei percorsi del fork.
- [ ] Verificati tutti i file con byte length e CRC32.
- [ ] Aggiornato il catalogo fonti con disponibilità e blocchi reali.
- [ ] Le traduzioni partono solo dopo la validazione delle fonti del relativo fascicolo.

## RIMANDATO

_Nessuna attività formalmente rimandata._

## ABBANDONATO

_Nessuna attività formalmente abbandonata._
