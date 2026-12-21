# Cinefex Reader — versione italiana

Questa versione rende più semplice consultare l’archivio Cinefex: comprende tutti i 172 fascicoli, un indice di film, serie TV e approfondimenti con collegamenti diretti agli articoli.

Sono disponibili gallerie e filmati. È possibile salvare le pagine, segnare i fascicoli come letti e riprendere la lettura dal punto in cui era stata interrotta. È disponibile anche la modalità scura, che scurisce le pagine di testo lasciando inalterate le fotografie. Alcune pagine possono mantenere sezioni bianche.

I file delle riviste provengono da [Internet Archive](https://archive.org/details/cinefex-index). Se possiedi una copia locale, puoi usare anche quella.

Il progetto originale è di [Emmett Redding](https://www.emmettredding.com). Questa è una localizzazione indipendente dell’interfaccia: i testi editoriali originali e le immagini delle riviste restano nella lingua e nella forma della fonte.

## Per iniziare

Apri [Cinefex Reader Italiano](https://espdav.github.io/cinefex-reader-ita/). Immagini, video e font vengono caricati da Internet Archive, che a volte può essere lento.

Su iPhone o iPad, apri il menu Condividi in Safari e scegli **Aggiungi alla schermata Home**. Verrà creata un’icona dedicata.

La posizione di lettura, i segnalibri e lo stato di lettura vengono salvati nel browser utilizzato.

## Esplorazione e ricerca

Nelle sezioni Fascicoli ed Esplora puoi scegliere la visualizzazione a **Griglia compatta**, **Griglia ampia** o **Elenco**. La preferenza viene memorizzata. Nella sezione Esplora, quando i titoli sono ordinati alfabeticamente, le lettere permettono di saltare rapidamente da una sezione all’altra.

La sezione **Cerca** interroga il testo indicizzato delle riviste per trovare nomi, aziende e altre parole. Racchiudi una frase tra virgolette per cercare le parole nell’ordine indicato; usa un asterisco finale, per esempio `harryhaus*`, per trovare le parole che iniziano con quel testo. I risultati sono raggruppati per fascicolo e mostrano il numero totale di pagine corrispondenti. Apri un fascicolo per vedere le pagine trovate oppure scegli **Pagine** per visualizzare un elenco unico.

Il campo di ricerca nelle sezioni Fascicoli ed Esplora interroga lo stesso archivio testuale. Premi **Invio** o scegli **Cerca nel catalogo** per aprire i risultati. Usa i filtri per restringere i fascicoli, i film o la categoria selezionata. I filtri per aziende e inserzionisti riconoscono anche sigle come ILM e il nome Industrial Light & Magic. Parte del testo è stata riconosciuta automaticamente dalle immagini: nomi e ortografia possono quindi contenere errori.

Esplora comprende anche le categorie **Aziende** e **Pubblicità**. I collegamenti ai titoli correlati riuniscono film, serie e approfondimenti appartenenti allo stesso franchise o realizzati dallo stesso autore.

## Lettura

Su computer, usa le **frecce sinistra e destra** oppure scorri sopra la pagina per cambiare pagina. **Spazio** avanza, **Maiusc + Spazio** torna indietro.

Su telefoni e tablet, scorri oppure tocca i bordi destro e sinistro dello schermo. Usa il gesto di pizzicamento per ingrandire e trascina per spostarti nell’immagine. Con il mouse puoi fare clic e trascinare dopo aver ingrandito. Il controllo dello zoom offre anche dimensioni predefinite e un cursore. Scegli **Adatta** per tornare alla pagina intera.

La **Vista lettura** permette di modificare la dimensione del testo e scorrere un articolo insieme alle sue fotografie e didascalie. È disponibile in tutto il catalogo. Fai clic su una foto per ingrandirla. Le immagini di confronto restano raggruppate; passando dalla vista Pagina alla Vista lettura, la posizione rimane il più possibile vicina allo stesso passaggio.

La maggior parte degli articoli usa il testo originale delle edizioni per iPad. Alcuni approfondimenti più vecchi usano testo riconosciuto dalle scansioni, controllato e corretto ma ancora soggetto a possibili errori di trascrizione.

Quando disponibile, **Adatta il testo** ingrandisce l’area testuale mantenendo l’impaginazione originale.

Scegli la visualizzazione predefinita da **Informazioni → Visualizzazione predefinita**. Durante la lettura puoi comunque passare dalla vista Pagina alla Vista lettura. Copertine e pubblicità usano sempre la vista Pagina.

Scegli **Nascondi i comandi** nella barra superiore oppure **Indice** per usare tutta la finestra per la pagina. La navigazione, lo scorrimento e lo zoom continuano a funzionare. Premi **Esc**, usa il pulsante Indietro del browser oppure tocca il centro della pagina su uno schermo touch per mostrare di nuovo i comandi.

## Uso dei file locali

Per raccogliere i file delle riviste sul computer:

1. Scarica i file dei fascicoli da [Internet Archive](https://archive.org/details/cinefex-index) e lo [ZIP di correzione per i fascicoli 11–16](https://archive.org/download/cinefex-reader-repairs-011-016/Cinefex%20Reader%20Repairs%20011-016.zip).
2. Inseriscili in un’unica cartella, per esempio:

   ```text
   File Cinefex/
     Fascicoli originali/
       …file ZIP o cartelle estratte…
     Cinefex Reader Repairs 011-016.zip
   ```

3. Nel lettore, apri **Informazioni → Scegli cartella** e seleziona la cartella **File Cinefex**. Attendi il completamento del controllo.

Il lettore cerca anche nelle sottocartelle e riconosce automaticamente i file originali e quelli di correzione. I singoli ZIP dei fascicoli e lo ZIP di correzione possono restare compressi. Se un download è uno ZIP esterno che contiene altri ZIP, estrai prima quello esterno. Sono supportate anche le cartelle già estratte: mantieni insieme tutti i relativi file.

Quando estrai un fascicolo, conserva i file HTML. La Vista lettura può usare i file ReadingView originali dalla cartella selezionata o dagli ZIP dei fascicoli. I file mancanti vengono caricati da Internet Archive.

Per una configurazione completamente locale, [scarica anche il lettore](https://github.com/espdav/cinefex-reader-ita/archive/refs/heads/main.zip), estrailo nella stessa cartella e apri `index.html`. Seleziona quindi **File Cinefex** come descritto sopra. Se sono presenti tutti i fascicoli e i file di correzione, il materiale può essere caricato localmente. Gli elementi mancanti continueranno a essere richiesti a Internet Archive.

L’indice di ricerca è incluso nel download del lettore e funziona anche offline.

Chrome ed Edge possono ricordare la cartella selezionata. Safari la mantiene selezionata mentre navighi tra i fascicoli nella stessa scheda; dopo aver ricaricato o chiuso la scheda dovrai selezionarla di nuovo.

## Salvataggio dei PDF

Apri un fascicolo e scegli **Indice → Crea PDF**. Se hai collegato una cartella locale, questa viene selezionata automaticamente; altrimenti viene usato Archive.org. Puoi cambiare la sorgente prima di creare il PDF. Fai clic su **Crea PDF** e poi su **Salva PDF** quando il file è pronto.

Archive.org può essere molto lento. Lascia aperta la scheda durante il download. I download non riusciti vengono ritentati automaticamente. Se annulli o un download fallisce, scegli **Riprendi PDF** per riutilizzare le immagini già scaricate. Restano disponibili finché rimani nel fascicolo e vengono eliminate quando esci o ricarichi la pagina.

Per salvare il catalogo, apri **Informazioni → Salva come PDF**. Anche questa funzione usa la cartella locale collegata, se disponibile, oppure Archive.org. L’intera raccolta occupa circa **8,9 GB** alla risoluzione originale.

Con Archive.org, scegli **Crea tutti i PDF**. Il lettore scarica e crea un fascicolo alla volta, compresi i file di correzione per i fascicoli 11–16. Il download dell’intero catalogo può richiedere molto tempo. L’avanzamento mostra il fascicolo corrente, le immagini scaricate e i PDF completati.

Con **Cartella locale**, seleziona i file scaricati e fai prima clic su **Controlla i file**. Verranno mostrati i fascicoli completi. Per i fascicoli 11–16 servono anche i file di correzione indicati sopra. Se alcuni fascicoli sono incompleti, puoi creare i PDF disponibili oppure aggiungere i file mancanti e ripetere il controllo.

Chrome ed Edge possono salvare ogni PDF in una nuova cartella **Cinefex PDFs** all’interno della cartella scelta. Safari crea un unico ZIP contenente i PDF. La dimensione stimata dello ZIP viene mostrata prima della creazione. Fai clic su **Salva ZIP**, attendi il completamento del download e poi scegli **Fine** per eliminare i file temporanei.

Lascia aperta la pagina durante l’operazione. **Pausa** interrompe temporaneamente l’esportazione; **Riprendi esportazione** riparte dal punto raggiunto, mantenendo i PDF completati e le immagini già scaricate per il fascicolo corrente. Se un download continua a non riuscire dopo i tentativi automatici, puoi riprendere allo stesso modo. Anche la chiusura del pannello Informazioni mette in pausa l’esportazione. **Termina esportazione** elimina lo ZIP incompleto e le immagini scaricate; i PDF già salvati nella cartella di destinazione restano disponibili. Uscire o ricaricare la pagina termina l’esportazione.

I fascicoli 1–126 riproducono fedelmente le edizioni a stampa e ne conservano l’impaginazione. I fascicoli 127–172 usano le edizioni ampliate per iPad e sono quindi meno fedeli alla versione cartacea. Le immagini delle gallerie sono raggruppate con una didascalia condivisa. Le gallerie più ampie proseguono nella pagina successiva, mentre la didascalia resta nella prima. Le didascalie mantengono la grafica originale. Impaginazione e numero di pagine differiscono dalla stampa; i pulsanti video rimandano al lettore.

Se mancano file locali, l’esportazione locale si interrompe: puoi aggiungere i file o passare ad Archive.org. L’esportazione del catalogo elenca i fascicoli incompleti e li salta. I PDF conservano i colori e la risoluzione delle immagini originali. Il testo degli articoli rimane incorporato nelle immagini delle pagine e non è ricercabile nei PDF.

## Ringraziamenti

Grazie a [Mike Parsons](https://github.com/mikeparsonstv-rgb) per il lavoro OCR e di indicizzazione. Ha aggiunto la ricerca full-text, la consultazione di aziende e inserzionisti, i titoli correlati e le correzioni ai titoli.

Grazie a [Geoff Pedder](https://github.com/geoffpedder) per la correzione che evita il lampeggiamento bianco delle pagine durante la navigazione.

## Pubblicazione

Il lettore è un sito statico: non richiede una fase di compilazione. È sufficiente pubblicare il contenuto della cartella mantenendo intatta la struttura delle directory.

Questo repository include una configurazione GitHub Actions per pubblicare automaticamente il ramo `main` su GitHub Pages.

## Contenuto del repository

Il lettore, il catalogo, l’indice di ricerca e i layout HTML/CSS originali delle riviste sono conservati qui. I file di ricerca includono il testo riconosciuto delle pagine, usato per trovare frasi e mostrare estratti. Immagini, video e font delle riviste vengono caricati da Internet Archive o dalla cartella selezionata.

- `assets/js/` contiene il codice del lettore e gli strumenti PDF.
- `assets/css/` contiene gli stili.
- `assets/data/` contiene catalogo, indici di navigazione e testo indicizzato.
- `assets/icons/` contiene le icone dell’app in tre dimensioni.
- `assets/app.webmanifest` definisce nome e impostazioni di avvio.
- `assets/vendor/` contiene pdf-lib e la relativa licenza.
- `issues/` contiene layout delle pagine, mappature della Vista lettura e dati per l’esportazione PDF.
- `scripts/` contiene gli strumenti di compilazione e verifica.
- `docs/` contiene i risultati delle verifiche.

I quattro file HTML nella cartella principale aprono le sezioni Fascicoli, Esplora, Cerca e la sessione del lettore.

Esegui `python3 scripts/verify-package.py` per controllare i riferimenti ai file mancanti e la presenza di file multimediali inattesi. I risultati dei controlli del browser sono registrati in `docs/VERIFICATION.json`.

Gli strumenti di indicizzazione sono documentati in `scripts/indexing/README.md`. Gli strumenti per creare e correggere la Vista lettura sono in `scripts/reader-view/README.md`. Copertura e controlli delle fonti sono registrati in `docs/READER-VIEW.json`.

## Sviluppo dell’esportazione PDF

`scripts/build-pdf-layouts.py` ricostruisce i layout di esportazione per i fascicoli 1–126. Esegui `python3 scripts/build-pdf-layouts.py --check` per verificare che corrispondano ancora alle pagine del lettore. I fascicoli successivi hanno layout misurati nei rispettivi file `pdf-pages.js`, compresi tutti gli stati delle gallerie. `scripts/build-gallery-layouts.py` genera le composizioni raggruppate a partire dai livelli immagine estratti, usando Pillow e NumPy, e riposiziona le didascalie originali. `scripts/verify-pdf-galleries.py` controlla copertura delle didascalie, posizionamento delle immagini e mappatura delle pagine. Entrambi gli script accettano percorsi tramite opzioni da riga di comando. `assets/data/pdf-catalog.js` contiene il numero di pagine e le stime delle dimensioni della raccolta. L’esportazione PDF usa pdf-lib 1.17.1 inclusa nel progetto; la licenza MIT si trova in `assets/vendor/pdf-lib-LICENSE.md`.
