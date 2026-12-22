# Specifica d'integrazione del loader sperimentale

**Progetto:** RD-13 · Cinefex Reader italiano  
**Stato:** specifica progettuale; il loader non è ancora implementato.  
**Ambito iniziale:** issue 40, 126 e 172.  
**Vincolo:** una sola applicazione, un solo insieme di contenuti/asset, una sola cache delle pagine e un solo servizio per le fonti locali.

## 1. Responsabilità attuali

| Componente | Responsabilità verificata | Decisione progettuale |
|---|---|---|
| `reader.js/createPageCache()` | Possiede iframe, pagina attiva, ciclo di vita, cache (massimo 7 pagine, budget stimato 96 MiB), precaricamento e mantenimento temporaneo della pagina precedente. Precarica una pagina per volta. | Resta l'unico scheduler/cache delle pagine. |
| `remote-media.js` | Nel frame raccoglie `img[data-media-src]` e `[data-media-background]`, chiede al parent la risoluzione locale, assegna le sorgenti, attende load, font e documento completo. Contiene anche il relay input/pan/zoom. | Diventa il dispatcher legacy/experimental; il relay input resta comune. |
| `local-source.js` | Espone `CinefexSources`; il parent risponde a `cinefexResolveMedia` e gestisce fonti locali/ZIP, CRC32, deduplicazione, cache e Blob. | Resta l'unica implementazione del servizio. |
| `reading-view.js` | Usa `CinefexSources.image()` e lazy loading per immagini editoriali fuori viewport. | Non viene modificato nella prima integrazione. |
| `font-source.js` | Issue 172 espone `cinefexFontsReady`, ma il promise attuale assorbe errori/timeout di `FontFace.load()` e può risolversi senza attestare il caricamento di tutti i font. | Attendere il promise esistente; verificare i font separatamente. Modificare questo file solo se i test dimostrano che serve uno stato esplicito. |

Le pagine issue 40, 126 e 172 caricano già `remote-media.js`: la modalità può essere propagata nella URL dell'iframe senza modificare gli HTML delle pagine o copiare file.

## 2. Selezione della modalità

- Un solo punto decide la modalità in `reader.js`.
- Default assoluto: `legacy`.
- Modalità `experimental` soltanto con parametro top-level `?imageLoader=experimental` e `data.issue` nella allowlist `[40,126,172]`.
- Nessuna persistenza, cookie, localStorage o attivazione automatica.
- La scelta è indipendente dalla lingua: IT/EN usano lo stesso codice.
- Prima dell'implementazione verificare collisioni con parametri già usati dagli indici.
- Solo per iframe sperimentali, `createPageCache()` aggiunge `imageLoader=experimental` alla query esistente, preservando `v=touch1` e gli altri parametri. Il percorso legacy mantiene la URL attuale.
- Ogni record riceve un identificatore monotono di generazione, propagato all'iframe. Il parent accetta messaggi soltanto dal `contentWindow` del record e con la generazione attesa.

## 3. Moduli e file

**Nuovo modulo:** `assets/js/image-loader/experimental-frame.js`, limitato al documento iframe. Deve raccogliere immagini e sfondi, chiedere le risorse locali tramite il protocollo esistente, attendere la risoluzione dell'intero insieme prima di assegnare sorgenti, caricare e decodificare le immagini, verificare gli sfondi con un'immagine di prova e attendere font/documento. Non crea iframe, cache, ZIP o servizi propri.

