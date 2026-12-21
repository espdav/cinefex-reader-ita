# Cinefex Reader — versione italiana

Versione italiana indipendente di Cinefex Reader, basata sul progetto originale di [Emmett Redding](https://www.emmettredding.com).

**Lettore online:** https://espdav.github.io/cinefex-reader-ita/

Il progetto mantiene le funzionalità del lettore originale e introduce progressivamente la traduzione italiana dell’interfaccia, degli articoli e delle didascalie.

## Stato della traduzione

La traduzione editoriale è in corso e viene realizzata un fascicolo alla volta, direttamente a partire dai documenti HTML nativi della Vista lettura inclusi nel progetto. Non vengono utilizzati OCR, trascrizioni automatiche da scansioni o fonti esterne per ricostruire il testo.

Per ogni articolo vengono tradotti:
- tutto il testo editoriale, mantenendo la suddivisione in paragrafi;
- tutte le didascalie testuali associate alle immagini;
- titoli e intestazioni pertinenti.

Le immagini originali restano inalterate. Le didascalie tradotte rimangono sotto le rispettive immagini, nella posizione prevista dal documento, e non vengono spostate nel corpo dell’articolo.

### Fascicolo 1

Il fascicolo 1 è in lavorazione. Sono stati affrontati i due articoli:
- **Into the V’ger Maw with Douglas Trumbull** — traduzione in corso; sono ancora necessarie verifiche e integrazioni di alcune pagine.
- **Creating an Alien Ambience** — traduzione in corso; sono state inserite le traduzioni delle pagine testuali e delle didascalie individuate nel sorgente HTML. È in corso la verifica finale della copertura e della corrispondenza pagina per pagina.

Lo stato del fascicolo rimane volutamente **in corso** e non verificato finché non è stata controllata l’intera corrispondenza con il contenuto originale. Le pagine non presenti nei documenti HTML sorgente non vengono inventate né aggiunte.

I dati italiani sono conservati in `content/it/`; i documenti HTML originali utilizzati dalla Vista lettura sono in `issues/1/assets/`.

## Funzionalità

Il lettore consente di consultare il catalogo dei fascicoli, esplorare film, serie, aziende e pubblicità, cercare nel testo indicizzato e leggere le riviste in vista pagina o nella Vista lettura.

Sono inoltre disponibili:
- ricerca e interfaccia in italiano, con risultati organizzati come nella versione originale;
- navigazione tra pagine e articoli;
- segnalibri, stato di lettura e ripresa della lettura;
- modalità scura;
- gallerie fotografiche e contenuti multimediali;
- zoom e adattamento della pagina;
- esportazione dei fascicoli e del catalogo in PDF;
- supporto per l’utilizzo dei file locali, ove disponibili.

La ricerca italiana utilizza l’indice testuale localizzato e i dati di traduzione disponibili. La copertura in italiano viene ampliata con l’avanzare della traduzione dei fascicoli: non va quindi considerata completa finché il lavoro editoriale non sarà terminato.

## Utilizzo

Apri il [Cinefex Reader Italiano](https://espdav.github.io/cinefex-reader-ita/).

Su iPhone o iPad, in Safari, apri il menu Condividi e scegli **Aggiungi alla schermata Home**.

Le preferenze di lettura, i segnalibri e lo stato dei fascicoli vengono salvati nel browser utilizzato.

## Navigazione e ricerca

Le sezioni **Fascicoli**, **Esplora** e **Cerca** permettono di consultare il catalogo e i relativi contenuti. La ricerca supporta parole e frasi e presenta i risultati raggruppati per fascicolo oppure come elenco di pagine.

Nelle sezioni Fascicoli ed Esplora sono disponibili diverse modalità di visualizzazione. Le preferenze di visualizzazione vengono memorizzate dal lettore.

## Lettura

La **Vista pagina** conserva l’impaginazione originale. La **Vista lettura** presenta il testo dell’articolo insieme alle fotografie e alle relative didascalie, consentendo di modificare la dimensione del testo e scorrere il contenuto.

Su computer è possibile cambiare pagina con le frecce della tastiera. Su dispositivi touch si può scorrere o toccare i bordi dello schermo. Sono disponibili controlli di zoom e adattamento della pagina.

## File locali e PDF

Il lettore include strumenti per utilizzare file locali compatibili e per esportare i contenuti in PDF. La disponibilità dei singoli contenuti dipende dai file presenti nella distribuzione o selezionati dall’utente.

Per l’esportazione, apri il menu **Indice** o **Informazioni** e scegli la funzione PDF disponibile. Segui le indicazioni mostrate dal lettore per selezionare la sorgente e salvare il risultato.

## Pubblicazione

Il lettore è un sito statico e non richiede una fase di compilazione per la pubblicazione. Il repository include una configurazione GitHub Actions che pubblica automaticamente il ramo `main` su GitHub Pages.

## Struttura del repository

- `assets/js/` — codice JavaScript del lettore e degli strumenti PDF.
- `assets/css/` — fogli di stile.
- `assets/data/` — catalogo, indici di navigazione e dati di ricerca.
- `assets/icons/` — icone dell’applicazione.
- `assets/vendor/` — librerie di terze parti e relative licenze.
- `issues/` — documenti e risorse dei fascicoli, incluse le sorgenti HTML della Vista lettura.
- `content/it/` — traduzioni italiane e relativo manifest.
- `scripts/` — strumenti di verifica e gestione dei contenuti.
- `docs/` — risultati e documentazione delle verifiche.

## Verifiche e sviluppo

Esegui `python3 scripts/verify-package.py` per controllare i riferimenti ai file del pacchetto.

Gli strumenti relativi all’indicizzazione sono documentati in `scripts/indexing/README.md`; quelli per la Vista lettura in `scripts/reader-view/README.md`.

## Crediti

Il progetto originale Cinefex Reader è di [Emmett Redding](https://www.emmettredding.com). Questa è una localizzazione indipendente, in corso di sviluppo, che mantiene l’impianto del lettore originale e aggiunge progressivamente contenuti e funzionalità in italiano.
