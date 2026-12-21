# Cinefex Reader italiano — ROADMAP

Solo lavoro in corso e futuro. Regole di scrittura e codici: [AGENTS.md](AGENTS.md), RL-14–RL-18. Le attività completate sono registrate in [CHANGELOG.md](CHANGELOG.md). La copertura tecnica delle pagine è mantenuta esclusivamente in [content/it/manifest.json](content/it/manifest.json); fonti, URL e impronte sono in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md).

I codici **RD-xx** sono permanenti: non si rinumerano e non si riutilizzano.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · FATTO · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. Le indicazioni temporali sono condizioni di sequenza, non scadenze inventate.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo | Dipende da |
|---|---|---|---|---|---:|---|
| **ADESSO** | | | | | | |
| RD-02 | Audit e verifica finale del fascicolo 2 | IN CORSO | 🔴 ALTA | Ora; prima di iniziare il fascicolo 3 | 2 | RD-01 |
| **PROSSIMO** | | | | | | |
| RD-03 | Tradurre il fascicolo 3 | DA FARE | 🔴 ALTA | Subito dopo RD-02 | 3 | RD-02 |
| RD-04 | Recuperare e validare le fonti native 4–10 | DA FARE | 🔴 ALTA | In parallelo al fascicolo 3, senza interromperne la traduzione | 4–10 | URL e impronte nel catalogo fonti |
| RD-06 | Verificare visivamente i badge di traduzione | DA FARE | 🟠 MEDIA | Al prossimo ciclo di verifica UI, senza bloccare la traduzione | — | Renderer badge già implementato |
| **PIÙ AVANTI** | | | | | | |
| RD-05 | Tradurre il fascicolo 11 | DA FARE | 🟠 MEDIA | Dopo il fascicolo 3; un fascicolo alla volta | 11 | RD-03; corpus indicizzato |
| RD-07 | Tradurre i fascicoli 12–40 | DA FARE | 🟠 MEDIA | Dopo il fascicolo 11, in sequenza | 12–40 | RD-05; flusso indicizzato RL-06 |
| RD-08 | Preparare le fonti native dei fascicoli 41–172 | DA FARE | 🟠 MEDIA | Prima di avviare ciascun fascicolo nativo; preparazione progressiva | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |
| RD-01 | Tradurre l'articolo 3 del fascicolo 2 | FATTO | 🔴 ALTA | Completato il 21 dicembre 2026 | 2 | Fonti native validate |

## ADESSO

### RD-02 · Audit e verifica finale del fascicolo 2

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** adesso; è il blocco che precede il fascicolo 3 · **Fascicolo:** 2 · **Dipende da:** RD-01.

I tre articoli risultano tradotti, incluso *Star Trekking at Apogee with John Dykstra*. Il manifest mantiene correttamente il fascicolo in `in_progress` e `verified: false`: la traduzione dell'ultimo articolo non equivale alla verifica complessiva.

**Fatto quando**
- [ ] Confrontati tutti gli articoli, tutte le pagine e tutti i blocchi con le tre fonti native.
- [ ] Verificati integralmente testi editoriali, titoli, byline, crediti e didascalie.
- [ ] Verificate posizione e associazione di ogni didascalia alla figura originale.
- [ ] Superati i controlli statici e programmatici previsti da RL-13.
- [ ] Eseguita una sola verifica umana/browser consolidata, in italiano e in inglese, secondo RL-10.
- [ ] Aggiornato il manifest a `completed` e `verified: true` solo dopo il superamento di tutti i controlli.

## PROSSIMO

### RD-03 · Tradurre il fascicolo 3

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** immediatamente dopo la chiusura verificata del fascicolo 2 · **Fascicolo:** 3 · **Dipende da:** RD-02.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini e ordine.
- [ ] Creati e validati i record italiani e aggiornato il manifest.
- [ ] Superati i controlli tecnici e la verifica browser consolidata a fine fascicolo.

### RD-04 · Recuperare e validare le fonti native dei fascicoli 4–10

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** in parallelo alla traduzione del fascicolo 3, se il recupero non la rallenta; le fonti devono essere validate prima della rispettiva traduzione · **Fascicoli:** 4–10.

Usare esclusivamente gli URL esatti dichiarati nei rispettivi `issues/<n>/reading.js`. I link e i metadati attesi sono già catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Il catalogo segnala 10 file nativi mancanti per i fascicoli 4–7 e 5 per i fascicoli 8–10.

**Fatto quando**
- [ ] Recuperati tutti i file previsti nei percorsi `issues/<n>/assets/`.
- [ ] Verificati byte length e CRC32 di ogni file contro i metadati del fork.
- [ ] Aggiornato il catalogo con lo stato effettivo, distinguendo file mancanti, recuperati e verificati.
- [ ] Nessun file non verificato viene considerato fonte disponibile.

### RD-06 · Verificare visivamente i badge di traduzione

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** nel prossimo ciclo di verifica UI; non blocca il lavoro editoriale.

Il renderer condiviso è già implementato in home/Fascicoli, Esplora e Cerca. La verifica richiesta è visuale e non va confusa con il controllo statico già eseguito.

**Fatto quando**
- [ ] Verificato «Non Tradotto» per i fascicoli senza traduzioni.
- [ ] Verificato «Traduzione in corso» per quelli con traduzioni parziali.
- [ ] Verificata l'assenza del badge per i fascicoli completati e verificati.
- [ ] Verificata l'assenza di tutti i badge nella modalità inglese.
- [ ] Verificati home/Fascicoli, Esplora e Cerca, incluse le diverse forme dei risultati.

## PIÙ AVANTI

### RD-05 · Tradurre il fascicolo 11

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, rispettando la lavorazione di un fascicolo alla volta · **Fascicolo:** 11.

È presente un test isolato di traduzione per la pagina sorgente 5 dell'articolo 1 (*Turn on Your Heartlight: Inside E.T.*); l'utente ha confermato che la pagina viene visualizzata correttamente. Il test non rappresenta una traduzione completa né una verifica del fascicolo.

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

Gli URL ZIP sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per ogni fascicolo consultare i metadati in `issues/<n>/reading.js`, recuperare solo gli URL esatti dichiarati e verificare ogni file estratto con le impronte previste. Non iniziare la traduzione di un articolo prima che tutte le sue fonti siano validate.

**Fatto quando**
- [ ] Recuperati i file nativi previsti nei percorsi del fork.
- [ ] Verificati tutti i file con byte length e CRC32.
- [ ] Aggiornato il catalogo fonti con disponibilità e blocchi reali.
- [ ] Le traduzioni partono solo dopo la validazione delle fonti del relativo fascicolo.

## RIMANDATO

_Nessuna attività formalmente rimandata al 21 dicembre 2026._

## ABBANDONATO

_Nessuna attività formalmente abbandonata al 21 dicembre 2026._
