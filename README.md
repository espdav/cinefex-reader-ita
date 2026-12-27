# Cinefex Reader Italiano

Questo progetto è un **fork**, cioè una copia modificata e indipendente, di [Cinefex Reader](https://github.com/holmesredding/cinefex-reader) di [Emmett Redding](https://www.emmettredding.com): un sito gratuito per leggere *Cinefex*, la rivista americana sugli effetti speciali del cinema uscita in 172 numeri dal 1980 al 2021.

Rispetto all'originale aggiunge l'interfaccia in italiano, la traduzione degli articoli, la ricerca nei testi tradotti e la possibilità di conservare le immagini sul dispositivo.

**➡️ [Apri l'app](https://espdav.github.io/cinefex-reader-ita/)**: funziona nel browser di computer, tablet e telefono, senza registrazione.

Non è un prodotto ufficiale e non è approvato da *Cinefex* né dai titolari dei diritti.

## Come si usa

1. Premi **IT** in alto per passare all'italiano.
2. Scegli un fascicolo dalla copertina, oppure trova un argomento con **Esplora** o **Cerca**.
3. Sfoglia le pagine originali o passa alla **Modalità lettura**, che mostra l'articolo come testo continuo.

Il pulsante **Informazioni** (la «i» in un cerchio) contiene la guida ai comandi, le impostazioni e la creazione dei PDF.

## Traduzione

I fascicoli vengono tradotti uno alla volta: quelli non ancora pronti hanno un'etichetta e si leggono in inglese. Le traduzioni compaiono in Modalità lettura. Sono fatte con l'aiuto dell'intelligenza artificiale e possono contenere errori.

Con l'app in italiano, **Cerca** trova solo i testi già tradotti. Per cercare in tutta la rivista, passa all'inglese.

## Stato del progetto

Al 27 dicembre 2026 sono tradotti i fascicoli 1–6 e la traduzione continua, un fascicolo alla volta. La cache delle immagini è disponibile in tutto il sito; l'archivio privato e la modalità offline sono ancora in prova.

La situazione aggiornata è nella [ROADMAP](ROADMAP.md), la cronologia nel [CHANGELOG](CHANGELOG.md).

## Immagini più veloci: la cache

Le immagini arrivano da [Archive.org](https://archive.org/details/cinefex-index), che a volte è lento. La cache ne salva una copia nel browser, così la volta successiva si aprono più in fretta. I filmati non vengono salvati e la connessione resta necessaria.

Si attiva in **Informazioni → Spazio di archiviazione**. All'inizio è tutto spento.

| Opzione | Cosa salva |
| --- | --- |
| **Precaricamento copertine** | Tutte le copertine e le miniature (circa 470 MB). |
| **Precaricamento dei fascicoli visitati** | Il fascicolo che apri, per intero. |
| **Download globale del catalogo** | Tutti i fascicoli (circa 7,6 GB), entro il limite scelto da 1 a 8 GB. |

La cache salva un file alla volta: prima la pagina che stai leggendo, poi le immagini già comparse sullo schermo, le pagine successive del fascicolo, quelle precedenti, le copertine e infine il catalogo, a partire dai fascicoli successivi a quello aperto. Ogni file viene controllato prima di essere salvato.

**Cosa succede se…**

- **Premi Pausa:** si ferma solo il download globale.
- **Lo spazio finisce:** download globale e copertine si fermano. Il fascicolo che leggi continua a salvarsi al posto di quelli che non apri da più tempo.
- **Chiudi il sito:** i file restano. Il download globale riparte quando premi **Riprendi**.
- **Premi Cancella cache:** si elimina tutto e le opzioni accese ricominciano subito. Per liberare spazio, spegnile prima.
- **Un file è danneggiato:** viene saltato. Dopo cinque di fila il download globale si ferma.
- **Colleghi una cartella con i file della rivista** (**File locali**): l'app usa quella e la cache si ferma.

### Leggere la diagnostica

**Diagnostica download** mostra una tabella con il lavoro della cache. Le colonne dicono per cosa è stato scaricato un file: **Reader** è la pagina aperta, **Prefetch** il resto del fascicolo, **Copertine** le copertine e le miniature, **Globale** il catalogo.

| Riga | Significato |
| --- | --- |
| **Già in cache** | File che erano già salvati. Si ricontano a ogni apertura. |
| **Avviati** | Download iniziati. |
| **Condivisi** | File richiesti da due colonne ma scaricati una volta sola; sono contati come verificati nella colonna che ha iniziato. |
| **Verificati** | File controllati e salvati. |
| **Interrotti** | Download fermati per dare la precedenza ad altro o per mancanza di spazio. Non sono errori. |
| **Errori** | Tentativi falliti, anche se poi riusciti. |
| **MB** | Peso dei file salvati. |

- **Aumentano gli Interrotti mentre sfogli:** è normale, la nuova pagina passa davanti.
- **Aumentano solo gli Errori:** c'è un problema di connessione o di Archive.org.
- **È tutto fermo:** il download è in pausa, lo spazio è finito, è collegata una cartella locale oppure è già tutto salvato.

Il numero reale dei file salvati è in **Risorse già scaricate**.

## Per chi sviluppa

È un sito statico in HTML, CSS e JavaScript. I fascicoli sono in `issues/`, il codice in `assets/`, le traduzioni in `content/it/`, gli strumenti in `scripts/`.

Per eseguirlo in locale servono Python 3 e Node.js. I primi due comandi generano la ricerca italiana e gli elenchi della cache, da non aggiungere ai commit; il terzo avvia il sito su http://localhost:8000/.

```bash
python3 scripts/indexing/build-search-it.py
```

```bash
node scripts/rd13/build-sharded-manifests.mjs
```

```bash
python3 -m http.server 8000
```

Ogni push su `main` esegue i controlli e pubblica il sito tramite `.github/workflows/pages.yml`.

Regole, attività e modifiche: [AGENTS.md](AGENTS.md), [ROADMAP.md](ROADMAP.md), [CHANGELOG.md](CHANGELOG.md).
