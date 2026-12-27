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
| RD-14 | Attivare, collaudare e approvare l'agente progressivo Gemini 3.5 Flash-Lite | IN CORSO | 🟣 MASSIMA | fino al superamento dei gate di approvazione e alla chiusura documentata | Worker Cloudflare, GitHub Actions e pipeline traduttiva 1–172 | Free Tier Gemini senza billing; checkpoint issue 4; test scheduler, continuità e selezione issue 5 |
| RD-05 | Tradurre i fascicoli 4–10 | IN CORSO | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| **PROSSIMO** | | | | | | |
| RD-13 | Download globale manuale e cache locale di immagini/font con priorità dinamica della pagina letta e rollout progressivo | IN CORSO | 🔴 ALTA | sviluppo in parallelo a RD-14 e alle traduzioni; non costituisce un blocco editoriale | Reader/PWA, issue 1–172; video esclusi (RD-16) | Runtime di produzione pubblicato; restano verifica breve e pilota sui dispositivi |
| RD-15 | Implementare modalità offline autonoma: shell, testi e font sempre disponibili; media da cartella locale o download | IN CORSO | 🔴 ALTA | verifica del prototipo da parte dell'utente, poi estensione | PWA, UI, testi e font dei fascicoli 1–172, media locali/scaricati | Service Worker HTTPS, Cache API/IndexedDB, permessi cartella locale, budget storage e rollback |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |

| RD-17 | Valutare un archivio esterno gratuito e privato per immagini, font e video | IN CORSO | 🟠 MEDIA | Verifica di «Includi video», prove su Android e pre-caching a Reader chiuso; il resto dopo il loro esito | Prototipo: fascicoli 1, 12, 132 e home | Archivi privati Cloudflare e Backblaze attivi; costo zero (RL-29); diritti sui contenuti |
| RD-18 | Mostrare nel Reader le traduzioni dei fascicoli 127–172 | DA FARE | 🔴 ALTA | Prima che l'agente arrivi al fascicolo 127 | 127–172, formati `interactive` e `mank` | Nessuna |
| RD-16 | Estendere la cache locale ai video | DA FARE | ⚪ MINIMA | Upgrade futuro, dopo la chiusura di RD-13 | Video e relativi poster dei fascicoli 1–172 | RD-13 completata; inventario e limiti di spazio/RAM da definire |
| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO

### RD-14 · Attivare l'agente gratuito Gemini per la traduzione progressiva dei 172 fascicoli

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** dopo la configurazione del secret GEMINI_API_KEY e il superamento del prima traduzione reale e revisione indipendente superate; successivamente a ogni push autorizzato su main e con risveglio orario governato dal cooldown Gemini e dal reset delle quote RPD · **Ambito:** orchestrazione GitHub Actions, traduzioni italiane e metadati dei fascicoli 1–172 · **Dipendenze:** Gemini Developer API Free Tier, secret Actions, gate CINEFEX_TRANSLATION_LIVE_ENABLED=true e variabili GEMINI_ZERO_COST_CONFIRMED=true/GEMINI_PRIVACY_CONFIRMED=true. Il primo elemento editoriale e la sua revisione indipendente costituiscono il gate live. RD-13 resta indipendente.

**Motore autorizzato:** Gemini 3.5 Flash-Lite, ID gemini-3.5-flash-lite, chiamato soltanto dal backend batch GitHub Actions tramite l'endpoint stateless Interactions API (`/v1beta/interactions`, `store:false`, `thinking_level=minimal`), con trasporto OpenAI-compatible Gemini (`/v1beta/openai/chat/completions`) come percorso alternativo sullo stesso modello, stessa chiave e stesso Free Tier. In caso di HTTP 503 il client prova entrambi i trasporti e applica un recupero limitato a quattro richieste complessive, con backoff crescente; non cambia modello, provider o tier. Il sito Pages continua a pubblicare contenuti statici e non espone API, chiavi o invocazioni Gemini agli utenti.

**Costo e quote:** costo massimo 0 €. Il progetto Google associato alla chiave deve essere Free Tier senza Cloud Billing, prepagamenti, crediti, servizi a pagamento o overage. Non aggiungere carte o metodi di pagamento. Le richieste sono seriali, distanziate di almeno 4,1 secondi e limitate a 300 per processo; i limiti ufficiali del Free Tier prevalgono sempre e possono cambiare. HTTP 429/403, 5xx diversi da 503, quota, rete, risposta malformata o secret mancante arrestano il run senza ulteriori chiamate. Per il solo HTTP 503 è autorizzato un recupero limitato sui due trasporti ufficiali Gemini dello stesso modello, con massimo quattro tentativi complessivi e backoff 4,1/8,2/12,3 secondi; nessun provider o tier alternativo. Il job non passa mai a un tier a pagamento. L'uso EEA segue le condizioni dati dei servizi a pagamento anche per la quota gratuita: inviare esclusivamente fonti editoriali pubbliche autorizzate, mai dati personali, sensibili o riservati. Nessun prompt, sorgente, traduzione o output del revisore nei log.

**Sequenza operativa:** procedere in ordine numerico rigoroso, senza salti; un fascicolo per run; scegliere il primo issue 3–172 non translation_complete; dopo la sequenza 3–172, effettuare la retro-review degli issue 1–2 secondo RL-10. Ogni unità passa per traduzione, confronto bilingue e revisione monolingue iterativa; prima di certificare il fascicolo l'agente deve inoltre tradurre e verificare tutti i titoli delle storie e installare `issue-localization.js` prima di `reader.js` e `i18n.js` dopo la costruzione dell'interfaccia in ogni `issues/<n>/index.html`; il commit deve includere anche l'indice HTML localizzato; tutte le otto dimensioni devono raggiungere almeno 4/5 senza errori critici. Il revisore è una chiamata distinta. I rilievi possono essere restituiti come testo o oggetti JSON strutturati e vengono normalizzati senza perdere dettagli. Se rileva difetti ma non restituisce una correzione, l'agente formula una richiesta di correzione esplicita; la versione corretta deve poi superare da capo entrambe le revisioni indipendenti. Nessuna modifica editoriale viene pubblicata prima del completamento dell'intero fascicolo e dei controlli automatici. Il commit resta atomico e viene riconciliato con l'ultimo main, senza force-push. Se il run si arresta prima del commit, nessuna nuova traduzione viene pubblicata e il fascicolo viene ripreso al run successivo.

**Workflow e scheduler effettivo:** `.github/workflows/translation-agent.yml` resta il motore batch: mantiene `push` e `workflow_dispatch`, checkout di `main`, concorrenza seriale senza cancellare un run attivo, gate di costo/privacy, preflight, audit, planner, checkpoint e commit atomico. Il trigger `schedule` è stato rimosso il 26 dicembre su decisione dell'utente. Il coordinamento è affidato al Worker Cloudflare `cinefex-agent-clock`, con Cron Trigger `*/15 * * * *`; il Worker interroga GitHub e invia `workflow_dispatch` solo se non trova run attive e se dall'ultima run è trascorso l'intervallo minimo di 55 minuti. La riserva `translation-agent-reserve.yml` controlla ogni 30 minuti (GitHub può saltare molti controlli) e avvia l'agente solo dopo due ore di silenzio. Il Worker non chiama Gemini e non conserva la chiave Gemini: il secret `GEMINI_API_KEY` resta esclusivamente in GitHub Actions. Le invocazioni Cloudflare osservate il 25 dicembre alle 19:00, 19:15, 19:30, 19:45 e 20:00 CET dimostrano la regolarità iniziale del Cron; le run #62 e #63 dimostrano due dispatch accettate da GitHub. Non dimostrano ancora, da sole, tutti i comportamenti anti-duplicato né il completamento della traduzione. Il cooldown persistente Gemini viene controllato prima di ogni chiamata e prevale su qualsiasi dispatch, anche manuale. Il workflow read-only `translation-agent-dry-run.yml` resta separato. Nessun provider Copilot, Cloudflare Workers AI o Hy-MT3 è autorizzato per la traduzione.

**Checkpoint e ripresa:** il workflow ripristina una cache Actions con chiave univoca per run e prefisso stabile RD-14, quindi salva esplicitamente lo stato con `if: always()` anche quando traduzione/revisione terminano per quota o errore provider. L'executor salva atomicamente ogni gruppo editoriale completato dentro una pagina, la pagina tradotta in attesa di revisione, ogni pagina revisionata e i singoli blocchi di metadati; conserva anche lo stato della revisione dei metadati. I checkpoint contengono candidati italiani, stati, impronte SHA-256 delle fonti, schede degli articoli e difetti segnalati dal revisore (questi ultimi due possono citare parole della fonte): nessun prompt, articolo sorgente intero o secret. Al run successivo vengono validati contro le fonti correnti e ripresi senza ripetere le unità già completate. Dopo il commit atomico dell'intero fascicolo, la directory viene svuotata prima del salvataggio della cache. Nessun checkpoint viene pubblicato in `main`. Dal 26 dicembre si salvano anche la scheda dell'articolo (parte per parte se è lungo), le parti di un gruppo diviso, la revisione a metà con il testo corretto e i difetti trovati, e le riparazioni. Il manifest conserva in `reviewed_pages` l'impronta delle pagine pubblicate e certificate, così non si ripetono neppure se la cache sparisce; il campo viene tolto a fascicolo completo.

