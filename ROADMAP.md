# Cinefex Reader italiano — ROADMAP

Contiene le attività aperte e future e il registro permanente dei codici RD. Regole di scrittura: [AGENTS.md](https://github.com/espdav/cinefex-reader-ita/blob/main/AGENTS.md), RL-16–RL-19. Le modifiche concluse sono nel [CHANGELOG.md](https://github.com/espdav/cinefex-reader-ita/blob/main/CHANGELOG.md); la copertura tecnica è nel [manifest](https://github.com/espdav/cinefex-reader-ita/blob/main/content/it/manifest.json); fonti e impronte sono in [READINGVIEW_SOURCES.md](https://github.com/espdav/cinefex-reader-ita/blob/main/READINGVIEW_SOURCES.md).

I codici RD-xx sono permanenti e non vengono riutilizzati.

**Priorità:** 🟣 MASSIMA · 🔴 ALTA · 🟠 MEDIA · 🟡 BASSA · ⚪ MINIMA.  
**Stati:** DA FARE · IN CORSO · IN ATTESA · RIMANDATO · ABBANDONATO.  
Le sezioni ADESSO, PROSSIMO e PIÙ AVANTI indicano l'ordine operativo. «Quando» esprime una condizione o sequenza, non una scadenza presunta. Le modifiche sostanziali allo stato del lavoro sono sincronizzate con il CHANGELOG secondo RL-17; le attività concluse vengono rimosse da questa roadmap.

## Riepilogo

| Codice | Attività | Stato | Priorità | Quando | Fascicolo/ambito | Dipendenze |
|---|---|---|---|---|---|---|
| **ADESSO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | IN CORSO | 🔴 ALTA | Traduzione articolo per articolo; standardizzazione solo dopo valutazione positiva congiunta | 3 | Fascicolo 2 completato e verificato |
| **PROSSIMO** | | | | | | |
| RD-04 | Importare e validare le fonti native 5–10 e 41–172 | IN CORSO | 🔴 ALTA | Audit 1–81 da correggere e ripetere: 96 OK, 194 MISSING, nessun MISMATCH; parser non gestisce correttamente gli slash codificati negli URL degli issue 41–44 | 5–10, 41–172 | Procedura una tantum autorizzata da RL-07; URL e impronte nel catalogo fonti |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Solo dopo caricamento, verifica d'integrità e apertura nell'app di tutti gli HTML ReadingView nativi previsti | ReadingView nativi; testi 11–40 | RD-04; tutte le fonti native caricate e verificate nell'app; testi 11–40 disponibili |
| RD-13 | Migliorare i tempi di caricamento delle immagini senza perdita di qualità | DA FARE | 🟠 MEDIA | Dopo le priorità operative correnti | App italiana e inglese; immagini | Analisi prestazioni e verifica visiva comparativa |
| **PIÙ AVANTI** | | | | | | |
| RD-11 | Valutare una ricerca conversazionale assistita da LLM | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN | Corpus bilingue, hosting compatibile con Pages e API gratuita |
| RD-05 | Tradurre il fascicolo 11 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 11 | RD-03; corpus indicizzato |
| RD-07 | Tradurre i fascicoli 12–40 | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza | 12–40 | RD-05; flusso indicizzato RL-09 |
| RD-08 | Preparare le fonti native dei fascicoli 41–172 | DA FARE | 🟠 MEDIA | Progressivamente, prima della traduzione di ciascun fascicolo | 41–172 | Catalogo ZIP in READINGVIEW_SOURCES.md |

---

## ADESSO

### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** avviata dopo la chiusura tecnica di RD-09; procedere articolo per articolo · **Fascicolo:** 3 · **Dipende da:** fascicolo 2 completato e verificato.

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
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-12.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico documentato per ogni articolo, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-12.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

### RD-04 · Importare e validare le fonti native dei fascicoli 5–10 e 41–172

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** audit d'integrità dei file già presenti su `main` fino all'issue 81; l'apertura nell'app Reader sarà eseguita manualmente dall'utente in seguito. Gli issue 11–40 sono esclusi perché usano la base testuale prevista da RL-09 · **Fascicoli:** 5–10 e 41–172.

È autorizzata la procedura straordinaria una tantum prevista da RL-07. Il perimetro usa esclusivamente gli URL, i file attesi e le impronte dichiarati in `READINGVIEW_SOURCES.md` e nei rispettivi `reading.js`; gli issue 11–40 restano esclusi. Il push relativo all'issue 81 è riuscito dopo `fetch`, `rebase origin/main` senza conflitti e `push origin main`. Il primo audit read-only nel Codespace, eseguito sugli issue 1–81 escludendo 11–40, ha prodotto 96 `OK`, 194 `MISSING`, 0 `MISMATCH`, 10 `UNEXPECTED` e 10 `READING_JS_ERROR` (310 record/file su 51 fascicoli). I dieci errori `READING_JS_ERROR` riguardano gli URL degli HTML degli issue 41–44: il nome del membro HTML contiene uno slash codificato (`%2F`), che il parser dello script decodificava dopo aver già estratto il basename. Per questo gli HTML locali dei medesimi articoli sono stati classificati erroneamente come `UNEXPECTED`. Non è stato rilevato alcun `MISMATCH` tra i file riconosciuti, ma l'esito complessivo non è ancora definitivo. È stato corretto `source_filename()` per decodificare prima l'intero percorso URL e ricavare poi il basename; occorre aggiornare il Codespace e ripetere l'audit prima di interpretare i 194 `MISSING` come inventario definitivo. Lo script resta read-only: non scarica fonti esterne e non modifica asset. Gli issue 11–40 sono esclusi automaticamente. L'apertura nell'app Reader resta una verifica separata, che sarà effettuata manualmente dall'utente.

Per completare il blocco 127–172 è stato preparato uno script autonomo e monouso, separato da `import_readingviews_once.py`: `import_readingviews_127_172_once.py`. Il nuovo script non filtra per `format`: considera soltanto articoli con `source`, `sourceBytes` e `sourceCrc`, e accetta esclusivamente URL HTTPS di archive.org che puntano a HTML diretto o a un membro HTML di ZIP. Gestisce gli errori per singolo articolo, ritenta i download temporaneamente falliti, non sovrascrive file esistenti, verifica dimensione/CRC32 prima e dopo la scrittura e pubblica ogni file con commit/push separato. Gli issue 11–40 non rientrano nell'intervallo. Lo script va scaricato ed eseguito da `/tmp` in Codespaces, dalla root del repository; non va aggiunto al repository né trasformato in pipeline. I file già pubblicati e verificati restano nel branch se un elemento successivo fallisce.

**Passi operativi**
1. Correggere il parser dell’audit per gli URL con slash codificati, aggiornare il Codespace e ripetere l’audit 1–81; analizzare poi gli esiti definitivi prima di riprendere l’importazione 82–126.
2. Scaricare `import_readingviews_127_172_once.py` nella root del Codespace, quindi spostarlo in `/tmp` (istruzioni di esecuzione fornite all'utente).
3. Eseguire lo script dalla root del repository. Prima di scrivere controlla branch `main` e working tree pulito; poi importa esclusivamente 127–172.
4. Esaminare il riepilogo: ogni file deve risultare già presente e verificato oppure caricato e verificato; gli eventuali errori vanno risolti puntualmente senza rimuovere file validati.
5. Aggiornare `READINGVIEW_SOURCES.md` in base ai file effettivamente presenti e verificati.
6. Aprire nell'app Reader tutte le fonti importate e verificare che ciascun ReadingView si carichi correttamente.

**Fatto quando**
- [ ] Ripetuto con il parser corretto l’audit `scripts/audit_readingview_integrity.py` sugli issue 1–81 (esclusi 11–40); esaminati tutti gli esiti OK, MISSING, MISMATCH, UNEXPECTED e READING_JS_ERROR senza modificare gli asset.
- [ ] Importazione 127–172 completata con il nuovo script; ogni file previsto verificato byte/CRC32.
- [ ] Nessun asset preesistente è stato sovrascritto e i file già pubblicati e verificati sono stati conservati.
- [ ] Il catalogo `READINGVIEW_SOURCES.md` riflette lo stato reale dei file.
- [ ] Tutte le fonti native previste si aprono correttamente nell'app Reader.



## PIÙ AVANTI

### RD-12 · Progettare e realizzare un MCP remoto multipiattaforma su fonti editoriali ufficiali

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** soltanto dopo che tutti i file HTML ReadingView nativi previsti dal catalogo fonti saranno caricati nel fork, verificati per integrità e aperti correttamente nell'app Reader; inoltre, dopo aver verificato la disponibilità dei testi editoriali già presenti nel fork per gli issue 11–40 · **Ambito:** ReadingView HTML nativi disponibili nel fork e testi editoriali già ricostruiti per gli issue 11–40 · **Dipende da:** completamento dei caricamenti manuali, validazione byte/CRC32 e verifica effettiva nell'app di tutte le fonti native; controllo della copertura 11–40.

L'MCP dovrà interrogare esclusivamente il materiale editoriale autorizzato già presente nel fork: (1) i file HTML nativi ReadingView dichiarati nei rispettivi `issues/<n>/reading.js`, caricati in `issues/<n>/assets/` e verificati; (2) per gli issue 11–40, i testi editoriali già ricostruiti e disponibili nel fork secondo RL-09. Non usare altri indici testuali generici come fonte sostitutiva, né testi derivati da OCR, scansioni, immagini, trascrizioni automatiche, repository esterni o fonti non dichiarate. Non avviare progettazione tecnica, generazione del corpus o implementazione del connettore prima del superamento del gate di disponibilità delle fonti indicato sopra.

Il connettore dovrà funzionare da remoto, senza richiedere l'avvio di un server sul computer dell'utente, ed essere compatibile con ChatGPT e Claude sulle superfici effettivamente supportate. Un'unica implementazione MCP read-only, con endpoint HTTPS stabile e trasporto remoto standard, dovrà offrire ricerca e recupero di articoli, pagine e metadati. L'utente potrà formulare domande in italiano o inglese; il client potrà tradurre/espandere la query, ma le prove restituite dovranno sempre provenire dal corpus autorizzato e riportare fascicolo, articolo, pagina, lingua, estratto e link Reader verificabile.

**Gate obbligatorio prima dello sviluppo**
- Tutti i file HTML nativi elencati in `READINGVIEW_SOURCES.md` e dichiarati come necessari nei rispettivi `reading.js` devono essere caricati manualmente nei percorsi locali previsti.
- Per ogni file verificare byte length e CRC32 contro i metadati `sourceBytes` e `sourceCrc`.
- Verificare nell'app Reader che ogni fonte HTML locale sia effettivamente disponibile e si apra correttamente; il solo controllo statico non basta.
- Verificare che i testi editoriali già disponibili per gli issue 11–40 siano presenti e associati correttamente a fascicoli, articoli e pagine.
- Se manca anche una sola fonte prevista o una verifica non passa, RD-12 resta DA FARE e lo sviluppo non inizia.

**Piano di attuazione, da avviare solo dopo il gate**

1. **Inventario e schema delle sole fonti ammesse**
   - Leggere direttamente i ReadingView HTML locali verificati per gli issue con fonte nativa.
   - Riutilizzare esclusivamente i testi editoriali già presenti nel fork per gli issue 11–40, rispettando RL-09 e i mapping esistenti.
   - Conservare la struttura originale: fascicolo, articolo, autore, pagine, paragrafi, titoli, didascalie e collegamenti; mantenere distinte le didascalie dal testo editoriale quando la fonte lo consente.
   - Registrare la provenienza di ogni record e la versione della fonte; escludere esplicitamente qualsiasi input non autorizzato.
2. **Ricerca**
   - Implementare ricerca lessicale e per frasi, nomi, titoli e filtri per fascicolo/anno, con paginazione e ranking spiegabile.
   - Provare domande in italiano e inglese su film, persone, studi, tecniche, temi e pagine specifiche.
   - Verificare che ogni risultato abbia una corrispondenza reale nel testo autorizzato e un URL Reader corretto; dichiarare lacune e copertura parziale.
3. **Server MCP**
   - Implementare strumenti read-only per ricerca catalogo, recupero articolo, pagina e metadati fascicolo.
   - Definire schemi, limiti, paginazione, errori, estratti e riferimenti delle fonti.
   - Usare Streamable HTTP o altro trasporto remoto standard effettivamente supportato dai due client; validare con MCP Inspector.
4. **Hosting e pubblicazione**
   - Valutare l'hosting serverless HTTPS, senza considerare Cloudflare o altri provider già approvati.
   - Pubblicare il corpus con versionamento e aggiornamento atomico; mantenere una versione valida per rollback.
   - Misurare quote, costi, CPU, memoria, letture, caching e rate limiting prima di scegliere il piano.
5. **Collegamento ai client**
   - Collaudare ChatGPT web e le possibilità reali dell'app mobile senza promettere il supporto MCP mobile diretto non documentato.
   - Collaudare Claude web e app mobile sullo stesso account, verificando discovery ed esecuzione degli strumenti.
   - Registrare requisiti di piano, autenticazione e differenze tra superfici.
6. **Collaudo**
   - Provare gli otto scenari d'uso previsti: film, tecniche VFX, persone/studi, recupero articolo, articoli collegati, pagina specifica, ricerca tematica e confronto temporale.
   - Eseguire ogni scenario in italiano e inglese, controllando accuratezza, completezza rispetto alle fonti disponibili, estratti, link e gestione dei risultati mancanti.
   - Valutare con l'utente l'utilità e la qualità del connettore prima di qualsiasi estensione.

**Vincoli architetturali**
- Il perimetro del corpus è chiuso alle due categorie di fonti indicate: ReadingView HTML nativi locali verificati e testi editoriali già presenti nel fork per gli issue 11–40.
- È vietato creare o usare un corpus analizzato tramite OCR, anche se il risultato è già presente in un indice o in un file intermedio.
- Nessun recupero automatico di ReadingView: il caricamento resta manuale secondo RL-07.
- Nessun contenuto italiano verrà aggiunto automaticamente al corpus: un'eventuale estensione richiederà una decisione esplicita dell'utente.
- Gli strumenti restano read-only; non devono accedere a dati privati o scrivere nel repository.
- Il sito GitHub Pages e la ricerca tradizionale restano indipendenti dal server MCP.

**Fatto quando**
- [ ] Tutti gli HTML nativi previsti da `READINGVIEW_SOURCES.md` sono caricati nel fork e superano byte length e CRC32.
- [ ] Tutti gli HTML nativi si aprono correttamente nell'app Reader; verifica effettuata per ogni fonte, non soltanto a campione.
- [ ] I testi editoriali degli issue 11–40 sono disponibili e associati correttamente a fascicoli, articoli e pagine.
- [ ] È definito e verificabile l'elenco delle sole fonti ammesse, senza dipendenze da contenuti OCR o da indici generici non autorizzati.
- [ ] Il corpus MCP è generato esclusivamente dai ReadingView HTML nativi verificati e dai testi già disponibili degli issue 11–40.
- [ ] Ricerca e quattro strumenti MCP read-only sono implementati e collaudati con MCP Inspector.
- [ ] Hosting remoto HTTPS, pubblicazione versionata, sicurezza, limiti e rollback sono verificati.
- [ ] Connessione ed esecuzione sono collaudate su ChatGPT web e sulle superfici Claude supportate; le limitazioni mobile sono documentate.
- [ ] Gli otto scenari sono superati in italiano e inglese con riferimenti e link Reader verificabili.
- [ ] Copertura, provenienza, aggiornamento, costi e manutenzione sono documentati e l'utente ha valutato positivamente il connettore.
### RD-13 · Migliorare i tempi di caricamento delle immagini senza perdita di qualità

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo le priorità operative correnti · **Ambito:** modalità italiana e inglese dell'app, tutte le immagini del Reader e del catalogo interessate dal caricamento.

Ridurre i tempi di attesa e la quantità di dati trasferiti dove possibile, senza degradare la qualità visiva delle immagini. L'intervento dovrà partire da misurazioni e dall'analisi del caricamento effettivo: individuare immagini, pagine o percorsi più lenti e distinguere i problemi di trasferimento, dimensionamento, caching e priorità di caricamento. Valutare soluzioni compatibili con le immagini originali e con i diversi schermi, come varianti responsive adatte alla dimensione visualizzata, formati moderni con fallback, caricamento differito delle immagini fuori schermo e caching efficace. Non modificare o sostituire gli asset originali e non applicare compressioni con perdita che riducano la qualità percepibile.

**Fatto quando**
- [ ] Rilevati tempi e dimensioni di caricamento iniziali per percorsi rappresentativi dell'app italiana e inglese, su desktop e mobile.
- [ ] Individuate le cause principali dei ritardi, distinguendo rete, peso, dimensioni, formato, caching e priorità.
- [ ] Definiti interventi misurabili che mantengano la qualità visiva originale; ogni eventuale variante è confrontata con l'originale alla dimensione d'uso.
- [ ] Implementate le ottimizzazioni senza alterare o eliminare gli asset immagine originali.
- [ ] Verificati caricamento progressivo, immagini fuori schermo, fallback dei formati e comportamento con cache fredda e calda.
- [ ] Confrontati i tempi prima/dopo nelle stesse condizioni per entrambe le lingue e per desktop/mobile, documentando i risultati.
- [ ] Confermata con controllo visivo che non vi siano perdita di dettaglio, artefatti, ritagli o variazioni indesiderate.

## Registro permanente dei codici RD

Questo registro conserva esclusivamente gli identificatori assegnati e il loro stato. Non è una cronologia né una raccolta di schede concluse: le motivazioni e gli esiti delle attività completate restano nel CHANGELOG. Le righe ritirate non si eliminano mai e non autorizzano il riutilizzo del codice.

| Codice | Stato |
|---|---|
| RD-01 | RITIRATO |
| RD-02 | RITIRATO |
| RD-03 | ATTIVO |
| RD-04 | ATTIVO |
| RD-05 | ATTIVO |
| RD-06 | RITIRATO |
| RD-07 | ATTIVO |
| RD-08 | ATTIVO |
| RD-09 | RITIRATO |
| RD-10 | RITIRATO |
| RD-11 | ATTIVO |
| RD-12 | ATTIVO |
| RD-13 | ATTIVO |
