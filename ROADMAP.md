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
| RD-14 | Attivare, collaudare e approvare l'agente progressivo Gemini 3.5 Flash-Lite | IN CORSO | 🟣 MASSIMA | fino al superamento dei gate di approvazione e alla chiusura documentata | Worker Cloudflare, GitHub Actions e pipeline traduttiva 1–172 | Gate A–E superati; manca l'approvazione finale (Gate F) |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | IN CORSO | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| **PROSSIMO** | | | | | | |
| RD-13 | Download globale manuale e cache locale di immagini/font | IN CORSO | 🔴 ALTA | Prove dell'utente; non blocca le traduzioni | Reader/PWA, issue 1–172; video esclusi (RD-16) | Runtime di produzione pubblicato; restano verifica breve e pilota sui dispositivi |
| RD-15 | Implementare modalità offline autonoma: shell, testi e font sempre disponibili; media da cartella locale o download | IN CORSO | 🔴 ALTA | Verifica dell'utente su PC, Lenovo e Pixel | PWA, UI, testi e font dei fascicoli 1–172, media locali/scaricati | Service Worker HTTPS, Cache API/IndexedDB, permessi cartella locale, budget storage e rollback |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |
| RD-17 | Valutare un archivio esterno gratuito e privato per immagini, font e video | IN CORSO | 🟠 MEDIA | Verifica di «Includi video», prove su Android e pre-caching a Reader chiuso; il resto dopo il loro esito | Prototipo: fascicoli 1, 12, 132 e home | Archivi privati Cloudflare e Backblaze attivi; costo zero (RL-29); diritti sui contenuti |
| RD-20 | Semplificare il caching: una sola sezione «Leggere senza internet» | IN CORSO | 🟠 MEDIA | Prova dell'utente, poi decisione sull'estensione | Prototipo separato: fascicoli 1, 12, 132 e home | RD-15 e motore di RD-17 |
| RD-18 | Mostrare nel Reader le traduzioni dei fascicoli 127–172 | DA FARE | 🔴 ALTA | Prima che l'agente arrivi al fascicolo 127 | 127–172, formati `interactive` e `mank` | Nessuna |
| RD-19 | Verifiche dell'utente nel Reader e passaggi finali delle traduzioni | IN CORSO | 🟡 BASSA | Verifiche quando l'utente vuole; passaggi finali dopo il 172 | Fascicoli 1–172 | Traduzione dei rispettivi fascicoli |
| RD-16 | Estendere la cache locale ai video | DA FARE | ⚪ MINIMA | Upgrade futuro, dopo la chiusura di RD-13 | Video e relativi poster dei fascicoli 1–172 | RD-13 completata; inventario e limiti di spazio/RAM da definire |
| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

## Stato del progetto

Situazione al 2 gennaio 2027. La copertura delle traduzioni cambia ogni ora: il dato aggiornato è nel [manifest](content/it/manifest.json).

| Parte | Situazione | Cosa manca |
|---|---|---|
| Traduzioni | Fascicoli 1–9 tradotti; 10 senza la pagina 53, in sospeso | Fascicoli 11–172, poi la pagina 53 del 10 |
| Verifica nel Reader | 1–7 verificati (2 gennaio 2027) | 8 e 9; gli altri quando sono tradotti |
| Agente di traduzione | Fermo dal 31 dicembre per un test; riparte con la correzione del 2 gennaio | Approvazione dell'utente alla chiusura di RD-14 |
| Cache delle immagini | Pubblicata su tutto il Reader | Prove su PC, Lenovo e Pixel |
| Archivio privato | Prototipo con i file veri di 1, 12, 132 e le copertine | Prove; poi decisione sull'estensione |
| Semplificazione del caching | Prototipo RD-20, separato da RD-17 | Prova dell'utente; poi estensione |
| Modalità offline | Pubblicata in tutto il Reader | Prova senza rete su PC, Lenovo e Pixel |

---

## ADESSO

### RD-14 · Attivare l'agente gratuito Gemini per la traduzione progressiva dei 172 fascicoli

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** in funzione; si avvia ogni ora con il Worker e a ogni push su main, nel rispetto delle attese Gemini · **Ambito:** orchestrazione GitHub Actions, traduzioni italiane e metadati dei fascicoli 1–172 · **Dipendenze:** Gemini Developer API Free Tier, secret Actions, gate CINEFEX_TRANSLATION_LIVE_ENABLED=true e variabili GEMINI_ZERO_COST_CONFIRMED=true/GEMINI_PRIVACY_CONFIRMED=true.

**Motore autorizzato:** Gemini 3.5 Flash-Lite, ID gemini-3.5-flash-lite, chiamato soltanto dal backend batch GitHub Actions tramite l'endpoint stateless Interactions API (`/v1beta/interactions`, `store:false`, `thinking_level=minimal`), con trasporto OpenAI-compatible Gemini (`/v1beta/openai/chat/completions`) come percorso alternativo sullo stesso modello, stessa chiave e stesso Free Tier. In caso di HTTP 503 il client prova entrambi i trasporti e applica un recupero limitato a quattro richieste complessive, con backoff crescente; non cambia modello, provider o tier. Il sito Pages continua a pubblicare contenuti statici e non espone API, chiavi o invocazioni Gemini agli utenti.

