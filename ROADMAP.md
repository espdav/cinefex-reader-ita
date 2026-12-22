# Cinefex Reader italiano — ROADMAP

Solo lavoro aperto e futuro. Regole di scrittura: [AGENTS.md](AGENTS.md), RL-14–RL-18 e RL-21. Le modifiche concluse sono nel [CHANGELOG.md](CHANGELOG.md); la copertura tecnica è nel [manifest](content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta. Le modifiche sostanziali allo stato del lavoro sono sincronizzate con il CHANGELOG secondo RL-17; le attività concluse vengono rimosse da questa roadmap.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo | Dipende da |
|---|---|---|---|---|---:|---|
| **ADESSO** | | | | | | |
| RD-09 | Verificare loader e collegamenti del Reader View | IN CORSO | 🟣 MASSIMA | Prima di ogni nuova traduzione o rilascio | 4–172, secondo la strategia delle fonti | Fix condiviso già implementato |
| **PROSSIMO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | DA FARE | 🔴 ALTA | Traduzione articolo per articolo; standardizzazione solo dopo valutazione positiva congiunta | 3 | Fascicolo 2 completato e verificato |
| RD-04 | Caricare manualmente e validare le fonti native 5–10 | DA FARE | 🔴 ALTA | Dopo i caricamenti manuali dell'utente; validazione in parallelo a RD-03 senza rallentarlo | 5–10 | File caricati dall'utente; URL e impronte nel catalogo fonti |
| RD-06 | Verificare visivamente i badge di traduzione | DA FARE | 🟠 MEDIA | Al prossimo ciclo di verifica UI | — | Renderer badge già implementato |
| **PIÙ AVANTI** | | | | | | |
| RD-11 | Valutare una ricerca conversazionale assistita da LLM | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN | Corpus bilingue, hosting compatibile con Pages e API gratuita |
| RD-05 | Tradurre il fascicolo 11 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 11 | RD-03; corpus indicizzato |
| RD-07 | Tradurre i fascicoli 12–40 | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza | 12–40 | RD-05; flusso indicizzato RL-06 |
| RD-08 | Preparare le fonti native dei fascicoli 41–172 | DA FARE | 🟠 MEDIA | Progressivamente, prima della traduzione di ciascun fascicolo | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |

---

## ADESSO

### RD-09 · Verificare loader e collegamenti del Reader View

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima di ogni nuova traduzione o rilascio · **Ambito:** fascicoli 4–172, applicando la strategia della fonte prevista per ciascun gruppo.

La priorità locale-prima è già implementata: per gli articoli con fonte nativa il loader prova prima `issues/<n>/assets/<basename-di-source>` e usa soltanto come fallback l'URL originale esatto in `issues/<n>/reading.js`. I file nativi sono caricati manualmente e verificati tramite byte length e CRC32. Questa procedura riguarda gli articoli che dichiarano fonti native, non tutti i fascicoli indistintamente: per gli issue 11–40 si usa il testo indicizzato già presente nel fork secondo RL-06; non si cercano né si caricano ReadingView nativi. Il fascicolo 4 è già caricato e validato; i caricamenti nativi mancanti 5–10 sono gestiti da RD-04 e quelli 41–172 da RD-08.

Lo switch Page / Fit text / Reader view è stato confermato dall'utente funzionante su tutti i 172 fascicoli: non è un controllo ancora aperto e la sua logica non va modificata senza una nuova anomalia riproducibile. Restano da verificare i collegamenti editoriali interni (`ns://Page/`, `ns://Video/`, `reader://state/`) e `mailto:` nei casi pertinenti, oltre ai controlli statici e ai test Python previsti da RL-13. Nessun download automatico delle fonti, correzione automatica degli URL esterni o test browser automatizzato.

**Fatto quando**
- [x] Il loader prova prima il file HTML locale e usa l'URL originale `source` soltanto se il file locale manca o non è raggiungibile.
- [x] Il funzionamento dello switch Page / Fit text / Reader view è stato confermato su tutti i fascicoli; non ripetere il test né modificarne la logica senza una nuova anomalia.
- [x] Nessun download automatico o correzione degli URL esterni è presente nella pipeline.
- [ ] I collegamenti editoriali interni e `mailto:` sono verificati nei casi pertinenti.
- [ ] Le verifiche statiche e i test Python pertinenti passano sullo stato corrente.

## PROSSIMO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** dopo la chiusura verificata del fascicolo 2; procedere articolo per articolo · **Fascicolo:** 3 · **Dipende da:** fascicolo 2 completato e verificato.

Questa attività è una sperimentazione editoriale. Il metodo descritto sotto si applica al solo fascicolo 3 durante la prova: non è ancora una procedura generale obbligatoria. Dopo aver completato la prova e aver esaminato insieme il risultato, chiedere/attendere la valutazione dell'utente. **Soltanto se la valutazione congiunta è positiva**, formalizzare il metodo approvato in `AGENTS.md` come procedura standard e applicarlo a tutti i fascicoli successivi ancora da tradurre. Se la valutazione non è positiva, correggere il metodo sulla base delle osservazioni e non estenderlo agli altri fascicoli.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti. I fascicoli 1 e 2 restano completati e verificati: non riaprire, modificare o usare come bersaglio di revisione le loro traduzioni e i relativi Reader View.

La priorità di questa attività non è soltanto la copertura: ogni articolo deve diventare un testo italiano naturale e fedele alla voce del suo autore. Non applicare uno stile Cinefex uniforme. Il profilo stilistico va ricavato dalla fonte di ciascun articolo e usato come guida flessibile, senza trasformarlo in una formula o riscrivere l'autore. Nelle interviste e nelle citazioni preservare anche la voce distinta degli intervistati e delle persone citate.

**Metodo editoriale, da applicare a ogni articolo**
1. **Inventario e comprensione integrale:** identificare autore, titolo, struttura, pagine, paragrafi, citazioni, interviste, crediti e didascalie; leggere l'articolo originale nel suo insieme prima di tradurre i singoli blocchi.
2. **Profilo stilistico specifico:** annotare in modo sintetico tono, registro, ritmo dei periodi, livello tecnico, lessico, uso di ironia o narrazione e rapporto con il lettore. Distinguere la voce del giornalista da quella di intervistati e citazioni. Non dedurre caratteristiche non supportate dal testo.
3. **Traduzione editoriale:** tradurre il significato e l'intenzione, non la sintassi inglese; riformulare liberamente quando necessario per ottenere italiano idiomatico, mantenendo fatti, sfumature, enfasi, ambiguità intenzionali e personalità della voce originale. Non aggiungere spiegazioni, abbellimenti o interpretazioni assenti dalla fonte.
4. **Confronto bilingue semantico:** verificare ogni blocco rispetto alla fonte per omissioni, aggiunte, errori di interpretazione, relazioni logiche, tempi, soggetti, dati, nomi, riferimenti tecnici e tono. Il confronto non si limita al numero dei paragrafi o alla corrispondenza uno-a-uno: deve accertare che il contenuto e l'intenzione siano preservati anche quando la frase italiana è stata ristrutturata.
5. **Revisione monolingue italiana:** rileggere l'articolo senza appoggiarsi all'inglese; eliminare calchi, rigidità, ripetizioni, transizioni innaturali e uniformità artificiale. Conservare il ritmo e il registro specifici dell'autore, senza rendere tutti gli articoli ugualmente colloquiali o letterari.
6. **Coerenza terminologica contestuale:** registrare le scelte tecniche e ricorrenti in un glossario progressivo; distinguere termini da tradurre, termini da mantenere in inglese ed equivalenti italiani consolidati. La coerenza non deve prevalere sul significato specifico del contesto.
7. **Verifica strutturale e tecnica:** controllare copertura di tutti i testi e didascalie, associazione delle didascalie alle figure, ordine, confini dei blocchi, JSON e manifest; preservare immagini e asset originali.
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-10.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico documentato per ogni articolo, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-10.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

### RD-04 · Caricare manualmente e validare le fonti native dei fascicoli 5–10

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** dopo i caricamenti manuali dell'utente; la successiva validazione può procedere in parallelo a RD-03 senza rallentarla · **Fascicoli:** 5–10. Il fascicolo 4 è già stato caricato manualmente, validato e confermato funzionante: non rientra in questa attività.

Il recupero degli HTML e il loro caricamento nei rispettivi percorsi `issues/<n>/assets/` sono a carico dell'utente e avvengono manualmente. L'agente non deve scaricare questi file, né predisporre o utilizzare script, pipeline o altre automazioni per il recupero o il caricamento. Usare esclusivamente gli URL esatti dichiarati nei rispettivi `issues/<n>/reading.js`. Link e metadati attesi sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per gli issue 5–7 restano 8 file; per gli issue 8–10 restano 5 HTML, per un totale di 13 file. Dopo il caricamento manuale, l'agente verifica byte length e CRC32 e aggiorna lo stato effettivo del catalogo.

**Fatto quando**
- [ ] L'utente ha caricato manualmente tutti i file previsti nei percorsi `issues/<n>/assets/`.
- [ ] Verificati byte length e CRC32 di ogni file contro i metadati del fork.
- [ ] Aggiornato il catalogo con lo stato effettivo, distinguendo file mancanti, caricati e verificati.
- [ ] Nessun file non verificato viene considerato fonte disponibile.

### RD-06 · Verificare visivamente i badge di traduzione

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** nel prossimo ciclo di verifica UI; non blocca il lavoro editoriale.

Il renderer condiviso è implementato in home/Fascicoli, Esplora e Cerca. Questa attività riguarda la verifica visiva, non ripete i controlli statici già eseguiti.

**Fatto quando**
- [ ] Verificato «Non Tradotto» per i fascicoli senza traduzioni.
- [ ] Verificato «Traduzione in corso» per quelli con traduzioni parziali.
- [ ] Verificata l'assenza del badge per i fascicoli completati e verificati.
- [ ] Verificata l'assenza di tutti i badge nella modalità inglese.
- [ ] Verificati home/Fascicoli, Esplora e Cerca, incluse le diverse forme dei risultati.

## PIÙ AVANTI

### RD-05 · Tradurre il fascicolo 11

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, rispettando la lavorazione di un fascicolo alla volta · **Fascicolo:** 11.

È presente un test isolato di traduzione per la pagina sorgente 5 dell'articolo 1 (*Turn on Your Heartlight: Inside E.T.*). Il test non rappresenta una traduzione completa né una verifica del fascicolo. Se la sperimentazione RD-03 viene approvata, applicare anche a questo e agli altri fascicoli successivi la procedura standard formalizzata in `AGENTS.md`.

**Fatto quando**
- [ ] Inventariati tutti i contenuti editoriali e le didascalie disponibili nel corpus indicizzato.
- [ ] Tradotti tutti i contenuti disponibili, senza ricorrere a nuovo OCR o trascrizioni da immagini.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

### RD-07 · Tradurre i fascicoli 12–40

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 11, in sequenza e un fascicolo alla volta · **Fascicoli:** 12–40.

Usare il testo già ricostruito nel fork secondo RL-06. Non cercare fonti native ReadingView per questi fascicoli e non eseguire nuovo OCR. Se la sperimentazione RD-03 viene approvata, applicare la procedura editoriale standard formalizzata in `AGENTS.md` a ciascun fascicolo.

**Fatto quando**
- [ ] Tradotti integralmente i contenuti editoriali e tutte le didascalie disponibili.
- [ ] Applicati mapping e patch esistenti, mantenendo ordine, paragrafi e associazioni alle figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.

### RD-08 · Preparare le fonti native dei fascicoli 41–172

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** progressivamente, prima di iniziare la traduzione di ciascun fascicolo nativo · **Fascicoli:** 41–172.

Gli URL ZIP sono catalogati in [READINGVIEW_SOURCES.md](READINGVIEW_SOURCES.md). Per ogni fascicolo consultare i metadati in issues/<n>/reading.js, recuperare solo gli URL esatti dichiarati e verificare ogni file estratto con le impronte previste. Non iniziare la traduzione di un articolo prima che tutte le sue fonti siano validate. Se la sperimentazione RD-03 viene approvata, applicare la procedura editoriale standard formalizzata in `AGENTS.md` a ciascun fascicolo.

**Fatto quando**
- [ ] Recuperati i file nativi previsti nei percorsi del fork.
- [ ] Verificati tutti i file con byte length e CRC32.
- [ ] Aggiornato il catalogo fonti con disponibilità e blocchi reali.
- [ ] Le traduzioni partono solo dopo la validazione delle fonti del relativo fascicolo.

### RD-11 · Valutare una ricerca conversazionale assistita da LLM

**Stato:** DA FARE · **Priorità:** ⚪ MINIMA · **Quando:** idea futura, senza bloccare traduzioni, Reader View o ricerca attuale · **Ambito:** ricerca intelligente bilingue del catalogo, compatibile con GitHub Pages.

Valutare il collegamento dell'intero corpus Cinefex disponibile nel repository a un modello linguistico gratuito (ad esempio Gemini tramite API e relativo piano gratuito, nei limiti effettivi del servizio). L'obiettivo è trasformare la barra di ricerca in un'interfaccia conversazionale capace di interpretare domande in linguaggio naturale e restituire risultati verificabili, non sostituire l'indice testuale né alterare la ricerca tradizionale.

Per «addestrare» il modello si intende inizialmente rendergli consultabili i contenuti inglesi e italiani tramite indicizzazione/recupero contestuale (RAG), non presumere un fine-tuning gratuito. Il modello deve rispondere usando il corpus disponibile e citare sempre le fonti interne: fascicolo, articolo, pagina, riferimento e link al Reader View, con estratti fedeli al testo indicizzato. Deve dichiarare quando il corpus non contiene elementi sufficienti e non inventare collegamenti o riferimenti.

**Vincolo architetturale fondamentale:** GitHub Pages ospita soltanto file statici. Una chiave API non deve mai essere inserita nel JavaScript o nei file pubblici del repository. Per chiamare il modello occorre valutare un proxy/backend esterno o una funzione serverless con segreti protetti e piano gratuito compatibile; verificare limiti, quote, condizioni d'uso, disponibilità geografica, CORS, protezione da abuso e sostenibilità nel tempo. Se non esiste una soluzione gratuita e sicura compatibile con il sito statico, mantenere la ricerca attuale e rinviare la funzione AI. Il progetto deve continuare a funzionare anche quando il provider è indisponibile o la quota è esaurita.

**Esempi di richieste da supportare**
- **Cercare un film:** «Trova gli articoli di Cinefex su *Jurassic Park*.»
- **Approfondire una tecnica VFX:** «Cerca i passaggi che parlano di miniature, animatronica o matte painting.»
- **Cercare persone o studi:** «In quali numeri si parla di Dennis Muren?» oppure «Trova i riferimenti a Industrial Light & Magic.»
- **Recuperare un articolo:** «Trova l'articolo su *Blade Runner* e indicami numero, pagine e link.»
- **Esplorare temi collegati:** «Quali altri articoli sono associati a questo titolo nel catalogo?»
- **Trovare una pagina specifica:** «Apri il numero 100 a pagina 12 e mostrami il riferimento e l'estratto indicizzato.»
- **Preparare una ricerca tematica:** «Raccogli i risultati Cinefex su effetti pratici e CGI nei film degli anni '90, con le fonti.»
- **Confrontare nel tempo:** «Come cambiano i riferimenti alla motion capture nei diversi numeri?»

**Fatto quando**
- [ ] Verificata la fattibilità di un provider LLM con API gratuita, quote e condizioni compatibili con l'uso previsto; Gemini è un candidato da valutare, non una scelta già approvata.
- [ ] Individuata un'architettura sicura per GitHub Pages, con proxy/serverless e chiavi API non esposte al client; documentati costi, limiti e fallback.
- [ ] Definito un corpus bilingue EN/IT consultabile, con metadati e riferimenti stabili a fascicolo, articolo, pagina, estratto e Reader View.
- [ ] Progettato il recupero contestuale (RAG) e la generazione di risposte vincolate alle fonti, senza fine-tuning presunto o uso di contenuti non presenti nel repository.
- [ ] Definiti limiti di richiesta, gestione quote, privacy, errori, indisponibilità del provider e protezione da abuso.
- [ ] Prototipate e verificate le otto tipologie di domande riportate sopra, controllando accuratezza, citazioni e link.
- [ ] Integrata la funzione come modalità aggiuntiva della barra di ricerca, mantenendo disponibile e indipendente la ricerca tradizionale italiana e inglese.
- [ ] Verificato il funzionamento del sito statico su GitHub Pages e il fallback quando l'API non è disponibile.


## RIMANDATO

_Nessuna attività formalmente rimandata._

## ABBANDONATO

_Nessuna attività formalmente abbandonata._
