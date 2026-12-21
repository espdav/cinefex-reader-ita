# ROADMAP — Cinefex Reader italiano

Aggiornata il 21 dicembre 2026. Questo documento contiene esclusivamente lo stato corrente e il lavoro ancora da svolgere. Le attività completate sono in [CHANGELOG.md](CHANGELOG.md); la copertura pagina per pagina è in [content/it/manifest.json](content/it/manifest.json); fonti e impronte native sono in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Regole di scrittura e codici: [AGENTS.md](AGENTS.md), RL-14–RL-18.

I codici **RD-xx** sono permanenti: non si rinumerano e non si riutilizzano.

## Riepilogo

| Codice | Attività | Stato | Priorità | Fascicolo | Dipende da |
|---|---|---|---|---:|---|
| RD-01 | Tradurre articolo 3 | IN CORSO | ALTA | 2 | Fonti native verificate |
| RD-02 | Verificare e chiudere fascicolo 2 | DA FARE | ALTA | 2 | RD-01 |
| RD-03 | Avviare traduzione fascicolo 3 | DA FARE | ALTA | 3 | RD-02 |
| RD-04 | Recuperare fonti native fascicoli 4–10 | DA FARE | ALTA | 4–10 | URL e impronte in READINGVIEW_SOURCES.md |
| RD-05 | Proseguire traduzione fascicolo 11 | DA FARE | MEDIA | 11 | Corpus indicizzato e mapping già presenti |
| RD-06 | Verificare badge nelle viste principali | DA FARE | MEDIA | — | Renderer badge già implementato |
| RD-07 | Tradurre fascicoli 12–40 | DA FARE | MEDIA | 12–40 | Flusso indicizzato RL-06 |
| RD-08 | Preparare fonti native fascicoli 41–172 | DA FARE | MEDIA | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |

## ADESSO

### RD-01 · Tradurre articolo 3

**Stato:** IN CORSO · **Priorità:** ALTA · **Fascicolo:** 2 · **Dipende da:** fonti native verificate.

Tradurre integralmente *Star Trekking at Apogee with John Dykstra* (Don Shay) dal file nativo già presente e verificato.

**Fatto quando**
- [ ] Inventariati tutti i blocchi editoriali, le pagine e le didascalie.
- [ ] Tradotti tutti i contenuti, inclusi byline e crediti.
- [ ] Creati e validati i record JSON italiani per tutte le pagine effettive.
- [ ] Aggiornato il manifest senza dichiarare il fascicolo completo.

### RD-02 · Verificare e chiudere fascicolo 2

**Stato:** DA FARE · **Priorità:** ALTA · **Fascicolo:** 2 · **Dipende da:** RD-01.

Completare l'audit dell'intero fascicolo dopo la traduzione dell'articolo 3. Gli articoli 1 (*Of Ice Planets, Bog Planets, and Cities in the Sky*) e 2 (*Miniature Giant*) risultano già tradotti; il terzo è l'unico articolo ancora da tradurre.

**Fatto quando**
- [ ] Confrontati tutti gli articoli e tutte le pagine con le tre fonti native.
- [ ] Verificate tutte le didascalie e le associazioni con le figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Eseguita una sola verifica umana/browser consolidata in italiano e inglese.
- [ ] Manifest aggiornato a `completed` e `verified: true` solo dopo il superamento dei controlli.

## PROSSIMO

### RD-03 · Avviare traduzione fascicolo 3

**Stato:** DA FARE · **Priorità:** ALTA · **Fascicolo:** 3 · **Dipende da:** RD-02.

Le tre fonti native del fascicolo 3 sono già presenti e le impronte byte/CRC32 sono state verificate. Dopo il fascicolo 2, inventariare e tradurre il fascicolo 3 integralmente.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i testi e le didascalie.
- [ ] Tradotti e verificati tutti i contenuti.
- [ ] Eseguiti i controlli tecnici e la verifica browser finale.
- [ ] Aggiornato il manifest in modo coerente.

### RD-04 · Recuperare fonti native fascicoli 4–10

**Stato:** DA FARE · **Priorità:** ALTA · **Fascicoli:** 4–10.

Recuperare soltanto gli URL esatti dichiarati nei rispettivi `reading.js`, usando i link e le impronte già raccolti in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Il catalogo riporta 10 file nativi mancanti per i fascicoli 4–7 e 5 per i fascicoli 8–10. Verificare byte length e CRC32 dopo ogni upload/recupero.

**Fatto quando**
- [ ] Tutti i file attesi sono presenti nei percorsi `issues/<n>/assets/`.
- [ ] Tutti i file superano i controlli byte length e CRC32.
- [ ] Il catalogo delle fonti riporta lo stato reale, senza conteggiare file non verificati come disponibili.

## PIÙ AVANTI

### RD-05 · Proseguire traduzione fascicolo 11

**Stato:** DA FARE · **Priorità:** MEDIA · **Fascicolo:** 11.

È presente una traduzione di test per la pagina sorgente 5 dell'articolo 1 (*Turn on Your Heartlight: Inside E.T.*). L'utente ha confermato che la pagina si apre e viene renderizzata correttamente. Questo test isolato non equivale alla traduzione o verifica del fascicolo.

**Fatto quando**
- [ ] Tradotti tutti i testi editoriali e le didascalie disponibili nel corpus indicizzato.
- [ ] Verificati mapping, paragrafi e associazioni figure/caption.
- [ ] Eseguito il controllo browser consolidato a fine fascicolo.
- [ ] Aggiornato il manifest solo per i record effettivamente presenti.

### RD-06 · Verificare badge nelle viste principali

**Stato:** DA FARE · **Priorità:** MEDIA.

Il renderer condiviso dei badge è già implementato in home/Fascicoli, Esplora e Cerca. In italiano mostra «Non Tradotto» o «Traduzione in corso» secondo il manifest; i fascicoli completati e verificati non hanno badge. In inglese i badge non devono comparire.

**Fatto quando**
- [ ] Verificati visivamente i tre stati in home/Fascicoli, Esplora e Cerca.
- [ ] Verificata l'assenza dei badge in modalità inglese.
- [ ] Corrette eventuali differenze di visualizzazione tra le viste.

### RD-07 · Tradurre fascicoli 12–40

**Stato:** DA FARE · **Priorità:** MEDIA · **Fascicoli:** 12–40.

Usare esclusivamente il testo già ricostruito nel fork e il flusso indicizzato descritto da RL-06. Nessun nuovo OCR o trascrizione da immagini.

**Fatto quando**
- [ ] Tradotti tutti i contenuti editoriali e le didascalie disponibili.
- [ ] Verificati mapping e renderer.
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.

### RD-08 · Preparare fonti native fascicoli 41–172

**Stato:** DA FARE · **Priorità:** MEDIA · **Fascicoli:** 41–172.

Le fonti ZIP sono catalogate in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per ogni fascicolo, leggere i metadati in `issues/<n>/reading.js`, recuperare gli URL esatti dichiarati e verificare i file estratti con le impronte byte/CRC32. Non iniziare una traduzione nativa prima che tutte le fonti dell'articolo siano validate.

**Fatto quando**
- [ ] Ogni file nativo previsto è stato recuperato nel fork.
- [ ] Tutti i file sono verificati con byte length e CRC32.
- [ ] Il catalogo fonti riflette disponibilità e blocchi effettivi.

## RIMANDATO

_Nessuna attività formalmente rimandata al 21 dicembre 2026._

## ABBANDONATO

_Nessuna attività formalmente abbandonata al 21 dicembre 2026._
