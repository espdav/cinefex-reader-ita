# CHANGELOG — Registro operativo per agenti

Questo documento conserva il contesto tecnico necessario agli agenti che proseguono il progetto: decisioni rilevanti, modifiche introdotte e motivazioni. Non è un resoconto per l'utente né una seconda roadmap. Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

- **2 gennaio 2027 alle ore 20:49:55 CET:** RD-15, corretto l'avviso «Caricamento articolo…» con i testi già salvati, segnalato dall'utente nel Reader, in RD-17 e in RD-20. Il Service Worker chiedeva tutto prima alla rete. Ora testi degli articoli, pagine tradotte e font arrivano subito dalla copia (`patience` in `offline-core.js`); per il resto la rete ha al massimo 2,5 secondi, 0,5 per il manifest, e se tace la copia ha la precedenza per 30 secondi. Conseguenza: una pagina tradotta già salvata e poi corretta si aggiorna con il rinnovo giornaliero; le pagine nuove si vedono subito. `reading-view.js` chiede fonte e traduzioni insieme e mostra l'avviso solo dopo un secondo di attesa.
- **2 gennaio 2027 alle ore 20:19:23 CET:** RD-15, su richiesta dell'utente la modalità offline è indipendente nel Reader, in RD-17 e in RD-20: ognuno ha la propria scelta (`cinefex-offline`, `cinefex-rd17-offline`, `cinefex-rd20-offline`) e il proprio elenco `offline/ready*.json`. I pacchetti stanno in un'unica cache per non creare duplicati e, su decisione dell'utente, si eliminano soltanto quando l'opzione viene disattivata; `tidy` in `offline-core.js` conserva quelli nominati dagli elenchi ancora attivi e toglie le versioni superate. Il Service Worker resta uno, riconosce la pagina dal parametro e si toglie quando nessuno lo usa. In RD-20 torna visibile la sezione «Modalità offline», che era stata nascosta.
- **2 gennaio 2027 alle ore 19:51:20 CET:** RD-20, nuovo prototipo «Leggere senza internet» in `diagnostics/rd20`, richiesto dall'utente separato da quello attuale. Una sezione con tre scelte traduce in parole semplici le opzioni del motore; code, priorità e controlli dei file non cambiano. I file sono copiati da RD-17 e non condivisi, perché una modifica a uno non tocchi l'altro; un test vieta di usare nomi e dati di RD-17, tranne il codice personale. Con Archive.org come fonte il nuovo prototipo usa la propria cache, non quella del Reader normale come fa RD-17. `ui.js` e `offline.js` cedono il posto al pannello solo quando è caricato: RD-17 e Reader normale restano invariati.
- **2 gennaio 2027 alle ore 19:35:48 CET:** RD-15, la modalità offline passa dal prototipo a tutto il Reader, su richiesta dell'utente. Il codice è in `assets/js/offline.js`, `assets/js/offline-core.js` e `offline-sw.js`; `rd17-offline-sw.js` è eliminato perché due Service Worker con lo stesso ambito si sostituirebbero a vicenda, e il prototipo usa quello comune. Pacchetti di 4 MB al massimo, per la memoria dei dispositivi datati. La prima volta ogni pacchetto è utilizzabile appena arriva; dopo, una versione nuova sostituisce la vecchia solo se completa. L'aggiornamento è al massimo giornaliero perché l'agente pubblica ogni ora e cambierebbe ogni volta anche l'indice italiano. Con dati mobili attende il Wi-Fi o «Scarica adesso». Per ritirarla: `ENABLED=false` in `offline.js`, che toglie Service Worker e copie dai dispositivi.
- **2 gennaio 2027 alle ore 14:55:48 CET:** RD-14, l'agente era fermo dal 31 dicembre (54 run): l'issue 10 aveva una pagina in sospeso, l'agente era passato correttamente all'11, ma un test sui dati reali pretendeva ancora il 10 e veniva eseguito prima di ogni run. Causa comune corretta, non il singolo test: prima della traduzione la run oraria allinea soltanto il manifest e nessun controllo può più fermarla; i test del codice girano quando il codice cambia e usano stati inventati (`scripts/repository_copy.py`). Anche la conferma dei fascicoli 3–7 avrebbe fermato l'agente per un test uguale. Altri blocchi definitivi trovati e tolti: una sola risposta troppo lunga su un testo indivisibile; nomi propri cambiati nelle voci correlate; titoli che non superano il controllo (ora `pending_titles`); scheda dell'articolo inutilizzabile; frasi cambiate in AGENTS, ROADMAP o CHANGELOG (ora avvisi). Regola generale al posto di un elenco di eccezioni: un fascicolo che non avanza di nessuna pagina in 12 run, per qualunque motivo diverso da quota, rete o indisponibilità di Gemini, pubblica ciò che è pronto, mette in sospeso il resto e cede il posto al successivo (RL-13); vale anche con più di 3 pagine difficili. Una misura statistica di ore è stata abbandonata su richiesta dell'utente. I prompt dei titoli dicevano di conservare l'originale nel dubbio, mentre il controllo lo rifiutava: era la causa delle 29 run perse sul titolo dell'issue 9. I termini tecnici tradotti si correggono nel loro blocco. Aggiunti la simulazione `scripts/simulate_translation_agent.py`, che nel caso peggiore fa fallire ogni fascicolo e deve arrivare comunque al 172 in pochi minuti (RL-06), e un avviso su GitHub dopo 3 run ferme nello stesso punto.

- **2 gennaio 2027 alle ore 14:34:09 CET:** RD-19, l'utente ha verificato nel Reader i fascicoli 3, 4, 5, 6 e 7 e li ha confermati corretti: `verified: true` e `completed`. Restano da verificare 8 e 9.

- **31 dicembre 2026 alle ore 08:19 CET:** Produzione traduttiva dell'issue 10 registrata: 0 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 2 titoli storia, 2 titoli articolo e 1 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: false`, in sospeso dopo troppi tentativi le pagine 53, e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Poltergeist → Poltergeist - Demoniache presenze; storia: Firefox → Firefox - Volpe di fuoco; articolo: Stilling the Restless Animus → Fermare l'animus inquieto; articolo: Mach 5 Effects - The Apogee of Firefox → Effetti Mach 5 - L'apogeo di Firefox; correlata: Poltergeist → Poltergeist. Completata RD-05: rimossa dalla ROADMAP e ritirata nel registro; RD-07 (fascicoli 11–172) è stata attivata automaticamente.

- **31 dicembre 2026 alle ore 02:18 CET:** Produzione traduttiva dell'issue 9 registrata: 0 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 1 titoli storia, 1 titoli articolo e 1 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Blade Runner → Blade Runner; articolo: Blade Runner - 2020 Foresight → Blade Runner - Preveggenza 2020; correlata: Blade Runner → Blade Runner.

- **29 dicembre 2026 alle ore 13:19 CET:** Produzione traduttiva dell'issue 8 registrata: 2 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 2 titoli storia, 2 titoli articolo e 1 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Tron → Tron; storia: Silent Running → 2002: la seconda odissea; articolo: Tronic Imagery → «Tronic Imagery»: è rimasto identico all'inglese; articolo: silent running → 2002: la seconda odissea; correlata: Tron → Tron.

- **28 dicembre 2026 alle ore 14:23 CET:** Produzione traduttiva dell'issue 7 registrata: 18 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 1 titoli storia, 1 titoli articolo e 1 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Willis O'Brien → Willis O'Brien; articolo: Willis O'Brien – Creator of the Impossible → Willis O'Brien - Creatore dell'impossibile; correlata: Willis O'Brien → Willis O'Brien.

- **28 dicembre 2026 alle ore 14:09:39 CET:** RD-14, corretta a monte la causa degli arresti ripetuti. Delle 44 run fallite dal 26 dicembre, 18 dipendevano da risposte inutilizzabili o prive di correzione. Il revisore doveva riscrivere l'intera pagina come JSON dentro una stringa; le cinque correzioni precedenti tolleravano una variante alla volta e, dopo l'ultima, l'errore è tornato nove volte (da ultimo «null» scritto come testo, che bloccava anche pagine promosse). Ora revisore e traduttore ricevono blocchi numerati e restituiscono solo numero e testo nuovo; il programma li inserisce, quindi la struttura non può cambiare. Decisione dell'utente (RL-06): una risposta non valida ferma soltanto la sua pagina, l'agente si interrompe dopo tre pagine consecutive non riuscite; quota, rete e indisponibilità lo fermano subito come prima. Revisioni, soglie e checkpoint invariati. Provato con risposte simulate e su tutte le 283 pagine già tradotte, non ancora con Gemini. Non tornare a chiedere al modello la pagina intera.

- **27 dicembre 2026 alle ore 19:14:18 CET:** ROADMAP riallineata ai commit del 26–27 dicembre, su richiesta dell'utente. RD-14: gate B, C e D risultano superati dallo storico delle run; resta l'approvazione finale dell'utente. Rimossa la frase che vietava di pubblicare pagine prima della fine del fascicolo, superata da RL-13. Aggiunte le attività che nessuna scheda seguiva: verifica Reader dei fascicoli 3–6, pagine in sospeso e retro-review degli issue 1–2 dopo il 172 (ora in RD-19), nuova prova senza rete e pausa iniziale del pre-caching. Poi, su richiesta dell'utente, tolte le voci obsolete: storia delle prove RD-13 concluse, gate e calendario superati di RD-14, voci già completate di RD-12 e RD-17. Le regole tecniche RD-13 ancora valide sono in `docs/RD-13-SPECIFICHE.md`. RD-16 riscritta: il salvataggio dei video esiste già nel prototipo RD-17. Nuova attività RD-19 per verifiche Reader e passaggi finali, perché RD-05 e RD-07 si chiudono da sole. Aggiunto lo stato del progetto in ROADMAP e, in breve, nel README.

- **27 dicembre 2026 alle ore 19:06:44 CET:** RD-14, issue 1 e 2 di nuovo verificati: l'utente ha controllato nel Reader le pagine con i termini VFX corretti e ha confermato che funzionano. Entrambi tornano `verified: true` e `completed`. Per «rotoscope» e «roto» non c'è una regola: su decisione dell'utente sceglie l'agente in base al contesto.

- **27 dicembre 2026 alle ore 18:58:56 CET:** RD-14, audit dei termini VFX sui testi dei 172 fascicoli e sulle traduzioni 1–6, poi decisioni dell'utente (RL-10). Aggiunti CG, bluescreen, greenscreen, matte painter, varianti e plurali: per questi basta che il termine compaia nel blocco e che manchi la resa letterale («schermo blu»), perché l'italiano li ripete meno; per gli altri resta il conteggio esatto. «Rendering» esce dal controllo automatico e segue il contesto, regola data anche al revisore. Il controllo resta solo sulle traduzioni nuove: su decisione dell'utente non si estende alla revisione, le pagine esistenti sono state corrette adesso. Esclusi per scelta dell'utente: una regola su «matte» e modifiche a «maschera», «mascherino» e ai «matte» dei fascicoli 4–6. Corretti a mano, frase per frase sulla fonte, i termini tradotti in 36 pagine dei fascicoli 1, 2, 3 e 6: motion control (37), matte painting e matte painter, compositing, rotoscoping, bluescreen; nel 6 (pagina 20) «bluescreen» era diventato «green screen». Lasciati «dipinto» dove la fonte dice painting, e «schermo blu» o «fondale blu» dove dice blue process screen o blue-backing. Le pagine controllate dei fascicoli 1–3 risalgono al 21–22 dicembre, prima del controllo (24 dicembre). Per RL-10 gli issue 1 e 2 tornano `verified: false` e `in_progress`: serve una nuova verifica Reader dell'utente; `translation_complete` non cambia e nessun badge ricompare.

- **27 dicembre 2026 alle ore 18:43 CET:** Produzione traduttiva dell'issue 6 registrata: 0 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 3 titoli storia, 3 titoli articolo e 1 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Computer imaging → Computer imaging; storia: Dragonslayer → Il drago del lago di fuoco; storia: Raiders of the Lost Ark → I predatori dell'arca perduta; articolo: Computer Imaging – An Apple for the Dreamsmiths → Computer Imaging - Una mela per i Dreamsmiths; articolo: DRAGONSLAYER → Il drago del lago di fuoco; articolo: The Wrath of God ... and Other Illusions → L'ira di Dio ... e altre illusioni; correlata: Indiana Jones → Indiana Jones.

- **27 dicembre 2026 alle ore 18:25:19 CET:** RD-14, le run 183 e 184 si sono fermate a fascicolo 6 tradotto (48 pagine su 48) con «1 titles are not in Italian». Causa molto probabile: il controllo rifiutava i titoli rimasti identici all'inglese anche quando sono termini tecnici VFX, che RL-10 vuole in inglese; il log non indicava quale titolo. Decisione dell'utente: «Computer imaging» resta così. Regola generale: un titolo formato solo da termini VFX resta in inglese, lo decide il codice e non il modello, e le revisioni non possono cambiarlo. Nei 172 fascicoli riguarda oggi soltanto questo titolo. L'errore ora indica la posizione del titolo rifiutato (per esempio `sidebar 1`), mai il testo. Le altre soglie non cambiano.

- **27 dicembre 2026 alle ore 18:09:41 CET:** Su segnalazione dell'utente (rete staccata, copertine della sidebar vuote dopo la ricarica). Causa: senza rete, mentre si leggeva la copia locale dell'indice, le altre immagini ricevevano un indice vuoto e puntavano alla rete pur essendo salvate. Ora tutte attendono la copia e l'apertura del database (al massimo 5 s); se la rete c'è ma non risponde, dopo 2 s si usa la copia. Decisione dell'utente (RL-30): tutto ciò che viene scaricato entra subito in cache se almeno un'opzione è attiva, quindi anche con le sole copertine. Usa la corsia `seen` esistente: priorità, limite e trasferimento singolo invariati; con il solo Globale in pausa resta il comportamento di base. Nel prototipo si salvano tutti i file della pagina ricevuta e il pre-caching non richiede quelli in arrivo. Restano possibili doppi download per i trasferimenti interrotti da una ricarica e per due font, richiesti anche dalla modalità offline, che ha una cache autonoma. Il motore è condiviso: la regola vale anche per la cache di produzione (loader `v=12`, prototipo `v=23`).

- **27 dicembre 2026 alle ore 10:38 CET:** Produzione traduttiva dell'issue 5 registrata: 12 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 4 titoli storia, 4 titoli articolo e 2 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Ray Harryhausen → Ray Harryhausen; storia: Clash of the Titans → Scontro di titani; storia: Roy Arbogast → Roy Arbogast; storia: Caveman → Il cavernicolo; articolo: Ray Harryhausen - Acting without the Lumps → Ray Harryhausen - Recitare senza grumi; articolo: Clash of the (Foot-Tall) Titans → Scontro tra i Titani (alti trenta centimetri); articolo: Roy Arbogast → Roy Arbogast; articolo: Caveman: The Real Stars → Il cavernicolo: Le vere star; correlata: Clash of the Titans → Scontro di titani; correlata: Ray Harryhausen → Ray Harryhausen.

- **27 dicembre 2026 alle ore 02:22:46 CET:** Su richiesta dell'utente «Prefetch dei fascicoli visitati» si chiama «Precaricamento dei fascicoli visitati», nel Reader e nel prototipo; nella tabella della diagnostica la colonna è «Fascicoli». Identificatori interni, preferenze salvate e testo inglese non cambiano.

- **27 dicembre 2026 alle ore 01:45:39 CET:** Prototipo RD-17. (1) Su richiesta dell'utente «Includi video» è un'opzione separata e vale anche per il download globale. I video del catalogo aspettano la fine delle sue immagini senza trattenerle e si fermano con «Pausa»; non sostituiscono video già salvati, altrimenti gli stessi file verrebbero cancellati e riscaricati di continuo. (2) Pre-caching: a Reader aperto i file arrivati si salvano subito, perché la pagina può leggerli mentre il browser scarica ancora; il Service Worker alla fine aggiunge solo il resto. Il browser non segue l'ordine del gruppo, quindi vanno controllati tutti i file mancanti. Un turno condiviso evita che pagina e Service Worker scrivano insieme lo stesso video. Provato in Chromium con archivio simulato.

- **27 dicembre 2026 alle ore 01:12:31 CET:** Prototipo RD-17, pre-caching: l'utente ha segnalato che i MB aumentavano ma le risorse no. Il browser consegna i file solo quando l'intero gruppo è finito, e le immagini aspettavano i video dello stesso gruppo. Ora i gruppi sono due, con piani separati e lo stesso Service Worker; un gruppo misto già in corso viene conservato. I video in coda dietro alle immagini non contano come browser fermo; annullare un gruppo dal browser li ferma entrambi. La riga mostra i MB di ciascun gruppo e «salvataggio in corso» durante la copia in cache. Provato in Chromium anche a scheda chiusa: resta una pausa iniziale di circa 30 secondi, di causa non accertata, che non compare in una prova senza il Reader.

- **27 dicembre 2026 alle ore 00:58:37 CET:** RD-15, prototipo: l'utente riferisce che la modalità offline sembra funzionare (dispositivo non indicato). Su sua richiesta la sezione è prima di «Visualizzazione predefinita». Usa classi proprie, perché altri moduli cercano il primo elemento `folder-…` della finestra, che deve restare quello di «File locali».

- **27 dicembre 2026 alle ore 00:51:49 CET:** RD-15 avviata, su richiesta dell'utente solo nel prototipo RD-17: sezione «Modalità offline», attiva dalla prima visita. I file sono raccolti in pacchetti con impronta, così un aggiornamento scarica solo quelli cambiati e sostituisce la versione precedente soltanto quando è completo. Il Service Worker sta nella radice perché deve vedere tutto il sito, ma lascia stare il Reader normale. Disattivare elimina i pacchetti e il Service Worker, non le immagini. L'elenco dell'archivio privato è conservato senza codice, per ritrovare offline le immagini salvate. Un errore nella preparazione dei pacchetti non ferma la pubblicazione. Provato in Chromium a rete spenta. Misurato anche il pre-caching a Reader chiuso: Chrome avvia dopo circa 7 secondi e scarica due file per volta; meno richieste più grandi ridurrebbero solo l'attesa tra i file.

- **27 dicembre 2026 alle ore 00:42:27 CET:** RD-17/RD-13, difetti segnalati dall'utente dopo il caricamento dei file veri. Con «Pre-caching» acceso il browser può restare fermo e tutte le opzioni lo aspettavano senza fine: ora dopo 15 secondi scarica il Reader, e il download del browser resta valido a Reader chiuso. Dopo il cambio di fonte la finestra si apriva prima della cache: totale e spazio usato non venivano letti; corretto. «Diagnostica download» resta memorizzata, con entrambe le fonti. «Limite download» spostato sotto la barra dello spazio. Nel prototipo la diagnostica ha la colonna «Video». Loader RD-13 alla versione 10. Provato in Chromium con archivio simulato, non sui dispositivi dell'utente.

- **27 dicembre 2026 alle ore 00:29:28 CET:** RD-17, su richiesta dell'utente risolto il caricamento di oltre 1.000 file su Cloudflare: `carica-cloudflare.cmd/.mjs` controlla l'archivio (codice, completezza, file estranei, limiti), usa Wrangler 4.177.0, riprende dopo un'interruzione, non crea progetti e alla fine verifica che senza codice il sito risponda 403. Corretta una stima: con un pacchetto per ogni parte di pagina i file sarebbero stati 29.775, non 17.700; il raggruppamento fino a 2 MB li porta a 19.014, con i pacchetti dei fascicoli 1, 12 e 132 invariati. La pagina di preparazione scarica ancora solo questi tre.

- **27 dicembre 2026 alle ore 00:21:38 CET:** RD-17, decisione dell'utente: `private-archive.html` sarà lo strumento per scaricare tutto l'archivio, riusando la cartella sul desktop con i fascicoli 1, 12 e 132. Il codice salta già i file corretti; l'elenco dei fascicoli è ancora limitato a tre. Aggiunti in ROADMAP l'estensione della pagina e il caricamento di oltre 1.000 file su Cloudflare.

- **27 dicembre 2026 alle ore 00:00:08 CET:** Pubblicazione del sito bloccata dalle parti di pagina. La prima pagina divisa pubblicata (issue 5, 20.2) faceva fallire `build-search-it.py`, che accettava solo numeri interi. Ora le parti confluiscono nella pagina stampata e una pagina di sole immagini non ferma più l'indice; un test controlla tutti i fascicoli.

- **26 dicembre 2026 alle ore 23:41:44 CET:** RD-14, titoli rimasti in inglese. L'agente chiedeva una sola correzione e poi accettava il titolo inglese, così l'issue 4 era risultato completo. Ora `translation_titles.py` controlla titoli di pagina, articolo, sidebar e home dopo la traduzione, dopo le revisioni e prima di `translation_complete`; nei testi, anche già certificati, un'opera citata con il titolo inglese viene corretta e ripassa le due revisioni; se un titolo non è in italiano l'issue resta in corso. I titoli delle opere vengono da `official_titles_it.json`, elenco preparato a mano: valgono anche nei testi, tranne remake e omonimi (`only_in_titles`). La barra in basso del Reader usa il titolo italiano della sidebar. Issue 3 corretto: «Fase IV: distruzione Terra» (Phase IV), «Il re dell'Africa» (Mighty Joe Young, 1949) e «Tauntaun, camminatori e probot». ReadingView degli issue 55, 70 e 113 caricati dall'utente: esaminati e non usati, perché vuoti (55), senza punteggiatura (70) o con due stesure sovrapposte (113); resta il testo salvato, con i crediti finali del 113 ora visibili.

- **26 dicembre 2026 alle ore 23:26:15 CET:** RD-14, due decisioni dell'utente sui blocchi definitivi. **Testo ricostruito** autorizzato per i quattro articoli senza ReadingView degli issue 55, 70 e 113. Ai riferimenti dell'issue 113 mancava la pagina 17. **Pagine in sospeso:** dopo 5 run fallite una pagina va in `pending_pages` e l'agente passa al fascicolo successivo; la riprende dopo il 172. Con più di 3 nello stesso fascicolo si ferma, perché sarebbe un guasto; una chiave Gemini rifiutata non conta come tentativo. Issue 4: usati ovunque i titoli italiani ufficiali, «Atmosfera zero» (Outland) e «Stati di allucinazione» (Altered States).

- **26 dicembre 2026 alle ore 23:23 CET:** Produzione traduttiva dell'issue 4 registrata: 0 nuove pagine e 2 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 2 titoli storia, 0 titoli articolo e 0 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Outland → Outland; storia: Altered States → Altered States; articolo: Outland → Outland; articolo: The Altered States of Altered States → The Altered States of Altered States.

- **26 dicembre 2026 alle ore 23:17:15 CET:** RD-14, issue 4 riaperto. La run #152 lo ha certificato con il codice precedente, quando le pagine 20 e 33 avevano ancora parti in inglese. `translation_complete` torna `false` e le altre 37 pagine restano certificate, quindi l'agente rifà soltanto quelle due. Le run #153 e #154 si sono fermate nel controllo iniziale per il numero di pagina ripetuto dell'issue 5, già corretto. Corretti anche due blocchi sfuggiti alla prima simulazione: `translation_pipeline.py --dry-run` aveva una copia delle vecchie regole sulle fonti e avrebbe fermato 53 fascicoli, e un test pretendeva che il fascicolo corrente fosse sempre il 4. L'intero controllo iniziale passa ora con il fascicolo corrente a 4, 5, 11 e 12.

- **26 dicembre 2026 alle ore 21:01 CET:** Produzione traduttiva dell'issue 4 registrata: 3 nuove pagine e 0 record preesistenti integrati (0 footer ripristinati; 0 footer legacy separati); 2 titoli storia, 2 titoli articolo e 0 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: Outland → Outland; storia: Altered States → Altered States; articolo: Outland → Outland; articolo: The Altered States of Altered States → The Altered States of Altered States.

- **26 dicembre 2026 alle ore 20:17:57 CET:** RD-14, controllo di tutti i modi in cui l'agente può fermarsi per sempre. Una simulazione senza modello bloccava 55 fascicoli, il primo era il 5; ora ne restano tre (55, 70, 113), in attesa di una decisione. Correzioni:
  - **Fonti, senza modificarle:** pagina ripetuta o divisa tra due articoli (`20.2`, `11.11`; regola in `page_refs.py`, uguale nel Reader), testo fuori dai paragrafi o tra le pagine, alias `p164`, titoli scritti diversamente in home e sidebar. Issue 11 pagina 5: primo paragrafo diviso come nella fonte.
  - **Lingua:** le pagine 20 e 33 dell'issue 4 sono uscite con parti in inglese nonostante le due revisioni. `translation_language.py` ora rifiuta l'inglese in traduzione, revisione e checkpoint, e fa ritradurre le pagine pubblicate.
  - **Risposte troppo lunghe:** riconosciute, e il testo si divide anche nella revisione. Metodo e soglie non cambiano.
  - **Pagina difficile:** aspetta in fondo al fascicolo; la run si ferma sempre alla prima risposta non valida (RL-06).
  - **Altro:** checkpoint non più validi rifatti, titoli richiesti una seconda volta, cooldown massimo 26 ore.
  - **Reader:** alcune didascalie e paragrafi italiani sparivano (HTML con tag aperti, didascalie scritte come paragrafi). Modalità inglese identica nel confronto in Chromium. Cache `readerfix7` e `complete7`. Aperta RD-18: i fascicoli 127–172 non mostrano ancora l'italiano.

- **26 dicembre 2026 alle ore 19:57:31 CET:** RD-14, su richiesta dell'utente un problema nei documenti non ferma più l'agente. L'avvio di riserva non bastava: copre l'agente che non parte, non un errore che si ripete a ogni run. Ora un orario illeggibile o successivo nel CHANGELOG non blocca (la voce va al suo posto cronologico); un orologio non verificato o una ROADMAP anomala producono solo un avviso, e la fase successiva della ROADMAP avanza comunque. Se la pubblicazione del fascicolo intero fallisce, escono almeno le pagine che hanno superato le due revisioni e i checkpoint restano. Test e controlli delle fonti prima della traduzione restano bloccanti. RL-20 aggiornata.

- **26 dicembre 2026 alle ore 19:54:20 CET:** RD-14, le run #148–#151 hanno completato l'issue 4 (39 pagine e titoli), ma non l'hanno pubblicato: `translation_changelog.py` accettava solo orari `HH:MM` e l'ultima voce del CHANGELOG aveva anche i secondi. Ora accetta entrambe le forme e un test usa il CHANGELOG vero. Nessuna traduzione persa: il fascicolo è nei checkpoint e la run successiva lo pubblica.

- **26 dicembre 2026 alle ore 19:50:09 CET:** RD-17, la preparazione dell'archivio si è fermata all'utente a 744 file su 746. Dai byte mancanti restano i due video più grandi, `132-HB-V1.mp4` e `132-LP-V10.mp4`. Causa probabile: il limite di 5 minuti per file, troppo basso per Archive.org lento. Ora il limite è di 90 secondi senza dati, qualunque sia la durata, «Interrompi» agisce anche su un file bloccato e la pagina mostra i file in arrivo. Archive.org ignora `Range` sui file dentro gli ZIP: un file interrotto riparte da capo. I video scaricati a mano nella cartella `backblaze` con il nome giusto sono accettati.

- **26 dicembre 2026 alle ore 18:43:42 CET:** RD-17, l'utente segnala «Problema di rete» a ogni ingresso in un fascicolo del prototipo. Causa: su Cloudflare c'è ancora l'archivio neutro, che `rd17-15` rifiuta, ma l'errore era classificato come rete. Ora riquadro e «Pre-caching» dicono che l'archivio va aggiornato, oppure che il codice manca o è errato. Con un archivio completo simulato, in un Chromium reale, il pre-caching prosegue dalla home fino alla fine del fascicolo. Versione `rd17-16`.

- **26 dicembre 2026 alle ore 18:25:32 CET:** RD-17, su richiesta dell'utente il prototipo passa dai file neutri a quelli veri dei fascicoli 1, 12 e 132 e delle 172 copertine. `private-archive.html` li scarica sul PC dell'utente, controlla ogni immagine e carattere con dimensione e CRC32 (i video solo con la dimensione, unico dato noto) e scrive l'indice per ultimo; il caricamento resta manuale. Motivo: la rete dell'agente non raggiunge tutti i server di Archive.org e i file non devono passare dal repository. L'elenco dei video sta ora nell'indice dell'archivio. La cache usa un database nuovo ed elimina quello neutro. L'indice neutro non è più accettato: fino al caricamento le immagini arrivano da Archive.org. Corretto anche il messaggio dei video mentre si scaricano le immagini. Versione `rd17-15`.

- **26 dicembre 2026 alle ore 17:19:07 CET:** RD-17, su richiesta dell'utente «Pre-caching» passa subito sopra «Diagnostica download» e si può accendere solo con almeno un'altra opzione attiva. Da bloccato appare spento ma ricorda la scelta. La descrizione resta. Versione `rd17-14`.

- **26 dicembre 2026 alle ore 17:19:07 CET:** RD-14, issue 4: la run #146 ha superato pagina 13 e portato a 26 le pagine pubblicate e certificate, confermando la causa: il revisore restituiva la pagina senza lista. Si è fermata a pagina 49 (`list -> dict`), probabilmente perché erano presenti solo i campi corretti. Ora si accettano e gli altri campi restano invariati; un campo sconosciuto o una struttura diversa fermano ancora il run. L'avvio di riserva è stato provato: con l'agente in corso non avvia nulla.

- **26 dicembre 2026 alle ore 17:10:48 CET:** RD-14, su richiesta dell'utente aggiunto un avvio di riserva separato (`translation-agent-reserve.yml`, `scripts/translation_watchdog.py`). Parte solo se il Worker Cloudflare tace da due ore e non ci sono run attive; non chiama Gemini e l'agente avviato rispetta comunque il cooldown. Non essendo una run dell'agente, non ritarda il Worker come faceva il vecchio `schedule`. Gate E verificato con la run #145.

- **26 dicembre 2026 alle ore 15:34:34 CET:** RD-14, issue 4: la run #144 delle 15:32 CET ha ripreso dai checkpoint, certificato 5 pagine con la scheda dell'articolo e si è fermata di nuovo a pagina 13 per la struttura della correzione. Causa probabile, non ancora confermata: il revisore restituisce la pagina senza la lista che la contiene. Ora la stessa pagina senza lista, o con un livello in più, è accettata come correzione e ripete entrambe le revisioni; ogni altra differenza ferma ancora il run e l'errore ne indica il punto, senza testi.

- **26 dicembre 2026 alle ore 15:31:39 CET:** RD-14, su richiesta dell'utente controllati tutti i passaggi perché l'agente non ricominci mai da capo. Erano già salvati gruppi, pagine, titoli e cooldown; mancavano revisione a metà, parti di un gruppo diviso, lettura a parti degli articoli lunghi (ora 120.000 caratteri per parte), riparazioni e memoria delle pagine certificate senza cache. Una correzione inutilizzabile ferma ancora il run (RL-06 invariata), ma i difetti trovati sono salvati: il run successivo passa direttamente alla correzione e ripete poi entrambe le revisioni. Un test interrompe l'agente dopo ogni singola richiesta: il fascicolo si completa e nessuna richiesta viene ripetuta.

- **26 dicembre 2026 alle ore 15:24:04 CET:** RD-14, su decisione dell'utente rimosso il trigger `schedule` da `translation-agent.yml`, in anticipo sui gate B–D: partiva di rado e ritardava gli avvii del Worker. L'agente si avvia ora con il Worker Cloudflare `cinefex-agent-clock` (`workflow_dispatch`) e con i push. Se il Worker si ferma non c'è più un avvio di riserva: controllare prima quello.

- **26 dicembre 2026 alle ore 15:21:36 CET:** RD-14, su richiesta dell'utente l'agente pubblica le pagine man mano. Se il run si ferma prima della fine del fascicolo, `translation_executor.py --publish-reviewed` scrive, senza chiamare Gemini, le pagine che hanno superato entrambe le revisioni; il workflow avvia poi `pages.yml`, perché i commit di GitHub Actions non lo attivano (serve `actions: write`). Annullata la regola che mostrava «Traduzione in corso» prima di una pagina leggibile: issue 4 torna `not_started` fino alla prima pubblicazione. Metodo editoriale e soglie invariati; `translation_complete` solo a fascicolo completo.

- **26 dicembre 2026 alle ore 15:21:36 CET:** RD-14, l'agente ora legge l'intero articolo prima di tradurlo (`scripts/translation_context.py`). Prima ogni richiesta conteneva solo un gruppo di paragrafi e la coerenza dei termini chiesta da RL-10 non era garantita. La scheda dell'articolo costa di norma una richiesta per articolo, è salvata nei checkpoint e accompagna traduzione e revisione bilingue, con la fine del testo italiano precedente per continuità. Le pagine già revisionate senza scheda ripetono una volta le revisioni.

- **26 dicembre 2026 alle ore 15:21:36 CET:** RD-14, Gate A superato sullo storico delle run: il Worker `cinefex-agent-clock` ha avviato l'agente 9 volte, sempre al primo tick utile e senza sovrapposizioni. Il trigger `schedule` di GitHub, previsto ogni ora, è partito solo 3 volte in circa 20 ore (#68, #118, #130). Nello storico il Worker compare come `workflow_dispatch`, il trigger come `schedule`: nessuna run dei due si è sovrapposta; il caso più vicino è #129 (Worker, finita alle 10:37) e #130 (10:47).

- **26 dicembre 2026 alle ore 15:16:44 CET:** RD-14, issue 4: la run delle 15:13 CET ha proseguito (3 chiamate al traduttore) e si è fermata con «Editorial review failed after an explicit correction request». Quando il revisore segnala difetti senza fornire una correzione, ora questa viene chiesta al traduttore come JSON diretto; il risultato è solo un nuovo candidato e ripete da capo entrambe le revisioni, con soglie invariate. Se resta uguale il run si ferma, riportando soltanto conteggi e mai testi.

- **26 dicembre 2026 alle ore 15:16:44 CET:** RD-17, verificato su richiesta dell'utente il solo «Pre-caching» attivo: nessuna richiesta di file, nessun Service Worker registrato, copie salvate conservate ma non usate. Corretta la frase di stato: «riprendi il download globale» compare soltanto se il download globale è acceso e in pausa.

- **26 dicembre 2026 alle ore 15:12:27 CET:** RD-14, issue 4: la run delle 15:02 CET ha superato pagina 33 (19 chiamate) e si è fermata con «Editorial correction is not valid JSON». Il revisore restituisce il testo corretto come JSON dentro una stringa: gli a capo interni a un blocco arrivavano reali e venivano rifiutati. Ora sono accettati e ricodificati; struttura, punteggi e doppia revisione restano invariati. Un contenuto uguale con impaginazione diversa non conta più come correzione. Corretti anche alcuni `\\n` letterali al posto degli a capo e le righe vuote dentro un blocco, che il record avrebbe contato come paragrafi. Aggiornato il calendario dei controlli.

- **26 dicembre 2026 alle ore 15:12:27 CET:** RD-17, su richiesta dell'utente «Includi video» segue il layout delle altre opzioni: interruttore subito sotto «Prefetch dei fascicoli visitati», visibile quando è acceso, una sola riga compatta come per le copertine e linea di separazione sotto l'intero contenuto.

- **26 dicembre 2026 alle ore 15:03:41 CET:** RD-17, aggiunta «Includi video» nel prototipo. I video hanno un database proprio (`cinefex-rd17-videos-v1`), parti da 4 MB, verifica CRC32 e ripresa dal punto interrotto. Cedono il passo alle immagini e al video in riproduzione; copertine e catalogo aspettano. Oltre 2 GB si eliminano prima i video dei fascicoli aperti da più tempo, mai le immagini. A Reader chiuso il fascicolo aperto per ultimo viene affidato intero al browser, anche oltre i 500 MB per gruppo. `_worker.js` restituisce l'indirizzo temporaneo come testo con `link=1`: dopo un reindirizzamento il browser nasconderebbe l'origine e Backblaze rifiuterebbe la lettura.

- **26 dicembre 2026 alle ore 15:02:41 CET:** RD-14, issue 4: la run delle 14:47 CET ha ripreso la traduzione (24 chiamate) e si è fermata a pagina 33, perché il primo blocco è un elenco di nomi su più righe che Gemini restituiva come tanti paragrafi. Ora le righe vengono ricomposte in un solo blocco se il loro numero coincide con la fonte; per gli altri errori di struttura il gruppo viene diviso in richieste più piccole. Un blocco indivisibile ancora errato ferma il run come prima. Su richiesta dell'utente, il fascicolo su cui l'agente lavora risulta `in_progress` e mostra «Traduzione in corso» anche prima della pubblicazione delle pagine (RL-13).

- **26 dicembre 2026 alle ore 14:46:25 CET:** RD-14, causa della mancata ripresa dell'issue 4: `test_429_rpd…` confrontava l'ora reale con una scadenza fissa del 26 dicembre alle 09:05 CET, quindi dopo quell'ora falliva sempre. Dodici run consecutive (09:30–14:19 CET) si sono fermate nel preflight senza chiamare Gemini; il codice dell'agente era corretto. Ora la data del test è relativa. Corretto anche l'isolamento della stessa suite: il limitatore di frequenza conservava l'orologio reale tra le due classi e un test attendeva quanto il tempo di accensione della macchina (da 1 a 5 minuti per run); ora la suite termina in circa 8 s. Nei test non usare date assolute insieme all'ora reale.

- **26 dicembre 2026 alle ore 14:46:25 CET:** RD-17, prova dell'utente: Backblaze B2 privato supera la soglia di velocità dei video (10 MB: avvio 0,64 s, salto 0,51 s; 41 MB: 1,04 s e 0,6 s). GitHub Releases: 0,69 s e 2,45 s; 2,99 s e 4,19 s. Archive.org (9 MB): non partito entro 90 s. Backblaze è adottato per i video del prototipo e «Includi video» diventa il passo successivo. Su richiesta dell'utente il pulsante della fonte e la riga di stato indicano «Cloudflare + Backblaze».

- **26 dicembre 2026 alle ore 14:20:58 CET:** RD-17, prova dell'utente su PC Windows (Chrome 159) con l'archivio privato: un pacchetto per pagina 0,08 s di mediana (peggiore 8,23 s), un file per immagine 0,09 s (peggiore 0,23 s), Archive.org 8,64 s (peggiore 21,74 s, un errore). Cloudflare è più veloce in 25 prove su 25, senza errori: il controllo del codice non introduce un rallentamento rilevante. Si conferma un pacchetto per pagina, necessario per il limite di 20.000 file; il picco isolato va osservato nelle prossime prove. Decisione utente: se Backblaze supera la prova, il prefetch avrà la sotto-opzione «Includi video». Scheda RD-17 riallineata allo stato attuale; GitHub Releases non è più il candidato per i video, perché pubblico e lento nel salto avanti.

- **26 dicembre 2026 alle ore 14:18:09 CET:** RD-17, requisito utente: un archivio per i video è utile solo se la velocità è paragonabile a quella di Cloudflare. Soglia scelta dall'agente e registrata in ROADMAP; `video-test.html` misura tre volte i video privati e dà il verdetto. Se Backblaze non la supera, non si adotta e non si caricano video veri.

- **26 dicembre 2026 alle ore 14:17:19 CET:** RD-17: l'utente ha attivato l'archivio privato su Cloudflare; senza codice o con un codice errato tutti gli indirizzi provati rispondono 403. Preparata la prova dei video privati: `/video/<nome>` controlla il codice e rimanda a Backblaze B2 con un indirizzo firmato valido sei ore; i video non transitano da Cloudflare. Si usa l'interfaccia S3 di Backblaze, perché quella nativa non risponde 206 alla richiesta iniziale `bytes=0-`. Le credenziali sono segreti del progetto Pages, mai nel repository. Senza codice il prototipo usa ancora la release GitHub.

- **26 dicembre 2026 alle ore 14:04:36 CET:** RD-17, prova dell'archivio privato approvata dall'utente. `archive-worker.mjs`, copiato come `_worker.js` nei file del sito, consegna i file solo a chi invia il codice; senza il segreto `READER_CODE` blocca tutto. Il codice si inserisce una volta per dispositivo in `prototype.html`, resta nel browser e viaggia nell'indirizzo (`?k=`), perché un header richiederebbe un preflight non garantito da Background Fetch. Senza codice il prototipo usa Archive.org e lo segnala. Scartato Cloudflare Access: può chiedere un metodo di pagamento. Per i video, candidato Backblaze B2 privato (10 GB gratuiti, iscrizione senza carta, permessi temporanei e lettura parziale), al posto di GitHub Releases che resta pubblico: da provare dopo le immagini, senza carta e con limiti di spesa a zero.

- **26 dicembre 2026 alle ore 13:59:01 CET:** RD-17, chiarimento utente: Archive.org non va eliminato, resta la fonte di riserva selezionabile con il pulsante. Rimossa dalla ROADMAP la decisione aperta, che era errata; RL-29 resta invariata.

- **26 dicembre 2026 alle ore 13:56:33 CET:** RD-17, decisione utente: «Pre-caching» è la prima opzione dell'elenco, con entrambe le fonti. Cambia solo la posizione.

- **26 dicembre 2026 alle ore 13:48:32 CET:** RD-17: a scheda aperta ma non selezionata il download continua, per decisione utente, anche con «Pre-caching» spento; a Reader chiuso no. Corretto nel solo prototipo il rallentamento a circa un file al secondo: la pausa dopo ogni file usa `MessageChannel` invece di un timer da 0 ms, che i browser rallentano nelle schede nascoste. Il motore condiviso e il Reader normale, con la stessa pausa, restano invariati.

- **26 dicembre 2026 alle ore 13:40:28 CET:** RD-17, decisione utente: «Pre-caching» non è più una sotto-opzione del download globale ma un'opzione autonoma, che lavora insieme a qualunque opzione attiva (regola aggiornata in RL-30). Affida al browser solo ciò che le opzioni accese richiedono: copertine, fascicolo aperto per ultimo, catalogo. «Pausa» o un'opzione spenta fermano il gruppo in corso, che viene ricreato con i soli file ancora richiesti; aprire un altro fascicolo non lo interrompe. L'annullamento dal browser spegne l'opzione, perché senza download globale «Riprendi» non esiste. Il cambio di fonte ferma tutto in modo esplicito. Prova video, due misure dell'utente: da GitHub Releases i video partono dopo 0,76–1,7 s (10 MB) e 3,04–4,2 s (41 MB); salto avanti fino a 2,33 s e fra 8,64 e 19,97 s, causa non accertata. Un video di 9 MB da Archive.org non è partito entro 90 s.

- **26 dicembre 2026 alle ore 13:28:00 CET:** RD-17, video: esclusi da Cloudflare Pages gratuito, che dichiara di non supportare file grandi come i video. L'utente li considera indispensabili: candidato GitHub Releases (meno di 2 GiB per file, 1.000 file per release, nessun limite dichiarato di spazio totale e traffico; 751 video per 7 GB). Preparati `video-test.html` e `video-source.js`, che nel prototipo collega due filmati del fascicolo 132 a video neutri, con cartella locale prioritaria e Archive.org come riserva. La release `rd17-video-test` va creata dall'utente: la sessione non ha il permesso. Senza CORS questi video non possono entrare nella cache.

- **26 dicembre 2026 alle ore 13:23:10 CET:** RD-17, decisioni utente: cache utilizzabile con entrambe le fonti e «Pre-caching» come sotto-opzione del download globale. Con Archive.org il prototipo usa ora la cache di produzione RD-13 senza modifiche, evitando doppi download e segnalibri incompatibili; il cambio di fonte ricarica la pagina. Con Cloudflare il pre-caching affida gruppi fino a 500 MB a Background Fetch tramite un Service Worker con ambito limitato a `diagnostics/rd17/`. Mentre il browser lavora il globale attende; alla riapertura prosegue; se l'utente annulla dalla notifica il globale va in pausa. In `engine.js` due agganci facoltativi (`deferred`, `groupOf`), non usati in produzione: loader invariato `v=9`. Un pacchetto mancante conta come un solo errore. Limite: a Reader chiuso è previsto un solo gruppo per volta.

- **26 dicembre 2026 alle ore 12:59:55 CET:** Decisione utente per il prototipo RD-17: pulsante di scelta tra Cloudflare e Archive.org in «File locali» (deroga registrata in RL-30) e cache adattata al nuovo archivio, al posto della cache spenta. `diagnostics/rd17/archive-cache.js` riusa il motore RD-13 senza modificarlo: una richiesta per pagina, catalogo ricavato dall'indice dell'archivio, database e preferenze separati, cache a riposo con Archive.org. In `ui.js` il nome della fonte nei messaggi è ora configurabile; in produzione resta «Archive.org», quindi il loader rimane `v=9`. Il prototipo usa indirizzi senza `index.html` per non entrare nella sessione condivisa. Suite 199/199.

- **26 dicembre 2026 alle ore 12:55:06 CET:** RD-17: prototipo del Reader (home e fascicoli 1, 12, 132) collegato all'archivio di prova `cinefex-reader-db.pages.dev` tramite `diagnostics/rd17/reader-archive.js`, attivo solo con `?rd17-prototype=1`. Ordine: cartella locale, archivio, Archive.org; cache RD-13 non avviata in quelle pagine; `local-source.js` invariato. Prima prova dell'utente su PC Windows: pagina completa in 0,29 s con un pacchetto per pagina contro 6,70 s di Archive.org, 24 confronti vinti su 24, 0 errori contro 2. Letture parziali non supportate: scartati i pacchetti grandi. Suite 192/192.

- **26 dicembre 2026 alle ore 12:38:24 CET:** Aperta RD-17 su richiesta dell'utente e preparata la prova in `diagnostics/rd17/`: generatore di 55 immagini neutre con i pesi reali di 12 pagine e 12 copertine, pagina di misura e 6 test. Confronta Archive.org con file singoli, pacchetto per pagina e lettura parziale di un pacchetto grande. Nessun file della rivista caricato, Reader e RD-13 invariati. Esclusi: R2 e Firebase Storage (possibili addebiti), Firebase Hosting e Supabase (quote insufficienti), GitHub Releases (senza CORS secondo segnalazioni), più siti GitHub Pages (rifiutati dall'utente). La ricompressione senza perdita è inutile: 0–0,1% su 20 file; i doppioni valgono circa 220 MB.

- **26 dicembre 2026 alle ore 05:18:27 CET:** Decisione utente (loader `v=9`): cambiato l'ordine di download RD-13. Prima alternava pagine avanti e indietro e il Globale partiva sempre dal fascicolo 1; ora scarica le pagine successive, poi le precedenti, poi i fascicoli successivi a quello aperto fino al 172 e infine quelli dall'1. Il segnalibro numerico `cursor` è sostituito dall'elenco dei blocchi completati `done`, valido con qualsiasi punto di partenza `from`. Suite 178/178; ordine e completezza verificati su un campione di 2.234 file del catalogo reale da tre punti di partenza.

- **26 dicembre 2026 alle ore 04:40:41 CET:** Documentazione riallineata allo stato reale su richiesta dell'utente. RD-14: issue 4 iniziata ma ferma per quota, Worker Cloudflare confermato attivo, terza dispatch #64 riconosciuta, controllo del mattino spostato dopo le 09:05. RD-13: sviluppo e audit conclusi, restano le prove dell'utente; aggiunta al piano manuale la prova di «Cancella cache». Corretto lo stato superato in `docs/IMAGE-DELIVERY-PLAN.md`.

- **26 dicembre 2026 alle ore 04:34:18 CET:** Corretto il backoff RD-14: alla scadenza il cooldown veniva cancellato insieme al conteggio, quindi i 429 non classificabili attendevano sempre un'ora invece di 1/2/4/8/11. Il record scaduto ora resta fino al completamento del fascicolo. Le attese indicate da Google (`RetryInfo`, `Retry-After`, RPD) si applicano senza moltiplicatore, come prevede RL-06, e azzerano il conteggio. Stato di issue 4: le run #61 e #62 del 25 dicembre si sono fermate per 429 dopo 8 e 2 chiamate; le successive sono state saltate dal cooldown.

- **26 dicembre 2026 alle ore 04:27:21 CET:** `README.md` riscritto in forma breve: l'utente non vuole tabelle di confronto con l'originale né informazioni ripetute. Mantenere questo criterio nelle modifiche future.

- **26 dicembre 2026 alle ore 04:23:43 CET:** `README.md` riscritto su richiesta dell'utente per chi non conosce l'app né il progetto originale: fork e differenze verificate sulla cronologia Git, uso, cache RD-13 e diagnostica; parti tecniche in fondo. Rimosso il rimando a `scripts/verify-package.py`: segnala oltre 10.000 falsi errori perché non prevede i ReadingView nativi e i tipi di file aggiunti dal fork; le verifiche indicate sono quelle di `pages.yml`.

- **26 dicembre 2026 alle ore 03:53:35 CET:** Decisione utente (loader `v=8`): il Globale RD-13 salta i file danneggiati o mancanti invece di fermarsi, così la lettura continua a essere salvata. Si ferma soltanto dopo cinque file consecutivi non validi. Suite 177/177.

- **26 dicembre 2026 alle ore 03:50:22 CET:** Audit di integrità e sicurezza della cache RD-13 di produzione. Corretti: un file sempre in errore di rete bloccava tutte le code; una copertina rovinata in archivio non veniva mai ricontrollata; «Cancella cache» attendeva le altre schede (ora sospese con la chiave `clearing`); chiudendo il sito durante la cancellazione il Globale tornava «non avviato»; un file integro poteva essere riscritto; le preferenze potevano andare perse con `localStorage` pieno. Aggiunta una prova di stress permanente con due schede e guasti casuali. Catalogo: 55.655 file, 63.907 confronti con i dati delle pagine, nessuna discordanza. Restano aperti: con il solo Globale un file danneggiato mette in pausa anche il salvataggio della lettura; il CRC32 rileva errori ma non manomissioni intenzionali; nessuna prova in un browser reale. Suite 176/176.

- **26 dicembre 2026 alle ore 03:45:14 CET:** Decisione utente: dopo «Cancella cache» le opzioni RD-13 accese ripartono subito, senza doverle spegnere e riaccendere. Rimosso `coversSuppressed` dal motore di produzione, quindi le copertine già bloccate da una cancellazione precedente ripartono all'apertura; il prototipo conserva la regola precedente. Il Globale in pausa per scelta dell'utente resta in pausa.

- **26 dicembre 2026 alle ore 03:41:46 CET:** Su segnalazione dell'utente (loader `v=7`): la diagnostica RD-13 torna a quattro categorie; le immagini appena mostrate sono contate in Copertine o Prefetch, mentre la corsia `seen` resta solo interna. Corretta la scritta «Lettura dell'elenco…», che restava fissa dopo «Cancella cache» e una riapertura perché l'elenco non veniva caricato: ora compaiono il conteggio e il motivo dell'arresto.

- **26 dicembre 2026 alle ore 03:35:20 CET:** RD-13 (loader `v=6`): le immagini mostrate vengono salvate subito con qualunque opzione attiva e senza un secondo download. Prima, la visualizzazione e la cache facevano due richieste: Archive.org risponde con `Vary: Origin` ai file negli ZIP, quindi il browser non riusava la copia. Ora `loader.js` e `page-bridge.js` aggiungono `crossorigin` prima del caricamento e il motore usa `force-cache`, utile anche perché il reindirizzamento di Archive.org alterna i server. Se una copia del browser non è integra il file viene richiesto una volta con `reload`; se il caricamento CORS fallisce la pagina riprova come prima. Scartata, su indicazione dell'utente, la variante che modificava `local-source.js` e mostrava l'immagine solo a download finito. Suite 168/168; il riuso effettivo nel browser resta da confermare con la prova manuale.

- **26 dicembre 2026 alle ore 03:14:11 CET:** Su richiesta dell'utente, «Precaricamento copertine» di produzione (loader `v=5`) esteso da 172 a 2.195 immagini (470 MB): copertine, storie di Esplora e pannello laterale, schede Aziende e Pubblicità. `build-sharded-manifests.mjs` genera `covers.json` dai dati delle pagine, con la stessa scelta di `titles.js`: se cambia quella logica va aggiornata anche `coverImages`. Tutte le immagini erano già nel catalogo, ma il Globale saltava le 172 copertine: ora le include, e le sessioni precedenti ricontrollano il catalogo una volta. Suite 164/164; elenco confrontato con le immagini mostrate dalle pagine reali in jsdom.

- **26 dicembre 2026 alle ore 02:58:22 CET:** Su richiesta dell'utente, attribuzione, versione indipendente e avviso sulle traduzioni IA nel pannello «Informazioni su questo lettore» sono riuniti in un'unica breve descrizione, in inglese e in italiano. Sostituisce le due sezioni separate ripristinate in precedenza. L'avviso breve in «Comandi di lettura» e la sezione «File locali» restano invariati. Aggiornate le cache key di `reader-info.js` (`view5`) e `i18n.js` (`22`).

- **26 dicembre 2026 alle ore 02:47:56 CET:** Su segnalazione dell'utente, il pannello «Spazio di archiviazione» di produzione (loader `v=4`) riprende lo stile del prototipo già approvato: slider con traccia e cursore personalizzati, campo del limite, caselle e spaziature. Nessuna modifica al motore. Resa visiva da confermare nel browser.

- **26 dicembre 2026 alle ore 02:43:09 CET:** Su richiesta dell'utente, la liberazione dello spazio RD-13 funziona soltanto con almeno un'opzione accesa. L'unico caso non conforme era una riduzione del limite interrotta e ripresa alla riapertura con tutto spento; ora attende. «Cancella cache» resta un comando esplicito sempre disponibile.

- **26 dicembre 2026 alle ore 02:42:12 CET:** Correzione dell'utente alla regola di pausa RD-13 pubblicata con `7f254871` (loader `v=3`): con il solo Globale acceso e in pausa, il Reader torna al percorso predefinito da Archive.org, senza leggere né scrivere la cache. Prefetch resta indipendente. L'arresto per spazio esaurito (`limit`) resta distinto dalla pausa e consente alla lettura di salvare e liberare spazio; dopo un aumento del limite lo stato rimane fino a «Riprendi». Suite 162/162.

- **26 dicembre 2026 alle ore 02:31:50 CET:** Su decisione dell'utente, cambiate le regole di priorità e spazio della cache di produzione RD-13 (loader `v=2`). La lettura salva l'intero fascicolo e usa i file salvati con Prefetch oppure Globale ON, anche in pausa o al limite: prima, con il solo Globale, al limite la cache smetteva di funzionare. Solo la lettura libera spazio, anche quando è il browser a esaurirlo; bulk e copertine controllano lo spazio prima di scaricare. L'ordine di eliminazione usa `issueUse` (ultima apertura per fascicolo) e gli issue registrati nei record, senza riscrivere i Blob; i record salvati in precedenza senza issue usano la data di salvataggio. Il fascicolo si scarica dalla pagina corrente verso le vicine. Nei file senza numero di pagina (circa il 6%) la vicinanza non è ricavabile e vanno in fondo, salvo quando sono nella pagina aperta. Suite 160/160; prototipo, File locali e video invariati. Nessuna prova in un browser reale.

- **26 dicembre 2026 alle ore 02:16:57 CET:** Su approvazione dell'utente, pubblicata su `main` la cache di produzione RD-13 (commit `6f1c89fe`). Deploy Pages `51876129665` e suite RD-13 `51876129642` riusciti; 197 file del sito (moduli, 176 pagine e catalogo) identici a quelli attesi dal repository. RD-13 resta IN CORSO per la verifica breve e il pilota prestazionale sui dispositivi; nessun download globale avviato.

- **26 dicembre 2026 alle ore 02:14:36 CET:** RD-13: implementata la cache di produzione di immagini e font per tutti i 172 issue, home, Browse, Search e `session.html` in `assets/js/media-cache/`. È codice nuovo e non una promozione di `reader-cache.js`: il prototipo tiene in RAM l'intero catalogo e rilegge tutto il database a ogni trasferimento, incompatibile con RL-30 su 55.655 risorse, e deve restare isolato. Il fascicolo aperto usa i metadati di `ISSUE.localAssets`; il globale carica un blocco di catalogo alla volta. Opzioni spente per default; interruttore centrale `ENABLED` in `loader.js`. In produzione un file danneggiato mette in pausa il globale ma «Riprendi» prosegue oltre; un errore di rete sposta il file in fondo alla sua coda. Corretto `font-source.js`: chiedeva quattro font in un messaggio, ma `local-source.js` risponde a un solo URL, quindi tre font non arrivavano mai da cartella locale o cache. Suite 153/153 test; prova del motore su 10 file reali di Archive.org, inclusi i 4 font, riuscita. Archive.org dichiara tipi MIME non affidabili per i font negli ZIP: per loro valgono dimensione e CRC32. `local-source.js`, `reader-info.js`, `remote-media.js`, video e prototipo invariati. Nessuna prova in un browser reale: restano pubblicazione, verifica breve e pilota prestazionale.

- **26 dicembre 2026 alle ore 02:14:36 CET:** Decisione utente: i video restano esclusi dalla cache per il momento. Verificato su tutti i 172 issue e sul catalogo, con test automatico permanente. Aggiunta RD-16 per l'estensione futura ai video.

- **26 dicembre 2026 alle ore 01:32:46 CET:** La suite RD-13 `51871311076` ha superato 129/129 test, inclusi i nuovi test per il pruning sicuro degli shard e la partizione del catalogo. Il deploy Pages `51871311156` è riuscito: il builder ha generato 11 shard (blocchi da 16 issue), `shared-assets.json`, `home-covers.json` e `manifest-index.json`, con 55.651 immagini, 4 font, 172 copertine e 7.593.418.957 byte dichiarati. Gli shard sono stati inclusi nell'artefatto Pages; nessun asset Archive.org è stato scaricato. Il runtime non li consuma ancora e la produzione resta disattivata.

- **26 dicembre 2026 alle ore 01:30:59 CET:** Aggiunti `scripts/rd13/build-sharded-manifests.mjs` e i relativi test di partizionamento. Il builder prepara 11 shard per blocchi di 16 fascicoli, un file separato per i quattro font condivisi, un file per le 172 copertine e un indice compatto; gli URL presenti in più blocchi vengono inclusi soltanto negli shard interessati e deduplicati per URL al merge runtime. Il workflow Pages ora esegue i test RD-13 e genera gli shard durante la build, senza inserire nel repository il manifest unificato da 55.655 record. ROADMAP aggiornata. La run Pages `51871171987` e la suite RD-13 `51871171969` sono ancora in corso al momento della registrazione: nessun esito CI o deploy viene anticipato. Il runtime non consuma ancora gli shard, il loader resta prototipo-only e il bulk non è stato attivato.

- **26 dicembre 2026 alle ore 01:04:02 CET:** Esteso `diagnostics/rd13/core.js` con `appendAssets(items)` per preparare il caricamento progressivo dei manifest: deduplicazione URL, fusione delle attribuzioni agli issue, rifiuto dei metadati in conflitto e accodamento degli asset aggiunti mentre la sessione globale è attiva. Aggiunti tre test di regressione per queste condizioni. Il workflow Node 20 `51868142417` è terminato con successo. La modifica non integra ancora gli shard nel runtime: il caricamento resta limitato al manifest pilota e il loader continua a essere prototipo-only; nessuna attivazione produzione o trasferimento globale è avvenuto.

- **26 dicembre 2026 alle ore 00:58:17 CET:** Aggiunti `scripts/rd13/build-production-manifest.mjs`, `scripts/rd13/audit-archive-metadata.mjs` e il workflow read-only `.github/workflows/rd13-archive-audit.yml`. Il run Actions `51867386215` ha completato con successo la validazione strutturale del manifest e l'audit dei metadati ufficiali Archive.org: 43/43 item, 160/160 ZIP e 2.025/2.025 file diretti trovati; nessun mismatch di dimensione/CRC32 e nessun checksum diretto mancante. Il manifest unificato contiene 55.655 URL unici (55.651 immagini, 4 font), 7.593.418.957 byte e massimo 9.295.847 byte per asset. L'audit non ha scaricato gli ZIP né verificato i byte dei membri. Il runtime di produzione non è stato ancora modificato; il prototipo resta isolato e nessun bulk è partito. ROADMAP aggiornata con il gate metadati completato e i prerequisiti runtime/pilota ancora aperti.

- **26 dicembre 2026 alle ore 00:53:01 CET:** Ricevuta l'approvazione esplicita dell'utente al rollout globale RD-13. La verifica della documentazione tecnica mostra tuttavia che `data/rd13/manifest-candidate.json` è ancora `candidate-not-approved`: l'audit Archive.org per 43 identificativi, 160 ZIP e 2.025 file diretti è preparato ma non eseguito; la stessa scheda dichiara aperti i gate CORS/storage effettivo e prestazioni, e non sono state confrontate le risorse con i byte delle fonti. In conformità a RL-29, l'approvazione non autorizza a saltare questi prerequisiti né ad avviare il bulk. ROADMAP aggiornata: procedere con la validazione del manifest e un pilota limitato prima dell'attivazione globale; download sempre opt-in, prototipo conservato e isolato. Nessuna modifica runtime o trasferimento avviato.

- **26 dicembre 2026 alle ore 00:52:03 CET:** L'utente conferma che il Reader normale funziona correttamente sulle pagine aperte senza parametro prototipo, completando la verifica browser del percorso legacy dopo l'audit statico rollback/flag RD-13 (10 controlli). Aggiornata ROADMAP: il gate rollback/flag è superato; RD-13 resta IN CORSO esclusivamente in attesa dell'approvazione esplicita al rollout globale. Il prototipo resta conservato e isolato secondo RL-30. Nessuna modifica al runtime e nessun download massivo avviato.

- **26 dicembre 2026 alle ore 00:50:37 CET:** Decisione utente: conservare permanentemente il prototipo RD-13 anche dopo l'eventuale applicazione delle modifiche al Reader principale. Il prototipo, i suoi moduli, loader, test, database/flag isolati e modalità di attivazione devono restare disponibili come ambiente separato riutilizzabile per future modifiche, confronti e regressioni. La promozione in produzione non autorizza la sua eliminazione. Aggiornata la regola RL-30 in `AGENTS.md`; nessuna modifica al runtime e nessun dato/cache eliminato.

- **26 dicembre 2026 alle ore 00:48:01 CET:** Registrato il rapporto manuale PC RD-13: esito positivo («Sì») per tutti e cinque i test — priorità Reader e navigazione; precaricamento delle 172 copertine; File locali e cancellazione cache; chiusura durante un trasferimento; errori RD-13 e fallback Archive.org. Nessuna nota aggiuntiva segnalata. Aggiornati ROADMAP e piano `diagnostics/rd13/MANUAL_TEST_PLAN.md`, marcando completata la verifica manuale PC; le procedure restano come riferimento e non vanno ripetute. La sessione Android era già completata. RD-13 resta IN CORSO: rimangono il gate di rollback/flag e l'approvazione esplicita del rollout globale. Nessuna modifica al runtime e nessun bulk globale avviato.

- **26 dicembre 2026 alle ore 00:42:38 CET:** Registrata la sessione manuale Android RD-13 comunicata dall'utente in un unico rapporto: Lenovo TB-8705F, 13/13 verifiche positive (incluso tetto globale configurato a 6 GB); Pixel 10a, 12/12 verifiche positive. Su entrambi: Reader e navigazione issue 1, immagini/font, pilota limitato, lettura durante trasferimento, pausa/ripresa, chiusura/riapertura PWA, conservazione e disponibilità offline delle risorse completate, fallback Archive.org dopo il ripristino rete, cartella locale se configurata e assenza di errori/blocchi. Nessuna nota o anomalia segnalata. Contrassegnato superato il solo gate Android RL-30 in ROADMAP; restano aperti i test PC dettagliati, il gate rollback/flag e l'approvazione del rollout. Nessuna modifica al runtime e nessun bulk globale avviato.

- **26 dicembre 2026 alle ore 00:38:47 CET:** Riallineata la baseline automatica RD-13 dopo il commit che ha aggiornato le asserzioni alla cache key `rd13-pilot-42`: il workflow `51863324916` ha superato 121/121 test Node (0 falliti, 0 annullati) e il deploy Pages `51863324945` è riuscito sullo stesso commit `1ac6039eb95e6c57b1093c751d3c4de0eccd8c9e`. Il runtime e il prototipo non sono stati modificati in questa verifica. Restano distinti e aperti i controlli manuali browser e il gate Android RL-30; il superamento CI non autorizza il rollout globale.

- **26 dicembre 2026 alle ore 00:19:30 CET:** Riallineate esclusivamente le asserzioni statiche RD-13 alla cache key `rd13-pilot-42` presente nel prototipo ripristinato. La suite sul commit di ripristino aveva 116/121 test superati; tutti e cinque i fallimenti derivavano da aspettative obsolete `rd13-pilot-41` nei test, non da errori runtime. Nessun modulo applicativo, loader, Reader, cartella locale o percorso video modificato. La suite completa deve essere rieseguita sul nuovo commit prima di considerare superato il gate automatico.

- **25 dicembre 2026 alle ore 23:25:58 CET:** Corretto il recupero RD-13 dagli errori transitori di rete/CORS: il trasferimento fallito viene riaccodato nella corsia originaria, il Globale resta `running` per errori NETWORK e HTTP 429/5xx, e i retry automatici applicano backoff esponenziale limitato a 3–60 secondi. Gli eventi `online`/ripristino connessione anticipano il retry; un trasferimento riuscito azzera il backoff. Reader, Prefetch, copertine e Globale possono riprendere senza intervento manuale; gli errori non transitori continuano a sospendere il Globale per sicurezza. Aggiornata la cache key del loader nel prototipo home e negli issue 1/12/132 e aggiunte regressioni statiche e di scheduler. Il test browser reale resta da eseguire; nessuna verifica manuale o deploy è dichiarata in questo commit.\n\n- **25 dicembre 2026 alle ore 23:09:54 CET:** Precisato il requisito RD-15 su decisione dell'utente: la modalità offline è autonoma e indipendente sia da «File locali» sia dal download automatico RD-13. In entrambi i casi devono essere disponibili offline shell, UI EN/IT, tutti i testi dei fascicoli 1–172 in Reading Mode e i font corretti per UI e lettura. Con cartella locale completa e autorizzata, il Reader usa i contenuti e gli asset presenti per consultare i fascicoli coperti senza download remoto; senza cartella locale, immagini e video sono disponibili soltanto se già scaricati, mentre testi e navigazione restano utilizzabili. Aggiornati i requisiti normativi RL-14 e la scheda RD-15; nessuna modifica al runtime, nessuna implementazione offline dichiarata.

- **25 dicembre 2026 alle ore 23:05:13 CET:** Verificata la fattibilità della modalità offline PWA: Service Worker e Cache API possono rendere disponibili shell, navigazioni e risorse già memorizzate su HTTPS, senza APK o app Windows; IndexedDB può conservare dati strutturati. La cartella locale esistente resta soggetta ai permessi File System Access API e non garantisce accesso senza riconnessione su ogni browser/dispositivo. Aggiunta RD-15, distinta da RD-13, per progettare e implementare shell offline, navigazione e contenuti effettivamente predisposti, con gestione permessi, quote, versionamento e rollback. Nessun runtime modificato e nessuna modalità offline dichiarata già disponibile.

- **25 dicembre 2026 alle ore 22:54:53 CET:** L'utente conferma che sul Lenovo TB-8705F il box di stato RD-13 viene visualizzato correttamente e con il colore previsto. Registrato come verifica visiva positiva del box sul dispositivo datato; non equivale al superamento della sessione Android RL-30, che resta aperta per navigazione, immagini/font, pilota limitato, pausa/ripresa, chiusura/riapertura, disponibilità offline e fallback Archive.org.

- **25 dicembre 2026 alle ore 22:46:50 CET:** Completata l'invalidazione della cache RD-13: aggiornato il riferimento esterno al loader nelle quattro pagine di ingresso (home e issue pilota 1, 12, 132) alla versione 39. La prima esecuzione CI aveva correttamente rilevato che il loader aggiornato internamente non sarebbe stato caricato se la pagina avesse riutilizzato la versione 38 dalla cache.

- **25 dicembre 2026 alle ore 22:44:59 CET:** Allineati anche i test d'integrazione e del precaricamento copertine alla nuova cache key RD-13 (`rd13-pilot-39`); i test precedenti richiamavano ancora la versione 38 e causavano falsi negativi dopo l'invalidazione della cache.

- **25 dicembre 2026 alle ore 22:44:25 CET:** Rifinito il controllo statico RD-13 affinché verifichi l'ordine effettivo delle proprietà CSS (sfondo prima del colore del testo); nessuna modifica al runtime o alla palette.

- **25 dicembre 2026 alle ore 22:42:47 CET:** Corretto il contrasto dei box di stato RD-13: il verde di cartella collegata e il rosso degli errori ora usano palette leggibili distinte per tema chiaro e scuro, evitando testo scuro su fondi scuri. La visualizzazione del box verde resta intenzionalmente subordinata a `CinefexSources.status().connected`; con cartella scollegata o in attesa di permessi non compare, salvo un errore RD-13 indipendente. Incrementata la cache key del runtime per distribuire subito gli stili aggiornati e aggiunto un test statico per palette e gate di visibilità.

- **25 dicembre 2026 alle ore 21:31:38 CET:** Corretta la valutazione RD-13 del Lenovo TB-8705F: non è escluso dal bulk globale. Il piano manuale ora lo considera candidato al download globale progressivo con budget massimo dedicato di 6 GB, rispetto agli 8,41 GB liberi rilevati (margine teorico di circa 2,4 GB, non garanzia di spazio fisico). Il test verifica il rispetto del tetto e l'arresto sicuro su quota insufficiente, senza richiedere il download dell'intero catalogo o il consumo del budget. Allineata la sintesi tecnica in ROADMAP; nessun runtime modificato e nessun test dichiarato superato.

- **25 dicembre 2026 alle ore 21:26 CET:** Riconciliato `diagnostics/rd13/MANUAL_TEST_PLAN.md` con i gate manuali RD-13 già presenti nella ROADMAP e nel CHANGELOG del 23 dicembre, e con RL-30. La prima stesura aveva semplificato alcune prove: mancavano la navigazione same-tab home→issue 1/12/132 e la persistenza dello stato globale, la transizione/riconnessione della cartella durante un trasferimento, l'esecuzione controllata di «Cancella cache», il test degli errori naturali/fallback e il comportamento della cartella locale nella sessione Android; inoltre l'offline Android era formulato come facoltativo. La versione corretta ripristina questi controlli senza ripetere le verifiche isolate già superate e mantiene il divieto di errori artificiali e download massivo Android. ROADMAP e CHANGELOG aggiornati; nessun runtime modificato e nessun test manuale dichiarato superato.

- **25 dicembre 2026 alle ore 21:23:47 CET:** Aggiunto `diagnostics/rd13/MANUAL_TEST_PLAN.md` come procedura manuale RD-13 in sei prove, con esiti uniformi (Sì/Problemi/Non eseguito) e raccolta in un unico rapporto. La sezione RD-13 della ROADMAP rimanda ora al piano dettagliato. La sequenza copre priorità Reader e scheduler sui tre issue pilota, precaricamento delle 172 copertine, protezione della cartella locale, chiusura/riapertura durante un trasferimento e una sessione consolidata su ciascun dispositivo Android (Lenovo TB-8705F e Pixel 10a). Non sono stati eseguiti test manuali né modifiche al runtime; RD-13 resta IN CORSO. La sequenza non autorizza il download massivo e non sostituisce i gate residui di cancellazione cache, rollback e rollout.

- **25 dicembre 2026 alle ore 21:13 CET:** Formalizzato in ROADMAP il piano di approvazione RD-14 e riconciliato il calendario dei controlli con l'effettivo funzionamento del Worker Cloudflare. Evidenze confermate: Cron Trigger `*/15 * * * *` con invocazioni osservate alle 19:00, 19:15, 19:30, 19:45 e 20:00 CET; dispatch GitHub #62 e #63 accettate a distanza di circa un'ora. La run #63 (`workflow_dispatch`) si è conclusa con successo tecnico ma il gate cooldown ha saltato traduzione e commit. Al controllo delle 21:05 il manifest issue 4 risultava ancora `not_started`; il connettore non ha restituito un elenco run aggiornato oltre la #63, quindi non sono state attribuite ulteriori esecuzioni o la scadenza del cooldown. ROADMAP ora distingue i gate: A scheduler/anti-duplicazione; B ripresa live; C completamento editoriale issue 4; D selezione automatica issue 5; E rimozione del solo trigger `schedule`; F approvazione finale e ritiro RD-14. Il calendario è fissato al 26 dicembre 09:00 e 15:00 e, se i gate sono superati, al 27 dicembre 09:00 Europe/Rome. Gli orari sono controlli richiesti dall'utente, non promemoria automatici: ChatGPT non può avviare verifiche o inviare messaggi tra una conversazione e l'altra. Nessuna modifica al workflow o al Worker è stata effettuata in questa voce.

- **25 dicembre 2026 alle ore 17:25 CET:** Il dry-run read-only `51812934764` è terminato con successo: suite completa, Reader View, sintassi JavaScript, pipeline e audit superati sul commit `677275955f09b316a3aa1542784852957e104cbc`. Rilevato il blocco residuo della continuità live: il repository è un fork pubblico, non compare alcun run `schedule` nella cronologia verificata e GitHub documenta che la pianificazione è disabilitata per default sui fork. L'API restituisce `state: active`, ma ciò non dimostra l'avvenuta attivazione del trigger pianificato. Registrata in ROADMAP la necessità di abilitare `schedule` dal pannello Actions prima della prova live post-cooldown.


- **25 dicembre 2026 alle ore 17:14 CET:** Rafforzato il gate metadati RD-14: la normalizzazione dei tag Reader rimuove duplicati e riposiziona sempre `issue-localization.js` dopo `data.js`, prima di `reader.js`, e `i18n.js` dopo il bootstrap; il gate di pubblicazione rifiuta tag mancanti o fuori ordine. Aggiunto un test di regressione per tag duplicati/misordinati. Il dry-run read-only Actions `51811983121` ha superato suite completa, Reader View, sintassi JavaScript, pipeline e audit. La checklist RD-14 ora distingue i controlli automatici superati dalla prova live positiva post-cooldown ancora necessaria; la verifica browser manuale non è un gate per `translation_complete` secondo RL-10.


- **25 dicembre 2026 alle ore 16:50 CET:** Verifica read-only finale #305 superata sul commit `e45e05e94996062c1e60d2699f8b85eb350a6990`: 147 test unitari, struttura Reader View, sintassi JavaScript, preparazione issue e audit tutti riusciti. Esteso a 10 minuti il timeout del workflow dry-run e aggiunti i moduli Gemini/cooldown ai trigger di verifica; il workflow dry-run è escluso dai trigger live, così la manutenzione non consuma quota Gemini.

- **25 dicembre 2026 alle ore 16:34 CET:** Rafforzato RD-14: il planner applica il gate sequenziale RD-03 → RD-05 (issue 4–10) → RD-07 (issue 11–172); il completamento di RD-05/RD-07 aggiorna automaticamente ROADMAP, registro e CHANGELOG nello stesso commit, solo quando ogni issue dell'intervallo ha `translation_complete: true`. Dopo HTTP 429 il run termina senza altre chiamate, conserva checkpoint e cooldown nella cache Actions; il workflow si risveglia ogni ora, rispetta `RetryInfo`/`Retry-After`, attende il reset Pacific per RPD e usa backoff progressivo 1/2/4/8/11 ore per 429 non classificabili consecutivi, con tetto di 11 ore. Anche l'avvio manuale rispetta il cooldown. Il dry-run read-only #301 ha superato la suite di 144 test, i controlli Reader View/JavaScript, la preparazione issue e l'audit; nessuna chiamata Gemini live è stata eseguita.

- **25 dicembre 2026 alle ore 16:21 CET:** Completata RD-03: il metodo editoriale calibrato sul fascicolo 3 è formalizzato in RL-10 e nel flusso RD-14, con generazione, confronto bilingue, revisione monolingue iterativa, correzione e nuova valutazione indipendente; le otto dimensioni richiedono almeno 4/5 e zero errori critici. Il metodo è lo standard obbligatorio per tutti i fascicoli 1–172, mentre l'applicazione concreta procede nelle fasi successive. La verifica umana/browser resta separata e non blocca `translation_complete`. Rimossa RD-03 dalle attività aperte e ritirato il codice nel registro; avviata RD-05 (fascicoli 4–10) come prossima fase. RD-07 (11–172) resta successiva. La retro-review degli issue 1–2 resta differita a dopo la sequenza 3–172, come previsto da RL-10.

- **25 dicembre 2026 alle ore 16:15 CET:** Riverificata la localizzazione del fascicolo 3: `data.js` e `catalog.js` contengono già i titoli italiani, ma `issues/3/index.html` non caricava `issue-localization.js` né `i18n.js`, quindi la sidebar continuava a mostrare i titoli inglesi. Installati gli script nell'ordine previsto e integrato il caricamento nel commit atomico RD-14 per ogni fascicolo. L'agente blocca la certificazione se manca anche un solo titolo italiano o uno dei due script; il badge non può sparire prima di questo gate. Nessuna modifica alle traduzioni dei contenuti.

- **25 dicembre 2026 alle ore 16:08 CET:** Confermato il round-trip dopo un HTTP 429 reale: il run successivo ha ripristinato 94.202 byte dalla cache salvata dal run precedente, ha ripreso l'unità di revisione senza rigenerare le traduzioni e si è fermato nuovamente dopo una sola chiamata per il limite 429. Nessuna scrittura editoriale issue 4. La ripresa dopo quota è ora verificata end-to-end; la roadmap registra il checkpoint issue 4 in attesa del reset Free Tier del 26 dicembre alle 00:00 Pacific (09:00 CET), con cron alle 09:17 UTC.

- **25 dicembre 2026 alle ore 16:06 CET:** Il run live issue 4 ha superato tutti i preflight e, con lo schema JSON esplicito del revisore, non ha registrato errori di formato; si è arrestato dopo 6 chiamate Gemini per HTTP 429. Il workflow ha rispettato l'arresto immediato, senza retry né scritture editoriali, e ha salvato 94.202 byte di checkpoint nella cache Actions. Il manifest resta invariato e l'issue 4 non è pubblicato. In base a RL-06 non sono consentiti altri tentativi prima del reset Free Tier; la pianificazione giornaliera è 09:17 UTC del 26 dicembre (10:17 CET), quando riprenderà dal checkpoint più recente.

- **25 dicembre 2026 alle ore 16:03 CET:** Il run live issue 4 ha superato i preflight, ma il revisore ha restituito JSON malformato dopo una sola chiamata; la cache ha salvato 89.388 byte e non è stata eseguita alcuna scrittura editoriale. Le correzioni del parser non hanno eliminato la risposta non valida. Separato quindi il percorso del revisore da quello del traduttore e aggiunto un JSON Schema esplicito a `response_format` dell'Interactions API, con tutte le otto dimensioni obbligatorie e campi di esito strutturati. Il gate Python resta invariato e indipendente: il test live deve confermare se lo structured output risolve il difetto.

- **25 dicembre 2026 alle ore 16:02 CET:** La CI ha individuato che la normalizzazione delle correzioni in JSON compatto modificava inutilmente la spaziatura dei candidati e che il nuovo fixture con fence aveva escape errati. Ripristinata la stringa originale della correzione dopo averne validato il JSON e lo schema; la rimozione dei fence resta limitata ai delimitatori esterni. Corretto il fixture. La cache Actions conserva 89.478 byte; nessun contenuto editoriale pubblicato.

- **25 dicembre 2026 alle ore 16:00 CET:** Il run live ha ripristinato i checkpoint issue 4, superato tutti i preflight e si è fermato dopo una sola chiamata Gemini: la risposta conteneva un `corrected_output` non parsabile come JSON. Nessuna scrittura editoriale; la cache ha salvato 89.353 byte. Esteso il parser conservativo per riconoscere anche un eventuale blocco Markdown dentro `corrected_output`, mantenendo il controllo di struttura identica e senza effettuare chiamate aggiuntive in caso di risposta invalida; aggiunti test dedicati.

- **25 dicembre 2026 alle ore 15:59 CET:** La prima CI della correzione ha rilevato due difetti nei nuovi test, non nel codice produttivo: il fixture del blocco Markdown conteneva escape letterali anziché newline e un'asserzione usava il messaggio d'errore precedente. Corretti entrambi; il parser ora normalizza correttamente BOM e righe del fence. Il run live precedente ha comunque rispettato il nuovo arresto immediato e salvato 89.415 byte di checkpoint; nessuna traduzione è stata pubblicata.

- **25 dicembre 2026 alle ore 15:58 CET:** Verificato che anche il file del workflow live era escluso dai trigger push: la modifica precedente non aveva quindi avviato il test automatico. Rimossa l'esclusione del workflow stesso e aggiornata la relativa regressione. Ora una modifica al codice dell'agente o alla sua configurazione attiva la pipeline gated; i push di soli test e documentazione restano esclusi dal consumo di quota.

- **25 dicembre 2026 alle ore 15:57 CET:** La modifica al revisore era esclusa dai trigger push del workflow live, quindi il commit correttivo non avrebbe avviato una nuova prova produttiva. Rimossa soltanto l'esclusione di `scripts/translation_self_review.py`; le modifiche ai soli test restano escluse. Aggiornato il test di sicurezza del workflow: le modifiche al codice di revisione attivano ora la verifica live gated e la suite read-only, consentendo di riprendere i checkpoint issue 4 senza dispatch manuale.

- **25 dicembre 2026 alle ore 15:56 CET:** Il run live dell'issue 4 ha ripristinato i checkpoint, superato il preflight e completato 12 chiamate Gemini prima che il revisore restituisse JSON malformato. Nessuna scrittura editoriale; la cache Actions ha salvato 89.501 byte. Corretto il parser per accettare anche risposte JSON racchiuse in un blocco Markdown, senza attenuare lo schema editoriale; rimosso il secondo tentativo automatico di riparazione dopo una risposta non valida, in conformità al comportamento fail-closed. Il candidato resta checkpointed e sarà sottoposto nuovamente a revisione nel run successivo.

- **25 dicembre 2026 alle ore 15:57 CET:** Il secondo tentativo issue 4 ha ripristinato 84.468 byte dalla cache del primo tentativo, ha riutilizzato i candidati tradotti senza rigenerarli, quindi si è arrestato dopo 12 chiamate Gemini per una risposta del revisore ancora in JSON malformato nonostante l'unico tentativo di riparazione previsto. Nessuna scrittura editoriale. La cache aggiornata è stata salvata con 89.501 byte sotto il key del secondo tentativo; il successivo ripristino riprenderà da questo stato.

- **25 dicembre 2026 alle ore 15:50 CET:** Il run live issue 4 ha superato il preflight e ripristinato i checkpoint issue 3 (78.997 byte), poi ha effettuato 15 chiamate Gemini e si è arrestato perché il revisore aveva omesso una dimensione di punteggio obbligatoria. Nessuna scrittura editoriale; la cache ha salvato 84.468 byte, includendo il progresso issue 4. Estesa la riparazione strutturale del revisore a tutte le risposte non conformi allo schema, inclusi punteggi incompleti: è ammesso un solo nuovo tentativo di formato, poi il gate resta bloccante. La ripresa del prossimo tentativo deve partire dai checkpoint issue 4.

- **25 dicembre 2026 alle ore 15:48 CET:** Aggiunto `scripts/test_translation_pipeline.py` ai percorsi di manutenzione esclusi dal trigger live, così una modifica ai soli test del planner non avvia inutilmente una nuova richiesta Gemini. Il dry-run continua a eseguire l'intera suite; il workflow live resta attivo per i push di contenuti e per il cron giornaliero.

- **25 dicembre 2026 alle ore 15:47 CET:** Aggiornati i test di regressione al nuovo stato canonico: issue 3 è completato e il planner deve selezionare issue 4; i test sui footer riflettono la migrazione già pubblicata e la pagina 52 ora viene validata con otto paragrafi distinti. Corrette anche le aspettative sui titoli correlati: la voce Star Wars viene aggiunta al mapping italiano quando manca nel fixture isolato, mentre il fascicolo completo la possiede già. Nessuna modifica alle fonti native.

- **25 dicembre 2026 alle ore 15:45 CET:** Il controllo d'idempotenza post-pubblicazione ha individuato un'anomalia residua nella pagina 52 dell'issue 3: cinque separatori di paragrafo erano stati serializzati come sequenze letterali `\\n\\n` invece che come interruzioni reali. Il testo era presente ma il validatore contava soltanto tre paragrafi su otto e pianificava una riparazione ripetitiva. Normalizzati i cinque separatori senza modificare il testo, riallineati i test dei footer già migrati e aggiunto un controllo che impedisce la ricomparsa dell'anomalia. Manifest `translation_complete` resta vero; nessuna fonte originale è stata modificata.

- **25 dicembre 2026 alle ore 15:43 CET:** Aggiornati i test d'idempotenza dell'executor dopo la pubblicazione issue 3: i 37 record ora presenti sono il nuovo stato di riferimento e un dry-run sul fascicolo già completato deve risultare senza nuove traduzioni, riparazioni o scritture. La suite aveva correttamente rilevato le aspettative storiche (30 pagine) rimaste obsolete dopo il commit 8822f0e6.

- **25 dicembre 2026 alle ore 15:42 CET:** La produzione issue 3 è stata pubblicata correttamente dopo la ripresa cross-run. Il salvataggio cache post-commit ha segnalato una collisione perché il key di salvataggio non includeva `github.run_attempt`, mentre quello di ripristino sì; la pubblicazione atomica non è stata compromessa. Allineati entrambi i key e ripristinato l'esclusione del workflow stesso dai trigger push di manutenzione, per evitare di avviare involontariamente il fascicolo successivo a ogni modifica di configurazione. Il test di sicurezza ora verifica che restore e save usino entrambi il numero di tentativo.

- **25 dicembre 2026 alle ore 15:40 CET:** Produzione traduttiva dell'issue 3 registrata: 7 nuove pagine e 3 record preesistenti integrati (0 footer ripristinati; 2 footer legacy separati); 3 titoli storia, 3 titoli articolo e 1 voci correlate verificati strutturalmente; manifest aggiornato con `translation_complete: true` e `verified: false`; se il contenuto verificato è cambiato serve una nuova verifica Reader. La verifica Reader resta separata e non blocca l'avanzamento al fascicolo successivo. Titoli (originale → italiano): storia: The Empire Strikes Back → L'Impero colpisce ancora; storia: Walter Murch → Walter Murch; storia: Phase IV → Phase IV; articolo: Tauntauns Walkers & Probots → Tauntauns Walkers & Probots; articolo: Making Beaches Out of Grains of Sand → Creare spiagge da granelli di sabbia; articolo: The Microcosmic World Of Ken Middleham → Il mondo microcosmico di Ken Middleham; correlata: Star Wars → Star Wars.

- **25 dicembre 2026 alle ore 15:34 CET:** Verificata la ripresa reale tra due tentativi GitHub Actions: il secondo tentativo ha ripristinato 79.746 byte dalla cache del primo e ha ripreso dall'unità in attesa di revisione, effettuando una sola nuova chiamata Gemini invece di ripetere le 76 chiamate precedenti. Nessuna traduzione è stata rigenerata e nessun contenuto è stato pubblicato. Il revisore ha poi restituito una correzione con struttura JSON incompatibile; aggiunta una sola richiesta di riparazione anche per questo caso, mantenendo il blocco se la seconda risposta non rispetta la struttura. La persistenza e il ripristino cross-run sono quindi dimostrati; il gate editoriale resta fail-closed.

- **25 dicembre 2026 alle ore 15:31 CET:** Il primo run live dopo il ripristino dei checkpoint ha superato preflight e ha effettuato 76 chiamate Gemini, poi si è arrestato perché il revisore ha restituito una correzione che non era JSON valido. Nessun contenuto è stato pubblicato. La cache Actions ha salvato 79.746 byte di checkpoint non editoriali di stato/candidati, confermando il salvataggio anche dopo il fallimento. Rafforzato il revisore: un `corrected_output` non valido genera ora una sola richiesta di riparazione del formato; se anche il secondo risultato non è JSON valido, l'unità resta non certificata. Il run successivo dovrà ripristinare la cache del tentativo precedente e riprendere senza rigenerare le unità già completate.

- **25 dicembre 2026 alle ore 15:24 CET:** Il primo avvio live con checkpoint è stato bloccato correttamente dal preflight: il test di sicurezza del workflow richiedeva ancora che il file del workflow fosse escluso dai trigger push, in conflitto con il nuovo trigger necessario per avviare l'agente. Aggiornato il test per la nuova regola e reso univoco il key della cache anche per `github.run_attempt`, così un rerun dello stesso workflow può salvare progressi più recenti senza collidere con la cache immutabile del tentativo precedente. Nessuna chiamata Gemini e nessuna modifica editoriale nel run bloccato; la cache vuota è stata salvata correttamente.

- **25 dicembre 2026 alle ore 15:22 CET:** Riabilitato il trigger push del workflow live quando cambia la sua configurazione, mantenendo esclusi i normali push di documentazione e manutenzione. La modifica avvia la prima esecuzione RD-14 dopo il superamento della suite read-only completa. Il run verificherà il gate Gemini reale; se il provider interrompe per quota, i checkpoint verranno salvati dalla cache Actions anche in caso di fallimento. Nessun tier a pagamento o provider alternativo.

- **25 dicembre 2026 alle ore 15:21 CET:** Implementata la ripresa RD-14 tramite checkpoint persistenti nella cache GitHub Actions. L'executor salva ogni gruppo di traduzione completato, i candidati pagina in attesa di revisione, le pagine revisionate e i metadati tradotti/revisionati; ogni checkpoint è legato all'impronta SHA-256 della fonte e viene validato prima del riuso. In caso di errore/429, il workflow salva esplicitamente la cache con `if: always()`; il run successivo riprende senza rigenerare le unità già completate. Dopo il commit atomico dell'intero fascicolo la cache viene svuotata. Nessun testo sorgente, prompt, output Gemini o secret è registrato nei checkpoint o nei log. Aggiunti test di regressione per interruzione durante un gruppo di pagina, revisione editoriale e traduzione dei metadati. La suite read-only completa, audit e verifiche Reader View sono passati nel run 51798766328 (commit testato 327ad35); resta da verificare il round-trip effettivo della cache Actions tra due run e la ripresa da un 429 live. Nessun contenuto editoriale è stato pubblicato.

- **25 dicembre 2026 alle ore 14:49 CET:** Il run live RD-14 ha superato i gate preliminari, ma si è fermato con HTTP 429 del Free Tier durante la traduzione dell'issue 3 dopo 47 chiamate produttive; nessuna modifica editoriale è stata scritta o pubblicata. Confermato l'arresto immediato senza retry. Per preservare la quota, esclusi dal trigger live i push che modificano soltanto documentazione e file di manutenzione dell'agente; il dry-run continua a verificarli e la pianificazione giornaliera riprenderà dopo il reset Pacific alle 09:17 UTC.

- **25 dicembre 2026 alle ore 14:44 CET:** Un nuovo run RD-14 ha superato i test e completato 88 chiamate Gemini, ma il revisore ha restituito i rilievi in una struttura JSON non conforme all'array di stringhe atteso. L'esecuzione si è fermata senza scrivere o pubblicare contenuti. Reso il parser compatibile con rilievi in forma testuale o di oggetti JSON, conservandone il contenuto per la richiesta di correzione; aggiunto test di regressione. Il gate editoriale resta invariato e fail-closed.

- **25 dicembre 2026 alle ore 14:34 CET:** Il run RD-14 senza probe preliminare ha superato la suite e il gate tecnico, ma il revisore Gemini ha segnalato un esito insufficiente senza fornire una correzione utilizzabile dopo 83 chiamate; l'executor ha correttamente evitato ogni scrittura editoriale. Rafforzato il ciclo di autovalutazione: quando il revisore non corregge un candidato che non supera il gate, l'agente invia una richiesta esplicita di correzione, poi ripete entrambe le revisioni indipendenti. Aggiunti test per correzione obbligatoria e arresto fail-closed se il revisore non corregge. Nessun testo editoriale pubblicato.

- **25 dicembre 2026 alle ore 14:22 CET:** Il run live RD-14 ha superato test, audit e probe sintetico, ma si è arrestato durante la produzione dell'issue 3 per HTTP 429 del Free Tier dopo 29 chiamate produttive riuscite; nessun file editoriale è stato scritto. Per non consumare quota in richieste preliminari ripetute, i run produttivi usano ora la prima traduzione reale e la sua revisione indipendente come gate live; il probe sintetico resta disponibile per verifica iniziale/manuale. Spostata la pianificazione giornaliera alle 09:17 UTC, dopo il reset giornaliero Pacific. Un 429 continua a terminare immediatamente il run senza retry, fallback o pubblicazione.

- **25 dicembre 2026 alle ore 14:15 CET:** Su richiesta esplicita dell'utente, introdotto un recupero circoscritto per HTTP 503 RD-14 senza cambiare Gemini 3.5 Flash-Lite, provider, chiave o Free Tier. Il client alterna l'Interactions API e l'endpoint Gemini OpenAI-compatible ufficiale, con massimo quattro richieste complessive e backoff limitato; 403/429 e gli altri errori restano fail-closed. Tutti i tentativi contano nel tetto di 300 richieste e rispettano il rate gate. Aggiunti test per trasporto alternativo e arresto dopo esaurimento. La verifica live successiva deve dimostrare sia traduzione sintetica sia revisione iterativa prima di avviare contenuti editoriali.

- **25 dicembre 2026 alle ore 14:10 CET:** Sostituito per RD-14 il trasporto Gemini `generateContent` con l'endpoint ufficiale stateless Interactions API (`/v1beta/interactions`, `store:false`, output JSON e thinking minimo), mantenendo Gemini 3.5 Flash-Lite e il solo Free Tier. Il client estrae ora il testo dagli step `model_output`; aggiornati i test del payload, dell'autenticazione, del rate limit e del probe traduzione/revisore. Motivazione: i run reali su `generateContent` si fermavano con HTTP 503; la documentazione ufficiale raccomanda Interactions API e conferma l'uso del Free Tier per questo modello. Nessun fallback, retry o contenuto editoriale pubblicato in questa modifica.

- **25 dicembre 2026 alle ore 13:56 CET:** Rafforzati i gate live RD-14 secondo RL-06: il workflow e l'executor richiedono ora, oltre al gate generale, le conferme persistenti GEMINI_ZERO_COST_CONFIRMED=true e GEMINI_PRIVACY_CONFIRMED=true. Nessuna chiamata Gemini può partire se manca una delle conferme.

- **25 dicembre 2026 alle ore 13:55 CET:** Corretto il workflow Gemini: eliminata una riga di comando residua del precedente riepilogo titoli che aveva lasciato una chiave YAML duplicata e impedito la creazione del job. Aggiunto un test che vieta la pubblicazione di riepiloghi contenenti titoli/traduzioni nei log Actions. Il probe e la traduzione restano bloccati finché manca il secret GEMINI_API_KEY.

- **25 dicembre 2026 alle ore 13:53 CET:** Ripristinati nella scheda RD-14 i marcatori testuali di sequenza rigorosa richiesti dall'audit del planner («ordine numerico», «senza salti») e uniformata la formattazione delle costanti di limite del client Gemini per allinearla ai test. Nessun contenuto editoriale modificato.

- **25 dicembre 2026 alle ore 13:51 CET:** Rifinito il probe Gemini prima della sua prima esecuzione reale: il controllo direzionale distingue «illuminata dal basso, non dall'alto» dall'inversione effettiva; corretto il test del throttling temporale e reso obbligatorio il flag CLI --execute. Rimosso il riepilogo Actions che avrebbe potuto esporre titoli tradotti; i report restano tecnici e privi di testo editoriale.

- **25 dicembre 2026 alle ore 13:48 CET:** Sostituito il percorso produttivo RD-14 Cloudflare con Gemini 3.5 Flash-Lite Free Tier, su decisione esplicita dell'utente. Aggiunti client REST fail-closed con limite di 300 richieste per processo e intervallo minimo di 4,1 secondi, probe sintetico VFX con revisione iterativa, test e workflow dedicato. Il workflow richiede il secret GEMINI_API_KEY, usa solo il gate live già previsto e non stampa prompt o output editoriali. Rimossi i workflow e gli script obsoleti Copilot, Cloudflare e Hy-MT3. Nessuna traduzione è stata pubblicata in questo commit; l'attivazione reale dipende dal secret e dal probe riuscito.

- **25 dicembre 2026 alle ore 13:37 CET:** Corretto il probe locale dopo il primo run: compilazione llama.cpp riuscita e download ufficiale Hy-MT3 1.8B completato con dimensione esatta, ma la metadata API Xet non forniva `lfs.oid`, lasciando vuoto il checksum. Il workflow ora usa SHA-256 `bae6e591103654ff43ef0de7d1492f6e6df1f955505f6bb2cc52e86fc399a942`, pubblicato per la stessa copia Q4_K_M da un mirror indipendente, e verifica la dimensione contro la metadata ufficiale. Nessuna inferenza è stata eseguita nel primo tentativo; nessuna modifica editoriale.

- **25 dicembre 2026 alle ore 13:31 CET:** Aggiunti il workflow manuale/read-only `rd14-local-model-evaluation.yml` e lo script sintetico `hymt3_local_eval.py` per confrontare Hy-MT3 1.8B e 7B su runner CPU standard gratuiti. Nessun segreto, testo editoriale, checkpoint o manifest viene letto o scritto. Il workflow parte dal push su `main`; l'esito resta solo valutativo e non abilita fallback produttivi.

- **25 dicembre 2026 alle ore 13:30 CET:** Su decisione esplicita dell'utente, riaperta RD-14 alla valutazione read-only di modelli open-weight eseguiti su runner GitHub Actions CPU standard gratuiti. Cloudflare Workers AI resta l'unico provider attualmente autorizzato per la produzione; nessun fallback automatico. Il test Hy-MT3 7B precedente non supera il gate qualità per l'inversione «illuminated from below» → «illuminata dall'alto». La valutazione deve confrontare almeno Hy-MT3 7B e 1.8B, verificare licenze, costo zero, prestazioni, ripresa da checkpoint e qualità editoriale; nessuna scrittura editoriale o pubblicazione prima di una successiva approvazione esplicita dell'utente.

- **25 dicembre 2026 alle ore 03:32 CET:** La CI ha rilevato che l'import `re` già presente localmente in un'altra funzione non era disponibile al nuovo helper di split. Aggiunto l'import globale al modulo; la logica adattiva non cambia. Nuova CI read-only richiesta.

- **25 dicembre 2026 alle ore 03:30 CET:** La CI della suddivisione adattiva ha individuato un errore di import nel test del testo lungo (`re` non definito). Aggiunto l'import mancante; il comportamento resta invariato: split solo dopo `max_completion_tokens`, nessun retry su quota/rete/provider. Nuova CI read-only richiesta.

- **25 dicembre 2026 alle ore 03:29 CET:** Il run live RD-14 #24 ha superato preflight, ma una delle prime tre richieste ha raggiunto `max_completion_tokens`; nessun file è stato scritto. La suddivisione statica a gruppi di 3.500 caratteri non è sufficiente per ogni risposta Gemma. Aggiunta suddivisione adattiva: se e solo se il provider segnala il limite di output, l'unità viene dimezzata tra blocchi e, se necessario, il singolo testo viene segmentato a confini di frase/parola; i batch di revisione vengono dimezzati nello stesso caso. Errori di quota, rete e provider restano senza retry. Aggiunti test per preservazione ordine, segmentazione e comportamento fail-closed.

- **25 dicembre 2026 alle ore 03:16 CET:** La CI del batching RD-14 ha rilevato un difetto nel test di riparazione formato: l'istruzione aggiuntiva veniva concatenata dopo il JSON sorgente, perciò il fixture non riusciva a isolare il payload. Spostata l'istruzione prima del marker `MATERIALE SORGENTE JSON`, mantenendo il materiale come ultima sezione e senza cambiare la logica di retry: un solo tentativo su schema non valido, nessun retry su rete/quota/provider. Nuova CI read-only richiesta prima del merge.

- **25 dicembre 2026 alle ore 03:15 CET:** Il run live RD-14 #22 ha superato tutti i controlli preliminari, ma si è arrestato dopo 29 chiamate Workers AI perché una risposta di traduzione non rispettava lo schema JSON; nessun file editoriale o checkpoint è stato scritto. La granularità per singolo paragrafo ha risolto i troncamenti, ma ha aumentato troppo il numero di richieste e non ha eliminato risposte strutturalmente malformate. Riprogettato il batching: gruppi di paragrafi/caption/footer per traduzione, gruppi limitati di pagine per i due passaggi di revisione, risposta compatta `corrected_output: null` quando il gate passa. Aggiunto un solo tentativo di riparazione formato per errori di schema; nessun retry su errori di trasporto, quota o provider. Aggiunti test mirati. CI e run live devono ancora validare la modifica.

- **25 dicembre 2026 alle ore 02:41 CET:** La CI ha confermato il percorso di traduzione per singolo blocco, ma ha evidenziato che la revisione per singolo blocco moltiplicava inutilmente le chiamate. Mantenuta la generazione granulare per evitare troncamenti; riportata la revisione bilingue/monolingue a livello pagina e modificato il protocollo: quando tutti gli otto criteri passano, il revisore restituisce `corrected_output: null` invece di riecheggiare l'intero record. Il record completo viene restituito soltanto se serve una correzione, mantenendo schema, soglia 4/5 e ciclo iterativo. Aggiunto test per il verdetto compatto. La suite deve ancora validare questa ottimizzazione.

- **25 dicembre 2026 alle ore 02:37 CET:** Il run live RD-14 #19 ha superato preflight e dry-run, tradotto la pagina 59, poi la richiesta della pagina 60 ha raggiunto `max_completion_tokens: 8192`; nessun checkpoint o file editoriale è stato scritto. La causa è la pagina usata come unità indivisibile: la sua risposta supera il budget di output anche se il prompt rientra nel limite caratteri. Riprogettato l’executor per tradurre separatamente heading, singoli paragrafi, singole didascalie e footer, e sottoporre ciascuna unità ai due passaggi di revisione prima di ricomporre il record pagina. Aggiunto un test con pagina densa; invariati soglia editoriale, fonti, provider, gate e pubblicazione atomica. CI e run live devono ancora validare la modifica.

- **25 dicembre 2026 alle ore 02:23 CET:** Il run live RD-14 #18 ha superato il preflight (116 test), l’audit delle fonti autorizzate e il dry-run, poi ha effettuato due chiamate Workers AI e si è arrestato sulla pagina 60 dell’issue 3: la risposta conteneva un numero di paragrafi diverso dalla fonte. L’executor ha bloccato l’esecuzione senza scrivere file editoriali, checkpoint o manifest; nessun output del modello è stato registrato. Il client non fissava un budget esplicito di token di completamento e non controllava `finish_reason`, quindi una risposta terminata per limite poteva apparire come JSON valido ma incompleto. Impostato `max_completion_tokens: 8192` e aggiunto il blocco fail-closed per `finish_reason=length`, con test dedicato. Attendere la CI prima di un nuovo run live; invariati provider, piano gratuito, token, gate e confini dei chunk.

- **25 dicembre 2026 alle ore 02:13 CET:** Il run live RD-14 #17 ha superato preflight, audit fonti e sincronizzazione manifest, quindi ha completato sette chiamate di traduzione prima di arrestarsi alla revisione editoriale con `Editorial reviewer returned malformed JSON`. L'executor ha fallito in modo chiuso: nessun file editoriale o checkpoint è stato scritto. La causa osservabile è l'assenza di un vincolo di formato JSON nella richiesta al modello. Aggiornato il client Workers AI per richiedere `response_format: {type: json_object}` a Gemma 4 e aggiunto un test che verifica il payload; non sono stati aggiunti retry, fallback o servizi a pagamento. La correzione deve superare la CI prima di un nuovo run live.

- **25 dicembre 2026 alle ore 01:51 CET:** Con il limite di 14.000 caratteri il test mock end-to-end dell'issue 3 supera l'estrazione delle fonti e la costruzione dei chunk, inclusa la pagina 59; il numero di richieste mock sale da 7 a 9. La CI si è fermata soltanto sull'asserzione storica del numero di chiamate, ora aggiornata a 9. Nessuna chiamata Workers AI né scrittura editoriale è stata eseguita.

- **25 dicembre 2026 alle ore 01:50 CET:** La CI della PR #20 ha verificato il limite iniziale di 8.000 caratteri contro l'intero issue 3 e ha rilevato che la pagina 59 supera tale limite come unità indivisibile. Il test si è fermato prima della traduzione: nessun contenuto è stato omesso o scritto. Il limite è stato portato a 14.000 caratteri, mantenendo i confini di pagina; il test di esecuzione sull'issue 3 resta il controllo decisivo prima del merge.

- **25 dicembre 2026 alle ore 01:48 CET:** Il primo run live RD-14 #16 ha superato i 116 test, l'audit delle fonti e il controllo di sincronizzazione del manifest, selezionando correttamente l'issue 3. La prima richiesta al modello ha restituito HTTP 408 dopo circa quattro minuti; nessun checkpoint né file editoriale è stato scritto. La causa operativa è la granularità eccessiva dei prompt iniziali (fino a circa 17 mila caratteri). Preparata una prima riduzione del limite dei blocchi di traduzione a 8 mila caratteri, mantenendo intatti i confini di pagina, la completezza richiesta e tutti i criteri di autovalutazione. Il run #16 è fallito senza pubblicazioni; riprovare soltanto dopo la verifica CI della correzione.

- **25 dicembre 2026 alle ore 01:30 CET:** PR #19 integrata su main con squash commit `e7e989e0c9d7319a33a344d6dff611fa0c2ad4ef`. La suite CI PR #212 è passata; il dry-run read-only post-merge #213 è passato; il deploy Pages #1700 è riuscito. Il probe Workers AI #1 era già riuscito. Il workflow live #13 è stato `skipped` per il gate `CINEFEX_TRANSLATION_LIVE_ENABLED=false`: nessuna traduzione o inferenza editoriale live è partita. Implementazione e verifiche sono complete; resta l'abilitazione manuale del gate e il dispatch iniziale su main. La retro-review finale degli issue 1–2 è differita a dopo la sequenza 3–172 e resterà bloccata finché non saranno disponibili fonti autorizzate per i record senza copertura.

- **25 dicembre 2026 alle ore 01:27 CET:** Il run completo successivo ha lasciato un solo errore: nel planner era rimasto un vecchio `raise` prima del nuovo report non bloccante di copertura fonte. Rimosso il ramo duplicato; il dry-run ora restituisce il blocco strutturato senza leggere il record non autorizzato, mentre l'executor live continua a fermarsi prima del provider.

- **25 dicembre 2026 alle ore 01:25 CET:** Il run successivo ha superato i test planner/sincronizzazione e ha eseguito 116 test; è rimasto un solo errore nel nuovo fixture retro-review, che tentava di interpretare come JSON puro il file JavaScript catalog.js. Corretto il test per estrarre l'assegnazione window.CATALOG prima del parsing. La suite aggiornata richiede un ulteriore run.

- **25 dicembre 2026 alle ore 01:24 CET:** La suite CI completa ha eseguito 116 test e rilevato tre errori e un fallimento nei test della pipeline, dovuti al caricamento non necessario del manifest per issue 3+ nei fixture isolati. Corretto il planner per leggere il manifest retrospettivo soltanto quando il candidato è issue 1 o 2; la sequenza 3–172 non richiede quel file nel planner. Il run CI è precedente a questa correzione; esito aggiornato ancora da acquisire. Corretto anche il testo RD-14 in ROADMAP: i blocchi di fonte degli issue 1–2 riguardano soltanto la retro-review dopo la sequenza 3–172 e non impediscono la produzione.

- **25 dicembre 2026 alle ore 01:22 CET:** Corretto il trattamento dei record extra nella retro-review: quando esiste soltanto un record non dichiarato e nessuna pagina dichiarata è mancante, l'audit registra un blocco senza fallire il controllo generale; ogni altro mismatch resta errore. Introdotto il flag esplicito `source_coverage_blocked`, distinto dal normale dry-run, così gli issue 3–172 possono proseguire mentre gli avvisi retrospettivi 1–2 restano non bloccanti. Aggiornati test di selezione e di copertura. Il run CI disponibile è ancora riferito a un commit precedente; la suite aggiornata richiede un nuovo run read-only.

- **25 dicembre 2026 alle ore 01:21 CET:** Corretto l'ordine operativo per rispettare RL-13: la sequenza produttiva 3–172 mantiene priorità e non attende la retro-review degli issue 1–2; questi vengono selezionati soltanto dopo che tutti i 3–172 hanno `translation_complete: true`. I blocchi di fonte degli issue 1–2 restano avvisi non bloccanti durante la produzione e diventano gate solo nella fase retrospettiva. Separato `source_coverage_blocked` dal flag generale di dry-run, così planner ed executor fermano soltanto le fonti non autorizzate. Aggiornati AGENTS, ROADMAP e test di selezione. CI completa sul commit corrente ancora da verificare; gate live false.

- **25 dicembre 2026 alle ore 01:17 CET:** Aggiunta rilevazione di cicli di correzione tramite impronte SHA-256: il revisore continua senza limite arbitrario, ma si arresta in modo chiuso se una correzione ripropone una versione già valutata. Undici test mock del modulo self-review eseguiti localmente: tutti passati, inclusi correzione monolingue con nuova verifica bilingue e rilevamento dei cicli. La CI PR è stata riavviata sul nuovo commit e resta in attesa di esito; gate live false.

- **25 dicembre 2026 alle ore 01:15 CET:** Reso permanente il comportamento no-read dell'audit per gli issue 1 e 2: usa sempre gli identificatori ricavati dai nomi file, mai i corpi JSON dei record, anche dopo il checkpoint editoriale. Il controllo delle fonti effettive resta nel planner/executor, che si fermano sugli orfani prima di leggere i record non autorizzati o invocare Workers AI. La CI precedente aveva fallito perché il test esercitava il vecchio percorso di lettura; fixture e selezione filename-only aggiornate. Nuovo run CI ancora da verificare; gate live false.

- **25 dicembre 2026 alle ore 01:14 CET:** Rafforzato il blocco OCR retroattivo: l'audit degli issue 1–2 legge sempre e soltanto i nomi dei file pagina, non il JSON dei record; il planner e l'executor fermano il lavoro se un record non ha copertura ReadingView autorizzata, prima di invocare il provider. Identificati due casi preesistenti: issue 1 pagina 5 extra non dichiarata nel manifest, collegata a `assets/data/search/text/1.js`; issue 2 pagina 3 collegata a `assets/data/search/text/2.js` e descritta come OCR parziale. Nessuno dei due contenuti OCR viene usato. Aggiunti test che usano corpi non JSON per dimostrare che i record bloccati non vengono letti. La CI precedente aveva evidenziato errori nei test di audit; correzioni aggiunte, nuovo run ancora da verificare. Gate live false.

- **25 dicembre 2026 alle ore 01:09 CET:** Separati esplicitamente i due passaggi editoriali: revisione bilingue sulla fonte autorizzata e revisione monolingue del solo italiano; ogni correzione monolingue riavvia il confronto bilingue. Estesa la retro-review a issue 1–2 con preservazione di `verified` solo in assenza di modifiche e invalidazione in caso di correzioni. La pipeline rifiuta record senza copertura di fonte autorizzata: l'issue 2 pagina 3 è dichiarata nel record come OCR parziale e non ha un ReadingView nativo associato; RL-08 vieta di usarla, quindi l'issue 2 resta bloccato e la sequenza non può ancora iniziare dall'issue 3. Dieci test mock del modulo self-review eseguiti localmente: tutti passati; suite completa/CI ancora da verificare. Probe Workers AI verificato su GitHub Actions con esito success.

- **25 dicembre 2026 alle ore 01:06 CET:** Aggiunto un gate di revisione retroattiva per gli issue 1 e 2, già `translation_complete` e `verified`: il planner li seleziona prima di riprendere la sequenza dal 3; `editorial_review_complete` registra il riesame. La pipeline dry-run supporta la revisione senza nuova traduzione quando non mancano unità. Se il revisore non modifica contenuti/metadati, la verifica Reader resta valida; se corregge o aggiunge contenuti, `verified` viene invalidato e servirà una nuova conferma Reader. Aggiunti test per selezione e preparazione review-only. Verifiche CI complete ancora da eseguire; live gate disattivato.

- **25 dicembre 2026 alle ore 01:03 CET:** Rafforzata la revisione retroattiva: dopo ogni correzione il record pagina viene nuovamente validato contro identità, fonte, conteggio dei blocchi, didascalie e footer; i metadati già tradotti possono essere aggiornati soltanto quando il revisore li ha riesaminati. La mappa globale delle voci correlate persiste le correzioni verificate e conserva le chiavi inglesi originali. Aggiunti test per la sostituzione controllata di titoli e voci correlate preesistenti. Suite completa e CI ancora da verificare; gate live disattivato.

- **25 dicembre 2026 alle ore 00:58 CET:** Implementato nel percorso live RD-14 il revisore editoriale iterativo Workers AI: verifica ogni record pagina preesistente e nuovo, poi i metadati del fascicolo; applica soglia 4/5 su tutte le dimensioni, zero errori critici e correzione/rivalutazione senza limite arbitrario. L'esecuzione con scrittura è bloccata se manca il revisore; JSON, punteggi, schema, errori provider e quota non validi falliscono in modo chiuso. Aggiunti test mock dedicati e adattati i test executor. Il probe reale Workers AI è stato confermato riuscito dall'utente. Test CI della nuova implementazione ancora da eseguire/verificare; `CINEFEX_TRANSLATION_LIVE_ENABLED` resta false e nessuna traduzione è stata avviata.

- **25 dicembre 2026 alle ore 00:22 CET:** Decisione utente: il metodo editoriale avviato su RD-03/fascicolo 3 diventa lo standard per tutti i fascicoli 1–172, senza attendere verifica umana per adottarlo. Formalizzata in AGENTS la revisione bilingue, la revisione monolingue e un gate di autovalutazione iterativa (ogni dimensione ≥4/5, zero errori critici; correggere e rivalutare finché passa). ROADMAP aggiornata: RD-03 calibra il metodo e RD-05/RD-07 lo applicano; l'autovalutazione è prerequisito di translation_complete, mentre verified/completed restano legati alla verifica Reader e alla conferma utente. Implementazione del ciclo automatico nel traduttore ancora necessaria; live translation non abilitata.

- **25 dicembre 2026 alle ore 00:17 CET:** Aggiunto workflow separato workers-ai-probe.yml con permesso esclusivo contents: read e conferme manuali di costo/privacy. Verifica token, account, endpoint, modello e quota tramite un marker neutro senza leggere o scrivere file del repository; può essere eseguito con il gate live disattivato. Il workflow di traduzione resta indipendente e gated. Test aggiornati; nessuna chiamata al provider eseguita.

- **25 dicembre 2026 alle ore 00:08 CET:** Sostituito il motore RD-14 previsto con Cloudflare Workers AI Free e Gemma 4: aggiunti client REST, test senza rete, gate persistenti e workflow privo di permesso Copilot. La traduzione resta disabilitata fino alla configurazione di account/token e alla conferma del piano Free e delle condizioni privacy. Nessuna chiamata al modello o scrittura editoriale.

- **25 dicembre 2026 alle ore 00:05 CET:** Rafforzato il gate RD-14 in `.github/workflows/translation-agent.yml`: anche `workflow_dispatch` richiede ora tutte e tre le repository variables abilitate; le checkbox manuali sono soltanto una conferma aggiuntiva e non possono più aggirare i gate persistenti di costo e privacy. Con i valori correnti `false/false/true`, push, schedule e dispatch non possono avviare il job di traduzione. Nessuna richiesta Copilot o traduzione editoriale avviata. La barriera economica assoluta per Copilot AI Credits resta da dimostrare prima di abilitare i gate.

- **24 dicembre 2026 alle ore 23:48 CET:** Verificata la documentazione ufficiale Copilot: nel repository personale le richieste CLI autenticate con `GITHUB_TOKEN` consumano i crediti del piano Copilot del proprietario; il piano Free ha un'allowance limitata e l'uso oltre soglia può essere acquistato. Per rafforzare il vincolo 0 €, aggiunto `--max-ai-credits=30` a ogni risposta CLI (limite morbido minimo, non un tetto assoluto) e il relativo test; la ROADMAP ora richiede anche budget aggiuntivo account a 0 USD con arresto automatico attivo. Nessuna richiesta AI o traduzione editoriale eseguita.

- **24 dicembre 2026 alle ore 23:47 CET:** Integrata in `main` la protezione di concorrenza RD-13/RD-14 tramite PR #16 (`b1a7609`): trigger `push` su `main` gated da costo zero e privacy, esecuzione seriale senza cancellazione del job attivo, rebase/retry e conservazione dei conflitti non risolvibili su `agent-recovery/`. Il dry-run PR #16 (`51680675760`) ha superato tutti gli step, inclusa la suite completa, verifica Reader e audit read-only. Aggiunta anche la conservazione dei termini VFX inglesi nei prompt e nei parser dei contenuti e dei titoli. Nessuna traduzione AI avviata; i gate del repository non sono stati verificati e restano da confermare prima di abilitare l'esecuzione.

- **24 dicembre 2026 alle ore 23:45 CET:** Il primo dry-run della pull request ha rilevato un test di sicurezza non più aggiornato, che vietava ogni trigger `push` del workflow. Adeguato il test per richiedere il trigger esclusivamente su `main`, subordinato ai tre gate di costo/privacy, e verificare rebase, retry e recovery branch. Il nuovo dry-run sul commit aggiornato è in coda; nessuna traduzione AI avviata.

- **24 dicembre 2026 alle ore 23:30 CET:** Verificata anche la pubblicazione delle scelte sui titoli: dry-run `51678488728` superato con 89 test automatici, incluso `translation_summary.py`; deploy Pages `51678488752` riuscito. Il riepilogo delle coppie originale/italiano viene generato solo dopo una traduzione valida e resta parte del report Actions. Nessuna chiamata al modello o scrittura editoriale durante il dry-run.

- **24 dicembre 2026 alle ore 23:28 CET:** Aggiunto un riepilogo leggibile delle coppie titolo originale/italiano (storie, articoli e voci correlate) nel GitHub Actions run summary, per rendere consultabili le scelte sui titoli richieste da RL-10. Il renderer valida il report e neutralizza i separatori Markdown; test dedicati inclusi nel dry-run.

- **24 dicembre 2026 alle ore 23:27 CET:** Superata la suite integrata `51678114853` con 86 test, inclusa la preparazione read-only di issue 3, issue 127 `interactive` e issue 172 `mank`; superato anche il deploy Pages `51678114849`. I test dei due formati decimali verificano prompt e pianificazione senza chiamare Copilot né scrivere traduzioni.

- **24 dicembre 2026 alle ore 23:25 CET:** Aggiunti test end-to-end read-only della preparazione pipeline per un fascicolo `interactive` (127) e uno `mank` (172), oltre al caso nativo issue 3. Verificano la produzione dei prompt e dei riferimenti decimali senza invocare il modello né scrivere file, così la compatibilità è controllata anche oltre il solo estrattore.

- **24 dicembre 2026 alle ore 23:22 CET:** Verifica integrata conclusa: workflow dry-run `51677522611` superato con 84 test automatici, audit di tutti gli issue 127–172 `interactive`/`mank`, campioni nativi 1/4/41/126, controlli Reader e sintassi JavaScript; deploy Pages `51677522689` riuscito. Il dry-run ha mantenuto `model_invoked=false` e `writes_performed=false`; nessun contenuto editoriale è stato tradotto o modificato.

- **24 dicembre 2026 alle ore 23:21 CET:** Corretto il mapping dei nomi file delle fonti archiviate con slash e spazi URL-encoded: il percorso dichiarato viene decodificato prima di ricavare il basename locale. Applicato sia al planner sia all'estrattore, così i ReadingView ZIP degli issue 41–126 vengono risolti sul file locale corretto e poi verificati con byte/CRC32.

- **24 dicembre 2026 alle ore 23:20 CET:** Estesa la verifica degli estrattori nativi anche a campioni rappresentativi delle fonti ZIP e URL dirette (issue 1, 4, 41 e 126), oltre all'audit completo degli issue 127–172 `interactive`/`mank`. La copertura automatica ora attraversa le tre famiglie di formato e le diverse modalità di acquisizione HTML autorizzata.

- **24 dicembre 2026 alle ore 23:18 CET:** Corretto il vincolo sulle posizioni iniziali dei `pageCuts` interattivi: alcuni articoli iniziano legittimamente dopo un prefisso di 2–17 caratteri, quindi il primo taglio non deve essere forzato a offset zero. Rimane obbligatoria la corrispondenza di ogni riferimento con `article.refs`; nessun testo viene scartato.

- **24 dicembre 2026 alle ore 23:17 CET:** Aggiunta una verifica di copertura completa per i formati `interactive` e `mank`: il test estrae tutti gli articoli dei fascicoli 127–172, controllando fonti locali, CRC, ricette indicizzate, pagine e didascalie. L'obiettivo è impedire che il supporto validato su issue 127/172 lasci varianti intermedie non gestite.

- **24 dicembre 2026 alle ore 23:11 CET:** Esteso l'intero ciclo dei checkpoint ai riferimenti Reader decimali (`17.1`, `15.27`): normalizzazione condivisa, ordinamento naturale e nomi file compatibili con `String(page).padStart(3, '0')`. Aggiornati writer, executor, planner, pipeline e sincronizzazione manifest; aggiunti test su creazione, scansione, identità e ordinamento dei record. La ROADMAP registra anche il supporto ai formati `interactive`/`mank` e alle pagine decimali.

- **24 dicembre 2026 alle ore 23:09 CET:** Corretto un errore sintattico nel nuovo test del dispatcher ReadingView: aggiunto il delimitatore del contesto `assertRaisesRegex`. Il controllo CI aveva bloccato l'import del modulo di test prima di eseguire i nuovi estrattori; nessun contenuto è stato modificato.

- **24 dicembre 2026 alle ore 23:08 CET:** Esteso l'estrattore ReadingView ai formati `interactive` e `mank`, oltre al formato `native`: ricostruzione delle pagine/paragrafi tramite i metadati `flow`, uso controllato dell'indice testuale locale per le ricette con CRC, separazione dei crediti e recupero delle didascalie delle gallery. Le fonti restano esclusivamente gli HTML locali dichiarati in `reading.js`, verificati con byte e CRC32; nessun OCR, download remoto o modifica editoriale. Aggiunti test reali sui fascicoli 127 e 172.

- **24 dicembre 2026 alle ore 23:01 CET:** Distinti nel report di preparazione il numero di pagine da riparare dal numero effettivo di paragrafi mancanti: per il checkpoint issue 3 pagina 52 è una pagina con cinque paragrafi da completare. Il test ora verifica entrambi i conteggi, evitando di confondere unità di pagina e blocchi editoriali.

- **24 dicembre 2026 alle ore 23:00 CET:** Reso indipendente il test read-only issue 3: usa l'audit reale del planner invece di sostituirlo con un mock, così verifica anche la selezione sequenziale e la copertura dei checkpoint del repository.

- **24 dicembre 2026 alle ore 22:59 CET:** Allineato il dry-run della pipeline all'executor: ora riconosce il prefisso parziale della pagina 52, prepara i cinque paragrafi mancanti e distingue le migrazioni dei footer legacy delle pagine 41 e 56 dalle nuove traduzioni. Il controllo finale aveva evidenziato che il planner read-only non applicava l'allowlist già usata dall'executor; aggiunto un test reale issue 3 senza AI né scritture.

- **24 dicembre 2026 alle ore 22:58 CET:** Corretto il test isolato della pipeline: il caso footer-only ora dichiara tutti i mock aggiunti dal percorso di preparazione dei titoli e delle voci correlate e importa il modulo JSON usato dal fixture. La suite completa aveva rilevato un disallineamento tra decorator e argomenti del test, non un errore della pipeline.

- **24 dicembre 2026 alle ore 22:57 CET:** Completato l'aggiornamento del fixture del parser: anche la seconda pagina di test dichiara esplicitamente `footers: []`, richiesto dallo schema rigoroso. Il precedente errore CI dipendeva da questo campo mancante; nessuna modifica al parser o chiamata AI.

- **24 dicembre 2026 alle ore 22:56 CET:** Aggiornata l'aspettativa del test dell'estrattore nativo: il testo visibile «article by …» è una firma editoriale e va incluso nel testo sorgente da tradurre, in coerenza con RL-10; il nome dell'autore resta invariato. Nessuna modifica al comportamento dell'estrattore o ai contenuti editoriali.

- **24 dicembre 2026 alle ore 22:55 CET:** Il CHANGELOG runtime ora registra distintamente i footer effettivamente da tradurre e quelli legacy già tradotti, separati dal testo editoriale senza una nuova chiamata al modello. Il report dell'executor espone gli stessi contatori sia in dry-run sia dopo lo staging; corretti anche i test del writer cronologico.

- **24 dicembre 2026 alle ore 22:54 CET:** Allineati i report dell'executor e il CHANGELOG runtime: il report distingue le pagine riparate, i footer da tradurre e i footer legacy già tradotti che vengono soltanto ricollocati. Corretto un test del CHANGELOG che conteneva un escape fuori da una stringa e aggiornate le aspettative del mock issue 3; la ROADMAP ora descrive i tre checkpoint da integrare. Nessuna chiamata AI o scrittura di traduzioni reali.

- **24 dicembre 2026 alle ore 22:53 CET:** Aggiornati i test dell'executor per riflettere la struttura reale dei checkpoint dell'issue 3: pagina 52 è un prefisso parziale autorizzato, mentre le pagine 41 e 56 contengono footer tradotti in coda al testo storico da separare senza nuova traduzione. Corrette anche le asserzioni sul report di riparazione; la suite resta interamente mock/read-only.

- **24 dicembre 2026 alle ore 22:52 CET:** Corretto un errore di escaping introdotto nella prima revisione del recupero legacy: i separatori dei paragrafi devono essere interpretati come newline reali, non come sequenze letterali `\\n`. Il controllo CI aveva rilevato il problema prima di qualsiasi traduzione o scrittura editoriale; la correzione ripristina il parsing dei checkpoint e mantiene invariati i dati sorgente.

- **24 dicembre 2026 alle ore 22:50 CET:** Corretto il recupero dei checkpoint storici dell'issue 3: le traduzioni di footer già presenti in coda al testo vengono separate e conservate nei campi dedicati, mentre il checkpoint pagina 52 resta riconosciuto come prefisso parziale autorizzato. Corretto anche il confronto degli ID pagina nell'allowlist degli aggiornamenti, che impediva il salvataggio atomico dei record esistenti. Aggiunti controlli mirati; nessuna chiamata AI o modifica ai contenuti editoriali reali.

- **24 dicembre 2026 alle ore 20:50 CET:** Corretto il fixture del test caption-only: l'esempio non deve contenere footer, altrimenti il writer classifica correttamente la pagina come traduzione integrale. Aggiunto un test distinto per pagina composta esclusivamente da biografia/footer.

- **24 dicembre 2026 alle ore 20:47 CET:** Corretto il controllo statico Reader per aspettarsi `reader-content.js?v=readerfix6`, coerente con la cache key aggiornata su tutti i 172 fascicoli; aggiunto il writer e il workflow stesso ai trigger del dry-run, così le modifiche a questi componenti avviano i controlli pertinenti.

- **24 dicembre 2026 alle ore 20:43 CET:** L'estrattore ReadingView separa i blocchi `.footer` dal testo editoriale; prompt/parser/writer mantengono biografie e crediti in un array distinto. L'executor integra i footer mancanti nei checkpoint esistenti tramite aggiornamento atomico e rollback, senza riscrivere traduzione o didascalie già presenti; il dry-run segnala le riparazioni separatamente. Il Reader ricolloca i footer nella posizione nativa e non consuma indici didascalia per gruppi immagine privi di testo. Il dry-run esegue `verify-reader-view.py` e il controllo sintattico del renderer; il cache-bump porta `reader-content.js` alla versione `readerfix6` su tutti i fascicoli. Nessuna chiamata AI o traduzione editoriale reale.

- **24 dicembre 2026 alle ore 20:20 CET:** Completata l'integrazione dei titoli degli articoli (`title_it` in `reading.js`) e del relativo rendering in Reader/etichette accessibili; aggiornate le cache key di `reader-content.js` e `reading-view.js` su tutti i 172 fascicoli. La sorgente nativa esclude pagine immagine prive di testo/caption e i controlli ignorano placeholder di didascalia vuoti: issue 3 risulta composto da 37 pagine editoriali, con 30 checkpoint preservati e 7 mancanti. Il mock end-to-end valida anche 3 titoli storia, 3 titoli articolo e 1 voce correlata senza AI o scritture reali. Il report runtime registra tutte le coppie originale → italiano, con tipo; il workflow live esegue preflight completo e staging esplicito, ma resta gated da costo zero e privacy. Il checkpoint parziale issue 11 pagina 5 resta protetto e bloccherà l'avanzamento quando la sequenza lo raggiungerà. Nessuna richiesta Copilot editoriale.

- **24 dicembre 2026 alle ore 20:13 CET:** Rafforzata la validazione dei checkpoint esistenti: ora controlla anche le posizioni vuote delle didascalie, così che ogni figura mantenga esattamente il proprio slot, e normalizza correttamente gli spazi negli heading sorgente. Il workflow live sincronizza il manifest dai record con `sync_translation_status.py --write` e poi esegue `--check`, come richiesto da RL-13, prima di registrare il CHANGELOG e pubblicare il commit. Aggiunti test mirati; nessuna richiesta Copilot.

- **24 dicembre 2026 alle ore 20:12 CET:** Corretto il workflow operativo aggiungendo l'identificatore del passo di traduzione, necessario per esporre `has_work` e `issue` ai passi condizionali di aggiornamento CHANGELOG e commit. Rafforzato il test statico per impedire regressioni. Nessuna esecuzione AI.

- **24 dicembre 2026 alle ore 20:10 CET:** Integrato il percorso operativo RD-14: workflow GitHub Actions manuale e schedulato (una sola issue per esecuzione), con gate espliciti per costo zero e opt-out privacy, concorrenza singola, client Copilot isolato, executor completo, controllo NTP prima del CHANGELOG e push fast-forward senza force. Lo schedule è inattivo finché non vengono impostate le variabili di conferma; il dispatch manuale richiede entrambe le conferme. Aggiunti test statici del workflow e collegati al dry-run. Il test mock end-to-end dell'issue 3 resta senza AI e senza scritture reali; nessun contenuto editoriale è stato inviato a Copilot.

- **24 dicembre 2026 alle ore 19:26 CET:** Corretto il workflow dry-run: rimosso il riferimento a `test_story_title_prompt.py`, file mai presente nel repository. La suite del prompt esistente copre soltanto la traduzione delle pagine; i test dei titoli delle storie non sono ancora implementati e non vengono più dichiarati o invocati. Nessun modello o contenuto editoriale è stato eseguito.

- **24 dicembre 2026 alle ore 19:19 CET:** Corretto il filtro `paths` del workflow read-only affinché le modifiche al nuovo orchestratore di preparazione attivino sempre i test, anche quando cambia soltanto `translation_pipeline.py`.


- **24 dicembre 2026 alle ore 19:18 CET:** Estesa la preparazione RD-14: i contenuti mancanti vengono raggruppati per articolo con prompt di traduzione strutturati; aggiunto un prompt separato per i titoli delle storie, con validazione di ordine, cardinalità, eccezione Star Wars e trattino breve. La preparazione verifica inoltre la corrispondenza dei titoli sorgente tra home e sidebar. Rimane esclusivamente read-only: nessuna invocazione AI, scrittura o modifica dei checkpoint, in attesa della prova del gate economico a costo zero.


## 24 dicembre 2026 alle ore 19:13 CET · Aggiunta la localizzazione coerente dei titoli delle storie

Aggiunto `scripts/translation_metadata.py` per applicare le forme italiane dei titoli alle storie della sidebar (`title_it` in `issues/<n>/data.js`) e alla home (`stories_it` in `assets/data/catalog.js`). Prima di scrivere confronta numero, ordine e titoli sorgente dei due inventari; rifiuta output incompleti o la sostituzione di traduzioni già presenti, e supporta riesecuzione idempotente. Le due scritture sono atomiche singolarmente con ripristino del primo file se fallisce la seconda. Aggiunti test sintetici e collegati al dry-run; nessun titolo editoriale è stato tradotto o modificato.

## 24 dicembre 2026 alle ore 19:12 CET · Aggiunta la verifica CLI senza richieste al modello

Aggiunto un workflow manuale che installa Copilot CLI e verifica la sintassi dell'allow-list strumenti vuota insieme alla presenza dei flag di isolamento. Il job non esegue checkout, non riceve token o contenuti editoriali, non invoca prompt e non concede permessi GitHub. Serve a collaudare la riga di comando usata dal client prima di qualsiasi richiesta AI.

## 24 dicembre 2026 alle ore 19:11 CET · Aggiunto il writer non distruttivo dei record pagina

Aggiunto `scripts/translation_writer.py`: converte esclusivamente output già validati in record JSON nel formato Reader, unisce i paragrafi con doppia newline, mantiene le didascalie nell'array dedicato e conserva la firma originale nella sola pagina con intestazione. Usa nomi pagina canonici a tre cifre e creazione esclusiva `O_EXCL`; rifiuta collisioni, identità/count non coerenti e percorsi sorgente non sicuri. In caso di errore durante la scrittura del chunk rimuove soltanto i file creati dalla stessa invocazione. Aggiunti test sintetici e collegati al workflow dry-run; nessuna traduzione o scrittura editoriale è stata eseguita.

## 24 dicembre 2026 alle ore 19:06 CET · Collegati i test dei badge alle modifiche della home

Estesi i filtri del workflow dry-run per eseguire i test Node dei badge quando cambiano il modulo di stato, la home, l'indice HTML, il test stesso o il workflow. La modifica del filtro attiva anche la verifica sul commit che lo introduce.

## 24 dicembre 2026 alle ore 19:05 CET · Corretto lo stato dei badge di traduzione nella home

La home considera ora `translation_complete: true` sufficiente per nascondere il badge, indipendentemente da `verified` e `status`; gli issue con pagine tradotte ma non completi mostrano «Traduzione in corso», gli altri «Non Tradotto». Il modulo ricarica il manifest ogni 60 secondi solo quando la scheda è visibile e al ritorno in primo piano, notificando la home per ridisegnare le etichette senza reload. Aggiunti test Node per i tre stati, la separazione dalla verifica Reader e l'aggiornamento dinamico.
## 24 dicembre 2026 alle ore 19:03 CET · Aggiunti prompt strutturati e client Copilot isolato

Aggiunti `scripts/translation_prompt.py` e `scripts/copilot_translation.py` con test sintetici: il primo costruisce richieste JSON che mantengono separati paragrafi e didascalie e rifiuta output con pagine/blocchi mancanti o riordinati; il secondo invoca Copilot CLI senza strumenti disponibili, MCP integrati, telemetria client, configurazioni/estensioni del repository o accesso alla checkout, in una directory temporanea vuota. Timeout, token assente, errore CLI e output vuoto falliscono senza checkpoint. Il workflow dry-run esegue anche i nuovi test. Nessuna chiamata Copilot, traduzione o scrittura editoriale è stata effettuata.

## 24 dicembre 2026 alle ore 19:02 CET · Corretto il test dei contenitori senza immagini

Il primo dry-run con l'estrattore ha evidenziato un'aspettativa errata nel test sintetico: un `div.img-group` privo di immagini non è una figura e il Reader conserva il suo testo come contenuto ordinario. Corretto il test per riflettere il comportamento effettivo del renderer; nessun contenuto del repository è stato modificato.

## 24 dicembre 2026 alle ore 19:01 CET · Aggiunto estrattore deterministico per ReadingView nativi

Aggiunto `scripts/translation_source.py`, estrattore read-only per articoli `native`: verifica prima byte length e CRC32 della fonte locale dichiarata in `reading.js`, poi separa per pagina intestazione, paragrafi e didascalie dei gruppi immagine. L'estrattore rifiuta formati non nativi, riferimenti pagina mancanti e fonti non conformi; non scarica fonti, non usa OCR e non scrive traduzioni. Aggiunti test con HTML sintetico e integrità CRC, collegati al workflow dry-run. Il motore AI e la scrittura dei record restano non implementati.

## 24 dicembre 2026 alle ore 18:58 CET · Confermato opt-out training Copilot

L'utente ha confermato di aver disattivato l'impostazione personale GitHub Copilot `Allow GitHub to use my data for AI model training`. Il gate privacy richiesto prima dell'invio di contenuti editoriali è soddisfatto sulla base della conferma dell'utente. Lo smoke test neutro precedente resta privo di checkout e contenuti del repository; non è stata ancora eseguita alcuna traduzione né trasmesso testo editoriale.

## 24 dicembre 2026 alle ore 18:55 CET · Smoke test Copilot Free riuscito e privacy editoriale

Il workflow isolato `Copilot Free — authentication smoke test` è riuscito con `GITHUB_TOKEN`: Copilot CLI ha restituito la stringa attesa. Il job non ha eseguito checkout, non ha avuto permessi `contents`, non ha abilitato strumenti e non ha ricevuto contenuti del repository. Il test dimostra l'autenticazione e l'accesso a una richiesta Copilot Free nell'Actions runner, non quantifica l'allowance residua né garantisce una quota sufficiente per 172 fascicoli. La documentazione GitHub conferma che in un repository personale l'utilizzo è attribuito al Copilot seat del proprietario e che l'allowance inclusa è distinta dall'overage; additional usage resta disabilitato e il budget AI è impostato a zero.

Prima di inviare testo editoriale, richiedere la disattivazione dell'impostazione personale GitHub Copilot `Allow GitHub to use my data for AI model training`, risultata attiva nell'ultima schermata condivisa. Copilot Free può altrimenti usare prompt, output, codice e contesto per training. Corretto inoltre RD-03: la valutazione congiunta del pilota issue 3 è non bloccante; al raggiungimento di `translation_complete` l'agente passa subito all'issue 4, senza attendere l'utente.


## 24 dicembre 2026 alle ore 18:53 CET · Preparazione smoke test Copilot CLI gratuito

Aggiunto un workflow manuale/triggerato dal solo cambiamento del workflow per verificare l'autenticazione Copilot CLI tramite il token effimero di Actions. Il test invia soltanto un prompt neutro, senza checkout, contenuti del repository, strumenti o permessi di lettura/scrittura; concede esclusivamente `copilot-requests: write`. Serve a verificare la disponibilità effettiva del motore Copilot Free prima di implementare l'agente editoriale. Non abilita additional usage, non configura segreti e non avvia traduzioni.


## 24 dicembre 2026 alle ore 18:51 CET · Allineamento checklist RD-14

Rimossa dalla checklist RD-14 l'ultima formulazione residua che subordinava il passaggio al fascicolo successivo alla verifica Reader. La sequenza automatica dipende esclusivamente dal completamento della produzione traduttiva e dai controlli statici/programmatici; restano bloccanti soltanto i gate tecnici, di sicurezza ed economici previsti.


## 24 dicembre 2026 alle ore 18:49 CET · Verifica Reader separata dall'avanzamento traduzioni

Corretta la regola di sequenziamento su decisione esplicita dell'utente: l'agente deve tradurre i fascicoli in ordine numerico dal 3 al 172 senza attendere la verifica Reader o una conferma tra un fascicolo e il successivo. Introdotto nel manifest il flag indipendente `translation_complete`, che l'agente può impostare soltanto dopo traduzione integrale e controlli statici/programmatici; la selezione del fascicolo successivo dipende esclusivamente da questo flag. `verified` e `status=completed` restano riservati alla verifica Reader umana e alla conferma dell'utente, che possono avvenire in parallelo o dopo il fascicolo 172. Aggiornati AGENTS, ROADMAP, planner, sincronizzazione manifest e test per impedire che il gate umano blocchi la produzione sequenziale. Nessuna traduzione editoriale è stata avviata.


## 24 dicembre 2026 alle ore 18:43 CET · Planner sequenziale in sola lettura

Esteso il planner read-only per individuare il primo fascicolo non verificato nella sequenza 3–172. Il controllo riconcilia i checkpoint dei 170 fascicoli con i JSON effettivamente presenti, preserva il lavoro parziale successivo senza anticiparlo e rifiuta stati completati/verificati fuori sequenza. Per il fascicolo candidato, gli issue 11–40 controllano esclusivamente la presenza e la struttura delle fonti indicizzate già ricostruite nel fork; gli altri fascicoli verificano gli HTML ReadingView nativi dichiarati e le impronte byte/CRC32. Il planner non invoca modelli, non modifica file e non può assegnare la verifica umana: il passaggio al fascicolo successivo richiede lo stato esplicito del manifest dopo conferma dell'utente. L'automazione editoriale resta disabilitata.


## 24 dicembre 2026 alle ore 18:41 CET · Sequenza numerica vincolante per le traduzioni

Recepita la decisione esplicita dell'utente: dopo il fascicolo 3 l'agente deve procedere con 4, 5, 6 e tutti i successivi in ordine numerico stretto, senza salti, fino al 172. Il passaggio al fascicolo successivo è subordinato alla verifica Reader e alla conferma esplicita dell'utente sul fascicolo corrente. Eventuali traduzioni parziali già presenti in fascicoli successivi vanno preservate, ma non anticipano la sequenza. Il planner esistente resta per ora uno scaffold read-only limitato all'audit iniziale del fascicolo 3; la selezione automatica progressiva dovrà essere implementata e testata prima di qualsiasi attivazione AI o scrittura editoriale.


## 24 dicembre 2026 alle ore 18:07 CET · Primo scaffold read-only RD-14

Avviata RD-14 e aggiunto un planner Python deterministico che opera esclusivamente in dry-run: verifica i documenti normativi e di pianificazione, il manifest da 172 fascicoli, la corrispondenza tra record già presenti e checkpoint dell'issue 3, il catalogo e l'integrità byte/CRC32 delle fonti ReadingView native dichiarate. Aggiunti test unitari e workflow manuale con soli permessi `contents: read`, senza trigger pianificato, credenziali AI, scritture o deploy. Il planner non traduce e non può aggiornare manifest, CHANGELOG o commit. Il motore gratuito, le quote e la configurazione anti-addebito restano gate aperti; nessuna traduzione automatica è stata avviata.

## 24 dicembre 2026 alle ore 18:03 CET · Traduzioni indipendenti da RD-13

Su decisione esplicita dell'utente, eliminato il completamento di RD-13 come prerequisito per avviare e proseguire le traduzioni: la traduzione dei 172 fascicoli è la priorità e RD-13 può avanzare in parallelo. L'ispezione tecnica ha rilevato che RD-13 lavora principalmente in `diagnostics/rd13/` e negli entry point del Reader, mentre i record editoriali sono in `content/it/`, nei dati catalogo e nei dati dei singoli issue; non emerge una dipendenza funzionale che imponga di serializzare le due attività. Restano necessari commit atomici su `main` e separazione dei file toccati.

Per evitare che una regressione nei test RD-13 blocchi il deploy delle traduzioni, i test Node RD-13 sono stati separati dal workflow Pages in un workflow dedicato, attivato soltanto dalle modifiche pertinenti o manualmente. Pages continua a eseguire i controlli di traduzione, Reader View e build. Nessuna traduzione è stata avviata e nessun workflow AI è stato attivato.


## 24 dicembre 2026 alle ore 18:00 CET · Deroga RL-20 per timestamp GitHub Actions

Su autorizzazione esplicita dell'utente, RL-20 è stata aggiornata: le esecuzioni GitHub Actions possono usare l'orologio UTC del runner per le nuove voci CHANGELOG solo dopo una verifica positiva della sincronizzazione di sistema (su Ubuntu, controllo previsto tramite `timedatectl show -p NTPSynchronized --value`). Se il controllo non è disponibile o non restituisce `yes`, il job deve arrestarsi senza scrivere. Il timestamp verificato va convertito in `Europe/Rome`. La sorgente `time` resta il riferimento preferito nelle conversazioni ChatGPT. ROADMAP RD-14 aggiornata per rimuovere il blocco di approvazione normativa e mantenere come gate l'implementazione e il test fail-closed. Nessun workflow o agente è stato ancora attivato.


## 24 dicembre 2026 alle ore 17:58 CET · Priorità agente traduzioni e RD-13

Su decisione esplicita dell'utente, aggiunta RD-14 come attività a priorità MASSIMA per creare un agente gratuito e progressivo per le traduzioni dei fascicoli 1–172. La nuova attività prevede orchestrazione deterministica su GitHub Actions, un solo motore AI gratuito da verificare, checkpoint, ripresa senza sovrascritture, sequenza RD-03 → RD-05 → RD-07, controlli automatici e conferma umana Reader dopo ogni fascicolo. L'esecuzione autonoma resta bloccata finché non sono superati i gate indicati nella ROADMAP; in particolare RL-20 non è stato derogato e il runner non può inventare o sostituire la sorgente temporale richiesta. RD-13 è stata declassata da MASSIMA ad ALTA e resta in corso, dopo la predisposizione dell'infrastruttura RD-14. Nessuna traduzione o modifica al runtime è stata avviata.


## 23 dicembre 2026 alle ore 10:05 CET · Allineamento dei test alla nuova UI RD-13

Il run 1553 ha intercettato due difetti nei test introdotti con la griglia stabile: una regex con escape doppio per `</label>` e quattro riferimenti residui alla cache key `rd13-pilot-37`. Corretti la regex e i riferimenti a `rd13-pilot-38`; nessuna ulteriore modifica al runtime.

## 23 dicembre 2026 alle ore 10:04 CET · Righe-toggle RD-13 con griglia stabile

Il posizionamento assoluto delle etichette e delle checkbox non ha eliminato lo spostamento segnalato. Sostituiti i `label` contenitori con righe `div` a griglia a due colonne, etichette associate tramite `for` e checkbox personalizzate con dimensioni fisse in flusso. Il bordo inferiore conserva sempre lo stesso spessore: all'apertura del contenuto cambia soltanto il colore in trasparente, evitando variazioni della geometria della riga. Aggiornati i test statici e la cache key a `rd13-pilot-38` su home e issue 1/12/132. Nessuna modifica alla logica downloader, File locali o video.

## 23 dicembre 2026 alle ore 10:02 CET · Posizionamento a coordinate fisse delle opzioni RD-13

Il posizionamento `top:50%` con `translateY(-50%)` non era stabile: quando `:has()` rimuove il bordo inferiore della riga all'apertura del contenuto, cambia di un pixel l'altezza del padding box usato come riferimento e il centraggio percentuale può spostare il testo di mezzo pixel. Sostituito con coordinate verticali intere e fisse (`top:11px` per il testo; checkbox 18×18 a `top:12px`), senza trasformazioni. Aggiornate le asserzioni di regressione e la cache key a `rd13-pilot-37` su home e issue 1/12/132. Nessuna modifica alla logica downloader, a File locali o ai video.

## 23 dicembre 2026 alle ore 09:59 CET · Correzione delle regressioni nei test RD-13

Il workflow 1540 non ha raggiunto il deploy: il job Node si è fermato per una regex non valida in `home-covers.test.cjs` (slash di `</span>` non escapato) e quattro asserzioni obsolete in `integration.test.cjs` che richiedevano ancora `rd13-pilot-32` anziché la chiave corrente `rd13-pilot-36`. Corrette le sole asserzioni; nessuna modifica al runtime rispetto al commit `1b0c288`.

## 23 dicembre 2026 alle ore 09:58 CET · Ancoraggio assoluto delle etichette RD-13

La precedente riga flex ad altezza fissa non impediva lo spostamento ottico del testo quando i contenuti adiacenti si espandevano. Ora ogni riga-toggle è un riferimento geometrico fisso e label e checkbox sono ancorate separatamente al suo centro con posizionamento assoluto; testo a 20 px di line-height e centratura `translateY(-50%)`, senza correzioni frazionarie. Aggiornata cache key a `rd13-pilot-36` e test statico per entrambi gli ancoraggi. Nessuna modifica alla logica downloader, File locali o video.

## 23 dicembre 2026 alle ore 09:54 CET · Avvio automatico e comando unico Pausa/Riprendi per RD-13

Il download globale parte immediatamente quando il toggle passa a ON; OFF interrompe la sessione come prima. Rimossi i pulsanti «Avvia» e «Riprendi» separati: resta un unico pulsante che alterna «Pausa» e «Riprendi» in base allo stato. Il ripristino dopo chiusura/riapertura resta in pausa; la ripresa avviene dal pulsante unificato. Aggiornata la cache key a `rd13-pilot-35` e le regressioni statiche/integrative. Nessuna modifica al gate File locali o al percorso video.

## 23 dicembre 2026 alle ore 09:52 CET · Corretta la posizione ottica del testo nelle righe RD-13

Il testo delle etichette RD-13 riceve una correzione verticale di -0,5 px indipendente dalla riga e dalla checkbox, per compensare lo spostamento ottico residuo segnalato dopo il precedente intervento. Aggiornata la cache key a `rd13-pilot-34` e aggiunto il controllo statico dedicato. Nessuna modifica alla logica di trasferimento o alla sezione File locali.

## 23 dicembre 2026 alle ore 09:48 CET · Stabilizzata la riga dell'opzione RD-13 durante l'espansione

Le quattro righe-toggle RD-13 hanno ora altezza fissa di 42 px, larghezza e allineamento stabili; il testo è contenuto in uno span a riga singola con ellissi e la checkbox mantiene una colonna fissa. L'apertura dei contenuti associati non modifica quindi posizione, altezza o allineamento della riga dell'opzione attiva. Aggiornata la cache key a `rd13-pilot-33` e aggiunte asserzioni statiche per il layout. Nessuna modifica alla logica di trasferimento o alla sezione File locali.

## 23 dicembre 2026 alle ore 09:43 CET · Allineate le asserzioni RD-13 alla UX corrente

Il run Pages 1503 (`51289200951`) sul commit `c1d21221b6e452ddb27f789e36fffeb89de08a48` si è fermato prima del deploy: 115 test superati e 2 falliti. Entrambe le asserzioni in `home-covers.test.cjs` erano obsolete dopo la modifica UX: una cercava la vecchia etichetta inglese con «including covers», l'altra la cache key `rd13-pilot-31`. Aggiornate rispettivamente alla label corrente «Resources already downloaded» e a `rd13-pilot-32`. Nessuna modifica al runtime; il deploy del commit precedente non è avvenuto.

## 23 dicembre 2026 alle ore 09:41 CET · Rifinita la UX dei controlli RD-13

Rimossa la parentesi esplicativa dall'etichetta «Risorse già scaricate» (anche nella localizzazione inglese). I separatori delle opzioni con contenuto espandibile ora seguono il contenuto visibile: conteggio copertine, gruppo budget/comandi globali e diagnostica; quando il contenuto è chiuso, il separatore resta sotto il toggle. Ridisegnato il limite download con campo numerico compatto, slider a larghezza piena, traccia/cursore più leggibili e valori 1–8 GB allineati ai suoi estremi. Aggiornata la cache key RD-13 a `rd13-pilot-32` e aggiunte asserzioni di regressione. Nessuna modifica alla logica di trasferimento o alla sezione File locali.
## 23 dicembre 2026 alle ore 09:35 CET · Procedura PC RD-13 resa esplicita

ROADMAP aggiornata con istruzioni operative passo-passo per la sessione manuale PC: priorità Reader nelle tre modalità e sui tre issue pilota, navigazione e scheduler condiviso, precaricamento delle 172 copertine, isolamento File locali/cancellazione cache, ripristino dopo chiusura e fallback/errori. Le prove già superate restano escluse; non si richiedono errori artificiali né manipolazioni dei file locali. Nessuna modifica al runtime o ai test automatici.

## 23 dicembre 2026 alle ore 09:30 CET · Suite RD-13 superata

Il run Pages 1500 (`51286905841`) sul commit `8c531b08bd4b083a1282009421e064ebd3426fdc` ha superato tutti i 117 test Node (0 falliti/annullati) e l'intero workflow: sincronizzazione traduzioni, test traduzioni, validazione Reader View, build indice, upload e deploy. È stato prodotto un solo artefatto `github-pages` (54.242.261 byte). ROADMAP aggiornata con la baseline automatica positiva; restano i controlli manuali PC/Android già definiti. Nessuna modifica al runtime.

## 23 dicembre 2026 alle ore 09:28 CET · Correzione della chiusura eccedente nella suite RD-13

Il run Pages 1499 (51286709834) ha fallito prima del deploy: 111 test superati e il file `home-covers.test.cjs` non caricato per `SyntaxError: Unexpected token '}'` alla riga 68. La chiusura del test padre era già presente dopo le asserzioni del contatore; la modifica precedente aveva lasciato anche una chiusura finale duplicata. Rimossa soltanto la parentesi eccedente. Nessuna modifica al runtime.

## 23 dicembre 2026 alle ore 09:27 CET · Correzione della struttura della suite RD-13

Il run Pages 1498 (51286201040) ha eseguito 117 casi: 114 superati, uno fallito e due annullati a cascata; il job si è fermato prima di build, upload e deploy. L'ispezione del file `home-covers.test.cjs` ha individuato una parentesi di chiusura mancante dopo le asserzioni del contatore: i test successivi erano annidati per errore nel test padre. Ripristinata la chiusura, così che i test di disattivazione copertine, invalidazione cache e scheduler siano indipendenti. Nessuna modifica al runtime o al comportamento dell'app.


## 23 dicembre 2026 alle ore 09:25 CET · Terza diagnosi dei test Node RD-13

Il run Pages 1497 (51285673843) non è arrivato al deploy: il job è fallito al passo `Test RD-13 scheduler, storage and integration`, e tutti i passi successivi sono stati saltati. Esito Node: 112 passati, due test effettivi falliti e due annullati a cascata. I log mostrano due aspettative statiche obsolete: la disattivazione copertine incrementa `homeQueueRefresh` prima di svuotare la coda; il bridge Home invoca solo `api.setPage([])`, senza `api.setPage(urls)`. Aggiornate esclusivamente queste asserzioni nei test; nessuna modifica al runtime, alla sezione File locali o ai contenuti.



## 23 dicembre 2026 alle ore 09:21 CET · Seconda diagnosi dei test Node RD-13

Il run Pages 1496 (51285134090) ha eseguito 117 casi: 112 superati; due asserzioni effettive non aggiornate hanno fatto fallire i rispettivi test, con due casi annullati e il test padre della suite copertine segnalato come fallito. La prima asserzione non considerava l'optional chaining nel messaggio `progress` (`scheduler?.setCompleted`); la seconda si aspettava un vecchio bridge della home con l'elenco degli issue, mentre il bridge corrente invia `api.setPage([])` e lascia le copertine alla coda dedicata. Il job si è fermato prima della sincronizzazione/build/upload/deploy. Aggiornate esclusivamente queste due asserzioni nei test, senza modificare runtime o File locali; la suite completa deve essere rieseguita.## 23 dicembre 2026 alle ore 09:18 CET · Prima esecuzione Node nativa e riallineamento dei test RD-13

Il nuovo job Node 20 del run Pages 1495 (51284527310) ha eseguito 117 casi: 103 superati e 13 falliti, con un caso annullato perché il test padre è fallito. Il job è terminato prima delle verifiche successive e non ha prodotto un nuovo artefatto Pages. L'ispezione dei log ha individuato asserzioni statiche non aggiornate rispetto al runtime già presente: cache key del loader (31 contro i vecchi riferimenti 26/30), condizione di attivazione del Reader, percorso di sincronizzazione quando la cartella locale viene rimossa e flag di abilitazione che considera anche la coda copertine. Non sono stati modificati runtime o controlli File locali. Aggiornate soltanto le asserzioni interessate per descrivere il comportamento corrente, mantenendo i controlli semantici; la suite deve essere rieseguita prima di considerare superata la verifica.


## 23 dicembre 2026 alle ore 09:15 CET · Test RD-13 Node integrati nel workflow Pages e gate manuale ridotto

Il run Pages 1494 (51283493182) ha pubblicato con successo il tree corrente sul commit di trigger 398a2dba9a450f53a7101b12b6d081e7518f3846; il run ha prodotto un solo artefatto github-pages. La ROADMAP è stata riallineata a questo deploy e le verifiche manuali sono state ridotte ai soli gate ancora necessari: scheduler integrato sui tre tipi di Reader, 172 copertine, transizioni sicure File locali/cancellazione, riapertura durante trasferimento e sessione Android RL-30.

Aggiunto al workflow Pages Node 20 e l'esecuzione di tutte le suite diagnostics/rd13/tests/*.test.cjs con node:test. I test sono senza browser automation: coprono core scheduler, storage atomico, streaming limitato, lease, gate locale, manifest, copertine, diagnostica e integrazione statica del runtime. Non attestano rendering reale, API browser o comportamento PWA sui dispositivi. Il risultato della prima esecuzione CI sul runtime attuale resta da acquisire; non presentare i precedenti 47/47 o 62/62 come validazione della versione corrente. Playwright, Chromium e Computer Use non vengono introdotti.


## 23 dicembre 2026 alle ore 09:04 CET · Priorità rigide e preemption del trasferimento RD-13

Definito e implementato l'ordine stretto Reader → Prefetch del fascicolo corrente → copertine → Globale; fuori dalla lettura dei fascicoli l'ordine è copertine → Globale. Rimosso il burst di fairness che poteva far avanzare il Globale mentre Prefetch era ancora in coda. Se arriva una richiesta Reader diversa dall'URL attivo, il trasferimento inferiore viene abortito e riaccodato in testa alla propria coda, purché il processo sia ancora abilitato; se l'URL coincide, il Reader condivide il trasferimento. Aggiunto `deferPriority` al core per conservare il lavoro Prefetch interrotto. Aggiornati i test scheduler per l'ordine rigido e la serializzazione. La ROADMAP dettaglia transizioni, toggle, errori, quota, dedup, lazy images, navigazione e gate locale. Il coordinamento lease continua a garantire un solo writer, ma l'arbitraggio della priorità Reader tra schede diverse resta aperto e non viene dichiarato risolto. Cache key aggiornata a `rd13-pilot-31`.


## 23 dicembre 2026 alle ore 08:47 CET · Incluso il precaricamento copertine nel contatore generale delle risorse

Il contatore «Risorse già scaricate» usa il manifest unificato RD-13 (1.258 URL unici), che comprende le copertine oltre alle immagini/font del pilota; le tre URL condivise vengono conteggiate una sola volta. Il conteggio ora filtra i record IndexedDB per URL presente nel manifest e corrispondenza di tipo, dimensione, CRC32 e dimensione Blob, così il numeratore rappresenta soltanto risorse complete e conformi. Il render già eseguito a ogni completamento aggiorna il contatore durante la sequenza di precaricamento. La label chiarisce «incluse copertine» in IT/EN. Aggiornati test e cache key runtime a `rd13-pilot-30`.

 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 23 dicembre 2026 alle ore 08:38 CET · Invalidata la cache del runtime RD-13

Aggiornata a `rd13-pilot-29` la query del loader e delle dipendenze condivise, oltre alle quattro pagine di ingresso del prototipo, perché la modifica del runtime per preservazione e riattivazione delle copertine non venga coperta da risorse `rd13-pilot-28` già memorizzate. Aggiunto un controllo statico dedicato alla coerenza delle versioni.

## 23 dicembre 2026 alle ore 08:36 CET · Preservazione cache copertine e coordinamento code RD-13

La disattivazione di «Precaricamento copertine» arresta soltanto la coda dedicata e abortisce il fetch eventualmente attivo, senza cancellare record IndexedDB verificati. La riattivazione rilegge i record completi dal database, riallinea l'insieme `completed` del scheduler e ricostruisce la coda dalle sole URL mancanti; questo corregge anche il caso in cui il completamento sia avvenuto in un'altra scheda. Se l'utente riattiva rapidamente mentre l'abort è ancora in corso, il catch del trasferimento riaccoda l'asset attivo soltanto quando il toggle è nuovamente ON. Gli eventi di completamento tra schede aggiornano il contatore; token di aggiornamento invalidano le letture IndexedDB obsolete dopo toggle o cancellazione cache. Le code Reader, Prefetch, copertine e Globale restano serializzate dallo stesso scheduler a slot singolo e dal lease multi-scheda; nessuna coda avvia un trasferimento parallelo.

## 23 dicembre 2026 alle ore 08:29 CET · Esteso il precaricamento a tutte le copertine dell'app

Rinominata l'opzione visibile in «Precaricamento copertine» e spostato il contatore subito sotto la riga, con margine dedicato e font da 12 px. Il perimetro è esplicitato come tutte le 172 copertine dell'app: le stesse URL del catalogo alimentano home, Browse/Esplora, Search e pulsante di copertina nel sidepanel Contents dei fascicoli. Il manifest resta composto dalle 172 copertine uniche; non vengono aggiunte immagini editoriali, poster o altre miniature. Il test dedicato confronta i riferimenti di rendering di home/Browse/Search/sidepanel e verifica che `data.cover` in tutti i 172 `issues/<n>/data.js` coincida con `catalog.js`. Aggiornata la cache key del loader e dei moduli a `rd13-pilot-28` nelle quattro pagine del prototipo.

## 23 dicembre 2026 alle ore 08:17 CET · Aggiunto il precaricamento esplicito delle copertine home

Introdotto nel prototipo RD-13 l'interruttore persistente «Precaricamento copertine della home», separato da Prefetch e Download globale. Il nuovo manifest `diagnostics/rd13/home-covers-manifest.json` contiene le 172 copertine della home con size/CRC32 ricavati dal catalogo e dal manifest candidato: 71.894.516 byte complessivi, massimo asset 5.037.638 byte. La coda dedicata trasferisce una risorsa alla volta, verifica l'integrità e riutilizza lo storage IndexedDB RD-13; le risorse `home:true` sono escluse dal Download globale e dalla promozione Prefetch. Priorità scheduler: Reader, Prefetch, copertine home, Globale. Il contatore in fondo alla sezione mostra soltanto i record completi su 172. I trasferimenti incompleti vengono riaccodati durante la navigazione fra home e fascicoli pilota; la cartella locale continua a bloccare tutte le operazioni RD-13. Dopo «Cancella cache» la preferenza resta memorizzata ma la coda non riparte finché l'utente non disattiva e riattiva l'opzione.

Aggiornati il bridge home, il loader e le cache key delle pagine pilota; aggiunti test scheduler e manifest dedicati. ROADMAP aggiornata con specifica e verifiche manuali ancora da eseguire. La verifica browser e l'esecuzione della suite Node sul nuovo codice non sono ancora state effettuate; non dichiarare il comportamento validato fino al loro completamento.

## 23 dicembre 2026 alle ore 07:52 CET · Deploy Pages 1485 verificato e suite d'integrazione riallineata

Verificato il run Pages 1485 (`51269518154`) sul commit `b7e14a7c2fc84328cf3b9c4b226ebfe6190e469b`: tutti i passaggi del job, incluso Upload site e Deploy, sono `success`. La suite `node --test diagnostics/rd13/tests/integration.test.cjs` ha superato 47/47 casi sul contenuto dell'artefatto pubblicato dal run 1484 dopo l'aggiornamento di tre asserzioni obsolete; il runtime non è stato modificato dal commit 1485. La ROADMAP distingue ora questa suite nativa da 47 casi dalla precedente esecuzione estesa 62/62 tramite harness V8. Corretto inoltre il criterio del Reader: con Prefetch e Globale entrambi inattivi non si consulta né alimenta RD-13 e si usa Archive.org. La verifica manuale Prefetch-only richiesta dopo il nuovo deploy resta in attesa dell'esito dell'utente.

## 23 dicembre 2026 alle ore 07:48 CET · Verificata la suite d'integrazione RD-13

Il deploy Pages del commit precedente è riuscito. La suite `node --test diagnostics/rd13/tests/integration.test.cjs`, eseguita sul contenuto esatto dell'artefatto pubblicato, ha inizialmente evidenziato tre asserzioni obsolete: un test descriveva ancora l'attivazione Reader senza gate, uno usava il vecchio percorso relativo del loader e uno si aspettava la precedente gestione del trasferimento su `pagehide`. Riallineati i tre test al comportamento corrente senza modificare il runtime. Nuova esecuzione: 47 test superati, 0 falliti. Il controllo browser manuale e la verifica sui due dispositivi Android restano da eseguire secondo ROADMAP e RL-30.

## 23 dicembre 2026 alle ore 07:45 CET · Riallineati gate RD-13, test e roadmap

La verifica di routine ha rilevato che il runtime applicava correttamente il gate OR deciso dall'utente, ma una regressione automatica e due passaggi della ROADMAP descrivevano ancora il vecchio gate AND. Aggiornati il test deterministico e la specifica RD-13: Prefetch ON da solo abilita la cache Reader; in alternativa basta Globale ON con sessione `running`; quando entrambi sono inattivi, o File locali è collegato/in attesa permessi, il Reader usa Archive.org senza lookup RD-13. Nessuna modifica al runtime, ai dati cache, a File locali o al percorso video.

## 23 dicembre 2026 alle ore 07:40 CET · Gate Reader consentito da uno solo dei due percorsi

Corretto il gate RD-13 su indicazione dell'utente: la cache della pagina corrente è consentita se Prefetch è attivo **oppure** se Download globale è attivo e la sessione globale è `running`. Non è necessario attivare contemporaneamente Prefetch e globale. Il globale, da solo, non abilita la cache se il toggle è disattivato, la sessione non è stata avviata, è in pausa o è interrotta. La cartella locale collegata/in attesa di permessi continua a disabilitare completamente RD-13. Aggiornati test, specifica operativa e cache key `rd13-pilot-26`.


## 23 dicembre 2026 alle ore 07:37 CET · Invalidata la cache dei moduli RD-13

Aggiornate le versioni di cache del loader RD-13 nella home e nei tre fascicoli pilota e la versione dei moduli caricati dal loader, così il nuovo gate Reader/Prefetch viene effettivamente scaricato dal browser. Il bridge mantiene la propria versione perché non è stato modificato.


## 23 dicembre 2026 alle ore 07:36 CET · Bloccate anche le promozioni Prefetch durante la pausa

Il gate della cache Reader è stato esteso alla coda Prefetch: una promozione issue non può più accodare risorse quando il globale non è `running`. Quando il gate si chiude, le richieste Prefetch vengono ricondotte alla coda globale (se la sessione è ancora attiva) o rimosse e un trasferimento Prefetch attivo viene abortito; così una pagina corrente non può essere scaricata indirettamente dalla priorità Prefetch mentre il globale è in pausa o disattivato. Aggiornata la regressione automatica e precisata la specifica RD-13.


## 23 dicembre 2026 alle ore 07:35 CET · Gate della cache Reader subordinato ai toggle RD-13

La cache della pagina corrente non deve operare come percorso on-demand indipendente. Il resolver RD-13 è ora abilitato soltanto quando Prefetch è attivo, Download globale è attivo e la sessione globale è `running`; in pausa, con globale disattivato/interrotto o Prefetch disattivato, il flag del resolver viene rimosso, la coda Reader viene svuotata e un trasferimento Reader attivo viene abortito. In tali stati il Reader usa il percorso remoto Archive.org senza lookup o nuovi trasferimenti RD-13; gli asset già verificati restano conservati. Aggiornati test d'integrazione e specifica RD-13 nella ROADMAP. File locali e percorso video invariati.


## 23 dicembre 2026 alle ore 07:27 CET · Ripresa automatica del globale nella navigazione RD-13

La sessione globale conserva lo stato `running` durante la navigazione same-tab fra home e issue pilota: il loader marca soltanto i normali clic same-tab verso queste pagine e il runtime consuma il marcatore al ripristino. La coda globale viene ricostruita e il download riparte automaticamente nella nuova pagina; il singolo trasferimento attivo al cambio documento viene abortito e rischedulato se incompleto. Una riapertura della scheda senza marcatore mantiene invece la regola di ripristino in pausa. Lasciando un fascicolo, il trasferimento attivo Prefetch/Reader viene interrotto; al ritorno Prefetch ricostruisce la coda del solo fascicolo corrente, saltando le risorse già verificate in IndexedDB. Le preferenze dei due toggle restano persistenti e indipendenti dalla lingua. Gli errori RD-13 vengono conservati in `sessionStorage`, riformulati nella lingua corrente e continuano a comparire nel box rosso anche dopo la navigazione; gli errori IndexedDB nel conteggio cache non vengono più ignorati. Aggiornati test d'integrazione, cache key del loader, ROADMAP e CHANGELOG. Nessuna modifica a File locali, resolver video o contenuti editoriali.


## 23 dicembre 2026 alle ore 07:11 CET · Persistenza dell'apertura della diagnostica RD-13

Lo stato espanso di «Diagnostica download» era conservato soltanto in una variabile runtime, quindi tornava chiuso a ogni navigazione completa fra home e fascicoli, anche quando il flag del prototipo e la sessione cache restavano attivi. L'apertura viene ora salvata in `sessionStorage` per la scheda corrente e ripristinata all'inizializzazione della pagina successiva; la scelta non viene condivisa fra schede né resa permanente fra sessioni browser. Aggiunta regressione statica e aggiornate le cache key del loader.


## 23 dicembre 2026 alle ore 07:09 CET · Resi automatici i tentativi di cancellazione cache RD-13

Il comando «Cancella cache» ora riprova ad acquisire il lease condiviso per un massimo di 25 secondi, con intervalli di 500 ms, invece di fallire al primo conflitto tra schede. Durante l'attesa il pulsante resta disabilitato e il messaggio spiega che il tentativo è automatico; se il lease rimane occupato oltre il timeout, il messaggio finale invita ad attendere qualche secondo e riprovare. La cancellazione procede soltanto dopo l'acquisizione esclusiva del lease e continua a interessare esclusivamente il namespace RD-13; se nel frattempo viene attivata la cartella locale, il tentativo si interrompe senza modificarla. Aggiornate le regressioni e le cache key della home e dei tre fascicoli pilota.


## 23 dicembre 2026 alle ore 06:53 CET · Esteso il gate RD-13 alla home e alle copertine pilota

Aggiunto il loader RD-13 alla home, con risoluzione del percorso manifest dalla root e propagazione del parametro `rd13-prototype=1` nei collegamenti fra home e issue 1/12/132. Un bridge dedicato accoda le tre copertine pilota mostrate nel catalogo. La verifica del manifest ha confermato che tutte e tre le copertine erano già presenti fra le 1.089 immagini condivise, compresa quella issue 132 (372.116 byte, CRC32 1874923223); sono state soltanto marcate come risorse home, senza duplicare URL o aumentare il volume. Le altre 169 copertine del catalogo restano escluse, così il gate non espande il download alle risorse di fascicoli non pilota. Il box «Pagina corrente» è stato spostato all'interno del pannello espandibile «Diagnostica download». Home e fascicoli riutilizzano lo stesso namespace IndexedDB, scheduler e metadati di sessione; la ripresa dello stato dopo navigazione resta da verificare nel browser. Nessuna modifica a File locali, renderer, video o asset editoriali.

## 23 dicembre 2026 alle ore 06:49 CET · Allineate le asserzioni UI alle etichette del pilota condiviso

Corrette le due aspettative di testo residue nei test d'integrazione: le etichette EN/IT verificano ora il nome effettivo «Download globale dei fascicoli pilota» invece della precedente dicitura riferita al solo issue 1. Nessuna modifica al comportamento runtime.

## 23 dicembre 2026 alle ore 06:48 CET · Abilitata la lettura della cache indipendentemente dai download

Corretto anche il flag che abilita il resolver RD-13: prima restava attivo soltanto con Prefetch o Globale abilitati, quindi le risorse appena scaricate dalla coda Reader non sarebbero state riutilizzate dal Reader con entrambi gli interruttori spenti. Nel solo contesto prototipo il resolver può ora consultare la cache ogni volta che File locali non è collegato o in attesa permessi; questo abilita esclusivamente la lettura degli asset già verificati e non avvia download. Con File locali il flag viene rimosso e il gate continua a bloccare lookup e scritture. Aggiornate la regressione e le cache key. Il modulo `assets/js/local-source.js` resta invariato.

## 23 dicembre 2026 alle ore 06:46 CET · Resa autonoma la coda Reader e sostituita la diagnostica manuale

La verifica del runtime ha rilevato che `applyReaderPriority()` accodava le immagini della pagina soltanto se Prefetch era attivo o il Globale in esecuzione: con entrambi disattivati la pagina non veniva acquisita automaticamente, in contrasto con la priorità Reader prevista. La coda Reader ora opera sempre on-demand quando il gate File locali consente RD-13, precede Prefetch/Globale e continua anche con il Globale in pausa o disattivato; i due interruttori mantengono il controllo esclusivo sulle rispettive code. Un trasferimento Globale/Prefetch già condiviso con la pagina corrente non viene abortito disattivando la relativa coda. Rimossa la verifica manuale «Verifica immagini della pagina corrente» e il relativo codice. La diagnostica mostra lo stato della pagina corrente e contatori Reader separati, inclusi richieste, selezioni, trasferimenti, cache verificata, condivisioni, errori e byte. Aggiornate regressioni, cache key del loader e documentazione; File locali, renderer Reader, asset e percorso video non sono stati modificati. I test browser restano da eseguire dopo il deploy.

## 23 dicembre 2026 alle ore 06:31 CET · Chiarita l'estensione del comando globale pilota

Rinominata l'etichetta del comando Globale per indicare esplicitamente che copre l'insieme dei tre fascicoli e aggiornato il riepilogo RD-13 in ROADMAP per riflettere il perimetro di test issue 1, 12 e 132.


## 23 dicembre 2026 alle ore 06:30 CET · Allineate le regressioni alla sessione condivisa

Aggiornate le asserzioni d'integrazione rimaste legate alle vecchie cache key e ai manifest per singolo issue: i test ora verificano il manifest aggregato, la promozione dinamica del fascicolo e la versione corrente del loader su tutti e tre gli indici.


## 23 dicembre 2026 alle ore 06:29 CET · Unificata la sessione RD-13 dei tre fascicoli pilota

Il prototipo usa un manifest aggregato deduplicato per issue 1, 12 e 132 (1.089 immagini) e ricostruisce lo scheduler globale sull'intero insieme a ogni navigazione: database, stato globale, coda e denominatore del contatore restano comuni; una sessione interrotta dalla navigazione si ripristina in pausa. Aggiunto il controllo di sola lettura delle immagini della pagina corrente, che verifica record completi, dimensione e CRC32 ricalcolato dal Blob; il controllo non esegue lookup quando File locali è collegato o in attesa permessi. Aggiornata la cache key del prototipo e aggiunte regressioni statiche. I test browser di navigazione e verifica cache restano da eseguire.


## 23 dicembre 2026 alle ore 06:19 CET · Esteso il prototipo RD-13 agli issue 12 e 132

Aggiunta integrazione isolata del loader RD-13 agli issue 12 (ReadingView indicizzato) e 132 (quattro ReadingView `interactive`). Il runtime seleziona il manifest dal numero del fascicolo e la promozione Prefetch usa lo stesso identificativo; generati manifest per 181 immagini dell'issue 12 e 754 dell'issue 132, escludendo video, poster `local-media` e font. La priorità Reader riutilizza i marcatori pagina già prodotti da `reader-content.js` per renderer indicizzati e interattivi. File locali, renderer editoriali e percorso video non vengono modificati. Restano da eseguire le prove manuali browser EN/IT sulle due tipologie.


## 23 dicembre 2026 alle ore 06:10 CET · Allineati tutti i toggle al completamento del trasferimento Reader attivo

La verifica d'integrazione ha rilevato che il toggle Globale e quello Prefetch conservavano ancora un abort del trasferimento Reader in corso in alcuni handler. Rimossi tutti gli abort introdotti per tali toggle: le richieste Reader pendenti vengono ritirate quando entrambe le code sono inattive, ma l'asset già in trasferimento termina; la selezione della cartella locale continua invece ad abortirlo prima del commit. Aggiornate le regressioni per entrambi i toggle.

## 23 dicembre 2026 alle ore 06:09 CET · Preservato il trasferimento Reader attivo quando si disattiva il Globale

La priorità della pagina corrente resta un trasferimento on-demand condiviso con il Reader: disattivare Prefetch o Download globale rimuove le richieste Reader ancora pendenti quando non esiste più una coda attiva, ma non abortisce l'immagine della pagina già in trasferimento. Questo conserva il comportamento di sicurezza esistente per i trasferimenti on-demand; la cartella locale continua invece ad abortire ogni trasferimento RD-13 prima del commit. Aggiunta regressione d'integrazione.

## 23 dicembre 2026 alle ore 06:08 CET · Rifinita la gestione della priorità Reader nelle transizioni di coda

Corrette le transizioni della coda Reader quando il Globale viene messo in pausa/ripreso o disattivato, e quando si cancella la cache: le richieste della pagina corrente non aggirano la pausa, vengono ripristinate al livello Globale e ripromosse alla ripresa; la cancellazione svuota anche la coda Reader. Allineati i contatori delle risorse già presenti e rimossa l'osservazione DOM globale non necessaria dal bridge. Aggiunto un test scheduler e una regressione d'integrazione. Nessuna modifica al sistema File locali o al percorso video.

## 23 dicembre 2026 alle ore 06:05 CET · Definita e avviata la priorità dinamica della pagina letta in RD-13

Aggiunta a RD-13 la priorità dinamica Reader > Prefetch > Globale, applicabile sia alla Modalità Pagina sia a Reading Mode (pagina individuata dalla posizione di scorrimento, con Fit incluso). La ROADMAP specifica il bridge isolato del prototipo, la promozione/demozione delle risorse al cambio pagina, la deduplicazione, il limite di un trasferimento, il comportamento con entrambe le funzioni OFF e il fatto che il Reader non attende la cache. La cartella locale resta intoccata: nessuna modifica a assets/js/local-source.js, reader-info.js, remote-media.js, ai controlli/handler File locali o al percorso video; ogni accodamento RD-13 è subordinato al gate esistente. Implementazione e test deterministici avviati nello stesso commit; le verifiche browser EN/IT restano da eseguire dopo il deploy.

## 23 dicembre 2026 alle ore 05:38 CET · Precisati i test manuali RD-13 ancora aperti

Aggiornata la checklist RD-13 per non ripetere le verifiche già riferite dall'utente come OK: Prefetch isolato, download globale isolato e riapertura ordinaria restano registrati come eseguiti. La prossima verifica manuale richiesta è il funzionamento combinato Prefetch + globale, inclusi deduplicazione e contatori; restano inoltre da provare nel browser pausa/ripresa, terminazione tramite disattivazione del toggle globale con successivo nuovo avvio e chiusura/riapertura durante un trasferimento attivo. Non sono stati attribuiti esiti manuali a questi casi sulla base dei soli test statici d'integrazione. Corretto a 05:36 CET il timestamp della voce precedente usando l'ora committer del commit che ha introdotto la modifica runtime (04:36:46 UTC). Nessuna modifica al codice o ai risultati dei test.

## 23 dicembre 2026 alle ore 05:36 CET · Semplificati i comandi del download globale RD-13

Rimosso il pulsante «Interrompi» dalla UI del prototipo. La terminazione della sessione è già disponibile disattivando il toggle «Download globale»: il runtime abortisce il trasferimento globale attivo, ferma lo scheduler e persiste lo stato `stopped`; la coda viene ricostruita al successivo «Avvia» in base alle risorse non ancora completate. «Pausa» resta distinto: conserva la coda pendente e lascia terminare il trasferimento attivo; «Riprendi» continua la stessa sessione. Rimossi handler, riferimenti DOM e traduzione del pulsante; aggiornate le istruzioni UX in ROADMAP e la cache key a `rd13-pilot-15`. Aggiunto test d'integrazione che verifica assenza del comando ridondante e terminazione tramite toggle. La decisione non cambia il comportamento dello scheduler né la semantica del toggle globale. Le altre occorrenze descrittive della terminazione volontaria nella ROADMAP sono state allineate alla disattivazione del toggle.

## 23 dicembre 2026 alle ore 05:29 CET · Registrati i test manuali RD-13 e chiarita la semantica di pausa/interruzione

L'utente ha completato su PC le otto aree della sessione manuale RD-13 e ha riferito esito OK: chiusura/riapertura, inattività con cartella collegata, fallback Archive.org dopo lo scollegamento esplicito, Prefetch, download globale, persistenza, navigazione multi-scheda di base e UI inglese/italiana. La prova multi-scheda è avvenuta con Prefetch e globale disattivati, quindi non certifica lease/worker durante trasferimenti concorrenti o cancellazione coordinata. La cartella contiene tutti gli asset dell'issue 1: il caso browser di una risorsa locale mancante/pagina mista resta non verificato; il fallback diretto per asset assente resta coperto dal test deterministico. Restano inoltre aperti budget/LRU, cancellazione cache, transizione della cartella durante un trasferimento e gate Android.

Verificata la distinzione implementata tra i comandi: «Pausa» imposta lo scheduler in `paused`, conserva la coda globale e non abortisce la risorsa già in trasferimento, che può completarsi; «Riprendi» continua la coda residua. «Interrompi» abortisce il trasferimento globale attivo, porta lo scheduler in `stopped` e svuota la coda pendente; un successivo «Avvia» ricostruisce la coda dalle risorse del manifest non ancora completate/verificate, conservando gli asset già acquisiti. La differenza è quindi reale, ma può non essere percepibile quando il trasferimento attivo termina molto rapidamente. Aggiunti due test di regressione in `diagnostics/rd13/tests/integration.test.cjs` per stati/coda dello scheduler e comportamento dei due handler; verificati sintassi e scenari in harness V8 isolato. Nessuna modifica al runtime.


## 23 dicembre 2026 alle ore 05:11 CET · Verificata la visualizzazione delle immagini dalla cartella locale

Nel prototipo RD-13 issue 1 su PC, con cartella locale collegata e Prefetch/Download globale disattivati, l'utente ha aperto una pagina con più immagini e ha confermato che tutte vengono visualizzate correttamente. La prova attesta la lettura degli asset presenti nella cartella nel caso osservato; non verifica pagine miste, inattività RD-13 tramite diagnostica, riapertura del Reader, transizioni durante trasferimento, multi-scheda o Android. Le 10 risorse RD-13 già scaricate restano conservate; la cache non è stata cancellata.

## 23 dicembre 2026 alle ore 05:07 CET · Aggiunta la simulazione deterministica del fallback Archive.org

Aggiunto in `diagnostics/rd13/tests/local-gate.test.cjs` un test che esegue il resolver effettivo della cartella locale in isolamento, simulando una risorsa assente dall'indice. Sia con cartella `connected` sia con `needsPermission`, la lettura locale viene tentata, il resolver restituisce `null` e `rd13Blob` non viene invocato; il chiamante mantiene il ramo diretto `im.src=url` verso l'URL originale Archive.org. Il test è stato eseguito in un harness V8 isolato: 2/2 casi superati; sintassi del file test verificata. `assets/js/local-source.js` è rimasto invariato (SHA invariato `0f589df1a604b2ac7f552d7b873d6cc3c3ea4e03`). Nessuna cartella reale è stata modificata e nessun test browser è stato eseguito. La verifica non attesta il rendering visivo nel Reader; restano aperte le prove end-to-end browser, multi-scheda e pagine miste.

## 23 dicembre 2026 alle ore 05:02 CET · Registrata la prima osservazione manuale con cartella locale

Nel prototipo RD-13 issue 1 su PC, l'utente ha collegato una cartella locale dopo che il download era avanzato rapidamente: i contatori mostravano 10 risorse globali completate e verificate (1,77 MiB), zero errori e zero interruzioni nella colonna globale; la colonna Prefetch mostrava un trasferimento interrotto. L'utente non è riuscito a selezionare la cartella durante il trasferimento globale attivo e riferisce che il comportamento generale sembra corretto. La cartella risulta collegata e RD-13 deve restare inattivo. L'osservazione è positiva ma non prova l'abort di un trasferimento globale attivo. Restano da verificare il fallback diretto Archive.org per risorse mancanti/pagine miste e le altre prove end-to-end con cartella locale.

## 23 dicembre 2026 alle ore 04:54 CET · Corretto un'asserzione del test d'integrazione RD-13

La suite deterministica eseguita nell'harness V8 ha individuato un'asserzione troppo rigida sul CSS del pulsante «Cancella cache»: il runtime include un punto e virgola finale valido. Il test ora accetta entrambe le forme equivalenti. Nessuna modifica al runtime.

## 23 dicembre 2026 alle ore 04:52 CET · Corretto il test della spaziatura RD-13

La prima sostituzione aveva lasciato nel test di integrazione il valore precedente di 14 px. Corretta l'asserzione a 4 px e ricontrollata la coerenza con il CSS runtime; nessuna modifica al comportamento oltre alla spaziatura già registrata.

## 23 dicembre 2026 alle ore 04:52 CET · Avvicinato il separatore alla riga Diagnostica download

Ridotto da 14 a 4 px il margine superiore della riga «Risorse già scaricate», mantenendo invariati il bordo superiore e gli 8 px interni sotto il separatore: la distanza tra «Diagnostica download» e la linea ora è allineata alla spaziatura compatta del separatore precedente. Aggiornata l'asserzione CSS e la cache key a `rd13-pilot-14`.

## 23 dicembre 2026 alle ore 04:48 CET · Rifinita la spaziatura dei controlli RD-13

La precedente correzione agiva soltanto sul margine inferiore dei pulsanti e non neutralizzava i margini verticali predefiniti del testo di stato e dei comandi; per questo la distanza percepita non cambiava. Ora i margini interni del gruppo globale sono espliciti e compatti (4 px), mentre il blocco del budget riceve 8 px di spazio superiore per separare «Limite download» dal controllo precedente. Aggiornati i test CSS e la cache key a `rd13-pilot-13`.

## 23 dicembre 2026 alle ore 04:44 CET · Ridotto lo spazio prima della diagnostica RD-13

Azzerato il margine inferiore dei comandi del download globale, che aggiungeva spazio non presente tra le altre righe di controllo e la voce «Diagnostica download». Il margine resta invariato sopra i comandi; aggiunta una regressione CSS e aggiornata la cache key a `rd13-pilot-12`.

## 23 dicembre 2026 alle ore 04:41 CET · Eliminata la doppia linea a diagnostica chiusa

La linea inferiore del controllo «Download diagnostics»/«Diagnostica download» viene rimossa in modo permanente quando è seguito dal pannello diagnostico, non soltanto mentre il pannello è aperto. La riga «Risorse già scaricate» mantiene la propria linea superiore, quindi resta un unico separatore sia a pannello aperto sia chiuso. Aggiornati test di regressione e cache key a `rd13-pilot-11`; nessuna modifica al downloader, alla sezione File locali o al percorso video.


## 23 dicembre 2026 alle ore 04:39 CET · Aggiornato il gate di verifica RD-13 dopo il deploy 1429

Il run Pages 1429 (`51239370185`) sul commit `53070aef073cff57bad9aa866a16d973b3c67dd9` è riuscito in tutti i nove step, incluso Deploy. La validazione end-to-end resta aperta in inglese e italiano. L'utente usa un account ChatGPT gratuito senza Computer Use: le prove nel Reader reale devono essere eseguite dall'utente nel proprio browser; l'assistente prepara istruzioni e analizza le evidenze, senza fingere controllo browser né introdurre Playwright. Durante la revisione è stata individuata un'asserzione obsoleta nella suite di integrazione che richiedeva `rd13-pilot-9` nell'indice issue 1; aggiornata a `rd13-pilot-10` per allinearla a loader e pagina effettivi. La suite Node completa non è stata eseguita.

## 23 dicembre 2026 alle ore 04:37 CET · Separata stabilmente la riga delle risorse scaricate

La riga «Risorse già scaricate» mantiene ora il bordo superiore anche quando «Diagnostica download» è aperta. Il contenuto della riga, la barra di progresso e il comando di pulizia sono distanziati leggermente dal separatore tramite margine e padding superiori. Aggiunta un'asserzione CSS di regressione e aggiornata la cache key a rd13-pilot-10; nessuna modifica al comportamento del downloader o alla sezione File locali.

## 23 dicembre 2026 alle ore 04:34 CET · Pubblicato il prototipo RD-13 localizzato

Il run Pages 1427 (`51238734498`) ha completato con successo tutti i passaggi, incluso Deploy, sul commit con cache key `rd13-pilot-9`. Eseguiti controlli V8 di sintassi su runtime, loader, gate, coordinamento, test e resolver; controlli statici confermano il gate locale, il fallback remoto diretto, il trasferimento singolo con commit atomico, la presenza delle stringhe EN/IT e l'assenza di integrazioni nel percorso video. La suite Node completa e le prove browser end-to-end non sono state eseguite: l'ambiente di lavoro non espone un browser interattivo per pilotare il Reader. Restano da svolgere in EN e IT le prove su collegamento cartella durante trasferimento, multi-scheda e pagine con risorse miste; non dichiarare RD-13 verificato finché non sono state eseguite.

## 23 dicembre 2026 alle ore 04:33 CET · Rifinito il conteggio localizzato RD-13

Il conteggio delle risorse già scaricate ora usa anche il sostantivo corretto in inglese («resources») invece di lasciare «risorse» nella modalità EN. Aggiornata la cache key a `rd13-pilot-9` e aggiunta l'asserzione di regressione corrispondente. Nessuna modifica al resolver, allo scheduler o alla sezione File locali.

## 23 dicembre 2026 alle ore 04:32 CET · Localizzata la UI RD-13 e ampliata la verifica multilingue

La UI cache del prototipo issue 1 ora seleziona l'inglese o l'italiano usando la preferenza condivisa `cinefex-language`. Sono localizzati controlli, diagnostica, stati, messaggi di errore e conferma «Cancella cache»; il comportamento e la sezione File locali restano invariati. Aggiunti test statici per entrambe le serie di stringhe e aggiornata la cache key a `rd13-pilot-8`. La ROADMAP richiede ora di eseguire le prove end-to-end sia in EN sia in IT. Il deploy Pages del run 1420 è riuscito in tutti gli step, incluso Deploy; non è stata però eseguita una sessione browser interattiva, quindi le prove funzionali restano aperte.

## 23 dicembre 2026 alle ore 04:28 CET · Rifinita la diagnostica e dimensionato il comando di pulizia RD-13

La riga «Diagnostica download» ora perde il bordo inferiore quando il pannello è aperto; il contenuto diagnostico ha più respiro prima di «Risorse già scaricate» e il testo esplicativo è riallineato più in alto. «Cancella cache» usa font e padding dei pulsanti «Controlla di nuovo la cartella» e «Usa Archive.org». Aggiornata la cache key del runtime e aggiunto un test di regressione CSS. La diagnosi del deploy precedente ha individuato un errore temporaneo nella lettura dei metadati dell'artefatto Pages: l'upload `github-pages` risultava completato, ma `actions/deploy-pages` ha ricevuto zero artefatti. Non risultano errori nei passaggi di build o upload; il deploy va ritentato senza modificare la configurazione sulla base di questa evidenza.

## 23 dicembre 2026 alle ore 04:25 CET · Invalidata la cache del loader RD-13

Aggiornata anche la query del `reader-cache-loader.js` nell'indice dell'issue 1, così il browser carica la versione che include il nuovo modulo di gate. Aggiunta un'asserzione di regressione sull'allineamento della cache key tra indice e loader.

## 23 dicembre 2026 alle ore 04:24 CET · Resa interrompibile anche l'eviction durante il collegamento della cartella

La verifica della transizione ha evidenziato che un'eviction IndexedDB già avviata poteva completarsi dopo la selezione della cartella locale. Il runtime ora conserva il riferimento alla transazione LRU attiva e la abortisce insieme al trasferimento quando la cartella diventa attiva; il percorso di trasferimento ricontrolla il gate anche dopo la conclusione dell'eviction, mentre il trim autonomo non aggiorna lo stato dopo il cambio di modalità. Estesi i test deterministici per coprire l'annullamento dell'eviction in corso. Nessuna modifica al sistema File locali.

## 23 dicembre 2026 alle ore 04:22 CET · Rafforzato e testato il gate File locali di RD-13

Aggiunto `diagnostics/rd13/local-gate-core.js` e collegato al loader del prototipo. Il runtime ora verifica il gate prima di lookup asset, promozione della coda, fetch, eviction e commit, ripetendolo dopo le attese che precedono operazioni distruttive. La selezione della cartella interrompe il trasferimento attivo senza scrivere metadati di sessione RD-13; anche gli aggiornamenti di sessione sono rifiutati mentre la modalità locale è attiva. Aggiunti sette casi deterministici per cartella collegata, permessi pendenti, modalità remota, effetti collaterali, fallback Archive.org e transizione prima del commit. `assets/js/local-source.js`, `reader-info.js`, i controlli File locali e il percorso video restano invariati. I test unitari del gate sono stati eseguiti nel controllo V8 disponibile; il runner Node nativo e le prove browser restano non eseguiti. La validazione end-to-end locale e multi-scheda rimane aperta.

## 23 dicembre 2026 alle ore 04:18 CET · Semplificata l'apertura della diagnostica RD-13

La diagnostica download non usa più un accordion: è una sezione `div` nascosta inizialmente e mostrata soltanto attivando il checkbox «Diagnostica download», allineato a destra come i toggle Prefetch e Download globale. Uniformati allineamento verticale e spaziatura delle righe interne. Aggiunto un controllo automatico sul markup e sul comportamento di apertura; nessuna modifica al conteggio o alla raccolta dei dati diagnostici.

## 23 dicembre 2026 alle ore 04:15 CET · Eseguita la suite automatica RD-13 aggiornata

Eseguiti tutti i sette file di test RD-13 presenti su main: 62/62 casi superati in un harness V8 che fornisce polyfill minimi per le API Node mancanti. Il runner `node --test` nativo non è stato eseguito: il clone del repository nel checkout locale è fallito per errore DNS. Verificata anche la sintassi dei moduli cache, scheduler, storage, trasferimento, coordinamento, diagnostica e loader. Gli SHA dei moduli `assets/js/local-source.js`, `assets/js/remote-media.js` e `assets/js/reader-info.js` coincidono con quelli già verificati, quindi questi file restano invariati. La suite contiene controlli statici sul gate locale `connected/needsPermission`, ma non simula ancora tutti gli effetti collaterali del runtime: le prove comportamentali complete con cartella collegata e permessi pendenti restano aperte. Nessuna modifica applicativa o test browser eseguiti.

## 23 dicembre 2026 alle ore 04:11 CET · Riallineata la roadmap RD-13 alla validazione del prototipo reale

La scheda RD-13 distingueva ancora fasi di integrazione già realizzate da verifiche non eseguite e descriveva come «verificato» il gate locale sulla sola base del codice. La roadmap ora registra il prototipo Reader issue 1, le impostazioni reali, il coordinamento multi-scheda e la diagnostica come implementati, ma mantiene esplicitamente aperta la validazione end-to-end. Il precedente risultato 58/58 è qualificato come esecuzione storica: i test aggiunti successivamente non sono ancora stati inclusi in una nuova esecuzione completa. Sostituite le fasi obsolete con una matrice di prove distinte per Archive.org, cartella locale collegata, permessi pendenti, transizioni durante trasferimento, multi-scheda, cancellazione, rollback e verifica Android RL-30. Nessun codice applicativo o comportamento del Reader è stato modificato.

## 23 dicembre 2026 alle ore 04:03 CET · Aggiunta diagnostica separata per Prefetch e download globale

Il prototipo issue 1 espone ora, in un dettaglio chiuso per impostazione iniziale, contatori distinti per la coda prioritaria e quella globale: richieste accodate, selezioni, trasferimenti avviati, risorse già presenti, completamenti verificati, byte verificati, interruzioni, errori e richieste prioritarie condivise con un trasferimento globale già attivo. I contatori sono salvati nelle preferenze isolate del prototipo, sopravvivono ai ricaricamenti e vengono azzerati da «Cancella cache». Aggiunto un modulo puro con test dedicati; aggiornate le cache key del loader. Nessuna modifica a File locali, resolver media o percorso video. La verifica browser e i tre scenari end-to-end restano da eseguire.

## 23 dicembre 2026 alle ore 03:54 CET · Reso esplicito il consenso al prefetch

Il prototipo avviava la coda on-demand all'apertura perché il valore predefinito della preferenza `prefetch` era `1`. Il default è ora `0` sia all'inizializzazione sia alla sincronizzazione tra schede: nessuna risorsa parte automaticamente finché l'utente non attiva «Prefetch». Il download globale resta separato e richiede toggle e comando «Avvia». Aggiunto un test di regressione sul default opt-in.

## 23 dicembre 2026 alle ore 03:49 CET · Allineate le nuove schede e gli stati globali

Le nuove schede ora rispettano anche una selezione della cartella locale già in corso; la segnalazione pendente scade dopo 15 minuti se la scheda proprietaria viene chiusa senza completare il selettore. Le notifiche globali avviano o arrestano coerentemente lo scheduler delle altre schede, interrompendo il trasferimento globale attivo in caso di stop. La sincronizzazione delle preferenze tollera eventi storage che arrivino prima dell'inizializzazione dello scheduler.


## 23 dicembre 2026 alle ore 03:48 CET · Reso resiliente il rilascio del lease LRU

Il percorso LRU ora rilascia sempre il lease anche se l'acquisizione o la transazione falliscono; il flag locale di operazione viene azzerato in ogni caso. Evita che un errore temporaneo di IndexedDB lasci la scheda bloccata e impedisca successive operazioni cache.


## 23 dicembre 2026 alle ore 03:47 CET · Rafforzata la sincronizzazione cartella tra schede

Aggiunto il fallback tramite eventi `storage` per propagare anche lo stato collegato/scollegato della cartella quando BroadcastChannel non è disponibile. La selezione in corso ha una scadenza di sicurezza di 60 secondi se la scheda viene chiusa durante il selettore. Il coordinamento attende anche eventuali operazioni LRU della stessa scheda prima di cancellare o trasferire; aggiunti controlli statici dedicati.


## 23 dicembre 2026 alle ore 03:46 CET · Coordinamento multi-scheda e correzione dei testi

La sezione del prototipo issue 1 usa il titolo «Spazio di archiviazione» e, con cartella locale pronta, il messaggio «I file locali sono pronti. I download automatici sono disattivati.». Aggiunto un lease IndexedDB con acquisizione, rinnovo, scadenza e rilascio per consentire un solo worker RD-13 tra schede. BroadcastChannel e storage events propagano stato della cartella, preferenze, avanzamento e cancellazione; la selezione della cartella viene segnalata prima dell'apertura del selettore. Il worker controlla il record già presente prima di trasferire una risorsa, evitando duplicati tra scheduler di schede diverse. La sezione File locali e i suoi file sorgente non sono stati modificati.


## 23 dicembre 2026 alle ore 03:37 CET · Reso atomico il gate locale prima del commit cache

Estesa `storage-core.js` con un controllo opzionale eseguito dentro la transazione IndexedDB, subito prima delle scritture asset/progress. Il runtime passa il gate `!localMode && !CinefexSources.status().connected && !needsPermission`; se la cartella viene selezionata prima della scrittura finale, la transazione viene abortita senza asset parziali o contatori aggiornati. Aggiunto test storage per il commit rifiutato. Nessuna modifica a `local-source.js` o ai suoi handler.


## 23 dicembre 2026 alle ore 03:37 CET · Completata la mappatura degli errori del trasferimento

Il runtime traduce ora quota, superamento limite/byte, streaming non disponibile, errori IndexedDB e annullamenti intenzionali nei rispettivi stati RD-13; gli abort volontari o dovuti alla selezione della cartella non generano falsi avvisi rossi. La UI disabilita i comandi finché manifest e database non sono pronti, nasconde i comandi globali a download completato e sincronizza in tempo reale il campo budget con lo slider. Il touch LRU viene saltato mentre è in corso la selezione della cartella.


## 23 dicembre 2026 alle ore 03:36 CET · Ripristinata la coda globale dopo la disattivazione del prefetch

Corretto un doppio metodo `clearPriority` nello scheduler: ora gli elementi promossi alla priorità vengono reinseriti nella coda globale quando questa è attiva o in pausa, evitando che la disattivazione di Prefetch li perda. Verificato direttamente in V8 il caso scheduler: 4 elementi prioritari tornano alla coda globale, che conserva tutti e 6 gli elementi e riprende dal globale. La suite Node completa resta da eseguire.


## 23 dicembre 2026 alle ore 03:35 CET · Separati gli effetti di Interrompi globale e Prefetch

Interrompi e la disattivazione del globale annullano soltanto un trasferimento appartenente alla coda globale; un trasferimento on-demand continua. Disattivando Prefetch, le priorità in attesa tornano nella coda globale quando questa è attiva/in pausa e l'asset prioritario in corso viene restituito al globale se opportuno. Dopo la rimozione della cartella locale, il prefetch riprende secondo la preferenza salvata; il globale resta in pausa e richiede Riprendi. L'etichetta del globale nel prototipo specifica ora l'ambito issue 1.


## 23 dicembre 2026 alle ore 03:34 CET · Corretto il passaggio dalla priorità on-demand al globale

Quando Prefetch viene disattivato, gli elementi ancora nella coda prioritaria vengono rimessi nella coda globale se questa è attiva o in pausa; l'asset prioritario in corso viene annullato e, se necessario, restituito al globale. In questo modo il toggle Prefetch non perde risorse appartenenti a una sessione globale. Aggiunto un test scheduler dedicato. Il runtime disabilita i controlli finché manifest e database non sono pronti; la pulizia cache ricrea lo scheduler per eliminare anche le code in memoria.


## 23 dicembre 2026 alle ore 03:33 CET · Isolato il caricamento del runtime cache e completato il coordinamento delle code

Il Reader issue 1 carica ora un solo loader leggero; i moduli RD-13 vengono richiesti soltanto con il parametro prototipo, evitando richieste aggiuntive nelle visite normali. Il runtime si inizializza anche se gli script terminano dopo DOMContentLoaded e mostra un errore RD-13 se manifest/database non sono disponibili. Il comando Prefetch OFF svuota soltanto la coda prioritaria, senza interferire con la coda globale; la cancellazione ricrea lo scheduler e rimuove anche le code in memoria. Nessuna modifica al resolver o agli handler File locali.


## 23 dicembre 2026 alle ore 03:30 CET · Rafforzati i gate runtime e l'osservazione della cartella locale

Il selettore della cartella porta RD-13 in modalità sospesa prima di eseguire gli handler locali; un MutationObserver osserva la conclusione o l'annullamento dell'azione senza sostituire API o handler esistenti. Gli abort intenzionali non vengono mostrati come errori. Il comando Interrompi non rimette in coda l'asset abortito. Il budget viene controllato prima del commit: il globale si sospende al tetto e il prefetch può liberare soltanto asset inattivi tramite LRU; lo storage viene aggiornato dopo le scritture e all'apertura del dialogo. La suite Node completa e la verifica browser restano da eseguire.


## 23 dicembre 2026 alle ore 03:27 CET · Collegato il primo runtime cache al Reader reale issue 1

Aggiunto `diagnostics/rd13/reader-cache.js`, caricato nell'HTML dell'issue 1 ma attivo soltanto con `rd13-prototype=1` e namespace prototipo. Il modulo inserisce la sezione Cache dopo il nodo File locali senza riscriverlo; usa il manifest dedicato, scheduler, IndexedDB RD-13, trasferimento singolo con limite, controllo MIME/byte/CRC32 e commit atomico. Sono collegati i toggle indipendenti, i comandi globali manuali, il budget, la barra storage, il conteggio e la cancellazione con conferma. La cartella locale resta prioritaria: il selettore sospende RD-13 prima di eseguire gli handler locali esistenti; un osservatore rileva la fine della scansione o l'annullamento senza sostituire le API della cartella. Lo stato collegato o in attesa permessi blocca i download RD-13, abortisce il trasferimento attivo e mantiene i dati cache. Lo stop globale non reinserisce in coda l'asset abortito. `assets/js/local-source.js`, `remote-media.js`, `reader-info.js`, il markup/handler File locali e il percorso video non sono stati modificati. Aggiunti test statici d'integrazione; non è stata eseguita una prova browser o un download reale.


## 23 dicembre 2026 alle ore 03:25 CET · Isolato il manifest immagini dell'issue 1

Creato `diagnostics/rd13/issue-1-manifest.json` derivando gli asset dalle righe del manifest candidato che includono l'issue 1. L'inventario contiene 154 URL immagine unici, 34.471.243 byte complessivi, massimo asset 2.048.773 byte; tutti i 90 URL immagine citati dai due ReadingView nativi sono inclusi. I quattro font OTF del manifest sono attribuiti agli issue 127–172, non all'issue 1: non vanno conteggiati nel pilota del primo fascicolo. Aggiornato il test manifest per leggere il file dedicato invece di cercare un array inline nella pagina d'ingresso, che ora è un redirect. Nessun download reale, runtime cache o modifica Reader è stato introdotto in questo passaggio.


## 23 dicembre 2026 alle ore 03:22 CET · Reso prototype.html l'ingresso del Reader reale issue 1

La pagina `diagnostics/rd13/prototype.html` apre ora direttamente il Reader originale dell'issue 1 con il flag isolato `rd13-prototype=1`. La precedente pagina di diagnostica trasferimenti è stata conservata come `diagnostics/rd13/transfer-test.html` per non perdere il test tecnico esistente. Nessun runtime cache è stato ancora attivato: il Reader continua a usare il percorso normale e il prossimo passaggio è collegare impostazioni, scheduler, IndexedDB e resolver nel solo contesto prototipo. Nessuna modifica a File locali, contenuti, immagini o video.


## 23 dicembre 2026 alle ore 03:18 CET · Avviato l'ingresso del Reader reale issue 1 per RD-13

Creato `diagnostics/rd13/reader-entry.html`, ingresso tecnico non linkato che apre tramite navigazione top-level il Reader reale `issues/1/index.html?rd13-prototype=1`, senza iframe né duplicazione del fascicolo. In `assets/js/local-source.js` il contesto Reader prototipo ora usa database e flag dedicati (`cinefex-rd13-reader-prototype-v1`, `cinefex-rd13-reader-prototype-enabled`); il percorso di produzione usa namespace distinti (`cinefex-rd13-production-v1`, `cinefex-rd13-production-enabled`) e la diagnostica standalone conserva il proprio. Aggiunti controlli statici per ingresso e isolamento. Il gate della cartella locale resta prima del lookup RD-13. Il runtime di download e le impostazioni reali non sono ancora collegati; suite Node completa e verifica browser non eseguite. Nessuna modifica a File locali, Reader core, video, mapping o contenuti.

## 23 dicembre 2026 alle ore 03:14 CET · Catalogati gli errori RD-13 e precisata la visibilità del box

Esaminati scheduler, primitive di storage/trasferimento, resolver locale, prototipo e test esistenti. La diagnostica del prototipo raccoglie già errori operativi in un elenco, ma non dispone ancora di codici centralizzati o di una tassonomia UI definitiva. ROADMAP e piano RD-13 ora distinguono gli errori già gestiti (rete/CORS/HTTP, risposta opaca, MIME, streaming, dimensione/byte/CRC, quota, IndexedDB/transazioni, annullamento e generation obsoleta) dalle condizioni della cartella locale, che restano esclusivamente nella sezione File locali. Precisata la regola richiesta: verde soltanto con cartella locale collegata e accessibile; rosso indipendente dalla cartella per errori RD-13; nessun box se cartella scollegata e nessun errore. Pausa, stop volontario, budget raggiunto e modalità locale non sono errori. Aggiornata anche l'anteprima: il box rosso resta visibile con errore RD-13 anche quando la cartella è scollegata; il verde compare soltanto con cartella collegata e accessibile. I tre controlli File locali restano invariati. La stessa regola è stata resa permanente in AGENTS.md.



## 23 dicembre 2026 alle ore 03:05 CET · Resa dinamica l'anteprima delle impostazioni RD-13

Corretta l'anteprima su feedback: i tre pulsanti File locali sono ora dinamici e simulano selezione/cambio, riconnessione permessi, controllo e ritorno ad Archive.org, inclusi stato, progress e disabilitazione durante le operazioni. Cartella collegata o permessi pendenti disabilitano visibilmente i toggle RD-13 e nascondono budget/comandi globali; il conteggio risorse resta visibile. Il box RD-13 è stato spostato subito sotto la barra usage/quota. Il download simulato aggiorna progressivamente il conteggio; «Cancella cache» azzera risorse e progressi, mentre un successivo «Avvia» ricomincia il conteggio da zero. Nessuna funzione reale di File locali, IndexedDB o cache viene invocata.

## 23 dicembre 2026 alle ore 02:58 CET · Aggiornata l'anteprima delle sole impostazioni RD-13

Aggiornata diagnostics/rd13/ux-preview.html su richiesta: l'anteprima è circoscritta alle impostazioni cache e non simula il collegamento della cartella. La sezione «File locali» è una rappresentazione statica separata, con descrizione e tre pulsanti esistenti non collegati a RD-13; subito dopo compare il box di stato RD-13 autonomo, verde nello stato regolare e con variante rossa attivabile per anteprima errore. Rimangono simulati toggle, budget, comandi e conteggi cache; nessun accesso a IndexedDB, filesystem o preferenze reali. Aggiornati i riferimenti in ROADMAP e piano RD-13. Nessuna integrazione nel Reader issue 1 o nella UI di produzione.

## 23 dicembre 2026 alle ore 02:54 CET · Separato il box RD-13 dalla sezione File locali

Recepita come vincolo permanente la richiesta di non modificare né integrare la sezione «File locali»: descrizione dinamica, stato, progress bar, markup, handler e pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org» devono restare invariati. Il prototipo aggiunge subito dopo un box RD-13 autonomo, verde nello stato regolare e rosso in caso di errore. La cartella locale influenza soltanto il gate interno RD-13, non l'interfaccia locale. Aggiornati AGENTS, ROADMAP e piano RD-13; nessun codice UI è stato ancora modificato.

## 23 dicembre 2026 alle ore 02:52 CET · Bloccato il lookup RD-13 con cartella locale configurata

Aggiunto nel resolver un gate immediatamente prima dell'unico accesso a rd13Blob(): se la cartella è collegata oppure i permessi attendono riconnessione, un miss locale restituisce null e il chiamante prosegue sul percorso Archive.org. Il controllo è limitato al ramo RD-13 e non modifica scelta, scansione, indice, handle, permessi o lettura dei file locali. Aggiunto un test statico d'integrazione che verifica che il gate preceda e renda irraggiungibile l'unico lookup RD-13 in entrambi gli stati. La suite non è stata ancora eseguita nel checkout.

## 23 dicembre 2026 alle ore 02:50 CET · Ridefinito il prototipo RD-13 come Reader end-to-end reale

La richiesta operativa chiarisce che il prototipo da validare prima del rollout non è la sola anteprima UX né la pagina tecnica del downloader: deve essere il Reader completo dell'issue 1, nascosto e circoscritto, con cache, cartella locale e impostazioni realmente funzionanti. Aggiornati ROADMAP e piano RD-13 per separare i test automatici, l'integrazione end-to-end senza duplicare fascicolo o moduli, l'isolamento di flag/preferenze/database, il rollback verificabile, il test completo issue 1 e la promozione della stessa implementazione sul sito principale. La cartella locale resta intatta e prioritaria; nessun cambiamento video. Nessuna integrazione applicativa o attivazione sul sito principale è ancora stata eseguita.

## 23 dicembre 2026 alle ore 02:46 CET · Corretta la posizione Cache in tutti i riferimenti del piano

Allineati anche i riferimenti dettagliati della guida RD-13: la Cache è subito sotto «File locali», dopo «Visualizzazione predefinita». Rimossi due riferimenti residui alla posizione precedente. Nessuna modifica al codice del Reader o al sistema File locali.

## 23 dicembre 2026 alle ore 02:45 CET · Spostata la sezione Cache sotto File locali e rilevato un gate RD-13 mancante

Aggiornata la decisione UX: nel dialogo «Informazioni su questo lettore» l'ordine è «Visualizzazione predefinita», «File locali», «Cache»; il prototipo interattivo simula ora una sezione File locali autonoma e colloca Cache subito sotto. Migliorati anche i controlli simulati di prefetch e normalizzazione del budget. Durante la verifica del resolver è emersa una lacuna concreta: dopo un miss locale, o mentre i permessi attendono riconnessione, local-source.js può consultare rd13Blob() invece di passare direttamente ad Archive.org. Il sistema di gestione della cartella locale non è stato modificato; il gate va aggiunto esclusivamente al ramo RD-13 e coperto da test prima dell'integrazione/attivazione. Aggiornati ROADMAP e piano RD-13. Nessun cambiamento al Reader di produzione, ai dati locali o al percorso video.

## 23 dicembre 2026 alle ore 02:39 CET · Realizzato il prototipo interattivo della UX RD-13

Trasformata `diagnostics/rd13/ux-preview.html` da mockup statico a prototipo interattivo: toggle indipendenti, budget sincronizzato, simulazione Avvia/Pausa/Riprendi/Interrompi, modalità cartella locale e conferma di cancellazione con il testo approvato. La barra «Risorse già scaricate» resta visibile in tutti gli stati e non ha testo secondario; la barra storage usa `navigator.storage.estimate()` quando disponibile. La simulazione non accede a directory, IndexedDB o preferenze reali. Aggiunto un collegamento dal prototipo tecnico; aggiornati ROADMAP e piano RD-13; corretto il mockup locale rimuovendo il microcopy non desiderato. Nessuna modifica al Reader di produzione o al percorso video.


## 23 dicembre 2026 alle ore 02:33 CET · Mantenuto il riepilogo delle risorse scaricate e chiarita la conferma di cancellazione

Con cartella locale collegata, la barra «Risorse già scaricate» resta visibile come conteggio statico delle risorse RD-13 complete e verificate conservate; non rappresenta un trasferimento attivo e non avanza mentre RD-13 è inattivo. Il pulsante «Cancella cache» resta sempre visibile, senza descrizione in tutti gli stati. La conferma avverte che saranno eliminate tutte le risorse già scaricate, se presenti, e i relativi dati RD-13, mentre cartella locale e file non verranno modificati. La cache completa resta conservata quando si collega la cartella; i trasferimenti incompleti vengono abortiti prima del commit. Aggiornati ROADMAP e piano RD-13; aggiunto il riferimento visivo v3. Nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 02:26 CET · Registrati i riferimenti visivi RD-13 e la UX con cartella locale

Aggiunti due mockup statici SVG in `docs/images/`: modalità RD-13 attiva e modalità cartella locale collegata. La barra storage resta sempre visibile e misura solo lo storage dell'origine browser; la directory locale non viene sommata. Con cartella configurata o permessi da riconnettere, i due toggle restano visibili ma disabilitati, mentre budget, progresso e comandi globali sono nascosti; «Cancella cache» resta limitato a RD-13. Documentati fallback diretto Archive.org, lettura mista locale/remota, offline, permessi scaduti, cambio/rimozione cartella, cancellazione cache, trasferimenti in corso, riapertura e più schede. Chiarita anche la semantica del comando principale: «Avvia» durante lo stato non avviato/interrotto, disabilitato durante l'esecuzione; «Riprendi» prende il posto di «Avvia» nello stato in pausa, con «Interrompi» separato. Nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 02:15 CET · Semplificata la UX RD-13 e allineati i comandi globali

La proposta Cache è stata ridisegnata sul dialogo reale «Informazioni su questo lettore», riutilizzando CSS e token del Reader. Definiti due interruttori indipendenti per prefetch on-demand e download globale, copy breve, barra storage sempre visibile, budget mostrato solo con globale attivo e anteprima statica dedicata. Il comando globale si chiama «Avvia» ed è disabilitato dopo l'avvio; «Pausa» e «Riprendi» si alternano in base allo stato e non sono mai presenti insieme. La UI di produzione resta subordinata ai test automatici e al pilota previsti da RD-13.


## 23 dicembre 2026 alle ore 01:57 CET · Chiarita l'inattività completa di RD-13 con cartella locale

Rifinite le formulazioni operative in ROADMAP e piano: priorità on-demand, LRU e progresso RD-13 si applicano soltanto quando non esiste una cartella locale configurata. La presenza della cartella disattiva entrambe le code e ogni accesso alla cache; il fallback per risorse mancanti resta direttamente Archive.org. Nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 01:56 CET · Definita la precedenza assoluta della cartella locale e la posizione UX RD-13

Formalizzata in AGENTS e sincronizzata in ROADMAP e nel piano RD-13 la precedenza assoluta della cartella locale. Se configurata, anche quando richiede riconnessione dei permessi, RD-13 non legge/scrive asset, non avvia download on-demand o globali e non esegue eviction; i file mancanti passano direttamente ad Archive.org. La selezione/riconnessione sospende il globale e abortisce trasferimenti in corso senza commit; la rimozione non riprende il globale automaticamente. «Cancella cache» resta limitato al database RD-13 e preserva handle, indice e contenuti locali. La UI sarà prima mostrata come anteprima nel prototipo e poi integrata nel dialogo «Informazioni su questo lettore», dopo i disclaimer e prima di «Visualizzazione predefinita». Nessuna modifica applicativa eseguita in questo passaggio.

## 23 dicembre 2026 alle ore 01:52 CET · Serializzato anche il percorso immagini locale

Le immagini risolte tramite `CinefexSources.image()` ora condividono una coda singola: ogni Blob locale viene assegnato e rilasciato dopo load/error prima della successiva risoluzione. La sostituzione di un'immagine annulla l'attesa precedente, evitando che un elemento obsoleto blocchi la coda. Il test d'integrazione controlla la catena `const job=imageQueue.then(...)` e la revoca dell'URL temporaneo. La consegna `remote-media.js` resta progressiva per i Blob RD-13; i fallback Archive.org continuano a caricarsi in parallelo.

## 23 dicembre 2026 alle ore 01:51 CET · Allineata l'asserzione di rilascio URL ai nuovi flussi media

Il test d'integrazione ora verifica la revoca diretta dell'URL temporaneo nel `finally`, coerente con il percorso che crea l'URL soltanto quando il Blob locale è disponibile. La modifica correggeva un'asserzione obsoleta, non il comportamento runtime.

## 23 dicembre 2026 alle ore 01:49 CET · Rifinita la consegna progressiva senza rallentare i fallback remoti

I risultati locali sono risolti uno alla volta e il Blob temporaneo viene rilasciato dopo il load; quando manca una copia locale, il caricamento Archive.org parte subito e può proseguire in parallelo con gli altri fallback. Corretto il fake IndexedDB dei test storage affinché le letture restituiscano copie strutturali, come IndexedDB reale: i test di rollback non devono mutare accidentalmente gli oggetti persistiti prima del commit. Nessuna modifica al percorso video.

## 23 dicembre 2026 alle ore 01:39 CET · Individuato un ulteriore gate RAM nel resolver media

L'ispezione del percorso `local-source.js`/`remote-media.js` ha rilevato che il resolver attuale può ricevere fino a 100 URL e aggregare i Blob con `Promise.all` prima di inviarli al frame. Il flag RD-13 resta spento per default: prima di abilitarlo nel Reader occorre rendere progressiva o strettamente limitata questa consegna, senza accumulare Blob. Registrato il gate in ROADMAP e nel piano tecnico; nessuna modifica al Reader è stata effettuata in questa fase.

## 23 dicembre 2026 alle ore 01:38 CET · Allineati i test dello scheduler alla concorrenza singola

Adeguati i casi di pausa e interruzione per completare ogni trasferimento simulato prima di richiederne un altro: il core ora rifiuta esplicitamente una seconda risorsa mentre la prima è attiva. Nessuna modifica al comportamento Reader/video.

## 23 dicembre 2026 alle ore 01:37 CET · Resi espliciti i limiti RAM del downloader RD-13

La RAM è un vincolo architetturale per entrambi i dispositivi Android: scheduler con una sola risorsa attiva, trasferimento a flusso con soglia di 10 MiB per asset, arresto del flusso oltre soglia, nessuna cache Blob/bitmap RD-13 in RAM e fallback Archive.org per risorse non ammissibili. Il Reader conserva priorità e non dipende dal downloader. Aggiornati AGENTS, prototipo, test e piano tecnico; la verifica completa di storage/atomicità, quota, eviction, epoch e fallback resta aperta.

## 23 dicembre 2026 alle ore 01:34 CET · Corretto lo scheduler del prototipo RD-13 e verificata la copertura immagini dell'issue 1

Il manifest del prototipo include tutte le 154 immagini dell'issue 1 e quattro font; il confronto con `issues/1/reading.js` conferma che i 90 URL immagine dichiarati nei due ReadingView nativi (articolo 1 e articolo 2) sono tutti presenti. Estratta la logica di coda in `diagnostics/rd13/core.js`: stato globale persistente, ripristino in pausa dopo riapertura, interruzione limitata alla coda globale, priorità on-demand autonoma e ripartenza globale soltanto su comando esplicito. Aggiunti test Node built-in per manifest, stati, priorità, deduplicazione e fairness. Aggiornati prototipo e documenti RD-13. Restano da completare i test storage/atomicità, quota, epoch e fallback e il pilota manuale sui dispositivi. Nessuna modifica al Reader o al percorso video.

## 23 dicembre 2026 alle ore 01:24 CET · Ridefinito RD-13 come download globale a controllo manuale

Su richiesta dell'utente, il piano RD-13 distingue ora il prefetch globale manuale dai download on-demand automatici dei contenuti visitati. Il globale non parte da solo: richiede Avvia e offre Pausa, Riprendi e Interrompi; dopo chiusura/crash torna in pausa e riparte soltanto su comando. Pausa/interruzione globale non bloccano la priorità on-demand, che condivide scheduler, deduplicazione e storage. L'aumento del budget non avvia il globale; la riduzione sospende il globale e adegua la cache via LRU senza espellere contenuti attivi. Definite anche le fasi distinte per test prototipo, pilota, implementazione della sezione Cache (barra storage unica, budget, stato/progresso, comandi e cancellazione), rollout manuale Pixel e cache on-demand sul Lenovo. Aggiornati ROADMAP e piano tecnico; nessuna modifica applicativa o test browser eseguito.

## 23 dicembre 2026 alle ore 01:18 CET · Chiarita la gerarchia visiva del limite download

Rivista la proposta della sezione Cache dopo aver rilevato l'ambiguità del controllo: il valore selezionato (es. «6 GB») va mostrato sopra lo slider e allineato a destra; sotto compaiono soltanto gli estremi «1 GB» e «8 GB», rispettivamente a sinistra e a destra. Vietato affiancare il valore corrente allo slider o ripetere l'intervallo vicino al valore corrente. Eventuale campo numerico resta sincronizzato e chiaramente associato alla selezione. Aggiornati ROADMAP e piano RD-13; nessuna modifica applicativa o verifica browser.

## 23 dicembre 2026 alle ore 01:16 CET · Definita la sezione Cache e il perimetro di «Cancella cache»

Consolidata la proposta d'interfaccia RD-13: sezione «Cache» con una sola barra `usage/quota` dell'origine, limite download globale 1–8 GB (default 6 GB) e pulsante «Cancella cache». Il comando elimina tutta la cache sotto il controllo di Cinefex (asset, progressi, checkpoint, metadati e futuri namespace applicativi), non la cache HTTP interna del browser né dati di altri siti; conferma esplicita e preservazione di preferenze, budget, flag, traduzioni e cartella locale. La pulizia deve essere mirata e coordinata tramite generation/epoch per impedire commit tardivi. Aggiornati ROADMAP e piano RD-13; nessun codice applicativo modificato o test browser eseguito.

## 23 dicembre 2026 alle ore 01:12 CET · Unificata la visualizzazione dell'archiviazione e ridefinito il budget del prefetch RD-13

Accolta la nuova impostazione: una sola barra «Archiviazione utilizzata dal sito» basata su `navigator.storage.estimate()` (`usage/quota`) con scala dinamica sulla quota restituita dal browser, senza tetto fisso di 10 GB né rilevamento user-agent; un solo slider/input per il limite del download globale RD-13 da 1 a 8 GB, default 6 GB, autosalvato. `usage` include già i dati RD-13 e gli altri dati di storage dell'origine: non sommare il conteggio Blob e non mostrare una seconda barra; la cache HTTP interna del browser non è necessariamente inclusa. Il conteggio esatto dei Blob resta interno per budget/LRU. Il prefetch globale si ferma al budget senza eviction ciclica; la LRU libera spazio soltanto per contenuti richiesti dall'utente o dopo aumento del budget. Aggiornati ROADMAP e piano RD-13; nessuna modifica applicativa o test browser eseguito.

## 23 dicembre 2026 alle ore 01:04 CET · Definita la visualizzazione della stima di archiviazione Chrome nelle impostazioni RD-13

Consolidata la proposta UX per l'archiviazione: mostrare in primo piano la cache Cinefex, conteggiata dalla somma dei `Blob.size` RD-13 rispetto al budget, e separatamente «Spazio utilizzato dal sito in Chrome (stima)», basato su `navigator.storage.estimate()` (`usage`/`quota`) e riferito all'intera origine, non al solo database RD-13, alla RAM o allo spazio totale del dispositivo. Aggiornare la stima all'apertura delle impostazioni e dopo operazioni cache concluse, senza polling continuo; se API/valori mancano, mostrare «Non disponibile» senza degradare Reader o cache. La stima resta informativa e non governa LRU, budget o fallback. Aggiornati ROADMAP e piano tecnico; nessuna modifica applicativa né test manuale eseguito.

## 23 dicembre 2026 alle ore 00:41 CET · Definita la cache a capacità limitata con priorità LRU per i contenuti visitati

La revisione di fattibilità ha confermato che IndexedDB consente di gestire una cache applicativa a budget con espulsione selettiva; Storage API e quota browser restano controlli distinti e best-effort. La visita di un articolo o fascicolo deve prevalere sul prefetch globale: le risorse richieste vengono promosse e, quando il budget non basta, si espellono prima gli asset RD-13 meno recenti non appartenenti al contenuto attivo. Il nuovo download resta soggetto a verifica, commit atomico e quota reale; se non è possibile fare spazio, il Reader usa Archive.org senza blocchi. Formalizzati inoltre budget UI 1–8 GB (default 6 GB), autosalvataggio, contatori distinti, cancellazione limitata al database RD-13 e protezione dai commit tardivi tramite epoch. Aggiornati ROADMAP e piano tecnico; nessuna modifica applicativa o test manuale eseguiti.

## 23 dicembre 2026 alle ore 00:33 CET · Invalidata la cache del resolver per il pilota

Aggiornata la query cache key di `local-source.js` a `rd13-1` nei tre punti di ingresso del pilota: `index.html`, `session.html` e `issues/1/index.html`. La sessione Reader usa il resolver aggiornato nel contenitore; il frame dell'issue continua a delegare le risoluzioni al contenitore. Gli altri 171 indici non sono stati toccati: l'invalidazione estesa andrà eseguita soltanto quando il rollout verrà esteso oltre l'issue 1 o quando sarà necessario supportare l'apertura diretta di altri fascicoli con la nuova cache.


## 23 dicembre 2026 alle ore 00:32 CET · Collegato il lookup RD-13 al resolver con flag spento

Integrato in `assets/js/local-source.js` il lookup del database `cinefex-rd13-prototype-v1` per sole immagini e font, dietro `localStorage` key `cinefex-rd13-enabled` (disattivato per default). Sono accettati soltanto record completi con Blob/dimensione coerenti e, per le immagini, size/CRC32 conformi ai metadati attesi; ogni miss o errore mantiene il fallback Archive.org. La risoluzione da cartella locale conserva la precedenza esistente. La pagina pilota consente di attivare il flag solo dopo 158/158 risorse complete e di disattivarlo senza cancellare la cache. Nessuna modifica a `reader.js`, mapping, dati dei fascicoli o percorso video. Sintassi di `local-source.js` e script pilota verificata; controlli statici su flag default-off, esclusione video, record completi e fallback superati. Nessun test browser né download eseguito.

## 23 dicembre 2026 alle ore 00:30 CET · Creato il prototipo isolato RD-13

Aggiunta `diagnostics/rd13/prototype.html`, pagina autonoma non collegata al Reader, con pilota manuale di 154 immagini issue 1 e quattro font (158 URL, 34.617.643 byte dichiarati). Include scheduler unico, priorità issue con fairness, concorrenza 1, IndexedDB dedicato, verifica HTTP/MIME/byte/CRC32, commit atomico, ripresa dai record completi, retry/backoff, pausa/ripresa/arresto e stop sicuro per quota. Nessun download automatico, integrazione produzione, Service Worker o modifica video. Controllo statico: sintassi OK, 154/154 record immagine coerenti con `issues/1/data.js`, 158 URL unici, font presenti e video esclusi. Il pilota browser resta da eseguire su Lenovo e Pixel; nessun asset è stato scaricato da questa pagina.

## 23 dicembre 2026 alle ore 00:27 CET · Budget RD-13 differenziato per dispositivo

L'utente ha comunicato lo spazio fisico libero: Pixel 10a 32 GB (96/128 GB usati), Lenovo TB-8705F 8,41 GB (23,59/32 GB usati). A fronte di 7.593.418.957 byte lordi di immagini/font, il margine nominale è circa 24,41 GB sul Pixel ma soltanto 0,82 GB sul Lenovo, prima di overhead e variazioni. RD-13 resta sul prototipo isolato e sul pilota issue 1 + quattro font; il Lenovo non deve ricevere il catalogo globale completo e, dopo il pilota, potrà usare solo cache selettiva/prioritaria entro un budget conservativo. Il Pixel è il candidato al rollout globale progressivo, subordinato a pilota, quota Storage API e fallback; `persist()` negato significa best-effort, non blocco del Reader. Aggiornati ROADMAP e piano tecnico. Nessun download massivo avviato.

## 23 dicembre 2026 alle ore 00:25 CET · Semplificato il piano d'implementazione RD-13

Su richiesta dell'utente, ridotti gate e verifiche al minimo necessario per sicurezza e rollback. Le evidenze già disponibili (12/12 CORS nell'ultima esecuzione sui tre ambienti, IndexedDB sopravvissuto alla riapertura su Lenovo e Pixel, quota stimata e manifest staticamente riconciliato) sono considerate sufficienti per iniziare un prototipo isolato: non ripetere test CORS/storage, inventari, misure manuali di RAM/spazio fisico o audit metadata non bloccanti. RL-30 ora prescrive controlli statici/programmatici durante lo sviluppo e una sola verifica manuale consolidata su Lenovo e Pixel prima del rollout. RD-13 parte con IndexedDB già verificato, trasferimento singolo, concorrenza 1, flag spento, resolver legacy sempre disponibile e senza Service Worker/OPFS/worker aggiuntivi nel primo prototipo. Il pilota resta limitato a issue 1 e quattro font; rollout progressivo solo dopo test automatici, prova consolidata e rollback. Video e codice Reader non coinvolti.

## 23 dicembre 2026 alle ore 00:22 CET · Audit statico storage e punti d'integrazione RD-13

Analizzati `local-source.js`, `remote-media.js` e `font-source.js` senza modificarli. L'IndexedDB di `local-source.js` conserva l'handle della cartella locale, mentre gli asset risolti sono mantenuti in LRU RAM da 48 MiB; il resolver pagina può ricevere fino a 100 URL ed elaborarli con `Promise.all`. Questo percorso non è una cache remota persistente e non va riutilizzato per il bulk. Documentato inoltre che le API web standard forniscono stime di quota/uso, non spazio fisico libero; `deviceMemory`, ove disponibile, è una stima grossolana della RAM installata, non della RAM libera. Per il gate storage serve quindi un rilevamento una tantum dalle impostazioni Android. Nessuna modifica applicativa, nessun download o test manuale ripetuto.

## 23 dicembre 2026 alle ore 00:21 CET · Confermata persistenza IndexedDB sul Pixel 10a

L'utente ha confermato che, dopo chiusura completa e riapertura della PWA/Chrome, il campione IndexedDB RD-13 da 19.041 byte (`c94f3693`) è stato ritrovato. Chiuso il controllo specifico di sopravvivenza dopo riapertura sul Pixel 10a; restano best-effort la persistenza browser (il precedente `persist()` negato), lo spazio fisico e la quota effettivamente scrivibile. Non ripetere la diagnostica CORS né i download campione; nessun bulk autorizzato.

## 23 dicembre 2026 alle ore 00:20 CET · Riconciliazione statica del manifest e margine storage

Verificati staticamente i sei shard e lo shard ReadingView extra, con confronto dei quattro font canonici: 55.651 immagini e 4 font, 55.655 URL, 7.593.418.957 byte; nessun conflitto per URL e metadati dei font coerenti. La distribuzione per fascicolo è 138–857 riferimenti (mediana 232), per 24,55–91,98 MB dichiarati (mediana 43,00 MB). Lenovo e Pixel riportano entrambi 10.737.418.240 byte disponibili stimati: il margine aritmetico sul catalogo lordo è 3.143.999.283 byte (2,93 GiB; 29,28%), ma non dimostra spazio fisico o capacità realmente scrivibile e non include overhead/variazioni della quota. Verificato anche che `Cinefex-1-p56-img01.png` è mappata a 230.548 byte e CRC32 `2237030995` (`85566253` hex), quindi il valore diagnostico è coerente. Nessun asset scaricato; gate storage e compatibilità restano aperti; Reader e video invariati.

## 23 dicembre 2026 alle ore 00:17 CET · Nuova diagnostica Pixel 10a: 12/12 campioni CORS riusciti

La seconda esecuzione, effettuata senza cancellare i dati di prova, ha restituito 12/12 Fetch CORS riusciti: 8 immagini e 4 font, byte e CRC32 conformi, immagini decodificate e font caricati. Anche `Cinefex-1-p56-img01.png`, fallita nella prima esecuzione, ha restituito 230.548 byte e CRC32 `85566253` conformi. Il fallimento non si è riprodotto, ma la causa resta indeterminata e il campione non dimostra stabilità sull'intero catalogo. IndexedDB scrittura/lettura OK; non è stata verificata la sopravvivenza dopo riapertura. Quota e uso restano stime; la precedente negazione di `navigator.storage.persist()` non è stata modificata perché la richiesta non è stata ripetuta. Aggiornati ROADMAP e piano RD-13: il campione CORS Pixel è positivo, mentre gate storage, stabilità e compatibilità restano aperti. Nessuna modifica al Reader o al sistema video e nessun download massivo.


## 23 dicembre 2026 alle ore 00:13 CET · Chiarito il campo CRC32 del campione Pixel 10a

Il confronto statico del manifest candidato e di `diagnostics/rd13/diagnostic.js` ha chiarito che `85566253` nel report è il CRC32 atteso stampato in esadecimale, non un valore di byte: corrisponde a `2237030995` decimale nel manifest. La risorsa `Cinefex-1-p56-img01.png` ha dimensione attesa 230.548 byte e CRC32 atteso `85566253`; il fetch fallito non ha restituito byte leggibili né un CRC effettivo. Corrette le descrizioni in ROADMAP e nel piano tecnico, evitando di classificare il CRC come anomalia. Resta aperto soltanto il fallimento CORS del campione, non attribuibile con i dati disponibili. Nessun test ripetuto e nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 00:12 CET · Diagnostica RD-13 sul Pixel 10a: un campione CORS fallito

L'utente ha condiviso il report Pixel 10a (Android 10, Chrome 159): 11/12 Fetch CORS riusciti; sette immagini e quattro font con byte/CRC32 conformi e decodifica/caricamento OK. `Cinefex-1-p56-img01.png` ha fallito `fetch` dopo 106.731 ms, redirect su `ia800407.us.archive.org`; il valore `85566253` nel report è il CRC32 atteso in esadecimale (decimale `2237030995`), non un conteggio di byte; il manifest dichiara 230.548 byte. IndexedDB scrittura/lettura OK su 19.041 byte (`c94f3693`), Cache API opaque di prova accettata e cancellata; quota stimata 10.738.029.987 byte, disponibili 10.737.418.240, uso 611.747. La precedente richiesta `persist()` era stata negata; non è documentata la sopravvivenza IndexedDB dopo riapertura e non sono noti RAM/spazio fisico. Aggiornati ROADMAP e piano RD-13: gate ancora chiuso. Prossimo passo circoscritto: confronto statico size/CRC del campione con il manifest, senza ripetere la diagnostica completa. Nessun cambiamento a Reader, Service Worker di produzione o video.


## 23 dicembre 2026 alle ore 00:04 CET · Richiesta di persistenza negata sul Pixel 10a

L'utente ha riferito che sul Google Pixel 10a la richiesta `navigator.storage.persist()` è stata negata. Registrato come risultato parziale della Fase 2: lo storage resta utilizzabile in modalità best-effort, ma può essere espulso dal browser; la negazione non dimostra che IndexedDB non funzioni e non blocca di per sé il Reader. Restano da acquisire quota/uso, test IndexedDB e Cache API, sopravvivenza del campione dopo riapertura e dati hardware/browser. Nessun prototipo bulk autorizzato e nessuna modifica applicativa, Reader, Service Worker di produzione o sistema video.



## 23 dicembre 2026 alle ore 00:00 CET · Diagnostica storage RD-13 superata sul Lenovo TB-8705F

L'utente ha eseguito una sola volta la diagnostica isolata sul Lenovo TB-8705F (Android 10, Chrome 159, PWA già installata). Tutti i 12 campioni (8 immagini e 4 font) hanno superato Fetch CORS, HTTP 200, byte/CRC32; immagini decodificate e font caricati. `navigator.storage.estimate()` ha riportato quota 10.740.943.298 byte e disponibili stimati 10.737.418.240 byte; uso dopo i test 3.525.058 byte. IndexedDB scrittura/lettura OK e campione 19.041 byte (`c94f3693`) ritrovato dopo chiusura completa e riapertura del browser. Cache API ha accettato una risposta opaque di prova, poi eliminata. `navigator.storage.persist()` non è stato richiesto sul Lenovo: esito sconosciuto. La disponibilità stimata supera nominalmente il fabbisogno lordo catalogo immagini/font (7.593.418.957 byte) di circa 2,93 GiB, ma non basta ad autorizzare il bulk: quota variabile, overhead e spazio fisico libero non verificati. Nessuna modifica applicativa, Reader, Service Worker di produzione o sistema video.


## 22 dicembre 2026 alle ore 23:42 CET · Chiusura Fase 1 RD-13 e avvio Fase 2 senza dipendenza dal deploy diagnostico

Rivalutato il run Pages 51188545041: build, controlli e upload dell'artefatto sono riusciti; il solo deploy ha ricevuto zero artefatti dalla lettura dei metadati (`Found 0 artifact(s)`). L'audit metadata Archive.org (43 item, 160 ZIP, 2.025 file diretti) non è stato eseguito e non attesta presenza o checksum remoti. Per evitare ulteriori tentativi Pages, è stato riclassificato come controllo supplementare non bloccante. La Fase 1 inventario/manifest è chiusa sulla base del confronto globale size/CRC e del manifest candidato generato dai mapping del repository; la Fase 2 parte con quota/storage IndexedDB, persistenza dopo riapertura, benchmark su Lenovo TB-8705F e Pixel 10a e valutazione prestazionale. Nessuna modifica applicativa, Reader, Service Worker di produzione o sistema video.

## 22 dicembre 2026 alle ore 23:37 CET · Gestita la duplicazione dell'artefatto Pages nei tentativi ripetuti

Il secondo tentativo di rieseguire il solo job `deploy` ha fallito perché il medesimo workflow run conteneva due artefatti chiamati `github-pages`: il primo upload del tentativo iniziale era rimasto associato al run e il retry ne ha creato un secondo. `actions/deploy-pages@v4` rifiuta esplicitamente la selezione ambigua. Evitare ulteriori retry del job nello stesso run. Per ottenere un run pulito, incrementata la cache key della diagnostica metadati a v=3 e aggiunti messaggi distinti per script caricato o non raggiungibile; il nuovo push avvierà un nuovo workflow run con un solo artefatto. Ripristinato inoltre il paragrafo introduttivo permanente completo di CHANGELOG secondo AGENTS.md. Nessuna modifica a Reader, Service Worker di produzione o sistema video.


## 22 dicembre 2026 alle ore 23:31 CET · Corretto errore di sintassi nella diagnostica metadati RD-13

Dopo la segnalazione che il pulsante «Avvia verifica metadati» non produceva alcun effetto, è stato individuato un errore di sintassi JavaScript nella regex di normalizzazione dei percorsi (`normalize`): impediva il parsing dell'intero script, quindi il listener del pulsante non veniva mai registrato. Corretta la regex per rimuovere gli slash iniziali, invalidata la cache dello script (v=2) e aggiunto un messaggio visibile per gli errori JavaScript della pagina. Nessuna richiesta Archive.org o download media è stato eseguito da questa diagnostica durante la correzione; Reader e sistema video invariati.


## 22 dicembre 2026 alle ore 23:26 CET · Verificata la raggiungibilità dell'API metadata per la chiusura della Fase 1 RD-13

Completati i controlli statici sul manifesto di audit: 43 identificativi Archive.org, 160 contenitori ZIP e 2.025 file diretti, senza riferimenti a identificativi mancanti o duplicati nei due elenchi. Tentata l'esecuzione dell'API metadata dagli strumenti disponibili: il browser web non apre gli endpoint `archive.org/metadata`, il runtime container non risolve `archive.org` e il connettore GitHub rifiuta URL esterni al dominio GitHub. Nessun risultato sui metadati è stato quindi acquisito e nessun esito sui file viene presunto. La diagnostica browser isolata resta l'unico passaggio necessario: eseguirla una volta e acquisire il report JSON. Nessun media è stato scaricato; Reader e sistema video invariati.

 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 22 dicembre 2026 alle ore 23:14 CET · Aggiunto Pixel 10a alla matrice Android RD-13 e predisposto audit metadati Archive.org

L'utente ha indicato il Google Pixel 10a come dispositivo Android recente da affiancare al Lenovo TB-8705F già disponibile e con PWA installata. Il Lenovo resta il riferimento reale per la fascia datata; il Pixel 10a è il riferimento recente. Non sono state ancora rilevate le versioni Android/Chrome, RAM, spazio o quota e non è stato eseguito alcun benchmark su questi dispositivi. Verificata inoltre la copertura delle copertine: 172/172 URL della home sono presenti nel manifest candidato. Il manifest include 55.651 immagini e 4 font unici (55.655 URL, 7.593.418.957 byte); nessun conflitto di metadati per URL esatto. Censiti 43 identificativi Archive.org, 160 ZIP e 2.025 file diretti. Preparata una diagnostica isolata che legge soltanto i metadati ufficiali: resta da eseguire una volta nel browser, perché l'endpoint Archive.org non è accessibile dagli strumenti di ispezione disponibili in questa sessione. Nessun asset è stato scaricato e nessuna modifica al Reader o al sistema video.


## 22 dicembre 2026 alle ore 23:14 CET · Completati confronto globale size/CRC e manifest candidato RD-13

Completato il confronto globale dei metadati immagini per tutti i 172 fascicoli, usando blocchi da 20 issue: 106 gruppi size/CRC ripetuti, 402 URL coinvolti e 296 occorrenze oltre la prima; 23 gruppi attraversano i confini dei blocchi (173 URL, 150 occorrenze oltre la prima). Le coppie size/CRC non dimostrano identità byte-per-byte. Generato il manifest candidato `data/rd13/manifest-candidate.json`, con sei shard immagini, tre immagini ReadingView aggiuntive e quattro font OTF unici: 55.651 immagini, 4 font, 55.655 URL e 7.593.418.957 byte. Video e poster `local-media` esclusi. Il candidato conserva URL, issue associati, dimensioni e CRC32; nessun asset Archive.org è stato scaricato e nessun confronto dei byte effettivi è stato eseguito. Restano da verificare i metadati ufficiali degli ZIP contenitori, storage browser e sostenibilità prestazionale. Nessuna modifica al Reader o al sistema video.


## 22 dicembre 2026 alle ore 22:49 CET · Definito il Lenovo TB-8705F come dispositivo Android di riferimento RD-13

L'utente ha indicato che il tablet Lenovo TB-8705F è già in suo possesso e ha la PWA Cinefex Reader installata. I prossimi benchmark Android devono usare questo dispositivo come piattaforma reale primaria; il caricamento del Reader/PWA può essere verificato direttamente sul tablet, senza richiedere una nuova installazione. Prima delle misure vanno rilevati Android, Chrome, RAM e spazio disponibili, quota storage e API supportate: tali valori non sono dedotti dal modello. La matrice RL-30 dovrà comunque includere anche un dispositivo Android recente. Aggiornati ROADMAP e piano RD-13; nessun test sul dispositivo è stato eseguito in questa operazione e nessun codice applicativo è stato modificato.


## 22 dicembre 2026 alle ore 22:44 CET · Completata la distribuzione dimensionale immagini RD-13

Analizzati in sola lettura tutti i 172 `issues/<n>/data.js` in nove blocchi consecutivi. I 55.648 URL immagine remoti `localAssets` totalizzano 7.592.962.590 byte; la distribuzione completa è stata calcolata per dieci fasce dimensionali. Le tre immagini ReadingView aggiuntive degli issue 5, 75 e 86 (309.967 byte complessivi) sono state classificate separatamente, portando il totale immagini a 55.651 URL e 7.593.272.557 byte. Nei confronti size/CRC interni ai blocchi sono stati rilevati almeno 110 gruppi ripetuti, con 382 URL coinvolti e 272 occorrenze oltre la prima; il confronto tra blocchi resta da completare e nessuna coppia size/CRC è stata trattata come prova di identità. Nessun asset è stato scaricato, nessun byte è stato confrontato e nessun codice applicativo è stato modificato. ROADMAP e piano RD-13 aggiornati; restano il confronto incrociato size/CRC, il controllo dei metadati IA e la generazione del manifest candidato.

## 22 dicembre 2026 alle ore 22:31 CET · Completato l'inventario URL immagini e font RD-13

Analizzati in sola lettura i 172 `issues/<n>/data.js`: 55.648 URL immagine remoti distinti nei `localAssets`, per 7.592.962.590 byte dichiarati. Non sono stati rilevati URL esatti ripetuti nei mapping; i confronti tra fascicoli hanno incluso le fasce che condividono archivi ZIP. Riconciliati 9.382 riferimenti immagine ReadingView: 9.379 mappati e tre URL aggiuntivi negli issue 5, 75 e 86, con size/CRC in `reading.js` ma senza file locali nel tree Git. Aggiungendoli, le immagini remote sono 55.651 URL per 7.593.272.557 byte. Separati 751 poster `local-media` (9.919.926 byte), 751 video (7.043.301.775 byte, esclusi) e 184 riferimenti font in quattro URL OTF (146.400 byte unici). Il fabbisogno RD-13 immagini+font è 7.593.418.957 byte (circa 7,0719 GiB), prima di deduplicazione per contenuto. Il file più grande è 9.295.847 byte (issue 159); distribuzione completa e gruppi size/CRC ripetuti restano aperti. Nessun asset è stato scaricato; nessuna modifica al Reader o al sistema video. Aggiornati ROADMAP e piano RD-13.

## 22 dicembre 2026 alle ore 22:20 CET · Definita la scansione locale read-only per l'inventario RD-13

Dopo il superamento preliminare del campione CORS, la prossima analisi dell'inventario viene circoscritta a una singola scansione locale dei 172 `data.js`, con script temporaneo non committato e senza richieste agli asset Archive.org. La deduplicazione certa in questa fase è per URL esatto; coppie size/CRC coincidenti sono soltanto candidati e non provano identità dei byte. La scansione deve produrre conteggi, byte dichiarati, distribuzione, massimo file, anomalie di metadati e riconciliazione dei riferimenti ReadingView, comprese le eccezioni issue 5, 75 e 86. Nessun download massivo o modifica al Reader/video autorizzati. Aggiornati ROADMAP e piano RD-13 per riflettere il gate CORS preliminare e il metodo d'inventario circoscritto.

## 22 dicembre 2026 alle ore 22:18 CET · Superati i primi test CORS e persistenza RD-13

Eseguita dall'utente la diagnostica isolata su Chrome 159 desktop: 12/12 Fetch CORS leggibili (8 immagini e 4 font), HTTP 200, byte e CRC32 conformi; tutte le immagini si decodificano e i quattro font vengono caricati. I redirect verso `view_archive.php` non impediscono la lettura dei byte. La richiesta esplicita `navigator.storage.persist()` è stata concessa. I 12 trasferimenti sequenziali hanno richiesto complessivamente 110,359 secondi per circa 1,7 MB: misura singola, non rappresentativa né estrapolabile al catalogo, ma sufficiente a rendere prioritaria l'analisi delle prestazioni. Il risultato supera il gate CORS preliminare sui campioni e non autorizza il bulk: restano da verificare quote, persistenza effettiva dopo riapertura, altri browser/dispositivi e compatibilità Android. Aggiornati ROADMAP e piano RD-13; nessun asset del catalogo scaricato e nessun codice del Reader o video modificato.

## 22 dicembre 2026 alle ore 22:10 CET · Resa compatibile la diagnostica RD-13 con browser meno recenti

Aggiornata la pagina diagnostica isolata: `diagnostic.js` usa sintassi ES5 e rileva esplicitamente Fetch/Promise, senza optional chaining, nullish coalescing, async/await, object spread o altre sintassi recenti che impedivano il parsing su Chrome datati. Aggiunta la registrazione degli header HTTP disponibili e l'indicazione di verificare `Access-Control-Allow-Origin` in DevTools quando il browser non lo espone a JavaScript. La richiesta `navigator.storage.persist()` è stata separata dal test ordinario e richiede ora un'azione esplicita con spiegazione e conferma. Aggiornata la guida RD-13: eliminato il criterio di completamento che richiedeva la riproduzione video dalla cache, sostituendolo con la sola verifica che il percorso video legacy non sia stato modificato. Nessun test browser è stato eseguito e nessun codice del Reader, Service Worker di produzione o percorso video è stato modificato.

## 22 dicembre 2026 alle ore 22:06 CET · Esteso il gate RD-13 ai dispositivi Android datati

L'utente ha chiarito che Cinefex Reader dovrà essere utilizzabile anche come PWA installata da Chrome su telefoni e tablet Android fino a circa dieci anni di età, con RAM e hardware limitati. Aggiunta RL-30 in AGENTS come requisito permanente: test su dispositivi reali, progressive enhancement, priorità assoluta alla lettura, concorrenza adattiva, buffering/memoria limitati, pausa/ripresa e fallback legacy quando API o downloader non sono compatibili. Estesa RD-13 e il piano tecnico con matrice Android/Chrome, prove PWA, misure di reattività, memoria, storage, batteria e stabilità. Nessuna soglia minima di RAM o versione Android è stata inventata; va determinata tramite test. La diagnostica CORS appena aggiunta non è ancora stata eseguita sui browser o dispositivi target. Il deploy del commit precedente è riuscito. Nessuna modifica al Reader o al sistema video.

## 22 dicembre 2026 alle ore 22:04 CET · Creata diagnostica isolata CORS e storage RD-13

Aggiunta `diagnostics/rd13/index.html` con logica in `diagnostics/rd13/diagnostic.js`, non collegata al Reader e senza avvio automatico. Il test manuale usa 8 immagini reali dell'issue 1 e i quattro font OTF unici dell'issue 172 (12 URL), in sequenza. Registra fetch CORS, redirect/URL finale, MIME, byte, CRC32, caricamento visuale indipendente, FontFace, stima quota, richiesta persist, scrittura/lettura IndexedDB e prova Cache API opaque temporanea. Il campione IndexedDB resta cancellabile dall'interfaccia; la cache opaque viene eliminata al termine. Non sono stati eseguiti test browser né download di massa; il gate CORS/storage resta aperto. Nessuna modifica al Reader, al percorso video o ai Service Worker di produzione.

## 22 dicembre 2026 alle ore 22:01 CET · Inventario font separato dai video RD-13

Analizzati i 172 file `issues/<n>/data.js` e classificati i 935 riferimenti non immagine: 751 video per 7.043.301.775 byte (esclusi da RD-13) e 184 riferimenti font OTF, presenti nei mapping degli issue 127–172. I font sono quattro URL distinti, ripetuti nei 46 fascicoli: GillSans.otf (31.480 byte), GillSans-Italic.otf (31.392), Benguiat-Book.otf (39.436) e Benguiat-BookItalic.otf (44.092), per 146.400 byte unici complessivi. Nei mapping degli issue 1–126 non risultano riferimenti font. Aggiornati inventario, checklist e stima RD-13; la deduplicazione delle immagini e il test CORS/storage restano aperti. Nessun asset scaricato e nessun codice applicativo modificato.

## 22 dicembre 2026 alle ore 21:58 CET · Coordinamento del download globale e del prefetch per fascicolo

L'utente ha richiesto che il download preventivo globale di immagini e font coesista con il prefetch immediato dei fascicoli visitati. Aggiornata la progettazione RD-13: le due code sono priorità distinte di un solo scheduler, con registro URL e storage condivisi; i download già in corso vengono riutilizzati, quelli verificati saltati e la priorità del fascicolo non azzera né interrompe la coda globale. La scheda precisa il budget immagini remote + font, esclude integralmente i video e mantiene il fabbisogno font non quantificato finché non sarà separato dai video. Nessun codice applicativo modificato e nessun asset scaricato. Prossimo lavoro: inventario font sui 172 fascicoli, deduplicazione e test CORS/storage reali.

## 22 dicembre 2026 alle ore 21:50 CET · Esclusione dei video dal download globale RD-13

L'utente ha deciso che il download preventivo globale al primo avvio deve includere esclusivamente immagini e font. I video sono esclusi integralmente dalla nuova coda, dal manifest, dal budget storage e dall'intercettazione del nuovo Service Worker. Il percorso video esistente, incluso download, resolver, player, seek e fallback Archive.org, deve restare totalmente invariato; nessuna modifica a `reader.js` per RD-13. Il censimento delle 935 risorse non immagine non consente ancora di isolare il fabbisogno dei font, perché il totale aggrega video e font: la fase inventario dovrà separarli prima di stimare la cache. Aggiornati il piano RD-13 e la scheda ROADMAP. Nessun codice applicativo modificato.

## 22 dicembre 2026 alle ore 21:44 CET · Ricerca di fattibilità del download globale RD-13

Approfondita la richiesta di scaricare automaticamente tutti i media al primo avvio, indipendentemente dalle pagine visitate. La ricerca conferma che una coda gestita dalla pagina può procedere mentre la scheda resta aperta e riprendere da IndexedDB alle visite successive; le richieste in corso possono interrompersi alla chiusura e la persistenza browser resta best-effort salvo concessione di `persist()`. Background Fetch non è Baseline; Periodic Background Sync non è disponibile in una normale scheda Chrome.

Individuato un possibile blocco determinante: gli URL media del Reader usano `archive.org/download/...zip/...`. La visualizzazione cross-origin via elemento HTML non garantisce accesso ai byte con `fetch`. Se le risposte sono opaque, Cache API può conservarle ma Chrome applica padding di quota indicato da Workbox in circa 7 MB per risposta; l'ordine di grandezza potenziale sarebbe circa 1,05 GiB per le 154 immagini issue 1 e circa 385,5 GiB per 56.399 riferimenti, prima della deduplicazione. La documentazione indipendente sugli endpoint IA segnala assenza CORS sui download binari; serve comunque un test browser live sui redirect e URL esatti. Nessun endpoint alternativo è approvato.

Aggiornati `docs/IMAGE-DELIVERY-PLAN.md` e scheda RD-13 in ROADMAP con gate CORS/storage bloccante, inventario, architettura condizionata, integrazione con i resolver esistenti, piano per immagini/video, test cross-browser, rollout automatico e rollback del Service Worker già installato. Nessuna modifica applicativa, nessun download di media, nessuna registrazione Service Worker o attivazione di provider esterni.

## 22 dicembre 2026 alle ore 21:28 CET · Riprogettazione RD-13 come cache locale browser

L'utente ha richiesto di verificare una cache progressiva nel browser, mantenendo Internet Archive come fonte e fallback, e di archiviare il precedente piano di hosting esterno. Conservata integralmente la precedente `docs/IMAGE-DELIVERY-PLAN.md` in `docs/archive/IMAGE-DELIVERY-PLAN-hosting-externo-2026-12-22.md`; il percorso originario contiene ora il piano RD-13 riformulato da zero. Aggiornata la scheda e il riepilogo RD-13 in ROADMAP.

La verifica tecnica indica che Service Worker + Cache API possono memorizzare immagini cross-origin; per risposte opaque `Cache.put()` è ammesso, ma status/header/byte non sono leggibili e la validazione deve basarsi sul caricamento/decodifica lato client. Cache API e IndexedDB usano quote browser variabili, soggette a espulsione; la persistenza può essere negata. Una coda controllata dalla pagina può scaricare a bassa priorità mentre il sito resta aperto e riprendere alle visite successive, ma non garantisce lavoro dopo la chiusura. Background Fetch non è una base interoperabile. I video restano esclusi finché Range/206 non sono verificati.

Il volume lordo noto è circa 14,65 GB (immagini, video e font), quindi il download integrale non parte automaticamente alla prima visita: richiede opt-in, verifica quota, limiti e possibilità di pausa. Nessun codice applicativo modificato, nessun Service Worker registrato, nessun asset scaricato o cache attivata.

## 22 dicembre 2026 alle ore 21:22 CET · Riconciliazione integrale dei ReadingView RD-13

Recuperati e parsati tutti i 172 `reading.js`: 9.382 riferimenti immagine, di cui 9.379 URL presenti come chiavi esatte in `ISSUE.localAssets`; tre eccezioni non mappate negli issue 5, 75 e 86, non corrispondenti neppure per percorso locale, dimensione e CRC32. Tutti i 714 record `source` dichiarano `sourceBytes` e `sourceCrc` (presenza dei metadati, non verifica dei byte HTML). La scansione dei 28.895 HTML pagina resta aperta: il connettore non espone un recupero bulk e il code search non restituisce risultati indicizzati. Nessuna modifica applicativa, download di immagini o trasferimento eseguiti.

## 22 dicembre 2026 alle ore 21:16 CET · Riconvalida dei mapping immagini RD-13

Riletti e parsati tutti i 172 `data.js`: 57.334 risorse e 14.652.918.691 byte lordi, in coerenza con l'inventario precedente. Confermato nell'albero Git che i 28.895 HTML pagina e i 714 HTML ReadingView sono presenti ma che le sole tre immagini del repository sono icone dell'app. I campioni ReadingView degli issue 41, 60, 100 e 126 risultano mappati in `localAssets`; per l'issue 5 una variante `images_400` è fuori dal mapping, ma conserva metadati locali nel `reading.js` e non è ospitata nel repository. I campioni HTML 1, 127 e 172 usano URL esterni in `data-media-src`. Ripetizioni `(size, CRC32)` confermate in più gruppi, specialmente 127–172, senza calcolo SHA-256 sui byte. Nessuna deduplicazione, modifica applicativa o trasferimento eseguiti. La riconciliazione completa di tutti i `reading.js`/HTML e la verifica SHA-256 restano aperte; il connettore disponibile non espone i byte binari necessari per questi ultimi controlli.

## 22 dicembre 2026 alle ore 21:10 CET · Primo vaglio dei provider gratuiti RD-13

Esaminati Cloudflare R2, DBByte e jsDelivr. R2 include 10 GB-mese e quote operative gratuite, ma oltre tali quote applica tariffe usage-based e non soddisfa da solo il vincolo assoluto di nessun addebito. DBByte Free dichiara 5 GB storage, 100 GB di banda e 10.000 richieste per finestra di 30 giorni; il limite storage è inferiore ai 7,60 GB lordi delle sole immagini. jsDelivr è gratuito ma vieta l'uso come hosting generico di immagini e l'hosting di video o grandi quantità di media. I benchmark CDN pubblici consultati non includono Archive.org in condizioni comparabili e non provano un miglioramento del Reader. Nessun provider approvato; nessun upload eseguito. RD-13 prosegue con deduplicazione e riconciliazione prima di riaprire la selezione. Fonti: https://developers.cloudflare.com/r2/pricing/ ; https://dbbyte.com/pricing ; https://dbbyte.com/docs ; https://www.jsdelivr.com/terms/acceptable-use-policy ; https://www.jsdelivr.com/network ; https://www.cdnchart.com/en/regions/eu.


## 22 dicembre 2026 alle ore 21:09 CET · Vincolo di hosting esclusivamente gratuito

L'utente ha chiarito che il percorso immagini/video di RD-13 non può comportare alcun costo, neppure minimo: sono esclusi piani a pagamento, API a pagamento, overage, prove gratuite con rischio di addebito e servizi che possano generare spese automatiche. Le quote gratuite devono essere verificate sulle fonti ufficiali e risultare adeguate al fabbisogno realistico. Prima di scegliere un provider occorre vagliare benchmark pubblici attendibili rispetto ad Archive.org; poi è obbligatorio un pilota piccolo, comparativo e ripetibile. Vietati trasferimenti massivi prima di un miglioramento significativo dimostrato e dell'approvazione dell'utente. Archive.org resta fallback. La regola permanente è RL-29; RD-13 è stata allineata a questi gate.

- **22 dicembre 2026 alle ore 20:59 CET:** Estesa l'analisi di RD-13 a tutti i 172 `data.js`: 57.334 voci `ISSUE.localAssets`, di cui 56.399 immagini per 7.602.882.516 byte lordi (7,08 GiB) e 935 video/font per 7.050.036.175 byte. Delle immagini, 751 sono poster `local-media` (9.919.926 byte); 55.648 riferimenti non `local-media` pesano 7.592.962.590 byte. Nei gruppi di otto issue emergono almeno 248 ripetizioni di coppie size/CRC32, non ancora confermate con SHA-256 e senza deduplicazione tra gruppi. La scansione del tree trova tre immagini fuori dalle cartelle issue e nessuna sotto `issues/<n>/assets/`. Campioni `reading.js`/`localAssets` (issue 1, 2, 11, 40, 127, 140, 172) e `BROWSE_SOURCES`/`localAssets` (1, 2, 127, 172) non mostrano immagini aggiuntive rispetto al mapping. Il volume lordo supera di 7,6 volte il limite Pages di 1 GB: il pilota hosted nello stesso sito resta sospeso in attesa di riconciliazione e deduplicazione globale SHA-256 e confronto di hosting separato. Nessun asset è stato scaricato e nessun codice applicativo è stato modificato.
- **22 dicembre 2026 alle ore 20:51 CET:** Completata la scansione dei 172 `issues/<n>/data.js` per censire `ISSUE.localAssets`. Gli issue 1–40 mappano 6.789 immagini JPEG/PNG per 1.251.108.446 byte dichiarati (1,165 GiB), prima della deduplicazione globale: il subtotale supera il limite di 1 GB del sito GitHub Pages. Dal fascicolo 127 i mapping includono anche video e font, esclusi dal conteggio immagini. Campionati i `reading.js` degli issue 1, 2, 11, 40, 127, 140 e 172: i relativi URL immagine si sovrappongono al patrimonio mappato e non vanno sommati senza riconciliazione. Nessuna immagine è stata scaricata o modificata e nessun codice applicativo è stato toccato. Il gate di hosting integrale nello stesso sito Pages è sospeso in attesa di deduplicazione globale e confronto di architetture alternative; nessun pilota hosted avviato.
- **22 dicembre 2026 alle ore 20:44 CET:** Rifatta RD-13 attorno all'hosting same-origin degli originali JPEG/PNG e a un'ottimizzazione progressiva e reversibile. L'analisi del repository corregge l'assunzione sui 958 elementi: BROWSE_SOURCES è il mapping browse/catalogo (239.524.040 byte dichiarati), non l'intero inventario delle immagini Reader. Sul fascicolo 1 risultano 154 immagini mappate in ISSUE.localAssets (34.471.243 byte), 90 URL immagine ReadingView e 72 record pagina; i file immagine non sono ancora presenti in issues/1/assets/. L'albero Git attuale totalizza 255.559.162 byte, di cui 125.727.620 byte in 1.837 JS: dato aggregato da distinguere dai payload effettivamente caricati. RD-13 passa in ADESSO con priorità MASSIMA; RD-03 è RIMANDATO fino alla sua chiusura. Il piano prevede inventario completo e gate Pages prima dell'importazione, pilota issue 1 con byte/CRC32, resolver hosted opt-in e fallback Archive.org, estensione per gruppi e successiva riduzione del prefetch da tre pagine alla sola successiva. Nessun codice applicativo o asset è stato modificato.

## 22 dicembre 2026 alle ore 20:40 CET · Ripristinato lo stato precedente a RD-13

Annullati in un unico ripristino tutti i cambiamenti introdotti da `9895a56d4648d641ca212553bf24cf272abfc908` in poi, riportando l'albero del repository allo snapshot del suo genitore `eadd33ef8b5ba3075709596aa1079d5ff43d8edd`. Il ripristino è stato pubblicato come nuovo commit, senza riscrivere la cronologia né usare force push. Il precedente piano RD-13 e le successive modifiche sono ritirati per riprogettare l'attività sulla strategia di hosting locale delle immagini originali e ottimizzazione progressiva indicata dall'utente. Questa voce è l'unica differenza rispetto allo snapshot precedente al commit indicato.


## 22 dicembre 2026 alle ore 18:29 CET · Uniformata la grafia del titolo Star Trek: Il film

Precisata RL-10: nelle traduzioni dei titoli delle opere è vietato il trattino lungo `–`; se occorre un trattino, usare il trattino breve `-`. Uniformata la resa italiana del titolo *Star Trek: The Motion Picture* in `Star Trek: Il film` nei metadati della home, nelle sidebar dei fascicoli 1 e 2, nel dizionario di localizzazione e nel credito tradotto a pagina 33 del fascicolo 1. Le keyword che riportano soltanto `Star Trek` restano invariate; non risultano campi `related` o `keywords` valorizzati nei dati delle sidebar dei fascicoli 1 e 2.

## 22 dicembre 2026 alle ore 18:23 CET · Precisata la localizzazione dei titoli delle opere

Aggiornata RL-10: per titoli di film, serie, libri e altre opere si usa la versione italiana ufficiale quando esiste; ogni applicazione va segnalata all'utente indicando titolo originale e resa italiana, senza richiedere conferma preventiva. Restano invariati i nomi di persone, aziende, studi e marchi. I nomi dei franchise si valutano caso per caso; `Star Wars` resta un'eccezione esplicita e non va tradotto. La regola evita sia la conservazione automatica dei titoli inglesi sia la traduzione indiscriminata dei nomi di franchise.

## 22 dicembre 2026 alle ore 18:18 CET · Uniformati nomi archive.org, date e tooltip del tema

Uniformato il nome visualizzato del servizio a `Archive.org` (A maiuscola), mantenendo invariati gli URL canonici minuscoli. Corretto il titolo hover del selettore tema: in italiano mostra «Modalità chiara»/«Modalità scura» e aggiorna anche l'etichetta accessibile nella lingua corrente, senza tornare all'inglese dopo un cambio tema. Deep audit delle date visibili: rilevato che il renderer home restituiva mesi italiani minuscoli e che le date generate dinamicamente in altre sezioni non passavano tutte dai selettori specifici del Reader. Aggiunta normalizzazione dei mesi nei testi UI italiani (incluse stringhe composte come «Cinefex 4, aprile 1981»), preservando il maiuscolo integrale quando già usato; corretto anche `displayDate` della home per produrre direttamente «Aprile 1981». Cache busting: `i18n.js?v=21` nelle pagine index/session/search/titles, `theme.js?v=code2` nelle pagine che lo caricano e `library.js?v=homefix4` in home. Verificati parsing JavaScript e casi rappresentativi di date e nome del servizio; nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 18:14 CET · Localizzati i titoli delle storie nei fascicoli 1 e 2

Corretti i metadati italiani visibili in home e nella sidebar Contents dei fascicoli 1 e 2: «The Empire Strikes Back» ora appare come «L'Impero colpisce ancora»; «Star Trek: The Motion Picture» e il titolo abbreviato «Star Trek» sono resi «Star Trek – Il film»; «Alien» e «Greg Jein» restano invariati. Aggiunti i campi `stories_it` al catalogo home e `title_it` ai record `ISSUE.stories`, applicati solo quando la lingua italiana è selezionata; i titoli originali restano disponibili in inglese. Caricato `issue-localization.js` dopo `data.js` e `i18n.js` dopo la costruzione dell'interfaccia nelle sole pagine dei fascicoli 1 e 2, così da applicare i titoli italiani alla sidebar e tradurre le etichette («Stories», «Related», «Companies») senza alterare i nomi propri delle voci correlate. La stessa sequenza di caricamento è ora prescritta in RL-10 per i fascicoli futuri. `Star Wars` resta invariato. Aggiornata RL-10 in AGENTS per rendere obbligatoria questa verifica di metadati e sidebar prima della chiusura e della verifica del fascicolo nel manifest. Il manifest non è stato modificato: gli stati dei fascicoli 1 e 2 restano quelli esistenti. Verificati parsing JavaScript e JSON, selezione delle forme italiane solo in modalità IT, titoli risultanti dal localizzatore, traduzione delle etichette «02/03 STORIES», «Related» e «Companies», conservazione di `Star Wars` e cache delle pagine coinvolte. Nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 18:10 CET · Corrette le localizzazioni della sezione File locali

Corretto il pannello «Informazioni su questo lettore»: la sezione «File locali» ora viene resa con una frase italiana completa e con il collegamento al file ZIP mantenuto nella posizione corretta. La sostituzione diretta evita che le traduzioni frammentarie di «downloaded» e «issue» producano testo misto. Uniformati i riferimenti al servizio al nome esatto `archive.org` in tutte le stringhe italiane, comprese le varianti «Internet Archive», «Internet Archivio» e «Archivio.org»; resta tradotto «Archivio» quando indica la categoria editoriale. Un audit della localizzazione ha inoltre rilevato cache obsolete in `search.html` e `titles.html`: la cache di `i18n.js` è stata uniformata alla versione `v19` in index, session, search e titles; gli asset Info di search e titles sono stati riallineati a `view4`/`view2`. Verificati parsing JavaScript, output delle traduzioni interessate e assenza di varianti errate del nome del servizio nel dizionario. Non eseguita una verifica visiva nel browser. Nessun aggiornamento ROADMAP o AGENTS necessario.

## 22 dicembre 2026 alle ore 18:03 CET · Confermata la visualizzazione dei disclaimer nel Reader

L’utente ha confermato che ora funziona tutto: l’avvertenza breve sulle traduzioni IA è visibile in fondo al pannello «Comandi di lettura» e la sezione completa «AI-assisted translations» è presente nel pannello «Informazioni su questo lettore», insieme a «Independent version». La doppia collocazione è intenzionale. Nessun aggiornamento ROADMAP o AGENTS necessario: non cambia lo stato delle attività né le regole permanenti.

## 22 dicembre 2026 alle ore 18:01 CET · Ripristinato il disclaimer IA nel pannello Info

Ripristinata la sezione «AI-assisted translations» in «Informazioni su questo lettore», come richiesto. Il disclaimer breve resta anche nel paragrafo esistente in fondo a «Comandi di lettura»; le due collocazioni sono intenzionali. Aggiornata la cache di `reader-info.js` nelle pagine principale e sessione.

## 22 dicembre 2026 alle ore 18:00 CET · Consolidato il disclaimer nel pannello Comandi di lettura

Resa persistente l’avvertenza breve sulle traduzioni assistite dall’IA nel paragrafo informativo in fondo al pannello del Reader, insieme all’attribuzione e al link Archive.org, senza aggiungere righe o sezioni. Rimossa la sezione duplicata «AI-assisted translations» dal pannello Informazioni su questo lettore; resta l’informativa sulla versione indipendente. Aggiornate le cache di `i18n.js` nella sessione e di `reader-info.js` nelle pagine interessate.

## 22 dicembre 2026 alle ore 17:57 CET · Corretta la maiuscola del mese nella sidebar

La data del fascicolo nella sidebar conserva ora l’iniziale maiuscola del mese in italiano (per esempio «Marzo 1980»), mentre l’intestazione superiore mantiene il mese interamente maiuscolo. La correzione è limitata alla formattazione della data localizzata.

## 22 dicembre 2026 alle ore 17:53 CET · Reso più conciso il disclaimer delle traduzioni

Riformulata l’avvertenza già presente nel paragrafo informativo del pannello «Comandi di lettura»: «Le traduzioni italiane sono assistite dall’IA e possono contenere errori o omissioni». Il testo resta nello stesso paragrafo dell’attribuzione e prima del link ad Archive.org; non sono stati aggiunti righe, elementi o sezioni al pannello. Aggiornata la cache dello script i18n caricato dal Reader iframe. L’utente ha confermato il corretto funzionamento della verifica umana del Reader.

## 22 dicembre 2026 alle ore 17:52 CET · Aggiunto il disclaimer breve delle traduzioni

Nel testo informativo del pannello «Comandi di lettura», aggiunta in italiano una breve avvertenza sulle traduzioni assistite dall’IA, mantenendo il testo nella stessa riga/paragrafo dell’attribuzione e prima del collegamento ad Archive.org. Nessuna nuova riga o sezione. L’utente ha confermato che la verifica umana del Reader funziona.

## 22 dicembre 2026 alle ore 17:50 CET · Localizzati i mesi nel lettore

Aggiunta la conversione dei mesi inglesi in italiano per la data del fascicolo nell’intestazione superiore e nella scheda della barra laterale. La localizzazione opera sui due elementi specifici del Reader, anche quando il contenuto viene aggiornato dinamicamente nell’iframe, senza intervenire sui testi editoriali o sui dati originali del catalogo. Verificata staticamente la presenza dei selettori e la sintassi JavaScript; nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 17:20 CET · Completata la revisione delle finestre e delle sezioni nascoste

Estesa la localizzazione delle stringhe dinamiche nei pannelli di esportazione PDF singola e cumulativa, nei controlli delle cartelle locali e negli stati di avanzamento. Resi espliciti i testi italiani di tutte le sezioni della guida del lettore, comprese le istruzioni desktop e touch, il pannello per nascondere i comandi e i riferimenti ad Archive.org. Il traduttore della pagina contenitore osserva ora anche il documento dell’iframe del lettore, che ospita i dialoghi e i controlli attivi. Le esclusioni editoriali comprendono anche anteprime degli articoli e schede dei filmati, per non alterarne titoli o descrizioni. Rimosso un frammento di sostituzione troppo generico che avrebbe potuto intervenire sulla parola inglese “of” in testi non d’interfaccia. Aggiornata la cache del dizionario. Controllati staticamente sintassi JavaScript, struttura JSON, presenza delle sezioni tradotte, collegamento iframe e selettori di esclusione; nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 17:19 CET · Corretta la localizzazione dei pannelli del lettore

Il controllo dell’interfaccia attiva ha individuato la causa delle traduzioni parziali: il lettore visualizza il fascicolo in un iframe same-origin, mentre la localizzazione della pagina contenitore non raggiungeva in modo affidabile i pannelli interni e le stringhe inserite dinamicamente. Aggiunto il monitoraggio del documento del lettore e dei suoi aggiornamenti. La finestra «Comandi di lettura» viene ora ricostruita in italiano, mantenendo le varianti desktop/mobile e includendo navigazione, indice, ingrandimento, gallerie, segnalibri e istruzioni per nascondere i comandi; tradotti anche il testo di attribuzione e il collegamento ad Archive.org. Estese le traduzioni dei messaggi e delle istruzioni delle finestre PDF singole e cumulative e dello stato dei file locali. Rafforzate le esclusioni per testo editoriale, anteprime degli articoli e metadati dei filmati. Aggiornata la cache del dizionario nelle pagine principali. Verifiche statiche del codice e del catalogo; nessun controllo visivo browser eseguito.

## 22 dicembre 2026 alle ore 17:07 CET · Estesa la traduzione italiana dell’interfaccia

Esteso il dizionario runtime e il catalogo italiano con le etichette mancanti e le stringhe dinamiche della navigazione, della modalità lettura, dei comandi, delle gallerie, dei segnalibri, dei filmati, delle finestre informative, degli strumenti PDF e delle istruzioni di aiuto, comprese le sezioni visualizzate solo in determinate condizioni. Tradotti anche i messaggi dinamici di avanzamento, gli errori e le opzioni per l’esportazione singola e in blocco. Esclusi dalla traduzione automatica anche titoli editoriali, nomi di film, intestazioni degli articoli e snippet dei risultati, oltre ai testi degli articoli e alle didascalie. Corretto il caso «Mark as read» che veniva tradotto in modo frammentario («Mark come letto»). Il traduttore ora esclude esplicitamente il testo editoriale del pannello Reading View e le figure, così da limitare la localizzazione all’interfaccia. Aggiornati i riferimenti cache della libreria, della ricerca, dell’indice titoli e del lettore condiviso. La verifica effettuata è statica sul codice e sulle stringhe; non è stata eseguita una verifica visiva nel browser.

## 22 dicembre 2026 alle ore 17:01 CET · Aggiunta informativa sul progetto e sulle traduzioni

Aggiornato il pannello Informazioni, visibile dalla libreria e dal lettore, con due avvisi in inglese e italiano: il sito è una versione indipendente del Cinefex Reader e non è il sito ufficiale della rivista; le traduzioni italiane sono state realizzate con l'aiuto dell'intelligenza artificiale, possono contenere errori o parti mancanti e non sono ufficiali. Aggiunto il supporto alla lingua scelta anche nella finestra informativa della sessione di lettura. Aggiornate le versioni dei file richiamati dalla libreria e dalla pagina di sessione per mostrare subito le modifiche.


## 22 dicembre 2026 alle ore 16:53 CET · Completata la prima stesura dell'articolo 2 del fascicolo 3

Aggiunti i record italiani per le pagine 47, 48, 51, 52, 55 e 56 di *Making Beaches Out of Grains of Sand* (Jordan Fox), completando la copertura testuale delle pagine editoriali dichiarate nei riferimenti dell'articolo; la pagina 42 è solo un'apertura illustrata senza testo. Le didascalie sono state inserite nei rispettivi array `captions`, mantenendo le ripetizioni associate alle singole immagini. Il manifest è stato sincronizzato e l'issue 3 resta `in_progress`, `verified:false`. La traduzione dell'articolo 2 è pronta per la revisione editoriale, non ancora revisionata né verificata nel browser. Fonti HTML e immagini originali non sono state modificate.

## 22 dicembre 2026 alle ore 16:51 CET · Revisione editoriale del primo articolo del fascicolo 3

Completata la revisione editoriale dei 22 record associati alle pagine dell'articolo *Tauntauns, Walkers & Probots*, confrontandone testi e didascalie con il ReadingView nativo locale. Corretti due refusi nei record delle pagine 13 e 21 (forma grammaticale «un’ottantina» e termine tecnico «contromaschera»). Confermati mapping delle pagine, titoli/firma, contenuti editoriali e collocazione delle didascalie; nessuna modifica alle fonti HTML o alle immagini. La revisione editoriale dell'articolo 1 non equivale alla verifica browser finale dell'intero fascicolo: issue 3 resta `in_progress` e `verified:false`.

## 22 dicembre 2026 alle ore 16:49 CET · Proseguita la traduzione del fascicolo 3

Aggiunta la traduzione della pagina sorgente 44 del secondo articolo (*Making Beaches Out of Grains of Sand*), con le tre didascalie associate alle immagini e copertura sincronizzata nel manifest. La revisione editoriale del primo articolo è stata avviata con un controllo a campione dei record iniziali: non sono emerse omissioni evidenti nelle pagine esaminate, ma la revisione dell'intero articolo non è ancora attestata. Il terzo articolo resta da tradurre; il fascicolo rimane `in_progress` e `verified:false`. Fonti native e immagini sono rimaste inalterate.

## 22 dicembre 2026 alle ore 16:47 CET · Avviata la traduzione del secondo articolo del fascicolo 3

Creata la traduzione integrale della pagina sorgente 43 di *Making Beaches Out of Grains of Sand* (Jordan Fox), inclusi titolo, firma e testo editoriale; la pagina è registrata nel manifest. Il primo articolo del fascicolo risulta già coperto dai record italiani esistenti, mentre il secondo e il terzo richiedono ancora traduzione e confronto completo con i rispettivi ReadingView nativi. Il fascicolo resta `in_progress` e `verified:false`; non sono state modificate fonti HTML o immagini. Proseguire con le pagine del secondo articolo, mantenendo le didascalie nei rispettivi array `captions`.

## 22 dicembre 2026 alle ore 16:40 CET · Esteso e distinto l'ambito delle traduzioni

Aggiornate RD-05 e RD-07 su richiesta dell'utente. RD-05 ora copre i fascicoli 4–10, da tradurre usando i ReadingView HTML nativi dichiarati nei rispettivi `reading.js`, con verifica di integrità delle fonti. RD-07 ora copre 11–172 e distingue esplicitamente le fonti per intervallo: testi già ricostruiti per 11–40 secondo RL-09; ReadingView nativi ordinari per 41–126; ReadingView `interactive` per 127–172, subordinati a verifica individuale di idoneità.

Non presumere che 127–172 abbiano tutti lo stesso formato: l'ispezione dei metadati dell'issue 127 mostra `interactive`, mentre l'issue 172 dichiara il formato speciale `mank`. La roadmap richiede quindi verifica per ogni fascicolo e sospensione dei casi non verificabili, senza ricorrere a OCR o fonti non autorizzate. RD-12 mantiene invariato il proprio perimetro di fonti MCP, limitato a ReadingView nativi verificati e testi 11–40. AGENTS non modificato: le regole permanenti RL-07–RL-10 già disciplinano fonti native, formati e completezza; l'estensione riguarda l'ambito e la sequenza delle attività, da registrare in ROADMAP.

## 22 dicembre 2026 alle ore 16:35 CET · Allineata la gerarchia delle sezioni della roadmap

Riorganizzate anche le schede operative, non soltanto il riepilogo: RD-05, RD-07 e RD-12 sono ora raccolte in PROSSIMO nell'ordine previsto; RD-13 e RD-11 restano in PIÙ AVANTI, con RD-11 ultima per priorità minima. La scheda RD-12 conserva il gate già superato e non risulta avviata.

## 22 dicembre 2026 alle ore 16:34 CET · Superato il gate delle fonti per RD-12 e riallineata la roadmap

L'utente ha confermato la verifica umana dei testi degli issue 11–40 nel Reader: sono disponibili e leggibili. Insieme all'audit ReadingView 1–172 (505/505 record conformi) e alla conferma umana dell'apertura delle fonti native senza link corrotti, questo completa il gate delle fonti previsto da RL-08 per RD-12. La roadmap non deve più presentare RD-12 come bloccata dalla disponibilità dei ReadingView o dei testi 11–40; l'attività resta DA FARE e viene collocata dopo le priorità di traduzione, senza dichiarare avviato lo sviluppo MCP.

Riallineata la sequenza di ROADMAP: RD-05 e RD-07 precedono RD-12; RD-11 è distinta come funzione conversazionale integrata nel sito, mentre RD-12 resta il connettore MCP remoto per client AI esterni. Corrette inoltre la dipendenza superata da RD-04, il riferimento RL-06 errato in RD-07 e il riferimento storico a RD-09 in RD-03. I profili stilistici e il glossario di RD-03 sono chiariti come appunti temporanei. Nessuna modifica ad AGENTS: RL-08 definisce il gate e non contiene stato di avanzamento; la verifica utente ne attesta ora il superamento.

## 22 dicembre 2026 alle ore 16:30 CET · Chiusura RD-04 e rimozione dell'importatore temporaneo

L'utente ha completato la verifica umana nell'app Reader: non sono stati rilevati link corrotti nei ReadingView. Insieme all'importazione 82–172 conclusa senza errori e all'audit d'integrità 1–172 (505/505 record conformi, nessun file mancante o inatteso), questo completa RD-04. Rimosso dal repository l'importatore temporaneo `import_readingviews_once.py`; eliminate da AGENTS le istruzioni ormai obsolete relative alla sua presenza. RD-04 è stata rimossa dalla ROADMAP e il codice permanente è stato marcato come ritirato nel registro. Nessun HTML ReadingView è stato modificato o rimosso.

## 22 dicembre 2026 alle ore 16:27 CET · Audit ReadingView 1–172 e recupero dei codici RD

L'utente ha completato l'audit read-only 1–172, con esclusione automatica degli issue 11–40: 142 fascicoli esaminati, 505 record/file, tutti `OK`, senza `MISSING`, `MISMATCH`, `UNEXPECTED` o `READING_JS_ERROR`. L'importazione 82–172 si era conclusa con 339 file già validi, 75 nuovi file pubblicati e verificati singolarmente, 0 errori e un solo articolo senza metadati nativi: issue 113, articolo 1, formato `indexed`, correttamente escluso perché non prevede un ReadingView HTML nativo. L'integrità byte/CRC32 è quindi verificata; resta da confermare l'apertura delle fonti locali nell'app Reader.

Retro-engineering mirato della cronologia Git: le schede operative mancanti RD-05, RD-07 e RD-11 sono state recuperate dalle versioni precedenti della ROADMAP e reinserite con le rispettive descrizioni. Sono stati ricostruiti anche i significati storici dei codici ritirati: RD-01, traduzione dell'articolo 3 del fascicolo 2 (la precedente nota che lo considerava privo di una scheda storica recuperabile era inesatta); RD-02, audit e verifica finale del fascicolo 2; RD-06, verifica visiva e automazione dei badge; RD-09, verifica del loader e dei collegamenti Reader View; RD-10, indice e ricerca italiana. Le relative chiusure e motivazioni sono già documentate nelle voci storiche del CHANGELOG. RD-08 riguardava la preparazione progressiva delle fonti 41–172: la procedura è stata assorbita nell'importazione unificata RD-04, quindi il codice viene ritirato senza riutilizzarlo. RD-04 resta aperta esclusivamente per la verifica di apertura nell'app Reader e la successiva rimozione dell'importatore temporaneo.

## 22 dicembre 2026 alle ore 15:14 CET · Rilascio della cache ZIP tra fascicoli

Durante l'importazione 82–172 il Codespace è stato terminato durante il download dell'archivio dell'issue 158, dopo la pubblicazione verificata dei file degli issue 156 e 157. L'ispezione dell'importatore ha rilevato che `zip_cache` era dichiarata fuori dal ciclo degli issue e tratteneva in memoria gli archivi ZIP di tutti i fascicoli già elaborati. Spostato il rilascio della cache all'inizio di ogni fascicolo: gli archivi restano riutilizzabili tra gli articoli dello stesso fascicolo, ma non si accumulano tra fascicoli. La procedura di verifica e pubblicazione individuale non cambia.


## 22 dicembre 2026 alle ore 08:49 CET · Verifica remota ReadingView basata sul branch Git

Durante l'importazione 82–172, la verifica post-push HTTP ha segnalato come assente `issues/82/assets/3.ReadingView.html`, benché il file fosse già presente su `main`. La lettura indipendente del file dal repository ha confermato 44.567 byte e CRC32 796483558, conformi ai metadati del `reading.js`. Corretto `import_readingviews_once.py`: la verifica remota ora aggiorna il riferimento `origin/main` con `git fetch` e legge il blob con `git show` in modalità binaria, evitando falsi 404 e conversioni di newline dei servizi HTTP. La verifica resta obbligatoria prima di passare al file successivo.



## 22 dicembre 2026 alle ore 08:45 CET · Fallback API per la verifica post-pubblicazione dei ReadingView

Il primo file del lotto 82–172 è stato committato su `main`, ma la verifica immediata tramite `raw.githubusercontent.com` ha restituito temporaneamente 404. La presenza e l'integrità sono state controllate indipendentemente tramite GitHub Contents API: `issues/82/assets/2.ReadingView.html`, 58.576 byte, CRC32 276771318, conformi ai metadati del `reading.js`. Aggiornato `import_readingviews_once.py`: in caso di 404 del servizio Raw, la verifica remota ricorre alla Contents API e distingue un file realmente assente da un ritardo di propagazione. Il commit già pubblicato resta valido; il processo si era arrestato prima dell'articolo successivo, come previsto dal controllo fail-safe.

## 22 dicembre 2026 alle ore 08:40 CET · Importazione ReadingView con verifica remota dopo ogni commit

Su decisione dell'utente, modificato `import_readingviews_once.py` per pubblicare gli HTML mancanti di 82–172 uno alla volta direttamente su `main`: controllo preventivo della presenza e dell'integrità su `origin/main`; riuso degli HTML già scaricati localmente se conformi; download soltanto quando il file manca sia in remoto sia localmente; verifica byte length/CRC32 prima della scrittura e dopo la scrittura locale; commit e push isolati per singolo HTML; nuova lettura da `origin/main` e verifica byte/CRC32 dopo il push, prima di procedere. I file già presenti e conformi su `main` vengono saltati; file remoti o locali non conformi generano un errore senza sovrascrittura o cancellazione. Il processo ammette i file non tracciati delle cartelle ReadingView nell'intervallo richiesto, così da recuperare i download locali già prodotti dal tentativo interrotto. Aggiornata RD-04: niente dry-run integrale preliminare per 82–172; resta obbligatorio l'audit completo 1–172 dopo l'importazione e la verifica manuale di apertura nell'app Reader.

## 22 dicembre 2026 alle ore 07:32 CET · Corretto l'ordinamento e la gestione dei timestamp del CHANGELOG

Rilevato che alcune voci erano state etichettate con l'ora convenzionale errata `19:00` e che altre non erano state inserite nella posizione cronologica corretta. Le ore storiche ricostruibili sono state corrette usando i timestamp dei commit che hanno introdotto le rispettive modifiche; le voci datate sono state riordinate dalla più recente alla più vecchia, ed è stata corretta anche l'intestazione con il duplicato `ore ore`. Aggiornata RL-20 in `AGENTS.md`: prima di ogni nuova voce è obbligatorio acquisire l'ora dalla sorgente temporale, usare `Europe/Rome`, vietato ogni orario-segnaposto e obbligatorio inserire le voci in ordine cronologico decrescente. Se l'ora non è verificabile, non va inventata. Nessuna voce della sezione `Cronologia precedente` è stata modificata.

## 22 dicembre 2026 alle ore 07:27 CET · Audit ReadingView 1–81 superato integralmente

Dopo il caricamento dei file mancanti fino all'issue 81, l'utente ha eseguito `scripts/audit_readingview_integrity.py` sul branch `main`, intervallo 1–81 con esclusione automatica 11–40. Esaminati 51 fascicoli e 300 record/file: 300 `OK`, 0 `MISSING`, 0 `MISMATCH`, 0 `UNEXPECTED`, 0 `READING_JS_ERROR`. Tutti i ReadingView attesi risultano presenti e conformi a byte length e CRC32; nessun HTML inatteso. Report locale: `/tmp/readingview-integrity-1-81-final.json`. L'esito chiude la verifica d'integrità del blocco fino all'81 e conferma che non risultano file attesi saltati nell'inventario dei `reading.js`. RD-04 resta aperta: il prossimo passo è il dry-run dell'importatore unificato per gli issue 82–172; non è ancora iniziato alcun download di quel blocco.


## 22 dicembre 2026 alle ore 07:24 CET · Unificato l'importatore ReadingView e rimosso lo script dedicato

L'importatore `import_readingviews_once.py` è stato corretto per includere tutti gli articoli che dichiarano `source`, `sourceBytes` e `sourceCrc`, senza filtro sul campo `format`: sono quindi coperti anche ReadingView `interactive`, `mank` e formati equivalenti. Lo script gestisce HTML diretti e membri HTML di ZIP su archive.org, retry, cache degli archivi, verifica byte length/CRC32 prima e dopo la scrittura, skip dei file già conformi e protezione degli asset preesistenti. In caso di push rifiutato interrompe il lotto senza proseguire con working tree sporco e conserva il file verificato per il riallineamento. Rimosso `import_readingviews_127_172_once.py`; aggiornati RL-07, la documentazione degli strumenti e RD-04 per imporre prima l'audit 1–81, poi dry-run/import 82–172 e audit finale.


## 22 dicembre 2026 alle ore 06:53 CET · Primo audit ReadingView e correzione del parser URL

Eseguito in Codespaces l'audit read-only degli issue 1–81, con esclusione automatica degli issue 11–40: 51 fascicoli esaminati, 310 record/file, con 96 `OK`, 194 `MISSING`, 0 `MISMATCH`, 10 `UNEXPECTED` e 10 `READING_JS_ERROR`. I dieci errori riguardano le fonti degli issue 41–44, i cui URL contengono uno slash codificato (`%2F`) nel nome del membro ZIP. Il parser estraeva il basename prima di decodificare l'URL, facendo fallire il riconoscimento e classificando erroneamente come inattesi i dieci HTML locali corrispondenti. Corretto `source_filename()` per decodificare prima il percorso completo e ricavare successivamente il basename. Nessun file HTML è stato modificato; non è stato rilevato alcun mismatch tra i file riconosciuti. Il conteggio dei mancanti resta provvisorio finché l'audit non sarà ripetuto con la versione corretta dello script. La ROADMAP RD-04 è stata aggiornata: prima di riprendere l'importazione 82–126 occorre aggiornare il Codespace, ripetere l'audit e analizzare gli esiti definitivi.


## 22 dicembre 2026 alle ore 06:46 CET · Preparato audit automatico d'integrità ReadingView

Aggiunto `scripts/audit_readingview_integrity.py` per controllare in un'unica esecuzione i ReadingView del checkout locale: legge i metadati da ciascun `issues/<n>/reading.js`, ricava il nome del file dal campo `source` e confronta dimensione e CRC32 effettivi con `sourceBytes` e `sourceCrc`. L'intervallo predefinito è 1–172, così lo stesso script potrà essere riutilizzato a caricamento completato; per l'audit corrente fino all'issue 81 si specificano esplicitamente gli estremi. Gli issue 11–40 sono sempre esclusi. Il report distingue `OK`, `MISSING`, `MISMATCH`, `UNEXPECTED` e `READING_JS_ERROR`, con output testuale e JSON. È uno strumento read-only: non scarica, corregge, elimina o sovrascrive asset. Il controllo puntuale già eseguito sull'issue 81 è conforme (57.284 byte; CRC32 509215085); l'audit completo deve ancora essere eseguito nel Codespace sul checkout aggiornato di `main`. L'apertura nell'app Reader resta fuori dall'audit e sarà eseguita manualmente dall'utente.

## 22 dicembre 2026 alle ore 06:37 CET · Avvio audit d'integrità dei ReadingView fino all'issue 81

Prima di riprendere l'importazione dal lotto 82–126, viene eseguito un audit read-only dei ReadingView già presenti su `main` per gli issue 1–81, esclusi 11–40. Il precedente controllo aveva contato i percorsi HTML, ma non aveva confrontato i byte effettivi con `sourceBytes` e `sourceCrc` nei rispettivi `reading.js`; quel conteggio non equivale quindi a una verifica d'integrità. L'audit distingue file validi, mancanti e non conformi e non modifica né sovrascrive gli asset esistenti. L'apertura effettiva nell'app Reader resta una verifica separata.

## 22 dicembre 2026 alle ore 06:28 CET · Corretto il conteggio ReadingView degli issue 1–66

Il conteggio precedente era incompleto perché considerava soltanto il blocco 41–66. La verifica del tree completo di GitHub (branch main, non il solo log dei commit) rileva **36 fascicoli con almeno un HTML ReadingView, per un totale di 57 file** tra gli issue 1 e 66: issue 1–10 = 10 fascicoli e 23 file; issue 41–66 = 26 fascicoli e 34 file; issue 11–40 = nessun HTML ReadingView nativo previsto. La ROADMAP RD-04 è stata corretta con questi totali. Il lotto 67–126 resta in corso e non è conteggiato come completato.

 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 22 dicembre 2026 alle ore 06:26 CET · Ripreso il caricamento ReadingView dal fascicolo 67

Dopo il push rifiutato durante il lotto precedente, il Codespace è stato riallineato con `origin/main` tramite fetch e rebase senza conflitti; il push dei commit locali è riuscito. La verifica del tree GitHub mostra 34 HTML ReadingView nei fascicoli 41–66: i fascicoli 41–45 erano già presenti e i 21 fascicoli 46–66 risultano ora pubblicati. L'utente ha avviato il lotto 67–126; al momento di questa nota non è ancora disponibile il riepilogo finale e non si considera completata la copertura 5–126. La ROADMAP RD-04 è stata aggiornata per ripartire dal lotto 67–126 e mantenere il successivo lotto 127–172 separato.



## 22 dicembre 2026 alle ore 06:07 CET · Pubblicati e documentati gli script temporanei ReadingView

Aggiunto in root `import_readingviews_127_172_once.py`, limitato agli issue 127–172: include le fonti HTML dichiarate anche come `interactive` o formati equivalenti, valida dimensione e CRC32, isola gli errori per articolo e pubblica ogni file verificato con commit separato. Aggiornato `AGENTS.md`: RL-07 ammette temporaneamente i due script di importazione nella root e la nuova sezione finale ne documenta nome, scopo e rimozione richiesta al termine della procedura. Nessuna importazione è stata eseguita da questa modifica; l'esecuzione resta da effettuare in Codespaces.
## 22 dicembre 2026 alle ore 06:03 CET · Preparato importatore monouso per i ReadingView 127–172

Preparato uno script autonomo da eseguire una sola volta in Codespaces, fuori dal repository (`/tmp/import_readingviews_127_172_once.py`). A differenza dello script generico già presente in root, include le voci con fonte e impronte anche quando `format` è `interactive` o altro formato, limita le risorse a HTML diretti o membri HTML di ZIP su archive.org, isola gli errori per articolo, applica retry ai download, verifica byte length/CRC32 e pubblica un file per commit. Non modifica pipeline né fonti; esclude 11–40 e non sovrascrive asset esistenti. La ROADMAP RD-04 ora specifica i passaggi in Codespaces e i gate residui. Lo script è stato generato e controllato sintatticamente nel processo di preparazione, ma non è stato eseguito né sono stati caricati file 127–172.

## 22 dicembre 2026 alle ore 06:00 CET · Caricamento ReadingView 5–126 in corso e fix residuo per 127–172

L'utente ha avviato in Codespaces il caricamento effettivo dei ReadingView per gli issue 5–10 e 41–126. La ROADMAP RD-04 distingue ora questa fase dal lavoro ancora necessario sugli issue 127–172: alcune relative fonti HTML sono dichiarate nei `reading.js` con formato `interactive` (e altri formati non `native`), quindi il filtro originale dello script, limitato a `format == "native"`, le escludeva. Prima di procedere su 127–172 occorre correggere il filtro usando la presenza di `source`, `sourceBytes` e `sourceCrc`, verificando che ogni risorsa sia un ReadingView HTML, e completare la gestione degli errori per articolo. Il caricamento 5–126 è stato avviato dall'utente ma il suo esito, i file effettivamente pubblicati e le verifiche GitHub non sono ancora stati controllati indipendentemente. Restano esclusi gli issue 11–40; ogni file nuovo già caricato e verificato deve essere conservato.

## 22 dicembre 2026 alle ore 05:20 CET · Completato il download del dry-run ReadingView

L'utente ha comunicato che la fase di download avviata con `python /tmp/import_readingviews_once.py --dry-run` in Codespaces è terminata. La ROADMAP RD-04 registra il download concluso, ma mantiene l'attività IN CORSO: l'output completo non è ancora stato esaminato e non è quindi possibile attestare che tutte le fonti previste siano state scaricate/estratte o abbiano superato byte length e CRC32. Nessuna importazione effettiva, scrittura di asset, commit o push è autorizzata sulla sola base del download. Prossimo passaggio: acquisire e controllare il riepilogo completo del dry-run, quindi decidere se procedere all'importazione effettiva. Restano esclusi issue 1–4 e 11–40; ogni ReadingView nuovo già caricato e verificato dovrà essere conservato in caso di errore successivo.

## 22 dicembre 2026 alle ore 05:11 CET · Inserita RD-13 per le prestazioni di caricamento delle immagini

Aggiunta alla ROADMAP RD-13, con priorità media, per ridurre i tempi di caricamento delle immagini nell'app italiana e inglese senza comprometterne la qualità visiva. L'attività parte da misurazioni e diagnosi; richiede di preservare gli asset originali, confrontare eventuali varianti con le immagini di partenza e verificare i risultati su desktop e mobile, con cache fredda e calda. Non sono state apportate modifiche al codice o alle immagini.

## 22 dicembre 2026 alle ore 04:22 CET · Avvio del dry-run per l'importazione una tantum dei ReadingView

L'utente ha avviato la procedura autorizzata da RL-07 in GitHub Codespaces. Il primo tentativo si è interrotto correttamente perché lo script temporaneo non tracciato si trovava nella root del repository e rendeva sporco il working tree. Lo script è stato quindi spostato fuori dal repository in `/tmp/import_readingviews_once.py`; il dry-run è stato rilanciato ed è attualmente in esecuzione con download delle fonti. Nessun risultato finale è ancora disponibile e non è stata autorizzata né avviata l'importazione effettiva: nessun asset nuovo, commit o push è da considerarsi eseguito in questa fase.

Il perimetro documentato è issue 5–10 e 41–172; issue 1–4 esclusi perché già caricati e verificati, issue 11–40 esclusi. Il passo successivo è attendere l'output completo del dry-run, controllare fonti, byte length e CRC32, poi verificare Git e i permessi di push prima dell'importazione effettiva. I ReadingView nuovi già caricati e verificati devono essere conservati anche in caso di errore successivo; il rollback può rimuovere soltanto file nuovi non verificati. La verifica nell'app Reader resta successiva all'importazione.

## 22 dicembre 2026 alle ore 04:10 CET · Conservazione dei ReadingView verificati durante il rollback

Su ulteriore decisione dell'utente, RL-07 è stata precisata: un errore nella procedura una tantum non deve rimuovere i ReadingView nuovi che siano già stati caricati e verificati byte/CRC32; il rollback può rimuovere soltanto i file nuovi non verificati, senza toccare asset preesistenti. L'ambiente di esecuzione non riesce al momento a risolvere i domini esterni (DNS), quindi non è stato possibile scaricare Archive.org e nessun ReadingView è stato estratto o caricato. È stato predisposto fuori dal repository uno script locale temporaneo che scarica le sole fonti dichiarate, verifica byte/CRC32 e pubblica ogni HTML verificato separatamente su `main`, senza sovrascritture; lo script è stato sottoposto a controllo sintattico e ai test locali dei parser URL. Non sono stati aggiunti script, workflow o automazioni permanenti al repository.

## 22 dicembre 2026 alle ore 03:57 CET · Annullato il prototipo MCP basato sull'indice testuale generico

Su decisione esplicita dell'utente, rimossi integralmente il generatore del corpus precedente, i relativi test, il Worker, le configurazioni e le dipendenze MCP. Rimossi anche dalla pipeline Pages i build, i test e il dry-run del prototipo: il sito torna a non avere dipendenze dal progetto MCP. Il prototipo precedente usava assets/data/search/text come fonte e non è approvato per il connettore futuro; nessuno dei suoi file, risultati, conteggi o implementazioni va riutilizzato. La roadmap RD-12 è stata riportata a DA FARE e subordinata al caricamento, alla verifica d'integrità e all'apertura nell'app di tutti i ReadingView HTML nativi previsti dal catalogo, oltre alla verifica dei testi editoriali già presenti per gli issue 11–40. Regola permanente aggiunta ad AGENTS RL-08: il futuro MCP potrà basarsi esclusivamente sui ReadingView HTML nativi locali verificati e sui testi già disponibili per 11–40; è vietato qualsiasi corpus OCR o derivato da indici non autorizzati. Nessun endpoint MCP è stato pubblicato.

## 22 dicembre 2026 alle ore 03:50 CET · Primo Worker MCP e build verificato

Aggiunti mcp/worker.js, mcp/package.json, mcp/wrangler.toml e mcp/README.md. Il Worker usa Cloudflare Agents SDK 0.37.1 con MCP Server/Client 2.4.0 e trasporto Streamable HTTP stateless; espone search_catalog, get_article, get_page e get_issue, tutti read-only. La ricerca usa i postings inglesi, AND, frasi, fino a tre varianti inglesi, filtri per fascicolo/anno, ranking deterministico e paginazione. Gli estratti sono limitati; i risultati dichiarano la granularità page_text, senza distinguere artificialmente prosa e didascalie. Le richieste di ricerca sono limitate a 15 shard e 24 fascicoli candidati per chiamata; eventuale copertura ridotta viene dichiarata.

Il dry-run Wrangler è passato nella pipeline Pages run 361: bundle 1.247,40 KiB, 217,07 KiB gzip. Nella stessa esecuzione il build rigoroso del corpus è riuscito: 172 fascicoli, 14.864 pagine, 81.692 termini, 878 shard, 68 MB. Il workflow copia mcp/ in /tmp prima di installare le dipendenze, per non includere node_modules nell'artefatto GitHub Pages. Un run precedente che installava le dipendenze nella directory del repository è stato annullato prima della pubblicazione Pages; il run successivo è terminato con successo.

Il codice non è ancora stato collegato a un bucket R2 reale: il nome in wrangler.toml è provvisorio, non esistono credenziali Cloudflare configurate e non è stato pubblicato alcun endpoint. Restano da implementare upload atomico/versionato del corpus, rate limiting e protezioni antiabuso; non sono ancora stati eseguiti MCP Inspector o test end-to-end su ChatGPT e Claude. Non distribuire il Worker in questa fase.



## 22 dicembre 2026 alle ore 03:44 CET · Inventario reale del corpus inglese per RD-12

Aggiunto mcp/build_corpus.py, che riutilizza esclusivamente gli indici inglesi già presenti in assets/data/search/text/, il catalogo e i metadati issues/<n>/reading.js: nessun OCR, download o contenuto italiano. Il builder associa le pagine agli articoli tramite gli indici esistenti, produce JSON per fascicolo e shard lessicali, e genera link Reader nel formato verificato ?reading=text#page=<ref>. Aggiunti tre test unitari e i relativi controlli nella pipeline Pages. Il primo build reale ha prodotto 172 fascicoli, 14.864 pagine, 81.692 termini, 878 shard e 68 MB; non sono emerse lacune di copertura a livello di fascicolo. La pipeline è stata aggiornata per ripetere il build in modalità rigorosa, fuori dalla directory pubblicata su Pages. L'indice sorgente aggrega il testo per pagina e non consente una distinzione affidabile tra prosa e didascalie: il corpus mantiene quindi la granularità page_text, senza inventare classificazioni.

Valutato Cloudflare Workers + R2 come candidato, non ancora approvato: la quota R2 Free documentata è ampiamente sufficiente per 68 MB, mentre il limite di 10 ms CPU per richiesta del piano Workers Free richiede benchmark. Cloudflare Agents SDK v2 createMcpHandler stateless è il candidato per Streamable HTTP; server, bucket e distribuzione remota non sono ancora implementati o pubblicati.




## 22 dicembre 2026 alle ore 03:38 CET · Avvio dello sviluppo MCP e verifica delle superfici mobile

Su richiesta dell'utente, RD-12 è passata da DA FARE a IN CORSO ed è stata portata in ADESSO, in parallelo alla traduzione del fascicolo 3. La fase di collegamento ai client è stata aggiornata sulla base della ricerca documentale: ChatGPT mobile non supporta la connessione MCP diretta; va sperimentato separatamente il percorso ChatGPT Remote, che richiede un computer host attivo. Anthropic documenta invece i connettori MCP remoti nell'app Claude iOS/Android, con configurazione mobile ancora in beta; il piano prevede di configurare prima dal web e verificare l'uso dall'app senza computer acceso. L'avvio operativo parte dall'inventario del corpus inglese esistente e da un prototipo, senza introdurre traduzioni o indicizzazione italiana. Nessun server remoto è ancora pubblicato.

## 22 dicembre 2026 alle ore 03:33 CET · Limite ChatGPT MCP su dispositivi mobili

Aggiornata la fase di collaudo RD-12 sulla base della documentazione ufficiale OpenAI: le connessioni MCP personalizzate sono dichiarate disponibili su ChatGPT web; la FAQ specifica che non è possibile collegare server MCP personalizzati da mobile. Il target ChatGPT garantito dal piano è quindi il browser web. Non assumere che la connessione web si trasferisca o sia utilizzabile nell'app iOS/Android soltanto perché si accede allo stesso account. La pagina ufficiale elenca Business ed Enterprise/Edu per le connessioni MCP personalizzate; l'utente ha riferito un'esperienza positiva di connessione sul proprio account, da verificare sul server concreto senza generalizzare. Nessun codice MCP modificato.
 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 22 dicembre 2026 alle ore 03:31 CET · Domande italiane su corpus MCP inglese

Chiarito il requisito linguistico di RD-12: l'utente deve poter interrogare in italiano il corpus che, nella prima versione, resta esclusivamente inglese. Il modello conversazionale del client traduce/espande la query breve in inglese prima della ricerca e restituisce la sintesi in italiano; il server restituisce estratti inglesi e riferimenti verificabili. Non si traducono né si indicizzano preventivamente gli articoli italiani. La roadmap include ora test cross-lingua e casi d'uso italiani/inglesi. La ricerca documentale ha confermato che la traduzione delle query è una strategia consolidata di cross-language information retrieval, ma l'efficacia va misurata sul lessico Cinefex/VFX. Nessun codice MCP è stato implementato.


## 22 dicembre 2026 alle ore 03:29 CET · Prima versione MCP limitata al corpus inglese

Riformulata RD-12 su decisione dell'utente: le fasi iniziali e il primo MCP useranno esclusivamente i contenuti editoriali inglesi e i relativi metadati. Rimossa l'integrazione italiana dal perimetro di inventario, schema, ricerca, server e collaudo iniziali. L'eventuale corpus italiano sarà valutato soltanto dopo il collaudo dell'MCP inglese e una decisione esplicita dell'utente; non verrà aggiunto automaticamente. Nessun codice applicativo o infrastruttura è stato modificato.


## 22 dicembre 2026 alle ore 03:26 CET · Confermata la connessione MCP personalizzata su ChatGPT

L'utente ha verificato direttamente che il proprio account ChatGPT consente di collegare un server MCP personalizzato. Aggiornata RD-12: rimossa l'ipotesi che l'accesso ChatGPT personale possa essere un blocco; resta da collaudare il server Cinefex effettivo su ChatGPT e Claude, inclusi trasporto, autenticazione e chiamate agli strumenti. La conferma riguarda la possibilità di collegare MCP nell'account dell'utente, non certifica ancora la compatibilità del futuro endpoint né il funzionamento dei tool. Nessun codice server o infrastruttura è stato creato in questa modifica.

## 22 dicembre 2026 alle ore 03:24 CET · Priorità alta per MCP remoto multipiattaforma

Aggiunta RD-12 per progettare e realizzare un server MCP remoto del fork, con corpus editoriale inglese primario e traduzioni italiane integrative. La ricerca preliminare delle specifiche e della documentazione ufficiale indica Streamable HTTP come trasporto remoto comune; Claude supporta custom connector remoti, mentre la connessione MCP personalizzata in ChatGPT web è attualmente limitata ai workspace Business ed Enterprise/Edu. La compatibilità effettiva va quindi verificata sulla superficie e sul piano ChatGPT disponibili, senza promettere supporto all'account personale. Cloudflare Workers è un candidato serverless da valutare, non una scelta approvata. L'impostazione iniziale è read-only e retrieval lessicale sul corpus del fork: niente LLM server-side, embeddings o fine-tuning nella prima versione; il modello client formula la risposta a partire dagli estratti con riferimenti. Nessun server, codice applicativo o hosting è stato creato o attivato in questa fase.
## 22 dicembre 2026 alle ore 03:20 CET · Correzione delle didascalie della pagina 37 dell’issue 3

Il controllo incrociato del numero di didascalie per pagina ha rilevato un’associazione incompleta nel record 037: sostituite le didascalie con le tre corrispondenti alle immagini della pagina sorgente 37. La didascalia della pagina sorgente 38 resta nel record 038. Nessuna modifica alle immagini o alla fonte HTML.

## 22 dicembre 2026 alle ore 03:18 CET · Traduzione issue 3, apertura e pagine 34, 37, 38 e 41

Aggiunto il record della pagina di apertura 4 con titolo, sottotitolo, nomi dei collaboratori e firma tradotti; aggiunti i record completi delle pagine 34, 37, 38 e 41 del primo articolo, comprese le didascalie, la biografia e i crediti finali. Aggiornata la copertura del manifest. Il primo articolo richiede ancora una verifica di copertura pagina per pagina rispetto alla fonte prima di considerarlo concluso; il fascicolo resta in corso e non verificato. Fonti e immagini originali inalterate.

## 22 dicembre 2026 alle ore 03:13 CET · Traduzione issue 3, pagine 29–33

Aggiunti i record italiani per le pagine 29, 30, 32 e 33 del primo articolo, *Tauntauns Walkers & Probots* (Paul Mandell), traducendo integralmente i blocchi editoriali presenti e le didascalie. Aggiornata la copertura del manifest; il fascicolo resta in corso e non verificato. Fonti HTML e immagini originali inalterate.

## 22 dicembre 2026 alle ore 03:12 CET · Traduzione issue 3, pagine 18, 21, 22, 25 e 26

Aggiunti i record italiani per cinque pagine del primo articolo, *Tauntauns Walkers & Probots* (Paul Mandell), con testo editoriale e didascalie tradotti dalla fonte ReadingView nativa. Aggiornata la copertura del manifest; il fascicolo resta in corso e non verificato. Nessuna modifica alla fonte HTML o alle immagini originali.

## 22 dicembre 2026 alle ore 03:05 CET · Chiusura RD-06: pipeline di sincronizzazione dei badge

La run GitHub Actions `50950318253` (commit `5e1c5e59175f26b4ffcd732b14c06536c20c3868`) si è conclusa con `success`. Tutti i passaggi del job `deploy` sono riusciti: sincronizzazione del manifest, test dell'automazione, validazione del repository e Reader View, build dell'indice italiano e pubblicazione GitHub Pages. RD-06 è chiusa; nessuna verifica visiva aggiuntiva è necessaria, poiché era già stata confermata dall'utente.

## 22 dicembre 2026 alle ore 03:01 CET · Automazione dello stato dei badge di traduzione

La verifica visiva dei badge è stata confermata dall'utente per home/Fascicoli, Esplora e Cerca; modalità inglese e assenza del badge per i fascicoli completati risultano corrette. RD-06 è stata quindi ristretta alla sincronizzazione automatica dei dati. Introdotto `scripts/sync_translation_status.py`: deriva `translated_pages`, `not_started` e `in_progress` dai record JSON reali; non assegna mai `completed` né `verified: true`, che restano subordinati alla verifica finale e alla conferma esplicita dell'utente. La pipeline Pages esegue sincronizzazione, controllo di coerenza e test dedicati prima della pubblicazione. AGENTS RL-13 definisce la procedura normativa; ROADMAP RD-06 registra il lavoro automatizzato residuo.

## 22 dicembre 2026 alle ore 02:56 CET · Traduzione pagina 17 del primo articolo del fascicolo 3

Aggiunto il record italiano della pagina sorgente 17 di *Tauntauns Walkers & Probots* (Paul Mandell), traducendo integralmente il testo editoriale e la didascalia dalla fonte ReadingView nativa già presente nel fork. Aggiornato il manifest con la pagina 17; stato del fascicolo mantenuto `in_progress` e `verified: false`. Nessuna modifica alla fonte HTML, alle immagini o al renderer. La verifica umana/browser resta rinviata alla conclusione dell'intero fascicolo, secondo RL-12.

## 22 dicembre 2026 alle ore 02:52 CET · Timestamp della mappatura storica RL

Aggiunta data e ora locali alla sezione «Mappatura dei codici precedenti» di AGENTS.md, senza modificare le corrispondenze o la numerazione corrente. Nessuna modifica alle regole operative o al codice.

## 22 dicembre 2026 · 02:50 CET · Correzione priorità iniziali delle regole AGENTS

Corretto l'ordine iniziale su indicazione dell'utente: RL-01 è «Lingua» e RL-02 è «Precedenza e conflitti», mantenute come prime due regole. La gerarchia normativa e la lettura obbligatoria di AGENTS passano a RL-03; repository canonico e autonomia operativa diventano RL-04 e RL-05. Le regole RL-06–RL-21 conservano i rispettivi codici. Aggiornati indice, sezioni e mappatura storica; nessuna modifica a ROADMAP o codice applicativo.

## 22 dicembre 2026 alle ore 02:49 CET · Audit e rinumerazione delle regole AGENTS

Eseguito l'audit completo di AGENTS.md e riorganizzate le regole per priorità operativa, rinominandole in sequenza da RL-01 (gerarchia normativa) a RL-21 (commit e resoconto). Accorpate le sovrapposizioni tra gerarchia, responsabilità documentali, fonte unica, revisione Markdown e gestione del CHANGELOG; distinti i controlli editoriali, l'integrità del Reader e le verifiche tecniche. Corretti anche il riferimento alla catalogazione delle fonti e i rimandi ai codici nella ROADMAP. I codici storici RL-22, RL-23, RL-24 e RL-26 restano ritirati e riservati. Nessun codice applicativo, traduzione, fonte o stato operativo è stato modificato.

## 22 dicembre 2026 · 02:49 CET · Registro RD in fondo alla ROADMAP

Recepita la disposizione dell'utente: il registro permanente dei codici RD è ora l'ultima sezione della ROADMAP e la relativa tabella ne costituisce l'ultima riga. RL-14, RL-16 e RL-28 precisano questa collocazione vincolante. Il registro mantiene esclusivamente codice e stato; nessuna attività o contenuto operativo è stato modificato.


## 22 dicembre 2026 · 02:45 CET · Gerarchia normativa e riordino di AGENTS

Riorganizzato AGENTS per priorità operativa e aggiunta RL-29: gerarchia esplicita piattaforma → richieste utente → AGENTS → tutti gli altri file del repository. AGENTS va letto nella versione corrente di main prima di ogni risposta o operazione; gli altri documenti non possono derogarne le regole. Razionalizzate le sezioni, separati i codici ritirati e chiariti i confini tra revisione documentale circoscritta e audit generale. Nessuna modifica applicativa o alla ROADMAP.


## 22 dicembre 2026 · 02:41 CET · Ripristinata la separazione semantica dei tre documenti

Il registro permanente RD è stato spostato da AGENTS.md a ROADMAP.md, sua sede corretta: in ROADMAP conserva esclusivamente codice e stato, senza note descrittive, schede concluse o cronologia. AGENTS.md contiene esclusivamente regole e ora RL-16 indica la sede corretta; RL-28 impone una verifica congiunta della separazione semantica prima di ogni modifica ai tre documenti. CHANGELOG registra soltanto l'errore corretto e l'intervento effettivo. La precedente voce delle 02:40 descrive il passaggio intermedio e va letta come superata da questa correzione. La tabella della ROADMAP è stata ridotta ai soli campi codice/stato per rispettare il perimetro definito da RL-28.


## 22 dicembre 2026 · 02:40 CET · Registro permanente dei codici RD

Aggiunto in AGENTS.md un registro non eliminabile dei codici RD assegnati, con stato attivo o ritirato. RL-16 ora impone di consultare e aggiornare il registro prima di assegnare nuovi codici e alla chiusura delle attività: la rimozione delle schede concluse dalla ROADMAP non può più far perdere la memoria degli identificatori. Registrato RD-01 come ritirato per prudenza perché non compare una scheda storica recuperabile; nessun codice esistente viene riassegnato. Corretta inoltre la tabella ROADMAP eliminando una riga ADESSO vuota duplicata e la seconda occorrenza incoerente di RD-03 in PROSSIMO.


## 22 dicembre 2026 · 02:36 CET · Traduzione issue 3, pagine 13–14

Aggiunte le traduzioni editoriali e le didascalie delle pagine 13 e 14 del primo articolo, *Tauntauns Walkers & Probots*. Aggiornato il manifest; il lavoro sull'articolo resta in corso. Fonti HTML e immagini originali inalterate.


## 22 dicembre 2026 · 02:34 CET · Traduzione issue 3, pagine 9–10

Completate le traduzioni editoriali e le didascalie delle pagine 9 e 10 del primo articolo, *Tauntauns Walkers & Probots*. Aggiunti i record JSON e aggiornato il manifest; la lavorazione dell'articolo e del fascicolo resta in corso. Nessuna fonte HTML o immagine originale è stata modificata.


## 22 dicembre 2026 alle ore 02:31 CET · Chiusura RD-09 e avvio della traduzione del fascicolo 3

- La revisione mirata di `reader-content.js` conferma che gli href HTTP(S), `mailto:`, `ns://Page/`, `ns://Video/` e `reader://state/` sono preservati e instradati al router condiviso; `reader.js` gestisce le destinazioni interne e apre i collegamenti HTTP(S)/mailto. Non è emerso un difetto concreto e non sono state necessarie modifiche al codice.
- La pipeline Pages eseguita sullo stato corrente ha completato con successo `scripts/verify-reader-view.py` e `python -m unittest discover -s scripts/reader-view -p 'test_*.py'` nel passaggio «Validate repository package and Reader View». RD-09 è quindi chiusa; nessun nuovo test o automatismo è stato introdotto.
- Avviata RD-03: il fascicolo 3 passa a IN CORSO. La traduzione procede articolo per articolo con il metodo editoriale sperimentale; la verifica browser dell'intero fascicolo resta riservata alla fine.


## 22 dicembre 2026 alle ore 02:29 CET · Chiarita la gestione manuale delle fonti 5–10

- RD-04 assegna esplicitamente all'utente il recupero e il caricamento manuale dei 13 HTML mancanti. L'agente non deve predisporre né usare script, pipeline o automazioni per scaricarli o caricarli.
- Dopo il caricamento manuale, restano all'agente la validazione di byte length e CRC32 e l'aggiornamento dello stato nel catalogo fonti. La validazione può svolgersi in parallelo alla traduzione del fascicolo 3, senza introdurre attività automatiche.


## 22 dicembre 2026 alle ore 02:23 CET · Idea futura per una ricerca conversazionale con LLM

- Aggiunta RD-11 a priorità minima per valutare una modalità di ricerca intelligente bilingue basata su un LLM gratuito, con Gemini come possibile candidato e gli esempi di interrogazioni richiesti.
- La scheda distingue il recupero contestuale (RAG) dal fine-tuning e chiarisce il vincolo di GitHub Pages: la chiave API non può essere esposta nel client; serve un proxy/serverless con segreti protetti, quote e fallback. Nessuna tecnologia o provider è ancora stato scelto.

## 22 dicembre 2026 alle ore 02:19 CET · Conferma del corretto funzionamento della ricerca italiana

- L'utente ha confermato che tutte le modalità di ricerca funzionano correttamente sul sito. La verifica funzionale manuale della ricerca italiana è quindi considerata superata; RD-10 è conclusa e rimossa dalla ROADMAP.
- Il ripristino di `snippet()` e `query.mark` resta intenzionale: non riaprire le modifiche annullate in `6989780`. I commit sugli snippet non modificavano il matching né l'insieme dei risultati.

## 22 dicembre 2026 alle ore 02:14 CET · Ripristino dell'evidenziazione precedente nella ricerca italiana

- Ripristinato `assets/js/search.js` allo stato precedente a `eb6b9b1`, eliminando `snippetItalian()` e tornando alla funzione comune `snippet()` con `query.mark`. Il commit intermedio `9ff3b4c` aveva aggiunto l'evidenziazione delle stopword nelle frasi tra virgolette, ma interveniva soltanto sulla resa degli snippet: non cambiava parsing, matching delle frasi o insieme dei risultati. Anche tale modifica è stata rimossa dal revert `6989780`.
- Aggiornata la cache key in `search.html` a `search.js?v=italian5`. Matching, indice e percorso inglese restano invariati; eventuali differenze nell'elenco delle pagine non sono spiegate da questi interventi e richiedono un'indagine separata. La verifica live dopo il deploy resta aperta.


## 22 dicembre 2026 alle ore 02:00 CET · Ripristino dell'intestazione permanente del CHANGELOG

- Ricollocati in apertura il titolo e il paragrafo introduttivo permanenti, che erano stati separati e dispersi nel corpo della cronologia.
- Aggiunta RL-27 ad AGENTS.md per impedire che futuri aggiornamenti spostino, riscrivano o rimuovano questi elementi.

## 22 dicembre 2026 alle ore 01:44 CET · Integrazione della ricerca italiana con il nuovo indice

- `assets/js/search.js` ora carica nel solo ramo italiano `assets/data/search/it/`: metadati, shard dei postings e testi pagina generati dalla pipeline Pages. Rimossa la scansione del manifest e dei JSON editoriali a ogni ricerca.
- Il ramo italiano usa lookup per token, intersezione AND, verifica delle frasi normalizzate, prefissi, filtri anno/tipo, ordinamento e paginazione; mantiene le card e i collegamenti ai Reader View esistenti.
- Il percorso inglese e il generatore inglese non sono stati modificati. Aggiornata la cache key dello script in `search.html`.
- La verifica nel sito dei casi di ricerca italiani resta aperta: il completamento funzionale è implementato, ma non va considerato convalidato nel browser finché non vengono provati query, filtri e link.

## 22 dicembre 2026 alle ore 01:40 CET · Prima generazione reale riuscita dell'indice italiano

- La pipeline Pages ha completato `build-search-it.py` sul corpus effettivo: 3 fascicoli, 92 pagine, 9.686 parole, 258 shard e indice di circa 0,66 MB. Le 92 pagine corrispondono ai record registrati per i fascicoli 1, 2 e 11, incluse le traduzioni parziali.
- Il deploy ha avuto esito positivo sia sul commit che ha introdotto la generazione sia sul successivo commit documentale. I controlli Reader View e i 6 test Python della pipeline sono passati.
- RD-10 registra completate la generazione reale e la rigenerazione completa a ogni deploy. Restano da implementare il loader dell'indice italiano e l'allineamento funzionale della ricerca; il motore italiano attuale continua a leggere manifest e JSON pagina per pagina. Il percorso inglese non è stato modificato.


## 22 dicembre 2026 alle ore 01:39 CET · Condizione per standardizzare il metodo editoriale

- Precisata RD-03 come sperimentazione limitata al fascicolo 3: il metodo non diventa automaticamente una regola generale.
- Dopo la prova, l'adozione richiede una valutazione congiunta positiva dell'utente. Solo allora la procedura approvata sarà formalizzata in AGENTS.md e applicata a tutti i fascicoli successivi ancora da tradurre; se l'esito è negativo, il metodo sarà rivisto e non esteso.
- Aggiunti rimandi condizionali alle attività future RD-05, RD-07 e RD-08. Nessuna regola permanente è stata introdotta prima dell'approvazione.

## 22 dicembre 2026 alle ore 01:36 CET · Nuovo standard editoriale per il fascicolo 3

- Estesa RD-03: la traduzione procede articolo per articolo e richiede lettura integrale della fonte, profilo stilistico specifico per autore, traduzione per significato, confronto bilingue semantico e revisione monolingue italiana.
- Il profilo non deve uniformare gli autori: interviste e citazioni mantengono le voci degli intervistati; la riformulazione non autorizza aggiunte, abbellimenti o cambiamenti d'intenzione. Le scelte tecniche confluiscono in un glossario contestuale.
- La verifica umana del Reader View resta successiva al superamento dei controlli editoriali. I fascicoli 1 e 2 restano completati e intatti; nessun loro contenuto o stato viene riaperto.

## 22 dicembre 2026 alle ore 01:28 CET · Inclusione di titoli e firme nell'indice italiano

- La seconda generazione reale è fallita sulla pagina 34 del fascicolo 1: il record ha un titolo italiano e una firma, ma `translation` e `captions` sono vuoti. Il generatore considerava soltanto testo e didascalie, escludendo quindi contenuti editoriali effettivamente presenti.
- Esteso il corpus ricercabile ai campi `heading` e `byline`, oltre a `translation` e `captions`; aggiunta la validazione dei tipi dei primi tre campi. Il testo inglese continua a non entrare nell'indice.
- La generazione reale resta non verificata: il prossimo deploy deve confermare che tutte le pagine registrate, comprese quelle con solo titolo/firma o sole didascalie, siano accettate e indicizzate.

## 22 dicembre 2026 alle ore 01:24 CET · Gestione delle pagine con sole didascalie

- La prima esecuzione reale del generatore ha raggiunto il corpus ma si è fermata sulla pagina 9 del fascicolo 1: il record è intenzionalmente caption-only (`translation` vuota, didascalie tradotte presenti).
- Corretto il generatore per accettare una pagina se contiene testo editoriale oppure almeno una didascalia; continua a rifiutare record senza contenuto ricercabile e a validare il tipo dei campi.
- La pipeline non ha pubblicato un artefatto in questa esecuzione. Ripetere la generazione reale prima di considerare conclusa la prima fase.

## 22 dicembre 2026 alle ore 01:22 CET · Generazione dell'indice italiano nella pipeline Pages

- Aggiunto alla pipeline Pages il passaggio che esegue `scripts/indexing/build-search-it.py` prima dell'upload dell'artefatto.
- Ogni deploy rigenera l'intero indice dal manifest e dai JSON italiani, includendo tutte le traduzioni registrate e parziali; nessun file inglese viene modificato e il generatore inglese non viene eseguito né alterato.
- Il risultato viene incluso nell'artefatto pubblicato, senza duplicare file generati nel repository. La prima esecuzione reale della pipeline serve a validare il generatore sul corpus corrente; l'integrazione nel motore di ricerca resta separata e successiva.

## 22 dicembre 2026 alle ore 01:20 CET · Correzione del generatore italiano

- Corretto il parser dei file registrati del corpus inglese: il formato usa chiavi tra virgolette doppie e il generatore ora legge esattamente il payload JSON senza alterare escape o newline.
- Corretta la dipendenza di RD-03: il fascicolo 2 è chiuso e verificato, quindi non deve più comparire come attività aperta né come codice di dipendenza attivo.
- Eseguito il controllo di sintassi Python e la prova isolata del generatore su fixture: completati con esito positivo. La prova sul corpus reale resta da eseguire.

## 22 dicembre 2026 alle ore 01:17 CET · Chiusura del fascicolo 2 e avvio dell'indice italiano

- L'utente ha confermato che la verifica umana/browser finale del fascicolo 2 è superata. Aggiornato subito il manifest a `status: completed` e `verified: true`; `completed_issues` passa da 1 a 2. Il fascicolo 1 era già completato e verificato.
- Rimosso RD-02 dalla ROADMAP perché concluso. Il badge «Traduzione in corso» non è un'etichetta GitHub separata: viene generato dal renderer in base allo stato del manifest; la correzione dei campi elimina il badge del fascicolo 2.
- Rafforzata RL-11: alla conferma esplicita dell'utente che la verifica finale è superata, il manifest va aggiornato subito, senza attendere una richiesta successiva.
- Avviata RD-10. Creato un generatore autonomo per l'indice italiano, separato dal generatore inglese. La prova su fixture isolata conferma che testo tradotto e didascalie entrano nell'indice, mentre il testo inglese resta escluso.
- La generazione sull'intero corpus reale e l'integrazione nel solo ramo italiano restano le fasi successive. Nessuna modifica a `search.js` o al comportamento inglese.

## 22 dicembre 2026 alle ore 01:05 CET · Conferma del caricamento Reader View del fascicolo 2

- L'utente conferma che il Reader View funziona per tutti e tre gli articoli del fascicolo 2. Registrato questo esito nella checklist RD-02; non equivale ancora alla verifica consolidata completa prevista da RL-10, che include anche la modalità inglese e gli altri controlli di resa.
- Il manifest resta `in_progress` e `verified: false`: non è stata dichiarata la chiusura del fascicolo né modificata la copertura delle traduzioni.
- Corretta anche la formulazione residua in RL-16 che prescriveva ancora la sincronizzazione meccanica a ogni modifica, in contrasto con RL-17.

## 22 dicembre 2026 alle ore 01:03 CET · Sincronizzazione bidirezionale dei documenti

- Chiarita in RL-17 la regola richiesta: ogni modifica alla ROADMAP comporta un aggiornamento contestuale del CHANGELOG e ogni modifica al CHANGELOG comporta un aggiornamento contestuale della ROADMAP, sempre nello stesso commit.
- La sincronizzazione è bidirezionale ma non comporta duplicazione: la ROADMAP mantiene stato e pianificazione; il CHANGELOG conserva gli eventi, le motivazioni e le conseguenze. Quando il contenuto sostanziale dell'altro documento non cambia, si aggiorna il relativo riferimento di allineamento.
- Aggiornati contestualmente AGENTS.md, ROADMAP.md e CHANGELOG.md. Da ora non sono ammesse modifiche isolate a uno solo dei due documenti.


## 22 dicembre 2026 alle ore 01:01 CET · Sincronizzazione documentale basata sugli eventi

- Ridefinita RL-17: ROADMAP conserva soltanto il lavoro aperto o futuro; al completamento o abbandono, l'attività viene rimossa integralmente e l'esito resta nella cronologia del CHANGELOG.
- La sincronizzazione nella stessa operazione e nello stesso commit si applica ai cambiamenti sostanziali di stato, pianificazione, dipendenze, ambito e decisioni operative. Le correzioni puramente editoriali non richiedono modifiche artificiali all'altro documento.
- Rimossi dalla ROADMAP l'obbligo di aggiornamento meccanico e il riferimento di allineamento formale. AGENTS.md, ROADMAP.md e CHANGELOG.md ora distinguono esplicitamente stato corrente e cronologia senza duplicazioni.
## 22 dicembre 2026 alle ore 00:58 CET · Correzione dello stato di verifica del fascicolo 2

- Rettificata la valutazione precedente: l'assenza di una voce riepilogativa nel CHANGELOG non significava che il confronto editoriale non fosse stato eseguito. Le sessioni di lavoro del 21 dicembre avevano già attestato il completamento editoriale degli articoli 1 e 2; i relativi commit confermano il completamento dei record e le correzioni delle pagine 34, 37 e 41 dell'articolo 2.
- L'articolo 1 era stato dichiarato completato con 10 sezioni native, 72 paragrafi e 27 didascalie. L'articolo 2 (*Miniature Giant*) era stato confrontato con la fonte HTML per testi, interviste, didascalie, biografia e crediti. Per l'articolo 3, i commit `b21437e`, `58d225d`, `cc8ab96` e `29a7e2a` documentano la traduzione integrale delle 12 sezioni native e delle didascalie; il commit `5bb0228` registra inoltre una revisione editoriale della pagina 59. L'utente conferma che i controlli editoriali dell'intero fascicolo sono conclusi.
- Corretto RD-02: non resta da ripetere l'audit editoriale; l'unico passaggio finale ancora da eseguire è la verifica umana/browser consolidata secondo RL-10. Il manifest rimane correttamente `in_progress` e `verified: false` fino a tale verifica.


## 22 dicembre 2026 alle ore 00:53 CET · Semplificazione delle regole documentali

- Ritirata RL-26 perché duplicava RL-17. Chiarita in RL-17 la distinzione: ROADMAP mantiene lo stato corrente; CHANGELOG registra solo modifiche effettive, motivazioni e conseguenze, senza ripetere schede, checklist o avanzamenti già leggibili nella roadmap.
- Nessun aggiornamento della ROADMAP: questa modifica riguarda esclusivamente la regola di documentazione.

## 22 dicembre 2026 alle ore 00:52 CET · Sincronizzazione obbligatoria tra ROADMAP e CHANGELOG

- Aggiunta RL-26 ad AGENTS.md: ogni cambiamento sostanziale di avanzamento o configurazione di un'attività in ROADMAP deve essere spiegato nel CHANGELOG nella stessa operazione e nello stesso commit. La registrazione deve chiarire motivo e conseguenze senza duplicare la scheda di lavoro.
- La valutazione iniziale si basava sulle sole voci riepilogative del CHANGELOG e non aveva considerato le conferme operative delle sessioni precedenti né l'intera sequenza dei commit di traduzione. La conclusione è stata successivamente rettificata nella voce del 00:58 CET: i controlli editoriali del fascicolo 2 risultano completati e resta soltanto la verifica umana/browser finale.
- Nessun avanzamento del fascicolo 2 è stato dichiarato né sono stati modificati ROADMAP o manifest in assenza di prove documentali sufficienti.

## 22 dicembre 2026 · 00:50 CET · Chiarimento del perimetro Reader View nella ROADMAP

- RD-09 ora separa la verifica del loader e dei collegamenti dalla raccolta delle fonti: lo switch è già confermato funzionante su tutti i 172 fascicoli e non resta un'attività aperta.
- Esplicitata la strategia per gruppi: fascicolo 4 già caricato e validato; fascicoli 5–10 in RD-04; issue 11–40 basati esclusivamente sul testo indicizzato esistente secondo RL-06; issue 41–172 con preparazione progressiva delle fonti in RD-08.
- RD-04 ristretto ai fascicoli 5–10: 13 file nativi ancora da caricare e validare (8 per 5–7 e 5 per 8–10). Nessuna modifica alle fonti o al codice applicativo.

## 22 dicembre 2026 · 00:43 CET · Allineamento della documentazione alle fonti locali e ai controlli attuali

- Aggiornato `README.md`: chiarita la priorità del ReadingView HTML locale del fork, il fallback all'URL originale esatto, il caricamento manuale delle fonti e la natura storica dei rapporti in `docs/`.
- Aggiornato `scripts/reader-view/README.md`: rimossa l'indicazione obsoleta secondo cui gli HTML nativi vengono caricati da Archive.org o dalla cartella locale selezionata; chiarita la sequenza locale-prima/fallback-originale.
- Precisato che `docs/VERIFICATION.json` è un rapporto storico ereditato dal progetto originale e non rappresenta una verifica browser corrente del fork.
- Confermato il perimetro operativo: il workflow Pages conserva il deploy e i soli controlli statici/unit test; nessun download automatico delle fonti, Playwright o audit browser è stato aggiunto.
- Nessun file applicativo, configurazione dei fascicoli 1–4, fonte nativa, traduzione o codice dello switch Page / Fit text / Reader view è stato modificato.

## 22 dicembre 2026 alle ore 00:36 CET · Ripristino della cronologia e formato temporale

- Ripristinata la cronologia storica precedente alla riorganizzazione del 21 dicembre, recuperandola dalla versione di CHANGELOG.md presente nel commit `cbd9f7cf77adac90d0300f070d69848cdd2e26f3`.
- Reintegrate le registrazioni successive documentate nei commit della repository, mantenendo distinti gli interventi e i relativi esiti.
- Corrette le date degli eventi registrati dopo le 23:00 UTC: in Italia erano già avvenuti il 22 dicembre. Le voci recenti riportano l'ora locale CET.
- Da questo aggiornamento, ogni nuova voce deve riportare data e ora locale Europe/Rome.

## 22 dicembre 2026 · 00:30 CET · Conferma dello switch su tutti i fascicoli

- L'utente ha verificato che lo switch Page / Fit text / Reader view è funzionante su tutti i fascicoli del catalogo.
- La conferma riguarda la presenza e il funzionamento dello switch; non equivale alla verifica del caricamento e della correttezza dei contenuti di ogni Reading View, che resta soggetta ai criteri RL-10 e allo stato del singolo fascicolo.
- Non intervenire sulla logica dello switch in assenza di una nuova anomalia riproducibile.

## 22 dicembre 2026 · 00:29 CET · Conferma definitiva del fascicolo 1

- Il fascicolo 1 è già stato confrontato con la fonte autorizzata: la traduzione italiana di tutti i contenuti editoriali e delle didascalie è completa al 100%.
- La verifica umana/browser consolidata era già stata eseguita e confermata dall'utente. Non va ripetuta né registrata come attività ancora da fare.
- Il manifest era già coerente sullo stato: issue 1 `status: completed`, `verified: true`, `completed_issues: 1`. I 56 identificatori in `translated_pages` corrispondono esattamente ai 56 record JSON presenti in `content/it/issues/1/pages/`.
- Correzione del metadato di destinazione nel manifest: `target_file` indicava il vecchio percorso inesistente `assets/data/search/it/text/{issue}.js`; i record attuali sono invece file per pagina in `content/it/issues/{issue}/pages/{page}.json`. Il percorso è stato uniformato nel campo per tutti i fascicoli, senza cambiare stati, copertura o contenuti delle traduzioni.
- Procedura di verifica: controlli statici e programmatici previsti da RL-13 durante il lavoro; una sola verifica umana/browser consolidata a fascicolo completo secondo RL-10. Per il fascicolo 1 entrambe le fasi sono già concluse. Non eseguire una nuova verifica umana.

## 22 dicembre 2026 · 00:26 CET · Conferma browser del ripristino dello switch e degli articoli del fascicolo 4

- **Conferma utente:** dopo il commit `4766c1282166a06813595871b9844e55e97d62e5`, lo switch Page / Fit text / Reader view è nuovamente visibile e funzionante; gli articoli del fascicolo 4 si caricano correttamente nel Reader View.
- **Causa tecnica dello switch assente:** il `SyntaxError: Missing catch or finally after try` in `assets/js/reading-view.js` impediva al browser di analizzare ed eseguire l'intero modulo condiviso. La correzione del blocco `try` aveva risolto il sorgente, ma il fascicolo 3 conservava il riferimento cache `complete3`; l'invalidazione a `complete5` ha forzato il caricamento dello script corretto.
- **Confronto con il progetto originale:** lo switch Page / Fit text / Reader view appartiene anche al Reader originale; non è una personalizzazione introdotta dal fork. Va mantenuta l'implementazione originale condivisa, senza ricostruire lo switch come componente nuovo.
- **Procedura fonti native:** il loader prova prima il file locale `issues/<n>/assets/<basename-di-source>`; solo se manca o non è raggiungibile usa il valore originale e non alterato di `source` in `issues/<n>/reading.js`. Byte length e CRC32 sono controllati contro `sourceBytes` e `sourceCrc`. I file vengono caricati manualmente; nessun recupero automatico o correzione di URL esterni.
- **Conseguenza operativa:** quando si modifica uno script condiviso, aggiornare il cache key soltanto negli indici interessati. Se lo switch manca, verificare prima gli errori di parsing JavaScript, quindi cache key e sequenza degli script; non cambiare arbitrariamente la logica di visibilità. La verifica positiva dei fascicoli 3 e 4 non equivale alla verifica di tutti i fascicoli 4–172.

## 22 dicembre 2026 · 00:22 CET · Invalidazione della cache Reader View per il fascicolo 3

- **Causa:** il fix del parser in `assets/js/reading-view.js` era già presente, ma `issues/3/index.html` continuava a richiamare lo script con il vecchio cache key `complete3`. Il browser poteva quindi riutilizzare la copia JavaScript precedente, che conteneva il `SyntaxError` e impediva la creazione dello switch.
- **Correzione:** aggiornato il riferimento del solo fascicolo 3 a `complete5`, così il browser richiede la versione corrente dello script condiviso.
- **Confronto upstream:** il modulo originale contiene la stessa inizializzazione dei controlli; la differenza rilevante nel fork è il loader delle traduzioni italiane. Non modificare la logica originale di visibilità dello switch senza una nuova causa riproducibile.

## 22 dicembre 2026 · 00:15 CET · Correzione del SyntaxError nel loader delle traduzioni

- **Causa verificata:** in `assets/js/reading-view.js`, `loadItalianTranslations()` apriva un blocco `try` senza `catch` o `finally`. Il parser JavaScript interrompeva l'intero file con `SyntaxError: Missing catch or finally after try`; di conseguenza lo switch Page / Fit text / Reader view non veniva mai creato in nessun fascicolo.
- **Correzione:** aggiunto il `catch` che azzera la Promise del manifest e rilancia l'errore. In caso di errore di caricamento, un tentativo successivo può ripartire senza lasciare in cache una Promise rifiutata.
- **Ambito:** script condiviso; non sono stati modificati i file dei singoli fascicoli. Questa è la causa concreta dell'assenza dello switch; la precedente ipotesi relativa a `CinefexReading` non era la diagnosi corretta.

## 22 dicembre 2026 · 00:09 CET · Ripristino dell'inizializzazione condivisa del Reader View

- **Problema:** un'integrazione opzionale per lo stato di lettura veniva inizializzata prima di pubblicare `window.CinefexReader`; se il modulo `CinefexReading` non era disponibile, l'eccezione interrompeva `reader.js` e il successivo `reading-view.js` non poteva creare lo switch.
- **Correzione:** pubblicata l'API del lettore prima dell'integrazione e resa quest'ultima condizionale alla presenza di `window.CinefexReading`. Il selettore Page / Fit text / Reader view non dipende più dal modulo opzionale di stato.
- **Ambito:** modifica allo script condiviso `assets/js/reader.js`, quindi valida per tutti i fascicoli. È un fix difensivo della sequenza di inizializzazione; il ripristino visivo nel browser resta da confermare.

## 22 dicembre 2026 · 00:01 CET · Reader View: fonti locali e rimozione dei controlli browser automatici

- **Decisione:** il file HTML caricato nel fork è la fonte primaria; l'URL originale già dichiarato in `reading.js` è il solo fallback. Nessun URL esterno viene corretto automaticamente e nessuna fonte viene scaricata in CI.
- **Loader:** `assets/js/reading-view.js` cerca prima `issues/<n>/assets/<filename>` e solo se non è disponibile tenta `article.source`. La verifica byte length/CRC32 continua a impedire l'uso di contenuti diversi da quelli dichiarati.
- **CI:** rimossi Playwright, Chromium, server HTTP di test, test browser globale e preparazione/download automatico delle fonti. Restano audit statico Reader View e test Python pertinenti.
- **Script rimossi:** `scripts/test-reader-browser.py`, `scripts/prepare-readingview-sources.py`, il relativo test di preparazione e il validatore di riconciliazione completa del CHANGELOG.
- **Cache:** aggiornato il riferimento a `reading-view.js` nei fascicoli dal 4 al 172; gli indici dei fascicoli 1–3 restano intatti perché verificati dall'utente.
- **Documentazione:** AGENTS definisce upload manuale, priorità locale, fallback originale e registro operativo sintetico. La ROADMAP non considera più Playwright o download automatici come criteri.

## 21 dicembre 2026 · 23:35 CET · Sincronizzazione manuale della cronologia e stato della verifica

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** registrare il commit che corregge il test di sicurezza e distinguere il fallimento del primo tentativo dal nuovo controllo ancora in corso.

**File e modifiche**
- CHANGELOG.md: registrati il commit 98b84865aa5eb77136431698986f79686b4ff46a e il run 50915448560, con la causa del fallimento e il successivo fix.
- AGENTS.md: precisata la copertura obbligatoria dei test di regressione del preparatore.
- ROADMAP.md: aggiornato il criterio tecnico di RD-09 senza dichiarare completato il ripristino.

**GitHub Actions:** il run [50915569507](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915569507) è `in_progress` all'ultima consultazione. CHANGELOG e audit statico sono superati; la preparazione delle fonti native è in corso. Test browser e deploy non sono ancora iniziati.

## 21 dicembre 2026 · 23:35 CET · Aggiornamento documentale della pipeline Pages

**Data:** 21 dicembre 2026  
**Perché:** sincronizzare manualmente la cronologia e lo stato osservato della pipeline senza interrompere il run Pages in corso.

**File e modifiche**
- AGENTS.md: aggiunta la copertura test di regressione per il parsing sicuro dei percorsi ZIP.
- ROADMAP.md: precisato che preparazione, test browser e deploy restano da completare.
- CHANGELOG.md: registrati i commit 98b84865aa5eb77136431698986f79686b4ff46a e 16a1ad015507b310e95342844e8eebe1834cc207, con gli esiti CI osservati.

**Controlli:** consultati commit e run GitHub. Aggiornamento esclusivamente documentale con [skip ci]; il run 50915569507 prosegue sul commit applicativo precedente.

## 21 dicembre 2026 · 23:33 CET · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** correggere il controllo di sicurezza che, nella prima implementazione del parsing degli URL ZIP, non riconosceva un singolo backslash codificato nel nome. Il primo test CI ha individuato la regressione prima del recupero delle fonti.

**File e modifiche**
- scripts/prepare-readingview-sources.py: controllo del backslash reso esplicito tramite il carattere `chr(92)`, così da rifiutare anche un singolo separatore Windows.
- AGENTS.md: chiarito che i nomi non sicuri includono un singolo backslash e che i casi devono avere test di regressione.
- ROADMAP.md: mantenuta aperta RD-09 e precisato che la preparazione, il browser test e la pubblicazione devono ancora concludersi.
- CHANGELOG.md: registrati il commit precedente e il risultato della prima esecuzione CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) è terminato con `failure`: CHANGELOG e audit statico erano superati, ma uno dei 10 test unitari falliva perché il controllo del backslash non riconosceva un singolo carattere. La correzione è stata introdotta in questo commit.

## 21 dicembre 2026 · 23:32 CET · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 98b84865aa5eb77136431698986f79686b4ff46a  
**Perché:** il primo fix per i percorsi ZIP decodificava correttamente i separatori %2F, ma il controllo di sicurezza del nome manteneva un confronto troppo restrittivo e non intercettava un singolo backslash codificato. La correzione rende esplicito il controllo del carattere separatore Windows.

**File e modifiche**
- scripts/prepare-readingview-sources.py: corretto il controllo dei backslash nel nome HTML, mantenendo la decodifica dell'intero percorso prima dell'estrazione del basename.
- scripts/reader-view/test_source_preparation.py: il test di regressione copre un backslash codificato nel nome.
- AGENTS.md: precisato che anche un singolo backslash rende non sicuro il nome.
- ROADMAP.md: specificato che i casi di codifica e i separatori non sicuri hanno copertura unitaria.
- CHANGELOG.md: registrati il commit precedente, il fix e lo stato osservato della relativa CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) risultava `failure` al momento della sincronizzazione; il suo esito sarà aggiornato dopo la conclusione.

## 21 dicembre 2026 · 23:05 CET · Sincronizzazione della registrazione del caricamento locale

**Commit:** 93e25eb30415c2621abf89c206d177f8a24b689b  
**Perché:** completare la registrazione del commit che aveva introdotto il caricamento locale delle fonti native e aggiornare lo stato effettivo della pipeline Pages. La sincronizzazione precedente aveva duplicato la voce del commit 3d20001; le due osservazioni dello stesso run sono ora consolidate nel suo esito finale.

**File e modifiche**
- CHANGELOG.md: registrato il commit fbe83f0124bcae7a39019e7658f4ed3814077089 con il risultato reale della pipeline; eliminata la seconda voce duplicata di 3d20001 e mantenuta la sua informazione finale.
- CHANGELOG.md: aggiunta questa voce distinta per la sincronizzazione documentale.

**GitHub Actions:** il run [50910257966](https://github.com/espdav/cinefex-reader-ita/actions/runs/50910257966) si è concluso con `failure`. I controlli CHANGELOG e Reader View statico e i 6 test Python sono riusciti; la preparazione delle fonti si è fermata su 10 URL ZIP degli issue 41–44, nei quali il percorso interno HTML contiene separatori codificati `%2F`. Sono state validate 495 fonti, di cui 487 scaricate. I test browser e il deploy sono stati saltati.

## Cronologia precedente

- **2026-12-21:** The two issue-2 native Reading View files are tracked locally at `issues/2/assets/1.ReadingView.html` and `issues/2/assets/2.ReadingView.html`; their byte lengths and CRC32 match the fingerprints in this fork's `issues/2/reading.js`. No third-party repository may be consulted for further source discovery. Next: inventory only the native sources present in this fork and proceed within the article scope defined by its own `issues/2/reading.js`.

- **2026-12-21:** Standardized the mandatory pre-translation Reading View discovery procedure in Section 2A. Rechecked issue 2 across both fork branches and both upstream branches using complete recursive Git trees, and queried GitHub path history for the two expected filenames: neither native HTML file is tracked or has path history in those repositories. `issues/2/reading.js` supplies the exact article titles/authors, expected filenames, byte lengths, and CRC32 values, but its source URLs point to prohibited Archive.org content; no download was attempted. The 72 `issues/2/pages/*.html` files are image wrappers, not editorial sources. Issue 2 remains blocked and unverified. Next: use the standardized discovery checklist for every issue and resume issue 2 only when both native HTML sources are available through an allowed source.


- **2026-12-21:** Added a shared translation-status badge to the home issue catalogue, the Esplora title cards, and both grouped-issue and individual-page results in Cerca. Bumped the affected CSS/JS asset versions so browsers do not retain cached pre-badge files. The badge reads `Non Tradotto` for every issue that is not both completed and verified; completed/verified issues display no badge. Status is read from `content/it/manifest.json`, so the UI stays synchronized with translation progress. Rechecked issue 2 source availability in the current tree and Git history: no native Reading View HTML is present, so its two legacy draft records remain uncertified. Next: resume issue 2 only if its authoritative HTML source is supplied or found; otherwise identify the next issue with native Reading View HTML.

- **2026-12-21:** Completed the translation-record coverage and source inventory pass for *Into the V’ger Maw with Douglas Trumbull*: all 24 translatable native page sections have Italian records, while page 5 is image-only. Checked the caption-only pages and the source/Italian paragraph and caption inventories on pages 14–18 and 29–33; page 31 includes its opening effects descriptions, interview, and four captions. Identified a Reader View ordering issue: translated prose was emitted before all figures, moving image groups away from their positions among the source paragraphs. Updated `reader-content.js` to interleave translated paragraphs and original figures in native source order, preserving captions inside figures and original image assets. This code change is not yet browser-verified. Issue 1 remains `in_progress`, `verified:false`, because article 2 and final Reader View checks remain. Next: run browser regression on article 1, then finish article 2 Reader View verification.

- **2026-12-21:** Completed another source-to-Italian pass on the first article's ending and found a further omission on source page 31: the two opening editorial paragraphs describing the transcendence animation and the laser-scanned exterior wormhole were absent from the Italian prose, although the later interview was present. Added both paragraphs before the existing interview text, preserving the four caption entries and their figure order. Rechecked page 29's four caption entries, page 32's opening question and interview, and page 33's closing credit against native HTML; their content is represented. Earlier checks of pages 4, 6–12, and 14–18 found no definite additional omission in this pass. Issue 1 remains `in_progress`, `verified:false`; full sentence-level review of every first-article paragraph/caption and browser Reader View regression remain outstanding. Next: continue the audit of pages 19–28 and verify the actual rendered reader, including page 31 captions.

- **2026-12-21:** Continued sentence-level comparison of first-article pages 19–28 against the native Reading View HTML. On page 19, corrected `one frame fit right in front of the other`: in context it describes the physical model sections overlapping, not a camera shot, so the Italian now reads `un elemento si inserisse perfettamente davanti all’altro`. Reviewed the current Italian text and caption records for pages 20, 22–24, 26–28; no additional definite omission was established in this pass. Coverage and manifest are unchanged. Next: continue sentence-level source comparison on the remaining first-article pages, then run real Reader View regression checks for header, text, and caption placement. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Fixed first-article header translation lookup in `reader-content.js`. Its source HTML begins with an image-only page 5 before the title on page 4, so looking up the header by `article.refs[0]` incorrectly searched translation page 5. The renderer now resolves the page number containing the native `<articleTitle>` and uses that record's translated `heading`/`byline`. JavaScript syntax check passed. Next: verify Reader View behavior and finish editorial review; no browser test is claimed.

- **2026-12-21:** Localized the first article's Reader View header in page 4's Italian record: `Nelle fauci di V’ger con Douglas Trumbull` and `Intervista di Don Shay`. The native Reader View renderer already supports translated `heading` and `byline` fields, added earlier for article 2; this change supplies the missing article 1 values without duplicating them in the body translation. Next: verify the header and caption placement in Reader View and continue the semantic audit. Issue 1 remains in progress and unverified.

- **2026-12-21:** Reconciled the page inventory against all 25 native `<page>` elements in the first article. Removed orphan records 017, 021, and 025 and their manifest entries: the source has no page elements with those numbers, and their caption text duplicates captions already present under source pages 016, 020, and 024 (which contain images labelled p17, p21, and p25). Issue 1 manifest coverage is now 56 IDs: 24 valid first-article source pages plus 32 second-article source pages. Page 5 remains image-only and its legacy OCR-derived record stays excluded. No translated source content was lost; duplicate caption arrays are removed only after confirming the corresponding captions remain under their actual source page records. Next: finish semantic comparison and Reader View tests; issue 1 remains in progress and unverified.

- **2026-12-21:** Normalized first-article page 11 to `full_page_translation` (8/8 source paragraphs) and page 33 to `full_page_translation` (closing copyright and special-effects photography credit). Localized the film title in the page 33 credit as `Star Trek – Il film`. No manifest coverage change.

- **2026-12-21:** Normalized first-article pages 9 and 10 to `caption_translation` after confirming the native source contains no editorial paragraphs and has two and one caption blocks respectively; the Italian arrays match those counts. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 27 and 28 after comparing the source inventories: page 27 has 10/10 editorial paragraphs and page 28 has 7/7. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 23 and 24 after checking the native source inventories: page 23 has 13/13 editorial paragraphs; page 24 has 4/4 paragraphs and 4/4 captions. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reviewed first-article page 19's ten-paragraph translation against the native source, refined `front snoot of a mini-mole` to `cono frontale di un Mini-Mole`, and normalized the record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Refined first-article page 20 caption 4 against the native source: clarified that the electronic shutter records up to two hundred progressively shifted images on one negative. Confirmed page 20 has seven editorial paragraphs and four captions, all represented in Italian, and normalized its record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Found and corrected a major omission in the first article. Native source page 31 contains four editorial paragraphs following its four caption groups; the Italian record previously contained only the captions. Translated all four paragraphs in full, retained the four captions, and changed the record to `full_page_translation`. This page includes the interview explanation of the proposed slit-scan warp-drive effect and why the technique was abandoned. No manifest coverage change: page 31 was already indexed. Page 20 has also been normalized to `full_page_translation`; caption 4 now more clearly describes the progressively shifted exposures. Page 19 has also been normalized to `full_page_translation`, with the lighting term `front snoot` rendered as `cono frontale`. Pages 23 and 24 have now also been normalized to `full_page_translation` after matching their 13 and 4 source paragraphs respectively. Pages 27 and 28 have now also been normalized to `full_page_translation` after matching their 10 and 7 source paragraphs respectively. Pages 9 and 10 are confirmed caption-only and now carry `caption_translation`; their two and one caption blocks respectively are represented in Italian. Page 11's eight prose paragraphs and page 33's closing photography/copyright credit are now marked `full_page_translation`; page 33's film title is localized as `Star Trek – Il film`. Next: continue semantic review of remaining first-article pages and test Reader View. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Continued review of the final article section. Compared the Italian prose structure on pages 19, 20, 23, 24, 27, and 28 with the source inventory; their paragraph counts align (10, 7, 13, 4, 10, and 7 respectively). Confirmed page 22's three captions and page 26's single caption are the only content on those source pages and normalized both records to `caption_translation`. Pages 20 and 24 retain their four captions each; page 32's restored opening question brings its prose to 11 blocks, matching the source, alongside two captions. Page 33 contains the closing copyright/photography credit. This is a structural and editorial pass, not yet final sentence-by-sentence certification of every page or a browser-rendered Reader View test. Next: continue source-level sentence and caption comparison for pages 19–28, then verify pages 32–33 in the reader.

- **2026-12-21:** Checked source-page paragraph and caption counts across the remaining first-article section (pages 19, 20, 22–24, 26–28, 32, and 33). Found a missing opening interviewer question on source page 32 (`With your motion control system?`), which had been omitted while the answer and remaining interview were present. Restored the question at the start of page 32's Italian translation and set the record to `full_page_translation`; its two caption entries remain present. The other inspected records have matching prose/caption counts, but their final semantic review is still pending. Next: continue sentence-level checks on pages 19–28 and verify the end matter on pages 32–33. Issue 1 remains in progress and unverified.

- **2026-12-21:** Audited the next first-article section against native HTML. Page 15's thirteen editorial paragraphs are represented in Italian; page 16's three prose paragraphs and four caption entries match the source (the caption groups include images labelled p16 and p17 within the same source page element); page 18 is caption-only and its single caption is translated. Normalized page 15 and 16 to `full_page_translation` and page 18 to `caption_translation`. Next: continue with source pages 19–28 and 32–33, checking text and caption-to-image order. Issue 1 remains in progress and unverified.

- **2026-12-21:** Continued the first-article audit against native source HTML. Reviewed the Italian prose on source pages 4, 6, 7, and 8 against the corresponding source paragraphs; all content is represented (some long source paragraphs are intentionally split into shorter Italian paragraphs). Confirmed page 4's nine source paragraphs, page 6's five, page 8's ten, and page 7's full nine-paragraph content despite its eleven Italian paragraph blocks. Corrected the repeated title punctuation to `Star Trek – Il film` and normalized these four records to `full_page_translation`. Together with the preceding page-boundary audit, source pages 12, 14, 29, and 31 have also been reconciled for caption placement/status. Next: continue the article audit with pages 15, 16, 18–28, and 32–33; issue 1 remains in progress and unverified.

- **2026-12-21:** Began the source audit of *Into the V’ger Maw with Douglas Trumbull*. The native HTML contains 25 page elements and no page-num 13 or 30. Source page 5 contains only an image group with no caption or editorial text. The three captions referring to printed page 13 and the interview continuation are inside the native page 12 element; the two captions referring to printed page 30 are inside native page 31, before its two page-31 captions. Existing Italian records 012, 029, and 031 already carry these source contents; no invented 013/030 records are appropriate. Normalized translation statuses for 012 (`full_page_translation`) and caption-only records 014, 029, 031 (`caption_translation`). Next: audit the remaining prose and figure/caption mappings across all native page elements; issue 1 remains in progress and unverified.

- **2026-12-21:** Completed the final content audit of *Creating an Alien Ambience*: all 32 native `<page>` sections (34–71, excluding absent page tags) have corresponding Italian records; prose paragraph counts and boundaries match source, all 50 caption blocks are translated in order, and page 71 includes the closing credits located outside its final page element. Cross-checked the caption text against the source for all caption-bearing pages and reviewed prose page-by-page across the article. The audit exposed one Reader View presentation issue on page 34: the article title and byline were also being repeated as body text while the header remained English. Added optional translated `heading`/`byline` support to the native Reader View header and moved the page 34 byline into its dedicated JSON field, leaving the page translation body empty. The page-by-page structural audit confirms 32/32 prose paragraph counts (including the expected additional closing-credit paragraph on page 71) and 50/50 caption entries. Next: run package and Reader View regression checks, then resume the first article's unresolved pages (5, 13, 30). Issue 1 remains `in_progress`, `verified:false` because the first article is not yet fully audited.

- **2026-12-21:** Completed a structural and caption-to-source audit across all 32 native page sections of *Creating an Alien Ambience* (source page numbers 34–71, excluding numbers with no `<page>` section). Every source prose paragraph has a corresponding Italian paragraph; page 71 additionally includes the closing publication credits outside the final page element. All source caption blocks match the Italian caption arrays in count and order, including caption-only pages, and the original figure placement is retained by the reader renderer. Refined page 60 caption 1: `sospeso con un’imbracatura a fili` → `sospeso a un sistema di cavi`, more faithfully reflecting the source’s wire rig. This establishes coverage and caption mapping, not a claim that every sentence has received a final stylistic proofread. Next: perform final editorial pass on the article and test the rendered Reader View before changing any completion/verification status.

- **2026-12-21:** Audited all three caption blocks on source page 42 directly against the native Reading View HTML and confirmed their order and image association. Corrected the grammatical typo `fu sceluto` → `fu scelto` in the first caption. No coverage change; manifest remains unchanged. Continue semantic prose/caption audit across pages 34–50, then remaining page ranges.

- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared all nine prose paragraphs on source page 56 with the Italian record; paragraph sequence and coverage match. Corrected a grammatical agreement error in the facehugger finger passage (`uno dei dita` → `una delle dita`). The page remains `full_page_translation`; this is an editorial correction, not a coverage change. Next: continue the semantic audit of the remaining second-article pages and verify every caption against its figure.

- **2026-12-21:** Corrected two substantive omissions in *Creating an Alien Ambience* using the native Reading View HTML. Page 51 had ten source paragraphs but only nine Italian paragraph blocks because two adjacent source paragraphs had been merged; restored the original paragraph boundary. Page 52 had five source editorial paragraphs absent from its Italian record; translated all five and retained its four existing captions in their original caption array. Programmatic comparison confirms page 51: 10/10 prose paragraphs, 0/0 captions; page 52: 5/5 prose paragraphs, 4/4 captions. Both records are now `full_page_translation`; issue 1 remains `in_progress`, `verified:false`, and its manifest page list already contained 51 and 52. Next: continue auditing the remaining pages of the second article and verify figure-caption placement in Reader View.


- **2026-12-21:** Extended the page-by-page audit of *Creating an Alien Ambience*: pages 57, 58, and 62 are caption-only and their 3, 1, and 3 captions respectively match the native HTML in order; page 60 has six editorial paragraphs and four captions, all represented in the Italian JSON. Together with the previous audit, pages 55, 56, 57, 58, 60, 62, 67, 68, and 71 have now been structurally checked against native source paragraph/caption counts. This is a structural and text-alignment check, not final issue verification. Next: continue auditing the remaining pages and inspect all caption-to-figure mappings in the reader.


- **2026-12-21:** Audited the second article's native source pages 55 and 56 against their Italian records. Both contain nine source paragraphs and nine corresponding Italian paragraphs; neither has caption-bearing image groups. Paragraph order and page boundaries align. Removed obsolete unpadded draft duplicates `39.json`–`45.json`: each was marked partial and superseded by its canonical padded page record (039–045), which is already present in the manifest. Updated the repository inventory; the article remains in progress and unverified. Next: continue the source-to-translation audit for the remaining article pages, including captions and end matter.


- **2026-12-21:** Reconciled the issue 1 page-file inventory after removing the invalid `061.json`: 67 JSON files remain, including the seven unpadded legacy duplicates and `005.json`, which still require inspection against the source before cleanup.


- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared pages 67, 68, and 71 paragraph-by-paragraph and caption-by-caption against `issues/1/assets/2.ReadingView.html`; all five captions on 67, four on 68, and four on 71 are represented in order. Added the article's closing photography/reproduction acknowledgements to page 71, which were outside the final `<page>` element in the source HTML and absent from the translation record. The article remains in progress and unverified. Next: continue auditing the remaining source pages and reconcile the legacy unpadded page JSON files before any completion claim.


- **2026-12-21:** Corrected a page-boundary mapping error in *Creating an Alien Ambience*: the editorial text stored under page 061 belongs to native source page 060 (the HTML has no page-num 61). Merged the complete prose into 060 alongside its four captions, removed the invalid 061 record and manifest reference. The article remains in progress and unverified. Next: continue source-to-JSON audit of the remaining pages and reconcile legacy files.


- **2026-12-21:** Ripresa la revisione del secondo articolo, *Creating an Alien Ambience*, direttamente dal Reading View HTML nativo. Rifinita la pagina sorgente 40: resi più naturali e precisi i riferimenti al reparto effetti speciali e ai direttori artistici. La pagina resta `full_page_translation`; l’articolo e il fascicolo restano non verificati. Prossima azione: continuare il confronto pagina per pagina tra HTML nativo e JSON italiani, verificando soprattutto completezza editoriale e corrispondenza delle didascalie.

- **2026-12-21:** Removed the obsolete `content/TRANSLATION_STATUS.md` pointer file. `AGENTS.md` remains the sole human-readable progress and handoff document; `content/it/manifest.json` remains the machine-readable tracker.

- **2026-12-21:** Added this mandatory per-commit status and handoff contract. Reorganized the repository overview in `README.md` so it documents application architecture and usage rather than translation progress. No editorial translations were added in this documentation change.

- **22 dicembre 2026 alle ore 01:56 CET:** Allineata l'evidenziazione degli snippet nel solo percorso italiano. La ricerca italiana ora individua i termini nei token normalizzati dell'indice e li evidenzia sugli intervalli del testo originale, evitando mancate evidenziazioni dovute ad accenti e apostrofi. Il percorso inglese e il generatore degli indici non sono stati modificati. La verifica interattiva nel sito e la valutazione delle diverse strategie di caricamento restano aperte.

## 23 dicembre 2026 alle ore 05:11 CET · Verificata la visualizzazione delle immagini dalla cartella locale

Nel prototipo RD-13 issue 1 su PC, con cartella locale collegata e Prefetch/Download globale disattivati, l'utente ha aperto una pagina con più immagini e ha confermato che tutte vengono visualizzate correttamente. La prova attesta la lettura degli asset presenti nella cartella nel caso osservato; non verifica pagine miste, inattività RD-13 tramite diagnostica, riapertura del Reader, transizioni durante trasferimento, multi-scheda o Android. Le 10 risorse RD-13 già scaricate restano conservate; la cache non è stata cancellata.

## 23 dicembre 2026 alle ore 05:07 CET · Aggiunta la simulazione deterministica del fallback Archive.org

Aggiunto in `diagnostics/rd13/tests/local-gate.test.cjs` un test che esegue il resolver effettivo della cartella locale in isolamento, simulando una risorsa assente dall'indice. Sia con cartella `connected` sia con `needsPermission`, la lettura locale viene tentata, il resolver restituisce `null` e `rd13Blob` non viene invocato; il chiamante mantiene il ramo diretto `im.src=url` verso l'URL originale Archive.org. Il test è stato eseguito in un harness V8 isolato: 2/2 casi superati; sintassi del file test verificata. `assets/js/local-source.js` è rimasto invariato (SHA invariato `0f589df1a604b2ac7f552d7b873d6cc3c3ea4e03`). Nessuna cartella reale è stata modificata e nessun test browser è stato eseguito. La verifica non attesta il rendering visivo nel Reader; restano aperte le prove end-to-end browser, multi-scheda e pagine miste.

## 23 dicembre 2026 alle ore 05:02 CET · Registrata la prima osservazione manuale con cartella locale

Nel prototipo RD-13 issue 1 su PC, l'utente ha collegato una cartella locale dopo che il download era avanzato rapidamente: i contatori mostravano 10 risorse globali completate e verificate (1,77 MiB), zero errori e zero interruzioni nella colonna globale; la colonna Prefetch mostrava un trasferimento interrotto. L'utente non è riuscito a selezionare la cartella durante il trasferimento globale attivo e riferisce che il comportamento generale sembra corretto. La cartella risulta collegata e RD-13 deve restare inattivo. L'osservazione è positiva ma non prova l'abort di un trasferimento globale attivo. Restano da verificare il fallback diretto Archive.org per risorse mancanti/pagine miste e le altre prove end-to-end con cartella locale.

## 23 dicembre 2026 alle ore 04:54 CET · Corretto un'asserzione del test d'integrazione RD-13

La suite deterministica eseguita nell'harness V8 ha individuato un'asserzione troppo rigida sul CSS del pulsante «Cancella cache»: il runtime include un punto e virgola finale valido. Il test ora accetta entrambe le forme equivalenti. Nessuna modifica al runtime.

## 23 dicembre 2026 alle ore 04:52 CET · Corretto il test della spaziatura RD-13

La prima sostituzione aveva lasciato nel test di integrazione il valore precedente di 14 px. Corretta l'asserzione a 4 px e ricontrollata la coerenza con il CSS runtime; nessuna modifica al comportamento oltre alla spaziatura già registrata.

## 23 dicembre 2026 alle ore 04:52 CET · Avvicinato il separatore alla riga Diagnostica download

Ridotto da 14 a 4 px il margine superiore della riga «Risorse già scaricate», mantenendo invariati il bordo superiore e gli 8 px interni sotto il separatore: la distanza tra «Diagnostica download» e la linea ora è allineata alla spaziatura compatta del separatore precedente. Aggiornata l'asserzione CSS e la cache key a `rd13-pilot-14`.

## 23 dicembre 2026 alle ore 04:48 CET · Rifinita la spaziatura dei controlli RD-13

La precedente correzione agiva soltanto sul margine inferiore dei pulsanti e non neutralizzava i margini verticali predefiniti del testo di stato e dei comandi; per questo la distanza percepita non cambiava. Ora i margini interni del gruppo globale sono espliciti e compatti (4 px), mentre il blocco del budget riceve 8 px di spazio superiore per separare «Limite download» dal controllo precedente. Aggiornati i test CSS e la cache key a `rd13-pilot-13`.

## 23 dicembre 2026 alle ore 04:44 CET · Ridotto lo spazio prima della diagnostica RD-13

Azzerato il margine inferiore dei comandi del download globale, che aggiungeva spazio non presente tra le altre righe di controllo e la voce «Diagnostica download». Il margine resta invariato sopra i comandi; aggiunta una regressione CSS e aggiornata la cache key a `rd13-pilot-12`.

## 23 dicembre 2026 alle ore 04:41 CET · Eliminata la doppia linea a diagnostica chiusa

La linea inferiore del controllo «Download diagnostics»/«Diagnostica download» viene rimossa in modo permanente quando è seguito dal pannello diagnostico, non soltanto mentre il pannello è aperto. La riga «Risorse già scaricate» mantiene la propria linea superiore, quindi resta un unico separatore sia a pannello aperto sia chiuso. Aggiornati test di regressione e cache key a `rd13-pilot-11`; nessuna modifica al downloader, alla sezione File locali o al percorso video.


## 23 dicembre 2026 alle ore 04:39 CET · Aggiornato il gate di verifica RD-13 dopo il deploy 1429

Il run Pages 1429 (`51239370185`) sul commit `53070aef073cff57bad9aa866a16d973b3c67dd9` è riuscito in tutti i nove step, incluso Deploy. La validazione end-to-end resta aperta in inglese e italiano. L'utente usa un account ChatGPT gratuito senza Computer Use: le prove nel Reader reale devono essere eseguite dall'utente nel proprio browser; l'assistente prepara istruzioni e analizza le evidenze, senza fingere controllo browser né introdurre Playwright. Durante la revisione è stata individuata un'asserzione obsoleta nella suite di integrazione che richiedeva `rd13-pilot-9` nell'indice issue 1; aggiornata a `rd13-pilot-10` per allinearla a loader e pagina effettivi. La suite Node completa non è stata eseguita.

## 23 dicembre 2026 alle ore 04:37 CET · Separata stabilmente la riga delle risorse scaricate

La riga «Risorse già scaricate» mantiene ora il bordo superiore anche quando «Diagnostica download» è aperta. Il contenuto della riga, la barra di progresso e il comando di pulizia sono distanziati leggermente dal separatore tramite margine e padding superiori. Aggiunta un'asserzione CSS di regressione e aggiornata la cache key a rd13-pilot-10; nessuna modifica al comportamento del downloader o alla sezione File locali.

## 23 dicembre 2026 alle ore 04:34 CET · Pubblicato il prototipo RD-13 localizzato

Il run Pages 1427 (`51238734498`) ha completato con successo tutti i passaggi, incluso Deploy, sul commit con cache key `rd13-pilot-9`. Eseguiti controlli V8 di sintassi su runtime, loader, gate, coordinamento, test e resolver; controlli statici confermano il gate locale, il fallback remoto diretto, il trasferimento singolo con commit atomico, la presenza delle stringhe EN/IT e l'assenza di integrazioni nel percorso video. La suite Node completa e le prove browser end-to-end non sono state eseguite: l'ambiente di lavoro non espone un browser interattivo per pilotare il Reader. Restano da svolgere in EN e IT le prove su collegamento cartella durante trasferimento, multi-scheda e pagine con risorse miste; non dichiarare RD-13 verificato finché non sono state eseguite.

## 23 dicembre 2026 alle ore 04:33 CET · Rifinito il conteggio localizzato RD-13

Il conteggio delle risorse già scaricate ora usa anche il sostantivo corretto in inglese («resources») invece di lasciare «risorse» nella modalità EN. Aggiornata la cache key a `rd13-pilot-9` e aggiunta l'asserzione di regressione corrispondente. Nessuna modifica al resolver, allo scheduler o alla sezione File locali.

## 23 dicembre 2026 alle ore 04:32 CET · Localizzata la UI RD-13 e ampliata la verifica multilingue

La UI cache del prototipo issue 1 ora seleziona l'inglese o l'italiano usando la preferenza condivisa `cinefex-language`. Sono localizzati controlli, diagnostica, stati, messaggi di errore e conferma «Cancella cache»; il comportamento e la sezione File locali restano invariati. Aggiunti test statici per entrambe le serie di stringhe e aggiornata la cache key a `rd13-pilot-8`. La ROADMAP richiede ora di eseguire le prove end-to-end sia in EN sia in IT. Il deploy Pages del run 1420 è riuscito in tutti gli step, incluso Deploy; non è stata però eseguita una sessione browser interattiva, quindi le prove funzionali restano aperte.

## 23 dicembre 2026 alle ore 04:28 CET · Rifinita la diagnostica e dimensionato il comando di pulizia RD-13

La riga «Diagnostica download» ora perde il bordo inferiore quando il pannello è aperto; il contenuto diagnostico ha più respiro prima di «Risorse già scaricate» e il testo esplicativo è riallineato più in alto. «Cancella cache» usa font e padding dei pulsanti «Controlla di nuovo la cartella» e «Usa Archive.org». Aggiornata la cache key del runtime e aggiunto un test di regressione CSS. La diagnosi del deploy precedente ha individuato un errore temporaneo nella lettura dei metadati dell'artefatto Pages: l'upload `github-pages` risultava completato, ma `actions/deploy-pages` ha ricevuto zero artefatti. Non risultano errori nei passaggi di build o upload; il deploy va ritentato senza modificare la configurazione sulla base di questa evidenza.

## 23 dicembre 2026 alle ore 04:25 CET · Invalidata la cache del loader RD-13

Aggiornata anche la query del `reader-cache-loader.js` nell'indice dell'issue 1, così il browser carica la versione che include il nuovo modulo di gate. Aggiunta un'asserzione di regressione sull'allineamento della cache key tra indice e loader.

## 23 dicembre 2026 alle ore 04:24 CET · Resa interrompibile anche l'eviction durante il collegamento della cartella

La verifica della transizione ha evidenziato che un'eviction IndexedDB già avviata poteva completarsi dopo la selezione della cartella locale. Il runtime ora conserva il riferimento alla transazione LRU attiva e la abortisce insieme al trasferimento quando la cartella diventa attiva; il percorso di trasferimento ricontrolla il gate anche dopo la conclusione dell'eviction, mentre il trim autonomo non aggiorna lo stato dopo il cambio di modalità. Estesi i test deterministici per coprire l'annullamento dell'eviction in corso. Nessuna modifica al sistema File locali.

## 23 dicembre 2026 alle ore 04:22 CET · Rafforzato e testato il gate File locali di RD-13

Aggiunto `diagnostics/rd13/local-gate-core.js` e collegato al loader del prototipo. Il runtime ora verifica il gate prima di lookup asset, promozione della coda, fetch, eviction e commit, ripetendolo dopo le attese che precedono operazioni distruttive. La selezione della cartella interrompe il trasferimento attivo senza scrivere metadati di sessione RD-13; anche gli aggiornamenti di sessione sono rifiutati mentre la modalità locale è attiva. Aggiunti sette casi deterministici per cartella collegata, permessi pendenti, modalità remota, effetti collaterali, fallback Archive.org e transizione prima del commit. `assets/js/local-source.js`, `reader-info.js`, i controlli File locali e il percorso video restano invariati. I test unitari del gate sono stati eseguiti nel controllo V8 disponibile; il runner Node nativo e le prove browser restano non eseguiti. La validazione end-to-end locale e multi-scheda rimane aperta.

## 23 dicembre 2026 alle ore 04:18 CET · Semplificata l'apertura della diagnostica RD-13

La diagnostica download non usa più un accordion: è una sezione `div` nascosta inizialmente e mostrata soltanto attivando il checkbox «Diagnostica download», allineato a destra come i toggle Prefetch e Download globale. Uniformati allineamento verticale e spaziatura delle righe interne. Aggiunto un controllo automatico sul markup e sul comportamento di apertura; nessuna modifica al conteggio o alla raccolta dei dati diagnostici.

## 23 dicembre 2026 alle ore 04:15 CET · Eseguita la suite automatica RD-13 aggiornata

Eseguiti tutti i sette file di test RD-13 presenti su main: 62/62 casi superati in un harness V8 che fornisce polyfill minimi per le API Node mancanti. Il runner `node --test` nativo non è stato eseguito: il clone del repository nel checkout locale è fallito per errore DNS. Verificata anche la sintassi dei moduli cache, scheduler, storage, trasferimento, coordinamento, diagnostica e loader. Gli SHA dei moduli `assets/js/local-source.js`, `assets/js/remote-media.js` e `assets/js/reader-info.js` coincidono con quelli già verificati, quindi questi file restano invariati. La suite contiene controlli statici sul gate locale `connected/needsPermission`, ma non simula ancora tutti gli effetti collaterali del runtime: le prove comportamentali complete con cartella collegata e permessi pendenti restano aperte. Nessuna modifica applicativa o test browser eseguiti.

## 23 dicembre 2026 alle ore 04:11 CET · Riallineata la roadmap RD-13 alla validazione del prototipo reale

La scheda RD-13 distingueva ancora fasi di integrazione già realizzate da verifiche non eseguite e descriveva come «verificato» il gate locale sulla sola base del codice. La roadmap ora registra il prototipo Reader issue 1, le impostazioni reali, il coordinamento multi-scheda e la diagnostica come implementati, ma mantiene esplicitamente aperta la validazione end-to-end. Il precedente risultato 58/58 è qualificato come esecuzione storica: i test aggiunti successivamente non sono ancora stati inclusi in una nuova esecuzione completa. Sostituite le fasi obsolete con una matrice di prove distinte per Archive.org, cartella locale collegata, permessi pendenti, transizioni durante trasferimento, multi-scheda, cancellazione, rollback e verifica Android RL-30. Nessun codice applicativo o comportamento del Reader è stato modificato.

## 23 dicembre 2026 alle ore 04:03 CET · Aggiunta diagnostica separata per Prefetch e download globale

Il prototipo issue 1 espone ora, in un dettaglio chiuso per impostazione iniziale, contatori distinti per la coda prioritaria e quella globale: richieste accodate, selezioni, trasferimenti avviati, risorse già presenti, completamenti verificati, byte verificati, interruzioni, errori e richieste prioritarie condivise con un trasferimento globale già attivo. I contatori sono salvati nelle preferenze isolate del prototipo, sopravvivono ai ricaricamenti e vengono azzerati da «Cancella cache». Aggiunto un modulo puro con test dedicati; aggiornate le cache key del loader. Nessuna modifica a File locali, resolver media o percorso video. La verifica browser e i tre scenari end-to-end restano da eseguire.

## 23 dicembre 2026 alle ore 03:54 CET · Reso esplicito il consenso al prefetch

Il prototipo avviava la coda on-demand all'apertura perché il valore predefinito della preferenza `prefetch` era `1`. Il default è ora `0` sia all'inizializzazione sia alla sincronizzazione tra schede: nessuna risorsa parte automaticamente finché l'utente non attiva «Prefetch». Il download globale resta separato e richiede toggle e comando «Avvia». Aggiunto un test di regressione sul default opt-in.

## 23 dicembre 2026 alle ore 03:49 CET · Allineate le nuove schede e gli stati globali

Le nuove schede ora rispettano anche una selezione della cartella locale già in corso; la segnalazione pendente scade dopo 15 minuti se la scheda proprietaria viene chiusa senza completare il selettore. Le notifiche globali avviano o arrestano coerentemente lo scheduler delle altre schede, interrompendo il trasferimento globale attivo in caso di stop. La sincronizzazione delle preferenze tollera eventi storage che arrivino prima dell'inizializzazione dello scheduler.


## 23 dicembre 2026 alle ore 03:48 CET · Reso resiliente il rilascio del lease LRU

Il percorso LRU ora rilascia sempre il lease anche se l'acquisizione o la transazione falliscono; il flag locale di operazione viene azzerato in ogni caso. Evita che un errore temporaneo di IndexedDB lasci la scheda bloccata e impedisca successive operazioni cache.


## 23 dicembre 2026 alle ore 03:47 CET · Rafforzata la sincronizzazione cartella tra schede

Aggiunto il fallback tramite eventi `storage` per propagare anche lo stato collegato/scollegato della cartella quando BroadcastChannel non è disponibile. La selezione in corso ha una scadenza di sicurezza di 60 secondi se la scheda viene chiusa durante il selettore. Il coordinamento attende anche eventuali operazioni LRU della stessa scheda prima di cancellare o trasferire; aggiunti controlli statici dedicati.


## 23 dicembre 2026 alle ore 03:46 CET · Coordinamento multi-scheda e correzione dei testi

La sezione del prototipo issue 1 usa il titolo «Spazio di archiviazione» e, con cartella locale pronta, il messaggio «I file locali sono pronti. I download automatici sono disattivati.». Aggiunto un lease IndexedDB con acquisizione, rinnovo, scadenza e rilascio per consentire un solo worker RD-13 tra schede. BroadcastChannel e storage events propagano stato della cartella, preferenze, avanzamento e cancellazione; la selezione della cartella viene segnalata prima dell'apertura del selettore. Il worker controlla il record già presente prima di trasferire una risorsa, evitando duplicati tra scheduler di schede diverse. La sezione File locali e i suoi file sorgente non sono stati modificati.


## 23 dicembre 2026 alle ore 03:37 CET · Reso atomico il gate locale prima del commit cache

Estesa `storage-core.js` con un controllo opzionale eseguito dentro la transazione IndexedDB, subito prima delle scritture asset/progress. Il runtime passa il gate `!localMode && !CinefexSources.status().connected && !needsPermission`; se la cartella viene selezionata prima della scrittura finale, la transazione viene abortita senza asset parziali o contatori aggiornati. Aggiunto test storage per il commit rifiutato. Nessuna modifica a `local-source.js` o ai suoi handler.


## 23 dicembre 2026 alle ore 03:37 CET · Completata la mappatura degli errori del trasferimento

Il runtime traduce ora quota, superamento limite/byte, streaming non disponibile, errori IndexedDB e annullamenti intenzionali nei rispettivi stati RD-13; gli abort volontari o dovuti alla selezione della cartella non generano falsi avvisi rossi. La UI disabilita i comandi finché manifest e database non sono pronti, nasconde i comandi globali a download completato e sincronizza in tempo reale il campo budget con lo slider. Il touch LRU viene saltato mentre è in corso la selezione della cartella.


## 23 dicembre 2026 alle ore 03:36 CET · Ripristinata la coda globale dopo la disattivazione del prefetch

Corretto un doppio metodo `clearPriority` nello scheduler: ora gli elementi promossi alla priorità vengono reinseriti nella coda globale quando questa è attiva o in pausa, evitando che la disattivazione di Prefetch li perda. Verificato direttamente in V8 il caso scheduler: 4 elementi prioritari tornano alla coda globale, che conserva tutti e 6 gli elementi e riprende dal globale. La suite Node completa resta da eseguire.


## 23 dicembre 2026 alle ore 03:35 CET · Separati gli effetti di Interrompi globale e Prefetch

Interrompi e la disattivazione del globale annullano soltanto un trasferimento appartenente alla coda globale; un trasferimento on-demand continua. Disattivando Prefetch, le priorità in attesa tornano nella coda globale quando questa è attiva/in pausa e l'asset prioritario in corso viene restituito al globale se opportuno. Dopo la rimozione della cartella locale, il prefetch riprende secondo la preferenza salvata; il globale resta in pausa e richiede Riprendi. L'etichetta del globale nel prototipo specifica ora l'ambito issue 1.


## 23 dicembre 2026 alle ore 03:34 CET · Corretto il passaggio dalla priorità on-demand al globale

Quando Prefetch viene disattivato, gli elementi ancora nella coda prioritaria vengono rimessi nella coda globale se questa è attiva o in pausa; l'asset prioritario in corso viene annullato e, se necessario, restituito al globale. In questo modo il toggle Prefetch non perde risorse appartenenti a una sessione globale. Aggiunto un test scheduler dedicato. Il runtime disabilita i controlli finché manifest e database non sono pronti; la pulizia cache ricrea lo scheduler per eliminare anche le code in memoria.


## 23 dicembre 2026 alle ore 03:33 CET · Isolato il caricamento del runtime cache e completato il coordinamento delle code

Il Reader issue 1 carica ora un solo loader leggero; i moduli RD-13 vengono richiesti soltanto con il parametro prototipo, evitando richieste aggiuntive nelle visite normali. Il runtime si inizializza anche se gli script terminano dopo DOMContentLoaded e mostra un errore RD-13 se manifest/database non sono disponibili. Il comando Prefetch OFF svuota soltanto la coda prioritaria, senza interferire con la coda globale; la cancellazione ricrea lo scheduler e rimuove anche le code in memoria. Nessuna modifica al resolver o agli handler File locali.


## 23 dicembre 2026 alle ore 03:30 CET · Rafforzati i gate runtime e l'osservazione della cartella locale

Il selettore della cartella porta RD-13 in modalità sospesa prima di eseguire gli handler locali; un MutationObserver osserva la conclusione o l'annullamento dell'azione senza sostituire API o handler esistenti. Gli abort intenzionali non vengono mostrati come errori. Il comando Interrompi non rimette in coda l'asset abortito. Il budget viene controllato prima del commit: il globale si sospende al tetto e il prefetch può liberare soltanto asset inattivi tramite LRU; lo storage viene aggiornato dopo le scritture e all'apertura del dialogo. La suite Node completa e la verifica browser restano da eseguire.


## 23 dicembre 2026 alle ore 03:27 CET · Collegato il primo runtime cache al Reader reale issue 1

Aggiunto `diagnostics/rd13/reader-cache.js`, caricato nell'HTML dell'issue 1 ma attivo soltanto con `rd13-prototype=1` e namespace prototipo. Il modulo inserisce la sezione Cache dopo il nodo File locali senza riscriverlo; usa il manifest dedicato, scheduler, IndexedDB RD-13, trasferimento singolo con limite, controllo MIME/byte/CRC32 e commit atomico. Sono collegati i toggle indipendenti, i comandi globali manuali, il budget, la barra storage, il conteggio e la cancellazione con conferma. La cartella locale resta prioritaria: il selettore sospende RD-13 prima di eseguire gli handler locali esistenti; un osservatore rileva la fine della scansione o l'annullamento senza sostituire le API della cartella. Lo stato collegato o in attesa permessi blocca i download RD-13, abortisce il trasferimento attivo e mantiene i dati cache. Lo stop globale non reinserisce in coda l'asset abortito. `assets/js/local-source.js`, `remote-media.js`, `reader-info.js`, il markup/handler File locali e il percorso video non sono stati modificati. Aggiunti test statici d'integrazione; non è stata eseguita una prova browser o un download reale.


## 23 dicembre 2026 alle ore 03:25 CET · Isolato il manifest immagini dell'issue 1

Creato `diagnostics/rd13/issue-1-manifest.json` derivando gli asset dalle righe del manifest candidato che includono l'issue 1. L'inventario contiene 154 URL immagine unici, 34.471.243 byte complessivi, massimo asset 2.048.773 byte; tutti i 90 URL immagine citati dai due ReadingView nativi sono inclusi. I quattro font OTF del manifest sono attribuiti agli issue 127–172, non all'issue 1: non vanno conteggiati nel pilota del primo fascicolo. Aggiornato il test manifest per leggere il file dedicato invece di cercare un array inline nella pagina d'ingresso, che ora è un redirect. Nessun download reale, runtime cache o modifica Reader è stato introdotto in questo passaggio.


## 23 dicembre 2026 alle ore 03:22 CET · Reso prototype.html l'ingresso del Reader reale issue 1

La pagina `diagnostics/rd13/prototype.html` apre ora direttamente il Reader originale dell'issue 1 con il flag isolato `rd13-prototype=1`. La precedente pagina di diagnostica trasferimenti è stata conservata come `diagnostics/rd13/transfer-test.html` per non perdere il test tecnico esistente. Nessun runtime cache è stato ancora attivato: il Reader continua a usare il percorso normale e il prossimo passaggio è collegare impostazioni, scheduler, IndexedDB e resolver nel solo contesto prototipo. Nessuna modifica a File locali, contenuti, immagini o video.


## 23 dicembre 2026 alle ore 03:18 CET · Avviato l'ingresso del Reader reale issue 1 per RD-13

Creato `diagnostics/rd13/reader-entry.html`, ingresso tecnico non linkato che apre tramite navigazione top-level il Reader reale `issues/1/index.html?rd13-prototype=1`, senza iframe né duplicazione del fascicolo. In `assets/js/local-source.js` il contesto Reader prototipo ora usa database e flag dedicati (`cinefex-rd13-reader-prototype-v1`, `cinefex-rd13-reader-prototype-enabled`); il percorso di produzione usa namespace distinti (`cinefex-rd13-production-v1`, `cinefex-rd13-production-enabled`) e la diagnostica standalone conserva il proprio. Aggiunti controlli statici per ingresso e isolamento. Il gate della cartella locale resta prima del lookup RD-13. Il runtime di download e le impostazioni reali non sono ancora collegati; suite Node completa e verifica browser non eseguite. Nessuna modifica a File locali, Reader core, video, mapping o contenuti.

## 23 dicembre 2026 alle ore 03:14 CET · Catalogati gli errori RD-13 e precisata la visibilità del box

Esaminati scheduler, primitive di storage/trasferimento, resolver locale, prototipo e test esistenti. La diagnostica del prototipo raccoglie già errori operativi in un elenco, ma non dispone ancora di codici centralizzati o di una tassonomia UI definitiva. ROADMAP e piano RD-13 ora distinguono gli errori già gestiti (rete/CORS/HTTP, risposta opaca, MIME, streaming, dimensione/byte/CRC, quota, IndexedDB/transazioni, annullamento e generation obsoleta) dalle condizioni della cartella locale, che restano esclusivamente nella sezione File locali. Precisata la regola richiesta: verde soltanto con cartella locale collegata e accessibile; rosso indipendente dalla cartella per errori RD-13; nessun box se cartella scollegata e nessun errore. Pausa, stop volontario, budget raggiunto e modalità locale non sono errori. Aggiornata anche l'anteprima: il box rosso resta visibile con errore RD-13 anche quando la cartella è scollegata; il verde compare soltanto con cartella collegata e accessibile. I tre controlli File locali restano invariati. La stessa regola è stata resa permanente in AGENTS.md.



## 23 dicembre 2026 alle ore 03:05 CET · Resa dinamica l'anteprima delle impostazioni RD-13

Corretta l'anteprima su feedback: i tre pulsanti File locali sono ora dinamici e simulano selezione/cambio, riconnessione permessi, controllo e ritorno ad Archive.org, inclusi stato, progress e disabilitazione durante le operazioni. Cartella collegata o permessi pendenti disabilitano visibilmente i toggle RD-13 e nascondono budget/comandi globali; il conteggio risorse resta visibile. Il box RD-13 è stato spostato subito sotto la barra usage/quota. Il download simulato aggiorna progressivamente il conteggio; «Cancella cache» azzera risorse e progressi, mentre un successivo «Avvia» ricomincia il conteggio da zero. Nessuna funzione reale di File locali, IndexedDB o cache viene invocata.

## 23 dicembre 2026 alle ore 02:58 CET · Aggiornata l'anteprima delle sole impostazioni RD-13

Aggiornata diagnostics/rd13/ux-preview.html su richiesta: l'anteprima è circoscritta alle impostazioni cache e non simula il collegamento della cartella. La sezione «File locali» è una rappresentazione statica separata, con descrizione e tre pulsanti esistenti non collegati a RD-13; subito dopo compare il box di stato RD-13 autonomo, verde nello stato regolare e con variante rossa attivabile per anteprima errore. Rimangono simulati toggle, budget, comandi e conteggi cache; nessun accesso a IndexedDB, filesystem o preferenze reali. Aggiornati i riferimenti in ROADMAP e piano RD-13. Nessuna integrazione nel Reader issue 1 o nella UI di produzione.

## 23 dicembre 2026 alle ore 02:54 CET · Separato il box RD-13 dalla sezione File locali

Recepita come vincolo permanente la richiesta di non modificare né integrare la sezione «File locali»: descrizione dinamica, stato, progress bar, markup, handler e pulsanti «Cambia cartella», «Controlla di nuovo la cartella» e «Usa Archive.org» devono restare invariati. Il prototipo aggiunge subito dopo un box RD-13 autonomo, verde nello stato regolare e rosso in caso di errore. La cartella locale influenza soltanto il gate interno RD-13, non l'interfaccia locale. Aggiornati AGENTS, ROADMAP e piano RD-13; nessun codice UI è stato ancora modificato.

## 23 dicembre 2026 alle ore 02:52 CET · Bloccato il lookup RD-13 con cartella locale configurata

Aggiunto nel resolver un gate immediatamente prima dell'unico accesso a rd13Blob(): se la cartella è collegata oppure i permessi attendono riconnessione, un miss locale restituisce null e il chiamante prosegue sul percorso Archive.org. Il controllo è limitato al ramo RD-13 e non modifica scelta, scansione, indice, handle, permessi o lettura dei file locali. Aggiunto un test statico d'integrazione che verifica che il gate preceda e renda irraggiungibile l'unico lookup RD-13 in entrambi gli stati. La suite non è stata ancora eseguita nel checkout.

## 23 dicembre 2026 alle ore 02:50 CET · Ridefinito il prototipo RD-13 come Reader end-to-end reale

La richiesta operativa chiarisce che il prototipo da validare prima del rollout non è la sola anteprima UX né la pagina tecnica del downloader: deve essere il Reader completo dell'issue 1, nascosto e circoscritto, con cache, cartella locale e impostazioni realmente funzionanti. Aggiornati ROADMAP e piano RD-13 per separare i test automatici, l'integrazione end-to-end senza duplicare fascicolo o moduli, l'isolamento di flag/preferenze/database, il rollback verificabile, il test completo issue 1 e la promozione della stessa implementazione sul sito principale. La cartella locale resta intatta e prioritaria; nessun cambiamento video. Nessuna integrazione applicativa o attivazione sul sito principale è ancora stata eseguita.

## 23 dicembre 2026 alle ore 02:46 CET · Corretta la posizione Cache in tutti i riferimenti del piano

Allineati anche i riferimenti dettagliati della guida RD-13: la Cache è subito sotto «File locali», dopo «Visualizzazione predefinita». Rimossi due riferimenti residui alla posizione precedente. Nessuna modifica al codice del Reader o al sistema File locali.

## 23 dicembre 2026 alle ore 02:45 CET · Spostata la sezione Cache sotto File locali e rilevato un gate RD-13 mancante

Aggiornata la decisione UX: nel dialogo «Informazioni su questo lettore» l'ordine è «Visualizzazione predefinita», «File locali», «Cache»; il prototipo interattivo simula ora una sezione File locali autonoma e colloca Cache subito sotto. Migliorati anche i controlli simulati di prefetch e normalizzazione del budget. Durante la verifica del resolver è emersa una lacuna concreta: dopo un miss locale, o mentre i permessi attendono riconnessione, local-source.js può consultare rd13Blob() invece di passare direttamente ad Archive.org. Il sistema di gestione della cartella locale non è stato modificato; il gate va aggiunto esclusivamente al ramo RD-13 e coperto da test prima dell'integrazione/attivazione. Aggiornati ROADMAP e piano RD-13. Nessun cambiamento al Reader di produzione, ai dati locali o al percorso video.

## 23 dicembre 2026 alle ore 02:39 CET · Realizzato il prototipo interattivo della UX RD-13

Trasformata `diagnostics/rd13/ux-preview.html` da mockup statico a prototipo interattivo: toggle indipendenti, budget sincronizzato, simulazione Avvia/Pausa/Riprendi/Interrompi, modalità cartella locale e conferma di cancellazione con il testo approvato. La barra «Risorse già scaricate» resta visibile in tutti gli stati e non ha testo secondario; la barra storage usa `navigator.storage.estimate()` quando disponibile. La simulazione non accede a directory, IndexedDB o preferenze reali. Aggiunto un collegamento dal prototipo tecnico; aggiornati ROADMAP e piano RD-13; corretto il mockup locale rimuovendo il microcopy non desiderato. Nessuna modifica al Reader di produzione o al percorso video.


## 23 dicembre 2026 alle ore 02:33 CET · Mantenuto il riepilogo delle risorse scaricate e chiarita la conferma di cancellazione

Con cartella locale collegata, la barra «Risorse già scaricate» resta visibile come conteggio statico delle risorse RD-13 complete e verificate conservate; non rappresenta un trasferimento attivo e non avanza mentre RD-13 è inattivo. Il pulsante «Cancella cache» resta sempre visibile, senza descrizione in tutti gli stati. La conferma avverte che saranno eliminate tutte le risorse già scaricate, se presenti, e i relativi dati RD-13, mentre cartella locale e file non verranno modificati. La cache completa resta conservata quando si collega la cartella; i trasferimenti incompleti vengono abortiti prima del commit. Aggiornati ROADMAP e piano RD-13; aggiunto il riferimento visivo v3. Nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 02:26 CET · Registrati i riferimenti visivi RD-13 e la UX con cartella locale

Aggiunti due mockup statici SVG in `docs/images/`: modalità RD-13 attiva e modalità cartella locale collegata. La barra storage resta sempre visibile e misura solo lo storage dell'origine browser; la directory locale non viene sommata. Con cartella configurata o permessi da riconnettere, i due toggle restano visibili ma disabilitati, mentre budget, progresso e comandi globali sono nascosti; «Cancella cache» resta limitato a RD-13. Documentati fallback diretto Archive.org, lettura mista locale/remota, offline, permessi scaduti, cambio/rimozione cartella, cancellazione cache, trasferimenti in corso, riapertura e più schede. Chiarita anche la semantica del comando principale: «Avvia» durante lo stato non avviato/interrotto, disabilitato durante l'esecuzione; «Riprendi» prende il posto di «Avvia» nello stato in pausa, con «Interrompi» separato. Nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 02:15 CET · Semplificata la UX RD-13 e allineati i comandi globali

La proposta Cache è stata ridisegnata sul dialogo reale «Informazioni su questo lettore», riutilizzando CSS e token del Reader. Definiti due interruttori indipendenti per prefetch on-demand e download globale, copy breve, barra storage sempre visibile, budget mostrato solo con globale attivo e anteprima statica dedicata. Il comando globale si chiama «Avvia» ed è disabilitato dopo l'avvio; «Pausa» e «Riprendi» si alternano in base allo stato e non sono mai presenti insieme. La UI di produzione resta subordinata ai test automatici e al pilota previsti da RD-13.


## 23 dicembre 2026 alle ore 01:57 CET · Chiarita l'inattività completa di RD-13 con cartella locale

Rifinite le formulazioni operative in ROADMAP e piano: priorità on-demand, LRU e progresso RD-13 si applicano soltanto quando non esiste una cartella locale configurata. La presenza della cartella disattiva entrambe le code e ogni accesso alla cache; il fallback per risorse mancanti resta direttamente Archive.org. Nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 01:56 CET · Definita la precedenza assoluta della cartella locale e la posizione UX RD-13

Formalizzata in AGENTS e sincronizzata in ROADMAP e nel piano RD-13 la precedenza assoluta della cartella locale. Se configurata, anche quando richiede riconnessione dei permessi, RD-13 non legge/scrive asset, non avvia download on-demand o globali e non esegue eviction; i file mancanti passano direttamente ad Archive.org. La selezione/riconnessione sospende il globale e abortisce trasferimenti in corso senza commit; la rimozione non riprende il globale automaticamente. «Cancella cache» resta limitato al database RD-13 e preserva handle, indice e contenuti locali. La UI sarà prima mostrata come anteprima nel prototipo e poi integrata nel dialogo «Informazioni su questo lettore», dopo i disclaimer e prima di «Visualizzazione predefinita». Nessuna modifica applicativa eseguita in questo passaggio.

## 23 dicembre 2026 alle ore 01:52 CET · Serializzato anche il percorso immagini locale

Le immagini risolte tramite `CinefexSources.image()` ora condividono una coda singola: ogni Blob locale viene assegnato e rilasciato dopo load/error prima della successiva risoluzione. La sostituzione di un'immagine annulla l'attesa precedente, evitando che un elemento obsoleto blocchi la coda. Il test d'integrazione controlla la catena `const job=imageQueue.then(...)` e la revoca dell'URL temporaneo. La consegna `remote-media.js` resta progressiva per i Blob RD-13; i fallback Archive.org continuano a caricarsi in parallelo.

## 23 dicembre 2026 alle ore 01:51 CET · Allineata l'asserzione di rilascio URL ai nuovi flussi media

Il test d'integrazione ora verifica la revoca diretta dell'URL temporaneo nel `finally`, coerente con il percorso che crea l'URL soltanto quando il Blob locale è disponibile. La modifica correggeva un'asserzione obsoleta, non il comportamento runtime.

## 23 dicembre 2026 alle ore 01:49 CET · Rifinita la consegna progressiva senza rallentare i fallback remoti

I risultati locali sono risolti uno alla volta e il Blob temporaneo viene rilasciato dopo il load; quando manca una copia locale, il caricamento Archive.org parte subito e può proseguire in parallelo con gli altri fallback. Corretto il fake IndexedDB dei test storage affinché le letture restituiscano copie strutturali, come IndexedDB reale: i test di rollback non devono mutare accidentalmente gli oggetti persistiti prima del commit. Nessuna modifica al percorso video.

## 23 dicembre 2026 alle ore 01:39 CET · Individuato un ulteriore gate RAM nel resolver media

L'ispezione del percorso `local-source.js`/`remote-media.js` ha rilevato che il resolver attuale può ricevere fino a 100 URL e aggregare i Blob con `Promise.all` prima di inviarli al frame. Il flag RD-13 resta spento per default: prima di abilitarlo nel Reader occorre rendere progressiva o strettamente limitata questa consegna, senza accumulare Blob. Registrato il gate in ROADMAP e nel piano tecnico; nessuna modifica al Reader è stata effettuata in questa fase.

## 23 dicembre 2026 alle ore 01:38 CET · Allineati i test dello scheduler alla concorrenza singola

Adeguati i casi di pausa e interruzione per completare ogni trasferimento simulato prima di richiederne un altro: il core ora rifiuta esplicitamente una seconda risorsa mentre la prima è attiva. Nessuna modifica al comportamento Reader/video.

## 23 dicembre 2026 alle ore 01:37 CET · Resi espliciti i limiti RAM del downloader RD-13

La RAM è un vincolo architetturale per entrambi i dispositivi Android: scheduler con una sola risorsa attiva, trasferimento a flusso con soglia di 10 MiB per asset, arresto del flusso oltre soglia, nessuna cache Blob/bitmap RD-13 in RAM e fallback Archive.org per risorse non ammissibili. Il Reader conserva priorità e non dipende dal downloader. Aggiornati AGENTS, prototipo, test e piano tecnico; la verifica completa di storage/atomicità, quota, eviction, epoch e fallback resta aperta.

## 23 dicembre 2026 alle ore 01:34 CET · Corretto lo scheduler del prototipo RD-13 e verificata la copertura immagini dell'issue 1

Il manifest del prototipo include tutte le 154 immagini dell'issue 1 e quattro font; il confronto con `issues/1/reading.js` conferma che i 90 URL immagine dichiarati nei due ReadingView nativi (articolo 1 e articolo 2) sono tutti presenti. Estratta la logica di coda in `diagnostics/rd13/core.js`: stato globale persistente, ripristino in pausa dopo riapertura, interruzione limitata alla coda globale, priorità on-demand autonoma e ripartenza globale soltanto su comando esplicito. Aggiunti test Node built-in per manifest, stati, priorità, deduplicazione e fairness. Aggiornati prototipo e documenti RD-13. Restano da completare i test storage/atomicità, quota, epoch e fallback e il pilota manuale sui dispositivi. Nessuna modifica al Reader o al percorso video.

## 23 dicembre 2026 alle ore 01:24 CET · Ridefinito RD-13 come download globale a controllo manuale

Su richiesta dell'utente, il piano RD-13 distingue ora il prefetch globale manuale dai download on-demand automatici dei contenuti visitati. Il globale non parte da solo: richiede Avvia e offre Pausa, Riprendi e Interrompi; dopo chiusura/crash torna in pausa e riparte soltanto su comando. Pausa/interruzione globale non bloccano la priorità on-demand, che condivide scheduler, deduplicazione e storage. L'aumento del budget non avvia il globale; la riduzione sospende il globale e adegua la cache via LRU senza espellere contenuti attivi. Definite anche le fasi distinte per test prototipo, pilota, implementazione della sezione Cache (barra storage unica, budget, stato/progresso, comandi e cancellazione), rollout manuale Pixel e cache on-demand sul Lenovo. Aggiornati ROADMAP e piano tecnico; nessuna modifica applicativa o test browser eseguito.

## 23 dicembre 2026 alle ore 01:18 CET · Chiarita la gerarchia visiva del limite download

Rivista la proposta della sezione Cache dopo aver rilevato l'ambiguità del controllo: il valore selezionato (es. «6 GB») va mostrato sopra lo slider e allineato a destra; sotto compaiono soltanto gli estremi «1 GB» e «8 GB», rispettivamente a sinistra e a destra. Vietato affiancare il valore corrente allo slider o ripetere l'intervallo vicino al valore corrente. Eventuale campo numerico resta sincronizzato e chiaramente associato alla selezione. Aggiornati ROADMAP e piano RD-13; nessuna modifica applicativa o verifica browser.

## 23 dicembre 2026 alle ore 01:16 CET · Definita la sezione Cache e il perimetro di «Cancella cache»

Consolidata la proposta d'interfaccia RD-13: sezione «Cache» con una sola barra `usage/quota` dell'origine, limite download globale 1–8 GB (default 6 GB) e pulsante «Cancella cache». Il comando elimina tutta la cache sotto il controllo di Cinefex (asset, progressi, checkpoint, metadati e futuri namespace applicativi), non la cache HTTP interna del browser né dati di altri siti; conferma esplicita e preservazione di preferenze, budget, flag, traduzioni e cartella locale. La pulizia deve essere mirata e coordinata tramite generation/epoch per impedire commit tardivi. Aggiornati ROADMAP e piano RD-13; nessun codice applicativo modificato o test browser eseguito.

## 23 dicembre 2026 alle ore 01:12 CET · Unificata la visualizzazione dell'archiviazione e ridefinito il budget del prefetch RD-13

Accolta la nuova impostazione: una sola barra «Archiviazione utilizzata dal sito» basata su `navigator.storage.estimate()` (`usage/quota`) con scala dinamica sulla quota restituita dal browser, senza tetto fisso di 10 GB né rilevamento user-agent; un solo slider/input per il limite del download globale RD-13 da 1 a 8 GB, default 6 GB, autosalvato. `usage` include già i dati RD-13 e gli altri dati di storage dell'origine: non sommare il conteggio Blob e non mostrare una seconda barra; la cache HTTP interna del browser non è necessariamente inclusa. Il conteggio esatto dei Blob resta interno per budget/LRU. Il prefetch globale si ferma al budget senza eviction ciclica; la LRU libera spazio soltanto per contenuti richiesti dall'utente o dopo aumento del budget. Aggiornati ROADMAP e piano RD-13; nessuna modifica applicativa o test browser eseguito.

## 23 dicembre 2026 alle ore 01:04 CET · Definita la visualizzazione della stima di archiviazione Chrome nelle impostazioni RD-13

Consolidata la proposta UX per l'archiviazione: mostrare in primo piano la cache Cinefex, conteggiata dalla somma dei `Blob.size` RD-13 rispetto al budget, e separatamente «Spazio utilizzato dal sito in Chrome (stima)», basato su `navigator.storage.estimate()` (`usage`/`quota`) e riferito all'intera origine, non al solo database RD-13, alla RAM o allo spazio totale del dispositivo. Aggiornare la stima all'apertura delle impostazioni e dopo operazioni cache concluse, senza polling continuo; se API/valori mancano, mostrare «Non disponibile» senza degradare Reader o cache. La stima resta informativa e non governa LRU, budget o fallback. Aggiornati ROADMAP e piano tecnico; nessuna modifica applicativa né test manuale eseguito.

## 23 dicembre 2026 alle ore 00:41 CET · Definita la cache a capacità limitata con priorità LRU per i contenuti visitati

La revisione di fattibilità ha confermato che IndexedDB consente di gestire una cache applicativa a budget con espulsione selettiva; Storage API e quota browser restano controlli distinti e best-effort. La visita di un articolo o fascicolo deve prevalere sul prefetch globale: le risorse richieste vengono promosse e, quando il budget non basta, si espellono prima gli asset RD-13 meno recenti non appartenenti al contenuto attivo. Il nuovo download resta soggetto a verifica, commit atomico e quota reale; se non è possibile fare spazio, il Reader usa Archive.org senza blocchi. Formalizzati inoltre budget UI 1–8 GB (default 6 GB), autosalvataggio, contatori distinti, cancellazione limitata al database RD-13 e protezione dai commit tardivi tramite epoch. Aggiornati ROADMAP e piano tecnico; nessuna modifica applicativa o test manuale eseguiti.

## 23 dicembre 2026 alle ore 00:33 CET · Invalidata la cache del resolver per il pilota

Aggiornata la query cache key di `local-source.js` a `rd13-1` nei tre punti di ingresso del pilota: `index.html`, `session.html` e `issues/1/index.html`. La sessione Reader usa il resolver aggiornato nel contenitore; il frame dell'issue continua a delegare le risoluzioni al contenitore. Gli altri 171 indici non sono stati toccati: l'invalidazione estesa andrà eseguita soltanto quando il rollout verrà esteso oltre l'issue 1 o quando sarà necessario supportare l'apertura diretta di altri fascicoli con la nuova cache.


## 23 dicembre 2026 alle ore 00:32 CET · Collegato il lookup RD-13 al resolver con flag spento

Integrato in `assets/js/local-source.js` il lookup del database `cinefex-rd13-prototype-v1` per sole immagini e font, dietro `localStorage` key `cinefex-rd13-enabled` (disattivato per default). Sono accettati soltanto record completi con Blob/dimensione coerenti e, per le immagini, size/CRC32 conformi ai metadati attesi; ogni miss o errore mantiene il fallback Archive.org. La risoluzione da cartella locale conserva la precedenza esistente. La pagina pilota consente di attivare il flag solo dopo 158/158 risorse complete e di disattivarlo senza cancellare la cache. Nessuna modifica a `reader.js`, mapping, dati dei fascicoli o percorso video. Sintassi di `local-source.js` e script pilota verificata; controlli statici su flag default-off, esclusione video, record completi e fallback superati. Nessun test browser né download eseguito.

## 23 dicembre 2026 alle ore 00:30 CET · Creato il prototipo isolato RD-13

Aggiunta `diagnostics/rd13/prototype.html`, pagina autonoma non collegata al Reader, con pilota manuale di 154 immagini issue 1 e quattro font (158 URL, 34.617.643 byte dichiarati). Include scheduler unico, priorità issue con fairness, concorrenza 1, IndexedDB dedicato, verifica HTTP/MIME/byte/CRC32, commit atomico, ripresa dai record completi, retry/backoff, pausa/ripresa/arresto e stop sicuro per quota. Nessun download automatico, integrazione produzione, Service Worker o modifica video. Controllo statico: sintassi OK, 154/154 record immagine coerenti con `issues/1/data.js`, 158 URL unici, font presenti e video esclusi. Il pilota browser resta da eseguire su Lenovo e Pixel; nessun asset è stato scaricato da questa pagina.

## 23 dicembre 2026 alle ore 00:27 CET · Budget RD-13 differenziato per dispositivo

L'utente ha comunicato lo spazio fisico libero: Pixel 10a 32 GB (96/128 GB usati), Lenovo TB-8705F 8,41 GB (23,59/32 GB usati). A fronte di 7.593.418.957 byte lordi di immagini/font, il margine nominale è circa 24,41 GB sul Pixel ma soltanto 0,82 GB sul Lenovo, prima di overhead e variazioni. RD-13 resta sul prototipo isolato e sul pilota issue 1 + quattro font; il Lenovo non deve ricevere il catalogo globale completo e, dopo il pilota, potrà usare solo cache selettiva/prioritaria entro un budget conservativo. Il Pixel è il candidato al rollout globale progressivo, subordinato a pilota, quota Storage API e fallback; `persist()` negato significa best-effort, non blocco del Reader. Aggiornati ROADMAP e piano tecnico. Nessun download massivo avviato.

## 23 dicembre 2026 alle ore 00:25 CET · Semplificato il piano d'implementazione RD-13

Su richiesta dell'utente, ridotti gate e verifiche al minimo necessario per sicurezza e rollback. Le evidenze già disponibili (12/12 CORS nell'ultima esecuzione sui tre ambienti, IndexedDB sopravvissuto alla riapertura su Lenovo e Pixel, quota stimata e manifest staticamente riconciliato) sono considerate sufficienti per iniziare un prototipo isolato: non ripetere test CORS/storage, inventari, misure manuali di RAM/spazio fisico o audit metadata non bloccanti. RL-30 ora prescrive controlli statici/programmatici durante lo sviluppo e una sola verifica manuale consolidata su Lenovo e Pixel prima del rollout. RD-13 parte con IndexedDB già verificato, trasferimento singolo, concorrenza 1, flag spento, resolver legacy sempre disponibile e senza Service Worker/OPFS/worker aggiuntivi nel primo prototipo. Il pilota resta limitato a issue 1 e quattro font; rollout progressivo solo dopo test automatici, prova consolidata e rollback. Video e codice Reader non coinvolti.

## 23 dicembre 2026 alle ore 00:22 CET · Audit statico storage e punti d'integrazione RD-13

Analizzati `local-source.js`, `remote-media.js` e `font-source.js` senza modificarli. L'IndexedDB di `local-source.js` conserva l'handle della cartella locale, mentre gli asset risolti sono mantenuti in LRU RAM da 48 MiB; il resolver pagina può ricevere fino a 100 URL ed elaborarli con `Promise.all`. Questo percorso non è una cache remota persistente e non va riutilizzato per il bulk. Documentato inoltre che le API web standard forniscono stime di quota/uso, non spazio fisico libero; `deviceMemory`, ove disponibile, è una stima grossolana della RAM installata, non della RAM libera. Per il gate storage serve quindi un rilevamento una tantum dalle impostazioni Android. Nessuna modifica applicativa, nessun download o test manuale ripetuto.

## 23 dicembre 2026 alle ore 00:21 CET · Confermata persistenza IndexedDB sul Pixel 10a

L'utente ha confermato che, dopo chiusura completa e riapertura della PWA/Chrome, il campione IndexedDB RD-13 da 19.041 byte (`c94f3693`) è stato ritrovato. Chiuso il controllo specifico di sopravvivenza dopo riapertura sul Pixel 10a; restano best-effort la persistenza browser (il precedente `persist()` negato), lo spazio fisico e la quota effettivamente scrivibile. Non ripetere la diagnostica CORS né i download campione; nessun bulk autorizzato.

## 23 dicembre 2026 alle ore 00:20 CET · Riconciliazione statica del manifest e margine storage

Verificati staticamente i sei shard e lo shard ReadingView extra, con confronto dei quattro font canonici: 55.651 immagini e 4 font, 55.655 URL, 7.593.418.957 byte; nessun conflitto per URL e metadati dei font coerenti. La distribuzione per fascicolo è 138–857 riferimenti (mediana 232), per 24,55–91,98 MB dichiarati (mediana 43,00 MB). Lenovo e Pixel riportano entrambi 10.737.418.240 byte disponibili stimati: il margine aritmetico sul catalogo lordo è 3.143.999.283 byte (2,93 GiB; 29,28%), ma non dimostra spazio fisico o capacità realmente scrivibile e non include overhead/variazioni della quota. Verificato anche che `Cinefex-1-p56-img01.png` è mappata a 230.548 byte e CRC32 `2237030995` (`85566253` hex), quindi il valore diagnostico è coerente. Nessun asset scaricato; gate storage e compatibilità restano aperti; Reader e video invariati.

## 23 dicembre 2026 alle ore 00:17 CET · Nuova diagnostica Pixel 10a: 12/12 campioni CORS riusciti

La seconda esecuzione, effettuata senza cancellare i dati di prova, ha restituito 12/12 Fetch CORS riusciti: 8 immagini e 4 font, byte e CRC32 conformi, immagini decodificate e font caricati. Anche `Cinefex-1-p56-img01.png`, fallita nella prima esecuzione, ha restituito 230.548 byte e CRC32 `85566253` conformi. Il fallimento non si è riprodotto, ma la causa resta indeterminata e il campione non dimostra stabilità sull'intero catalogo. IndexedDB scrittura/lettura OK; non è stata verificata la sopravvivenza dopo riapertura. Quota e uso restano stime; la precedente negazione di `navigator.storage.persist()` non è stata modificata perché la richiesta non è stata ripetuta. Aggiornati ROADMAP e piano RD-13: il campione CORS Pixel è positivo, mentre gate storage, stabilità e compatibilità restano aperti. Nessuna modifica al Reader o al sistema video e nessun download massivo.


## 23 dicembre 2026 alle ore 00:13 CET · Chiarito il campo CRC32 del campione Pixel 10a

Il confronto statico del manifest candidato e di `diagnostics/rd13/diagnostic.js` ha chiarito che `85566253` nel report è il CRC32 atteso stampato in esadecimale, non un valore di byte: corrisponde a `2237030995` decimale nel manifest. La risorsa `Cinefex-1-p56-img01.png` ha dimensione attesa 230.548 byte e CRC32 atteso `85566253`; il fetch fallito non ha restituito byte leggibili né un CRC effettivo. Corrette le descrizioni in ROADMAP e nel piano tecnico, evitando di classificare il CRC come anomalia. Resta aperto soltanto il fallimento CORS del campione, non attribuibile con i dati disponibili. Nessun test ripetuto e nessuna modifica applicativa.

## 23 dicembre 2026 alle ore 00:12 CET · Diagnostica RD-13 sul Pixel 10a: un campione CORS fallito

L'utente ha condiviso il report Pixel 10a (Android 10, Chrome 159): 11/12 Fetch CORS riusciti; sette immagini e quattro font con byte/CRC32 conformi e decodifica/caricamento OK. `Cinefex-1-p56-img01.png` ha fallito `fetch` dopo 106.731 ms, redirect su `ia800407.us.archive.org`; il valore `85566253` nel report è il CRC32 atteso in esadecimale (decimale `2237030995`), non un conteggio di byte; il manifest dichiara 230.548 byte. IndexedDB scrittura/lettura OK su 19.041 byte (`c94f3693`), Cache API opaque di prova accettata e cancellata; quota stimata 10.738.029.987 byte, disponibili 10.737.418.240, uso 611.747. La precedente richiesta `persist()` era stata negata; non è documentata la sopravvivenza IndexedDB dopo riapertura e non sono noti RAM/spazio fisico. Aggiornati ROADMAP e piano RD-13: gate ancora chiuso. Prossimo passo circoscritto: confronto statico size/CRC del campione con il manifest, senza ripetere la diagnostica completa. Nessun cambiamento a Reader, Service Worker di produzione o video.


## 23 dicembre 2026 alle ore 00:04 CET · Richiesta di persistenza negata sul Pixel 10a

L'utente ha riferito che sul Google Pixel 10a la richiesta `navigator.storage.persist()` è stata negata. Registrato come risultato parziale della Fase 2: lo storage resta utilizzabile in modalità best-effort, ma può essere espulso dal browser; la negazione non dimostra che IndexedDB non funzioni e non blocca di per sé il Reader. Restano da acquisire quota/uso, test IndexedDB e Cache API, sopravvivenza del campione dopo riapertura e dati hardware/browser. Nessun prototipo bulk autorizzato e nessuna modifica applicativa, Reader, Service Worker di produzione o sistema video.



## 23 dicembre 2026 alle ore 00:00 CET · Diagnostica storage RD-13 superata sul Lenovo TB-8705F

L'utente ha eseguito una sola volta la diagnostica isolata sul Lenovo TB-8705F (Android 10, Chrome 159, PWA già installata). Tutti i 12 campioni (8 immagini e 4 font) hanno superato Fetch CORS, HTTP 200, byte/CRC32; immagini decodificate e font caricati. `navigator.storage.estimate()` ha riportato quota 10.740.943.298 byte e disponibili stimati 10.737.418.240 byte; uso dopo i test 3.525.058 byte. IndexedDB scrittura/lettura OK e campione 19.041 byte (`c94f3693`) ritrovato dopo chiusura completa e riapertura del browser. Cache API ha accettato una risposta opaque di prova, poi eliminata. `navigator.storage.persist()` non è stato richiesto sul Lenovo: esito sconosciuto. La disponibilità stimata supera nominalmente il fabbisogno lordo catalogo immagini/font (7.593.418.957 byte) di circa 2,93 GiB, ma non basta ad autorizzare il bulk: quota variabile, overhead e spazio fisico libero non verificati. Nessuna modifica applicativa, Reader, Service Worker di produzione o sistema video.


## 22 dicembre 2026 alle ore 23:42 CET · Chiusura Fase 1 RD-13 e avvio Fase 2 senza dipendenza dal deploy diagnostico

Rivalutato il run Pages 51188545041: build, controlli e upload dell'artefatto sono riusciti; il solo deploy ha ricevuto zero artefatti dalla lettura dei metadati (`Found 0 artifact(s)`). L'audit metadata Archive.org (43 item, 160 ZIP, 2.025 file diretti) non è stato eseguito e non attesta presenza o checksum remoti. Per evitare ulteriori tentativi Pages, è stato riclassificato come controllo supplementare non bloccante. La Fase 1 inventario/manifest è chiusa sulla base del confronto globale size/CRC e del manifest candidato generato dai mapping del repository; la Fase 2 parte con quota/storage IndexedDB, persistenza dopo riapertura, benchmark su Lenovo TB-8705F e Pixel 10a e valutazione prestazionale. Nessuna modifica applicativa, Reader, Service Worker di produzione o sistema video.

## 22 dicembre 2026 alle ore 23:37 CET · Gestita la duplicazione dell'artefatto Pages nei tentativi ripetuti

Il secondo tentativo di rieseguire il solo job `deploy` ha fallito perché il medesimo workflow run conteneva due artefatti chiamati `github-pages`: il primo upload del tentativo iniziale era rimasto associato al run e il retry ne ha creato un secondo. `actions/deploy-pages@v4` rifiuta esplicitamente la selezione ambigua. Evitare ulteriori retry del job nello stesso run. Per ottenere un run pulito, incrementata la cache key della diagnostica metadati a v=3 e aggiunti messaggi distinti per script caricato o non raggiungibile; il nuovo push avvierà un nuovo workflow run con un solo artefatto. Ripristinato inoltre il paragrafo introduttivo permanente completo di CHANGELOG secondo AGENTS.md. Nessuna modifica a Reader, Service Worker di produzione o sistema video.


## 22 dicembre 2026 alle ore 23:31 CET · Corretto errore di sintassi nella diagnostica metadati RD-13

Dopo la segnalazione che il pulsante «Avvia verifica metadati» non produceva alcun effetto, è stato individuato un errore di sintassi JavaScript nella regex di normalizzazione dei percorsi (`normalize`): impediva il parsing dell'intero script, quindi il listener del pulsante non veniva mai registrato. Corretta la regex per rimuovere gli slash iniziali, invalidata la cache dello script (v=2) e aggiunto un messaggio visibile per gli errori JavaScript della pagina. Nessuna richiesta Archive.org o download media è stato eseguito da questa diagnostica durante la correzione; Reader e sistema video invariati.


## 22 dicembre 2026 alle ore 23:26 CET · Verificata la raggiungibilità dell'API metadata per la chiusura della Fase 1 RD-13

Completati i controlli statici sul manifesto di audit: 43 identificativi Archive.org, 160 contenitori ZIP e 2.025 file diretti, senza riferimenti a identificativi mancanti o duplicati nei due elenchi. Tentata l'esecuzione dell'API metadata dagli strumenti disponibili: il browser web non apre gli endpoint `archive.org/metadata`, il runtime container non risolve `archive.org` e il connettore GitHub rifiuta URL esterni al dominio GitHub. Nessun risultato sui metadati è stato quindi acquisito e nessun esito sui file viene presunto. La diagnostica browser isolata resta l'unico passaggio necessario: eseguirla una volta e acquisire il report JSON. Nessun media è stato scaricato; Reader e sistema video invariati.

 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 22 dicembre 2026 alle ore 23:14 CET · Aggiunto Pixel 10a alla matrice Android RD-13 e predisposto audit metadati Archive.org

L'utente ha indicato il Google Pixel 10a come dispositivo Android recente da affiancare al Lenovo TB-8705F già disponibile e con PWA installata. Il Lenovo resta il riferimento reale per la fascia datata; il Pixel 10a è il riferimento recente. Non sono state ancora rilevate le versioni Android/Chrome, RAM, spazio o quota e non è stato eseguito alcun benchmark su questi dispositivi. Verificata inoltre la copertura delle copertine: 172/172 URL della home sono presenti nel manifest candidato. Il manifest include 55.651 immagini e 4 font unici (55.655 URL, 7.593.418.957 byte); nessun conflitto di metadati per URL esatto. Censiti 43 identificativi Archive.org, 160 ZIP e 2.025 file diretti. Preparata una diagnostica isolata che legge soltanto i metadati ufficiali: resta da eseguire una volta nel browser, perché l'endpoint Archive.org non è accessibile dagli strumenti di ispezione disponibili in questa sessione. Nessun asset è stato scaricato e nessuna modifica al Reader o al sistema video.


## 22 dicembre 2026 alle ore 23:14 CET · Completati confronto globale size/CRC e manifest candidato RD-13

Completato il confronto globale dei metadati immagini per tutti i 172 fascicoli, usando blocchi da 20 issue: 106 gruppi size/CRC ripetuti, 402 URL coinvolti e 296 occorrenze oltre la prima; 23 gruppi attraversano i confini dei blocchi (173 URL, 150 occorrenze oltre la prima). Le coppie size/CRC non dimostrano identità byte-per-byte. Generato il manifest candidato `data/rd13/manifest-candidate.json`, con sei shard immagini, tre immagini ReadingView aggiuntive e quattro font OTF unici: 55.651 immagini, 4 font, 55.655 URL e 7.593.418.957 byte. Video e poster `local-media` esclusi. Il candidato conserva URL, issue associati, dimensioni e CRC32; nessun asset Archive.org è stato scaricato e nessun confronto dei byte effettivi è stato eseguito. Restano da verificare i metadati ufficiali degli ZIP contenitori, storage browser e sostenibilità prestazionale. Nessuna modifica al Reader o al sistema video.


## 22 dicembre 2026 alle ore 22:49 CET · Definito il Lenovo TB-8705F come dispositivo Android di riferimento RD-13

L'utente ha indicato che il tablet Lenovo TB-8705F è già in suo possesso e ha la PWA Cinefex Reader installata. I prossimi benchmark Android devono usare questo dispositivo come piattaforma reale primaria; il caricamento del Reader/PWA può essere verificato direttamente sul tablet, senza richiedere una nuova installazione. Prima delle misure vanno rilevati Android, Chrome, RAM e spazio disponibili, quota storage e API supportate: tali valori non sono dedotti dal modello. La matrice RL-30 dovrà comunque includere anche un dispositivo Android recente. Aggiornati ROADMAP e piano RD-13; nessun test sul dispositivo è stato eseguito in questa operazione e nessun codice applicativo è stato modificato.


## 22 dicembre 2026 alle ore 22:44 CET · Completata la distribuzione dimensionale immagini RD-13

Analizzati in sola lettura tutti i 172 `issues/<n>/data.js` in nove blocchi consecutivi. I 55.648 URL immagine remoti `localAssets` totalizzano 7.592.962.590 byte; la distribuzione completa è stata calcolata per dieci fasce dimensionali. Le tre immagini ReadingView aggiuntive degli issue 5, 75 e 86 (309.967 byte complessivi) sono state classificate separatamente, portando il totale immagini a 55.651 URL e 7.593.272.557 byte. Nei confronti size/CRC interni ai blocchi sono stati rilevati almeno 110 gruppi ripetuti, con 382 URL coinvolti e 272 occorrenze oltre la prima; il confronto tra blocchi resta da completare e nessuna coppia size/CRC è stata trattata come prova di identità. Nessun asset è stato scaricato, nessun byte è stato confrontato e nessun codice applicativo è stato modificato. ROADMAP e piano RD-13 aggiornati; restano il confronto incrociato size/CRC, il controllo dei metadati IA e la generazione del manifest candidato.

## 22 dicembre 2026 alle ore 22:31 CET · Completato l'inventario URL immagini e font RD-13

Analizzati in sola lettura i 172 `issues/<n>/data.js`: 55.648 URL immagine remoti distinti nei `localAssets`, per 7.592.962.590 byte dichiarati. Non sono stati rilevati URL esatti ripetuti nei mapping; i confronti tra fascicoli hanno incluso le fasce che condividono archivi ZIP. Riconciliati 9.382 riferimenti immagine ReadingView: 9.379 mappati e tre URL aggiuntivi negli issue 5, 75 e 86, con size/CRC in `reading.js` ma senza file locali nel tree Git. Aggiungendoli, le immagini remote sono 55.651 URL per 7.593.272.557 byte. Separati 751 poster `local-media` (9.919.926 byte), 751 video (7.043.301.775 byte, esclusi) e 184 riferimenti font in quattro URL OTF (146.400 byte unici). Il fabbisogno RD-13 immagini+font è 7.593.418.957 byte (circa 7,0719 GiB), prima di deduplicazione per contenuto. Il file più grande è 9.295.847 byte (issue 159); distribuzione completa e gruppi size/CRC ripetuti restano aperti. Nessun asset è stato scaricato; nessuna modifica al Reader o al sistema video. Aggiornati ROADMAP e piano RD-13.

## 22 dicembre 2026 alle ore 22:20 CET · Definita la scansione locale read-only per l'inventario RD-13

Dopo il superamento preliminare del campione CORS, la prossima analisi dell'inventario viene circoscritta a una singola scansione locale dei 172 `data.js`, con script temporaneo non committato e senza richieste agli asset Archive.org. La deduplicazione certa in questa fase è per URL esatto; coppie size/CRC coincidenti sono soltanto candidati e non provano identità dei byte. La scansione deve produrre conteggi, byte dichiarati, distribuzione, massimo file, anomalie di metadati e riconciliazione dei riferimenti ReadingView, comprese le eccezioni issue 5, 75 e 86. Nessun download massivo o modifica al Reader/video autorizzati. Aggiornati ROADMAP e piano RD-13 per riflettere il gate CORS preliminare e il metodo d'inventario circoscritto.

## 22 dicembre 2026 alle ore 22:18 CET · Superati i primi test CORS e persistenza RD-13

Eseguita dall'utente la diagnostica isolata su Chrome 159 desktop: 12/12 Fetch CORS leggibili (8 immagini e 4 font), HTTP 200, byte e CRC32 conformi; tutte le immagini si decodificano e i quattro font vengono caricati. I redirect verso `view_archive.php` non impediscono la lettura dei byte. La richiesta esplicita `navigator.storage.persist()` è stata concessa. I 12 trasferimenti sequenziali hanno richiesto complessivamente 110,359 secondi per circa 1,7 MB: misura singola, non rappresentativa né estrapolabile al catalogo, ma sufficiente a rendere prioritaria l'analisi delle prestazioni. Il risultato supera il gate CORS preliminare sui campioni e non autorizza il bulk: restano da verificare quote, persistenza effettiva dopo riapertura, altri browser/dispositivi e compatibilità Android. Aggiornati ROADMAP e piano RD-13; nessun asset del catalogo scaricato e nessun codice del Reader o video modificato.

## 22 dicembre 2026 alle ore 22:10 CET · Resa compatibile la diagnostica RD-13 con browser meno recenti

Aggiornata la pagina diagnostica isolata: `diagnostic.js` usa sintassi ES5 e rileva esplicitamente Fetch/Promise, senza optional chaining, nullish coalescing, async/await, object spread o altre sintassi recenti che impedivano il parsing su Chrome datati. Aggiunta la registrazione degli header HTTP disponibili e l'indicazione di verificare `Access-Control-Allow-Origin` in DevTools quando il browser non lo espone a JavaScript. La richiesta `navigator.storage.persist()` è stata separata dal test ordinario e richiede ora un'azione esplicita con spiegazione e conferma. Aggiornata la guida RD-13: eliminato il criterio di completamento che richiedeva la riproduzione video dalla cache, sostituendolo con la sola verifica che il percorso video legacy non sia stato modificato. Nessun test browser è stato eseguito e nessun codice del Reader, Service Worker di produzione o percorso video è stato modificato.

## 22 dicembre 2026 alle ore 22:06 CET · Esteso il gate RD-13 ai dispositivi Android datati

L'utente ha chiarito che Cinefex Reader dovrà essere utilizzabile anche come PWA installata da Chrome su telefoni e tablet Android fino a circa dieci anni di età, con RAM e hardware limitati. Aggiunta RL-30 in AGENTS come requisito permanente: test su dispositivi reali, progressive enhancement, priorità assoluta alla lettura, concorrenza adattiva, buffering/memoria limitati, pausa/ripresa e fallback legacy quando API o downloader non sono compatibili. Estesa RD-13 e il piano tecnico con matrice Android/Chrome, prove PWA, misure di reattività, memoria, storage, batteria e stabilità. Nessuna soglia minima di RAM o versione Android è stata inventata; va determinata tramite test. La diagnostica CORS appena aggiunta non è ancora stata eseguita sui browser o dispositivi target. Il deploy del commit precedente è riuscito. Nessuna modifica al Reader o al sistema video.

## 22 dicembre 2026 alle ore 22:04 CET · Creata diagnostica isolata CORS e storage RD-13

Aggiunta `diagnostics/rd13/index.html` con logica in `diagnostics/rd13/diagnostic.js`, non collegata al Reader e senza avvio automatico. Il test manuale usa 8 immagini reali dell'issue 1 e i quattro font OTF unici dell'issue 172 (12 URL), in sequenza. Registra fetch CORS, redirect/URL finale, MIME, byte, CRC32, caricamento visuale indipendente, FontFace, stima quota, richiesta persist, scrittura/lettura IndexedDB e prova Cache API opaque temporanea. Il campione IndexedDB resta cancellabile dall'interfaccia; la cache opaque viene eliminata al termine. Non sono stati eseguiti test browser né download di massa; il gate CORS/storage resta aperto. Nessuna modifica al Reader, al percorso video o ai Service Worker di produzione.

## 22 dicembre 2026 alle ore 22:01 CET · Inventario font separato dai video RD-13

Analizzati i 172 file `issues/<n>/data.js` e classificati i 935 riferimenti non immagine: 751 video per 7.043.301.775 byte (esclusi da RD-13) e 184 riferimenti font OTF, presenti nei mapping degli issue 127–172. I font sono quattro URL distinti, ripetuti nei 46 fascicoli: GillSans.otf (31.480 byte), GillSans-Italic.otf (31.392), Benguiat-Book.otf (39.436) e Benguiat-BookItalic.otf (44.092), per 146.400 byte unici complessivi. Nei mapping degli issue 1–126 non risultano riferimenti font. Aggiornati inventario, checklist e stima RD-13; la deduplicazione delle immagini e il test CORS/storage restano aperti. Nessun asset scaricato e nessun codice applicativo modificato.

## 22 dicembre 2026 alle ore 21:58 CET · Coordinamento del download globale e del prefetch per fascicolo

L'utente ha richiesto che il download preventivo globale di immagini e font coesista con il prefetch immediato dei fascicoli visitati. Aggiornata la progettazione RD-13: le due code sono priorità distinte di un solo scheduler, con registro URL e storage condivisi; i download già in corso vengono riutilizzati, quelli verificati saltati e la priorità del fascicolo non azzera né interrompe la coda globale. La scheda precisa il budget immagini remote + font, esclude integralmente i video e mantiene il fabbisogno font non quantificato finché non sarà separato dai video. Nessun codice applicativo modificato e nessun asset scaricato. Prossimo lavoro: inventario font sui 172 fascicoli, deduplicazione e test CORS/storage reali.

## 22 dicembre 2026 alle ore 21:50 CET · Esclusione dei video dal download globale RD-13

L'utente ha deciso che il download preventivo globale al primo avvio deve includere esclusivamente immagini e font. I video sono esclusi integralmente dalla nuova coda, dal manifest, dal budget storage e dall'intercettazione del nuovo Service Worker. Il percorso video esistente, incluso download, resolver, player, seek e fallback Archive.org, deve restare totalmente invariato; nessuna modifica a `reader.js` per RD-13. Il censimento delle 935 risorse non immagine non consente ancora di isolare il fabbisogno dei font, perché il totale aggrega video e font: la fase inventario dovrà separarli prima di stimare la cache. Aggiornati il piano RD-13 e la scheda ROADMAP. Nessun codice applicativo modificato.

## 22 dicembre 2026 alle ore 21:44 CET · Ricerca di fattibilità del download globale RD-13

Approfondita la richiesta di scaricare automaticamente tutti i media al primo avvio, indipendentemente dalle pagine visitate. La ricerca conferma che una coda gestita dalla pagina può procedere mentre la scheda resta aperta e riprendere da IndexedDB alle visite successive; le richieste in corso possono interrompersi alla chiusura e la persistenza browser resta best-effort salvo concessione di `persist()`. Background Fetch non è Baseline; Periodic Background Sync non è disponibile in una normale scheda Chrome.

Individuato un possibile blocco determinante: gli URL media del Reader usano `archive.org/download/...zip/...`. La visualizzazione cross-origin via elemento HTML non garantisce accesso ai byte con `fetch`. Se le risposte sono opaque, Cache API può conservarle ma Chrome applica padding di quota indicato da Workbox in circa 7 MB per risposta; l'ordine di grandezza potenziale sarebbe circa 1,05 GiB per le 154 immagini issue 1 e circa 385,5 GiB per 56.399 riferimenti, prima della deduplicazione. La documentazione indipendente sugli endpoint IA segnala assenza CORS sui download binari; serve comunque un test browser live sui redirect e URL esatti. Nessun endpoint alternativo è approvato.

Aggiornati `docs/IMAGE-DELIVERY-PLAN.md` e scheda RD-13 in ROADMAP con gate CORS/storage bloccante, inventario, architettura condizionata, integrazione con i resolver esistenti, piano per immagini/video, test cross-browser, rollout automatico e rollback del Service Worker già installato. Nessuna modifica applicativa, nessun download di media, nessuna registrazione Service Worker o attivazione di provider esterni.

## 22 dicembre 2026 alle ore 21:28 CET · Riprogettazione RD-13 come cache locale browser

L'utente ha richiesto di verificare una cache progressiva nel browser, mantenendo Internet Archive come fonte e fallback, e di archiviare il precedente piano di hosting esterno. Conservata integralmente la precedente `docs/IMAGE-DELIVERY-PLAN.md` in `docs/archive/IMAGE-DELIVERY-PLAN-hosting-externo-2026-12-22.md`; il percorso originario contiene ora il piano RD-13 riformulato da zero. Aggiornata la scheda e il riepilogo RD-13 in ROADMAP.

La verifica tecnica indica che Service Worker + Cache API possono memorizzare immagini cross-origin; per risposte opaque `Cache.put()` è ammesso, ma status/header/byte non sono leggibili e la validazione deve basarsi sul caricamento/decodifica lato client. Cache API e IndexedDB usano quote browser variabili, soggette a espulsione; la persistenza può essere negata. Una coda controllata dalla pagina può scaricare a bassa priorità mentre il sito resta aperto e riprendere alle visite successive, ma non garantisce lavoro dopo la chiusura. Background Fetch non è una base interoperabile. I video restano esclusi finché Range/206 non sono verificati.

Il volume lordo noto è circa 14,65 GB (immagini, video e font), quindi il download integrale non parte automaticamente alla prima visita: richiede opt-in, verifica quota, limiti e possibilità di pausa. Nessun codice applicativo modificato, nessun Service Worker registrato, nessun asset scaricato o cache attivata.

## 22 dicembre 2026 alle ore 21:22 CET · Riconciliazione integrale dei ReadingView RD-13

Recuperati e parsati tutti i 172 `reading.js`: 9.382 riferimenti immagine, di cui 9.379 URL presenti come chiavi esatte in `ISSUE.localAssets`; tre eccezioni non mappate negli issue 5, 75 e 86, non corrispondenti neppure per percorso locale, dimensione e CRC32. Tutti i 714 record `source` dichiarano `sourceBytes` e `sourceCrc` (presenza dei metadati, non verifica dei byte HTML). La scansione dei 28.895 HTML pagina resta aperta: il connettore non espone un recupero bulk e il code search non restituisce risultati indicizzati. Nessuna modifica applicativa, download di immagini o trasferimento eseguiti.

## 22 dicembre 2026 alle ore 21:16 CET · Riconvalida dei mapping immagini RD-13

Riletti e parsati tutti i 172 `data.js`: 57.334 risorse e 14.652.918.691 byte lordi, in coerenza con l'inventario precedente. Confermato nell'albero Git che i 28.895 HTML pagina e i 714 HTML ReadingView sono presenti ma che le sole tre immagini del repository sono icone dell'app. I campioni ReadingView degli issue 41, 60, 100 e 126 risultano mappati in `localAssets`; per l'issue 5 una variante `images_400` è fuori dal mapping, ma conserva metadati locali nel `reading.js` e non è ospitata nel repository. I campioni HTML 1, 127 e 172 usano URL esterni in `data-media-src`. Ripetizioni `(size, CRC32)` confermate in più gruppi, specialmente 127–172, senza calcolo SHA-256 sui byte. Nessuna deduplicazione, modifica applicativa o trasferimento eseguiti. La riconciliazione completa di tutti i `reading.js`/HTML e la verifica SHA-256 restano aperte; il connettore disponibile non espone i byte binari necessari per questi ultimi controlli.

## 22 dicembre 2026 alle ore 21:10 CET · Primo vaglio dei provider gratuiti RD-13

Esaminati Cloudflare R2, DBByte e jsDelivr. R2 include 10 GB-mese e quote operative gratuite, ma oltre tali quote applica tariffe usage-based e non soddisfa da solo il vincolo assoluto di nessun addebito. DBByte Free dichiara 5 GB storage, 100 GB di banda e 10.000 richieste per finestra di 30 giorni; il limite storage è inferiore ai 7,60 GB lordi delle sole immagini. jsDelivr è gratuito ma vieta l'uso come hosting generico di immagini e l'hosting di video o grandi quantità di media. I benchmark CDN pubblici consultati non includono Archive.org in condizioni comparabili e non provano un miglioramento del Reader. Nessun provider approvato; nessun upload eseguito. RD-13 prosegue con deduplicazione e riconciliazione prima di riaprire la selezione. Fonti: https://developers.cloudflare.com/r2/pricing/ ; https://dbbyte.com/pricing ; https://dbbyte.com/docs ; https://www.jsdelivr.com/terms/acceptable-use-policy ; https://www.jsdelivr.com/network ; https://www.cdnchart.com/en/regions/eu.


## 22 dicembre 2026 alle ore 21:09 CET · Vincolo di hosting esclusivamente gratuito

L'utente ha chiarito che il percorso immagini/video di RD-13 non può comportare alcun costo, neppure minimo: sono esclusi piani a pagamento, API a pagamento, overage, prove gratuite con rischio di addebito e servizi che possano generare spese automatiche. Le quote gratuite devono essere verificate sulle fonti ufficiali e risultare adeguate al fabbisogno realistico. Prima di scegliere un provider occorre vagliare benchmark pubblici attendibili rispetto ad Archive.org; poi è obbligatorio un pilota piccolo, comparativo e ripetibile. Vietati trasferimenti massivi prima di un miglioramento significativo dimostrato e dell'approvazione dell'utente. Archive.org resta fallback. La regola permanente è RL-29; RD-13 è stata allineata a questi gate.

- **22 dicembre 2026 alle ore 20:59 CET:** Estesa l'analisi di RD-13 a tutti i 172 `data.js`: 57.334 voci `ISSUE.localAssets`, di cui 56.399 immagini per 7.602.882.516 byte lordi (7,08 GiB) e 935 video/font per 7.050.036.175 byte. Delle immagini, 751 sono poster `local-media` (9.919.926 byte); 55.648 riferimenti non `local-media` pesano 7.592.962.590 byte. Nei gruppi di otto issue emergono almeno 248 ripetizioni di coppie size/CRC32, non ancora confermate con SHA-256 e senza deduplicazione tra gruppi. La scansione del tree trova tre immagini fuori dalle cartelle issue e nessuna sotto `issues/<n>/assets/`. Campioni `reading.js`/`localAssets` (issue 1, 2, 11, 40, 127, 140, 172) e `BROWSE_SOURCES`/`localAssets` (1, 2, 127, 172) non mostrano immagini aggiuntive rispetto al mapping. Il volume lordo supera di 7,6 volte il limite Pages di 1 GB: il pilota hosted nello stesso sito resta sospeso in attesa di riconciliazione e deduplicazione globale SHA-256 e confronto di hosting separato. Nessun asset è stato scaricato e nessun codice applicativo è stato modificato.
- **22 dicembre 2026 alle ore 20:51 CET:** Completata la scansione dei 172 `issues/<n>/data.js` per censire `ISSUE.localAssets`. Gli issue 1–40 mappano 6.789 immagini JPEG/PNG per 1.251.108.446 byte dichiarati (1,165 GiB), prima della deduplicazione globale: il subtotale supera il limite di 1 GB del sito GitHub Pages. Dal fascicolo 127 i mapping includono anche video e font, esclusi dal conteggio immagini. Campionati i `reading.js` degli issue 1, 2, 11, 40, 127, 140 e 172: i relativi URL immagine si sovrappongono al patrimonio mappato e non vanno sommati senza riconciliazione. Nessuna immagine è stata scaricata o modificata e nessun codice applicativo è stato toccato. Il gate di hosting integrale nello stesso sito Pages è sospeso in attesa di deduplicazione globale e confronto di architetture alternative; nessun pilota hosted avviato.
- **22 dicembre 2026 alle ore 20:44 CET:** Rifatta RD-13 attorno all'hosting same-origin degli originali JPEG/PNG e a un'ottimizzazione progressiva e reversibile. L'analisi del repository corregge l'assunzione sui 958 elementi: BROWSE_SOURCES è il mapping browse/catalogo (239.524.040 byte dichiarati), non l'intero inventario delle immagini Reader. Sul fascicolo 1 risultano 154 immagini mappate in ISSUE.localAssets (34.471.243 byte), 90 URL immagine ReadingView e 72 record pagina; i file immagine non sono ancora presenti in issues/1/assets/. L'albero Git attuale totalizza 255.559.162 byte, di cui 125.727.620 byte in 1.837 JS: dato aggregato da distinguere dai payload effettivamente caricati. RD-13 passa in ADESSO con priorità MASSIMA; RD-03 è RIMANDATO fino alla sua chiusura. Il piano prevede inventario completo e gate Pages prima dell'importazione, pilota issue 1 con byte/CRC32, resolver hosted opt-in e fallback Archive.org, estensione per gruppi e successiva riduzione del prefetch da tre pagine alla sola successiva. Nessun codice applicativo o asset è stato modificato.

## 22 dicembre 2026 alle ore 20:40 CET · Ripristinato lo stato precedente a RD-13

Annullati in un unico ripristino tutti i cambiamenti introdotti da `9895a56d4648d641ca212553bf24cf272abfc908` in poi, riportando l'albero del repository allo snapshot del suo genitore `eadd33ef8b5ba3075709596aa1079d5ff43d8edd`. Il ripristino è stato pubblicato come nuovo commit, senza riscrivere la cronologia né usare force push. Il precedente piano RD-13 e le successive modifiche sono ritirati per riprogettare l'attività sulla strategia di hosting locale delle immagini originali e ottimizzazione progressiva indicata dall'utente. Questa voce è l'unica differenza rispetto allo snapshot precedente al commit indicato.


## 22 dicembre 2026 alle ore 18:29 CET · Uniformata la grafia del titolo Star Trek: Il film

Precisata RL-10: nelle traduzioni dei titoli delle opere è vietato il trattino lungo `–`; se occorre un trattino, usare il trattino breve `-`. Uniformata la resa italiana del titolo *Star Trek: The Motion Picture* in `Star Trek: Il film` nei metadati della home, nelle sidebar dei fascicoli 1 e 2, nel dizionario di localizzazione e nel credito tradotto a pagina 33 del fascicolo 1. Le keyword che riportano soltanto `Star Trek` restano invariate; non risultano campi `related` o `keywords` valorizzati nei dati delle sidebar dei fascicoli 1 e 2.

## 22 dicembre 2026 alle ore 18:23 CET · Precisata la localizzazione dei titoli delle opere

Aggiornata RL-10: per titoli di film, serie, libri e altre opere si usa la versione italiana ufficiale quando esiste; ogni applicazione va segnalata all'utente indicando titolo originale e resa italiana, senza richiedere conferma preventiva. Restano invariati i nomi di persone, aziende, studi e marchi. I nomi dei franchise si valutano caso per caso; `Star Wars` resta un'eccezione esplicita e non va tradotto. La regola evita sia la conservazione automatica dei titoli inglesi sia la traduzione indiscriminata dei nomi di franchise.

## 22 dicembre 2026 alle ore 18:18 CET · Uniformati nomi archive.org, date e tooltip del tema

Uniformato il nome visualizzato del servizio a `Archive.org` (A maiuscola), mantenendo invariati gli URL canonici minuscoli. Corretto il titolo hover del selettore tema: in italiano mostra «Modalità chiara»/«Modalità scura» e aggiorna anche l'etichetta accessibile nella lingua corrente, senza tornare all'inglese dopo un cambio tema. Deep audit delle date visibili: rilevato che il renderer home restituiva mesi italiani minuscoli e che le date generate dinamicamente in altre sezioni non passavano tutte dai selettori specifici del Reader. Aggiunta normalizzazione dei mesi nei testi UI italiani (incluse stringhe composte come «Cinefex 4, aprile 1981»), preservando il maiuscolo integrale quando già usato; corretto anche `displayDate` della home per produrre direttamente «Aprile 1981». Cache busting: `i18n.js?v=21` nelle pagine index/session/search/titles, `theme.js?v=code2` nelle pagine che lo caricano e `library.js?v=homefix4` in home. Verificati parsing JavaScript e casi rappresentativi di date e nome del servizio; nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 18:14 CET · Localizzati i titoli delle storie nei fascicoli 1 e 2

Corretti i metadati italiani visibili in home e nella sidebar Contents dei fascicoli 1 e 2: «The Empire Strikes Back» ora appare come «L'Impero colpisce ancora»; «Star Trek: The Motion Picture» e il titolo abbreviato «Star Trek» sono resi «Star Trek – Il film»; «Alien» e «Greg Jein» restano invariati. Aggiunti i campi `stories_it` al catalogo home e `title_it` ai record `ISSUE.stories`, applicati solo quando la lingua italiana è selezionata; i titoli originali restano disponibili in inglese. Caricato `issue-localization.js` dopo `data.js` e `i18n.js` dopo la costruzione dell'interfaccia nelle sole pagine dei fascicoli 1 e 2, così da applicare i titoli italiani alla sidebar e tradurre le etichette («Stories», «Related», «Companies») senza alterare i nomi propri delle voci correlate. La stessa sequenza di caricamento è ora prescritta in RL-10 per i fascicoli futuri. `Star Wars` resta invariato. Aggiornata RL-10 in AGENTS per rendere obbligatoria questa verifica di metadati e sidebar prima della chiusura e della verifica del fascicolo nel manifest. Il manifest non è stato modificato: gli stati dei fascicoli 1 e 2 restano quelli esistenti. Verificati parsing JavaScript e JSON, selezione delle forme italiane solo in modalità IT, titoli risultanti dal localizzatore, traduzione delle etichette «02/03 STORIES», «Related» e «Companies», conservazione di `Star Wars` e cache delle pagine coinvolte. Nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 18:10 CET · Corrette le localizzazioni della sezione File locali

Corretto il pannello «Informazioni su questo lettore»: la sezione «File locali» ora viene resa con una frase italiana completa e con il collegamento al file ZIP mantenuto nella posizione corretta. La sostituzione diretta evita che le traduzioni frammentarie di «downloaded» e «issue» producano testo misto. Uniformati i riferimenti al servizio al nome esatto `archive.org` in tutte le stringhe italiane, comprese le varianti «Internet Archive», «Internet Archivio» e «Archivio.org»; resta tradotto «Archivio» quando indica la categoria editoriale. Un audit della localizzazione ha inoltre rilevato cache obsolete in `search.html` e `titles.html`: la cache di `i18n.js` è stata uniformata alla versione `v19` in index, session, search e titles; gli asset Info di search e titles sono stati riallineati a `view4`/`view2`. Verificati parsing JavaScript, output delle traduzioni interessate e assenza di varianti errate del nome del servizio nel dizionario. Non eseguita una verifica visiva nel browser. Nessun aggiornamento ROADMAP o AGENTS necessario.

## 22 dicembre 2026 alle ore 18:03 CET · Confermata la visualizzazione dei disclaimer nel Reader

L’utente ha confermato che ora funziona tutto: l’avvertenza breve sulle traduzioni IA è visibile in fondo al pannello «Comandi di lettura» e la sezione completa «AI-assisted translations» è presente nel pannello «Informazioni su questo lettore», insieme a «Independent version». La doppia collocazione è intenzionale. Nessun aggiornamento ROADMAP o AGENTS necessario: non cambia lo stato delle attività né le regole permanenti.

## 22 dicembre 2026 alle ore 18:01 CET · Ripristinato il disclaimer IA nel pannello Info

Ripristinata la sezione «AI-assisted translations» in «Informazioni su questo lettore», come richiesto. Il disclaimer breve resta anche nel paragrafo esistente in fondo a «Comandi di lettura»; le due collocazioni sono intenzionali. Aggiornata la cache di `reader-info.js` nelle pagine principale e sessione.

## 22 dicembre 2026 alle ore 18:00 CET · Consolidato il disclaimer nel pannello Comandi di lettura

Resa persistente l’avvertenza breve sulle traduzioni assistite dall’IA nel paragrafo informativo in fondo al pannello del Reader, insieme all’attribuzione e al link Archive.org, senza aggiungere righe o sezioni. Rimossa la sezione duplicata «AI-assisted translations» dal pannello Informazioni su questo lettore; resta l’informativa sulla versione indipendente. Aggiornate le cache di `i18n.js` nella sessione e di `reader-info.js` nelle pagine interessate.

## 22 dicembre 2026 alle ore 17:57 CET · Corretta la maiuscola del mese nella sidebar

La data del fascicolo nella sidebar conserva ora l’iniziale maiuscola del mese in italiano (per esempio «Marzo 1980»), mentre l’intestazione superiore mantiene il mese interamente maiuscolo. La correzione è limitata alla formattazione della data localizzata.

## 22 dicembre 2026 alle ore 17:53 CET · Reso più conciso il disclaimer delle traduzioni

Riformulata l’avvertenza già presente nel paragrafo informativo del pannello «Comandi di lettura»: «Le traduzioni italiane sono assistite dall’IA e possono contenere errori o omissioni». Il testo resta nello stesso paragrafo dell’attribuzione e prima del link ad Archive.org; non sono stati aggiunti righe, elementi o sezioni al pannello. Aggiornata la cache dello script i18n caricato dal Reader iframe. L’utente ha confermato il corretto funzionamento della verifica umana del Reader.

## 22 dicembre 2026 alle ore 17:52 CET · Aggiunto il disclaimer breve delle traduzioni

Nel testo informativo del pannello «Comandi di lettura», aggiunta in italiano una breve avvertenza sulle traduzioni assistite dall’IA, mantenendo il testo nella stessa riga/paragrafo dell’attribuzione e prima del collegamento ad Archive.org. Nessuna nuova riga o sezione. L’utente ha confermato che la verifica umana del Reader funziona.

## 22 dicembre 2026 alle ore 17:50 CET · Localizzati i mesi nel lettore

Aggiunta la conversione dei mesi inglesi in italiano per la data del fascicolo nell’intestazione superiore e nella scheda della barra laterale. La localizzazione opera sui due elementi specifici del Reader, anche quando il contenuto viene aggiornato dinamicamente nell’iframe, senza intervenire sui testi editoriali o sui dati originali del catalogo. Verificata staticamente la presenza dei selettori e la sintassi JavaScript; nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 17:20 CET · Completata la revisione delle finestre e delle sezioni nascoste

Estesa la localizzazione delle stringhe dinamiche nei pannelli di esportazione PDF singola e cumulativa, nei controlli delle cartelle locali e negli stati di avanzamento. Resi espliciti i testi italiani di tutte le sezioni della guida del lettore, comprese le istruzioni desktop e touch, il pannello per nascondere i comandi e i riferimenti ad Archive.org. Il traduttore della pagina contenitore osserva ora anche il documento dell’iframe del lettore, che ospita i dialoghi e i controlli attivi. Le esclusioni editoriali comprendono anche anteprime degli articoli e schede dei filmati, per non alterarne titoli o descrizioni. Rimosso un frammento di sostituzione troppo generico che avrebbe potuto intervenire sulla parola inglese “of” in testi non d’interfaccia. Aggiornata la cache del dizionario. Controllati staticamente sintassi JavaScript, struttura JSON, presenza delle sezioni tradotte, collegamento iframe e selettori di esclusione; nessuna verifica visiva browser eseguita.

## 22 dicembre 2026 alle ore 17:19 CET · Corretta la localizzazione dei pannelli del lettore

Il controllo dell’interfaccia attiva ha individuato la causa delle traduzioni parziali: il lettore visualizza il fascicolo in un iframe same-origin, mentre la localizzazione della pagina contenitore non raggiungeva in modo affidabile i pannelli interni e le stringhe inserite dinamicamente. Aggiunto il monitoraggio del documento del lettore e dei suoi aggiornamenti. La finestra «Comandi di lettura» viene ora ricostruita in italiano, mantenendo le varianti desktop/mobile e includendo navigazione, indice, ingrandimento, gallerie, segnalibri e istruzioni per nascondere i comandi; tradotti anche il testo di attribuzione e il collegamento ad Archive.org. Estese le traduzioni dei messaggi e delle istruzioni delle finestre PDF singole e cumulative e dello stato dei file locali. Rafforzate le esclusioni per testo editoriale, anteprime degli articoli e metadati dei filmati. Aggiornata la cache del dizionario nelle pagine principali. Verifiche statiche del codice e del catalogo; nessun controllo visivo browser eseguito.

## 22 dicembre 2026 alle ore 17:07 CET · Estesa la traduzione italiana dell’interfaccia

Esteso il dizionario runtime e il catalogo italiano con le etichette mancanti e le stringhe dinamiche della navigazione, della modalità lettura, dei comandi, delle gallerie, dei segnalibri, dei filmati, delle finestre informative, degli strumenti PDF e delle istruzioni di aiuto, comprese le sezioni visualizzate solo in determinate condizioni. Tradotti anche i messaggi dinamici di avanzamento, gli errori e le opzioni per l’esportazione singola e in blocco. Esclusi dalla traduzione automatica anche titoli editoriali, nomi di film, intestazioni degli articoli e snippet dei risultati, oltre ai testi degli articoli e alle didascalie. Corretto il caso «Mark as read» che veniva tradotto in modo frammentario («Mark come letto»). Il traduttore ora esclude esplicitamente il testo editoriale del pannello Reading View e le figure, così da limitare la localizzazione all’interfaccia. Aggiornati i riferimenti cache della libreria, della ricerca, dell’indice titoli e del lettore condiviso. La verifica effettuata è statica sul codice e sulle stringhe; non è stata eseguita una verifica visiva nel browser.

## 22 dicembre 2026 alle ore 17:01 CET · Aggiunta informativa sul progetto e sulle traduzioni

Aggiornato il pannello Informazioni, visibile dalla libreria e dal lettore, con due avvisi in inglese e italiano: il sito è una versione indipendente del Cinefex Reader e non è il sito ufficiale della rivista; le traduzioni italiane sono state realizzate con l'aiuto dell'intelligenza artificiale, possono contenere errori o parti mancanti e non sono ufficiali. Aggiunto il supporto alla lingua scelta anche nella finestra informativa della sessione di lettura. Aggiornate le versioni dei file richiamati dalla libreria e dalla pagina di sessione per mostrare subito le modifiche.


## 22 dicembre 2026 alle ore 16:53 CET · Completata la prima stesura dell'articolo 2 del fascicolo 3

Aggiunti i record italiani per le pagine 47, 48, 51, 52, 55 e 56 di *Making Beaches Out of Grains of Sand* (Jordan Fox), completando la copertura testuale delle pagine editoriali dichiarate nei riferimenti dell'articolo; la pagina 42 è solo un'apertura illustrata senza testo. Le didascalie sono state inserite nei rispettivi array `captions`, mantenendo le ripetizioni associate alle singole immagini. Il manifest è stato sincronizzato e l'issue 3 resta `in_progress`, `verified:false`. La traduzione dell'articolo 2 è pronta per la revisione editoriale, non ancora revisionata né verificata nel browser. Fonti HTML e immagini originali non sono state modificate.

## 22 dicembre 2026 alle ore 16:51 CET · Revisione editoriale del primo articolo del fascicolo 3

Completata la revisione editoriale dei 22 record associati alle pagine dell'articolo *Tauntauns, Walkers & Probots*, confrontandone testi e didascalie con il ReadingView nativo locale. Corretti due refusi nei record delle pagine 13 e 21 (forma grammaticale «un’ottantina» e termine tecnico «contromaschera»). Confermati mapping delle pagine, titoli/firma, contenuti editoriali e collocazione delle didascalie; nessuna modifica alle fonti HTML o alle immagini. La revisione editoriale dell'articolo 1 non equivale alla verifica browser finale dell'intero fascicolo: issue 3 resta `in_progress` e `verified:false`.

## 22 dicembre 2026 alle ore 16:49 CET · Proseguita la traduzione del fascicolo 3

Aggiunta la traduzione della pagina sorgente 44 del secondo articolo (*Making Beaches Out of Grains of Sand*), con le tre didascalie associate alle immagini e copertura sincronizzata nel manifest. La revisione editoriale del primo articolo è stata avviata con un controllo a campione dei record iniziali: non sono emerse omissioni evidenti nelle pagine esaminate, ma la revisione dell'intero articolo non è ancora attestata. Il terzo articolo resta da tradurre; il fascicolo rimane `in_progress` e `verified:false`. Fonti native e immagini sono rimaste inalterate.

## 22 dicembre 2026 alle ore 16:47 CET · Avviata la traduzione del secondo articolo del fascicolo 3

Creata la traduzione integrale della pagina sorgente 43 di *Making Beaches Out of Grains of Sand* (Jordan Fox), inclusi titolo, firma e testo editoriale; la pagina è registrata nel manifest. Il primo articolo del fascicolo risulta già coperto dai record italiani esistenti, mentre il secondo e il terzo richiedono ancora traduzione e confronto completo con i rispettivi ReadingView nativi. Il fascicolo resta `in_progress` e `verified:false`; non sono state modificate fonti HTML o immagini. Proseguire con le pagine del secondo articolo, mantenendo le didascalie nei rispettivi array `captions`.

## 22 dicembre 2026 alle ore 16:40 CET · Esteso e distinto l'ambito delle traduzioni

Aggiornate RD-05 e RD-07 su richiesta dell'utente. RD-05 ora copre i fascicoli 4–10, da tradurre usando i ReadingView HTML nativi dichiarati nei rispettivi `reading.js`, con verifica di integrità delle fonti. RD-07 ora copre 11–172 e distingue esplicitamente le fonti per intervallo: testi già ricostruiti per 11–40 secondo RL-09; ReadingView nativi ordinari per 41–126; ReadingView `interactive` per 127–172, subordinati a verifica individuale di idoneità.

Non presumere che 127–172 abbiano tutti lo stesso formato: l'ispezione dei metadati dell'issue 127 mostra `interactive`, mentre l'issue 172 dichiara il formato speciale `mank`. La roadmap richiede quindi verifica per ogni fascicolo e sospensione dei casi non verificabili, senza ricorrere a OCR o fonti non autorizzate. RD-12 mantiene invariato il proprio perimetro di fonti MCP, limitato a ReadingView nativi verificati e testi 11–40. AGENTS non modificato: le regole permanenti RL-07–RL-10 già disciplinano fonti native, formati e completezza; l'estensione riguarda l'ambito e la sequenza delle attività, da registrare in ROADMAP.

## 22 dicembre 2026 alle ore 16:35 CET · Allineata la gerarchia delle sezioni della roadmap

Riorganizzate anche le schede operative, non soltanto il riepilogo: RD-05, RD-07 e RD-12 sono ora raccolte in PROSSIMO nell'ordine previsto; RD-13 e RD-11 restano in PIÙ AVANTI, con RD-11 ultima per priorità minima. La scheda RD-12 conserva il gate già superato e non risulta avviata.

## 22 dicembre 2026 alle ore 16:34 CET · Superato il gate delle fonti per RD-12 e riallineata la roadmap

L'utente ha confermato la verifica umana dei testi degli issue 11–40 nel Reader: sono disponibili e leggibili. Insieme all'audit ReadingView 1–172 (505/505 record conformi) e alla conferma umana dell'apertura delle fonti native senza link corrotti, questo completa il gate delle fonti previsto da RL-08 per RD-12. La roadmap non deve più presentare RD-12 come bloccata dalla disponibilità dei ReadingView o dei testi 11–40; l'attività resta DA FARE e viene collocata dopo le priorità di traduzione, senza dichiarare avviato lo sviluppo MCP.

Riallineata la sequenza di ROADMAP: RD-05 e RD-07 precedono RD-12; RD-11 è distinta come funzione conversazionale integrata nel sito, mentre RD-12 resta il connettore MCP remoto per client AI esterni. Corrette inoltre la dipendenza superata da RD-04, il riferimento RL-06 errato in RD-07 e il riferimento storico a RD-09 in RD-03. I profili stilistici e il glossario di RD-03 sono chiariti come appunti temporanei. Nessuna modifica ad AGENTS: RL-08 definisce il gate e non contiene stato di avanzamento; la verifica utente ne attesta ora il superamento.

## 22 dicembre 2026 alle ore 16:30 CET · Chiusura RD-04 e rimozione dell'importatore temporaneo

L'utente ha completato la verifica umana nell'app Reader: non sono stati rilevati link corrotti nei ReadingView. Insieme all'importazione 82–172 conclusa senza errori e all'audit d'integrità 1–172 (505/505 record conformi, nessun file mancante o inatteso), questo completa RD-04. Rimosso dal repository l'importatore temporaneo `import_readingviews_once.py`; eliminate da AGENTS le istruzioni ormai obsolete relative alla sua presenza. RD-04 è stata rimossa dalla ROADMAP e il codice permanente è stato marcato come ritirato nel registro. Nessun HTML ReadingView è stato modificato o rimosso.

## 22 dicembre 2026 alle ore 16:27 CET · Audit ReadingView 1–172 e recupero dei codici RD

L'utente ha completato l'audit read-only 1–172, con esclusione automatica degli issue 11–40: 142 fascicoli esaminati, 505 record/file, tutti `OK`, senza `MISSING`, `MISMATCH`, `UNEXPECTED` o `READING_JS_ERROR`. L'importazione 82–172 si era conclusa con 339 file già validi, 75 nuovi file pubblicati e verificati singolarmente, 0 errori e un solo articolo senza metadati nativi: issue 113, articolo 1, formato `indexed`, correttamente escluso perché non prevede un ReadingView HTML nativo. L'integrità byte/CRC32 è quindi verificata; resta da confermare l'apertura delle fonti locali nell'app Reader.

Retro-engineering mirato della cronologia Git: le schede operative mancanti RD-05, RD-07 e RD-11 sono state recuperate dalle versioni precedenti della ROADMAP e reinserite con le rispettive descrizioni. Sono stati ricostruiti anche i significati storici dei codici ritirati: RD-01, traduzione dell'articolo 3 del fascicolo 2 (la precedente nota che lo considerava privo di una scheda storica recuperabile era inesatta); RD-02, audit e verifica finale del fascicolo 2; RD-06, verifica visiva e automazione dei badge; RD-09, verifica del loader e dei collegamenti Reader View; RD-10, indice e ricerca italiana. Le relative chiusure e motivazioni sono già documentate nelle voci storiche del CHANGELOG. RD-08 riguardava la preparazione progressiva delle fonti 41–172: la procedura è stata assorbita nell'importazione unificata RD-04, quindi il codice viene ritirato senza riutilizzarlo. RD-04 resta aperta esclusivamente per la verifica di apertura nell'app Reader e la successiva rimozione dell'importatore temporaneo.

## 22 dicembre 2026 alle ore 15:14 CET · Rilascio della cache ZIP tra fascicoli

Durante l'importazione 82–172 il Codespace è stato terminato durante il download dell'archivio dell'issue 158, dopo la pubblicazione verificata dei file degli issue 156 e 157. L'ispezione dell'importatore ha rilevato che `zip_cache` era dichiarata fuori dal ciclo degli issue e tratteneva in memoria gli archivi ZIP di tutti i fascicoli già elaborati. Spostato il rilascio della cache all'inizio di ogni fascicolo: gli archivi restano riutilizzabili tra gli articoli dello stesso fascicolo, ma non si accumulano tra fascicoli. La procedura di verifica e pubblicazione individuale non cambia.


## 22 dicembre 2026 alle ore 08:49 CET · Verifica remota ReadingView basata sul branch Git

Durante l'importazione 82–172, la verifica post-push HTTP ha segnalato come assente `issues/82/assets/3.ReadingView.html`, benché il file fosse già presente su `main`. La lettura indipendente del file dal repository ha confermato 44.567 byte e CRC32 796483558, conformi ai metadati del `reading.js`. Corretto `import_readingviews_once.py`: la verifica remota ora aggiorna il riferimento `origin/main` con `git fetch` e legge il blob con `git show` in modalità binaria, evitando falsi 404 e conversioni di newline dei servizi HTTP. La verifica resta obbligatoria prima di passare al file successivo.



## 22 dicembre 2026 alle ore 08:45 CET · Fallback API per la verifica post-pubblicazione dei ReadingView

Il primo file del lotto 82–172 è stato committato su `main`, ma la verifica immediata tramite `raw.githubusercontent.com` ha restituito temporaneamente 404. La presenza e l'integrità sono state controllate indipendentemente tramite GitHub Contents API: `issues/82/assets/2.ReadingView.html`, 58.576 byte, CRC32 276771318, conformi ai metadati del `reading.js`. Aggiornato `import_readingviews_once.py`: in caso di 404 del servizio Raw, la verifica remota ricorre alla Contents API e distingue un file realmente assente da un ritardo di propagazione. Il commit già pubblicato resta valido; il processo si era arrestato prima dell'articolo successivo, come previsto dal controllo fail-safe.

## 22 dicembre 2026 alle ore 08:40 CET · Importazione ReadingView con verifica remota dopo ogni commit

Su decisione dell'utente, modificato `import_readingviews_once.py` per pubblicare gli HTML mancanti di 82–172 uno alla volta direttamente su `main`: controllo preventivo della presenza e dell'integrità su `origin/main`; riuso degli HTML già scaricati localmente se conformi; download soltanto quando il file manca sia in remoto sia localmente; verifica byte length/CRC32 prima della scrittura e dopo la scrittura locale; commit e push isolati per singolo HTML; nuova lettura da `origin/main` e verifica byte/CRC32 dopo il push, prima di procedere. I file già presenti e conformi su `main` vengono saltati; file remoti o locali non conformi generano un errore senza sovrascrittura o cancellazione. Il processo ammette i file non tracciati delle cartelle ReadingView nell'intervallo richiesto, così da recuperare i download locali già prodotti dal tentativo interrotto. Aggiornata RD-04: niente dry-run integrale preliminare per 82–172; resta obbligatorio l'audit completo 1–172 dopo l'importazione e la verifica manuale di apertura nell'app Reader.

## 22 dicembre 2026 alle ore 07:32 CET · Corretto l'ordinamento e la gestione dei timestamp del CHANGELOG

Rilevato che alcune voci erano state etichettate con l'ora convenzionale errata `19:00` e che altre non erano state inserite nella posizione cronologica corretta. Le ore storiche ricostruibili sono state corrette usando i timestamp dei commit che hanno introdotto le rispettive modifiche; le voci datate sono state riordinate dalla più recente alla più vecchia, ed è stata corretta anche l'intestazione con il duplicato `ore ore`. Aggiornata RL-20 in `AGENTS.md`: prima di ogni nuova voce è obbligatorio acquisire l'ora dalla sorgente temporale, usare `Europe/Rome`, vietato ogni orario-segnaposto e obbligatorio inserire le voci in ordine cronologico decrescente. Se l'ora non è verificabile, non va inventata. Nessuna voce della sezione `Cronologia precedente` è stata modificata.

## 22 dicembre 2026 alle ore 07:27 CET · Audit ReadingView 1–81 superato integralmente

Dopo il caricamento dei file mancanti fino all'issue 81, l'utente ha eseguito `scripts/audit_readingview_integrity.py` sul branch `main`, intervallo 1–81 con esclusione automatica 11–40. Esaminati 51 fascicoli e 300 record/file: 300 `OK`, 0 `MISSING`, 0 `MISMATCH`, 0 `UNEXPECTED`, 0 `READING_JS_ERROR`. Tutti i ReadingView attesi risultano presenti e conformi a byte length e CRC32; nessun HTML inatteso. Report locale: `/tmp/readingview-integrity-1-81-final.json`. L'esito chiude la verifica d'integrità del blocco fino all'81 e conferma che non risultano file attesi saltati nell'inventario dei `reading.js`. RD-04 resta aperta: il prossimo passo è il dry-run dell'importatore unificato per gli issue 82–172; non è ancora iniziato alcun download di quel blocco.


## 22 dicembre 2026 alle ore 07:24 CET · Unificato l'importatore ReadingView e rimosso lo script dedicato

L'importatore `import_readingviews_once.py` è stato corretto per includere tutti gli articoli che dichiarano `source`, `sourceBytes` e `sourceCrc`, senza filtro sul campo `format`: sono quindi coperti anche ReadingView `interactive`, `mank` e formati equivalenti. Lo script gestisce HTML diretti e membri HTML di ZIP su archive.org, retry, cache degli archivi, verifica byte length/CRC32 prima e dopo la scrittura, skip dei file già conformi e protezione degli asset preesistenti. In caso di push rifiutato interrompe il lotto senza proseguire con working tree sporco e conserva il file verificato per il riallineamento. Rimosso `import_readingviews_127_172_once.py`; aggiornati RL-07, la documentazione degli strumenti e RD-04 per imporre prima l'audit 1–81, poi dry-run/import 82–172 e audit finale.


## 22 dicembre 2026 alle ore 06:53 CET · Primo audit ReadingView e correzione del parser URL

Eseguito in Codespaces l'audit read-only degli issue 1–81, con esclusione automatica degli issue 11–40: 51 fascicoli esaminati, 310 record/file, con 96 `OK`, 194 `MISSING`, 0 `MISMATCH`, 10 `UNEXPECTED` e 10 `READING_JS_ERROR`. I dieci errori riguardano le fonti degli issue 41–44, i cui URL contengono uno slash codificato (`%2F`) nel nome del membro ZIP. Il parser estraeva il basename prima di decodificare l'URL, facendo fallire il riconoscimento e classificando erroneamente come inattesi i dieci HTML locali corrispondenti. Corretto `source_filename()` per decodificare prima il percorso completo e ricavare successivamente il basename. Nessun file HTML è stato modificato; non è stato rilevato alcun mismatch tra i file riconosciuti. Il conteggio dei mancanti resta provvisorio finché l'audit non sarà ripetuto con la versione corretta dello script. La ROADMAP RD-04 è stata aggiornata: prima di riprendere l'importazione 82–126 occorre aggiornare il Codespace, ripetere l'audit e analizzare gli esiti definitivi.


## 22 dicembre 2026 alle ore 06:46 CET · Preparato audit automatico d'integrità ReadingView

Aggiunto `scripts/audit_readingview_integrity.py` per controllare in un'unica esecuzione i ReadingView del checkout locale: legge i metadati da ciascun `issues/<n>/reading.js`, ricava il nome del file dal campo `source` e confronta dimensione e CRC32 effettivi con `sourceBytes` e `sourceCrc`. L'intervallo predefinito è 1–172, così lo stesso script potrà essere riutilizzato a caricamento completato; per l'audit corrente fino all'issue 81 si specificano esplicitamente gli estremi. Gli issue 11–40 sono sempre esclusi. Il report distingue `OK`, `MISSING`, `MISMATCH`, `UNEXPECTED` e `READING_JS_ERROR`, con output testuale e JSON. È uno strumento read-only: non scarica, corregge, elimina o sovrascrive asset. Il controllo puntuale già eseguito sull'issue 81 è conforme (57.284 byte; CRC32 509215085); l'audit completo deve ancora essere eseguito nel Codespace sul checkout aggiornato di `main`. L'apertura nell'app Reader resta fuori dall'audit e sarà eseguita manualmente dall'utente.

## 22 dicembre 2026 alle ore 06:37 CET · Avvio audit d'integrità dei ReadingView fino all'issue 81

Prima di riprendere l'importazione dal lotto 82–126, viene eseguito un audit read-only dei ReadingView già presenti su `main` per gli issue 1–81, esclusi 11–40. Il precedente controllo aveva contato i percorsi HTML, ma non aveva confrontato i byte effettivi con `sourceBytes` e `sourceCrc` nei rispettivi `reading.js`; quel conteggio non equivale quindi a una verifica d'integrità. L'audit distingue file validi, mancanti e non conformi e non modifica né sovrascrive gli asset esistenti. L'apertura effettiva nell'app Reader resta una verifica separata.

## 22 dicembre 2026 alle ore 06:28 CET · Corretto il conteggio ReadingView degli issue 1–66

Il conteggio precedente era incompleto perché considerava soltanto il blocco 41–66. La verifica del tree completo di GitHub (branch main, non il solo log dei commit) rileva **36 fascicoli con almeno un HTML ReadingView, per un totale di 57 file** tra gli issue 1 e 66: issue 1–10 = 10 fascicoli e 23 file; issue 41–66 = 26 fascicoli e 34 file; issue 11–40 = nessun HTML ReadingView nativo previsto. La ROADMAP RD-04 è stata corretta con questi totali. Il lotto 67–126 resta in corso e non è conteggiato come completato.

 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 22 dicembre 2026 alle ore 06:26 CET · Ripreso il caricamento ReadingView dal fascicolo 67

Dopo il push rifiutato durante il lotto precedente, il Codespace è stato riallineato con `origin/main` tramite fetch e rebase senza conflitti; il push dei commit locali è riuscito. La verifica del tree GitHub mostra 34 HTML ReadingView nei fascicoli 41–66: i fascicoli 41–45 erano già presenti e i 21 fascicoli 46–66 risultano ora pubblicati. L'utente ha avviato il lotto 67–126; al momento di questa nota non è ancora disponibile il riepilogo finale e non si considera completata la copertura 5–126. La ROADMAP RD-04 è stata aggiornata per ripartire dal lotto 67–126 e mantenere il successivo lotto 127–172 separato.



## 22 dicembre 2026 alle ore 06:07 CET · Pubblicati e documentati gli script temporanei ReadingView

Aggiunto in root `import_readingviews_127_172_once.py`, limitato agli issue 127–172: include le fonti HTML dichiarate anche come `interactive` o formati equivalenti, valida dimensione e CRC32, isola gli errori per articolo e pubblica ogni file verificato con commit separato. Aggiornato `AGENTS.md`: RL-07 ammette temporaneamente i due script di importazione nella root e la nuova sezione finale ne documenta nome, scopo e rimozione richiesta al termine della procedura. Nessuna importazione è stata eseguita da questa modifica; l'esecuzione resta da effettuare in Codespaces.
## 22 dicembre 2026 alle ore 06:03 CET · Preparato importatore monouso per i ReadingView 127–172

Preparato uno script autonomo da eseguire una sola volta in Codespaces, fuori dal repository (`/tmp/import_readingviews_127_172_once.py`). A differenza dello script generico già presente in root, include le voci con fonte e impronte anche quando `format` è `interactive` o altro formato, limita le risorse a HTML diretti o membri HTML di ZIP su archive.org, isola gli errori per articolo, applica retry ai download, verifica byte length/CRC32 e pubblica un file per commit. Non modifica pipeline né fonti; esclude 11–40 e non sovrascrive asset esistenti. La ROADMAP RD-04 ora specifica i passaggi in Codespaces e i gate residui. Lo script è stato generato e controllato sintatticamente nel processo di preparazione, ma non è stato eseguito né sono stati caricati file 127–172.

## 22 dicembre 2026 alle ore 06:00 CET · Caricamento ReadingView 5–126 in corso e fix residuo per 127–172

L'utente ha avviato in Codespaces il caricamento effettivo dei ReadingView per gli issue 5–10 e 41–126. La ROADMAP RD-04 distingue ora questa fase dal lavoro ancora necessario sugli issue 127–172: alcune relative fonti HTML sono dichiarate nei `reading.js` con formato `interactive` (e altri formati non `native`), quindi il filtro originale dello script, limitato a `format == "native"`, le escludeva. Prima di procedere su 127–172 occorre correggere il filtro usando la presenza di `source`, `sourceBytes` e `sourceCrc`, verificando che ogni risorsa sia un ReadingView HTML, e completare la gestione degli errori per articolo. Il caricamento 5–126 è stato avviato dall'utente ma il suo esito, i file effettivamente pubblicati e le verifiche GitHub non sono ancora stati controllati indipendentemente. Restano esclusi gli issue 11–40; ogni file nuovo già caricato e verificato deve essere conservato.

## 22 dicembre 2026 alle ore 05:20 CET · Completato il download del dry-run ReadingView

L'utente ha comunicato che la fase di download avviata con `python /tmp/import_readingviews_once.py --dry-run` in Codespaces è terminata. La ROADMAP RD-04 registra il download concluso, ma mantiene l'attività IN CORSO: l'output completo non è ancora stato esaminato e non è quindi possibile attestare che tutte le fonti previste siano state scaricate/estratte o abbiano superato byte length e CRC32. Nessuna importazione effettiva, scrittura di asset, commit o push è autorizzata sulla sola base del download. Prossimo passaggio: acquisire e controllare il riepilogo completo del dry-run, quindi decidere se procedere all'importazione effettiva. Restano esclusi issue 1–4 e 11–40; ogni ReadingView nuovo già caricato e verificato dovrà essere conservato in caso di errore successivo.

## 22 dicembre 2026 alle ore 05:11 CET · Inserita RD-13 per le prestazioni di caricamento delle immagini

Aggiunta alla ROADMAP RD-13, con priorità media, per ridurre i tempi di caricamento delle immagini nell'app italiana e inglese senza comprometterne la qualità visiva. L'attività parte da misurazioni e diagnosi; richiede di preservare gli asset originali, confrontare eventuali varianti con le immagini di partenza e verificare i risultati su desktop e mobile, con cache fredda e calda. Non sono state apportate modifiche al codice o alle immagini.

## 22 dicembre 2026 alle ore 04:22 CET · Avvio del dry-run per l'importazione una tantum dei ReadingView

L'utente ha avviato la procedura autorizzata da RL-07 in GitHub Codespaces. Il primo tentativo si è interrotto correttamente perché lo script temporaneo non tracciato si trovava nella root del repository e rendeva sporco il working tree. Lo script è stato quindi spostato fuori dal repository in `/tmp/import_readingviews_once.py`; il dry-run è stato rilanciato ed è attualmente in esecuzione con download delle fonti. Nessun risultato finale è ancora disponibile e non è stata autorizzata né avviata l'importazione effettiva: nessun asset nuovo, commit o push è da considerarsi eseguito in questa fase.

Il perimetro documentato è issue 5–10 e 41–172; issue 1–4 esclusi perché già caricati e verificati, issue 11–40 esclusi. Il passo successivo è attendere l'output completo del dry-run, controllare fonti, byte length e CRC32, poi verificare Git e i permessi di push prima dell'importazione effettiva. I ReadingView nuovi già caricati e verificati devono essere conservati anche in caso di errore successivo; il rollback può rimuovere soltanto file nuovi non verificati. La verifica nell'app Reader resta successiva all'importazione.

## 22 dicembre 2026 alle ore 04:10 CET · Conservazione dei ReadingView verificati durante il rollback

Su ulteriore decisione dell'utente, RL-07 è stata precisata: un errore nella procedura una tantum non deve rimuovere i ReadingView nuovi che siano già stati caricati e verificati byte/CRC32; il rollback può rimuovere soltanto i file nuovi non verificati, senza toccare asset preesistenti. L'ambiente di esecuzione non riesce al momento a risolvere i domini esterni (DNS), quindi non è stato possibile scaricare Archive.org e nessun ReadingView è stato estratto o caricato. È stato predisposto fuori dal repository uno script locale temporaneo che scarica le sole fonti dichiarate, verifica byte/CRC32 e pubblica ogni HTML verificato separatamente su `main`, senza sovrascritture; lo script è stato sottoposto a controllo sintattico e ai test locali dei parser URL. Non sono stati aggiunti script, workflow o automazioni permanenti al repository.

## 22 dicembre 2026 alle ore 03:57 CET · Annullato il prototipo MCP basato sull'indice testuale generico

Su decisione esplicita dell'utente, rimossi integralmente il generatore del corpus precedente, i relativi test, il Worker, le configurazioni e le dipendenze MCP. Rimossi anche dalla pipeline Pages i build, i test e il dry-run del prototipo: il sito torna a non avere dipendenze dal progetto MCP. Il prototipo precedente usava assets/data/search/text come fonte e non è approvato per il connettore futuro; nessuno dei suoi file, risultati, conteggi o implementazioni va riutilizzato. La roadmap RD-12 è stata riportata a DA FARE e subordinata al caricamento, alla verifica d'integrità e all'apertura nell'app di tutti i ReadingView HTML nativi previsti dal catalogo, oltre alla verifica dei testi editoriali già presenti per gli issue 11–40. Regola permanente aggiunta ad AGENTS RL-08: il futuro MCP potrà basarsi esclusivamente sui ReadingView HTML nativi locali verificati e sui testi già disponibili per 11–40; è vietato qualsiasi corpus OCR o derivato da indici non autorizzati. Nessun endpoint MCP è stato pubblicato.

## 22 dicembre 2026 alle ore 03:50 CET · Primo Worker MCP e build verificato

Aggiunti mcp/worker.js, mcp/package.json, mcp/wrangler.toml e mcp/README.md. Il Worker usa Cloudflare Agents SDK 0.37.1 con MCP Server/Client 2.4.0 e trasporto Streamable HTTP stateless; espone search_catalog, get_article, get_page e get_issue, tutti read-only. La ricerca usa i postings inglesi, AND, frasi, fino a tre varianti inglesi, filtri per fascicolo/anno, ranking deterministico e paginazione. Gli estratti sono limitati; i risultati dichiarano la granularità page_text, senza distinguere artificialmente prosa e didascalie. Le richieste di ricerca sono limitate a 15 shard e 24 fascicoli candidati per chiamata; eventuale copertura ridotta viene dichiarata.

Il dry-run Wrangler è passato nella pipeline Pages run 361: bundle 1.247,40 KiB, 217,07 KiB gzip. Nella stessa esecuzione il build rigoroso del corpus è riuscito: 172 fascicoli, 14.864 pagine, 81.692 termini, 878 shard, 68 MB. Il workflow copia mcp/ in /tmp prima di installare le dipendenze, per non includere node_modules nell'artefatto GitHub Pages. Un run precedente che installava le dipendenze nella directory del repository è stato annullato prima della pubblicazione Pages; il run successivo è terminato con successo.

Il codice non è ancora stato collegato a un bucket R2 reale: il nome in wrangler.toml è provvisorio, non esistono credenziali Cloudflare configurate e non è stato pubblicato alcun endpoint. Restano da implementare upload atomico/versionato del corpus, rate limiting e protezioni antiabuso; non sono ancora stati eseguiti MCP Inspector o test end-to-end su ChatGPT e Claude. Non distribuire il Worker in questa fase.



## 22 dicembre 2026 alle ore 03:44 CET · Inventario reale del corpus inglese per RD-12

Aggiunto mcp/build_corpus.py, che riutilizza esclusivamente gli indici inglesi già presenti in assets/data/search/text/, il catalogo e i metadati issues/<n>/reading.js: nessun OCR, download o contenuto italiano. Il builder associa le pagine agli articoli tramite gli indici esistenti, produce JSON per fascicolo e shard lessicali, e genera link Reader nel formato verificato ?reading=text#page=<ref>. Aggiunti tre test unitari e i relativi controlli nella pipeline Pages. Il primo build reale ha prodotto 172 fascicoli, 14.864 pagine, 81.692 termini, 878 shard e 68 MB; non sono emerse lacune di copertura a livello di fascicolo. La pipeline è stata aggiornata per ripetere il build in modalità rigorosa, fuori dalla directory pubblicata su Pages. L'indice sorgente aggrega il testo per pagina e non consente una distinzione affidabile tra prosa e didascalie: il corpus mantiene quindi la granularità page_text, senza inventare classificazioni.

Valutato Cloudflare Workers + R2 come candidato, non ancora approvato: la quota R2 Free documentata è ampiamente sufficiente per 68 MB, mentre il limite di 10 ms CPU per richiesta del piano Workers Free richiede benchmark. Cloudflare Agents SDK v2 createMcpHandler stateless è il candidato per Streamable HTTP; server, bucket e distribuzione remota non sono ancora implementati o pubblicati.




## 22 dicembre 2026 alle ore 03:38 CET · Avvio dello sviluppo MCP e verifica delle superfici mobile

Su richiesta dell'utente, RD-12 è passata da DA FARE a IN CORSO ed è stata portata in ADESSO, in parallelo alla traduzione del fascicolo 3. La fase di collegamento ai client è stata aggiornata sulla base della ricerca documentale: ChatGPT mobile non supporta la connessione MCP diretta; va sperimentato separatamente il percorso ChatGPT Remote, che richiede un computer host attivo. Anthropic documenta invece i connettori MCP remoti nell'app Claude iOS/Android, con configurazione mobile ancora in beta; il piano prevede di configurare prima dal web e verificare l'uso dall'app senza computer acceso. L'avvio operativo parte dall'inventario del corpus inglese esistente e da un prototipo, senza introdurre traduzioni o indicizzazione italiana. Nessun server remoto è ancora pubblicato.

## 22 dicembre 2026 alle ore 03:33 CET · Limite ChatGPT MCP su dispositivi mobili

Aggiornata la fase di collaudo RD-12 sulla base della documentazione ufficiale OpenAI: le connessioni MCP personalizzate sono dichiarate disponibili su ChatGPT web; la FAQ specifica che non è possibile collegare server MCP personalizzati da mobile. Il target ChatGPT garantito dal piano è quindi il browser web. Non assumere che la connessione web si trasferisca o sia utilizzabile nell'app iOS/Android soltanto perché si accede allo stesso account. La pagina ufficiale elenca Business ed Enterprise/Edu per le connessioni MCP personalizzate; l'utente ha riferito un'esperienza positiva di connessione sul proprio account, da verificare sul server concreto senza generalizzare. Nessun codice MCP modificato.
 Le note storiche precedenti restano contesto e non richiedono riconciliazioni retroattive.

## 22 dicembre 2026 alle ore 03:31 CET · Domande italiane su corpus MCP inglese

Chiarito il requisito linguistico di RD-12: l'utente deve poter interrogare in italiano il corpus che, nella prima versione, resta esclusivamente inglese. Il modello conversazionale del client traduce/espande la query breve in inglese prima della ricerca e restituisce la sintesi in italiano; il server restituisce estratti inglesi e riferimenti verificabili. Non si traducono né si indicizzano preventivamente gli articoli italiani. La roadmap include ora test cross-lingua e casi d'uso italiani/inglesi. La ricerca documentale ha confermato che la traduzione delle query è una strategia consolidata di cross-language information retrieval, ma l'efficacia va misurata sul lessico Cinefex/VFX. Nessun codice MCP è stato implementato.


## 22 dicembre 2026 alle ore 03:29 CET · Prima versione MCP limitata al corpus inglese

Riformulata RD-12 su decisione dell'utente: le fasi iniziali e il primo MCP useranno esclusivamente i contenuti editoriali inglesi e i relativi metadati. Rimossa l'integrazione italiana dal perimetro di inventario, schema, ricerca, server e collaudo iniziali. L'eventuale corpus italiano sarà valutato soltanto dopo il collaudo dell'MCP inglese e una decisione esplicita dell'utente; non verrà aggiunto automaticamente. Nessun codice applicativo o infrastruttura è stato modificato.


## 22 dicembre 2026 alle ore 03:26 CET · Confermata la connessione MCP personalizzata su ChatGPT

L'utente ha verificato direttamente che il proprio account ChatGPT consente di collegare un server MCP personalizzato. Aggiornata RD-12: rimossa l'ipotesi che l'accesso ChatGPT personale possa essere un blocco; resta da collaudare il server Cinefex effettivo su ChatGPT e Claude, inclusi trasporto, autenticazione e chiamate agli strumenti. La conferma riguarda la possibilità di collegare MCP nell'account dell'utente, non certifica ancora la compatibilità del futuro endpoint né il funzionamento dei tool. Nessun codice server o infrastruttura è stato creato in questa modifica.

## 22 dicembre 2026 alle ore 03:24 CET · Priorità alta per MCP remoto multipiattaforma

Aggiunta RD-12 per progettare e realizzare un server MCP remoto del fork, con corpus editoriale inglese primario e traduzioni italiane integrative. La ricerca preliminare delle specifiche e della documentazione ufficiale indica Streamable HTTP come trasporto remoto comune; Claude supporta custom connector remoti, mentre la connessione MCP personalizzata in ChatGPT web è attualmente limitata ai workspace Business ed Enterprise/Edu. La compatibilità effettiva va quindi verificata sulla superficie e sul piano ChatGPT disponibili, senza promettere supporto all'account personale. Cloudflare Workers è un candidato serverless da valutare, non una scelta approvata. L'impostazione iniziale è read-only e retrieval lessicale sul corpus del fork: niente LLM server-side, embeddings o fine-tuning nella prima versione; il modello client formula la risposta a partire dagli estratti con riferimenti. Nessun server, codice applicativo o hosting è stato creato o attivato in questa fase.
## 22 dicembre 2026 alle ore 03:20 CET · Correzione delle didascalie della pagina 37 dell’issue 3

Il controllo incrociato del numero di didascalie per pagina ha rilevato un’associazione incompleta nel record 037: sostituite le didascalie con le tre corrispondenti alle immagini della pagina sorgente 37. La didascalia della pagina sorgente 38 resta nel record 038. Nessuna modifica alle immagini o alla fonte HTML.

## 22 dicembre 2026 alle ore 03:18 CET · Traduzione issue 3, apertura e pagine 34, 37, 38 e 41

Aggiunto il record della pagina di apertura 4 con titolo, sottotitolo, nomi dei collaboratori e firma tradotti; aggiunti i record completi delle pagine 34, 37, 38 e 41 del primo articolo, comprese le didascalie, la biografia e i crediti finali. Aggiornata la copertura del manifest. Il primo articolo richiede ancora una verifica di copertura pagina per pagina rispetto alla fonte prima di considerarlo concluso; il fascicolo resta in corso e non verificato. Fonti e immagini originali inalterate.

## 22 dicembre 2026 alle ore 03:13 CET · Traduzione issue 3, pagine 29–33

Aggiunti i record italiani per le pagine 29, 30, 32 e 33 del primo articolo, *Tauntauns Walkers & Probots* (Paul Mandell), traducendo integralmente i blocchi editoriali presenti e le didascalie. Aggiornata la copertura del manifest; il fascicolo resta in corso e non verificato. Fonti HTML e immagini originali inalterate.

## 22 dicembre 2026 alle ore 03:12 CET · Traduzione issue 3, pagine 18, 21, 22, 25 e 26

Aggiunti i record italiani per cinque pagine del primo articolo, *Tauntauns Walkers & Probots* (Paul Mandell), con testo editoriale e didascalie tradotti dalla fonte ReadingView nativa. Aggiornata la copertura del manifest; il fascicolo resta in corso e non verificato. Nessuna modifica alla fonte HTML o alle immagini originali.

## 22 dicembre 2026 alle ore 03:05 CET · Chiusura RD-06: pipeline di sincronizzazione dei badge

La run GitHub Actions `50950318253` (commit `5e1c5e59175f26b4ffcd732b14c06536c20c3868`) si è conclusa con `success`. Tutti i passaggi del job `deploy` sono riusciti: sincronizzazione del manifest, test dell'automazione, validazione del repository e Reader View, build dell'indice italiano e pubblicazione GitHub Pages. RD-06 è chiusa; nessuna verifica visiva aggiuntiva è necessaria, poiché era già stata confermata dall'utente.

## 22 dicembre 2026 alle ore 03:01 CET · Automazione dello stato dei badge di traduzione

La verifica visiva dei badge è stata confermata dall'utente per home/Fascicoli, Esplora e Cerca; modalità inglese e assenza del badge per i fascicoli completati risultano corrette. RD-06 è stata quindi ristretta alla sincronizzazione automatica dei dati. Introdotto `scripts/sync_translation_status.py`: deriva `translated_pages`, `not_started` e `in_progress` dai record JSON reali; non assegna mai `completed` né `verified: true`, che restano subordinati alla verifica finale e alla conferma esplicita dell'utente. La pipeline Pages esegue sincronizzazione, controllo di coerenza e test dedicati prima della pubblicazione. AGENTS RL-13 definisce la procedura normativa; ROADMAP RD-06 registra il lavoro automatizzato residuo.

## 22 dicembre 2026 alle ore 02:56 CET · Traduzione pagina 17 del primo articolo del fascicolo 3

Aggiunto il record italiano della pagina sorgente 17 di *Tauntauns Walkers & Probots* (Paul Mandell), traducendo integralmente il testo editoriale e la didascalia dalla fonte ReadingView nativa già presente nel fork. Aggiornato il manifest con la pagina 17; stato del fascicolo mantenuto `in_progress` e `verified: false`. Nessuna modifica alla fonte HTML, alle immagini o al renderer. La verifica umana/browser resta rinviata alla conclusione dell'intero fascicolo, secondo RL-12.

## 22 dicembre 2026 alle ore 02:52 CET · Timestamp della mappatura storica RL

Aggiunta data e ora locali alla sezione «Mappatura dei codici precedenti» di AGENTS.md, senza modificare le corrispondenze o la numerazione corrente. Nessuna modifica alle regole operative o al codice.

## 22 dicembre 2026 · 02:50 CET · Correzione priorità iniziali delle regole AGENTS

Corretto l'ordine iniziale su indicazione dell'utente: RL-01 è «Lingua» e RL-02 è «Precedenza e conflitti», mantenute come prime due regole. La gerarchia normativa e la lettura obbligatoria di AGENTS passano a RL-03; repository canonico e autonomia operativa diventano RL-04 e RL-05. Le regole RL-06–RL-21 conservano i rispettivi codici. Aggiornati indice, sezioni e mappatura storica; nessuna modifica a ROADMAP o codice applicativo.

## 22 dicembre 2026 alle ore 02:49 CET · Audit e rinumerazione delle regole AGENTS

Eseguito l'audit completo di AGENTS.md e riorganizzate le regole per priorità operativa, rinominandole in sequenza da RL-01 (gerarchia normativa) a RL-21 (commit e resoconto). Accorpate le sovrapposizioni tra gerarchia, responsabilità documentali, fonte unica, revisione Markdown e gestione del CHANGELOG; distinti i controlli editoriali, l'integrità del Reader e le verifiche tecniche. Corretti anche il riferimento alla catalogazione delle fonti e i rimandi ai codici nella ROADMAP. I codici storici RL-22, RL-23, RL-24 e RL-26 restano ritirati e riservati. Nessun codice applicativo, traduzione, fonte o stato operativo è stato modificato.

## 22 dicembre 2026 · 02:49 CET · Registro RD in fondo alla ROADMAP

Recepita la disposizione dell'utente: il registro permanente dei codici RD è ora l'ultima sezione della ROADMAP e la relativa tabella ne costituisce l'ultima riga. RL-14, RL-16 e RL-28 precisano questa collocazione vincolante. Il registro mantiene esclusivamente codice e stato; nessuna attività o contenuto operativo è stato modificato.


## 22 dicembre 2026 · 02:45 CET · Gerarchia normativa e riordino di AGENTS

Riorganizzato AGENTS per priorità operativa e aggiunta RL-29: gerarchia esplicita piattaforma → richieste utente → AGENTS → tutti gli altri file del repository. AGENTS va letto nella versione corrente di main prima di ogni risposta o operazione; gli altri documenti non possono derogarne le regole. Razionalizzate le sezioni, separati i codici ritirati e chiariti i confini tra revisione documentale circoscritta e audit generale. Nessuna modifica applicativa o alla ROADMAP.


## 22 dicembre 2026 · 02:41 CET · Ripristinata la separazione semantica dei tre documenti

Il registro permanente RD è stato spostato da AGENTS.md a ROADMAP.md, sua sede corretta: in ROADMAP conserva esclusivamente codice e stato, senza note descrittive, schede concluse o cronologia. AGENTS.md contiene esclusivamente regole e ora RL-16 indica la sede corretta; RL-28 impone una verifica congiunta della separazione semantica prima di ogni modifica ai tre documenti. CHANGELOG registra soltanto l'errore corretto e l'intervento effettivo. La precedente voce delle 02:40 descrive il passaggio intermedio e va letta come superata da questa correzione. La tabella della ROADMAP è stata ridotta ai soli campi codice/stato per rispettare il perimetro definito da RL-28.


## 22 dicembre 2026 · 02:40 CET · Registro permanente dei codici RD

Aggiunto in AGENTS.md un registro non eliminabile dei codici RD assegnati, con stato attivo o ritirato. RL-16 ora impone di consultare e aggiornare il registro prima di assegnare nuovi codici e alla chiusura delle attività: la rimozione delle schede concluse dalla ROADMAP non può più far perdere la memoria degli identificatori. Registrato RD-01 come ritirato per prudenza perché non compare una scheda storica recuperabile; nessun codice esistente viene riassegnato. Corretta inoltre la tabella ROADMAP eliminando una riga ADESSO vuota duplicata e la seconda occorrenza incoerente di RD-03 in PROSSIMO.


## 22 dicembre 2026 · 02:36 CET · Traduzione issue 3, pagine 13–14

Aggiunte le traduzioni editoriali e le didascalie delle pagine 13 e 14 del primo articolo, *Tauntauns Walkers & Probots*. Aggiornato il manifest; il lavoro sull'articolo resta in corso. Fonti HTML e immagini originali inalterate.


## 22 dicembre 2026 · 02:34 CET · Traduzione issue 3, pagine 9–10

Completate le traduzioni editoriali e le didascalie delle pagine 9 e 10 del primo articolo, *Tauntauns Walkers & Probots*. Aggiunti i record JSON e aggiornato il manifest; la lavorazione dell'articolo e del fascicolo resta in corso. Nessuna fonte HTML o immagine originale è stata modificata.


## 22 dicembre 2026 alle ore 02:31 CET · Chiusura RD-09 e avvio della traduzione del fascicolo 3

- La revisione mirata di `reader-content.js` conferma che gli href HTTP(S), `mailto:`, `ns://Page/`, `ns://Video/` e `reader://state/` sono preservati e instradati al router condiviso; `reader.js` gestisce le destinazioni interne e apre i collegamenti HTTP(S)/mailto. Non è emerso un difetto concreto e non sono state necessarie modifiche al codice.
- La pipeline Pages eseguita sullo stato corrente ha completato con successo `scripts/verify-reader-view.py` e `python -m unittest discover -s scripts/reader-view -p 'test_*.py'` nel passaggio «Validate repository package and Reader View». RD-09 è quindi chiusa; nessun nuovo test o automatismo è stato introdotto.
- Avviata RD-03: il fascicolo 3 passa a IN CORSO. La traduzione procede articolo per articolo con il metodo editoriale sperimentale; la verifica browser dell'intero fascicolo resta riservata alla fine.


## 22 dicembre 2026 alle ore 02:29 CET · Chiarita la gestione manuale delle fonti 5–10

- RD-04 assegna esplicitamente all'utente il recupero e il caricamento manuale dei 13 HTML mancanti. L'agente non deve predisporre né usare script, pipeline o automazioni per scaricarli o caricarli.
- Dopo il caricamento manuale, restano all'agente la validazione di byte length e CRC32 e l'aggiornamento dello stato nel catalogo fonti. La validazione può svolgersi in parallelo alla traduzione del fascicolo 3, senza introdurre attività automatiche.


## 22 dicembre 2026 alle ore 02:23 CET · Idea futura per una ricerca conversazionale con LLM

- Aggiunta RD-11 a priorità minima per valutare una modalità di ricerca intelligente bilingue basata su un LLM gratuito, con Gemini come possibile candidato e gli esempi di interrogazioni richiesti.
- La scheda distingue il recupero contestuale (RAG) dal fine-tuning e chiarisce il vincolo di GitHub Pages: la chiave API non può essere esposta nel client; serve un proxy/serverless con segreti protetti, quote e fallback. Nessuna tecnologia o provider è ancora stato scelto.

## 22 dicembre 2026 alle ore 02:19 CET · Conferma del corretto funzionamento della ricerca italiana

- L'utente ha confermato che tutte le modalità di ricerca funzionano correttamente sul sito. La verifica funzionale manuale della ricerca italiana è quindi considerata superata; RD-10 è conclusa e rimossa dalla ROADMAP.
- Il ripristino di `snippet()` e `query.mark` resta intenzionale: non riaprire le modifiche annullate in `6989780`. I commit sugli snippet non modificavano il matching né l'insieme dei risultati.

## 22 dicembre 2026 alle ore 02:14 CET · Ripristino dell'evidenziazione precedente nella ricerca italiana

- Ripristinato `assets/js/search.js` allo stato precedente a `eb6b9b1`, eliminando `snippetItalian()` e tornando alla funzione comune `snippet()` con `query.mark`. Il commit intermedio `9ff3b4c` aveva aggiunto l'evidenziazione delle stopword nelle frasi tra virgolette, ma interveniva soltanto sulla resa degli snippet: non cambiava parsing, matching delle frasi o insieme dei risultati. Anche tale modifica è stata rimossa dal revert `6989780`.
- Aggiornata la cache key in `search.html` a `search.js?v=italian5`. Matching, indice e percorso inglese restano invariati; eventuali differenze nell'elenco delle pagine non sono spiegate da questi interventi e richiedono un'indagine separata. La verifica live dopo il deploy resta aperta.


## 22 dicembre 2026 alle ore 02:00 CET · Ripristino dell'intestazione permanente del CHANGELOG

- Ricollocati in apertura il titolo e il paragrafo introduttivo permanenti, che erano stati separati e dispersi nel corpo della cronologia.
- Aggiunta RL-27 ad AGENTS.md per impedire che futuri aggiornamenti spostino, riscrivano o rimuovano questi elementi.

## 22 dicembre 2026 alle ore 01:44 CET · Integrazione della ricerca italiana con il nuovo indice

- `assets/js/search.js` ora carica nel solo ramo italiano `assets/data/search/it/`: metadati, shard dei postings e testi pagina generati dalla pipeline Pages. Rimossa la scansione del manifest e dei JSON editoriali a ogni ricerca.
- Il ramo italiano usa lookup per token, intersezione AND, verifica delle frasi normalizzate, prefissi, filtri anno/tipo, ordinamento e paginazione; mantiene le card e i collegamenti ai Reader View esistenti.
- Il percorso inglese e il generatore inglese non sono stati modificati. Aggiornata la cache key dello script in `search.html`.
- La verifica nel sito dei casi di ricerca italiani resta aperta: il completamento funzionale è implementato, ma non va considerato convalidato nel browser finché non vengono provati query, filtri e link.

## 22 dicembre 2026 alle ore 01:40 CET · Prima generazione reale riuscita dell'indice italiano

- La pipeline Pages ha completato `build-search-it.py` sul corpus effettivo: 3 fascicoli, 92 pagine, 9.686 parole, 258 shard e indice di circa 0,66 MB. Le 92 pagine corrispondono ai record registrati per i fascicoli 1, 2 e 11, incluse le traduzioni parziali.
- Il deploy ha avuto esito positivo sia sul commit che ha introdotto la generazione sia sul successivo commit documentale. I controlli Reader View e i 6 test Python della pipeline sono passati.
- RD-10 registra completate la generazione reale e la rigenerazione completa a ogni deploy. Restano da implementare il loader dell'indice italiano e l'allineamento funzionale della ricerca; il motore italiano attuale continua a leggere manifest e JSON pagina per pagina. Il percorso inglese non è stato modificato.


## 22 dicembre 2026 alle ore 01:39 CET · Condizione per standardizzare il metodo editoriale

- Precisata RD-03 come sperimentazione limitata al fascicolo 3: il metodo non diventa automaticamente una regola generale.
- Dopo la prova, l'adozione richiede una valutazione congiunta positiva dell'utente. Solo allora la procedura approvata sarà formalizzata in AGENTS.md e applicata a tutti i fascicoli successivi ancora da tradurre; se l'esito è negativo, il metodo sarà rivisto e non esteso.
- Aggiunti rimandi condizionali alle attività future RD-05, RD-07 e RD-08. Nessuna regola permanente è stata introdotta prima dell'approvazione.

## 22 dicembre 2026 alle ore 01:36 CET · Nuovo standard editoriale per il fascicolo 3

- Estesa RD-03: la traduzione procede articolo per articolo e richiede lettura integrale della fonte, profilo stilistico specifico per autore, traduzione per significato, confronto bilingue semantico e revisione monolingue italiana.
- Il profilo non deve uniformare gli autori: interviste e citazioni mantengono le voci degli intervistati; la riformulazione non autorizza aggiunte, abbellimenti o cambiamenti d'intenzione. Le scelte tecniche confluiscono in un glossario contestuale.
- La verifica umana del Reader View resta successiva al superamento dei controlli editoriali. I fascicoli 1 e 2 restano completati e intatti; nessun loro contenuto o stato viene riaperto.

## 22 dicembre 2026 alle ore 01:28 CET · Inclusione di titoli e firme nell'indice italiano

- La seconda generazione reale è fallita sulla pagina 34 del fascicolo 1: il record ha un titolo italiano e una firma, ma `translation` e `captions` sono vuoti. Il generatore considerava soltanto testo e didascalie, escludendo quindi contenuti editoriali effettivamente presenti.
- Esteso il corpus ricercabile ai campi `heading` e `byline`, oltre a `translation` e `captions`; aggiunta la validazione dei tipi dei primi tre campi. Il testo inglese continua a non entrare nell'indice.
- La generazione reale resta non verificata: il prossimo deploy deve confermare che tutte le pagine registrate, comprese quelle con solo titolo/firma o sole didascalie, siano accettate e indicizzate.

## 22 dicembre 2026 alle ore 01:24 CET · Gestione delle pagine con sole didascalie

- La prima esecuzione reale del generatore ha raggiunto il corpus ma si è fermata sulla pagina 9 del fascicolo 1: il record è intenzionalmente caption-only (`translation` vuota, didascalie tradotte presenti).
- Corretto il generatore per accettare una pagina se contiene testo editoriale oppure almeno una didascalia; continua a rifiutare record senza contenuto ricercabile e a validare il tipo dei campi.
- La pipeline non ha pubblicato un artefatto in questa esecuzione. Ripetere la generazione reale prima di considerare conclusa la prima fase.

## 22 dicembre 2026 alle ore 01:22 CET · Generazione dell'indice italiano nella pipeline Pages

- Aggiunto alla pipeline Pages il passaggio che esegue `scripts/indexing/build-search-it.py` prima dell'upload dell'artefatto.
- Ogni deploy rigenera l'intero indice dal manifest e dai JSON italiani, includendo tutte le traduzioni registrate e parziali; nessun file inglese viene modificato e il generatore inglese non viene eseguito né alterato.
- Il risultato viene incluso nell'artefatto pubblicato, senza duplicare file generati nel repository. La prima esecuzione reale della pipeline serve a validare il generatore sul corpus corrente; l'integrazione nel motore di ricerca resta separata e successiva.

## 22 dicembre 2026 alle ore 01:20 CET · Correzione del generatore italiano

- Corretto il parser dei file registrati del corpus inglese: il formato usa chiavi tra virgolette doppie e il generatore ora legge esattamente il payload JSON senza alterare escape o newline.
- Corretta la dipendenza di RD-03: il fascicolo 2 è chiuso e verificato, quindi non deve più comparire come attività aperta né come codice di dipendenza attivo.
- Eseguito il controllo di sintassi Python e la prova isolata del generatore su fixture: completati con esito positivo. La prova sul corpus reale resta da eseguire.

## 22 dicembre 2026 alle ore 01:17 CET · Chiusura del fascicolo 2 e avvio dell'indice italiano

- L'utente ha confermato che la verifica umana/browser finale del fascicolo 2 è superata. Aggiornato subito il manifest a `status: completed` e `verified: true`; `completed_issues` passa da 1 a 2. Il fascicolo 1 era già completato e verificato.
- Rimosso RD-02 dalla ROADMAP perché concluso. Il badge «Traduzione in corso» non è un'etichetta GitHub separata: viene generato dal renderer in base allo stato del manifest; la correzione dei campi elimina il badge del fascicolo 2.
- Rafforzata RL-11: alla conferma esplicita dell'utente che la verifica finale è superata, il manifest va aggiornato subito, senza attendere una richiesta successiva.
- Avviata RD-10. Creato un generatore autonomo per l'indice italiano, separato dal generatore inglese. La prova su fixture isolata conferma che testo tradotto e didascalie entrano nell'indice, mentre il testo inglese resta escluso.
- La generazione sull'intero corpus reale e l'integrazione nel solo ramo italiano restano le fasi successive. Nessuna modifica a `search.js` o al comportamento inglese.

## 22 dicembre 2026 alle ore 01:05 CET · Conferma del caricamento Reader View del fascicolo 2

- L'utente conferma che il Reader View funziona per tutti e tre gli articoli del fascicolo 2. Registrato questo esito nella checklist RD-02; non equivale ancora alla verifica consolidata completa prevista da RL-10, che include anche la modalità inglese e gli altri controlli di resa.
- Il manifest resta `in_progress` e `verified: false`: non è stata dichiarata la chiusura del fascicolo né modificata la copertura delle traduzioni.
- Corretta anche la formulazione residua in RL-16 che prescriveva ancora la sincronizzazione meccanica a ogni modifica, in contrasto con RL-17.

## 22 dicembre 2026 alle ore 01:03 CET · Sincronizzazione bidirezionale dei documenti

- Chiarita in RL-17 la regola richiesta: ogni modifica alla ROADMAP comporta un aggiornamento contestuale del CHANGELOG e ogni modifica al CHANGELOG comporta un aggiornamento contestuale della ROADMAP, sempre nello stesso commit.
- La sincronizzazione è bidirezionale ma non comporta duplicazione: la ROADMAP mantiene stato e pianificazione; il CHANGELOG conserva gli eventi, le motivazioni e le conseguenze. Quando il contenuto sostanziale dell'altro documento non cambia, si aggiorna il relativo riferimento di allineamento.
- Aggiornati contestualmente AGENTS.md, ROADMAP.md e CHANGELOG.md. Da ora non sono ammesse modifiche isolate a uno solo dei due documenti.


## 22 dicembre 2026 alle ore 01:01 CET · Sincronizzazione documentale basata sugli eventi

- Ridefinita RL-17: ROADMAP conserva soltanto il lavoro aperto o futuro; al completamento o abbandono, l'attività viene rimossa integralmente e l'esito resta nella cronologia del CHANGELOG.
- La sincronizzazione nella stessa operazione e nello stesso commit si applica ai cambiamenti sostanziali di stato, pianificazione, dipendenze, ambito e decisioni operative. Le correzioni puramente editoriali non richiedono modifiche artificiali all'altro documento.
- Rimossi dalla ROADMAP l'obbligo di aggiornamento meccanico e il riferimento di allineamento formale. AGENTS.md, ROADMAP.md e CHANGELOG.md ora distinguono esplicitamente stato corrente e cronologia senza duplicazioni.
## 22 dicembre 2026 alle ore 00:58 CET · Correzione dello stato di verifica del fascicolo 2

- Rettificata la valutazione precedente: l'assenza di una voce riepilogativa nel CHANGELOG non significava che il confronto editoriale non fosse stato eseguito. Le sessioni di lavoro del 21 dicembre avevano già attestato il completamento editoriale degli articoli 1 e 2; i relativi commit confermano il completamento dei record e le correzioni delle pagine 34, 37 e 41 dell'articolo 2.
- L'articolo 1 era stato dichiarato completato con 10 sezioni native, 72 paragrafi e 27 didascalie. L'articolo 2 (*Miniature Giant*) era stato confrontato con la fonte HTML per testi, interviste, didascalie, biografia e crediti. Per l'articolo 3, i commit `b21437e`, `58d225d`, `cc8ab96` e `29a7e2a` documentano la traduzione integrale delle 12 sezioni native e delle didascalie; il commit `5bb0228` registra inoltre una revisione editoriale della pagina 59. L'utente conferma che i controlli editoriali dell'intero fascicolo sono conclusi.
- Corretto RD-02: non resta da ripetere l'audit editoriale; l'unico passaggio finale ancora da eseguire è la verifica umana/browser consolidata secondo RL-10. Il manifest rimane correttamente `in_progress` e `verified: false` fino a tale verifica.


## 22 dicembre 2026 alle ore 00:53 CET · Semplificazione delle regole documentali

- Ritirata RL-26 perché duplicava RL-17. Chiarita in RL-17 la distinzione: ROADMAP mantiene lo stato corrente; CHANGELOG registra solo modifiche effettive, motivazioni e conseguenze, senza ripetere schede, checklist o avanzamenti già leggibili nella roadmap.
- Nessun aggiornamento della ROADMAP: questa modifica riguarda esclusivamente la regola di documentazione.

## 22 dicembre 2026 alle ore 00:52 CET · Sincronizzazione obbligatoria tra ROADMAP e CHANGELOG

- Aggiunta RL-26 ad AGENTS.md: ogni cambiamento sostanziale di avanzamento o configurazione di un'attività in ROADMAP deve essere spiegato nel CHANGELOG nella stessa operazione e nello stesso commit. La registrazione deve chiarire motivo e conseguenze senza duplicare la scheda di lavoro.
- La valutazione iniziale si basava sulle sole voci riepilogative del CHANGELOG e non aveva considerato le conferme operative delle sessioni precedenti né l'intera sequenza dei commit di traduzione. La conclusione è stata successivamente rettificata nella voce del 00:58 CET: i controlli editoriali del fascicolo 2 risultano completati e resta soltanto la verifica umana/browser finale.
- Nessun avanzamento del fascicolo 2 è stato dichiarato né sono stati modificati ROADMAP o manifest in assenza di prove documentali sufficienti.

## 22 dicembre 2026 · 00:50 CET · Chiarimento del perimetro Reader View nella ROADMAP

- RD-09 ora separa la verifica del loader e dei collegamenti dalla raccolta delle fonti: lo switch è già confermato funzionante su tutti i 172 fascicoli e non resta un'attività aperta.
- Esplicitata la strategia per gruppi: fascicolo 4 già caricato e validato; fascicoli 5–10 in RD-04; issue 11–40 basati esclusivamente sul testo indicizzato esistente secondo RL-06; issue 41–172 con preparazione progressiva delle fonti in RD-08.
- RD-04 ristretto ai fascicoli 5–10: 13 file nativi ancora da caricare e validare (8 per 5–7 e 5 per 8–10). Nessuna modifica alle fonti o al codice applicativo.

## 22 dicembre 2026 · 00:43 CET · Allineamento della documentazione alle fonti locali e ai controlli attuali

- Aggiornato `README.md`: chiarita la priorità del ReadingView HTML locale del fork, il fallback all'URL originale esatto, il caricamento manuale delle fonti e la natura storica dei rapporti in `docs/`.
- Aggiornato `scripts/reader-view/README.md`: rimossa l'indicazione obsoleta secondo cui gli HTML nativi vengono caricati da Archive.org o dalla cartella locale selezionata; chiarita la sequenza locale-prima/fallback-originale.
- Precisato che `docs/VERIFICATION.json` è un rapporto storico ereditato dal progetto originale e non rappresenta una verifica browser corrente del fork.
- Confermato il perimetro operativo: il workflow Pages conserva il deploy e i soli controlli statici/unit test; nessun download automatico delle fonti, Playwright o audit browser è stato aggiunto.
- Nessun file applicativo, configurazione dei fascicoli 1–4, fonte nativa, traduzione o codice dello switch Page / Fit text / Reader view è stato modificato.

## 22 dicembre 2026 alle ore 00:36 CET · Ripristino della cronologia e formato temporale

- Ripristinata la cronologia storica precedente alla riorganizzazione del 21 dicembre, recuperandola dalla versione di CHANGELOG.md presente nel commit `cbd9f7cf77adac90d0300f070d69848cdd2e26f3`.
- Reintegrate le registrazioni successive documentate nei commit della repository, mantenendo distinti gli interventi e i relativi esiti.
- Corrette le date degli eventi registrati dopo le 23:00 UTC: in Italia erano già avvenuti il 22 dicembre. Le voci recenti riportano l'ora locale CET.
- Da questo aggiornamento, ogni nuova voce deve riportare data e ora locale Europe/Rome.

## 22 dicembre 2026 · 00:30 CET · Conferma dello switch su tutti i fascicoli

- L'utente ha verificato che lo switch Page / Fit text / Reader view è funzionante su tutti i fascicoli del catalogo.
- La conferma riguarda la presenza e il funzionamento dello switch; non equivale alla verifica del caricamento e della correttezza dei contenuti di ogni Reading View, che resta soggetta ai criteri RL-10 e allo stato del singolo fascicolo.
- Non intervenire sulla logica dello switch in assenza di una nuova anomalia riproducibile.

## 22 dicembre 2026 · 00:29 CET · Conferma definitiva del fascicolo 1

- Il fascicolo 1 è già stato confrontato con la fonte autorizzata: la traduzione italiana di tutti i contenuti editoriali e delle didascalie è completa al 100%.
- La verifica umana/browser consolidata era già stata eseguita e confermata dall'utente. Non va ripetuta né registrata come attività ancora da fare.
- Il manifest era già coerente sullo stato: issue 1 `status: completed`, `verified: true`, `completed_issues: 1`. I 56 identificatori in `translated_pages` corrispondono esattamente ai 56 record JSON presenti in `content/it/issues/1/pages/`.
- Correzione del metadato di destinazione nel manifest: `target_file` indicava il vecchio percorso inesistente `assets/data/search/it/text/{issue}.js`; i record attuali sono invece file per pagina in `content/it/issues/{issue}/pages/{page}.json`. Il percorso è stato uniformato nel campo per tutti i fascicoli, senza cambiare stati, copertura o contenuti delle traduzioni.
- Procedura di verifica: controlli statici e programmatici previsti da RL-13 durante il lavoro; una sola verifica umana/browser consolidata a fascicolo completo secondo RL-10. Per il fascicolo 1 entrambe le fasi sono già concluse. Non eseguire una nuova verifica umana.

## 22 dicembre 2026 · 00:26 CET · Conferma browser del ripristino dello switch e degli articoli del fascicolo 4

- **Conferma utente:** dopo il commit `4766c1282166a06813595871b9844e55e97d62e5`, lo switch Page / Fit text / Reader view è nuovamente visibile e funzionante; gli articoli del fascicolo 4 si caricano correttamente nel Reader View.
- **Causa tecnica dello switch assente:** il `SyntaxError: Missing catch or finally after try` in `assets/js/reading-view.js` impediva al browser di analizzare ed eseguire l'intero modulo condiviso. La correzione del blocco `try` aveva risolto il sorgente, ma il fascicolo 3 conservava il riferimento cache `complete3`; l'invalidazione a `complete5` ha forzato il caricamento dello script corretto.
- **Confronto con il progetto originale:** lo switch Page / Fit text / Reader view appartiene anche al Reader originale; non è una personalizzazione introdotta dal fork. Va mantenuta l'implementazione originale condivisa, senza ricostruire lo switch come componente nuovo.
- **Procedura fonti native:** il loader prova prima il file locale `issues/<n>/assets/<basename-di-source>`; solo se manca o non è raggiungibile usa il valore originale e non alterato di `source` in `issues/<n>/reading.js`. Byte length e CRC32 sono controllati contro `sourceBytes` e `sourceCrc`. I file vengono caricati manualmente; nessun recupero automatico o correzione di URL esterni.
- **Conseguenza operativa:** quando si modifica uno script condiviso, aggiornare il cache key soltanto negli indici interessati. Se lo switch manca, verificare prima gli errori di parsing JavaScript, quindi cache key e sequenza degli script; non cambiare arbitrariamente la logica di visibilità. La verifica positiva dei fascicoli 3 e 4 non equivale alla verifica di tutti i fascicoli 4–172.

## 22 dicembre 2026 · 00:22 CET · Invalidazione della cache Reader View per il fascicolo 3

- **Causa:** il fix del parser in `assets/js/reading-view.js` era già presente, ma `issues/3/index.html` continuava a richiamare lo script con il vecchio cache key `complete3`. Il browser poteva quindi riutilizzare la copia JavaScript precedente, che conteneva il `SyntaxError` e impediva la creazione dello switch.
- **Correzione:** aggiornato il riferimento del solo fascicolo 3 a `complete5`, così il browser richiede la versione corrente dello script condiviso.
- **Confronto upstream:** il modulo originale contiene la stessa inizializzazione dei controlli; la differenza rilevante nel fork è il loader delle traduzioni italiane. Non modificare la logica originale di visibilità dello switch senza una nuova causa riproducibile.

## 22 dicembre 2026 · 00:15 CET · Correzione del SyntaxError nel loader delle traduzioni

- **Causa verificata:** in `assets/js/reading-view.js`, `loadItalianTranslations()` apriva un blocco `try` senza `catch` o `finally`. Il parser JavaScript interrompeva l'intero file con `SyntaxError: Missing catch or finally after try`; di conseguenza lo switch Page / Fit text / Reader view non veniva mai creato in nessun fascicolo.
- **Correzione:** aggiunto il `catch` che azzera la Promise del manifest e rilancia l'errore. In caso di errore di caricamento, un tentativo successivo può ripartire senza lasciare in cache una Promise rifiutata.
- **Ambito:** script condiviso; non sono stati modificati i file dei singoli fascicoli. Questa è la causa concreta dell'assenza dello switch; la precedente ipotesi relativa a `CinefexReading` non era la diagnosi corretta.

## 22 dicembre 2026 · 00:09 CET · Ripristino dell'inizializzazione condivisa del Reader View

- **Problema:** un'integrazione opzionale per lo stato di lettura veniva inizializzata prima di pubblicare `window.CinefexReader`; se il modulo `CinefexReading` non era disponibile, l'eccezione interrompeva `reader.js` e il successivo `reading-view.js` non poteva creare lo switch.
- **Correzione:** pubblicata l'API del lettore prima dell'integrazione e resa quest'ultima condizionale alla presenza di `window.CinefexReading`. Il selettore Page / Fit text / Reader view non dipende più dal modulo opzionale di stato.
- **Ambito:** modifica allo script condiviso `assets/js/reader.js`, quindi valida per tutti i fascicoli. È un fix difensivo della sequenza di inizializzazione; il ripristino visivo nel browser resta da confermare.

## 22 dicembre 2026 · 00:01 CET · Reader View: fonti locali e rimozione dei controlli browser automatici

- **Decisione:** il file HTML caricato nel fork è la fonte primaria; l'URL originale già dichiarato in `reading.js` è il solo fallback. Nessun URL esterno viene corretto automaticamente e nessuna fonte viene scaricata in CI.
- **Loader:** `assets/js/reading-view.js` cerca prima `issues/<n>/assets/<filename>` e solo se non è disponibile tenta `article.source`. La verifica byte length/CRC32 continua a impedire l'uso di contenuti diversi da quelli dichiarati.
- **CI:** rimossi Playwright, Chromium, server HTTP di test, test browser globale e preparazione/download automatico delle fonti. Restano audit statico Reader View e test Python pertinenti.
- **Script rimossi:** `scripts/test-reader-browser.py`, `scripts/prepare-readingview-sources.py`, il relativo test di preparazione e il validatore di riconciliazione completa del CHANGELOG.
- **Cache:** aggiornato il riferimento a `reading-view.js` nei fascicoli dal 4 al 172; gli indici dei fascicoli 1–3 restano intatti perché verificati dall'utente.
- **Documentazione:** AGENTS definisce upload manuale, priorità locale, fallback originale e registro operativo sintetico. La ROADMAP non considera più Playwright o download automatici come criteri.

## 21 dicembre 2026 · 23:35 CET · Sincronizzazione manuale della cronologia e stato della verifica

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** registrare il commit che corregge il test di sicurezza e distinguere il fallimento del primo tentativo dal nuovo controllo ancora in corso.

**File e modifiche**
- CHANGELOG.md: registrati il commit 98b84865aa5eb77136431698986f79686b4ff46a e il run 50915448560, con la causa del fallimento e il successivo fix.
- AGENTS.md: precisata la copertura obbligatoria dei test di regressione del preparatore.
- ROADMAP.md: aggiornato il criterio tecnico di RD-09 senza dichiarare completato il ripristino.

**GitHub Actions:** il run [50915569507](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915569507) è `in_progress` all'ultima consultazione. CHANGELOG e audit statico sono superati; la preparazione delle fonti native è in corso. Test browser e deploy non sono ancora iniziati.

## 21 dicembre 2026 · 23:35 CET · Aggiornamento documentale della pipeline Pages

**Data:** 21 dicembre 2026  
**Perché:** sincronizzare manualmente la cronologia e lo stato osservato della pipeline senza interrompere il run Pages in corso.

**File e modifiche**
- AGENTS.md: aggiunta la copertura test di regressione per il parsing sicuro dei percorsi ZIP.
- ROADMAP.md: precisato che preparazione, test browser e deploy restano da completare.
- CHANGELOG.md: registrati i commit 98b84865aa5eb77136431698986f79686b4ff46a e 16a1ad015507b310e95342844e8eebe1834cc207, con gli esiti CI osservati.

**Controlli:** consultati commit e run GitHub. Aggiornamento esclusivamente documentale con [skip ci]; il run 50915569507 prosegue sul commit applicativo precedente.

## 21 dicembre 2026 · 23:33 CET · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** correggere il controllo di sicurezza che, nella prima implementazione del parsing degli URL ZIP, non riconosceva un singolo backslash codificato nel nome. Il primo test CI ha individuato la regressione prima del recupero delle fonti.

**File e modifiche**
- scripts/prepare-readingview-sources.py: controllo del backslash reso esplicito tramite il carattere `chr(92)`, così da rifiutare anche un singolo separatore Windows.
- AGENTS.md: chiarito che i nomi non sicuri includono un singolo backslash e che i casi devono avere test di regressione.
- ROADMAP.md: mantenuta aperta RD-09 e precisato che la preparazione, il browser test e la pubblicazione devono ancora concludersi.
- CHANGELOG.md: registrati il commit precedente e il risultato della prima esecuzione CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) è terminato con `failure`: CHANGELOG e audit statico erano superati, ma uno dei 10 test unitari falliva perché il controllo del backslash non riconosceva un singolo carattere. La correzione è stata introdotta in questo commit.

## 21 dicembre 2026 · 23:32 CET · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 98b84865aa5eb77136431698986f79686b4ff46a  
**Perché:** il primo fix per i percorsi ZIP decodificava correttamente i separatori %2F, ma il controllo di sicurezza del nome manteneva un confronto troppo restrittivo e non intercettava un singolo backslash codificato. La correzione rende esplicito il controllo del carattere separatore Windows.

**File e modifiche**
- scripts/prepare-readingview-sources.py: corretto il controllo dei backslash nel nome HTML, mantenendo la decodifica dell'intero percorso prima dell'estrazione del basename.
- scripts/reader-view/test_source_preparation.py: il test di regressione copre un backslash codificato nel nome.
- AGENTS.md: precisato che anche un singolo backslash rende non sicuro il nome.
- ROADMAP.md: specificato che i casi di codifica e i separatori non sicuri hanno copertura unitaria.
- CHANGELOG.md: registrati il commit precedente, il fix e lo stato osservato della relativa CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) risultava `failure` al momento della sincronizzazione; il suo esito sarà aggiornato dopo la conclusione.

## 21 dicembre 2026 · 23:05 CET · Sincronizzazione della registrazione del caricamento locale

**Commit:** 93e25eb30415c2621abf89c206d177f8a24b689b  
**Perché:** completare la registrazione del commit che aveva introdotto il caricamento locale delle fonti native e aggiornare lo stato effettivo della pipeline Pages. La sincronizzazione precedente aveva duplicato la voce del commit 3d20001; le due osservazioni dello stesso run sono ora consolidate nel suo esito finale.

**File e modifiche**
- CHANGELOG.md: registrato il commit fbe83f0124bcae7a39019e7658f4ed3814077089 con il risultato reale della pipeline; eliminata la seconda voce duplicata di 3d20001 e mantenuta la sua informazione finale.
- CHANGELOG.md: aggiunta questa voce distinta per la sincronizzazione documentale.

**GitHub Actions:** il run [50910257966](https://github.com/espdav/cinefex-reader-ita/actions/runs/50910257966) si è concluso con `failure`. I controlli CHANGELOG e Reader View statico e i 6 test Python sono riusciti; la preparazione delle fonti si è fermata su 10 URL ZIP degli issue 41–44, nei quali il percorso interno HTML contiene separatori codificati `%2F`. Sono state validate 495 fonti, di cui 487 scaricate. I test browser e il deploy sono stati saltati.

## Cronologia precedente

- **2026-12-21:** The two issue-2 native Reading View files are tracked locally at `issues/2/assets/1.ReadingView.html` and `issues/2/assets/2.ReadingView.html`; their byte lengths and CRC32 match the fingerprints in this fork's `issues/2/reading.js`. No third-party repository may be consulted for further source discovery. Next: inventory only the native sources present in this fork and proceed within the article scope defined by its own `issues/2/reading.js`.

- **2026-12-21:** Standardized the mandatory pre-translation Reading View discovery procedure in Section 2A. Rechecked issue 2 across both fork branches and both upstream branches using complete recursive Git trees, and queried GitHub path history for the two expected filenames: neither native HTML file is tracked or has path history in those repositories. `issues/2/reading.js` supplies the exact article titles/authors, expected filenames, byte lengths, and CRC32 values, but its source URLs point to prohibited Archive.org content; no download was attempted. The 72 `issues/2/pages/*.html` files are image wrappers, not editorial sources. Issue 2 remains blocked and unverified. Next: use the standardized discovery checklist for every issue and resume issue 2 only when both native HTML sources are available through an allowed source.


- **2026-12-21:** Added a shared translation-status badge to the home issue catalogue, the Esplora title cards, and both grouped-issue and individual-page results in Cerca. Bumped the affected CSS/JS asset versions so browsers do not retain cached pre-badge files. The badge reads `Non Tradotto` for every issue that is not both completed and verified; completed/verified issues display no badge. Status is read from `content/it/manifest.json`, so the UI stays synchronized with translation progress. Rechecked issue 2 source availability in the current tree and Git history: no native Reading View HTML is present, so its two legacy draft records remain uncertified. Next: resume issue 2 only if its authoritative HTML source is supplied or found; otherwise identify the next issue with native Reading View HTML.

- **2026-12-21:** Completed the translation-record coverage and source inventory pass for *Into the V’ger Maw with Douglas Trumbull*: all 24 translatable native page sections have Italian records, while page 5 is image-only. Checked the caption-only pages and the source/Italian paragraph and caption inventories on pages 14–18 and 29–33; page 31 includes its opening effects descriptions, interview, and four captions. Identified a Reader View ordering issue: translated prose was emitted before all figures, moving image groups away from their positions among the source paragraphs. Updated `reader-content.js` to interleave translated paragraphs and original figures in native source order, preserving captions inside figures and original image assets. This code change is not yet browser-verified. Issue 1 remains `in_progress`, `verified:false`, because article 2 and final Reader View checks remain. Next: run browser regression on article 1, then finish article 2 Reader View verification.

- **2026-12-21:** Completed another source-to-Italian pass on the first article's ending and found a further omission on source page 31: the two opening editorial paragraphs describing the transcendence animation and the laser-scanned exterior wormhole were absent from the Italian prose, although the later interview was present. Added both paragraphs before the existing interview text, preserving the four caption entries and their figure order. Rechecked page 29's four caption entries, page 32's opening question and interview, and page 33's closing credit against native HTML; their content is represented. Earlier checks of pages 4, 6–12, and 14–18 found no definite additional omission in this pass. Issue 1 remains `in_progress`, `verified:false`; full sentence-level review of every first-article paragraph/caption and browser Reader View regression remain outstanding. Next: continue the audit of pages 19–28 and verify the actual rendered reader, including page 31 captions.

- **2026-12-21:** Continued sentence-level comparison of first-article pages 19–28 against the native Reading View HTML. On page 19, corrected `one frame fit right in front of the other`: in context it describes the physical model sections overlapping, not a camera shot, so the Italian now reads `un elemento si inserisse perfettamente davanti all’altro`. Reviewed the current Italian text and caption records for pages 20, 22–24, 26–28; no additional definite omission was established in this pass. Coverage and manifest are unchanged. Next: continue sentence-level source comparison on the remaining first-article pages, then run real Reader View regression checks for header, text, and caption placement. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Fixed first-article header translation lookup in `reader-content.js`. Its source HTML begins with an image-only page 5 before the title on page 4, so looking up the header by `article.refs[0]` incorrectly searched translation page 5. The renderer now resolves the page number containing the native `<articleTitle>` and uses that record's translated `heading`/`byline`. JavaScript syntax check passed. Next: verify Reader View behavior and finish editorial review; no browser test is claimed.

- **2026-12-21:** Localized the first article's Reader View header in page 4's Italian record: `Nelle fauci di V’ger con Douglas Trumbull` and `Intervista di Don Shay`. The native Reader View renderer already supports translated `heading` and `byline` fields, added earlier for article 2; this change supplies the missing article 1 values without duplicating them in the body translation. Next: verify the header and caption placement in Reader View and continue the semantic audit. Issue 1 remains in progress and unverified.

- **2026-12-21:** Reconciled the page inventory against all 25 native `<page>` elements in the first article. Removed orphan records 017, 021, and 025 and their manifest entries: the source has no page elements with those numbers, and their caption text duplicates captions already present under source pages 016, 020, and 024 (which contain images labelled p17, p21, and p25). Issue 1 manifest coverage is now 56 IDs: 24 valid first-article source pages plus 32 second-article source pages. Page 5 remains image-only and its legacy OCR-derived record stays excluded. No translated source content was lost; duplicate caption arrays are removed only after confirming the corresponding captions remain under their actual source page records. Next: finish semantic comparison and Reader View tests; issue 1 remains in progress and unverified.

- **2026-12-21:** Normalized first-article page 11 to `full_page_translation` (8/8 source paragraphs) and page 33 to `full_page_translation` (closing copyright and special-effects photography credit). Localized the film title in the page 33 credit as `Star Trek – Il film`. No manifest coverage change.

- **2026-12-21:** Normalized first-article pages 9 and 10 to `caption_translation` after confirming the native source contains no editorial paragraphs and has two and one caption blocks respectively; the Italian arrays match those counts. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 27 and 28 after comparing the source inventories: page 27 has 10/10 editorial paragraphs and page 28 has 7/7. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 23 and 24 after checking the native source inventories: page 23 has 13/13 editorial paragraphs; page 24 has 4/4 paragraphs and 4/4 captions. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reviewed first-article page 19's ten-paragraph translation against the native source, refined `front snoot of a mini-mole` to `cono frontale di un Mini-Mole`, and normalized the record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Refined first-article page 20 caption 4 against the native source: clarified that the electronic shutter records up to two hundred progressively shifted images on one negative. Confirmed page 20 has seven editorial paragraphs and four captions, all represented in Italian, and normalized its record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Found and corrected a major omission in the first article. Native source page 31 contains four editorial paragraphs following its four caption groups; the Italian record previously contained only the captions. Translated all four paragraphs in full, retained the four captions, and changed the record to `full_page_translation`. This page includes the interview explanation of the proposed slit-scan warp-drive effect and why the technique was abandoned. No manifest coverage change: page 31 was already indexed. Page 20 has also been normalized to `full_page_translation`; caption 4 now more clearly describes the progressively shifted exposures. Page 19 has also been normalized to `full_page_translation`, with the lighting term `front snoot` rendered as `cono frontale`. Pages 23 and 24 have now also been normalized to `full_page_translation` after matching their 13 and 4 source paragraphs respectively. Pages 27 and 28 have now also been normalized to `full_page_translation` after matching their 10 and 7 source paragraphs respectively. Pages 9 and 10 are confirmed caption-only and now carry `caption_translation`; their two and one caption blocks respectively are represented in Italian. Page 11's eight prose paragraphs and page 33's closing photography/copyright credit are now marked `full_page_translation`; page 33's film title is localized as `Star Trek – Il film`. Next: continue semantic review of remaining first-article pages and test Reader View. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Continued review of the final article section. Compared the Italian prose structure on pages 19, 20, 23, 24, 27, and 28 with the source inventory; their paragraph counts align (10, 7, 13, 4, 10, and 7 respectively). Confirmed page 22's three captions and page 26's single caption are the only content on those source pages and normalized both records to `caption_translation`. Pages 20 and 24 retain their four captions each; page 32's restored opening question brings its prose to 11 blocks, matching the source, alongside two captions. Page 33 contains the closing copyright/photography credit. This is a structural and editorial pass, not yet final sentence-by-sentence certification of every page or a browser-rendered Reader View test. Next: continue source-level sentence and caption comparison for pages 19–28, then verify pages 32–33 in the reader.

- **2026-12-21:** Checked source-page paragraph and caption counts across the remaining first-article section (pages 19, 20, 22–24, 26–28, 32, and 33). Found a missing opening interviewer question on source page 32 (`With your motion control system?`), which had been omitted while the answer and remaining interview were present. Restored the question at the start of page 32's Italian translation and set the record to `full_page_translation`; its two caption entries remain present. The other inspected records have matching prose/caption counts, but their final semantic review is still pending. Next: continue sentence-level checks on pages 19–28 and verify the end matter on pages 32–33. Issue 1 remains in progress and unverified.

- **2026-12-21:** Audited the next first-article section against native HTML. Page 15's thirteen editorial paragraphs are represented in Italian; page 16's three prose paragraphs and four caption entries match the source (the caption groups include images labelled p16 and p17 within the same source page element); page 18 is caption-only and its single caption is translated. Normalized page 15 and 16 to `full_page_translation` and page 18 to `caption_translation`. Next: continue with source pages 19–28 and 32–33, checking text and caption-to-image order. Issue 1 remains in progress and unverified.

- **2026-12-21:** Continued the first-article audit against native source HTML. Reviewed the Italian prose on source pages 4, 6, 7, and 8 against the corresponding source paragraphs; all content is represented (some long source paragraphs are intentionally split into shorter Italian paragraphs). Confirmed page 4's nine source paragraphs, page 6's five, page 8's ten, and page 7's full nine-paragraph content despite its eleven Italian paragraph blocks. Corrected the repeated title punctuation to `Star Trek – Il film` and normalized these four records to `full_page_translation`. Together with the preceding page-boundary audit, source pages 12, 14, 29, and 31 have also been reconciled for caption placement/status. Next: continue the article audit with pages 15, 16, 18–28, and 32–33; issue 1 remains in progress and unverified.

- **2026-12-21:** Began the source audit of *Into the V’ger Maw with Douglas Trumbull*. The native HTML contains 25 page elements and no page-num 13 or 30. Source page 5 contains only an image group with no caption or editorial text. The three captions referring to printed page 13 and the interview continuation are inside the native page 12 element; the two captions referring to printed page 30 are inside native page 31, before its two page-31 captions. Existing Italian records 012, 029, and 031 already carry these source contents; no invented 013/030 records are appropriate. Normalized translation statuses for 012 (`full_page_translation`) and caption-only records 014, 029, 031 (`caption_translation`). Next: audit the remaining prose and figure/caption mappings across all native page elements; issue 1 remains in progress and unverified.

- **2026-12-21:** Completed the final content audit of *Creating an Alien Ambience*: all 32 native `<page>` sections (34–71, excluding absent page tags) have corresponding Italian records; prose paragraph counts and boundaries match source, all 50 caption blocks are translated in order, and page 71 includes the closing credits located outside its final page element. Cross-checked the caption text against the source for all caption-bearing pages and reviewed prose page-by-page across the article. The audit exposed one Reader View presentation issue on page 34: the article title and byline were also being repeated as body text while the header remained English. Added optional translated `heading`/`byline` support to the native Reader View header and moved the page 34 byline into its dedicated JSON field, leaving the page translation body empty. The page-by-page structural audit confirms 32/32 prose paragraph counts (including the expected additional closing-credit paragraph on page 71) and 50/50 caption entries. Next: run package and Reader View regression checks, then resume the first article's unresolved pages (5, 13, 30). Issue 1 remains `in_progress`, `verified:false` because the first article is not yet fully audited.

- **2026-12-21:** Completed a structural and caption-to-source audit across all 32 native page sections of *Creating an Alien Ambience* (source page numbers 34–71, excluding numbers with no `<page>` section). Every source prose paragraph has a corresponding Italian paragraph; page 71 additionally includes the closing publication credits outside the final page element. All source caption blocks match the Italian caption arrays in count and order, including caption-only pages, and the original figure placement is retained by the reader renderer. Refined page 60 caption 1: `sospeso con un’imbracatura a fili` → `sospeso a un sistema di cavi`, more faithfully reflecting the source’s wire rig. This establishes coverage and caption mapping, not a claim that every sentence has received a final stylistic proofread. Next: perform final editorial pass on the article and test the rendered Reader View before changing any completion/verification status.

- **2026-12-21:** Audited all three caption blocks on source page 42 directly against the native Reading View HTML and confirmed their order and image association. Corrected the grammatical typo `fu sceluto` → `fu scelto` in the first caption. No coverage change; manifest remains unchanged. Continue semantic prose/caption audit across pages 34–50, then remaining page ranges.

- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared all nine prose paragraphs on source page 56 with the Italian record; paragraph sequence and coverage match. Corrected a grammatical agreement error in the facehugger finger passage (`uno dei dita` → `una delle dita`). The page remains `full_page_translation`; this is an editorial correction, not a coverage change. Next: continue the semantic audit of the remaining second-article pages and verify every caption against its figure.

- **2026-12-21:** Corrected two substantive omissions in *Creating an Alien Ambience* using the native Reading View HTML. Page 51 had ten source paragraphs but only nine Italian paragraph blocks because two adjacent source paragraphs had been merged; restored the original paragraph boundary. Page 52 had five source editorial paragraphs absent from its Italian record; translated all five and retained its four existing captions in their original caption array. Programmatic comparison confirms page 51: 10/10 prose paragraphs, 0/0 captions; page 52: 5/5 prose paragraphs, 4/4 captions. Both records are now `full_page_translation`; issue 1 remains `in_progress`, `verified:false`, and its manifest page list already contained 51 and 52. Next: continue auditing the remaining pages of the second article and verify figure-caption placement in Reader View.


- **2026-12-21:** Extended the page-by-page audit of *Creating an Alien Ambience*: pages 57, 58, and 62 are caption-only and their 3, 1, and 3 captions respectively match the native HTML in order; page 60 has six editorial paragraphs and four captions, all represented in the Italian JSON. Together with the previous audit, pages 55, 56, 57, 58, 60, 62, 67, 68, and 71 have now been structurally checked against native source paragraph/caption counts. This is a structural and text-alignment check, not final issue verification. Next: continue auditing the remaining pages and inspect all caption-to-figure mappings in the reader.


- **2026-12-21:** Audited the second article's native source pages 55 and 56 against their Italian records. Both contain nine source paragraphs and nine corresponding Italian paragraphs; neither has caption-bearing image groups. Paragraph order and page boundaries align. Removed obsolete unpadded draft duplicates `39.json`–`45.json`: each was marked partial and superseded by its canonical padded page record (039–045), which is already present in the manifest. Updated the repository inventory; the article remains in progress and unverified. Next: continue the source-to-translation audit for the remaining article pages, including captions and end matter.


- **2026-12-21:** Reconciled the issue 1 page-file inventory after removing the invalid `061.json`: 67 JSON files remain, including the seven unpadded legacy duplicates and `005.json`, which still require inspection against the source before cleanup.


- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared pages 67, 68, and 71 paragraph-by-paragraph and caption-by-caption against `issues/1/assets/2.ReadingView.html`; all five captions on 67, four on 68, and four on 71 are represented in order. Added the article's closing photography/reproduction acknowledgements to page 71, which were outside the final `<page>` element in the source HTML and absent from the translation record. The article remains in progress and unverified. Next: continue auditing the remaining source pages and reconcile the legacy unpadded page JSON files before any completion claim.


- **2026-12-21:** Corrected a page-boundary mapping error in *Creating an Alien Ambience*: the editorial text stored under page 061 belongs to native source page 060 (the HTML has no page-num 61). Merged the complete prose into 060 alongside its four captions, removed the invalid 061 record and manifest reference. The article remains in progress and unverified. Next: continue source-to-JSON audit of the remaining pages and reconcile legacy files.


- **2026-12-21:** Ripresa la revisione del secondo articolo, *Creating an Alien Ambience*, direttamente dal Reading View HTML nativo. Rifinita la pagina sorgente 40: resi più naturali e precisi i riferimenti al reparto effetti speciali e ai direttori artistici. La pagina resta `full_page_translation`; l’articolo e il fascicolo restano non verificati. Prossima azione: continuare il confronto pagina per pagina tra HTML nativo e JSON italiani, verificando soprattutto completezza editoriale e corrispondenza delle didascalie.

- **2026-12-21:** Removed the obsolete `content/TRANSLATION_STATUS.md` pointer file. `AGENTS.md` remains the sole human-readable progress and handoff document; `content/it/manifest.json` remains the machine-readable tracker.

- **2026-12-21:** Added this mandatory per-commit status and handoff contract. Reorganized the repository overview in `README.md` so it documents application architecture and usage rather than translation progress. No editorial translations were added in this documentation change.

- **22 dicembre 2026 alle ore 01:56 CET:** Allineata l'evidenziazione degli snippet nel solo percorso italiano. La ricerca italiana ora individua i termini nei token normalizzati dell'indice e li evidenzia sugli intervalli del testo originale, evitando mancate evidenziazioni dovute ad accenti e apostrofi. Il percorso inglese e il generatore degli indici non sono stati modificati. La verifica interattiva nel sito e la valutazione delle diverse strategie di caricamento restano aperte.