**Stato al 26 dicembre 2026, 15:16 CET:** secret e gate Gemini configurati; issue 3 tradotta, revisionata e pubblicata.
- **Issue 4: in corso, 26 pagine su 39 pubblicate** alle 17:17 del 26 dicembre (run #146), tutte certificate con la scheda dell'articolo. La run si è fermata a pagina 49 per una correzione del revisore con struttura diversa.
- **Traduzione ripresa, non completata:** nessun blocco di quota. La run delle 14:47 si è fermata a pagina 33 (elenco di nomi su più righe, corretto); quella delle 15:02 l'ha superata e si è fermata alle 15:07 nella revisione, perché gli a capo della correzione non erano codificati nel JSON. Anche questo è corretto. La run delle 15:13 ha tradotto un'altra parte e si è fermata perché il revisore segnalava difetti senza correggerli: ora la correzione passa al traduttore e viene rivalutata; esito da verificare nella prima run dopo la pubblicazione.
- **Worker Cloudflare attivo:** lo screenshot dell'utente mostra invocazioni ogni 15 minuti dalle 19:00 del 25 alle 04:30 del 26 dicembre. Dispatch confermate: #62, #63 e #64 (19:00, 20:00, 21:00). In seguito gli avvii causati dai push hanno mantenuto l'intervallo sotto i 55 minuti e il Worker non ha inviato altre dispatch.
- **Backoff corretto** (commit `8f9ea101`): i 429 non classificabili attendono 1/2/4/8/11 ore; le attese indicate da Google non vengono moltiplicate.

**Blocchi definitivi, verifica del 26 dicembre:** la simulazione senza modello dei fascicoli 4–172 ora arriva in fondo a tutti i 169; `test_translation_blocks.py` rilegge tutte le fonti a ogni run. Decisioni ed esiti:
- **Fascicoli 55, 70 e 113:** risolto. L'utente ha autorizzato il testo già ricostruito per i loro quattro articoli: i file nativi trovati sono vuoti o difettosi (RL-09).
- **Pagina che non supera mai le revisioni:** risolto. Dopo 5 run resta in sospeso e l'agente prosegue, come deciso dall'utente (RL-13).
- **Issue 4, pagine 20 e 33:** risolto. Rifatte dalla run #155, che ha completato l'issue.

**Piano di verifica, approvazione e chiusura RD-14:** RD-14 è una task infrastrutturale di attivazione/collaudo, non il contenitore delle 172 traduzioni. Sarà chiusa soltanto quando l'agente dimostra continuità, correttezza editoriale e passaggio automatico al fascicolo successivo. Le verifiche si svolgono in quest'ordine:

1. **Gate A — scheduler Cloudflare e anti-duplicazione.** Verificare almeno tre invocazioni `scheduled` consecutive ai tick di 15 minuti, con log leggibili e senza errori. Tra gli esiti devono essere dimostrati gli skip per run attiva e/o run troppo recente (`SKIP_ACTIVE_RUN` / `SKIP_RECENT_RUN`) e una dispatch accettata quando la soglia di 55 minuti è superata. Verificare che non partano run sovrapposte o dispatch duplicate e che le run GitHub risultino `workflow_dispatch`. **Superato il 26 dicembre** sullo storico delle run: 9 dispatch (#62–#64, #125–#129, #131), sempre al primo tick utile oltre i 55 minuti e mai sovrapposte; dopo la run `schedule` #130 (10:47 CET) il Worker ha saltato il tick delle 11:30 e avviato #131 alle 11:45. I log interni del Worker non sono stati letti.
2. **Gate B — ripresa live di issue 4.** Al primo dispatch consentito dal cooldown, verificare che il cooldown dia esito pronto, che preflight/test/audit/planner passino e che l'executor riprenda dal checkpoint senza rigenerare unità già completate. Una risposta Gemini valida deve essere ottenuta sul modello autorizzato e sul Free Tier; un nuovo 429 deve fermare il run e conservare il checkpoint; possono essere pubblicate soltanto le pagine già revisionate.
3. **Gate C — completamento editoriale issue 4.** Verificare traduzione integrale di articoli, pagine, didascalie, titoli home/sidebar e metadati; confronto bilingue e revisione monolingue indipendenti; tutte le otto dimensioni editoriali almeno 4/5, nessun errore critico; controlli tecnici superati. Il manifest deve riportare `translation_complete:true` per issue 4 e il commit su `main` deve essere atomico e includere dati, metadati, indice localizzato, manifest e aggiornamenti documentali previsti. Nessuna verifica umana/browser aggiuntiva viene introdotta come prerequisito, in conformità a RL-10.
4. **Gate D — continuità e selezione automatica di issue 5.** Dopo il commit issue 4, attendere il successivo risveglio del Worker, senza `workflow_dispatch` manuale. Verificare che il Worker invii la nuova dispatch, che il planner selezioni issue 5 come primo fascicolo eleggibile e che non venga ripresa issue 4 né saltato alcun fascicolo. La selezione deve risultare da report/log tecnico o dal dry-run automatico del workflow; non è necessario completare issue 5 per approvare il passaggio, ma deve essere inequivocabile che sia la prossima unità selezionata.
5. **Gate E — ritiro del cron GitHub obsoleto.** Blocco `schedule` rimosso il 26 dicembre, prima dei gate B–D, su decisione dell'utente. Verificato: il Worker ha avviato la run #145 alle 16:30 CET, dopo la rimozione.
6. **Gate F — approvazione finale e chiusura RD-14.** Dopo una verifica finale di A–E, aggiornare ROADMAP e CHANGELOG nello stesso commit: rimuovere la scheda RD-14 e la sua riga di riepilogo, segnare RD-14 come `RITIRATO` nel registro permanente e registrare il superamento dei gate, il commit di rimozione dello schedule e la conseguenza operativa. Da quel momento RD-14 è completata come attività infrastrutturale; le traduzioni continuano secondo RD-05/RD-07 e il planner, senza mantenere RD-14 aperta per l'intera durata della produzione editoriale.

**Calendario dei controlli concordato (Europe/Rome):**
- **25 dicembre, 21:05 CET — controllo iniziale:** eseguito. Issue 4 ancora `not_started`; #63 ha completato soltanto il gate cooldown; non è stato possibile verificare run successive alla #63.
- **26 dicembre, dopo le 09:05 CET — “Verifica avanzamento agente”:** eseguito. Cooldown scaduto; trovati e corretti tre blocchi (test con data fissa, elenco di nomi, correzione del revisore). Issue 4 non completa.
- **26 dicembre, 15:00 CET — “Verifica passaggio issue 5”:** non superato, issue 4 incompleta.
- **Prossimo controllo — “Verifica avanzamento agente”, circa 15 minuti dopo la pubblicazione delle pagine man mano:** prima pagina leggibile, esito della run, pagine revisionate, eventuale 429. Se la run si ferma, individuare la causa prima del risveglio successivo. “Verifica passaggio issue 5” si ripete appena issue 4 è pubblicata.
- **27 dicembre, 09:00 CET — “Verifica finale RD-14”, solo se i gate precedenti sono superati:** verificare la checklist A–E e, se tutti i requisiti sono dimostrati, chiudere RD-14 con aggiornamento documentale atomico. Se manca anche un solo gate, RD-14 resta IN CORSO e si definisce il successivo controllo sulla base del blocco reale, senza dichiarare una data di completamento presunta.

**Modalità dei controlli:** le verifiche sono avviate dall'utente scrivendo in chat la frase indicata; ChatGPT non invia autonomamente promemoria né avvia controlli tra un messaggio e l'altro. Non sono necessari screenshot quando i dati sono accessibili tramite GitHub/Cloudflare. Gli orari sono appuntamenti di controllo, non garanzie di completamento: il cooldown e le quote Gemini possono spostare i gate successivi.

**Fatto quando:**
- [x] Secret GEMINI_API_KEY presente in Actions senza essere mai esposto.
- [x] Suite test completa, audit fonti, dry-run e verifica Reader View superati.
- [x] Prima unità editoriale reale tradotta e superata dalla revisione indipendente live (issue 3).
- [x] Checkpoint atomici e ripresa locale testati per gruppi editoriali, pagine tradotte, revisioni e metadati dopo interruzioni simulate.
- [x] Ripristino della cache Actions tra due tentativi verificato su 79.746 byte dopo un errore live; la ripresa ha richiesto una sola nuova chiamata e non ha rigenerato le 76 chiamate precedenti.
- [x] Ripresa dopo un HTTP 429 reale verificata end-to-end: 94.202 byte ripristinati nel run successivo, una sola chiamata per riprendere la revisione e nessuna rigenerazione delle traduzioni.
- [x] Primo fascicolo tradotto integralmente, revisionato, controllato e pubblicato con commit atomico; nessun costo o fallback (issue 3, commit 8822f0e6).
- [x] Gate automatico dei metadati: ogni fascicolo deve avere titoli italiani completi e coerenti in home/sidebar; il commit normalizza `issue-localization.js` prima di `reader.js` e `i18n.js` dopo il bootstrap, rimuovendo copie duplicate o fuori ordine. Test unitari e dry-run superati.
- [x] Planner e gate di fase verificati in dry-run: ordine RD-03 → RD-05 → RD-07, issue 3–172 senza salti e retro-review 1–2 soltanto dopo la sequenza prevista. La verifica browser manuale resta separata e non è prerequisito per `translation_complete` secondo RL-10.
- [x] Worker Cloudflare pubblicato con Cron Trigger ogni 15 minuti; invocazioni programmate osservate e tre dispatch GitHub (#62, #63 e #64) confermate.
- [x] Gate A: invocazioni consecutive confermate e nessuna dispatch sovrapposta.
- [ ] Gate B–C: cooldown superato, ripresa checkpoint e completamento integrale/revisionato dell'issue 4 con commit atomico.
- [ ] Gate D: dispatch automatica successiva e selezione inequivocabile dell'issue 5.
- [x] Trigger `schedule` rimosso.
- [x] Gate E: primo avvio del Worker dopo la rimozione (#145).
- [ ] Gate F: chiusura documentale RD-14.

### RD-05 · Tradurre i fascicoli 4–10

**Stato:** IN CORSO · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, in sequenza e un fascicolo alla volta · **Fascicoli:** 4–10.

Tradurre i fascicoli 4–10 utilizzando i ReadingView HTML nativi dichiarati nei rispettivi `issues/<n>/reading.js` e catalogati in `READINGVIEW_SOURCES.md`. Le fonti locali sono già state caricate e sottoposte ai controlli byte/CRC32; prima della traduzione di ciascun articolo verificare che il file locale corrisponda ai metadati e che la fonte sia quella effettivamente dichiarata. Non sostituire le fonti con estrazioni, OCR o trascrizioni da immagini. Applicare il metodo editoriale standard con autovalutazione iterativa formalizzato in `AGENTS.md`; la verifica browser non è un prerequisito per proseguire.

**Fatto quando**
- [ ] Inventariati, per ciascun fascicolo 4–10, tutti gli articoli, i contenuti editoriali e le didascalie presenti nei ReadingView nativi.
- [ ] Verificati i file HTML locali rispetto a `sourceBytes` e `sourceCrc` e usati come fonti primarie.
- [ ] Tradotti integralmente tutti i contenuti editoriali e tutte le didascalie, senza omissioni.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata per ciascun fascicolo.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

## PROSSIMO

### RD-13 · Download globale manuale e cache locale di immagini e font Archive.org

**Piano operativo dei test manuali:** [diagnostics/rd13/MANUAL_TEST_PLAN.md](diagnostics/rd13/MANUAL_TEST_PLAN.md) — procedura consolidata in sei test, riallineata ai gate manuali già registrati il 23 dicembre e a RL-30: priorità/navigazione, copertine, File locali e cancellazione cache, chiusura durante trasferimento, errori/fallback e sessioni Android.

**Esecuzione parallela:** RD-13 riguarda il percorso di immagini/font e lo scheduler/cache del Reader; la traduzione editoriale usa record, mapping e metadati distinti. Le attività possono quindi avanzare contemporaneamente. Mantenere separati i file modificati e non introdurre dipendenze tra il completamento della cache e i commit editoriali.

**Vincolo di integrazione:** non modificare `assets/js/local-source.js`, il database/indice locale o le API di scelta, scansione, riconnessione, lettura e rimozione; collegare RD-13 con moduli separati che osservano soltanto lo stato esposto dal sistema esistente.

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** approvazione utente al rollout globale ricevuta il 26 dicembre 2026; audit dei metadati Archive.org completato. Runtime di produzione implementato per tutti gli issue; pubblicato su `main` il 26 dicembre 2026 e aggiornato fino al loader `v=9`, con audit di integrità concluso. Lo sviluppo è terminato: restano soltanto le prove dell'utente su PC, Lenovo e Pixel, che comprendono il pilota prestazionale. Il prototipo resta isolato e conservato. Il completamento RD-13 non è richiesto per iniziare o proseguire le traduzioni · **Ambito:** immagini e font remoti degli issue 1–172; pilota funzionale issue 1, 12 e 132 · **Dipendenze:** manifest candidato validato strutturalmente; audit Archive.org completato; verifiche CORS e IndexedDB pregresse su desktop e due dispositivi Android.

**Obiettivo:** offrire all'utente il controllo esplicito del download globale di immagini e font, senza interferire con la cartella locale. Se una cartella locale è stata scelta/configurata, anche quando richiede riconnessione dei permessi, il resolver locale ha precedenza assoluta: RD-13 non legge la propria cache, non avvia download globali né on-demand e non esegue eviction. Le risorse mancanti nella cartella locale seguono direttamente il fallback remoto Archive.org. Solo quando non è configurata una cartella locale, la cache di lettura è attiva se **Prefetch è ON** oppure se **Download globale è ON e non è in pausa**. In entrambi i casi il Reader usa i file già salvati e salva il fascicolo aperto, partendo dalla pagina corrente. «Pausa» ferma soltanto il globale: se Prefetch è ON la lettura continua a usare la cache; se è acceso solo il Globale, il Reader torna al percorso predefinito da Archive.org fino a «Riprendi». L'arresto per spazio esaurito non è una pausa: la lettura continua a salvare e a liberare spazio. Con entrambi OFF, RD-13 non consulta né alimenta la cache e il Reader usa Archive.org; le risorse verificate restano conservate. Il download globale parte automaticamente quando il relativo toggle passa da OFF a ON; non parte alla prima visita, all'apertura del Reader, al ritorno online o dopo l'aumento del budget. Un solo pulsante alterna «Pausa» e «Riprendi» senza interrompere la sessione; disattivare il toggle arresta il globale. Un solo scheduler, registro URL e storage coordinano le priorità RD-13 quando il sistema è attivo. Video, poster `local-media` e percorso video legacy sono esclusi.

**Dati già sufficienti per procedere:**
- Manifest candidato: 55.651 immagini + 4 font unici, 55.655 URL e 7.593.418.957 byte, senza deduplicazione per contenuto. Tutte le 172 copertine sono incluse.
- CORS: 12/12 campioni leggibili e conformi su desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Non ripetere il test campione; verificare la gestione degli errori nel prototipo.
- IndexedDB: scrittura/lettura e sopravvivenza dopo chiusura/riapertura confermate su Lenovo e Pixel. `persist()` negato sul Pixel; la cache resta best-effort.
- Quota Storage API stimata disponibile: 10.737.418.240 byte su entrambi; non equivale allo spazio fisico libero. Spazio fisico comunicato: Pixel 10a 32 GB liberi, Lenovo TB-8705F 8,41 GB liberi. Il catalogo lordo richiede circa 7,59 GB: il Lenovo TB-8705F è candidato al bulk globale progressivo soltanto con un budget massimo dedicato di 6 GB (rispetto agli 8,41 GB liberi rilevati, con circa 2,4 GB di margine teorico); il tetto non va trattato come spazio fisico garantito e il downloader deve arrestarsi in sicurezza in caso di quota insufficiente. Il Pixel 10a resta candidato al download globale manuale progressivo, subordinato al pilota e ai controlli runtime. Non richiedere altre misure manuali di RAM/spazio.
- La cartella locale è una sorgente indipendente e preesistente: non riutilizzare il suo handle, indice, cache o resolver come storage RD-13. La presenza di una cartella configurata (anche in attesa di riconnessione dei permessi) disattiva lookup e download RD-13; non cancellare né modificare mai i dati della cartella.
- **Gate locale implementato e coperto da test deterministici di unità:** aggiunto `diagnostics/rd13/local-gate-core.js`, usato dal runtime prima di lookup asset, promozione della coda, fetch, eviction e commit. I test coprono separatamente `connected` e `needsPermission`, verificando che le azioni protette non vengano invocate; un test esegue il resolver effettivo `local-source.js` in un contesto isolato con una risorsa deliberatamente assente dall'indice locale: il resolver restituisce `null`, non invoca `rd13Blob` e lascia al chiamante il caricamento diretto dell'URL originale (`im.src=url`) di Archive.org. Il test strumenta la lettura locale tentata e conta zero chiamate RD-13. Il modulo `assets/js/local-source.js` resta invariato. La selezione della cartella abortisce il trasferimento e l'eventuale transazione LRU attiva, non scrive metadati di sessione nel database RD-13 e impedisce il completamento tardivo dell'eviction; le verifiche di gate sono ripetute dopo le attese prima di eviction e commit. La cartella reale dell'utente contiene tutti gli asset dell'issue 1, quindi la prova manuale di una risorsa assente non è applicabile senza alterare i file: il fallback è verificato qui in modo deterministico, senza modifiche alla cartella. Restano da verificare nel browser la transizione reale durante un trasferimento, il coordinamento multi-scheda durante trasferimenti concorrenti, la cancellazione senza alterare i dati locali e le pagine miste con risorse mancanti.

**Sessione condivisa del prototipo (issue 1, 12 e 132):** il manifest pilota di 1.089 immagini alimenta lo stesso database, scheduler, stato globale e contatore, indipendentemente dal fascicolo aperto. La home e gli issue 1, 12 e 132 caricano lo stesso manifest pilota, il manifest separato delle 172 copertine e lo stesso database; le tre copertine pilota sono deduplicate tra i due manifest. L'unione contiene 1.258 URL distinti, ma il download globale e Prefetch escludono gli asset marcati `home:true`, riservati alla nuova coda esplicita di precaricamento copertine. Il contatore generale «Risorse già scaricate» usa lo stesso insieme unificato di 1.258 URL e include quindi anche le copertine: aumenta dopo ogni trasferimento completato e verificato, senza sommare due volte le tre URL condivise. Il conteggio considera soltanto record completi con URL, tipo, dimensione e CRC32 conformi al manifest; il denominatore è il totale delle risorse uniche, non il solo manifest pilota. Il loader propaga il flag RD-13 nei collegamenti fra home e fascicoli pilota. La navigazione ricostruisce la coda globale sull'intero manifest; durante i passaggi same-tab fra home e fascicoli pilota la sessione resta `running` e riprende automaticamente sulla nuova pagina, senza richiedere Riprendi. Il trasferimento attivo della pagina che viene lasciata è abortito dal cambio di documento e la risorsa incompleta viene riaccodata; completamenti e checkpoint restano conservati. Una chiusura/riapertura della scheda o un crash ripristinano invece la sessione in pausa e richiedono Riprendi. Prefetch promuove soltanto le risorse del fascicolo corrente: lasciando il fascicolo il suo trasferimento attivo viene interrotto, mentre le risorse già completate restano in cache; al ritorno la coda viene ricostruita escludendo le risorse già verificate. La preferenza Prefetch resta persistente in tutte le pagine e lingue, e la priorità Reader resta superiore. La diagnostica espandibile contiene anche il riquadro «Pagina corrente» e mostra in tempo reale le immagini individuate per la pagina corrente, quelle in coda Reader, l'eventuale trasferimento condiviso con Prefetch/Globale e quelle presenti e verificate in cache; il controllo CRC32 avviene automaticamente in lettura, senza pulsante. L'apertura di «Diagnostica download» resta memorizzata nella sessione della stessa scheda e si mantiene passando dalla home ai fascicoli pilota. Con File locali collegato o in attesa permessi non vengono eseguiti lookup né trasferimenti RD-13. Restano da verificare nel browser la navigazione home → issue 1 → home → issue 12 → home → issue 132, la propagazione del flag, la persistenza dello stato globale, la deduplicazione delle copertine e il contatore comune.

**Manifest shardato:** `scripts/rd13/build-sharded-manifests.mjs` genera 11 shard per blocchi di 16 issue, più `shared-assets.json`, `home-covers.json` e `manifest-index.json`. Gli asset condivisi tra blocchi vengono ripetuti solo negli shard necessari e restano identificati dall'URL esatto; i font sono separati, le 172 copertine hanno un file dedicato. Il workflow Pages esegue i test Node dedicati e genera gli shard durante la build, senza committare il catalogo da 55.655 record; la run `51871311156` ha completato build e deploy, con 55.651 immagini, 4 font, 172 copertine e 11 shard. La suite RD-13 `51871311076` ha superato 129/129 test. Il runtime di produzione carica questi blocchi uno alla volta. Il manifest mantiene lo stato candidato.

**Architettura:** IndexedDB per dati e stato, una risorsa per volta, concorrenza 1, commit atomico; nessun Service Worker, OPFS, worker dedicato o infrastruttura aggiuntiva nel primo rilascio. Il resolver usa soltanto record completi e verificati e mantiene sempre il fallback Archive.org. Non modificare `reader.js`, i mapping dei fascicoli o il sistema video.

**Priorità dinamica della pagina letta (nuova implementazione RD-13):**
- Un solo scheduler mantiene quattro livelli rigidi: **Reader pagina corrente → Prefetch del fascicolo corrente → copertine home → Globale**. Fuori dalla lettura dei fascicoli, il livello Prefetch è assente e l'ordine diventa **copertine → Globale**. Il Reader non crea una seconda coda né aumenta la concorrenza: resta un solo asset attivo. Nessuna fairness/burst consente a una coda inferiore di anticipare una superiore ancora non vuota.
- In Modalità Pagina, il bridge RD-13 osserva il cambio pagina e raccoglie gli URL immagine effettivi dal documento della pagina visualizzata (#page), comprese le immagini e gli sfondi remoti. In Reading Mode osserva lo scorrimento del pannello #articleReading, determina il riferimento pagina sotto la posizione di lettura e raccoglie soltanto le immagini associate a quel riferimento; in Fit considera l'immagine della pagina corrente.
- Quando cambia pagina, le risorse della nuova pagina vengono promosse in testa alla coda Reader. Le precedenti escono dal livello Reader e tornano alla coda Prefetch se attiva, al Globale se in esecuzione, oppure vengono rimosse se entrambe le funzioni sono inattive. URL identici, risorse già complete e trasferimenti già attivi non vengono duplicati.
- La coda Reader e quella del fascicolo sono attive quando Prefetch è ON oppure Globale è ON e non in pausa (l'arresto per spazio esaurito non conta come pausa). Altrimenti le richieste vengono ritirate, il flag del resolver viene disabilitato e il Reader usa Archive.org. Le risorse già verificate restano conservate.
- Un trasferimento già in corso viene condiviso se il suo URL entra nella pagina Reader. Se invece è di priorità inferiore e la nuova pagina richiede altre risorse, viene preemptato con AbortController; il trasferimento incompleto torna in testa alla propria coda, senza commit e senza doppioni. Lo slot resta unico. Un abort causato da navigazione, disattivazione, cartella locale o cancellazione cache non va confuso con una preemption e segue la rispettiva regola di ripresa/annullamento.
- La visualizzazione resta indipendente: il Reader carica le immagini attraverso il percorso esistente e non aspetta RD-13. Il prototipo esegue un fetch RD-13 separato per verificare byte/CRC32 e fare il commit; la cache non viene alimentata con dati non verificati del rendering.
- L'integrazione è confinata a diagnostics/rd13/reader-priority-bridge.js, diagnostics/rd13/reader-cache.js, scheduler e caricamento del prototipo issue 1. assets/js/local-source.js, database/indice/API/controlli File locali, reader-info.js, remote-media.js, mapping, URL Archive.org e sistema video restano intoccati. Ogni ingresso alla coda passa dal gate locale esistente; con cartella collegata o permessi pendenti il bridge non può accodare né attivare RD-13.

**Regole di arbitraggio e casi limite RD-13 (specifica aggiornata):**
- Durante la lettura: Reader pagina corrente → Prefetch del solo fascicolo corrente → copertine abilitate e mancanti → Globale se toggle ON e sessione `running`. In home/Browse/Search/altre pagine non-reader: copertine → Globale; il Prefetch del fascicolo lasciato è rimosso dalla coda attiva. Le risorse già completate restano memorizzate.
- Il Prefetch è una coda di fascicolo, non un processo che continua in background: cambio fascicolo o uscita dal Reader invalida il contesto precedente. Rientrando si ricostruisce solo il fascicolo corrente e si saltano i record verificati.
- Le priorità sono strette, non a turni: una coda inferiore non riceve slot finché una coda superiore ha elementi eleggibili. Il Reader può quindi affamare temporaneamente le code bulk; è intenzionale e non va corretto con fairness.
- Preemption: se arriva una richiesta Reader mentre è attivo Prefetch/copertine/Globale su un URL diverso, abortire il fetch inferiore; riaccodare in testa alla coda originaria solo se la relativa preferenza è ancora attiva. Se l'URL attivo coincide con quello Reader, condividere il trasferimento senza abort. Nessun byte incompleto viene committato o conteggiato.
- Coda Reader: Modalità Pagina = tutte le immagini della pagina mostrata; Reading Mode = immagini associate alla pagina originale sotto il punto di lettura, incluse quelle lazy quando diventano disponibili; Fit = immagine della pagina corrente. Non precaricare l'intero articolo.
- Deduplicazione: URL esatto ha una sola identità, una sola coda e un solo trasferimento. Cache verificata = skip; record corrotto/incompleto = non servire, rimuovere dallo stato completed e riscaricare. Risorsa condivisa tra issue o copertina/Reader conta una volta nel totale; i contatori per processo descrivono l'origine del trasferimento, non copie distinte.
- Toggle OFF durante fetch: abortire e scartare l'intento di quella coda, conservando asset già committati. Riattivazione: ricostruire la coda dal manifest e IndexedDB, senza duplicati. Toggle globale OFF elimina l'intento globale; pausa globale blocca solo Globale, non Reader/Prefetch/copertine.
- Cambio lingua non cambia coda, priorità, stato globale o dati. Navigazione full-document abortisce il singolo fetch attivo e la nuova pagina ricostruisce le code; la sessione globale same-tab resta running, mentre chiusura/crash ripristina in pausa.
- Errori transitori di rete/CORS e HTTP 429/5xx: non committare; riaccodare la risorsa nella stessa corsia (Reader, Prefetch, copertine o Globale), mantenere in esecuzione il Globale e riprovare automaticamente con backoff esponenziale limitato (3–60 secondi). L'evento `online` e il ripristino della connessione anticipano il tentativo; un trasferimento riuscito azzera il backoff. Gli altri processi RD-13 non devono essere fermati da un errore isolato in un'altra corsia. Errori non transitori di MIME, size, CRC, IndexedDB o quota restano bloccanti per il trasferimento; se riguardano il Globale, lo mettono in pausa e richiedono ripresa esplicita. Il Reader continua con Archive.org. BUDGET è un limite previsto, non un errore.
- **Immagini mostrate a schermo (decisione utente del 26 dicembre 2026):** il Reader continua a caricarle da solo e gradualmente da Archive.org; la cache riusa la copia del browser (`crossorigin` e `cache: force-cache`), la verifica e la salva subito. Vale con Prefetch e Globale per ogni immagine e con Copertine per le copertine, in home, Esplora, Cerca e fascicoli (corsia `seen`, tra pagina e fascicolo). Fuori dal fascicolo aperto non elimina altri file. Restano possibili doppi download per circa 3.800 immagini usate soltanto come sfondo di pagina. `local-source.js` e `remote-media.js` non vanno modificati per questo scopo.
- **Liberazione dello spazio (decisione utente del 26 dicembre 2026):** soltanto pagina e fascicolo in lettura possono eliminare altri file, sia al limite scelto sia quando è il browser a esaurire lo spazio. Ordine: file di fascicoli mai aperti, poi fascicoli aperti da più tempo, infine copertine e font. Il fascicolo aperto è sempre protetto. Copertine e Globale usano solo lo spazio libero, lo controllano prima di scaricare e altrimenti si fermano senza errore. Fuori dal Reader si elimina soltanto quando l'utente riduce il limite; una riduzione interrotta viene completata alla riapertura. Con tutte le opzioni spente non si elimina mai nulla: una riduzione in sospeso attende che se ne accenda una. Mai modificare File locali.
- Ordine del fascicolo: font, pagina corrente, pagine successive e precedenti per distanza, poi file senza numero di pagina.
- Cartella locale collegata o permessi pendenti: gate assoluto; zero lookup, enqueue, fetch, commit o eviction RD-13. Se diventa attiva durante un trasferimento, abort prima del commit. La rimozione non avvia da sola il Globale.
- Una sola risorsa attiva, anche tra schede tramite lease; se il lease è occupato si attende senza aprire un secondo trasferimento. **Limite ancora da chiudere:** il lease impedisce concorrenza ma non costituisce da solo un arbitro globale della priorità Reader fra schede. Finché non viene implementata e testata la comunicazione della scheda attiva al detentore del lease, non promettere che una lettura in una seconda scheda preempti immediatamente il bulk della prima; il Reader visuale continua comunque via Archive.org.
- Cambio rapido pagina/scroll: sostituire la lista Reader con l'ultimo contesto, invalidare risultati asincroni obsoleti con token e non accodare pagine precedenti. Se una risorsa obsoleta era attiva, abortirla e rimetterla in Prefetch solo se appartiene ancora al fascicolo corrente.
- Risorsa fuori manifest o URL non HTTP(S): non accodare, contare come non tracciata e lasciare il caricamento legacy. Asset sopra 10 MiB o senza streaming: non scaricare in cache.

**Verifiche automatiche RD-13 senza browser automation:** sono presenti nove suite Node.js in `diagnostics/rd13/tests/*.test.cjs`. Coprono scheduler e priorità rigide/preemption, deduplicazione e code, commit atomico/generazioni/quota/LRU, streaming limitato, lease e coordinamento, gate File locali, manifest e 172 copertine, diagnostica e controlli statici d'integrazione del runtime con issue 1/12/132. La suite usa `node:test` e API/stub deterministici: non avvia browser, Chromium, Playwright o Computer Use. Il workflow RD-13 con Node 20, run `51863324916` sul commit `1ac6039eb95e6c57b1093c751d3c4de0eccd8c9e`, ha superato 121/121 test (0 falliti, 0 annullati); il deploy Pages `51863324945` sullo stesso commit è riuscito. La baseline automatica corrente è indicata nel «Fatto quando». Questi test verificano logica e collegamenti del codice, non il rendering reale, IndexedDB/File System Access del browser, la decodifica immagini, l'offline PWA o le transizioni fisiche tra schede/dispositivi. L'arbitraggio della priorità Reader tra schede diverse non è implementato: il lease garantisce lo slot singolo, non la preemption inter-scheda.

**Fondazione per manifest incrementali (26 dicembre 2026):** `diagnostics/rd13/core.js` ora espone `appendAssets(items)`: aggiunge progressivamente nuovi record allo scheduler, deduplica gli URL, unisce le attribuzioni agli issue, rifiuta metadati in conflitto e inserisce gli asset aggiunti nella coda globale già in esecuzione. Tre test dedicati coprono deduplicazione, conflitti e aggiunta durante una sessione attiva; il workflow Node 20 `51868142417` è riuscito. Riguarda il solo prototipo: il runtime di produzione usa un motore proprio.

**Vincolo RAM per Lenovo TB-8705F e Pixel 10a:** una sola risorsa attiva, streaming limitato a 10 MiB per asset, nessuna cache Blob/bitmap RD-13 in RAM; asset oltre soglia o senza streaming restano sul fallback remoto. Il ponte `local-source.js`/`remote-media.js` ora gestisce una URL per messaggio, un solo Blob locale temporaneo alla volta e revoca degli URL dopo il load; i fallback remoti mantengono il caricamento parallelo.

**Prototipo RD-13 multi-fascicolo (validazione manuale completata il 26 dicembre 2026):** la UI RD-13 deve seguire la lingua selezionata dal Reader (`cinefex-language`): inglese nel sito EN e italiano nel sito IT, inclusi stati, messaggi, diagnostica e conferma di cancellazione. Il manifest `diagnostics/rd13/issue-1-manifest.json` contiene 154 immagini uniche (34.471.243 byte) e copre i 90 URL immagine dei due ReadingView nativi; i quattro font condivisi sono attribuiti agli issue 127–172 e non fanno parte del pilota issue 1. `diagnostics/rd13/prototype.html` apre il Reader originale issue 1 con flag isolato; `reader-cache-loader.js` carica i moduli soltanto con quel flag, senza richieste aggiuntive nelle visite normali. `reader-cache.js` collega al Reader reale le preferenze isolate, scheduler, Prefetch opt-in, globale manuale, IndexedDB, trasferimento singolo limitato a 10 MiB, controlli MIME/byte/CRC32, commit atomico, budget, LRU e UI «Spazio di archiviazione». La diagnostica espandibile distingue richieste accodate, selezioni, trasferimenti, risorse già presenti, completamenti verificati, byte, interruzioni, errori e richieste condivise; i contatori persistono tra ricaricamenti e si azzerano con «Cancella cache». Il coordinamento multi-scheda usa lease IndexedDB e notifiche tra schede. `local-source.js`, `reader-info.js`, `remote-media.js`, i tre pulsanti File locali e il percorso video risultano invariati nelle modifiche registrate. Una precedente suite di 58 test era stata superata con harness V8 e polyfill delle API Node mancanti; successivamente sono stati aggiunti test di regressione e diagnostica, non ancora eseguiti in una nuova esecuzione completa. Il risultato 58/58 non certifica quindi il codice attuale. Il runner Node nativo non è stato eseguito. È stata eseguita una sessione manuale browser su PC con Prefetch e download globale controllati sul pilota issue 1; restano aperti i casi end-to-end avanzati indicati nelle fasi e il gate Android. Archive.org resta fonte remota e fallback.

**Estensione del prototipo per tipologie ReadingView differenti (completata):** oltre al pilota issue 1, integrare lo stesso loader RD-13 nell'issue 12 (articoli `indexed`, senza ReadingView HTML nativo) e nell'issue 132 (quattro articoli `interactive`, con HTML nativi locali). Ogni fascicolo usa un manifest autonomo derivato da `ISSUE.localAssets`: solo URL HTTP(S) di immagini con size/CRC validi; esclusi video, poster `local-media` e font. Il runtime ricava l'identificativo da `window.ISSUE.issue`, carica il manifest corrispondente e promuove le richieste Prefetch del fascicolo corrente. Il bridge mantiene la priorità sulla pagina visibile: immagini della pagina in Modalità Pagina/Fit e immagini della pagina originale sotto il punto di lettura in Reading Mode. `reader-content.js` applica i marcatori `data-article-page` e `data-article-anchor` sia ai contenuti `indexed` sia agli `interactive`, quindi il bridge resta esterno e condiviso. L'integrazione aggiunge soltanto il loader alle pagine issue 12 e 132 e non modifica Reader, renderer, dati editoriali o File locali. Manifest: issue 12, 181 immagini; issue 132, 754 immagini.

**Stato deploy e modalità di verifica (23 dicembre 2026):** il deploy corrente è il run Pages 1500 (`51286905841`), commit `8c531b08bd4b083a1282009421e064ebd3426fdc`, concluso `success`. Node 20 ha superato 117/117 test; tutti i passaggi successivi, inclusi controlli traduzioni/Reader View, build indice, upload e deploy, sono riusciti. Il run contiene un solo artefatto `github-pages` (ID `17642926221`, 54.242.261 byte). Non usare Playwright, Chromium o Computer Use. Le prove browser reali e i due gate Android restano manuali; non ripetere CORS e IndexedDB già verificati.

**Regole del controllo manuale globale:**
- Ripetere l'intera verifica funzionale del prototipo sia in modalità inglese sia in modalità italiana, controllando che tutte le etichette, gli stati e i messaggi RD-13 seguano la lingua selezionata senza alterare la UI «File locali».
- Stato iniziale: non avviato. «Prefetch» è disattivato per impostazione iniziale e richiede attivazione esplicita; il download globale richiede sempre un'attivazione del relativo controllo e un'azione esplicita «Avvia».
- Durante il download: «Pausa» sospende la coda globale conservando richieste pendenti e checkpoint; il trasferimento già attivo può completarsi. «Riprendi» continua la stessa coda. Per terminare la sessione si disattiva «Download globale»: il trasferimento globale attivo viene abortito e la coda pendente viene svuotata; gli asset completi restano conservati. Riattivando il toggle, «Avvia» ricostruisce la coda delle risorse ancora incomplete.
- Dopo chiusura della PWA/scheda, crash o riavvio, conservare i completati e il checkpoint; mostrare il download globale in pausa e richiedere «Riprendi». Non riavviarlo automaticamente.
- Quando non è configurata una cartella locale, pausa o disattivazione della coda globale non bloccano la coda prioritaria on-demand di articolo/fascicolo. Le due code condividono scheduler e deduplicazione; una risorsa già completa o in trasferimento non viene duplicata.
- Quando una cartella locale è configurata o richiede riconnessione, entrambe le code RD-13 sono disattivate: la priorità passa al resolver locale e poi direttamente ad Archive.org.
- Mostrare stato e avanzamento del download globale (risorse verificate rispetto al manifest, incluse quelle già acquisite dalla coda prioritaria), distinti dalla barra di archiviazione. Non introdurre una seconda barra di storage o presentare il progresso globale come spazio occupato.
- Quando il budget è raggiunto, sospendere il globale senza eviction per continuare il catalogo. L'eviction LRU serve soltanto a fare spazio per contenuti richiesti dall'utente o per adeguare la cache dopo una riduzione del budget.
- Aumento del budget: aggiorna il tetto, ma non avvia né riprende il globale; l'utente deve premere «Avvia» o «Riprendi». Riduzione del budget: sospendere il globale e rimuovere progressivamente soltanto asset completi non attivi in LRU fino al nuovo tetto; mai rimuovere risorse protette/in uso. Se non è possibile rientrare subito nel limite, mantenere il globale sospeso e segnalare lo stato.
- **Regole di sicurezza delle scritture (audit del 26 dicembre 2026):** un file integro non viene mai riscritto; durante «Cancella cache» tutte le schede sospendono le scritture e i trasferimenti iniziati prima vengono scartati; una copia salvata che non si apre viene controllata e, se rovinata, rimossa; un file che continua a fallire resta in attesa crescente senza fermare gli altri.
- **File danneggiati nel Globale (decisione utente del 26 dicembre 2026):** il file viene scartato e saltato, il Globale prosegue e la lettura continua a essere salvata; il pannello ne mostra il numero. Dopo cinque file consecutivi non validi il Globale si ferma con un errore, per non saltare l'intero catalogo se Archive.org non risponde correttamente. Riaccendere l'opzione riprova i file saltati.
- **Ordine di download nella versione di produzione (decisione utente del 26 dicembre 2026; prevale sulle regole precedenti e sul prototipo):** pagina letta, immagini già comparse, font, pagine successive fino alla fine del fascicolo, pagine precedenti dalla più vicina, file senza numero di pagina. Il Globale prosegue poi dai fascicoli successivi all'ultimo aperto fino al 172 e ricomincia dal fascicolo 1; dentro ogni fascicolo segue le pagine. Aprire un altro fascicolo sposta il punto di partenza; il file in corso conserva il suo posto.
- **Dopo «Cancella cache» nella versione di produzione (decisione utente del 26 dicembre 2026; prevale sulle regole precedenti e sul prototipo):** ogni opzione accesa riparte subito da zero. Il Globale messo in pausa dall'utente resta in pausa; se era fermo per spazio esaurito riparte. Con tutte le opzioni spente non si scarica nulla.
- «Cancella cache» richiede conferma e rimuove tutte le risorse RD-13 già scaricate (immagini e font), i metadati, le code, i checkpoint e i progressi; incrementa generation/epoch e impedisce commit tardivi. Preserva preferenze, budget, flag, traduzioni e cartella locale. Il testo della conferma deve dire chiaramente che saranno eliminate tutte le risorse già scaricate, se presenti, e precisare che la cartella locale e i suoi file non vengono modificati. Dopo la pulizia il globale resta non avviato e richiede un nuovo comando esplicito.

**UX della sezione «Spazio di archiviazione» nel pannello «Informazioni su questo lettore»:**
1. L'anteprima `diagnostics/rd13/ux-preview.html` resta una simulazione grafica. La UI reale è collegata soltanto al prototipo issue 1, subito dopo «File locali», senza modificarne markup o handler. La presenza della cartella o dei permessi pendenti disabilita i toggle RD-13 e nasconde budget/comandi globali, mantenendo visibile il conteggio «Risorse già scaricate». Il box verde è mostrato soltanto con cartella locale collegata; il box rosso può apparire con o senza cartella se esiste un errore RD-13. Senza cartella e senza errori non si mostra alcun box. Il box è subito sotto la barra usage/quota. Il loader non carica i moduli cache nelle visite normali.
2. Il titolo della sezione è «Spazio di archiviazione»; sotto compare la riga «Archiviazione utilizzata dal sito» con barra `usage/quota` dinamica da `navigator.storage.estimate()`, visibile anche con entrambe le funzioni disattivate.
3. Due interruttori indipendenti e copy breve: «Precaricamento dei fascicoli visitati» e «Download globale del catalogo». Disattivarne uno non modifica l'altro. Il primo governa soltanto l'on-demand; il secondo mostra/nasconde budget e comandi globali. Disattivare il globale termina la sessione senza cancellare la cache; riattivarlo non avvia il download.
4. Con globale attivo, mostrare il limite 1–8 GB (default 6 GB), slider/input sincronizzati e autosalvataggio. Il valore numerico con unità resta sopra lo slider; lo slider occupa tutta la larghezza disponibile, con cursore ben visibile e gli estremi 1 GB/8 GB allineati esattamente ai suoi lati. Quando un toggle apre un contenuto dipendente, la linea di separazione si sposta sotto l'intero contenuto espanso (conteggio copertine, budget/comandi globali o diagnostica), non resta tra il toggle e il contenuto. A toggle disattivato la linea resta sotto la sola opzione.
5. I comandi sono «Avvia», «Pausa» e «Riprendi»: «Avvia» compare nello stato non avviato o dopo una sessione terminata; durante l'esecuzione è disponibile «Pausa»; in pausa è disponibile «Riprendi». Pausa e Riprendi sono mutuamente esclusivi. Disattivare «Download globale» termina la sessione, abortisce il trasferimento globale attivo e svuota la coda pendente; gli asset già completati restano conservati. Riattivare il toggle non avvia il download: «Avvia» ricostruisce la coda incompleta. Dopo chiusura/crash/riapertura, lo stato viene ripristinato in pausa e richiede «Riprendi». A completamento non mostrare comandi di ripresa.
6. Stato e progresso in una riga compatta; evitare spiegazioni tecniche, byte, CRC, quota browser o dettagli implementativi nel copy rivolto all'utente.
7. «Cancella cache» resta separato, in fondo alla sezione Cache e con conferma. La sezione Cache si trova subito sotto «File locali». La sezione «File locali» è intoccabile: markup, descrizione dinamica, stato/progresso, pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org», handler e comportamento devono restare invariati e non vanno integrati nel prototipo. Subito dopo si aggiunge un box RD-13 autonomo, verde in stato regolare e rosso in caso di errore; messaggi e diagnostica riguardano esclusivamente RD-13. La cartella locale può disattivare RD-13 soltanto tramite il gate interno: nessun controllo locale viene spostato, sostituito o collegato al box.

**Errori RD-13 e casi d'uso del box di stato**

Il prototipo tecnico registra gli errori in un elenco diagnostico con nome della risorsa e messaggio; non esiste ancora un catalogo centralizzato di codici o una classificazione UI definitiva. Le condizioni già esplicitamente gestite nelle primitive e nel prototipo sono:
- **Rete e risposta remota:** errore Fetch/CORS o rete; risposta HTTP non riuscita (429 e 5xx ritentabili); risposta opaca/non leggibile; tipo MIME assente o non ammesso.
- **Trasferimento e integrità:** streaming non disponibile; limite massimo per risorsa superato; numero di byte ricevuti diverso da quello dichiarato; CRC32 non conforme; risorsa di dimensione non valida; risorsa oltre il limite di memoria per singolo asset.
- **Spazio e persistenza:** quota stimata insufficiente (QuotaExceededError); apertura/lettura IndexedDB fallita; transazione IndexedDB fallita o interrotta; scrittura atomica non completata; pulizia cache interrotta.
- **Concorrenza e annullamento:** sessione globale interrotta; trasferimento abortito; generazione della cache cambiata durante un trasferimento, quindi commit obsoleto rifiutato. L'annullamento intenzionale non va presentato come errore.
- **Controlli e record:** dimensione o parametri non validi; record assente, incompleto o non conforme. Un record non valido viene ignorato e la risorsa viene richiesta alla fonte remota.
- **Operazioni del prototipo:** apertura del database, avvio, priorità issue, pausa/ripresa, terminazione tramite disattivazione del globale, attivazione/disattivazione della cache Reader e cancellazione possono fallire e sono già instradate alla lista diagnostica con il nome dell'operazione.

La sezione File locali possiede già le proprie condizioni: permesso negato o da riconnettere; cartella non trovata/non accessibile; nessun file immagine o clip riconosciuto; ZIP non valido, non supportato o da estrarre; dimensione/estrazione non valida; CRC o contenuto del file non conforme; file mancante o illeggibile. Questi eventi restano gestiti esclusivamente dalla sezione File locali e dai suoi messaggi esistenti: non devono essere copiati nel box RD-13 né modificare i suoi controlli. Con cartella configurata o permessi pendenti, RD-13 non esegue lookup, enqueue, trasferimenti o scritture.

**Casi d'uso visivi del box**
1. **Cartella scollegata, nessun errore:** nessun box. Le impostazioni RD-13 seguono le preferenze e il percorso Archive.org/cache previsto.
2. **Cartella collegata e accessibile, nessun errore RD-13 pendente:** box verde sotto la barra «Archiviazione utilizzata dal sito», con testo semplice «Cartella collegata» e «I file locali sono pronti. I download automatici sono disattivati.»
3. **Cartella in attesa di riconnessione:** non mostrare il box verde. La sezione File locali comunica la riconnessione; RD-13 resta inattivo.
4. **Cartella scollegata e errore RD-13:** mostrare il box rosso, anche senza cartella locale. È il caso previsto per errori di cache, rete, quota, integrità o database.
5. **Cartella collegata e errore RD-13 già rilevato/non risolto:** il box rosso può restare visibile perché segnala un errore RD-13, non un errore della cartella. Non avviare operazioni RD-13 finché la modalità locale è attiva.
6. **Errore transitorio su una risorsa, fallback Archive.org riuscito:** segnalare l'errore nel box rosso in forma sintetica, senza bloccare la lettura; indicare che la risorsa è stata caricata dalla fonte originale quando ciò è effettivamente confermato.
7. **Errore bloccante di quota, database o integrità:** box rosso; sospendere il trasferimento interessato, non rendere disponibile l'asset incompleto e lasciare il Reader sul percorso remoto.
8. **Pausa, terminazione volontaria tramite disattivazione del globale, globale non avviato, budget raggiunto o cartella locale che disattiva RD-13:** sono stati normali, non errori; non mostrare il rosso per questi soli motivi.
9. **Errore risolto:** rimuovere il rosso soltanto dopo una nuova verifica riuscita o un'azione esplicita di ripristino; non trasformarlo automaticamente in verde se la cartella è scollegata. Se la cartella è collegata e il sistema è regolare, mostrare il verde.

**Regola di visibilità definitiva:** il box verde è ammesso soltanto quando la cartella locale risulta collegata e accessibile. Se è scollegata o attende permessi, il verde non compare. Il box rosso è indipendente dallo stato della cartella e può comparire sia con cartella scollegata sia collegata, ma soltanto per errori attribuibili a RD-13. Gli errori propri di File locali restano nella sezione esistente. Nessun box quando non c'è cartella collegata e non c'è un errore RD-13 da segnalare.

**Comportamento UX con cartella locale collegata:** la barra «Archiviazione utilizzata dal sito» resta visibile e continua a mostrare esclusivamente `usage/quota` dell'origine browser; non somma né stima i file nella directory scelta. La sezione mostra lo stato e il nome della cartella. I toggle Prefetch e Download globale restano visibili ma disabilitati, con una breve motivazione; slider/budget, stato/progresso e pulsanti Avvia/Pausa/Riprendi scompaiono. «Cancella cache» resta disponibile con conferma e agisce soltanto sul namespace RD-13. La sezione File locali mantiene i comandi Cambia cartella, Riconnetti cartella e Usa Archive.org.

**Comportamento funzionale della modalità locale:** la cartella configurata, anche se in attesa di riconnessione dei permessi, è una modalità esclusiva rispetto a RD-13. Ogni richiesta cerca il file nella cartella; se presente lo legge direttamente senza copiarlo nella cache. Se manca o non è accessibile, usa direttamente l'URL Archive.org originale, senza consultare o alimentare RD-13. È possibile combinare nella stessa pagina asset locali e remoti. In caso di offline, i file locali disponibili restano leggibili; i mancanti non sono disponibili. Un file locale corrotto/non leggibile può usare il fallback remoto. Se la cartella viene selezionata durante un trasferimento RD-13, abortire prima del commit e conservare asset completi/checkpoint. Se i permessi scadono, mantenere RD-13 inattivo fino a riconnessione o rimozione esplicita. Cambiare cartella aggiorna indice e riferimento senza modificare i file della vecchia cartella. Rimuovere la cartella ripristina Archive.org e può riabilitare l'on-demand secondo la preferenza memorizzata; il globale non riparte automaticamente e richiede un'azione esplicita. Chiusura/riapertura non deve mai causare ripartenza automatica. Due schede devono coordinarsi per evitare trasferimenti RD-13 concorrenti con la modalità locale. La cancellazione cache non modifica cartella, handle, indice, permessi o file locali.

**Priorità on-demand e LRU:** applicare questa sezione soltanto quando non è configurata una cartella locale. Alla visita di un articolo promuovere le sue risorse immagine/font se il mapping è deterministico; altrimenti promuovere tutto il fascicolo. Alla visita del fascicolo fuori da un articolo, promuovere tutte le sue risorse. Le risorse attive sono protette dall'eviction. Se il budget è pieno, espellere LRU soltanto per soddisfare la richiesta dell'utente; se quota/eviction falliscono, usare Archive.org e fermare in sicurezza il trasferimento. Il globale resta subordinato e non innesca cicli di download/espulsione.

**Budget e integrità:** conteggio interno basato sulla somma esatta di `Blob.size`; barra `usage/quota` distinta e riferita all'intera origine. Verificare HTTP, MIME, byte e CRC32 prima del commit atomico. Gestire `QuotaExceededError`, CORS, offline, retry/backoff e interruzioni senza record parziali. Coordinare cancellazione e commit con generation/epoch conservato nel meta store. Nessuna API opzionale può diventare requisito per il Reader.

**Copertine nella versione di produzione (decisione utente del 26 dicembre 2026; prevale sul paragrafo seguente, che descrive il prototipo):** «Precaricamento copertine» comprende 2.195 immagini (470 MB): copertine dei 172 fascicoli (home, Cerca, pannello laterale), immagini delle storie (Esplora e pannello laterale) e schede «Aziende» e «Pubblicità» di Esplora. L'elenco `covers.json` è generato a ogni build dai dati delle pagine. Il Globale include ora anche le copertine. Non sono precaricate le immagini alternative che Aziende e Pubblicità mostrano soltanto con un filtro (circa 940 MB): sono comunque nel Globale.

**Precaricamento copertine (opzione RD-13):** l'interruttore «Precaricamento copertine», collocato prima di Prefetch, è indipendente dalle altre preferenze e avvia su richiesta una coda una tantum per tutte le 172 copertine dell'app. Il manifest `diagnostics/rd13/home-covers-manifest.json` contiene gli URL di copertina del catalogo, condivisi dalla home, dalla pagina Browse/Esplora, dai risultati della ricerca e dal pulsante di copertina nel sidepanel Contents di ciascun fascicolo. Il test dedicato confronta le 172 URL del manifest con il catalogo e verifica per tutti i 172 fascicoli che `issues/<n>/data.js` esponga la stessa URL `cover` usata dal sidepanel. Il manifest conserva metadati size/CRC32 verificati: 172 URL unici, 71.894.516 byte complessivi (circa 68,6 MiB), massimo asset 5.037.638 byte, sotto il limite per risorsa di 10 MiB. Le immagini vengono trasferite una alla volta, verificate byte/CRC32 e memorizzate nello stesso database IndexedDB RD-13. La coda è distinta da quella globale e non viene inclusa nel download globale del catalogo; la priorità è Reader → Prefetch → copertine → Globale. L'attivazione resta memorizzata tra home, Browse, Search, fascicoli pilota e lingue; durante la navigazione full-document il trasferimento incompleto viene riaccodato nella pagina successiva, mentre i completamenti restano conservati. Il contatore generale «Risorse già scaricate» include anche le copertine nell'insieme unificato di risorse; il contatore dedicato `xxx/172 copertine scaricate` appare immediatamente sotto la riga dell'opzione, con margine dedicato e font di 12 px; conta soltanto record completi con metadati di integrità conformi. Disattivare l'opzione svuota esclusivamente la coda delle copertine e abortisce l'eventuale trasferimento in corso: non cancella né modifica gli asset già completati. Alla riattivazione il conteggio viene ricalcolato dai record IndexedDB verificati e la coda riparte soltanto dalle copertine mancanti; se l'opzione viene riattivata prima che l'abort sia terminato, l'asset attivo viene riaccodato senza duplicati. I messaggi di completamento tra schede aggiornano il contatore e le letture asincrone obsolete vengono invalidate dopo un nuovo toggle o «Cancella cache»; le code continuano a condividere un solo scheduler, un solo slot di trasferimento e il lease multi-scheda. A completamento, non vengono ripetuti download già verificati. La cartella locale collegata o in attesa di permessi mantiene il gate RD-13 esclusivo e sospende anche questa coda. «Cancella cache» conserva la preferenza ma sopprime il riavvio automatico della coda: per ripartire occorre disattivare e riattivare esplicitamente l'opzione.

**Fasi di validazione e rollout**

1. **Completamento dei test automatici e revisione del gate locale (IN CORSO):**
   - **Prima esecuzione Node nativa in Pages, run 1495 (23 dicembre 2026):** 103 test superati, 13 falliti, 1 annullato come conseguenza di un test padre fallito; il job si è fermato prima della sincronizzazione/build/upload/deploy. La revisione dei log mostra aspettative statiche non aggiornate rispetto al runtime: cache key rd13-pilot-31 contro i vecchi riferimenti 26/30, condizione del gate Reader aggiornata, sincronizzazione dopo rimozione cartella e flag che include le copertine. Non è un errore del runner né una validazione positiva del runtime: riallineare le asserzioni alla logica effettiva senza indebolire i controlli, poi rieseguire la suite completa.
   - **Seconda esecuzione Node nativa in Pages, run 1496 (23 dicembre 2026):** 112 test superati; due asserzioni effettive e il relativo test padre falliti, con due casi annullati a cascata. I log isolano due aspettative obsolete: il messaggio `progress` aggiorna lo scheduler con optional chaining (`scheduler?.setCompleted`) e il bridge della home invia correttamente una pagina Reader vuota (`api.setPage([])`) perché le copertine hanno una coda dedicata. Il job si è fermato prima della sincronizzazione/build/upload/deploy. Correggere soltanto queste due asserzioni e rieseguire la suite.
   - **Terza esecuzione Node nativa in Pages, run 1497 (23 dicembre 2026):** 112 test superati e due test effettivi falliti, con due casi annullati a cascata. Le due nuove diagnosi sono aspettative ancora obsolete: il ramo di disattivazione copertine incrementa `homeQueueRefresh` prima di svuotare la coda; il bridge Home chiama soltanto `api.setPage([])`, non `api.setPage(urls)`. Il job ha interrotto la pipeline al passo Node: sincronizzazione, build, upload e deploy sono stati saltati. Riallineare esclusivamente le due asserzioni ai comportamenti correnti e rieseguire.
   - **Quarta esecuzione Node nativa in Pages, run 1498 (23 dicembre 2026):** 114 test superati, un test fallito e due annullati a cascata. La diagnosi del log individua un errore strutturale nella suite `home-covers.test.cjs`: mancava la chiusura del test padre dopo le asserzioni del contatore; i test successivi erano quindi registrati come sottotest e il fallimento propagava cancellazioni. Inserire la chiusura nel punto corretto, mantenendo ciascun controllo come test indipendente, poi rieseguire la suite.
   - **Quinta esecuzione Node nativa in Pages, run 1499 (23 dicembre 2026):** 111 test superati e un file di test fallito. La correzione precedente aveva aggiunto una chiusura duplicata: il test padre era già chiuso alla riga 44 e il `});` finale causava `SyntaxError: Unexpected token '}'` alla riga 68. Rimuovere esclusivamente la chiusura eccedente e rieseguire.
   - **Eseguito il 23 dicembre 2026: 47/47 test d'integrazione superati con `node --test diagnostics/rd13/tests/integration.test.cjs`** sul contenuto esatto dell'artefatto Pages 1484. Tre asserzioni obsolete sono state riallineate al runtime corrente senza modificarlo; la suite è stata rieseguita con 0 fallimenti. Il commit successivo `b7e14a7c2fc84328cf3b9c4b226ebfe6190e469b` contiene soltanto i test aggiornati e CHANGELOG, non il runtime. Il deploy Pages 1485 sul medesimo commit è riuscito. Questo risultato riguarda la suite d'integrazione da 47 casi, non sostituisce la precedente esecuzione dei sette file tramite harness V8.
   - **Eseguito il 23 dicembre 2026: 62/62 test superati** nei sette file `.test.cjs` (scheduler, storage, trasferimento, manifest, integrazione, coordinamento multi-scheda e diagnostica), tramite harness V8 con polyfill minimi per le API Node mancanti. Il runner `node --test` nativo non è stato eseguito per indisponibilità del checkout locale via DNS. Non riportare il precedente 58/58 come certificazione della suite attuale.
   - Aggiunti test deterministici del gate runtime per entrambi gli stati locali (`connected` e `needsPermission`): lookup asset, promozione coda, fetch, scrittura, eviction e commit non devono invocare le rispettive azioni protette. Verificata anche la sequenza del resolver locale e il fallback diretto all'URL Archive.org quando la risorsa locale manca. I test esercitano il modulo gate effettivo e controllano i punti di integrazione nel runtime; non sono una prova browser completa.
   - Verificare che una risorsa locale mancante segua direttamente Archive.org senza consultare o alimentare RD-13; coprire pagine con risorse miste locali e remote.
   - Verificare abort prima del commit quando la cartella viene selezionata durante un trasferimento, conservazione degli asset completi/checkpoint e rifiuto dei commit obsoleti dopo clear/generation change.
   - Verificare separazione e persistenza dei contatori Prefetch/globale, attribuzione dei trasferimenti condivisi, byte conteggiati soltanto dopo verifica e azzeramento diagnostica con «Cancella cache».
   - Controllare il diff per confermare che `assets/js/local-source.js`, `assets/js/reader-info.js`, `assets/js/remote-media.js`, i tre controlli File locali e il percorso video non siano stati modificati.

2. **Prove manuali PC e Android — COMPLETATE (26 dicembre 2026):**

   L'utente ha comunicato esito **Sì** per tutti e cinque i test PC, senza note: (1) priorità Reader e navigazione; (2) precaricamento delle 172 copertine; (3) File locali e cancellazione cache; (4) chiusura durante un trasferimento; (5) errori RD-13 e fallback Archive.org. La sessione Android RL-30 è già stata completata su Lenovo TB-8705F e Pixel 10a. Le procedure dettagliate restano in `diagnostics/rd13/MANUAL_TEST_PLAN.md` come riferimento storico e non vanno ripetute. La preemption Reader tra schede diverse resta fuori dalle garanzie implementate.


**Fatto quando**
- [x] Deploy Pages 1494 (51283493182) riuscito sul commit 398a2dba9a450f53a7101b12b6d081e7518f3846, con un solo artefatto Pages.
- [x] Suite RD-13 precedente: 47/47 test Node superati sul contenuto dell'artefatto del run 1484; suite estesa storica 62/62 tramite harness V8 con polyfill. Questi risultati non attestano da soli le modifiche successive.
- [x] Sessione manuale PC issue 1 (23 dicembre): confermati i comportamenti isolati Prefetch/Globale, pausa-ripresa, stop, ricaricamento ordinario, lettura locale, fallback dopo scollegamento, inattività con cartella collegata e UI EN/IT.
- [x] Suite completa Node RD-13: 117/117 test superati nel run Pages 1500 sul commit corrente.
- [x] PC 1: priorità Reader e navigazione — esito manuale positivo comunicato il 26 dicembre 2026.
- [x] PC 2: precaricamento delle 172 copertine — esito manuale positivo comunicato il 26 dicembre 2026.
- [x] PC 3: File locali e cancellazione cache — esito manuale positivo comunicato il 26 dicembre 2026.
- [x] PC 4: chiusura durante trasferimento — esito manuale positivo comunicato il 26 dicembre 2026.
- [x] PC 5: errori RD-13 e fallback Archive.org — esito manuale positivo comunicato il 26 dicembre 2026.
- [x] Gate Android RL-30 completato una sola volta su Lenovo TB-8705F e Pixel 10a; sessione consolidata superata su entrambi, senza errori o blocchi. Il bulk globale resta subordinato agli altri gate di rollout e all'approvazione esplicita.
- [x] Audit statico rollback/flag superato (10 controlli); l'utente conferma che il Reader normale funziona correttamente su home e issue 1 senza parametro prototipo. Il percorso legacy è confermato; nessun cambiamento a File locali, video, mapping o URL Archive.org.
- [x] Approvazione esplicita dell'utente al rollout globale ricevuta il 26 dicembre 2026.
- [x] Manifest candidato assemblato e validato in GitHub Actions: 55.655 URL unici (55.651 immagini e 4 font), 7.593.418.957 byte complessivi, massimo 9.295.847 byte per risorsa; le 172 copertine sono già comprese nell'insieme.
- [x] Audit metadati Archive.org, run Actions `51867386215`: 43/43 richieste riuscite; 160/160 contenitori ZIP e 2.025/2.025 file diretti trovati; zero file mancanti, mismatch di dimensione o CRC32, zero CRC non disponibili. Verifica limitata ai metadati: nessun byte degli ZIP o dei relativi membri è stato scaricato o confrontato.
- [x] Cache integrata nel runtime di tutti i 172 issue, home, Browse, Search e `session.html` (`assets/js/media-cache/`): database e flag separati dal prototipo, un blocco di catalogo alla volta, tutte le opzioni spente per default, interruttore centrale `ENABLED` in `loader.js`. Suite 178/178 test Node; 10/10 file reali di Archive.org, inclusi i 4 font, scaricati e verificati dal motore.
- [x] Video e poster `local-media` esclusi: controllo automatico su tutti i 172 issue. L'estensione ai video è RD-16.
- [x] Pubblicata su `main` (prima versione `6f1c89fe`, versioni successive fino al loader `v=9`); file del sito confrontati con il repository.
- [x] Audit di integrità e sicurezza della cache concluso il 26 dicembre 2026: sei difetti corretti, catalogo coerente con i dati delle pagine.
- [ ] Eseguire la verifica breve della versione di produzione descritta in `diagnostics/rd13/MANUAL_TEST_PLAN.md`: le prove manuali già superate riguardano il prototipo.
- [ ] Eseguire il pilota prestazionale rappresentativo sul Reader di produzione e verificare in modo ripetibile caricamento a cache fredda/calda, stabilità, fallback e compatibilità. Non avviare il bulk globale finché i gate RL-29 non sono superati; il download globale resta opt-in e non deve partire automaticamente.

### RD-15 · Implementazione modalità offline

**Stato:** IN CORSO · **Priorità:** 🔴 ALTA · **Quando:** dopo la definizione dell'architettura e del piano di compatibilità; coordinare con RD-13 senza dipendenze operative né condivisione di codice/cache · **Ambito:** PWA Cinefex Reader su GitHub Pages, home, catalogo, ricerca/navigazione, UI EN/IT, testi e font dei fascicoli 1–172, contenuti e media locali o già scaricati · **Dipendenze:** HTTPS e Service Worker con scope radice; Cache API/IndexedDB per shell, testi e font; verifica permessi File System Access API; budget storage e rollback compatibile con worker già installati.

**Prototipo:** realizzato solo con `?rd17-prototype=1` per home e fascicoli 1, 12 e 132 (5,5 MB, 1,1 da trasferire); da verificare dall'utente su PC, Lenovo e Pixel. `scripts/offline/build_offline.py` prepara alla pubblicazione un file per la parte comune e uno per fascicolo; `rd17-offline-sw.js` risponde solo al prototipo e solo senza rete. Per tutto il Reader servirebbero circa 230 MB (85 da trasferire), compresa la ricerca: prima dell'estensione decidere se scaricarli da soli anche con i dati mobili. Restano fuori dal prototipo Sfoglia, Cerca, gli altri fascicoli e l'avvio della PWA installata.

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
- [ ] Compatibilità verificata su PC, Lenovo TB-8705F e Pixel 10a secondo RL-30; nessuna regressione nel Reader online.

### RD-07 · Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo RD-05, in sequenza e un fascicolo alla volta · **Fascicoli:** 11–172.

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
- [x] Tutti gli HTML nativi previsti da `READINGVIEW_SOURCES.md` sono caricati nel fork e superano byte length e CRC32.
- [x] Tutti gli HTML nativi si aprono correttamente nell'app Reader; verifica umana confermata dall'utente.
- [x] I testi editoriali degli issue 11–40 sono disponibili e leggibili nel Reader; verifica umana confermata dall'utente.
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

**Stato attuale:** il prototipo è pronto per i file veri dei fascicoli 1, 12 e 132 e delle 172 copertine (720 pacchetti e 26 video, 329 MB), per decisione dell'utente. L'utente li prepara con `diagnostics/rd17/private-archive.html` e li carica; fino ad allora il prototipo usa Archive.org. Le misure qui sotto sono state fatte con file neutri.

| Parte | Soluzione | Stato |
|---|---|---|
| Immagini e font | Cloudflare Pages gratuito, un pacchetto per pagina | Attivo e veloce su PC; Android da provare |
| Accesso | Codice personale controllato da `_worker.js` | Attivo; senza codice tutto è bloccato |
| Cache e pre-caching | Motore RD-13 adattato; «Pre-caching» sopra la diagnostica, attivabile solo con un'altra opzione | Pubblicati; Reader chiuso da provare su dispositivi reali |
| Video | Backblaze B2 privato, con lo stesso codice | Attivo; velocità superata su PC, Android da provare |

**Velocità su PC Windows, tempo mediano per pagina:** 0,08 s con il codice privato e 0,29 s nella prova precedente senza codice, contro 8,64 s e 6,70 s di Archive.org. Un pacchetto per pagina: più veloce in 25 prove su 25, nessun errore, un picco isolato di 8,23 s.

**Dimensioni:** immagini e font 7,6 GB in 19.010 pacchetti, sotto i 20.000 file del piano gratuito, raggruppando fino a 2 MB le parti della stessa pagina e i file senza pagina (senza raggruppare sarebbero quasi 30.000). I pacchetti grandi sono esclusi, perché il sito ignora le letture parziali (`Range`). Video: 751 file, 7 GB, nei fascicoli 127–172.

**Video su PC, valore mediano di tre misure:** Backblaze privato supera la soglia: avvio 0,64 s e salto avanti 0,51 s (10 MB), 1,04 s e 0,6 s (41 MB). Archive.org non è partito entro 90 s.

**«Includi video»:** opzione separata, valida per il precaricamento dei fascicoli e per il download globale; realizzata nel prototipo per i 26 video del fascicolo 132 e controllata con prove automatiche. Per l'uso reale servono la nuova versione dell'archivio su Cloudflare e la regola CORS del bucket Backblaze per `https://espdav.github.io`.

**Archive.org:** resta come riserva, per decisione dell'utente e secondo RL-29. Si sceglie con il pulsante della fonte e subentra da solo se un file manca nel nuovo archivio.

**Fatto quando:**
- [ ] La prova di velocità delle immagini è eseguita su Lenovo TB-8705F e Pixel 10a e mostra un miglioramento ripetibile, come già su PC.
- [ ] L'archivio privato con codice personale funziona su Lenovo e Pixel e il pre-caching prosegue a Reader chiuso. Blocco senza codice e velocità su PC: verificati.
- [x] Backblaze B2 privato, provato su PC con i due video neutri, rispetta il requisito dell'utente: avvio e salto avanti entro 1 s (10 MB) e 2 s (41 MB), valore mediano di tre misure.
- [ ] La stessa prova dei video è superata su Lenovo e Pixel.
- [ ] «Includi video» è verificato dall'utente nel browser, con il precaricamento dei fascicoli e con il download globale: download, riproduzione dalla copia salvata e completamento a Reader chiuso.
- [ ] I file veri dei fascicoli 1, 12 e 132 e delle copertine sono caricati negli archivi privati e verificati dall'utente nel Reader.
- [ ] `private-archive.html`, oggi limitata ai fascicoli 1, 12 e 132, scarica tutti i fascicoli nella stessa cartella dell'utente senza riscaricare i file già corretti (AGENTS, RL-30).
- [ ] `carica-cloudflare.cmd` è verificato dall'utente sul PC con l'archivio dei tre fascicoli. Provato finora con Wrangler reale e un Cloudflare simulato (19.014 file, interruzione e ripresa).
- [ ] Prima dell'estensione l'indice dell'archivio è diviso per fascicolo: per tutti i fascicoli peserebbe 11,8 MB (1,3 compresso) a ogni apertura.
- [ ] Ammissibilità dei video, spazio totale e diritti sui contenuti sono chiariti prima di caricare altri fascicoli.
- [ ] Il prototipo `diagnostics/rd17/prototype.html`, con scelta della fonte, cache e pre-caching a Reader chiuso, è verificato dall'utente nel browser.
- [ ] È verificato se un gruppo di pre-caching può avviare il successivo a Reader chiuso e quanto può essere grande un gruppo.
- [ ] L'utente approva o rifiuta l'estensione a tutto il Reader.

### RD-18 · Mostrare nel Reader le traduzioni dei fascicoli 127–172

**Stato:** DA FARE · **Priorità:** 🔴 ALTA · **Quando:** prima che l'agente arrivi al fascicolo 127 · **Ambito:** articoli `interactive` (127–172) e `mank` (172) · **Dipendenze:** nessuna.

**Motivo:** l'agente sa tradurre questi articoli, ma `interactive-content.js` e la parte `mank` di `reader-content.js` non leggono i testi italiani: resterebbero in inglese anche a traduzione finita.

**Fatto quando**
- [ ] Paragrafi, crediti e didascalie italiani compaiono al posto giusto, una sola volta.
- [ ] La modalità inglese resta identica.
- [ ] La verifica in un browser reale copre almeno un fascicolo per formato.

### RD-16 · Estendere la cache locale ai video

**Stato:** DA FARE · **Priorità:** ⚪ MINIMA · **Quando:** upgrade futuro, dopo la chiusura di RD-13 · **Ambito:** video e relativi poster dei fascicoli 1–172 · **Dipendenze:** RD-13 completata.

**Motivo:** RD-13 copre soltanto immagini e font. I video seguono il percorso attuale e non entrano nella cache.

**Vincoli da risolvere:** i file possono superare il limite di 10 MiB per risorsa di RD-13 e il catalogo video può superare il budget di 1–8 GB; la riproduzione richiede l'accesso a intervalli del file (Range). Valgono RL-29 e RL-30: nessun costo, memoria limitata, cartella locale prioritaria e Archive.org come fallback.

**Fatto quando**
- [ ] Inventario dei video con numero, dimensione totale e massima, CRC32 e supporto CORS/Range.
- [ ] Architettura scelta per salvare e riprodurre file grandi senza caricarli interamente in RAM.
- [ ] Opzione separata, spenta per default, con budget distinto da immagini e font.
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
| RD-05 | ATTIVO |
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