**Costo e quote:** costo massimo 0 €. Il progetto Google associato alla chiave deve essere Free Tier senza Cloud Billing, prepagamenti, crediti, servizi a pagamento o overage. Non aggiungere carte o metodi di pagamento. Le richieste sono seriali, distanziate di almeno 4,1 secondi e limitate a 300 per processo; i limiti ufficiali del Free Tier prevalgono sempre e possono cambiare. HTTP 429/403, 5xx diversi da 503, quota, rete o secret mancante arrestano il run senza ulteriori chiamate; una risposta malformata ferma soltanto la sua pagina (RL-06). Per il solo HTTP 503 è autorizzato un recupero limitato sui due trasporti ufficiali Gemini dello stesso modello, con massimo quattro tentativi complessivi e backoff 4,1/8,2/12,3 secondi; nessun provider o tier alternativo. Il job non passa mai a un tier a pagamento. L'uso EEA segue le condizioni dati dei servizi a pagamento anche per la quota gratuita: inviare esclusivamente fonti editoriali pubbliche autorizzate, mai dati personali, sensibili o riservati. Nessun prompt, sorgente, traduzione o output del revisore nei log.

**Sequenza operativa:** procedere in ordine numerico rigoroso, senza salti; un fascicolo per run; scegliere il primo issue 3–172 non translation_complete; dopo la sequenza 3–172, effettuare la retro-review degli issue 1–2 secondo RL-10. Ogni unità passa per traduzione, confronto bilingue e revisione monolingue iterativa; prima di certificare il fascicolo l'agente deve inoltre tradurre e verificare tutti i titoli delle storie e installare `issue-localization.js` prima di `reader.js` e `i18n.js` dopo la costruzione dell'interfaccia in ogni `issues/<n>/index.html`; il commit deve includere anche l'indice HTML localizzato; tutte le otto dimensioni devono raggiungere almeno 4/5 senza errori critici. Il revisore è una chiamata distinta. I rilievi possono essere restituiti come testo o oggetti JSON strutturati e vengono normalizzati senza perdere dettagli. Se rileva difetti ma non restituisce una correzione, l'agente formula una richiesta di correzione esplicita; la versione corretta deve poi superare da capo entrambe le revisioni indipendenti. Le pagine che hanno superato entrambe le revisioni si pubblicano a ogni run; metadati, titoli e certificazione solo a fascicolo completo (RL-13). Il commit viene riconciliato con l'ultimo main, senza force-push.

**Workflow e scheduler effettivo:** `.github/workflows/translation-agent.yml` resta il motore batch: mantiene `push` e `workflow_dispatch`, checkout di `main`, concorrenza seriale senza cancellare un run attivo, gate di costo/privacy, allineamento del manifest, planner, checkpoint e commit atomico. Il trigger `schedule` è stato rimosso il 26 dicembre su decisione dell'utente. Il coordinamento è affidato al Worker Cloudflare `cinefex-agent-clock`, con Cron Trigger `*/15 * * * *`; il Worker interroga GitHub e invia `workflow_dispatch` solo se non trova run attive e se dall'ultima run è trascorso l'intervallo minimo di 55 minuti. La riserva `translation-agent-reserve.yml` controlla ogni 30 minuti (GitHub può saltare molti controlli) e avvia l'agente solo dopo due ore di silenzio. Il Worker non chiama Gemini e non conserva la chiave Gemini: il secret `GEMINI_API_KEY` resta esclusivamente in GitHub Actions. Il cooldown persistente Gemini viene controllato prima di ogni chiamata e prevale su qualsiasi dispatch, anche manuale. Il workflow read-only `translation-agent-dry-run.yml` resta separato. Nessun provider Copilot, Cloudflare Workers AI o Hy-MT3 è autorizzato per la traduzione.

**Checkpoint e ripresa:** il workflow ripristina una cache Actions con chiave univoca per run e prefisso stabile RD-14, quindi salva esplicitamente lo stato con `if: always()` anche quando traduzione/revisione terminano per quota o errore provider. L'executor salva atomicamente ogni gruppo editoriale completato dentro una pagina, la pagina tradotta in attesa di revisione, ogni pagina revisionata e i singoli blocchi di metadati; conserva anche lo stato della revisione dei metadati. I checkpoint contengono candidati italiani, stati, impronte SHA-256 delle fonti, schede degli articoli e difetti segnalati dal revisore (questi ultimi due possono citare parole della fonte): nessun prompt, articolo sorgente intero o secret. Al run successivo vengono validati contro le fonti correnti e ripresi senza ripetere le unità già completate. Dopo il commit atomico dell'intero fascicolo, la directory viene svuotata prima del salvataggio della cache. Nessun checkpoint viene pubblicato in `main`. Dal 26 dicembre si salvano anche la scheda dell'articolo (parte per parte se è lungo), le parti di un gruppo diviso, la revisione a metà con il testo corretto e i difetti trovati, e le riparazioni. Il manifest conserva in `reviewed_pages` l'impronta delle pagine pubblicate e certificate, così non si ripetono neppure se la cache sparisce; il campo viene tolto a fascicolo completo.

