# Inventario statico Cinefex Reader — copertura completa

**Ambito:** branch `main`, commit analizzato `f39559d7d73f2a59d073c0437577c28401687313`, 22 dicembre 2026. Scansione offline dell'intero checkout. Nessun download di immagini, nessun OCR e nessuna modifica alle fonti editoriali o al comportamento dell'applicazione.

## Metodo e copertura

Lo scanner riutilizzabile `scripts/analyze_image_inventory.py` è stato eseguito su un checkout completo del repository tramite un workflow GitHub Actions temporaneo. Il workflow ha terminato con esito positivo; il JSON gzip prodotto è stato estratto e validato come JSON. Il file grezzo è rimasto nell'artefatto temporaneo e non viene conservato nel repository; il report aggregato qui sotto è il risultato permanente. Il workflow usa-e-getta viene rimosso dopo questa esecuzione, mentre lo scanner resta disponibile per analisi future.

Sono stati attraversati:
- 172 fascicoli, con tutti i 172 `data.js` e i 172 `reading.js`.
- 28.895 record pagina e 28.895 file `issues/<n>/pages/*.html`.
- 172 file indice dei fascicoli e 4 HTML nella root.
- 504 file HTML ReadingView.
- 29.575 file HTML complessivi, classificati in 103 firme strutturali distinte.
- 786 articoli: 505 `native`, 72 `indexed`, 208 `interactive`, 1 `mank`; 714 articoli dichiarano una fonte `source`.
- 7.159 record pagina marcati come galleria.

La scansione ha incluso riferimenti nei metadati, HTML delle pagine e ReadingView, CSS, catalogo, mappe media e stringhe JavaScript. Le firme strutturali contano immagini HTML, sfondi, iframe, elementi posizionati, immagini lazy e preload; non sono una misura di peso o tempo di caricamento.

## Conteggi globali delle immagini

| Misura | Risultato |
|---|---:|
| Occorrenze di riferimenti immagine | 188.739 |
| URL immagine esatti distinti, tutti gli schemi | 74.755 |
| Occorrenze di immagini con URL HTTPS | 169.626 |
| URL HTTPS distinti | 55.656 |
| Gruppi di URL immagine ripetuti, tutti gli schemi | 55.552 |
| Occorrenze oltre la prima per URL ripetuto, tutti gli schemi | 113.984 |
| Gruppi ripetuti di URL HTTPS | 55.538 |
| Occorrenze HTTPS oltre la prima | 113.970 |

Gli URL distinti sono confrontati come stringhe esatte. Il totale di 74.755 comprende anche riferimenti logici e percorsi relativi: non equivale al numero di immagini remote scaricabili. La distribuzione per schema è:

| Schema | Occorrenze | URL distinti | Occorrenze oltre la prima |
|---|---:|---:|---:|
| HTTPS | 169.626 | 55.656 | 113.970 |
| `ns://` | 8.980 | 8.973 | 7 |
| Relativi | 9.382 | 9.375 | 7 |
| `local-media:` | 751 | 751 | 0 |

I riferimenti `ns://` sono collegamenti interni/logici e non richieste HTTP. I riferimenti `local-media:` sono identificatori del percorso di risoluzione locale. I percorsi relativi sono conteggiati separatamente e non vanno sommati agli URL HTTPS come se fossero risorse remote.

## Mappe localAssets e byte dichiarati

| Misura | Risultato |
|---|---:|
| Voci complessive in tutte le mappe `localAssets` | 57.334 |
| URL distinti nelle mappe `localAssets` | 57.154 |
| Voci/URL con estensione immagine | 56.399 |
| Byte dichiarati, tutte le voci `localAssets` | 14.652.918.691 |
| Byte dichiarati, URL immagine distinti | 7.602.882.516 |

Le 56.399 URL immagine nelle mappe hanno tutte un valore byte dichiarato e non presentano conflitti di dimensione tra occorrenze. I valori sono metadati di dimensione dei file, non trasferimenti osservati nel browser. La somma non rappresenta il traffico di una sessione: cache, riuso, selezione delle pagine, richieste effettive e trasferimento cross-origin sono fenomeni distinti.

Le mappe contengono anche risorse non immagine; per questo le 57.334 voci totali non vanno descritte come immagini. La precedente stima preliminare di 57.370 voci è sostituita dal conteggio integrale dello scanner: 57.334.

## Dimensioni dichiarate

