# AGENTS.md — Regole per gli agenti

Aggiornato il 21 dicembre 2026. Questo è l'unico documento di regole del repository `espdav/cinefex-reader-ita`. Si applica a tutto il progetto. Le richieste esplicite dell'utente prevalgono su queste regole.

Le regole hanno codici permanenti **RL-xx**. I codici non si rinumerano, non si riutilizzano e non si assegnano nuovamente dopo la rimozione di una regola.

## Riepilogo

| Sezione | Regole | Contenuto |
|---|---|---|
| Principi generali | RL-01 Lingua · RL-02 Precedenza · RL-03 Repository canonico · RL-04 Autonomia | Lingua, autorità delle istruzioni, perimetro e iniziativa. |
| Fonti e traduzione | RL-05 Fonti native · RL-06 Testo indicizzato · RL-07 Divieti · RL-08 Completezza · RL-09 Didascalie · RL-10 Verifica Reader View | Fonti autorizzate, traduzione integrale e criteri di verifica. |
| Dati e implementazione | RL-11 Manifest · RL-12 Integrità del Reader · RL-13 Verifiche tecniche | Dati di traduzione, renderer, controlli e test. |
| Documentazione | RL-14 Ruolo dei documenti · RL-15 Fonte unica · RL-16 Codici e scrittura · RL-17 Aggiornamento congiunto · RL-18 Revisione documentale | Ruoli, codici RL/RD, coerenza e aggiornamenti. |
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
- **RL-13 · Verifiche tecniche.** Validare JSON, riferimenti del manifest, mapping delle pagine, dipendenze e sintassi degli script modificati. Per le modifiche al Reader View eseguire `python scripts/verify-reader-view.py` e i test Python pertinenti; per le modifiche alla ricerca verificare risultati italiani e layout. Usare gli script esistenti, estendendoli quando necessario, senza duplicare strumenti.

## Documentazione

- **RL-14 · Ruolo dei documenti.** Ogni documento ha una sola responsabilità:
  - `AGENTS.md`: regole permanenti, procedure operative e indice dei documenti.
  - `ROADMAP.md`: stato corrente, attività in corso e future, priorità, dipendenze e blocchi.
  - `CHANGELOG.md`: cronologia delle attività completate e delle modifiche realmente effettuate.
  - `content/it/manifest.json`: stato tecnico delle traduzioni e copertura delle pagine.
  - `READINGVIEW_SOURCES.md`: catalogo delle fonti native, URL esatti, file attesi e impronte di integrità.
  - `README.md`: presentazione, architettura e uso generale del progetto.
  Gli altri documenti devono rimandare alla fonte autorevole senza copiarne i contenuti.
- **RL-15 · Fonte unica.** Ogni informazione ha un solo documento di riferimento. Prima di aggiungerla, cercare se esiste già e aggiornare la fonte corretta. Non duplicare stato, cronologia, URL, checksum o descrizioni operative tra documenti.
- **RL-16 · Codici e scrittura.** Ogni regola in AGENTS usa un codice permanente RL-xx; ogni attività della ROADMAP usa un codice permanente RD-xx. I codici non si rinumerano, non si riutilizzano e non si assegnano di nuovo dopo la rimozione. Nuovi codici usano il numero successivo al massimo già assegnato. Gli stati ammessi per la ROADMAP sono DA FARE, IN CORSO, IN ATTESA, FATTO, RIMANDATO e ABBANDONATO; le priorità sono MASSIMA, ALTA, MEDIA, BASSA e MINIMA. IN CORSO si usa solo quando il lavoro è effettivamente iniziato. La ROADMAP organizza il lavoro in ADESSO, PROSSIMO e PIÙ AVANTI; per ogni attività indica stato, priorità, dipendenze e momento o condizione prevista per l'esecuzione, oltre a criteri verificabili di completamento. Titoli brevi, una sola informazione per riga, frasi chiare e date nel formato «21 dicembre 2026». I codici si citano al posto di copiare le regole o le attività.
- **RL-17 · Aggiornamento congiunto.** Ogni commit, anche se riguarda solo codice, traduzioni o configurazione, deve aggiornare **nello stesso commit** `AGENTS.md`, `CHANGELOG.md` e `ROADMAP.md`. Aggiornare sempre la data in testa ad AGENTS; modificarne le regole o i rimandi solo quando necessario, senza aggiungere cronologia o stato. Il changelog registra ciò che è stato effettivamente completato; la roadmap riflette il nuovo stato e i passi ancora aperti.
- **RL-18 · Revisione documentale.** Prima di ogni commit rileggere integralmente i tre documenti e controllare duplicazioni, contraddizioni, link, codici, stato superato e coerenza con manifest e repository. Consolidare le ripetizioni non controverse. Non cancellare storia utile dal changelog. Se una modifica altera una regola o risolve un conflitto sostanziale non ancora deciso, fermarsi e chiedere all'utente.

## Modifiche e consegna

- **RL-19 · Modifiche sicure.** Prima di modificare un file, recuperare la versione aggiornata da `main` e controllare eventuali cambiamenti concorrenti. Non sovrascrivere modifiche altrui; riconciliare il contenuto. Non alterare le fonti HTML native o le immagini originali.
- **RL-20 · Commit e report.** Raggruppare modifiche coerenti in commit atomici su `main`, senza force push. Prima del commit verificare i documenti e i test pertinenti. Nel resoconto indicare file cambiati, attività completate, controlli effettivamente eseguiti, blocchi residui e hash del commit. Non dichiarare verifiche o risultati non effettuati.

## Documenti di riferimento

- [ROADMAP.md](ROADMAP.md) — stato e lavoro da svolgere.
- [CHANGELOG.md](CHANGELOG.md) — attività completate e cronologia.
- [content/it/manifest.json](content/it/manifest.json) — copertura tecnica delle traduzioni.
- [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md) — fonti native e impronte di integrità.
- [README.md](README.md) — documentazione generale del progetto.
