# AGENTS.md — Regole per gli agenti

Aggiornato il 21 dicembre 2026. Questo è l'unico documento di regole del repository `espdav/cinefex-reader-ita`. Si applica a tutto il progetto. Le richieste esplicite dell'utente prevalgono su queste regole.

Le regole hanno codici permanenti **RL-xx**. I codici non si rinumerano, non si riutilizzano e non si assegnano nuovamente dopo la rimozione di una regola.

## Riepilogo

| Sezione | Regole | Contenuto |
|---|---|---|
| Principi generali | RL-01 Lingua · RL-02 Precedenza · RL-03 Repository canonico · RL-04 Autonomia | Lingua, autorità delle istruzioni, perimetro e iniziativa. |
| Fonti e traduzione | RL-05 Fonti native · RL-06 Testo indicizzato · RL-07 Divieti · RL-08 Completezza · RL-09 Didascalie · RL-10 Verifica Reader View | Fonti autorizzate, traduzione integrale e criteri di verifica. |
| Dati e implementazione | RL-11 Manifest · RL-12 Integrità del Reader · RL-13 Verifiche tecniche · RL-22 Ritirata · RL-23 Ritirata · RL-24 Ritirata · RL-25 Registro operativo · RL-26 Sincronizzazione ROADMAP/CHANGELOG | Dati di traduzione, renderer, controlli e sincronizzazione documentale. |
| Documentazione | RL-14 Ruolo dei documenti · RL-15 Fonte unica · RL-16 Codici e scrittura · RL-17 Aggiornamento congiunto · RL-18 Revisione documentale · RL-21 Documenti Markdown | Responsabilità, struttura, coerenza e aggiornamenti di tutti i documenti. |
| Modifiche e consegna | RL-19 Modifiche sicure · RL-20 Commit e report | Aggiornamenti Git, commit atomici e comunicazione degli esiti. |

## Principi generali

- **RL-01 · Lingua.** Comunicare con l'utente in italiano. Mantenere i nomi tecnici, i titoli originali e gli identificatori quando servono a riconoscere le fonti.
- **RL-02 · Precedenza.** Le richieste esplicite dell'utente prevalgono su questo file. In caso di conflitto tra regole operative, non scegliere in silenzio: spiegare il conflitto, proporre una risoluzione e attendere l'utente.
- **RL-03 · Repository canonico.** Il repository di lavoro è esclusivamente `espdav/cinefex-reader-ita`, branch `main`. Non usare repository upstream, fork di terzi o altre copie come fonti editoriali o destinazioni delle modifiche.
- **RL-04 · Autonomia.** Quando il passo successivo è definito da queste regole o dalla ROADMAP e non richiede una decisione dell'utente, eseguirlo senza chiedere un nuovo via libera. Fermarsi solo davanti a un blocco reale, a una decisione riservata all'utente o a un conflitto non risolto.

## Fonti e traduzione

