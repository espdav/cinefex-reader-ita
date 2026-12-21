# CHANGELOG — Cinefex Reader italiano

Registro storico, in ordine cronologico inverso, delle modifiche effettivamente introdotte. Ogni commit ha una voce distinta con identificativo completo, motivo, file interessati e dettagli. Lo stato aperto resta nella [ROADMAP.md](ROADMAP.md); i dati tecnici di copertura restano nel [manifest](content/it/manifest.json).

**Nota sugli identificativi:** l'hash di un commit dipende dal contenuto del commit stesso e non può essere inserito nel medesimo contenuto senza creare un riferimento circolare. La voce del commit corrente viene quindi completata con il suo hash integrale nel successivo aggiornamento documentale. Le voci storiche precedenti al registro per commit sono conservate in fondo.

## Riepilogo

- Il registro dettagliato per commit inizia con la riorganizzazione documentale del 21 dicembre 2026.
- Le voci storiche precedenti sono conservate senza riscriverne il contenuto; gli hash non registrati all'epoca non vengono inventati.
- Ultimo commit documentato prima della riconciliazione: 762d99fe4abd413c66bf35de68791ffc687dd628.
- La completezza dei commit successivi al commit-base 0e6683daa68b91236ea372f0db5515a140de10ac è ora verificata automaticamente in CI.

## Registro per commit

## Commit corrente — hash da registrare nel successivo aggiornamento

**Data:** 21 dicembre 2026  
**Perché:** correggere il controllo automatico della cronologia e ordinare correttamente la voce provvisoria prima delle voci con hash definitivo.

**File e modifiche**
- scripts/verify-changelog.py: il controllo conta soltanto gli hash nei campi Commit, evitando falsi duplicati quando un hash è citato nella descrizione di un'altra modifica; verifica inoltre l'ordine della voce provvisoria.
- CHANGELOG.md: spostata la voce provvisoria in testa al registro e registrato il commit bcc2e370aae2b6186a54cce699821a7797a0e955.

**Controlli:** il controllo automatico introdotto nel commit precedente ha individuato correttamente l'errore di ordinamento della voce provvisoria. Il workflow associato è stato sostituito da questo commit correttivo prima di poter attestare il superamento della pipeline.

## 21 dicembre 2026 · Verifica automatica della completezza del CHANGELOG

**Commit:** bcc2e370aae2b6186a54cce699821a7797a0e955  
**Perché:** evitare che modifiche reali restino senza una voce nel registro e intercettare omissioni prima della pubblicazione.

**File e modifiche**
- scripts/verify-changelog.py: aggiunto il controllo Git che richiede una voce per ogni commit successivo al commit-base documentato, un solo hash completo per voce e una sola voce provvisoria per HEAD.
- .github/workflows/pages.yml: impostato fetch-depth: 0 e aggiunta la verifica della cronologia prima dei test Reader View e del deploy.
- AGENTS.md: introdotta RL-23, che rende obbligatorio il controllo automatico del CHANGELOG.
- ROADMAP.md: aggiunto il controllo della cronologia ai criteri di chiusura di RD-09.
- CHANGELOG.md: riconciliati i commit 4aa7258ce01415c9717f805c1cb61aa687a53804 e a2d1aafcfeb91d8b9bb0d80d895ef6b7281aed3c.

**Verifiche:** il controllo statico e la CI di questo commit non sono stati completati prima della correzione successiva; la prima esecuzione è stata sostituita e non è considerata superata.


## 21 dicembre 2026 · Allineamento del verificatore dei cache key distribuiti

**Commit:** a2d1aafcfeb91d8b9bb0d80d895ef6b7281aed3c  
**Perché:** il nuovo test browser era stato bloccato da una regola statica che cercava ancora il vecchio cache key readerfix2, mentre i 172 fascicoli distribuivano già readerfix3.

**File e modifiche**
- scripts/verify-reader-view.py: aggiornato il controllo del cache key degli articoli indicizzati da readerfix2 a readerfix3.
- AGENTS.md: precisato che la verifica statica dei cache key deve corrispondere agli asset effettivamente distribuiti.
- ROADMAP.md: aggiunto il controllo esplicito dei cache key alla checklist di ripristino Reader View.
- CHANGELOG.md: completata la registrazione del commit precedente e documentata la correzione.

