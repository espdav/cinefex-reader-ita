# AGENTS.md — Regole per gli agenti

Aggiornato il 21 dicembre 2026. Questo è l'unico documento di regole del repository `espdav/cinefex-reader-ita`. Si applica a tutto il progetto. Le richieste esplicite dell'utente prevalgono su queste regole.

Le regole hanno codici permanenti **RL-xx**. I codici non si rinumerano, non si riutilizzano e non si assegnano nuovamente dopo la rimozione di una regola.

## Riepilogo

| Sezione | Regole | Contenuto |
|---|---|---|
| Principi generali | RL-01 Lingua · RL-02 Precedenza · RL-03 Repository canonico · RL-04 Autonomia | Lingua, autorità delle istruzioni, perimetro e iniziativa. |
| Fonti e traduzione | RL-05 Fonti native · RL-06 Testo indicizzato · RL-07 Divieti · RL-08 Completezza · RL-09 Didascalie · RL-10 Verifica Reader View | Fonti autorizzate, traduzione integrale e criteri di verifica. |
| Dati e implementazione | RL-11 Manifest · RL-12 Integrità del Reader · RL-13 Verifiche tecniche · RL-22 Test browser end-to-end · RL-23 Integrità del CHANGELOG · RL-24 Registro automatico degli esiti GitHub Actions | Dati di traduzione, renderer, controlli, test e completezza della cronologia. |
| Documentazione | RL-14 Ruolo dei documenti · RL-15 Fonte unica · RL-16 Codici e scrittura · RL-17 Aggiornamento congiunto · RL-18 Revisione documentale · RL-21 Documenti Markdown | Responsabilità, struttura, coerenza e aggiornamenti di tutti i documenti. |
| Modifiche e consegna | RL-19 Modifiche sicure · RL-20 Commit e report | Aggiornamenti Git, commit atomici e comunicazione degli esiti. |

## Principi generali

- **RL-01 · Lingua.** Comunicare con l'utente in italiano. Mantenere i nomi tecnici, i titoli originali e gli identificatori quando servono a riconoscere le fonti.
- **RL-02 · Precedenza.** Le richieste esplicite dell'utente prevalgono su questo file. In caso di conflitto tra regole operative, non scegliere in silenzio: spiegare il conflitto, proporre una risoluzione e attendere l'utente.
- **RL-03 · Repository canonico.** Il repository di lavoro è esclusivamente `espdav/cinefex-reader-ita`, branch `main`. Non usare repository upstream, fork di terzi o altre copie come fonti editoriali o destinazioni delle modifiche.
- **RL-04 · Autonomia.** Quando il passo successivo è definito da queste regole o dalla ROADMAP e non richiede una decisione dell'utente, eseguirlo senza chiedere un nuovo via libera. Fermarsi solo davanti a un blocco reale, a una decisione riservata all'utente o a un conflitto non risolto.

## Fonti e traduzione