**Stato al 2 gennaio 2027:** issue 3–9 con `translation_complete: true`; issue 10 con la pagina 53 in sospeso; issue 11 da iniziare.
- **Passaggio automatico dimostrato:** la run #175 del Worker ha completato l'issue 5 e la successiva, #176, sempre del Worker, ha iniziato il 6 senza interventi.
- **Limite gratuito:** la run #186 si è fermata per un 429 dopo aver pubblicato 2 pagine dell'issue 7. La ripresa dopo l'attesa è automatica.

**Chiusura:** RD-14 riguarda l'avvio e il collaudo dell'agente, non le 172 traduzioni, che proseguono con RD-05 e RD-07. I controlli su avvio automatico, ripresa dopo un'interruzione, completamento di un fascicolo e passaggio al successivo sono superati. Dopo l'approvazione dell'utente si rimuovono scheda e riga di riepilogo e il codice diventa RITIRATO.

**Fatto quando:**
- [ ] L'utente approva la chiusura (Gate F).

### RD-07 · Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti

**Stato:** IN CORSO · **Priorità:** 🟠 MEDIA · **Quando:** dopo RD-05, in sequenza e un fascicolo alla volta · **Fascicoli:** 11–172.

La fonte da usare dipende dalla tipologia effettivamente dichiarata in ciascun `issues/<n>/reading.js`; non uniformare i fascicoli né dedurre la fonte dal solo intervallo numerico.

- **Fascicoli 11–40:** usare esclusivamente il testo già ricostruito nel fork secondo RL-09. Non cercare fonti native ReadingView e non eseguire nuovo OCR.
- **Fascicoli 41–126:** usare i ReadingView HTML nativi in formato ordinario, dichiarati nei rispettivi `reading.js`, caricati localmente e verificati rispetto a `sourceBytes` e `sourceCrc`.
- **Fascicoli 127–172:** verificare fascicolo per fascicolo i ReadingView nativi in formato `interactive` e la loro effettiva compatibilità come fonte editoriale. I metadati non sono necessariamente omogenei in tutto l'intervallo: per esempio, l'issue 172 dichiara il formato speciale `mank`, non `interactive`. Per ogni formato speciale verificare struttura, contenuto testuale, didascalie e possibilità di confronto integrale prima di autorizzarne l'uso come fonte. Se una fonte interactive o speciale non è adeguata o non è verificabile, sospendere quel fascicolo e segnalarlo; non sostituirla con OCR, scansioni o fonti non dichiarate.

Applicare a tutti i fascicoli la procedura editoriale standard formalizzata in `AGENTS.md`, mantenendo distinta la modalità di acquisizione della fonte. Procedere sempre un fascicolo alla volta.

**Fatto quando**
- [ ] Per ogni fascicolo 11–172 è identificata e verificata la fonte autorizzata in base ai metadati effettivi del relativo `reading.js`.
- [ ] Per gli issue 11–40 sono usati esclusivamente i testi già ricostruiti nel fork, con mapping, patch e associazioni esistenti.
- [ ] Per gli issue 41–126 i ReadingView HTML nativi ordinari sono verificati e usati integralmente come fonte.
- [ ] Per gli issue 127–172 è completata la verifica individuale dei formati `interactive` e speciali, incluso `mank` dove presente; nessun formato è considerato idoneo per semplice appartenenza all'intervallo.
- [ ] Tradotti integralmente i contenuti editoriali e tutte le didascalie della fonte autorizzata, senza omissioni.
- [ ] Applicati mapping e patch necessari, mantenendo ordine, paragrafi e associazioni alle figure.
- [ ] Superati i controlli statici e programmatici.
- [ ] Superata l'autovalutazione editoriale iterativa e i controlli statici/programmatici per ogni fascicolo; la verifica browser resta separata e non blocca l'avanzamento.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

## PROSSIMO

### RD-13 · Download globale manuale e cache locale di immagini e font Archive.org

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** quando l'utente può fare le prove; non blocca le traduzioni · **Ambito:** immagini e font remoti dei fascicoli 1–172; video esclusi · **Dipendenze:** nessuna.

**Motivo:** Archive.org è lento. La cache conserva sul dispositivo le immagini già scaricate.

**Situazione:** sviluppo e audit di integrità conclusi, versione pubblicata su tutto il Reader (loader `v=12`), opzioni spente per default. Prove del prototipo superate su PC, Lenovo e Pixel. Mancano le prove della versione di produzione. Il prototipo resta conservato e separato (RL-30).

**Documenti:** [specifiche](docs/RD-13-SPECIFICHE.md) · [piano delle prove](diagnostics/rd13/MANUAL_TEST_PLAN.md).

**Limite noto:** con due schede aperte, la lettura nella seconda non ferma subito il download della prima; le immagini arrivano comunque da Archive.org.

**Fatto quando**
- [ ] L'utente ha eseguito la verifica breve della versione di produzione su PC, Lenovo e Pixel.
- [ ] La stessa sessione conferma la regola del 27 dicembre: con almeno un'opzione attiva, anche solo le copertine, ogni immagine scaricata resta salvata.
- [ ] I tempi misurati mostrano in modo ripetibile che la cache è più veloce, senza regressioni (pilota prestazionale, RL-29).