Lo scanner ha trovato almeno un campo dimensionale in 54.507 riferimenti immagine. Le occorrenze per tipo di campo sono:

| Campo | Riferimenti |
|---|---:|
| Larghezza e altezza nei metadati ReadingView (`size`) | 19.649 ciascuna |
| Larghezza CSS in pixel | 27.070 |
| Altezza CSS in pixel | 27.070 |
| Attributo HTML `width` | 7.788 |
| Attributo HTML `height` | 7.366 |

Le categorie si sovrappongono: non vanno sommate per ottenere un totale. Le dimensioni CSS descrivono il riquadro di composizione, non necessariamente i pixel del file originale. I metadati `size` di ReadingView sono dimensioni dichiarate nel dato e non una verifica del file scaricato. Non sono state scaricate immagini per misurare le dimensioni intrinseche effettive.

## Classi di riferimenti e duplicati

| Tipo di riferimento | Occorrenze | URL distinti |
|---|---:|---:|
| Immagini HTML (`img`) | 66.863 | 61.106 |
| Mappe `localAssets` (tutte le risorse) | 57.334 | 57.154 |
| Anteprime pagina | 28.895 | 28.890 |
| Immagini ReadingView | 19.649 | 19.600 |
| Link interni a immagini | 8.980 | 8.973 |
| Immagini di sfondo | 6.823 | 3.807 |
| Mappa `BROWSE_SOURCES` | 958 | 958 |
| Mappa `mediaSources` | 751 | 751 |
| Fonti ReadingView | 714 | 714 |
| Riferimenti immagine catalogo | 172 | 172 |

Le categorie descrivono punti di riferimento diversi e possono riferirsi alla stessa risorsa. I duplicati sono riusi della medesima stringa URL tra pagine, metadati e superfici: non sono copie fisiche identiche né dimostrano richieste di rete duplicate. Un esempio è il logo Cinefex dell'issue 127, referenziato 155 volte (una voce nella mappa locale e 154 occorrenze HTML). Le icone video degli issue 128–146 ricorrono anch'esse in molte pagine.

## Catalogo e file immagine presenti nel repository

`BROWSE_SOURCES` contiene 958 URL distinti con 239.524.040 byte dichiarati. È il sottoinsieme delle copertine/anteprime gestito dalla superficie catalogo, non il totale delle immagini usate nel Reader.

Sono stati trovati 3 file immagine fisici nel repository, tutti icone dell'interfaccia:
- `assets/icons/reader-512.png` — 12.822 byte.
- `assets/icons/reader-192.png` — 3.370 byte.
- `assets/icons/reader-180.png` — 3.078 byte.

Le immagini editoriali sono referenziate da fonti remote e/o dalle mappe di risoluzione locale; lo scanner non scarica né copia gli asset.

## Archetipi dei fascicoli

| Fascicoli | Articoli e formato | Elementi distintivi |
|---|---|---|
| 1–10 | ReadingView `native` | Percorso nativo ordinario. |
| 11–40 | ReadingView `indexed` | Testo già ricostruito nel fork; non usare OCR o fonti native inesistenti. |
| 41–54 | ReadingView `native` | Percorso nativo ordinario. |
| 55 | `native` + `indexed` | Fascicolo misto. |
| 56–69 | ReadingView `native` | Percorso nativo ordinario. |
| 70 | `native` + `indexed` | Fascicolo misto. |
| 71–112 | ReadingView `native` | Percorso nativo ordinario. |
| 113 | `native` + `indexed` | Fascicolo misto. |
| 114–126 | ReadingView `native` | Percorso nativo ordinario. |
| 127–171 | ReadingView `interactive` | Gallerie e stati interattivi; 7.159 record galleria nell'intero intervallo 127–172. |
| 172 | 4 `interactive` + 1 `mank` | Formato speciale da verificare separatamente. |

I fascicoli 55, 70 e 113 non vanno classificati usando un solo articolo. L'issue 172 contiene un articolo `mank`, distinto dai 208 articoli `interactive`.

## Firme strutturali HTML

Le 29.575 pagine HTML producono 103 firme distinte. Le firme più frequenti sono:
- 7.786 file con un elemento immagine, nessuno sfondo o iframe e un elemento posizionato.
- 7.493 file con un elemento immagine e nessun elemento posizionato, sfondo o iframe.
- 2.466 file con due immagini e due elementi posizionati.
- 2.218 file con tre immagini e tre elementi posizionati.
- 2.021 file con tre immagini e uno sfondo.
- 1.713 file con un'immagine e uno sfondo.
- 1.502 file con quattro immagini e quattro elementi posizionati.
- 1.317 file con cinque immagini e uno sfondo.