- **RL-05 · Fonti native.** Per ogni articolo che dichiara una fonte nativa in `issues/<n>/reading.js`, usare esclusivamente l'URL esatto del campo `source`. Se il file manca in `issues/<n>/assets/`, è autorizzato recuperarlo da quell'URL preciso; non sostituirlo con mirror, URL ricostruiti o altre fonti. Salvarlo come `issues/<n>/assets/<id>.ReadingView.html` e verificare byte length e CRC32 contro `sourceBytes` e `sourceCrc`. Un file non conforme non è una fonte valida e blocca la traduzione dell'articolo. Se il recupero autonomo fallisce, fornire all'utente URL, nome file e percorso esatti per l'upload. Registrare link e impronte nel solo `READINGVIEW_SOURCES.md`.
- **RL-06 · Testo indicizzato.** Per gli issue 11–40, che non dichiarano fonti native ReadingView, usare il testo già ricostruito nel fork: `assets/data/search/text/<n>.js`, `issues/<n>/reading.js` e, quando necessario, `scripts/reader-view/data/<n>.json`. Riutilizzare mapping, patch, confini dei paragrafi e associazioni figure/didascalie esistenti. Questa eccezione vale solo per gli issue 11–40.
- **RL-07 · Divieti.** Non eseguire nuovo OCR, non trascrivere scansioni o immagini e non usare repository di terzi, fork di terzi, Wayback o fonti non dichiarate. Per gli issue 11–40 non cercare fonti native inesistenti e non sostituire il testo già ricostruito con una nuova estrazione. Non inventare contenuti mancanti; segnalare testo lacunoso o illeggibile.
- **RL-08 · Completezza.** Tradurre integralmente ogni testo editoriale: titoli, sottotitoli, byline, paragrafi, citazioni, elenchi, biografie, crediti e ogni altro testo leggibile appartenente all'articolo. Tradurre tutte le didascalie testuali. Procedere un fascicolo alla volta e non dichiararlo completo finché ogni articolo, pagina, blocco e didascalia non è stato confrontato con la fonte autorizzata.
- **RL-09 · Didascalie.** Le didascalie restano associate alle rispettive immagini nella posizione e nell'ordine originali. Nei record JSON usare il campo `captions`, non il testo editoriale. Non spostare didascalie tra figure o pagine. Le immagini originali, i loro URL, dimensioni e gruppi restano inalterati.
- **RL-10 · Verifica Reader View.** Durante la traduzione eseguire controlli statici e programmatici su dati, mapping e renderer. La verifica umana/browser si esegue una sola volta, dopo aver completato l'intero fascicolo, campionando tutte le tipologie di contenuto presenti. Controllare italiano, ordine, assenza di testo inglese duplicato, didascalie, figure e modalità inglese. Non introdurre controlli umani pagina per pagina. Un fascicolo non verificabile nel browser resta non verificato.

## Dati e implementazione

- **RL-11 · Manifest.** `content/it/manifest.json` è la fonte tecnica autorevole per stato dei fascicoli, pagine tradotte e verifica. Aggiornarlo insieme ai record JSON effettivamente presenti. Gli identificatori sono stringhe, ordinati numericamente e senza duplicati. Non dichiarare `completed` o `verified: true` prima del superamento di tutti i controlli previsti.
- **RL-12 · Integrità del Reader.** Il renderer deve sostituire una sola volta i blocchi inglesi corrispondenti, mantenere ordine e confini dei paragrafi, usare heading/byline tradotti quando presenti e collocare ogni didascalia nella figura originale. Preservare immagini, asset, layout e comportamento della modalità inglese.
- **RL-13 · Verifiche tecniche.** Validare JSON, riferimenti del manifest, mapping delle pagine, dipendenze e sintassi degli script modificati. Per le modifiche al Reader View eseguire `python scripts/verify-reader-view.py` e i test Python pertinenti; per le modifiche alla ricerca verificare risultati italiani e layout. I controlli statici non attestano il caricamento effettivo nel browser; il controllo dei cache key deve corrispondere alla versione distribuita in tutti i fascicoli indicizzati. Usare gli script esistenti, estendendoli quando necessario, senza duplicare strumenti.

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
  - **CHANGELOG.md:** registro in ordine cronologico inverso, con una voce per ogni commit. Ogni voce contiene data, hash completo del commit, titolo/riassunto, motivo, file interessati con modifiche specifiche e controlli realmente eseguiti. Spiega sia che cosa è cambiato sia perché. Non usa voci generiche per accorpare commit distinti e non riporta attività ancora aperte come completate.
  - **Date e stile:** usare date in italiano, ad esempio «21 dicembre 2026»; titoli brevi, frasi dirette, terminologia coerente e una sola informazione per punto. Evitare ripetizioni, formule vaghe e informazioni non verificabili.