### RD-15 · Implementazione modalità offline

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** dopo la definizione dell'architettura e del piano di compatibilità; coordinare con RD-13 senza dipendenze operative né condivisione di codice/cache · **Ambito:** PWA Cinefex Reader su GitHub Pages, home, catalogo, ricerca/navigazione, UI EN/IT, testi e font dei fascicoli 1–172, contenuti e media locali o già scaricati · **Dipendenze:** HTTPS e Service Worker con scope radice; Cache API/IndexedDB per shell, testi e font; verifica permessi File System Access API; budget storage e rollback compatibile con worker già installati.

**Stato attuale:** estesa a tutto il Reader il 2 gennaio 2027 su richiesta dell'utente, con 238 MB sul dispositivo (circa 55 da scaricare). `scripts/offline/build_offline.py` prepara alla pubblicazione 179 pacchetti da 4 MB al massimo; `assets/js/offline.js` li scarica uno alla volta e `offline-sw.js` risponde solo quando manca la rete. Ogni parte è utilizzabile appena arriva. Provata in Chromium senza rete: home, Sfoglia, Cerca, fascicoli, ricarica, disattivazione e dati mobili. Mancano le prove su dispositivi reali.

**Verifica preliminare di fattibilità:** la modalità offline è realizzabile senza APK Android o app Windows. Il Service Worker può intercettare navigazioni e richieste e restituire HTML, CSS, JavaScript, dati e risorse conservati con Cache API; IndexedDB può contenere dati strutturati. GitHub Pages HTTPS soddisfa il requisito secure context. Il Service Worker può funzionare anche nella normale scheda browser, senza installazione PWA. La prima preparazione richiede rete; lo storage browser è soggetto a quota/eviction; la cartella locale usa File System Access API e i permessi possono richiedere riconnessione/gesto utente dopo il riavvio. Il Service Worker non può aggirare tali permessi.