Queste firme descrivono il markup statico, non la visibilità effettiva, la simultaneità delle richieste o la completezza visiva. I dati confermano che alcune pagine hanno più livelli e sfondi: non è sicuro trattare la prima immagine caricata come prova che la composizione sia pronta.

## Percorsi di caricamento individuati nel codice

- `reader.js`: crea/riusa iframe, mantiene la pagina precedente durante il cambio, gestisce cache e precaricamento, segnali di cambio pagina e decodifica immagini.
- `remote-media.js`: risolve immagini e sfondi, coordina richieste e readiness aggregata (`Promise.all(jobs)`), font e completamento del documento prima di inviare `cinefexMediaReady`. L'attesa aggregata resta un'ipotesi da misurare, non una causa dimostrata.
- `local-source.js`: risoluzione locale/ZIP, verifica byte e CRC32, deduplicazione delle richieste in corso, URL Blob e cache LRU.
- `reading-view.js`: caricamento ReadingView e immagini del testo tramite osservazione della visibilità, con percorso dedicato per immagini ingrandite/gallerie.
- `library.js` e `browse-view.js`: anteprime del catalogo e caricamento differito.
- `font-source.js`: gestione dei font speciali, inclusi quelli del fascicolo 172.

La scansione statica riconosce pattern nel codice; non dimostra l'ordine effettivo delle richieste, i byte trasferiti, la priorità di rete, il momento in cui la composizione diventa visibile o la resa su dispositivi reali.

## Casi browser minimi da derivare dall'inventario

Le verifiche del codice confermano che `reading-view.js` usa il medesimo caricamento della fonte locale/remota e la stessa validazione byte/CRC32 per gli articoli; `reader-content.js` instrada però `mank` in un ramo di rendering dedicato, con ricostruzione dei 27 blocchi pagina e inserimento delle gallerie. Perciò l'issue 172 è un caso combinato più efficiente dell'issue 127 separato: copre articoli `interactive`, gallerie e il rendering `mank`.

Per evitare una matrice completa di 172 fascicoli, i casi distinti da coprire sono:
1. Issue 40 (`indexed`): baseline cold/warm già raccolte; usare il collector per una sessione integrata con navigazione rapida, galleria/zoom e ReadingView dove disponibili.
2. Un caso `native` ordinario/multilivello, preferibilmente issue 126.
3. Issue 172 come caso combinato `interactive` + `mank`: `reading-view.js` condivide caricamento fonte e verifica CRC, mentre `reader-content.js` ha un ramo di rendering dedicato per `mank`; lo stesso fascicolo include articoli interactive e gallerie. Questo copre entrambe le strutture senza un test separato sull'issue 127.
4. Un solo controllo mobile rappresentativo, scelto su uno dei casi precedenti.

La selezione è una proposta minima basata sulle differenze strutturali/formato. I test browser non sono stati eseguiti durante questa scansione. Non ripetere le quattro baseline già raccolte; usare il collector in sessioni integrate e ripetere misure cold/warm soltanto se serve a isolare un effetto.

## Limiti e interpretazione

- Nessun download di immagini, nessun OCR e nessuna verifica pixel/intrinseca degli asset.
- Le occorrenze non equivalgono a richieste di rete; gli URL ripetuti possono essere riusati e serviti da cache.
- Le URL distinte sono confronti esatti di stringhe; non normalizzano varianti semantiche, redirect, encoding equivalenti o contenuti binari identici.
- I byte `size`/CRC nelle mappe sono metadati dichiarati; non sono misure di traffico né attestano che il browser scarichi ogni risorsa.
- Le dimensioni CSS e HTML non sono dimensioni intrinseche dei file.
- Le firme HTML non misurano visibilità, layout finale, stato delle immagini, ordine delle richieste o readiness.
- I dati Resource Timing cross-origin possono riportare byte pari a zero senza `Timing-Allow-Origin`; non interpretarli come trasferimento nullo.
- Il report non sostituisce le sessioni browser necessarie a misurare tempi reali, composizione visibile e comportamento desktop/mobile.

**Stato:** inventario statico completo su tutti i 172 fascicoli; baseline runtime integrata, mappa operativa del contratto readiness e successive fasi RD-13 restano aperte. Nessuna modifica al codice applicativo.