- **RL-17 · Aggiornamento congiunto.** Ogni commit di prodotto, traduzione o configurazione aggiorna nello stesso commit AGENTS.md, ROADMAP.md e CHANGELOG.md. Eccezione: i commit automatici con prefisso `ci-audit:` aggiornano soltanto CHANGELOG.md e ci-logs/, perché registrano risultati GitHub Actions successivi al commit di prodotto e non cambiano regole, roadmap o applicazione. In AGENTS si aggiorna la data e si modificano regole o rimandi solo se necessario; la ROADMAP cambia solo per riflettere gli effetti del commit; il CHANGELOG descrive il commit corrente. Un hash Git non può essere scritto nel contenuto dello stesso commit che lo genera, perché dipende proprio da quel contenuto: la voce viene quindi inserita con indicazione esplicita «hash da registrare nel commit successivo» e completata con l'hash integrale nel successivo aggiornamento documentale. Non inventare né abbreviare hash.
- **RL-18 · Revisione documentale.** Prima di ogni commit controllare i tre documenti principali, il manifest e ogni documento Markdown interessato. Verificare che gli stati siano coerenti con repository e manifest, che i link funzionino e che non esistano duplicazioni o contraddizioni. Non cancellare storia utile. Se una regola è ambigua o in conflitto con una decisione non ancora risolta, fermarsi e chiedere all'utente.
- **RL-21 · Coerenza di tutti i Markdown.** Prima di modificare o aggiungere un file .md, identificarne lo scopo e la fonte autorevole dei contenuti. Tutti i Markdown del repository, inclusi README locali, devono essere coerenti con AGENTS.md e tra loro. Le guide locali descrivono soltanto dettagli tecnici specifici e rimandano ad AGENTS per le regole di progetto; non copiano roadmap, cronologia, stato delle traduzioni o procedure generali. Se una guida tecnica descrive una capacità storica non autorizzata per il lavoro corrente, deve dichiararlo chiaramente. Durante la revisione, controllare l'intero inventario dei Markdown tracciati, non soltanto i tre documenti principali.

- **RL-22 · Test browser end-to-end.** Prima di ogni pubblicazione eseguire il test Playwright `scripts/test-reader-browser.py` su tutti gli articoli configurati e in entrambe le lingue, selezionando la Reading View. Un articolo è superato solo se termina il caricamento, viene prodotto il contenitore finale del rendering e non compare un errore. Qualsiasi fallimento blocca la pubblicazione. Il test non certifica disponibilità permanente di servizi esterni o il caricamento di ogni singola immagine; i suoi esiti e i limiti vanno riportati senza estenderne la portata.
- **RL-23 · Integrità del CHANGELOG.** `scripts/verify-changelog.py` controlla che ogni hash registrato sia completo, corrisponda a un commit reale del repository e non compaia in più voci. Segnala i commit ancora in attesa del rapporto post-CI senza bloccare il deploy, perché il rapporto viene scritto solo dopo la conclusione del workflow. Il checkout CI usa `fetch-depth: 0`; il commit-base storico è dichiarato nello script e può essere cambiato solo con una migrazione documentale verificata.
- **RL-24 · Registro automatico degli esiti GitHub Actions.** Il workflow `.github/workflows/ci-audit.yml` registra ogni workflow concluso sul branch `main`, sia positivo sia negativo o annullato, escludendo soltanto il proprio run tecnico per evitare ricorsione. Per ogni run crea un rapporto `ci-logs/<run-id>-attempt-<n>.md` con commit completo, messaggio, file modificati, esito, job, singoli step, tempi, diagnostica degli errori e link ai log integrali GitHub; aggiunge il riepilogo alla voce del commit in `CHANGELOG.md`. Una riconciliazione oraria e l'avvio manuale possono recuperare eventi persi e run storici; i tentativi ripetuti sono registrati separatamente. I commit automatici `ci-audit:` sono esclusi dal workflow di prodotto perché contengono soltanto i rapporti post-run.

## Modifiche e consegna

- **RL-19 · Modifiche sicure.** Prima di modificare un file, recuperare la versione aggiornata da `main` e controllare eventuali cambiamenti concorrenti. Non sovrascrivere modifiche altrui; riconciliare il contenuto. Non alterare le fonti HTML native o le immagini originali.
- **RL-20 · Commit e report.** Raggruppare modifiche coerenti in commit atomici su `main`, senza force push. Prima del commit verificare i documenti e i test pertinenti. Nel resoconto indicare file cambiati, attività completate, controlli effettivamente eseguiti, blocchi residui e hash del commit. Non dichiarare verifiche o risultati non effettuati.

## Documenti di riferimento

- [ROADMAP.md](ROADMAP.md) — stato e lavoro da svolgere.
- [CHANGELOG.md](CHANGELOG.md) — attività completate e cronologia.
- [content/it/manifest.json](content/it/manifest.json) — copertura tecnica delle traduzioni.
- [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md) — fonti native e impronte di integrità.
- [README.md](README.md) — documentazione generale del progetto.