- **RL-05 · Fonti native.** Ogni articolo nativo nel Reader View deve risolvere prima il file HTML locale `issues/<n>/assets/<basename-di-source>`; il campo `source` in `issues/<n>/reading.js` conserva l'URL originale esatto e costituisce esclusivamente il fallback se il file locale manca o non è raggiungibile. Non sostituire la fonte primaria locale con un collegamento esterno, non ricostruire né correggere automaticamente l'URL di fallback. I file nativi vengono caricati manualmente nel fork; nessuna pipeline o script li scarica automaticamente. Verificare byte length e CRC32 contro `sourceBytes` e `sourceCrc` per ogni file aggiunto o sostituito. Link e impronte attesi sono documentati in `READINGVIEW_SOURCES.md`.
- **RL-06 · Testo indicizzato.** Per gli issue 11–40, che non dichiarano fonti native ReadingView, usare il testo già ricostruito nel fork: `assets/data/search/text/<n>.js`, `issues/<n>/reading.js` e, quando necessario, `scripts/reader-view/data/<n>.json`. Riutilizzare mapping, patch, confini dei paragrafi e associazioni figure/didascalie esistenti. Questa eccezione vale solo per gli issue 11–40.
- **RL-07 · Divieti.** Non eseguire nuovo OCR, non trascrivere scansioni o immagini e non usare repository di terzi, fork di terzi, Wayback o fonti non dichiarate. Per gli issue 11–40 non cercare fonti native inesistenti e non sostituire il testo già ricostruito con una nuova estrazione. Non inventare contenuti mancanti; segnalare testo lacunoso o illeggibile.
- **RL-08 · Completezza.** Tradurre integralmente ogni testo editoriale: titoli, sottotitoli, byline, paragrafi, citazioni, elenchi, biografie, crediti e ogni altro testo leggibile appartenente all'articolo. Tradurre tutte le didascalie testuali. Procedere un fascicolo alla volta e non dichiararlo completo finché ogni articolo, pagina, blocco e didascalia non è stato confrontato con la fonte autorizzata.
- **RL-09 · Didascalie.** Le didascalie restano associate alle rispettive immagini nella posizione e nell'ordine originali. Nei record JSON usare il campo `captions`, non il testo editoriale. Non spostare didascalie tra figure o pagine. Le immagini originali, i loro URL, dimensioni e gruppi restano inalterati.
- **RL-10 · Verifica Reader View.** Durante la traduzione eseguire controlli statici e programmatici su dati, mapping e renderer. La verifica umana/browser si esegue una sola volta, dopo aver completato l'intero fascicolo, campionando tutte le tipologie di contenuto presenti. Controllare italiano, ordine, assenza di testo inglese duplicato, didascalie, figure e modalità inglese. Non introdurre controlli umani pagina per pagina. Un fascicolo non verificabile nel browser resta non verificato.

## Dati e implementazione

- **RL-11 · Manifest.** `content/it/manifest.json` è la fonte tecnica autorevole per stato dei fascicoli, pagine tradotte e verifica. Aggiornarlo insieme ai record JSON effettivamente presenti. Gli identificatori sono stringhe, ordinati numericamente e senza duplicati. Non dichiarare `completed` o `verified: true` prima del superamento di tutti i controlli previsti.
- **RL-12 · Integrità del Reader.** Il renderer deve sostituire una sola volta i blocchi inglesi corrispondenti, mantenere ordine e confini dei paragrafi, usare heading/byline tradotti quando presenti e collocare ogni didascalia nella figura originale. Nei Reader View deve inoltre conservare i collegamenti HTTP(S), mailto e gli schemi interni supportati dall'app (ns://Page/, ns://Video/, reader://state/), instradando questi ultimi al lettore invece di appiattirli in testo. Preservare immagini, asset, layout e comportamento della modalità inglese.
- **RL-13 · Verifiche tecniche.** Validare JSON, riferimenti del manifest, mapping delle pagine, dipendenze e sintassi degli script modificati. Per le modifiche al Reader View eseguire `python scripts/verify-reader-view.py` e i test Python pertinenti; per le modifiche alla ricerca verificare risultati italiani e layout. I controlli statici non attestano il caricamento effettivo nel browser. Quando cambia uno script condiviso, aggiornare il query/cache key `reading-view.js?v=...` negli `issues/<n>/index.html` interessati, così il browser non riutilizza una copia precedente; intervenire solo sui fascicoli interessati e non alterare quelli già verificati dall'utente senza necessità. Se lo switch scompare, controllare prima gli errori JavaScript di parsing in Console: un SyntaxError nel file condiviso impedisce l'esecuzione dell'intero modulo e la creazione dei controlli. Dopo la correzione, invalidare la cache degli indici interessati e verificare nel browser con aggiornamento forzato. Non modificare la logica di visibilità o l'integrazione dei controlli senza una causa riproducibile. Non introdurre Playwright o test browser automatizzati nella pipeline.

## Documentazione