**File esistenti da modificare, in modo circoscritto:**
1. `assets/js/reader.js`: selezione, query/generazione iframe, ricezione stati, gate di visualizzazione.
2. `assets/js/remote-media.js`: dispatcher, condivisione del resolver già presente e fallback. Il ramo legacy deve restare il comportamento predefinito.
3. `tests/browser/test_reader_smoke.py`: riuso della stessa suite per entrambe le modalità e test degli stati/fallback.
4. `assets/js/font-source.js): soltanto se i test su issue 172 dimostrano che è necessario esporre l'esito reale dei font.

Non modificare inizialmente `local-source.js`, `reading-view.js`, i tre `index.html`, le pagine dei fascicoli, gli asset o le traduzioni. Ogni modifica ulteriore deve essere giustificata da un test fallito o da un requisito non coperto.

## 4. Protocollo readiness

Messaggio sperimentale dedicato, distinto dagli eventi legacy:

```js
{
  cinefexLoaderState: {
    version: 1,
    mode: "experimental",
    generation: 12,
    state: "composition-ready",
    total: 3,
    loaded: 3,
    decoded: 3,
    failed: 0,
    elapsedMs: 842
  }
}
```

| Stato | Significato | Effetto sul parent |
|---|---|---|
| `document-available` | Documento iframe accessibile. | Solo diagnostica. |
| `essential-resources-loaded` | Tutte le risorse essenziali hanno caricato e hanno dimensioni valide. | Non rende ancora visibile la pagina. |
| `composition-ready` | Risorse essenziali decodificate, sfondi verificati, documento e prerequisiti font completati. | Il parent può completare la readiness del record. |
| `secondary-complete` | Risorse esplicitamente secondarie terminate. | Non ritarda la visualizzazione. Nella prima versione può non essere emesso. |
| `essential-error` | Risorsa essenziale non caricabile o non decodificabile. | Record fallito, mai pronto; pagina precedente o stato errore/retry. |

Ogni messaggio include versione, modalità e generazione. Il parent ignora sorgente o generazione non corrispondenti. Trasmettere contatori e tempi, non URL o contenuti.

## 5. Regole di visibilità

- Tutte le immagini `img[data-media-src]` e gli sfondi `[data-media-background]` della pagina sono essenziali per default. Non declassare in base a ordine, posizione DOM o supposizioni.
- Pagine speculative e gallerie restano responsabilità di `createPageCache()`; immagini ReadingView fuori viewport restano nel percorso lazy esistente.
- La sola disponibilità del documento, l'evento load o `naturalWidth` non bastano: serve anche `decode()`.
- In modalità sperimentale `record.failed` impedisce sempre `record.ready`.
- Non mostrare il nuovo iframe prima di `composition-ready`. Mantenere la pagina precedente fino alla promozione della nuova; se non esiste, mostrare caricamento e, in caso di errore, retry.
- Non applicare al percorso sperimentale il rilascio temporizzato della pagina precedente dopo 1.500 ms se la nuova composizione non è pronta.
- Esiti di generazioni obsolete vengono ignorati; non annullare richieste condivise ancora necessarie.

## 6. Fallback senza doppio download

1. **Prima di assegnare sorgenti:** errore di caricamento/bootstrap del modulo, inizializzazione, protocollo o risoluzione locale → fallback legacy. La risoluzione dell'intero insieme deve terminare prima di modificare `src` o `backgroundImage`.
2. **Dopo l'assegnazione:** errore di load/decode essenziale → `essential-error`; non avviare il legacy sulla stessa pagina, non dichiarare readiness e non mostrare composizione incompleta. Mantenere la pagina precedente o lo stato errore/retry.
3. **Ritorno esplicito al legacy:** rimuovere `imageLoader=experimental` e ricaricare. Nessuna pulizia persistente è necessaria.

Un errore della risorsa non è un errore di bootstrap: il fallback non deve mascherare una pagina incompleta né avviare due pipeline.

## 7. Scheduler e misure

Non introdurre una seconda coda nel primo prototipo. `createPageCache()` resta l'unico scheduler delle pagine; tutte le risorse del singolo iframe sono essenziali finché non esistono prove statiche del contrario. Il primo loader misura load/decode/errori. Priorità o limiti di concorrenza interni si aggiungono soltanto se le misure dimostrano un collo di bottiglia distinto e un vantaggio netto.

## 8. Diagnostica

Solo in modalità sperimentale: modalità effettiva, issue, pagina/generazione, stato, contatori di risorse, tempi di risoluzione/load/decode/composizione e motivo di fallback/errore. Nessun URL completo, dato personale, fetch aggiuntivo o alterazione delle priorità.

## 9. Test e sequenza d'implementazione

Il workflow `.github/workflows/rd13-browser.yml` è già presente. I run legacy `51149652339` e `51150091663` sono passati su issue 40/126/172 per pagina iniziale e successiva, ma hanno verificato una sola immagine per pagina. Non hanno testato ReadingView, gallerie, zoom, sfondi, pagine multilivello o contenuti effettivi interactive/mank: sono smoke test, non una baseline prestazionale.

1. Estendere lo smoke test legacy soltanto per gli scenari distinti e misurare il tempo a `composition-ready`.
2. Implementare il modulo sperimentale disattivato e testare stati/transizioni.
3. Collegare dispatcher e propagazione della modalità; senza parametro il legacy deve restare invariato.
4. Integrare il gate nel parent: nessuna pagina visibile prima della composizione pronta.
5. Testare fallback pre-assegnazione e fallimento essenziale post-assegnazione con risorse controllate.
6. Confrontare legacy/experimental in sessioni isolate e sequenziali sugli archetipi; aggiungere test ReadingView/zoom/galleria solo dove il percorso è distinto.
7. Valutare scheduler, cache e varianti soltanto dopo risultati ripetibili.

## 10. Esclusioni

Nessuna copia del sito, dei fascicoli, delle pagine o degli asset; nessuna seconda cache delle pagine, risoluzione ZIP o implementazione `CinefexSources`; nessuna modifica alle fonti editoriali o immagini originali; nessun confronto con due pipeline simultanee; nessuna promozione automatica o rimozione del legacy.