**Verifiche:** il controllo statico e i test Python risultano superati nel workflow GitHub Actions. Il test browser è stato avviato ma non è stato attestato come superato; il workflow è stato sostituito dalla successiva esecuzione CI e non viene considerato una verifica end-to-end conclusa.

## 21 dicembre 2026 · Test browser end-to-end e correzioni del renderer

**Commit:** 4aa7258ce01415c9717f805c1cb61aa687a53804  
**Perché:** correggere il doppio inserimento delle traduzioni native e introdurre una prova browser reale, bloccante per la pubblicazione, in sostituzione dell'affidamento ai soli controlli statici.

**File e modifiche**
- assets/js/reader-content.js: rimosso il primo ciclo che inseriva i paragrafi italiani prima di ricostruire la sequenza originale di paragrafi e figure, evitando la duplicazione del testo.
- assets/js/reading-view.js: gli errori nel caricamento dei record italiani non vengono più ignorati; i log identificano fase, fonte e causa.
- issues/*/index.html: aggiornati i cache key di reader-content.js e reading-view.js in tutti i 172 fascicoli.
- scripts/test-reader-browser.py: aggiunto il test Playwright che tenta il caricamento di ogni articolo in entrambe le lingue e registra gli errori per fascicolo e articolo.
- .github/workflows/pages.yml: aggiunta l'esecuzione browser prima del deploy.
- AGENTS.md: introdotta RL-22 per rendere obbligatorio il test browser end-to-end.
- ROADMAP.md: aggiunta RD-09 con priorità massima per ripristino e verifica completa del Reader View.

**Verifiche:** il primo workflow è fallito nella validazione statica perché il verificatore controllava ancora il cache key precedente; di conseguenza il test browser non è stato avviato e il deploy è stato correttamente bloccato. La correzione è registrata nel commit successivo.


## 21 dicembre 2026 · Riorganizzazione della ROADMAP e ordine operativo

**Commit:** 762d99fe4abd413c66bf35de68791ffc687dd628  
**Perché:** rendere immediatamente leggibili priorità, sequenza di esecuzione e dipendenze, distinguendo il lavoro attivo da quello successivo e futuro.

**File e modifiche**
- ROADMAP.md: introdotta la struttura ADESSO / PROSSIMO / PIÙ AVANTI, con riepilogo di stato, priorità, momento di esecuzione, fascicolo e dipendenze; aggiunti criteri verificabili per ogni attività.
- ROADMAP.md: riconosciuto come concluso il lavoro di traduzione dell'articolo 3 del fascicolo 2; mantenuta separata la verifica finale del fascicolo.
- AGENTS.md: precisato che ogni attività della roadmap deve indicare quando si svolge e da quali attività dipende.
- CHANGELOG.md: registrata la riorganizzazione documentale.

**Verifiche:** confrontata la roadmap con lo stato delle traduzioni e con i file del repository.

## 21 dicembre 2026 · Revisione editoriale e manifest del fascicolo 2

**Commit:** 5bb02283cadc12191a4d3d41a1d0b892f98b1c6a  
**Perché:** correggere una descrizione non fedele alla fonte e riallineare i riferimenti tecnici alle pagine italiane realmente presenti.

**File e modifiche**
- content/it/issues/2/pages/059.json: sostituito «stazione spaziale fluttuante» con «antenna spaziale fluttuante», coerentemente con la descrizione di Epsilon 9 nella fonte nativa.
- content/it/manifest.json: riconciliato l'elenco delle pagine tradotte del fascicolo 2, mantenendo identificatori unici e ordinamento numerico.
- ROADMAP.md: portata RD-02 a IN CORSO, perché la traduzione dell'articolo 3 era terminata e restava l'audit del fascicolo.
- Controlli: verificati i riferimenti unici del manifest e la presenza dei record indicati.

## 21 dicembre 2026 · Fascicolo 2, articolo 3 — completamento delle pagine 68 e 71

**Commit:** 29a7e2a8b28d529a57c9a9a1e628139b02eb63b8  
**Perché:** completare le ultime sezioni mancanti dell'intervista e portare a termine la copertura editoriale dell'articolo.

**File e modifiche**
- content/it/issues/2/pages/068.json e 071.json: aggiunti i testi italiani completi e tutte le didascalie testuali delle due pagine.
- content/it/manifest.json: aggiunti i riferimenti 68 e 71.
- ROADMAP.md: chiusa RD-01 e lasciata aperta la verifica complessiva del fascicolo 2.
- Controlli: confronto strutturale con le sezioni native; conteggio dei paragrafi e delle didascalie mantenuto rispetto alla fonte.

## 21 dicembre 2026 · Fascicolo 2, articolo 3 — pagine 64 e 67

**Commit:** cc8ab96b247101de8f1969c19f409a6379bc597c  
**Perché:** proseguire la traduzione integrale dell'intervista mantenendo l'allineamento tra fonte, record pagina e manifest.

**File e modifiche**
- content/it/issues/2/pages/064.json e 067.json: aggiunte le traduzioni editoriali e le didascalie delle due sezioni.
- content/it/manifest.json: aggiunti i riferimenti alle pagine 64 e 67.
- CHANGELOG.md: registrata la terza tranche dell'articolo.
- Controlli: verificata la corrispondenza delle sezioni e delle didascalie con il contenuto nativo.

## 21 dicembre 2026 · Fascicolo 2, articolo 3 — pagine 59, 60 e 63

**Commit:** 58d225df3c3f220848ed687e62c2a50c19e54563  
**Perché:** estendere la traduzione alle sezioni successive dell'intervista senza alterare la struttura del Reader View.

**File e modifiche**
- content/it/issues/2/pages/059.json, 060.json e 063.json: aggiunti i testi editoriali italiani e le didascalie corrispondenti.
- content/it/manifest.json: aggiunti i tre riferimenti pagina.
- CHANGELOG.md: registrata la seconda tranche.
- Controlli: confrontati conteggi e associazioni delle didascalie con le sezioni native; la pagina 59 è stata successivamente corretta nel commit 5bb02283cadc12191a4d3d41a1d0b892f98b1c6a.

## 21 dicembre 2026 · Fascicolo 2, articolo 3 — pagine 50, 51, 52, 55 e 56

**Commit:** b21437eaba2512d5f3259e8af2823260f3455997  
**Perché:** avviare la traduzione integrale dell'articolo dopo la validazione della sua fonte nativa.

**File e modifiche**
- content/it/issues/2/pages/050.json, 051.json, 052.json, 055.json e 056.json: creati i record italiani per le prime cinque sezioni tradotte, con titolo e byline nella pagina 50.
- content/it/manifest.json: registrate le pagine tradotte.
- ROADMAP.md: portata RD-01 a IN CORSO.
- Controlli: verificata la struttura dei record e il mantenimento delle didascalie nelle rispettive figure.

## 21 dicembre 2026 · Chiarimento delle regole documentali

**Commit:** 438fd96f9dffaac88ca25c1d66ec82059e5630c0  
**Perché:** eliminare ambiguità sugli stati della roadmap e rendere esplicito l'aggiornamento documentale coordinato.

**File e modifiche**
- AGENTS.md: chiarita la gestione della data e l'obbligo di aggiornamento dei documenti principali a ogni commit.
- ROADMAP.md: corretto lo stato di RD-01 in DA FARE, perché la traduzione non era ancora iniziata in quel momento.
- CHANGELOG.md: registrati i chiarimenti sulle regole e sugli stati.
- Controlli: confrontata la sequenza degli stati con la cronologia dei commit successivi.

## 21 dicembre 2026 · Riorganizzazione iniziale della documentazione

**Commit:** cbd9f7cf77adac90d0300f070d69848cdd2e26f3  
**Perché:** separare regole permanenti, lavoro futuro e cronologia, evitando che AGENTS.md diventasse un registro di avanzamento.

**File e modifiche**
- AGENTS.md: ridotto da documento operativo misto a insieme di regole e rimandi; introdotti i codici RL-xx.
- ROADMAP.md: creato come sede dello stato e delle attività ancora da svolgere, con codici RD-xx.
- CHANGELOG.md: creato per conservare la cronologia trasferita da AGENTS.md.
- Controlli: verificata la presenza dei tre documenti e la separazione iniziale delle rispettive responsabilità.

## 21 dicembre 2026 · Standard documentali per tutti i Markdown

**Commit:** 0e6683daa68b91236ea372f0db5515a140de10ac  
**Perché:** rendere le regole documentali applicabili a tutti i Markdown e rimuovere istruzioni locali obsolete o in conflitto con il flusso autorizzato.

**File e modifiche**
- AGENTS.md: ampliati RL-14–RL-18 e aggiunta RL-21 per definire responsabilità univoche, formato di ciascun documento, registrazione per commit, risoluzione del vincolo dell'hash e audit di tutti i Markdown.
- ROADMAP.md: rimossa l'attività RD-01 ormai conclusa; RD-02 non dipende più da un'attività completata e la roadmap contiene soltanto lavoro aperto o futuro.
- content/it/README.md, scripts/indexing/README.md e scripts/reader-view/README.md: chiariti gli ambiti locali, rimosse indicazioni obsolete o non autorizzate.
- CHANGELOG.md: introdotto il registro distinto per commit, con motivazioni, file e dettagli.

**Controlli:** confrontato l'inventario dei Markdown tracciati; riviste le istruzioni locali; controllati i collegamenti interni modificati.


## Cronologia precedente

- **2026-12-21:** The two issue-2 native Reading View files are tracked locally at `issues/2/assets/1.ReadingView.html` and `issues/2/assets/2.ReadingView.html`; their byte lengths and CRC32 match the fingerprints in this fork's `issues/2/reading.js`. No third-party repository may be consulted for further source discovery. Next: inventory only the native sources present in this fork and proceed within the article scope defined by its own `issues/2/reading.js`.

- **2026-12-21:** Standardized the mandatory pre-translation Reading View discovery procedure in Section 2A. Rechecked issue 2 across both fork branches and both upstream branches using complete recursive Git trees, and queried GitHub path history for the two expected filenames: neither native HTML file is tracked or has path history in those repositories. `issues/2/reading.js` supplies the exact article titles/authors, expected filenames, byte lengths, and CRC32 values, but its source URLs point to prohibited Archive.org content; no download was attempted. The 72 `issues/2/pages/*.html` files are image wrappers, not editorial sources. Issue 2 remains blocked and unverified. Next: use the standardized discovery checklist for every issue and resume issue 2 only when both native HTML sources are available through an allowed source.


- **2026-12-21:** Added a shared translation-status badge to the home issue catalogue, the Esplora title cards, and both grouped-issue and individual-page results in Cerca. Bumped the affected CSS/JS asset versions so browsers do not retain cached pre-badge files. The badge reads `Non Tradotto` for every issue that is not both completed and verified; completed/verified issues display no badge. Status is read from `content/it/manifest.json`, so the UI stays synchronized with translation progress. Rechecked issue 2 source availability in the current tree and Git history: no native Reading View HTML is present, so its two legacy draft records remain uncertified. Next: resume issue 2 only if its authoritative HTML source is supplied or found; otherwise identify the next issue with native Reading View HTML.

- **2026-12-21:** Completed the translation-record coverage and source inventory pass for *Into the V’ger Maw with Douglas Trumbull*: all 24 translatable native page sections have Italian records, while page 5 is image-only. Checked the caption-only pages and the source/Italian paragraph and caption inventories on pages 14–18 and 29–33; page 31 includes its opening effects descriptions, interview, and four captions. Identified a Reader View ordering issue: translated prose was emitted before all figures, moving image groups away from their positions among the source paragraphs. Updated `reader-content.js` to interleave translated paragraphs and original figures in native source order, preserving captions inside figures and original image assets. This code change is not yet browser-verified. Issue 1 remains `in_progress`, `verified:false`, because article 2 and final Reader View checks remain. Next: run browser regression on article 1, then finish article 2 Reader View verification.

- **2026-12-21:** Completed another source-to-Italian pass on the first article's ending and found a further omission on source page 31: the two opening editorial paragraphs describing the transcendence animation and the laser-scanned exterior wormhole were absent from the Italian prose, although the later interview was present. Added both paragraphs before the existing interview text, preserving the four caption entries and their figure order. Rechecked page 29's four caption entries, page 32's opening question and interview, and page 33's closing credit against native HTML; their content is represented. Earlier checks of pages 4, 6–12, and 14–18 found no definite additional omission in this pass. Issue 1 remains `in_progress`, `verified:false`; full sentence-level review of every first-article paragraph/caption and browser Reader View regression remain outstanding. Next: continue the audit of pages 19–28 and verify the actual rendered reader, including page 31 captions.

- **2026-12-21:** Continued sentence-level comparison of first-article pages 19–28 against the native source. On page 19, corrected `one frame fit right in front of the other`: in context it describes the physical model sections overlapping, not a camera shot, so the Italian now reads `un elemento si inserisse perfettamente davanti all’altro`. Reviewed the current Italian text and caption records for pages 20, 22–24, 26–28; no additional definite omission was established in this pass. Coverage and manifest are unchanged. Next: continue sentence-level source comparison on the remaining first-article pages, then run real Reader View regression checks for header, text, and caption placement. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Fixed first-article header translation lookup in `reader-content.js`. Its source HTML begins with an image-only page 5 before the title on page 4, so looking up the header by `article.refs[0]` incorrectly searched translation page 5. The renderer now resolves the page number containing the native `<articleTitle>` and uses that record's translated `heading`/`byline`. JavaScript syntax check passed. Next: verify Reader View behavior and finish editorial review; no browser test is claimed.

- **2026-12-21:** Localized the first article's Reader View header in page 4's Italian record: `Nelle fauci di V’ger con Douglas Trumbull` and `Intervista di Don Shay`. The native Reader View renderer already supports translated `heading` and `byline` fields, added earlier for article 2; this change supplies the missing article 1 values without duplicating them in the body translation. Next: verify the header and caption placement in Reader View and continue the semantic audit. Issue 1 remains in progress and unverified.

- **2026-12-21:** Reconciled the page inventory against all 25 native `<page>` elements in the first article. Removed orphan records 017, 021, and 025 and their manifest entries: the source has no page elements with those numbers, and their caption text duplicates captions already present under source pages 016, 020, and 024 (which contain images labelled p17, p21, and p25). Issue 1 manifest coverage is now 56 IDs: 24 valid first-article source pages plus 32 second-article source pages. Page 5 remains image-only and its legacy OCR-derived record stays excluded. No translated source content was lost; duplicate caption arrays are removed only after confirming the corresponding captions remain under their actual source page records. Next: finish semantic comparison and Reader View tests; issue 1 remains in progress and unverified.

- **2026-12-21:** Normalized first-article page 11 to `full_page_translation` (8/8 source paragraphs) and page 33 to `full_page_translation` (closing copyright and special-effects photography credit). Localized the film title in the page 33 credit as `Star Trek – Il film`. No manifest coverage change.

- **2026-12-21:** Normalized first-article pages 9 and 10 to `caption_translation` after confirming the native source contains no editorial paragraphs and has two and one caption blocks respectively; the Italian arrays match those counts. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 27 and 28 after comparing the source inventories: page 27 has 10/10 editorial paragraphs and page 28 has 7/7. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 23 and 24 after checking the native source inventories: page 23 has 13/13 editorial paragraphs; page 24 has 4/4 paragraphs and 4/4 captions. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reviewed first-article page 19's ten-paragraph translation against the native source, refined `front snoot of a mini-mole` to `cono frontale di un Mini-Mole`, and normalized the record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Refined first-article page 20 caption 4 against the native source: clarified that the electronic shutter records up to two hundred progressively shifted images on one negative. Confirmed page 20 has seven editorial paragraphs and four captions, all represented in Italian, and normalized its record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Found and corrected a major omission in the first article. Native source page 31 contains four editorial paragraphs following its four caption groups; the Italian record previously contained only the captions. Translated all four paragraphs in full, retained the four captions, and changed the record to `full_page_translation`. This page includes the interview explanation of the proposed slit-scan warp-drive effect and why the technique was abandoned. No manifest coverage change: page 31 was already indexed. Page 20 has also been normalized to `full_page_translation`; caption 4 now more clearly describes the progressively shifted exposures. Page 19 has also been normalized to `full_page_translation`, with the lighting term `front snoot` rendered as `cono frontale`. Pages 23 and 24 have now also been normalized to `full_page_translation` after matching their 13 and 4 source paragraphs respectively. Pages 27 and 28 have now also been normalized to `full_page_translation` after matching their 10 and 7 source paragraphs respectively. Pages 9 and 10 are confirmed caption-only and now carry `caption_translation`; their two and one caption blocks respectively are represented in Italian. Page 11's eight prose paragraphs and page 33's closing photography/copyright credit are now marked `full_page_translation`; page 33's film title is localized as `Star Trek – Il film`. Next: continue semantic review of remaining first-article pages and test Reader View. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Continued review of the final article section. Compared the Italian prose structure on pages 19, 20, 23, 24, 27, and 28 with the source inventory; their paragraph counts align (10, 7, 13, 4, 10, and 7 respectively). Confirmed page 22's three captions and page 26's single caption are the only content on those source pages and normalized both records to `caption_translation`. Pages 20 and 24 retain their four captions each; page 32's restored opening question brings its prose to 11 blocks, matching the source, alongside two captions. Page 33 contains the closing copyright/photography credit. This is a structural and editorial pass, not yet final sentence-by-sentence certification of every page or a browser-rendered Reader View test. Next: continue source-level sentence and caption comparison for pages 19–28, then verify pages 32–33 in the reader.

- **2026-12-21:** Checked source-page paragraph and caption counts across the remaining first-article section (pages 19, 20, 22–24, 26–28, 32, and 33). Found a missing opening interviewer question on source page 32 (`With your motion control system?`), which had been omitted while the answer and remaining interview were present. Restored the question at the start of page 32's Italian translation and set the record to `full_page_translation`; its two caption entries remain present. The other inspected records have matching prose/caption counts, but their final semantic review is still pending. Next: continue sentence-level checks on pages 19–28 and verify the end matter on pages 32–33. Issue 1 remains in progress and unverified.

- **2026-12-21:** Audited the next first-article section against native HTML. Page 15's thirteen editorial paragraphs are represented in Italian; page 16's three prose paragraphs and four caption entries match the source (the caption groups include images labelled p16 and p17 within the same source page element); page 18 is caption-only and its single caption is translated. Normalized page 15 and 16 to `full_page_translation` and page 18 to `caption_translation`. Next: continue with source pages 19–28 and 32–33, checking text and caption-to-image order. Issue 1 remains in progress and unverified.

- **2026-12-21:** Continued the first-article audit against native source HTML. Reviewed the Italian prose on source pages 4, 6, 7, and 8 against the corresponding source paragraphs; all content is represented (some long source paragraphs are intentionally split into shorter Italian paragraphs). Confirmed page 4's nine source paragraphs, page 6's five, page 8's ten, and page 7's full nine-paragraph content despite its eleven Italian paragraph blocks. Corrected the repeated title punctuation to `Star Trek – Il film` and normalized these four records to `full_page_translation`. Together with the preceding page-boundary audit, source pages 12, 14, 29, and 31 have also been reconciled for caption placement/status. Next: continue the article audit with pages 15, 16, 18–28, and 32–33; issue 1 remains in progress and unverified.

- **2026-12-21:** Began the source audit of *Into the V’ger Maw with Douglas Trumbull*. The native HTML contains 25 page elements and no page-num 13 or 30. Source page 5 contains only an image group with no caption or editorial text. The three captions referring to printed page 13 and the interview continuation are inside the native page 12 element; the two captions referring to printed page 30 are inside native page 31, before its two page-31 captions. Existing Italian records 012, 029, and 031 already carry these source contents; no invented 013/030 records are appropriate. Normalized translation statuses for 012 (`full_page_translation`) and caption-only records 014, 029, 031 (`caption_translation`). Next: audit the remaining prose and figure/caption mappings across all native page elements; issue 1 remains in progress and unverified.

- **2026-12-21:** Completed the final content audit of *Creating an Alien Ambience*: all 32 native `<page>` sections (34–71, excluding absent page tags) have corresponding Italian records; prose paragraph counts and boundaries match source, all 50 caption blocks are translated in order, and page 71 includes the closing credits located outside its final page element. Cross-checked the caption text against the source for all caption-bearing pages and reviewed prose page-by-page across the article. The audit exposed one Reader View presentation issue on page 34: the article title and byline were also being repeated as body text while the header remained English. Added optional translated `heading`/`byline` support to the native Reader View header and moved the page 34 byline into its dedicated JSON field, leaving the page translation body empty. The page-by-page structural audit confirms 32/32 prose paragraph counts (including the expected additional closing-credit paragraph on page 71) and 50/50 caption entries. Next: run package and Reader View regression checks, then resume the first article's unresolved pages (5, 13, 30). Issue 1 remains `in_progress`, `verified:false` because the first article is not yet fully audited.

- **2026-12-21:** Completed a structural and caption-to-source audit across all 32 native page sections of *Creating an Alien Ambience* (source page numbers 34–71, excluding numbers with no `<page>` section). Every source prose paragraph has a corresponding Italian paragraph; page 71 additionally includes the closing publication credits outside the final page element. All source caption blocks match the Italian caption arrays in count and order, including caption-only pages, and the original figure placement is retained by the reader renderer. Refined page 60 caption 1: `sospeso con un’imbracatura a fili` → `sospeso a un sistema di cavi`, more faithfully reflecting the source’s wire rig. This establishes coverage and caption mapping, not a claim that every sentence has received a final stylistic proofread. Next: perform final editorial pass on the article and test the rendered Reader View before changing any completion/verification status.

- **2026-12-21:** Audited all three caption blocks on source page 42 directly against the native Reading View HTML and confirmed their order and image association. Corrected the grammatical typo `fu sceluto` → `fu scelto` in the first caption. No coverage change; manifest remains unchanged. Continue semantic prose/caption audit across pages 34–50, then remaining page ranges.

- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared all nine prose paragraphs on source page 56 with the Italian record; paragraph sequence and coverage match. Corrected a grammatical agreement error in the facehugger finger passage (`uno dei dita` → `una delle dita`). The page remains `full_page_translation`; this is an editorial correction, not a coverage change. Next: continue the semantic audit of the remaining second-article pages and verify every caption against its figure.

- **2026-12-21:** Corrected two substantive omissions in *Creating an Alien Ambience* using the native Reading View HTML. Page 51 had ten source paragraphs but only nine Italian paragraph blocks because two adjacent source paragraphs had been merged; restored the original paragraph boundary. Page 52 had five source editorial paragraphs absent from its Italian record; translated all five and retained its four existing captions in their original caption array. Programmatic comparison confirms page 51: 10/10 prose paragraphs, 0/0 captions; page 52: 5/5 prose paragraphs, 4/4 captions. Both records are now `full_page_translation`; issue 1 remains `in_progress`, `verified:false`, and its manifest page list already contained 51 and 52. Next: continue auditing the remaining pages of the second article and verify figure-caption placement in Reader View.

- **2026-12-21:** Extended the page-by-page audit of *Creating an Alien Ambience*: pages 57, 58, and 62 are caption-only and their 3, 1, and 3 captions respectively match the native HTML in order; page 60 has six editorial paragraphs and four captions, all represented in the Italian JSON. Together with the previous audit, pages 55, 56, 57, 58, 60, 62, 67, 68, and 71 have now been structurally checked against native source paragraph/caption counts. This is a structural and text-alignment check, not final issue verification. Next: continue auditing the remaining pages and inspect all caption-to-figure mappings in the reader.

- **2026-12-21:** Audited the second article's native source pages 55 and 56 against their Italian records. Both contain nine source paragraphs and nine corresponding Italian paragraphs; neither has caption-bearing image groups. Paragraph order and page boundaries align. Removed obsolete unpadded draft duplicates `39.json`–`45.json`: each was marked partial and superseded by its canonical padded page record (039–045), which is already present in the manifest. Updated the repository inventory; the article remains in progress and unverified. Next: continue the source-to-translation audit for the remaining article pages, including captions and end matter.

- **2026-12-21:** Reconciled the issue 1 page-file inventory after removing the invalid `061.json`: 67 JSON files remain, including the seven unpadded legacy duplicates and `005.json`, which still require inspection against the source before cleanup.

- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared pages 67, 68, and 71 paragraph-by-paragraph and caption-by-caption against `issues/1/assets/2.ReadingView.html`; all five captions on 67, four on 68, and four on 71 are represented in order. Added the article's closing photography/reproduction acknowledgements to page 71, which were outside the final `<page>` element in the source HTML and absent from the translation record. The article remains in progress and unverified. Next: continue auditing the remaining source pages and reconcile the legacy unpadded page JSON files before any completion claim.

- **2026-12-21:** Corrected a page-boundary mapping error in *Creating an Alien Ambience*: the editorial text stored under page 061 belongs to native source page 060 (the HTML has no page-num 61). Merged the complete prose into 060 alongside its four captions, removed the invalid 061 record and manifest reference. The article remains in progress and unverified. Next: continue source-to-JSON audit of the remaining pages and reconcile legacy files.

- **2026-12-21:** Ripresa la revisione del secondo articolo, *Creating an Alien Ambience*, direttamente dal Reading View HTML nativo. Rifinita la pagina sorgente 40: resi più naturali e precisi i riferimenti al reparto effetti speciali e ai direttori artistici. La pagina resta `full_page_translation`; l’articolo e il fascicolo restano non verificati. Prossima azione: continuare il confronto pagina per pagina tra HTML nativo e JSON italiani, verificando soprattutto completezza editoriale e corrispondenza delle didascalie.

- **2026-12-21:** Removed the obsolete `content/TRANSLATION_STATUS.md` pointer file. `AGENTS.md` remains the sole human-readable progress and handoff document; `content/it/manifest.json` remains the machine-readable tracker.

- **2026-12-21:** Added this mandatory per-commit status and handoff contract. Reorganized the repository overview in `README.md` so it documents application architecture and usage rather than translation progress. No editorial translations were added in this documentation change.



## 21 dicembre 2026 · Correzione del renderer e introduzione dei test browser

**Commit:** 4aa7258ce01415c9717f805c1cb61aa687a53804  
**Perché:** correggere il doppio inserimento delle traduzioni native e sostituire l'audit solo statico con un controllo browser bloccante per la pubblicazione.

**File e modifiche**
- assets/js/reader-content.js: rimosso il primo ciclo che inseriva i paragrafi italiani prima di ricostruire la sequenza originale di paragrafi e figure; il contenuto non viene più duplicato.
- assets/js/reading-view.js: gli errori nei record italiani non vengono più ignorati; i log includono fase, fonte e causa.
- issues/*/index.html: aggiornati i cache key di reader-content.js e reading-view.js in tutti i 172 fascicoli.
- scripts/test-reader-browser.py: aggiunto il test Playwright per il caricamento degli articoli in inglese e italiano.
- .github/workflows/pages.yml: aggiunta l'esecuzione browser prima del deploy.
- AGENTS.md e ROADMAP.md: introdotta la regola e l'attività di verifica end-to-end.

**Verifiche:** audit statico eseguito ma fallito per un controllo rimasto vincolato al vecchio cache key readerfix2; il test browser non è stato avviato. Il deploy è stato correttamente bloccato.

## Commit corrente — hash da registrare nel successivo aggiornamento

**Data:** 21 dicembre 2026  
**Perché:** allineare il verificatore statico al nuovo cache key readerfix3 e permettere l'esecuzione del test browser end-to-end.

**File e modifiche**
- scripts/verify-reader-view.py: aggiornato il controllo del cache key degli articoli indicizzati da readerfix2 a readerfix3.
- AGENTS.md: precisato che la verifica statica dei cache key deve corrispondere alla versione distribuita.
- ROADMAP.md: aggiunto il controllo esplicito dei cache key alla checklist di ripristino.

**Controlli:** da completare con il workflow GitHub Actions di questo commit.
