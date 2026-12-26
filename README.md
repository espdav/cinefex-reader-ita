# Cinefex Reader Italiano

**➡️ Apri l'app: https://espdav.github.io/cinefex-reader-ita/**

## Cos'è Cinefex Reader Italiano

**Questo progetto è un fork**, cioè una copia modificata e indipendente, di [Cinefex Reader](https://github.com/holmesredding/cinefex-reader), il lettore creato da [Emmett Redding](https://www.emmettredding.com). L'originale è in inglese; questa versione serve soprattutto a leggere la rivista in italiano. Non è un prodotto ufficiale e non è approvata da *Cinefex* né dai titolari dei diritti.

**Cosa cambia rispetto all'originale:**

| | Originale | Questa versione |
| --- | --- | --- |
| **Interfaccia** | Inglese | Italiano e inglese, con un pulsante per cambiare lingua |
| **Articoli e didascalie** | Inglese | Inglese, più la traduzione italiana dei fascicoli già tradotti |
| **Ricerca** | Nei testi inglesi | In inglese su tutta la rivista; in italiano sui testi già tradotti |
| **Stato della traduzione** | Non presente | Un'etichetta indica i fascicoli ancora da tradurre |
| **Testi degli articoli** | Per molti articoli, documenti scaricati da Archive.org | Gli stessi documenti sono conservati nel progetto, con Archive.org come riserva |
| **Immagini già viste** | Gestite solo dal browser | Si possono conservare sul dispositivo, in modo facoltativo ([come funziona](#salvare-le-immagini-sul-dispositivo)) |

La raccolta dei fascicoli, la navigazione, i due modi di lettura, i filmati, la creazione dei PDF e l'uso di una cartella locale vengono dal progetto originale.

**Cos'è *Cinefex*?** È stata una rivista americana dedicata agli effetti speciali del cinema. In 172 numeri, usciti tra il 1980 e il 2021, ha raccontato come sono stati realizzati film come *Alien* e *Star Trek*, con interviste e fotografie dal dietro le quinte.

**Cosa fa l'app?** Permette di sfogliare, cercare e leggere quei numeri dal browser, gratuitamente. Funziona su computer, tablet e telefono; non serve registrarsi né installare nulla.

**In questa pagina:** [Per iniziare](#per-iniziare) · [Cosa si può fare](#cosa-si-può-fare) · [La traduzione](#la-traduzione-italiana) · [Da dove arrivano i contenuti](#da-dove-arrivano-i-contenuti) · [Salvare le immagini](#salvare-le-immagini-sul-dispositivo) · [Diagnostica](#leggere-la-diagnostica) · [Per chi sviluppa](#per-chi-sviluppa)

## Per iniziare

1. Apri il sito. La prima volta è in inglese: premi **IT** in alto per passare all'italiano.
2. Scegli una copertina per aprire un fascicolo.
3. Apri l'**Indice** e scegli un articolo, oppure sfoglia le pagine con le frecce o scorrendo con il dito.

Il pulsante **Informazioni**, indicato da una «i» in un cerchio, contiene le impostazioni e la guida ai comandi.

## Cosa si può fare

- **Fascicoli:** scegliere un numero dalla raccolta delle copertine.
- **Esplora:** trovare film, programmi TV, approfondimenti, aziende e pubblicità.
- **Cerca:** cercare una parola o un nome nella rivista. Con l'app in italiano la ricerca trova solo i testi già tradotti; per cercare in tutti i fascicoli, passare all'inglese.
- **Leggere in due modi:** la *Visualizzazione pagina* mostra l'impaginazione della rivista; la *Modalità lettura* presenta l'articolo come un testo continuo, con immagini e didascalie.
- **Adattare la lettura:** ingrandire le pagine, cambiare la dimensione del testo e usare il tema scuro.
- **Riprendere da dove si era rimasti:** l'app ricorda la posizione e le pagine salvate, ma solo nel browser in uso.
- **Guardare i filmati** inclusi nelle edizioni che li prevedono.
- **Creare un PDF** di un fascicolo o di tutta la raccolta.

## La traduzione italiana

I fascicoli vengono tradotti uno alla volta, quindi **non tutti gli articoli sono già in italiano**. Un'etichetta nell'app segnala i fascicoli con scritto «Non Tradotto» o «Traduzione in corso»; quelli già tradotti non hanno etichetta.

Le traduzioni sono realizzate **con l'aiuto dell'intelligenza artificiale** e possono contenere errori: in caso di dubbio fa fede il testo inglese. La traduzione degli articoli si legge in *Modalità lettura*.

Gli articoli non ancora tradotti restano leggibili in inglese. Con **EN** si può tornare in qualsiasi momento ai testi originali.

## Da dove arrivano i contenuti

I testi e l'app si trovano in questo progetto. Le immagini, i font e i filmati della rivista arrivano invece da [Archive.org](https://archive.org/details/cinefex-index), una biblioteca digitale gratuita, che a volte può essere lenta.

Ci sono due modi per dipendere meno dalla sua velocità:

- **Conservare le immagini nel browser**, come spiegato nella prossima sezione.
- **Usare una cartella del computer:** chi ha già scaricato i file originali può selezionarla in **Informazioni → File locali**. La possibilità dipende dal browser. I file mancanti continuano ad arrivare da Archive.org.

## Salvare le immagini sul dispositivo

L'app può conservare nel browser una copia delle immagini e dei font della rivista. Questa copia si chiama **cache**: quando si riapre una pagina già salvata, l'app usa la copia invece di scaricarla di nuovo da Archive.org.

La cache è facoltativa. **Tutte le opzioni sono spente all'inizio** e, finché restano spente, l'app carica tutto da Archive.org. I filmati non vengono salvati, e serve comunque una connessione per aprire l'app e le sue pagine.

Le opzioni si trovano in **Informazioni → Spazio di archiviazione** e valgono solo per il browser e il dispositivo in uso.

### Le opzioni

| Opzione | Cosa salva |
| --- | --- |
| **Precaricamento copertine** | Copertine e miniature di home, Esplora, Cerca e pannello laterale: 2.195 immagini, circa 470 MB. |
| **Prefetch dei fascicoli visitati** («prefetch» significa scaricare in anticipo) | Tutto il fascicolo che si apre, partendo dalla pagina che si sta leggendo. |
| **Download globale del catalogo** | Tutti i 172 fascicoli, copertine comprese: 55.655 file, circa 7,6 GB. Durante la lettura salva anche il fascicolo aperto. |
| **Limite download** | Lo spazio massimo della cache, da 1 a 8 GB (6 GB all'inizio). Compare con il download globale acceso. |

### Come viene salvata un'immagine

1. L'app mostra l'immagine da Archive.org, che compare un po' alla volta.
2. La cache usa la copia appena scaricata dal browser, quando è possibile, invece di richiederla.
3. Controlla che dimensione e contenuto siano corretti.
4. La salva. Dalla volta successiva l'app usa questa copia.

Un file incompleto o danneggiato non viene mai salvato.

### Cosa viene salvato prima

La cache salva **un file alla volta**, in quest'ordine:

1. le immagini della pagina aperta;
2. le immagini già comparse sullo schermo, per esempio le miniature del pannello laterale;
3. il resto del fascicolo: prima i font, poi le pagine vicine a quella aperta;
4. le altre copertine;
5. il resto del catalogo.

Vengono considerate solo le opzioni accese. Se si cambia pagina, il download meno importante si interrompe e riparte più tardi.

### Casi principali

| Situazione | Cosa succede |
| --- | --- |
| Tutte le opzioni sono spente | La cache non scarica, non usa e non cancella nulla. |
| Si preme **Pausa** | Si ferma solo il download globale. Prefetch e copertine continuano, se accesi. Se non c'è altro acceso, l'app torna a usare soltanto Archive.org fino a **Riprendi**. |
| Lo spazio è finito | Download globale e copertine si fermano senza cancellare nulla. Il fascicolo che si legge continua a salvarsi al posto di file vecchi: prima i fascicoli mai aperti, poi quelli aperti da più tempo, per ultime le copertine. Il fascicolo aperto non viene toccato. |
| Si aumenta il limite | Il download globale riparte dopo aver premuto **Riprendi**. |
| Si riduce il limite | I file in eccesso vengono eliminati subito, se almeno un'opzione è accesa. |
| Si chiude e riapre il sito | I file salvati restano. Un download globale in corso riparte in pausa. |
| Si preme **Cancella cache** | Tutti i file salvati vengono eliminati e le opzioni accese ripartono subito. Per liberare spazio, spegnere prima le opzioni. Un download messo in pausa resta in pausa. |
| Un file è danneggiato o non esiste più | Viene saltato e il download globale continua. Dopo cinque file consecutivi non validi si ferma, perché probabilmente Archive.org non risponde correttamente. |
| La connessione si interrompe | I download riprovano da soli. |
| È collegata una cartella locale | La cartella ha la precedenza e la cache si ferma. I file già salvati non vengono cancellati. |

Il browser può eliminare la cache da solo se il dispositivo ha poco spazio: in quel caso l'app usa di nuovo Archive.org.

## Leggere la diagnostica

La **Diagnostica download** è una tabella, nello stesso pannello, che mostra che cosa sta facendo la cache. Non serve per leggere la rivista: è utile per capire se i download funzionano. Accenderla non cambia nulla.

**Le colonne** indicano a quale categoria appartiene il lavoro. Non sono quattro download contemporanei: la cache salva sempre un file alla volta.

| Colonna | Cosa conta |
| --- | --- |
| **Reader** | Le immagini della pagina aperta. |
| **Prefetch** | Il resto del fascicolo aperto e i font. |
| **Copertine** | Copertine e miniature, comprese quelle salvate perché comparse sullo schermo. Può quindi aumentare anche con il precaricamento spento. |
| **Globale** | I file del catalogo. |

**Le righe** indicano che cosa è successo:

| Riga | Significato |
| --- | --- |
| **Già in cache** | File trovati già salvati. Si ricontano a ogni apertura, quindi il numero può superare quello dei file reali. |
| **Avviati** | Download iniziati, compresi quelli poi interrotti. |
| **Condivisi** | Download già in corso per una categoria e richiesti anche da una più importante. Il file si scarica una volta sola. |
| **Verificati** | File controllati e salvati. |
| **Interrotti** | Download fermati per dare la precedenza ad altro o perché manca spazio. Non sono errori. |
| **Errori** | Tentativi non riusciti, anche se il file è stato salvato in seguito. |
| **MB** | Peso dei file salvati. |

Sopra la tabella ci sono altri due dati: quante immagini della pagina aperta sono già salvate e il **tempo medio per file**, che confronta Archive.org con la cache nella sessione in corso.

### Esempi

- **Reader ha pochi «Verificati» ma alcuni «Condivisi»:** è normale. Quelle immagini erano già in download per un'altra categoria e sono state contate lì.
- **Gli «Interrotti» aumentano mentre si sfoglia:** è normale. Ogni cambio di pagina dà la precedenza alle nuove immagini; il file interrotto riparte da capo.
- **Aumenta soltanto «Già in cache»:** la pagina o il fascicolo è già salvato e non c'è nulla da scaricare.
- **Gli «Errori» aumentano di continuo e i «Verificati» restano fermi:** la connessione o Archive.org ha un problema. Il messaggio nel pannello ne indica il tipo.
- **Tutto è fermo:** controllare se il download è in pausa, se lo spazio è finito, se è collegata una cartella locale o se tutto è già stato salvato.

Per sapere quanti file sono salvati, guardare **Risorse già scaricate** e non la somma delle colonne. I contatori restano dopo la chiusura del sito e tornano a zero con **Cancella cache**.

## Per chi sviluppa

Il resto di questa pagina serve solo a chi vuole eseguire o modificare il codice.

### Com'è fatto

L'app è un sito statico in HTML, CSS e JavaScript, senza server applicativo. Le preferenze e i segnalibri restano nel browser.

Gli articoli in Modalità lettura usano, quando esiste, il documento HTML nativo salvato in `issues/<numero>/assets/`; se manca, il suo URL originale dichiarato in `reading.js`. I fascicoli 11–40 non hanno un documento nativo e usano il testo già ricostruito nel progetto. Le traduzioni sono file separati, che non modificano gli originali.

| Percorso | Contenuto |
| --- | --- |
| `index.html`, `titles.html`, `search.html` | Pagine Fascicoli, Esplora e Cerca. |
| `session.html` | Contenitore che mantiene collegata la cartella locale durante la navigazione. |
| `issues/<numero>/` | Pagine e dati di ogni fascicolo. |
| `assets/js/`, `assets/css/` | Codice e stili dell'app. La cache è in `assets/js/media-cache/`. |
| `assets/data/` | Catalogo e indici di ricerca. |
| `assets/icons/`, `assets/vendor/` | Icone e librerie di terze parti. |
| `content/it/` | Traduzioni e stato di ogni fascicolo (`manifest.json`). |
| `src/i18n/` | Glossario e testi di riferimento per la traduzione. |
| `data/rd13/`, `diagnostics/rd13/` | Elenco dei file della cache; prototipo e strumenti di prova. |
| `scripts/` | Strumenti di costruzione, traduzione e verifica. |
| `docs/` | Rapporti tecnici storici: non descrivono necessariamente lo stato attuale. |
| `.github/workflows/` | Pubblicazione, test e traduzione automatica. |

### Esecuzione in locale

Servono Python 3 e Node.js. Dalla cartella del progetto, generare prima i file che non sono inclusi nel repository e che non vanno aggiunti ai commit. L'indice della ricerca italiana:

```bash
python3 scripts/indexing/build-search-it.py
```

Gli elenchi usati da Precaricamento copertine e Download globale:

```bash
node scripts/rd13/build-sharded-manifests.mjs
```

Avviare poi un server locale:

```bash
python3 -m http.server 8000
```

Aprire http://localhost:8000/. Aprire direttamente `index.html` con un doppio clic non basta, perché alcune funzioni richiedono un server.

### Verifiche

Modalità lettura:

```bash
python3 scripts/verify-reader-view.py
```

```bash
python3 -m unittest discover -s scripts/reader-view -p 'test_*.py'
```

Stato delle traduzioni:

```bash
python3 scripts/sync_translation_status.py --check
```

Cache:

```bash
node --test scripts/rd13/tests/*.test.cjs
```

Per disattivare l'intera cache senza cancellare i file salvati, impostare `ENABLED` a `false` in `assets/js/media-cache/loader.js`.

### Pubblicazione

Ogni push sul branch `main` avvia `.github/workflows/pages.yml`, che esegue le verifiche, genera gli indici e pubblica il sito su GitHub Pages. Il workflow si può avviare anche a mano.

### Altri documenti

- [AGENTS.md](AGENTS.md): regole di lavoro del progetto.
- [ROADMAP.md](ROADMAP.md): attività aperte e future.
- [CHANGELOG.md](CHANGELOG.md): modifiche già fatte.
- [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md): fonti originali degli articoli.
- [scripts/reader-view/README.md](scripts/reader-view/README.md): strumenti della Modalità lettura.

## Crediti

Il lettore originale è di [Emmett Redding](https://www.emmettredding.com) ([repository originale](https://github.com/holmesredding/cinefex-reader)). I file della rivista sono ospitati da [Archive.org](https://archive.org/details/cinefex-index).
