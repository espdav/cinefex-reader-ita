# Cinefex Reader Italiano

Cinefex Reader è un'applicazione web statica per consultare l'archivio digitale della rivista *Cinefex*. Questo repository è il fork italiano del progetto originale e mantiene l'applicazione, i dati editoriali e le risorse necessarie alla consultazione.

**Applicazione online:** https://espdav.github.io/cinefex-reader-ita/

## Panoramica

L'applicazione organizza i contenuti per fascicolo e offre diverse modalità per esplorare e leggere la rivista:

- **Fascicoli:** catalogo delle edizioni disponibili, con copertine e accesso ai relativi contenuti.
- **Esplora:** navigazione dei contenuti indicizzati, come film, persone, aziende e altri elementi editoriali.
- **Cerca:** ricerca testuale nel corpus indicizzato, con risultati consultabili per fascicolo o pagina.
- **Vista pagina:** consultazione delle pagine mantenendo l'impaginazione originale.
- **Vista lettura:** lettura degli articoli in un formato scorrevole, con testo, immagini e didascalie.
- **Preferenze di lettura:** strumenti quali modalità scura, zoom, dimensione del testo, segnalibri e ripresa della lettura.
- **PDF e file locali:** funzioni di esportazione e supporto ai file locali compatibili, quando disponibili.

L'interfaccia supporta la selezione della lingua. La localizzazione italiana si integra con il lettore e con i relativi dati senza sostituire i contenuti originali.

## Come funziona

Il progetto è un sito statico: HTML, CSS, JavaScript e dati vengono serviti direttamente dal repository, senza un backend applicativo obbligatorio.

1. La pagina iniziale carica l'applicazione e le risorse comuni.
2. Il catalogo e gli indici in `assets/data/` alimentano la navigazione, le schede e la ricerca.
3. Ogni fascicolo ha una propria directory in `issues/<numero>/`, con la pagina di ingresso e le risorse editoriali.
4. Il lettore carica le pagine e i contenuti del fascicolo selezionato.
5. Le preferenze e i dati personali di lettura, come segnalibri e posizione, vengono conservati localmente nel browser.
6. I dizionari dell'interfaccia e i contenuti localizzati sono caricati dai rispettivi file dedicati.

La Vista lettura può utilizzare documenti HTML editoriali nativi quando presenti. Le traduzioni localizzate della Vista lettura sono organizzate per fascicolo e pagina, così da mantenere separati testo tradotto, didascalie e risorse originali.

## Struttura del repository

| Percorso | Contenuto |
| --- | --- |
| `index.html` | Punto di ingresso dell'applicazione. |
| `assets/css/` | Stili dell'interfaccia e dei lettori. |
| `assets/js/` | Logica dell'applicazione, navigazione, ricerca, localizzazione e lettura. |
| `assets/data/` | Cataloghi, indici, metadati e dati utilizzati dalle funzioni di esplorazione e ricerca. |
| `assets/icons/` | Icone dell'applicazione. |
| `assets/vendor/` | Dipendenze e librerie di terze parti. |
| `issues/<numero>/` | Contenuti e risorse dei singoli fascicoli. |
| `content/en/` | Dati localizzati in inglese, ove previsti. |
| `content/it/` | Dati e traduzioni italiane, inclusi i file per fascicolo e il manifest. |
| `scripts/` | Script di verifica, preparazione e gestione dei dati. |
| `docs/` | Documentazione tecnica e rapporti di verifica. |
| `.github/workflows/` | Automazioni GitHub Actions, inclusa la pubblicazione del sito. |

## Esecuzione in locale

È possibile eseguire il sito con un semplice server HTTP statico dalla directory principale del repository. Per esempio, con Python:

```bash
python3 -m http.server 8000
```

Aprire quindi http://localhost:8000/ nel browser.

È preferibile utilizzare un server HTTP locale anziché aprire direttamente `index.html` tramite `file://`, perché alcune risorse e richieste del lettore richiedono un'origine HTTP.

## Verifiche

Per controllare i riferimenti e l'integrità del pacchetto:

```bash
python3 scripts/verify-package.py
```

Per le verifiche specifiche della Vista lettura, consultare la documentazione presente in `scripts/reader-view/`. Gli script e le relative istruzioni sono descritti nei README delle rispettive directory.

## Pubblicazione

Il repository utilizza GitHub Actions per pubblicare il contenuto statico su GitHub Pages. I push sul branch `main` avviano il workflow definito in `.github/workflows/pages.yml`; è disponibile anche l'avvio manuale del workflow.

## Crediti

Cinefex Reader è basato sul progetto originale di [Emmett Redding](https://www.emmettredding.com). Questo repository ne costituisce un fork con localizzazione e adattamenti indipendenti.