**Requisito fondamentale: modalità offline autonoma e due percorsi equivalenti.** RD-15 è una modalità distinta e indipendente da «File locali» e dal download automatico RD-13. Deve funzionare sia quando la cartella locale è configurata sia quando non lo è; non deve richiedere l'attivazione del downloader automatico.
- **Con cartella locale configurata e autorizzata:** shell, interfaccia e navigazione devono funzionare offline; il Reader deve risolvere dalla cartella i contenuti e gli asset che essa contiene, così da consultare tutti i fascicoli effettivamente coperti dalla cartella senza attese di download remoto. La promessa di copertura integrale vale solo se la cartella contiene davvero tutti i file necessari e il browser mantiene il permesso.
- **Senza cartella locale:** shell completa, home, catalogo, ricerca/navigazione, UI EN/IT, tutti i testi dei fascicoli 1–172 in Reading Mode e tutti i font necessari alla resa corretta (font editoriali e dell'interfaccia) devono essere predisposti e disponibili offline tramite RD-15. Immagini e video sono disponibili offline soltanto se sono già stati scaricati tramite i meccanismi esistenti; in caso contrario il testo resta leggibile e il Reader mostra uno stato interno circoscritto alla risorsa media mancante.
- **Con o senza download automatico:** l'offline di shell, testi e font non deve dipendere da RD-13. I download automatici possono restare disattivati; quando sono attivi, continuano a gestire esclusivamente le risorse del proprio perimetro. La disponibilità offline di immagini/video non deve essere dedotta dalla disponibilità dei testi.

**Obiettivo:** dopo una preparazione online, l'utente può chiudere, riaprire e ricaricare la PWA offline senza dinosauro Chrome né pagina standard «Sei offline». Tutti i testi e i font necessari al Reader devono essere disponibili in entrambi i percorsi sopra descritti; cartella locale e media scaricati sono fonti aggiuntive per i rispettivi contenuti, non prerequisiti per l'interfaccia o la lettura testuale.

**Perimetro e separazione da RD-13:**
- RD-15 gestisce shell, navigazioni, HTML, dati editoriali testuali e font necessari al Reader/Reading Mode e alla UI; RD-13 resta responsabile della cache/download progressivo delle immagini e dei font/media remoti nel proprio perimetro attuale. Definire esplicitamente il confine per evitare doppie copie: i font indispensabili a UI e Reading Mode devono comunque essere garantiti dal percorso offline RD-15, senza dipendere dal fatto che RD-13 sia attivo.
- RD-15 non riutilizza database, resolver, scheduler, controlli o stato di RD-13. Non modifica la sezione «File locali», le API pubbliche di `assets/js/local-source.js` o la struttura delle cartelle locali; integrazione tramite moduli separati e rispetto del contratto esistente.
- La cartella locale resta fonte primaria per i file che contiene quando è accessibile. La sua assenza o il permesso pendente non deve impedire l'avvio della shell, la navigazione, i testi o i font offline.
- Tutti i testi dei fascicoli 1–172 e i relativi dati necessari al Reader devono essere inclusi nella preparazione offline RD-15 e avere copertura verificabile. Non dichiarare pronto il dispositivo finché il set testuale/font richiesto non è stato completato e verificato.
- Immagini e video non vengono scaricati automaticamente da RD-15. Senza cartella locale, sono disponibili offline soltanto se già scaricati; Archive.org resta fallback esclusivamente online. Nessuna richiesta remota deve bloccare la navigazione offline.
- In assenza di una risorsa media, mostrare un'indicazione interna per quella risorsa, mantenendo testo, controlli e navigazione pienamente utilizzabili.

**Architettura da valutare e implementare:**
1. Service Worker con scope alla radice Pages, precache versionata della shell minima, pagine di ingresso, CSS/JS, cataloghi, indici, dati testuali, font UI/Reading Mode e fallback interno. Strategie specifiche per shell, contenuti testuali, font e media, senza intercettare o alterare richieste video in streaming.
2. Cache API per documenti e asset HTTP; IndexedDB per dati, metadati, stato di copertura e aggiornamenti atomici. Namespace e versionamento RD-15 separati da RD-13 e dalla cartella locale; evitare copie non necessarie.
3. Preparazione online esplicita: installare/attivare il Service Worker, acquisire l'intero set richiesto di testi e font per tutti i fascicoli 1–172, verificarne integrità e registrare la copertura. Indicare chiaramente quando la preparazione testuale è completa; la preparazione dei media resta separata.
4. Navigazione same-origin offline: intercettare richieste di navigazione, ripristinare HTML/dati testuali e mantenere funzionanti home, catalogo, ricerca/navigazione, Reader e lingua EN/IT sotto il path GitHub Pages `/cinefex-reader-ita/`.
5. Risoluzione contenuti: se la cartella locale è presente e autorizzata, usarla per i contenuti/asset che contiene; se è assente o richiede permesso, non bloccare shell/testi/font e usare i dati testuali RD-15. Non tentare accessi alla cartella senza permesso e non dichiararla connessa se non lo è.
6. Media: senza rete, mostrare immagini/video soltanto se presenti nella cartella locale o nelle cache/download media esistenti. Non introdurre download video o modifiche al percorso video; nessun download media implicito nella preparazione RD-15.
7. Aggiornamento e rollback: versioni atomiche di shell, testi e font; non eliminare la versione funzionante prima che quella nuova sia pronta. Rollback compatibile con worker già installati e pass-through alla rete quando la modalità viene disattivata, senza cancellare dati locali o RD-13.

**Fatto quando**
- [ ] Service Worker registrato e attivo su GitHub Pages HTTPS, scope corretto e nessuna interferenza con RD-13, video o File locali.
- [ ] Preparazione offline completa e verificata per shell, home, catalogo, ricerca/navigazione, UI EN/IT, tutti i testi dei fascicoli 1–172 e tutti i font necessari a interfaccia e Reading Mode.
- [ ] Senza cartella locale e con download automatici disattivati, chiusura/riapertura/ricarica offline: Reader, UI e testi di tutti i fascicoli funzionano in Reading Mode; nessun dinosauro Chrome o schermata generica offline.
- [ ] Con cartella locale completa e permesso valido, tutti i fascicoli e i relativi asset presenti nella cartella si aprono offline senza attese di download remoto; copertura e limiti dei permessi sono dichiarati correttamente.
- [ ] Senza cartella locale, immagini e video sono disponibili offline solo se scaricati in precedenza; gli asset mancanti non compromettono testi o navigazione e producono un messaggio interno circoscritto.
- [ ] RD-15 funziona con RD-13 disattivato e non modifica scheduler, cache, controlli, database o API RD-13/File locali.
- [ ] Aggiornamento online, cache versionata, quote/eviction e recupero da installazione interrotta verificati.
- [ ] Rollback verificato su client con Service Worker già installato, ripristino percorso legacy senza cancellare dati locali o RD-13.
- [ ] Prova senza rete ripetuta dall'utente, anche nel prototipo: la prima, il 27 dicembre, lasciava vuote le copertine dopo la ricarica (corretto in `8106155a`).
- [ ] Compatibilità verificata su PC, Lenovo TB-8705F e Pixel 10a secondo RL-30; nessuna regressione nel Reader online.

### RD-12 · Progettare e realizzare un MCP remoto multipiattaforma su fonti editoriali ufficiali

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** dopo le priorità di traduzione RD-03, RD-05 e RD-07; il gate delle fonti è già superato · **Ambito:** ReadingView HTML nativi disponibili nel fork e testi editoriali già ricostruiti per gli issue 11–40 · **Dipende da:** priorità operative di traduzione; gate delle fonti completato.

L'MCP dovrà interrogare esclusivamente il materiale editoriale autorizzato già presente nel fork: (1) i file HTML nativi ReadingView dichiarati nei rispettivi `issues/<n>/reading.js`, caricati in `issues/<n>/assets/` e verificati; (2) per gli issue 11–40, i testi editoriali già ricostruiti e disponibili nel fork secondo RL-09. Non usare altri indici testuali generici come fonte sostitutiva, né testi derivati da OCR, scansioni, immagini, trascrizioni automatiche, repository esterni o fonti non dichiarate. Il gate di disponibilità delle fonti riportato sotto è stato superato. La progettazione tecnica e la generazione del corpus potranno iniziare quando RD-12 raggiungerà la propria priorità operativa.

La funzione prevista da RD-12 è un servizio MCP remoto esterno al sito, non una funzione conversazionale integrata nella barra di ricerca (obiettivo distinto di RD-11). Il connettore dovrà funzionare da remoto, senza richiedere l'avvio di un server sul computer dell'utente, ed essere compatibile con ChatGPT e Claude sulle superfici effettivamente supportate. Un'unica implementazione MCP read-only, con endpoint HTTPS stabile e trasporto remoto standard, dovrà offrire ricerca e recupero di articoli, pagine e metadati. L'utente potrà formulare domande in italiano o inglese; il client potrà tradurre/espandere la query, ma le prove restituite dovranno sempre provenire dal corpus autorizzato e riportare fascicolo, articolo, pagina, lingua, estratto e link Reader verificabile.

**Gate delle fonti — superato**
- [x] Tutti i file HTML nativi previsti da `READINGVIEW_SOURCES.md` e dai rispettivi `reading.js` sono caricati nei percorsi locali previsti.
- [x] Byte length e CRC32 di tutti i file nativi sono conformi ai metadati `sourceBytes` e `sourceCrc`: audit 1–172 concluso con 505/505 record conformi.
- [x] L'utente ha verificato nell'app Reader l'apertura delle fonti native e ha confermato di non aver rilevato link corrotti.
- [x] L'utente ha verificato nel Reader i testi degli issue 11–40: risultano disponibili e leggibili; test umano superato.
- Il gate è completato. Se durante la successiva costruzione del corpus emerge una discrepanza concreta di fonte o associazione, sospendere l'inclusione del record interessato e verificarlo prima di procedere.

**Piano di attuazione, da avviare secondo la sequenza operativa della roadmap**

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
- I dettagli di implementazione qui elencati sono preliminari: quando RD-12 sarà avviata, trasferire i contratti tecnici stabili in una guida dedicata, senza duplicare le regole di AGENTS. Il perimetro del corpus è chiuso alle due categorie di fonti indicate: ReadingView HTML nativi locali verificati e testi editoriali già presenti nel fork per gli issue 11–40.
- È vietato creare o usare un corpus analizzato tramite OCR, anche se il risultato è già presente in un indice o in un file intermedio.
- Nessun recupero automatico di ReadingView: il caricamento resta manuale secondo RL-07.
- Nessun contenuto italiano verrà aggiunto automaticamente al corpus: un'eventuale estensione richiederà una decisione esplicita dell'utente.
- Gli strumenti restano read-only; non devono accedere a dati privati o scrivere nel repository.
- Il sito GitHub Pages e la ricerca tradizionale restano indipendenti dal server MCP.

**Fatto quando**
- [ ] È definito e verificabile l'elenco delle sole fonti ammesse, senza dipendenze da contenuti OCR o da indici generici non autorizzati.
- [ ] Il corpus MCP è generato esclusivamente dai ReadingView HTML nativi verificati e dai testi già disponibili degli issue 11–40.
- [ ] Ricerca e quattro strumenti MCP read-only sono implementati e collaudati con MCP Inspector.
- [ ] Hosting remoto HTTPS, pubblicazione versionata, sicurezza, limiti e rollback sono verificati.
- [ ] Connessione ed esecuzione sono collaudate su ChatGPT web e sulle superfici Claude supportate; le limitazioni mobile sono documentate.
- [ ] Gli otto scenari sono superati in italiano e inglese con riferimenti e link Reader verificabili.
- [ ] Copertura, provenienza, aggiornamento, costi e manutenzione sono documentati e l'utente ha valutato positivamente il connettore.

## PIÙ AVANTI

### RD-17 · Valutare un archivio esterno gratuito e privato per immagini, font e video

**Stato:** IN CORSO · **Priorità:** 🟠 MEDIA · **Quando:** verifica di «Includi video», prove su Android e pre-caching a Reader chiuso; il resto dopo il loro esito · **Ambito:** prototipo sui fascicoli 1, 12, 132 e home · **Dipendenze:** archivi privati Cloudflare e Backblaze attivi; RL-29; diritti sui contenuti.

**Motivo:** Archive.org è lento. L'utente vuole un solo archivio in cloud, gratuito, con tutti i file già estratti e i video, come fonte principale al posto di Archive.org.

**Vincoli dell'utente:** costo zero senza possibilità di addebito; archivio privato; immagini con risoluzione e bitrate originali; video compresi e veloci quanto le immagini.

**Stato attuale:** il prototipo è pronto per i file veri dei fascicoli 1, 12 e 132 e delle 172 copertine (720 pacchetti e 26 video, 329 MB), per decisione dell'utente. L'utente li ha preparati con `diagnostics/rd17/private-archive.html` e caricati: ultima versione su Cloudflare alle 00:13 CET del 27 dicembre. Le misure qui sotto sono state fatte con file neutri.

| Parte | Soluzione | Stato |
|---|---|---|
| Immagini e font | Cloudflare Pages gratuito, un pacchetto per pagina | Attivo e veloce su PC; Android da provare |
| Accesso | Codice personale controllato da `_worker.js` | Attivo; senza codice tutto è bloccato |
| Cache e pre-caching | Motore RD-13 adattato; «Pre-caching» sopra la diagnostica, attivabile solo con un'altra opzione | Pubblicati; Reader chiuso da provare su dispositivi reali |
| Video | Backblaze B2 privato, con lo stesso codice | Attivo; velocità superata su PC, Android da provare |

**Velocità su PC Windows, tempo mediano per pagina:** 0,08 s con il codice privato e 0,29 s nella prova precedente senza codice, contro 8,64 s e 6,70 s di Archive.org. Un pacchetto per pagina: più veloce in 25 prove su 25, nessun errore, un picco isolato di 8,23 s.

**Dimensioni:** immagini e font 7,6 GB in 19.010 pacchetti, sotto i 20.000 file del piano gratuito, raggruppando fino a 2 MB le parti della stessa pagina e i file senza pagina (senza raggruppare sarebbero quasi 30.000). I pacchetti grandi sono esclusi, perché il sito ignora le letture parziali (`Range`). Video: 751 file, 7 GB, nei fascicoli 127–172.

**Video su PC, valore mediano di tre misure:** Backblaze privato supera la soglia: avvio 0,64 s e salto avanti 0,51 s (10 MB), 1,04 s e 0,6 s (41 MB). Archive.org non è partito entro 90 s.

**«Includi video»:** opzione separata, valida per il precaricamento dei fascicoli e per il download globale; realizzata nel prototipo per i 26 video del fascicolo 132 e controllata con prove automatiche. L'archivio su Cloudflare è successivo all'ultima modifica del controllo del codice; la regola CORS del bucket Backblaze per `https://espdav.github.io` va confermata con la prova dell'utente.

**Archive.org:** resta come riserva, per decisione dell'utente e secondo RL-29. Si sceglie con il pulsante della fonte e subentra da solo se un file manca nel nuovo archivio.

**Fatto quando:**
- [ ] La prova di velocità delle immagini è eseguita su Lenovo TB-8705F e Pixel 10a e mostra un miglioramento ripetibile, come già su PC.
- [ ] L'archivio privato con codice personale funziona su Lenovo e Pixel e il pre-caching prosegue a Reader chiuso. Blocco senza codice e velocità su PC: verificati.
- [ ] La stessa prova dei video è superata su Lenovo e Pixel.
- [ ] «Includi video» è verificato dall'utente nel browser, con il precaricamento dei fascicoli e con il download globale: download, riproduzione dalla copia salvata e completamento a Reader chiuso.
- [ ] I file veri dei fascicoli 1, 12 e 132 e delle copertine, già caricati, sono verificati dall'utente nel Reader.
- [ ] `private-archive.html`, oggi limitata ai fascicoli 1, 12 e 132, scarica tutti i fascicoli nella stessa cartella dell'utente senza riscaricare i file già corretti (AGENTS, RL-30).
- [ ] `carica-cloudflare.cmd` è verificato dall'utente sul PC con l'archivio dei tre fascicoli. Provato finora con Wrangler reale e un Cloudflare simulato (19.014 file, interruzione e ripresa).
- [ ] Prima dell'estensione l'indice dell'archivio è diviso per fascicolo: per tutti i fascicoli peserebbe 11,8 MB (1,3 compresso) a ogni apertura.
- [ ] Ammissibilità dei video, spazio totale e diritti sui contenuti sono chiariti prima di caricare altri fascicoli.
- [ ] Il prototipo `diagnostics/rd17/prototype.html`, con scelta della fonte, cache e pre-caching a Reader chiuso, è verificato dall'utente nel browser.
- [ ] È chiarita la pausa iniziale di circa 30 secondi del pre-caching a scheda chiusa, vista in Chromium e di causa non accertata, oppure è accettata dall'utente.
- [ ] È verificato se un gruppo di pre-caching può avviare il successivo a Reader chiuso e quanto può essere grande un gruppo.
- [ ] L'utente approva o rifiuta l'estensione a tutto il Reader.

### RD-19 · Verifiche dell'utente nel Reader e passaggi finali delle traduzioni

**Stato:** IN CORSO · **Priorità:** 🟡 BASSA · **Quando:** le verifiche quando l'utente vuole, senza fermare l'agente (RL-12); i passaggi finali dopo il fascicolo 172 · **Ambito:** fascicoli 1–172 · **Dipendenze:** traduzione dei rispettivi fascicoli.

**Motivo:** RD-05 e RD-07 si chiudono da sole quando i fascicoli sono tradotti; verifiche e passaggi finali vengono dopo e altrimenti nessuna scheda li seguirebbe.

**Situazione al 2 gennaio 2027:** fascicoli 1–7 verificati; 8 e 9 tradotti e da verificare.

**Fatto quando**
- [ ] L'utente ha verificato nel Reader ogni fascicolo tradotto, che risulta `verified: true` nel manifest.
- [ ] Prima della retro-review dei fascicoli 1 e 2 (RL-10) è risolta la differenza tra i loro record e la struttura attuale delle fonti: 5 pagine del fascicolo 1 e 15 del 2 oggi la fermerebbero. Non tocca i fascicoli 3–172.
- [ ] Dopo il fascicolo 172 l'agente ha ritentato le eventuali pagine e i titoli rimasti in `pending_pages` e `pending_titles` (RL-13).
- [ ] Dopo il fascicolo 172 l'agente ha riesaminato gli issue 1 e 2 (RL-10); se cambia un testo serve una nuova verifica dell'utente.

### RD-20 · Semplificare il caching con «Leggere senza internet»

**Stato:** IN CORSO · **Priorità:** 🟠 MEDIA · **Quando:** prova dell'utente, poi decisione sull'estensione · **Ambito:** prototipo `?rd20-prototype=1` su home e fascicoli 1, 12 e 132 · **Dipendenze:** modalità offline (RD-15); motore e archivio privato di RD-17.

**Motivo:** nel prototipo RD-17 i comandi sono 12 e dipendono l'uno dall'altro, non si capisce cosa avviene in background e il limite predefinito di 6 GB impedisce di completare il catalogo, che ne pesa 7,6.

**Stato attuale:** realizzato in `diagnostics/rd20`, pagina di ingresso `prototype.html`. Il motore è una copia di quello di RD-17, così le due prove restano confrontabili. I comandi sono 6; regole in AGENTS, RL-30. Provato in Chromium con un archivio simulato: scelte, pausa, «Libera spazio», fonte Archive.org e nessuna modifica ai dati di RD-17.

**Fatto quando:**
- [ ] L'utente prova su PC, Pixel e Lenovo le tre scelte, la pausa, «Libera spazio» e la chiarezza della frase di stato.
- [ ] Download a Reader chiuso e «Anche i video» funzionano con l'archivio vero.
- [ ] L'utente approva o rifiuta l'estensione al Reader normale.
- [ ] Prima dell'estensione: convertire le scelte già fatte nel Reader, portare il limite dei video oltre 2 GB (in tutto sono 7) e rivedere quello di 8 GB per le immagini.

### RD-18 · Mostrare nel Reader le traduzioni dei fascicoli 127–172

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** prima che l'agente arrivi al fascicolo 127 · **Ambito:** articoli `interactive` (127–172) e `mank` (172) · **Dipendenze:** nessuna.

**Motivo:** l'agente sa tradurre questi articoli, ma `interactive-content.js` e la parte `mank` di `reader-content.js` non leggono i testi italiani: resterebbero in inglese anche a traduzione finita.

**Fatto quando**
- [ ] Paragrafi, crediti e didascalie italiani compaiono al posto giusto, una sola volta.
- [ ] La modalità inglese resta identica.
- [ ] La verifica in un browser reale copre almeno un fascicolo per formato.

### RD-16 · Estendere la cache locale ai video

**Stato:** DA FARE · **Priorità:** ⚪ MINIMA · **Quando:** dopo la chiusura di RD-13 e le prove di RD-17 · **Ambito:** video e relativi poster dei fascicoli 1–172 · **Dipendenze:** RD-13; esito di «Includi video» nel prototipo RD-17.

**Motivo:** nel Reader normale la cache copre soltanto immagini e font. Nel prototipo RD-17 i video si salvano già a pezzi, con un limite separato di 2 GB; resta da portare la soluzione nel Reader se le prove riescono. Valgono RL-29 e RL-30.

**Fatto quando**
- [ ] Le prove di «Includi video» nel prototipo sono superate (RD-17).
- [ ] La stessa opzione è disponibile nel Reader per tutti i video dei fascicoli 127–172.
- [ ] Riproduzione, avanzamento, offline e fallback verificati su PC, Lenovo TB-8705F e Pixel 10a, senza regressioni di RD-13 e File locali.

### RD-11 · Valutare una ricerca conversazionale assistita da LLM integrata nel sito

**Stato:** DA FARE · **Priorità:** ⚪ MINIMA · **Quando:** idea futura, senza bloccare traduzioni, Reader View o ricerca attuale · **Ambito:** ricerca intelligente bilingue del catalogo, compatibile con GitHub Pages.

Questa attività riguarda una funzione conversazionale integrata nel sito Cinefex Reader. È distinta da RD-12, che riguarda un servizio MCP remoto destinato a client AI esterni. Valutare il collegamento dell'intero corpus Cinefex disponibile nel repository a un modello linguistico gratuito (ad esempio Gemini tramite API e relativo piano gratuito, nei limiti effettivi del servizio). L'obiettivo è trasformare la barra di ricerca in un'interfaccia conversazionale capace di interpretare domande in linguaggio naturale e restituire risultati verificabili, non sostituire l'indice testuale né alterare la ricerca tradizionale.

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

## Registro permanente dei codici RD

Questo registro conserva esclusivamente gli identificatori assegnati e il loro stato. Non è una cronologia né una raccolta di schede concluse: le motivazioni e gli esiti delle attività completate restano nel CHANGELOG. Le righe ritirate non si eliminano mai e non autorizzano il riutilizzo del codice.

| Codice | Stato |
|---|---|
| RD-01 | RITIRATO |
| RD-02 | RITIRATO |
| RD-03 | RITIRATO |
| RD-04 | RITIRATO |
| RD-05 | RITIRATO |
| RD-06 | RITIRATO |
| RD-07 | ATTIVO |
| RD-08 | RITIRATO |
| RD-09 | RITIRATO |
| RD-10 | RITIRATO |
| RD-11 | ATTIVO |
| RD-12 | ATTIVO |
| RD-13 | ATTIVO |
| RD-14 | ATTIVO |
| RD-15 | ATTIVO |
| RD-16 | ATTIVO |
| RD-17 | ATTIVO |
| RD-18 | ATTIVO |
| RD-19 | ATTIVO |
| RD-20 | ATTIVO |