- **RL-14 · Ruolo dei documenti.** Ogni informazione ha una sola sede autorevole:
  - AGENTS.md: regole permanenti, procedure obbligatorie e indice della documentazione. Non contiene stato di avanzamento né cronologia.
  - ROADMAP.md: attività aperte e future, priorità, ordine temporale, dipendenze, blocchi e criteri di completamento. Non contiene regole generali né resoconti di attività concluse.
  - CHANGELOG.md: registro storico delle modifiche realmente introdotte, organizzato per commit. Non è un piano di lavoro e non mantiene lo stato corrente.
  - content/it/manifest.json: dati tecnici autorevoli sulla copertura delle traduzioni, pagine presenti e verifica dei fascicoli.
  - READINGVIEW_SOURCES.md: inventario delle fonti native, URL esatti, file attesi e impronte di integrità.
  - README.md: presentazione del progetto, architettura e istruzioni generali d'uso.
  - I README nelle sottocartelle documentano esclusivamente i rispettivi strumenti, formati o dati locali; non ridefiniscono le regole generali del progetto.
  - Documenti di licenza e attribuzione mantengono esclusivamente le informazioni legali e di provenienza.
- **RL-15 · Fonte unica.** Ogni informazione ha una sola sede autorevole. Prima di aggiungerla, cercare se esiste già e aggiornare la sede corretta. Negli altri documenti inserire un rimando, non una copia. Non duplicare stato, cronologia, inventari, URL, checksum, regole o procedure. Un documento tecnico locale può descrivere come funziona uno strumento, ma per limiti e autorizzazioni prevale sempre AGENTS.md.
- **RL-16 · Codici e scrittura.** Ogni regola in AGENTS usa un codice permanente RL-xx; ogni attività della ROADMAP usa un codice permanente RD-xx. I codici non si rinumerano, non si riutilizzano e non si riassegnano dopo la rimozione; i nuovi codici usano il numero successivo al massimo già assegnato.
  - **AGENTS.md:** regole normative, numerate, autonome e non sovrapposte. Ogni regola tratta un solo argomento, specifica un comportamento verificabile e rinvia alle altre regole invece di ricopiarle. Il riepilogo è un indice, non una seconda spiegazione.
  - **ROADMAP.md:** contiene solo attività aperte o future. In testa presenta legenda di priorità e stati e una tabella di riepilogo divisa in ADESSO, PROSSIMO e PIÙ AVANTI. La tabella riporta codice, attività, stato, priorità, quando, fascicolo/ambito e dipendenze. Ogni attività ha una sezione con motivo, stato, priorità, momento o condizione di esecuzione, ambito, dipendenze e checklist «Fatto quando» con esiti verificabili. Le priorità sono MASSIMA, ALTA, MEDIA, BASSA e MINIMA; gli stati sono DA FARE, IN CORSO, IN ATTESA, RIMANDATO e ABBANDONATO. IN CORSO si usa solo dopo l'avvio effettivo. Quando un'attività è conclusa, la si rimuove dalla ROADMAP e la si registra nel CHANGELOG; il suo codice resta ritirato. ADESSO/PROSSIMO/PIÙ AVANTI indicano sequenza, non scadenze inventate.
  - **CHANGELOG.md:** registro tecnico destinato esclusivamente agli agenti che proseguiranno il progetto. Riassume in modo conciso che cosa è stato modificato, perché e quali conseguenze operative ne derivano. Non è un resoconto rivolto all'utente, non duplica la ROADMAP e non richiede una ricostruzione esaustiva della cronologia.
  - **Date e stile:** usare date in italiano, ad esempio «21 dicembre 2026»; titoli brevi, frasi dirette, terminologia coerente e una sola informazione per punto. Evitare ripetizioni, formule vaghe e informazioni non verificabili.
