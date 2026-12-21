# Cinefex Reader italiano — ROADMAP

Solo lavoro aperto e futuro. Regole di scrittura: [AGENTS.md](AGENTS.md), RL-14–RL-18 e RL-21. Le modifiche concluse sono nel [CHANGELOG.md](CHANGELOG.md); la copertura tecnica è nel [manifest](content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo | Dipende da |
|---|---|---|---|---|---:|---|
| **ADESSO** | | | | | | |
| RD-09 | Ripristinare e verificare il caricamento di tutti gli articoli Reader View | IN CORSO | 🟣 MASSIMA | Prima di ogni nuova traduzione o rilascio | 1–172 | Test browser end-to-end in entrambe le lingue |
| RD-02 | Audit e verifica finale del fascicolo 2 | IN CORSO | 🔴 ALTA | Ora; prima di avviare il fascicolo 3 | 2 | Traduzioni dei tre articoli presenti |
| **PROSSIMO** | | | | | | |
| RD-03 | Tradurre il fascicolo 3 | DA FARE | 🔴 ALTA | Subito dopo la chiusura verificata del fascicolo 2 | 3 | RD-02 |
| RD-04 | Recuperare e validare le fonti native 4–10 | DA FARE | 🔴 ALTA | In parallelo a RD-03, senza rallentarlo | 4–10 | URL e impronte nel catalogo fonti |
| RD-06 | Verificare visivamente i badge di traduzione | DA FARE | 🟠 MEDIA | Al prossimo ciclo di verifica UI | — | Renderer badge già implementato |
| **PIÙ AVANTI** | | | | | | |
| RD-05 | Tradurre il fascicolo 11 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 11 | RD-03; corpus indicizzato |
| RD-07 | Tradurre i fascicoli 12–40 | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza | 12–40 | RD-05; flusso indicizzato RL-06 |
| RD-08 | Preparare le fonti native dei fascicoli 41–172 | DA FARE | 🟠 MEDIA | Progressivamente, prima della traduzione di ciascun fascicolo | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |

---

## ADESSO

### RD-09 · Ripristinare e verificare il caricamento di tutti gli articoli Reader View

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima di ogni nuova traduzione o rilascio · **Ambito:** tutti i 172 fascicoli e i 786 articoli configurati.

L'audit statico precedente controllava le configurazioni, ma non eseguiva i renderer né caricava gli articoli nel browser. Il test end-to-end deve verificare il caricamento effettivo in inglese e italiano; i singoli fallimenti devono essere corretti alla fonte e il rilascio deve essere bloccato finché restano errori. L'audit comprende anche i collegamenti editoriali: il renderer non deve eliminare gli schemi interni `ns://Page/`, `ns://Video/` e `reader://state/`, né i collegamenti `mailto:`. Le fonti HTML native mancanti devono essere scaricate dagli URL esatti dichiarati e validate durante la preparazione dell'artefatto Pages; il Reader View deve preferire il file locale dello stesso fascicolo al recupero remoto dal browser. Il preparatore interpreta gli URL ZIP che codificano il percorso interno con `%2F`, ricavando il nome del file HTML dopo la decodifica dell'intero percorso senza consentire percorsi di destinazione non sicuri; i casi di codifica e i separatori non sicuri sono coperti da test unitari. Restano da completare la preparazione effettiva di tutte le fonti, il test browser globale e la pubblicazione.

**Fatto quando**
- [ ] Ogni articolo configurato viene aperto in Reader View in inglese e italiano.
- [ ] Le fonti native mancanti sono preparate dagli URL esatti e validate con byte length e CRC32 prima dei test e del deploy.
- [ ] Il renderer carica prima la copia locale `issues/<n>/assets/` e usa la fonte remota soltanto come fallback.
- [ ] I collegamenti editoriali supportati vengono conservati e instradati correttamente in entrambe le lingue.
- [ ] Ogni errore è classificato per fascicolo, articolo, lingua e fase.
- [ ] Tutti i guasti applicativi riproducibili sono corretti senza alterare fonti editoriali o immagini originali.
- [ ] Il controllo statico verifica i cache key distribuiti e il test browser completo passa in CI prima del deploy.

- [ ] I limiti relativi a fonti e servizi esterni sono esplicitati; nessun esito statico è presentato come prova browser.

### RD-02 · Audit e verifica finale del fascicolo 2

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** adesso; precede l'avvio del fascicolo 3 · **Fascicolo:** 2 · **Dipende da:** traduzioni dei tre articoli presenti.

Le traduzioni dei tre articoli sono presenti. Il fascicolo non è ancora chiuso: il manifest resta in_progress e verified: false finché l'audit e la verifica finale non sono superati.

**Fatto quando**
- [ ] Confrontati tutti gli articoli, tutte le pagine e tutti i blocchi con le tre fonti native.
- [ ] Verificati testi editoriali, titoli, byline, crediti e didascalie.
- [ ] Verificate posizione e associazione di ogni didascalia alla figura originale.
- [ ] Superati i controlli statici e programmatici previsti da RL-13.
- [ ] Eseguita una sola verifica umana/browser consolidata, in italiano e in inglese, secondo RL-10.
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

### RD-04 · Recuperare e validare le fonti native dei fascicoli 4–10

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** in parallelo alla traduzione del fascicolo 3, solo se il recupero non la rallenta; ogni fonte va validata prima della rispettiva traduzione · **Fascicoli:** 4–10.

Usare esclusivamente gli URL esatti dichiarati nei rispettivi issues/<n>/reading.js. Link e metadati attesi sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md).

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