- **RL-17 · Aggiornamento congiunto.** Quando un'operazione modifica il repository, aggiornare i documenti coinvolti nella stessa modifica: AGENTS solo se cambiano regole permanenti, ROADMAP solo se cambia il lavoro aperto, CHANGELOG per spiegare sinteticamente che cosa è stato fatto e perché. Non creare commit documentali aggiuntivi solo per inserire hash o dettagli di cronologia.
- **RL-18 · Revisione documentale.** Prima di una modifica documentale, controllare i documenti direttamente interessati e mantenere coerenti le rispettive responsabilità. Evitare audit generali o riconciliazioni storiche non richiesti; non cancellare informazioni tecniche ancora utili.
- **RL-21 · Coerenza di tutti i Markdown.** Prima di modificare o aggiungere un file .md, identificarne lo scopo e la fonte autorevole dei contenuti. Tutti i Markdown del repository, inclusi README locali, devono essere coerenti con AGENTS.md e tra loro. Le guide locali descrivono soltanto dettagli tecnici specifici e rimandano ad AGENTS per le regole di progetto; non copiano roadmap, cronologia, stato delle traduzioni o procedure generali. Se una guida tecnica descrive una capacità storica non autorizzata per il lavoro corrente, deve dichiararlo chiaramente. Durante la revisione, controllare l'intero inventario dei Markdown tracciati, non soltanto i tre documenti principali.

- **RL-22 · Ritirata.** I test browser Playwright e la relativa integrazione CI sono stati rimossi su richiesta dell'utente. Non reintrodurli.
- **RL-23 · Ritirata.** Il controllo automatico di completezza e riconciliazione del CHANGELOG è stato rimosso perché generava lavoro di manutenzione non utile. Non reintrodurlo.
- **RL-24 · Regola ritirata.** La precedente procedura di generazione automatica di rapporti GitHub Actions è stata rimossa su richiesta dell'utente. Il codice resta ritirato e non deve essere riutilizzato.
- **RL-26 · Sincronizzazione ROADMAP/CHANGELOG.** Ogni modifica sostanziale alla ROADMAP — inclusi avanzamento, stato, priorità, ambito, dipendenze, criteri di completamento, blocchi o rimozione di un'attività — deve avere una registrazione corrispondente nel CHANGELOG, nella stessa operazione e nello stesso commit. La voce del CHANGELOG spiega quale cambiamento è stato fatto alla roadmap, perché e quali conseguenze operative ne derivano; non deve copiare la scheda o la checklist della ROADMAP. Quando il lavoro su un'attività avanza in modo significativo, aggiornare entrambi i documenti anche se l'attività resta aperta. La ROADMAP continua a contenere solo lavoro aperto/futuro e il CHANGELOG conserva la cronologia: non mantenerli artificialmente identici e non aggiungere voci per modifiche puramente editoriali che non cambiano il significato o lo stato del lavoro.
- **RL-25 · Registro operativo per agenti.** CHANGELOG.md serve agli agenti che continueranno il lavoro: registra le decisioni operative rilevanti, le modifiche introdotte e il motivo, con dettagli sufficienti a evitare regressioni o ripetizioni. Ogni nuova voce riporta in modo sintetico data e ora locali del repository, usando il fuso `Europe/Rome` (CET/CEST). Aggiornarlo dopo operazioni effettive su GitHub e quando una nuova decisione dell'utente cambia il modo di lavorare. Non riconciliare l'intera cronologia, non raccogliere tutti i run CI, non inseguire hash mancanti e non creare controlli o commit aggiuntivi per mantenere il log formalmente completo. Non generare log automatici o report grezzi.

## Modifiche e consegna

- **RL-19 · Modifiche sicure.** Prima di modificare un file, recuperare la versione aggiornata da `main` e controllare eventuali cambiamenti concorrenti. Non sovrascrivere modifiche altrui; riconciliare il contenuto. Non alterare le fonti HTML native o le immagini originali.
- **RL-20 · Commit e report.** Raggruppare modifiche coerenti in commit atomici su `main`, senza force push. Prima del commit verificare i documenti e i test pertinenti. Nel resoconto indicare file cambiati, attività completate, controlli effettivamente eseguiti, blocchi residui e hash del commit. Non dichiarare verifiche o risultati non effettuati.

## Documenti di riferimento

- [ROADMAP.md](ROADMAP.md) — stato e lavoro da svolgere.
- [CHANGELOG.md](CHANGELOG.md) — attività completate e cronologia.
- [content/it/manifest.json](content/it/manifest.json) — copertura tecnica delle traduzioni.
- [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md) — fonti native e impronte di integrità.
- [README.md](README.md) — documentazione generale del progetto.
