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
| RD-13 | Download globale manuale e cache locale di immagini/font con controlli UX, priorità on-demand e rollout progressivo | IN CORSO | 🟣 MASSIMA | Test prototipo, pilota, integrazione UX e rollout controllato | Reader/PWA, issue 1–172 | Manifest candidato, test automatici e pilota su Lenovo/Pixel |
| **PROSSIMO** | | | | | | |
| RD-03 | Sperimentare la revisione editoriale per autore sul fascicolo 3 e valutarne l'adozione | RIMANDATO | 🔴 ALTA | Dopo completamento e verifica di RD-13 | 3 | RD-13; fascicolo 2 completato e verificato |
| RD-05 | Tradurre i fascicoli 4–10 | DA FARE | 🟠 MEDIA | Dopo RD-03; un fascicolo alla volta | 4–10 | RD-03; ReadingView nativi dichiarati e verificati |
| RD-07 | Tradurre i fascicoli 11–172 secondo la tipologia effettiva delle fonti | DA FARE | 🟠 MEDIA | Dopo RD-05, in sequenza e un fascicolo alla volta | 11–172 | RD-05; fonti indicizzate o ReadingView native da verificare |
| RD-12 | Progettare e realizzare un MCP remoto su sole fonti editoriali autorizzate | DA FARE | 🔴 ALTA | Dopo le priorità di traduzione RD-03, RD-05 e RD-07; gate delle fonti già superato | ReadingView nativi; testi 11–40 | Gate fonti superato; priorità operative di traduzione |
| **PIÙ AVANTI** | | | | | | |

| RD-11 | Valutare una ricerca conversazionale assistita da LLM integrata nel sito | DA FARE | ⚪ MINIMA | Idea futura, dopo le priorità correnti e una verifica di fattibilità | Ricerca IT/EN nel sito | Corpus bilingue, hosting compatibile con Pages e API gratuita |

---

## ADESSO



### RD-13 · Download globale manuale e cache locale di immagini e font Archive.org

**Stato:** IN CORSO · **Priorità:** 🟣 MASSIMA · **Quando:** prima della ripresa di RD-03; test automatici, anteprima UI nel prototipo, pilota e poi integrazione della UI definitiva · **Ambito:** immagini e font remoti degli issue 1–172 · **Dipendenze:** inventario e manifest candidato completati; campione CORS e persistenza IndexedDB già verificati su desktop e due dispositivi Android.

**Obiettivo:** offrire all'utente il controllo esplicito del download globale di immagini e font, senza interferire con la cartella locale. Se una cartella locale è stata scelta/configurata, anche quando richiede riconnessione dei permessi, il resolver locale ha precedenza assoluta: RD-13 non legge la propria cache, non avvia download globali né on-demand e non esegue eviction. Le risorse mancanti nella cartella locale seguono direttamente il fallback remoto Archive.org. Solo quando non è configurata una cartella locale, le risorse visitate possono essere acquisite automaticamente on-demand e il download globale resta manuale: non parte alla prima visita, all'apertura del Reader, al ritorno online o dopo l'aumento del budget. Un solo scheduler, registro URL e storage coordinano le priorità RD-13 quando il sistema è attivo. Video, poster `local-media` e percorso video legacy sono esclusi.

**Dati già sufficienti per procedere:**
- Manifest candidato: 55.651 immagini + 4 font unici, 55.655 URL e 7.593.418.957 byte, senza deduplicazione per contenuto. Tutte le 172 copertine sono incluse.
- CORS: 12/12 campioni leggibili e conformi su desktop, Lenovo TB-8705F e Pixel 10a nell'ultima esecuzione. Non ripetere il test campione; verificare la gestione degli errori nel prototipo.
- IndexedDB: scrittura/lettura e sopravvivenza dopo chiusura/riapertura confermate su Lenovo e Pixel. `persist()` negato sul Pixel; la cache resta best-effort.
- Quota Storage API stimata disponibile: 10.737.418.240 byte su entrambi; non equivale allo spazio fisico libero. Spazio fisico comunicato: Pixel 10a 32 GB liberi, Lenovo TB-8705F 8,41 GB liberi. Il catalogo lordo richiede circa 7,59 GB: il Lenovo non è candidato al bulk globale e resta limitato alle risorse prioritarie dei fascicoli visitati; il Pixel è il candidato al download globale manuale progressivo, subordinato al pilota e ai controlli runtime. Non richiedere altre misure manuali di RAM/spazio.
- La cartella locale è una sorgente indipendente e preesistente: non riutilizzare il suo handle, indice, cache o resolver come storage RD-13. La presenza di una cartella configurata (anche in attesa di riconnessione dei permessi) disattiva lookup e download RD-13; non cancellare né modificare mai i dati della cartella.
- **Verifica di sicurezza del resolver ancora aperta:** l'attuale `assets/js/local-source.js` prova correttamente la cartella quando accessibile, ma dopo una mancata corrispondenza ricade in `rd13Blob()`; inoltre, con `needsPermission` e `root` assente, può arrivare direttamente a `rd13Blob()`. Quindi la precedenza locale non è ancora garantita dal codice in tutti i casi. Prima dell'integrazione/attivazione RD-13 va aggiunto e testato un gate esclusivamente sul ramo RD-13: se `connected` o `needsPermission`, nessun lookup cache e ritorno al fallback Archive.org. Le funzioni di scelta, scansione, indice, handle, riconnessione e lettura della cartella locale non vanno modificate.

**Architettura:** IndexedDB per dati e stato, una risorsa per volta, concorrenza 1, commit atomico; nessun Service Worker, OPFS, worker dedicato o infrastruttura aggiuntiva nel primo rilascio. Il resolver usa soltanto record completi e verificati e mantiene sempre il fallback Archive.org. Non modificare `reader.js`, i mapping dei fascicoli o il sistema video.

**Vincolo RAM per Lenovo TB-8705F e Pixel 10a:** una sola risorsa attiva, streaming limitato a 10 MiB per asset, nessuna cache Blob/bitmap RD-13 in RAM; asset oltre soglia o senza streaming restano sul fallback remoto. Il ponte `local-source.js`/`remote-media.js` ora gestisce una URL per messaggio, un solo Blob locale temporaneo alla volta e revoca degli URL dopo il load; i fallback remoti mantengono il caricamento parallelo.

**Prototipo isolato corretto, pilota browser ancora da eseguire:** `diagnostics/rd13/prototype.html` contiene 154 immagini issue 1 + 4 font (158 URL, 34.617.643 byte). Il confronto con `issues/1/reading.js` conferma la copertura di tutti i 90 URL immagine dei due articoli nativi. La logica scheduler è in `diagnostics/rd13/core.js`: stato globale persistente, ripristino in pausa dopo riapertura, stop limitato alla coda globale, priorità on-demand indipendente quando non è configurata una cartella locale e checkpoint con ritentativo della risorsa globale fallita. Test Node built-in in `diagnostics/rd13/tests/` coprono manifest, scheduler, commit atomico/rollback, quota, generation/clear, selezione LRU protetta, stream limitato, validità dei record e consegna progressiva al frame. La suite Node nel checkout resta da eseguire; l'eviction IndexedDB effettiva e la sua integrazione con il budget restano nella fase di sistema definitivo. Il resolver resta opt-in e Archive.org resta fallback. Nessuna modifica al percorso video; UI di produzione ancora da implementare.

**Regole del controllo manuale globale:**
- Stato iniziale: non avviato. L'avvio globale richiede un'azione esplicita «Avvia».
- Durante il download: «Pausa» sospende la sola coda globale salvando il checkpoint; «Riprendi» la riattiva; «Interrompi» termina la sessione globale corrente senza cancellare asset completi, checkpoint o progressi. Un successivo avvio/ripresa è sempre esplicito.
- Dopo chiusura della PWA/scheda, crash o riavvio, conservare i completati e il checkpoint; mostrare il download globale in pausa e richiedere «Riprendi». Non riavviarlo automaticamente.
- Quando non è configurata una cartella locale, pausa/interruzione della coda globale non bloccano la coda prioritaria on-demand di articolo/fascicolo. Le due code condividono scheduler e deduplicazione; una risorsa già completa o in trasferimento non viene duplicata.
- Quando una cartella locale è configurata o richiede riconnessione, entrambe le code RD-13 sono disattivate: la priorità passa al resolver locale e poi direttamente ad Archive.org.
- Mostrare stato e avanzamento del download globale (risorse verificate rispetto al manifest, incluse quelle già acquisite dalla coda prioritaria), distinti dalla barra di archiviazione. Non introdurre una seconda barra di storage o presentare il progresso globale come spazio occupato.
- Quando il budget è raggiunto, sospendere il globale senza eviction per continuare il catalogo. L'eviction LRU serve soltanto a fare spazio per contenuti richiesti dall'utente o per adeguare la cache dopo una riduzione del budget.
- Aumento del budget: aggiorna il tetto, ma non avvia né riprende il globale; l'utente deve premere «Avvia» o «Riprendi». Riduzione del budget: sospendere il globale e rimuovere progressivamente soltanto asset completi non attivi in LRU fino al nuovo tetto; mai rimuovere risorse protette/in uso. Se non è possibile rientrare subito nel limite, mantenere il globale sospeso e segnalare lo stato.
- «Cancella cache» richiede conferma e rimuove tutte le risorse RD-13 già scaricate (immagini e font), i metadati, le code, i checkpoint e i progressi; incrementa generation/epoch e impedisce commit tardivi. Preserva preferenze, budget, flag, traduzioni e cartella locale. Il testo della conferma deve dire chiaramente che saranno eliminate tutte le risorse già scaricate, se presenti, e precisare che la cartella locale e i suoi file non vengono modificati. Dopo la pulizia il globale resta non avviato e richiede un nuovo comando esplicito.

**UX della sezione «Cache» nel pannello «Informazioni su questo lettore»:**
1. La sezione Cache è collocata immediatamente sotto «File locali», in fondo al dialogo «Informazioni su questo lettore» (dopo «Visualizzazione predefinita» e «File locali»). Prototipo UX interattivo in `diagnostics/rd13/ux-preview.html`, basato sul CSS effettivo di `assets/css/reader-info.css` e sui token del tema. Simula controlli e stati senza accedere a cartelle, IndexedDB o preferenze reali.
2. Una sola riga «Archiviazione utilizzata dal sito» con barra `usage/quota` dinamica da `navigator.storage.estimate()`; resta visibile anche con entrambe le funzioni disattivate.
3. Due interruttori indipendenti e copy breve: «Prefetch dei fascicoli visitati» e «Download globale del catalogo». Disattivarne uno non modifica l'altro. Il primo governa soltanto l'on-demand; il secondo mostra/nasconde budget e comandi globali. Disattivare il globale termina la sessione senza cancellare la cache; riattivarlo non avvia il download.
4. Con globale attivo, mostrare il limite 1–8 GB (default 6 GB), slider/input sincronizzati e autosalvataggio. Testo breve «Limite download», valore sopra lo slider e soli estremi sotto.
5. Il comando principale è contestuale: «Avvia» nello stato non avviato/interrotto; durante l'esecuzione resta visibile ma disabilitato, mentre sono disponibili «Pausa» e «Interrompi»; in pausa il comando principale diventa «Riprendi» e «Pausa» scompare, mentre «Interrompi» resta disponibile. «Pausa» e «Riprendi» sono mutuamente esclusivi. Dopo chiusura/crash/riapertura, lo stato viene ripristinato in pausa e il comando principale è «Riprendi». A completamento, non mostrare comandi di ripresa.
6. Stato e progresso in una riga compatta; evitare spiegazioni tecniche, byte, CRC, quota browser o dettagli implementativi nel copy rivolto all'utente.
7. «Cancella cache» resta separato, in fondo alla sezione Cache e con conferma. La sezione Cache si trova subito sotto «File locali»; i comandi e il funzionamento di «File locali» restano invariati. La cartella locale attiva mantiene RD-13 disattivato; mostrare solo un avviso breve.



**Comportamento UX con cartella locale collegata:** la barra «Archiviazione utilizzata dal sito» resta visibile e continua a mostrare esclusivamente `usage/quota` dell'origine browser; non somma né stima i file nella directory scelta. La sezione mostra lo stato e il nome della cartella. I toggle Prefetch e Download globale restano visibili ma disabilitati, con una breve motivazione; slider/budget, stato/progresso e pulsanti Avvia/Pausa/Riprendi/Interrompi scompaiono. «Cancella cache» resta disponibile con conferma e agisce soltanto sul namespace RD-13. La sezione File locali mantiene i comandi Cambia cartella, Riconnetti cartella e Usa Archive.org.

**Comportamento funzionale della modalità locale:** la cartella configurata, anche se in attesa di riconnessione dei permessi, è una modalità esclusiva rispetto a RD-13. Ogni richiesta cerca il file nella cartella; se presente lo legge direttamente senza copiarlo nella cache. Se manca o non è accessibile, usa direttamente l'URL Archive.org originale, senza consultare o alimentare RD-13. È possibile combinare nella stessa pagina asset locali e remoti. In caso di offline, i file locali disponibili restano leggibili; i mancanti non sono disponibili. Un file locale corrotto/non leggibile può usare il fallback remoto. Se la cartella viene selezionata durante un trasferimento RD-13, abortire prima del commit e conservare asset completi/checkpoint. Se i permessi scadono, mantenere RD-13 inattivo fino a riconnessione o rimozione esplicita. Cambiare cartella aggiorna indice e riferimento senza modificare i file della vecchia cartella. Rimuovere la cartella ripristina Archive.org e può riabilitare l'on-demand secondo la preferenza memorizzata; il globale non riparte automaticamente e richiede un'azione esplicita. Chiusura/riapertura non deve mai causare ripartenza automatica. Due schede devono coordinarsi per evitare trasferimenti RD-13 concorrenti con la modalità locale. La cancellazione cache non modifica cartella, handle, indice, permessi o file locali.

**Priorità on-demand e LRU:** applicare questa sezione soltanto quando non è configurata una cartella locale. Alla visita di un articolo promuovere le sue risorse immagine/font se il mapping è deterministico; altrimenti promuovere tutto il fascicolo. Alla visita del fascicolo fuori da un articolo, promuovere tutte le sue risorse. Le risorse attive sono protette dall'eviction. Se il budget è pieno, espellere LRU soltanto per soddisfare la richiesta dell'utente; se quota/eviction falliscono, usare Archive.org e fermare in sicurezza il trasferimento. Il globale resta subordinato e non innesca cicli di download/espulsione.

**Budget e integrità:** conteggio interno basato sulla somma esatta di `Blob.size`; barra `usage/quota` distinta e riferita all'intera origine. Verificare HTTP, MIME, byte e CRC32 prima del commit atomico. Gestire `QuotaExceededError`, CORS, offline, retry/backoff e interruzioni senza record parziali. Coordinare cancellazione e commit con generation/epoch conservato nel meta store. Nessuna API opzionale può diventare requisito per il Reader.

**Fasi di implementazione**
1. **Prototipo isolato (realizzato):** scheduler, priorità, concorrenza 1, IndexedDB, verifica e commit atomico, pausa/ripresa/arresto, flag spento e fallback.
2. **Test automatici (in corso):** completare la suite Node nel checkout e aggiungere test che dimostrino che una cartella locale configurata o in attesa di riconnessione impedisce qualsiasi lookup RD-13, anche quando il file locale manca o non è accessibile; in questi casi il resolver deve passare direttamente ad Archive.org. Verificare inoltre nessun download globale/on-demand, scrittura o eviction, preservazione di handle/indice/permessi/file, cancellazione confinata al database RD-13 e sospensione sicura di un trasferimento già attivo. Il gate va applicato al solo ramo RD-13, senza riscrivere il sistema di gestione della cartella locale.
3. **Prototipo UX interattivo (realizzato):** `diagnostics/rd13/ux-preview.html` riproduce la sezione Cache con il CSS effettivo del Reader e consente di simulare i due toggle indipendenti, slider/input sincronizzati, Avvia/Pausa/Riprendi/Interrompi, cartella locale collegata e conferma «Cancella cache». La simulazione non accede a directory, IndexedDB o preferenze reali; la barra storage usa la stima del browser quando disponibile. Con cartella locale simulata, i toggle restano visibili ma disabilitati, budget e comandi globali scompaiono, mentre «Risorse già scaricate» e «Cancella cache» restano visibili. I mockup SVG sono riferimenti statici.
4. **Pilota manuale unico (in attesa):** issue 1 + quattro font; una sessione consolidata su Lenovo TB-8705F e Pixel 10a. Verificare controlli manuali e UI, persistenza dopo riapertura, cartella locale come fonte primaria, assenza di letture/scritture/download RD-13 quando la cartella è configurata, fallback Archive.org per file mancanti, offline e reattività Reader. Nessuna nuova diagnostica CORS/IndexedDB isolata.
5. **Integrazione UX e sistema definitivo (da fare):** trasferire la UI approvata nel vero dialogo `assets/js/reader-info.js`, immediatamente dopo la sezione «File locali», senza spostare né modificare la sezione stessa. L'ordine sarà: disclaimer, «Visualizzazione predefinita», «File locali», «Cache». Integrare barra, budget, stato/progresso, comandi manuali e cancellazione con conferma. Il resolver deve applicare il gate della cartella locale prima di qualsiasi lookup RD-13: con cartella configurata, usa prima la cartella e, se la risorsa manca, va direttamente ad Archive.org; nessun accesso alla cache RD-13 e nessun download globale/on-demand. L'eventuale trasferimento RD-13 in corso viene abortito senza commit, il globale resta in pausa e non riparte automaticamente quando la cartella viene rimossa; per il globale serve sempre «Riprendi» esplicito. La cancellazione rimuove solo il database RD-13 e preserva handle, indice e contenuti locali.
6. **Rollout progressivo (dopo i gate):** abilitare il controllo globale sul Pixel 10a solo quando non è configurata una cartella locale e in modo progressivo e verificabile; sul Lenovo mantenere il bulk globale disabilitato. Se la cartella locale viene scelta in qualsiasi momento, disattivare immediatamente RD-13. Controllo quota/margine e rollback sempre attivi.

**Fatto quando**
- [ ] Nessun download globale parte senza comando esplicito dell'utente, neppure dopo riapertura o aumento del budget.
- [ ] «Avvia» è abilitato solo prima dell'avvio o dopo Interrompi; durante la sessione resta disabilitato. «Pausa» e «Riprendi» si alternano in base allo stato; chiusura/crash conserva i progressi e riapre in pausa.
- [ ] Pausa/interruzione globale non bloccano il download on-demand dei contenuti visitati quando non è configurata una cartella locale.
- [ ] Cartella locale collegata o in attesa di riconnessione: nessun lookup/cache/download RD-13, scrittura o eviction; i mancanti passano direttamente ad Archive.org, anche quando esistono copie RD-13 complete.
- [ ] Se la cartella locale viene selezionata durante un trasferimento RD-13, il trasferimento viene abortito senza commit; il globale resta in pausa e richiede ripresa esplicita dopo la rimozione della cartella.
- [ ] Scheduler condiviso, deduplicazione URL e fairness non producono duplicati o starvation.
- [ ] Solo risorse complete/verificate sono servibili; errori e quota non corrompono dati né bloccano il Reader.
- [ ] Prototipo UX interattivo disponibile con ordine «Visualizzazione predefinita», «File locali», «Cache»; la UI definitiva resta da integrare immediatamente sotto «File locali», senza modificarne il sistema.
- [ ] Barra unica `usage/quota`, budget 1–8 GB default 6, layout slider approvato e autosalvataggio.
- [ ] I due interruttori sono indipendenti; copy conciso; «Avvia» disabilitato dopo l'avvio; «Pausa» e «Riprendi» si alternano e non compaiono insieme.
- [ ] LRU protegge risorse attive e serve soltanto richieste on-demand o riduzioni del budget; il globale si sospende al limite.
- [ ] «Cancella cache» elimina tutte le cache applicative Cinefex, invalida commit in corso e preserva preferenze, traduzioni, handle, indice e contenuti della cartella locale.
- [ ] Pilota consolidato superato su Lenovo e Pixel; rollout globale manuale progressivo solo sul profilo/dispositivo autorizzato; Lenovo resta senza bulk globale.
- [ ] Rollback verificato; percorso Archive.org sempre disponibile; video invariato.
 
### RD-03 · Tradurre il fascicolo 3 con revisione editoriale per autore

**Stato:** RIMANDATO · **Priorità:** 🔴 ALTA · **Quando:** soltanto dopo completamento e verifica di RD-13 · **Fascicolo:** 3 · **Dipende da:** RD-13; fascicolo 2 completato e verificato.

Questa attività è una sperimentazione editoriale. Il metodo descritto sotto si applica al solo fascicolo 3 durante la prova: non è ancora una procedura generale obbligatoria. Dopo aver completato la prova e aver esaminato insieme il risultato, chiedere/attendere la valutazione dell'utente. **Soltanto se la valutazione congiunta è positiva**, formalizzare il metodo approvato in `AGENTS.md` come procedura standard e applicarlo a tutti i fascicoli successivi ancora da tradurre. Se la valutazione non è positiva, correggere il metodo sulla base delle osservazioni e non estenderlo agli altri fascicoli.

Le fonti native del fascicolo 3 risultano già presenti e validate. Prima di tradurre, ricontrollare nel repository che i file attesi e le impronte dichiarate in `reading.js` siano ancora coerenti. I fascicoli 1 e 2 restano completati e verificati: non riaprire, modificare o usare come bersaglio di revisione le loro traduzioni e i relativi Reader View.

La priorità di questa attività non è soltanto la copertura: ogni articolo deve diventare un testo italiano naturale e fedele alla voce del suo autore. Non applicare uno stile Cinefex uniforme. Il profilo stilistico va ricavato dalla fonte di ciascun articolo e usato come guida flessibile, senza trasformarlo in una formula o riscrivere l'autore. Nelle interviste e nelle citazioni preservare anche la voce distinta degli intervistati e delle persone citate.

**Metodo editoriale, da applicare a ogni articolo**
1. **Inventario e comprensione integrale:** identificare autore, titolo, struttura, pagine, paragrafi, citazioni, interviste, crediti e didascalie; leggere l'articolo originale nel suo insieme prima di tradurre i singoli blocchi.
2. **Profilo stilistico specifico:** annotare in modo sintetico tono, registro, ritmo dei periodi, livello tecnico, lessico, uso di ironia o narrazione e rapporto con il lettore. Distinguere la voce del giornalista da quella di intervistati e citazioni. Non dedurre caratteristiche non supportate dal testo.
3. **Traduzione editoriale:** tradurre il significato e l'intenzione, non la sintassi inglese; riformulare liberamente quando necessario per ottenere italiano idiomatico, mantenendo fatti, sfumature, enfasi, ambiguità intenzionali e personalità della voce originale. Non aggiungere spiegazioni, abbellimenti o interpretazioni assenti dalla fonte.
4. **Confronto bilingue semantico:** verificare ogni blocco rispetto alla fonte per omissioni, aggiunte, errori di interpretazione, relazioni logiche, tempi, soggetti, dati, nomi, riferimenti tecnici e tono. Il confronto non si limita al numero dei paragrafi o alla corrispondenza uno-a-uno: deve accertare che il contenuto e l'intenzione siano preservati anche quando la frase italiana è stata ristrutturata.
5. **Revisione monolingue italiana:** rileggere l'articolo senza appoggiarsi all'inglese; eliminare calchi, rigidità, ripetizioni, transizioni innaturali e uniformità artificiale. Conservare il ritmo e il registro specifici dell'autore, senza rendere tutti gli articoli ugualmente colloquiali o letterari.
6. **Coerenza terminologica contestuale:** registrare le scelte tecniche e ricorrenti in un glossario progressivo, come appunto di lavoro temporaneo; distinguere termini da tradurre, termini da mantenere in inglese ed equivalenti italiani consolidati. La coerenza non deve prevalere sul significato specifico del contesto.
7. **Verifica strutturale e tecnica:** controllare copertura di tutti i testi e didascalie, associazione delle didascalie alle figure, ordine, confini dei blocchi, JSON e manifest; preservare immagini e asset originali.
8. **Gate editoriale:** non sottoporre l'articolo alla verifica umana del Reader View finché non sono conclusi sia il confronto bilingue sia la revisione monolingue. La verifica umana/browser consolidata dell'intero fascicolo resta l'ultimo passaggio secondo RL-12.

**Fatto quando**
- [ ] Inventariati tutti gli articoli, le pagine, i blocchi editoriali e le didascalie; verificate le fonti native e le impronte dichiarate.
- [ ] Definito un profilo stilistico di lavoro per ogni articolo, conservato in appunti temporanei, basato sulla lettura integrale della fonte e distinto per autore, intervistati e citazioni.
- [ ] Tradotti integralmente tutti i testi editoriali e tutte le didascalie, senza alterare immagini, ordine o associazioni alle figure.
- [ ] Completato per ogni articolo il confronto bilingue semantico e fattuale, con correzione di omissioni, aggiunte e interpretazioni errate.
- [ ] Completata la revisione monolingue italiana: prosa idiomatica, ritmo e tono coerenti con la voce specifica, senza calchi o abbellimenti infedeli.
- [ ] Registrate in appunti temporanei e applicate coerentemente le scelte terminologiche, rispettando le differenze contestuali.
- [ ] Creati e validati i record italiani e aggiornato il manifest soltanto per i contenuti effettivamente tradotti.
- [ ] Superati i controlli tecnici e il gate editoriale prima della verifica umana; completata infine la verifica browser consolidata dell'intero fascicolo secondo RL-12.
- [ ] Completata la valutazione congiunta della prova editoriale con l'utente; registrato l'esito e le eventuali correzioni richieste.
- [ ] Se la valutazione è positiva, formalizzata la procedura approvata in `AGENTS.md` e resa applicabile a tutti i fascicoli successivi ancora da tradurre; in caso contrario, non estesa la procedura e rivisto il metodo.

### RD-05 · Tradurre i fascicoli 4–10

**Stato:** DA FARE · **Priorità:** 🟠 MEDIA · **Quando:** dopo il fascicolo 3, in sequenza e un fascicolo alla volta · **Fascicoli:** 4–10.

Tradurre i fascicoli 4–10 utilizzando i ReadingView HTML nativi dichiarati nei rispettivi `issues/<n>/reading.js` e catalogati in `READINGVIEW_SOURCES.md`. Le fonti locali sono già state caricate e sottoposte ai controlli byte/CRC32; prima della traduzione di ciascun articolo verificare che il file locale corrisponda ai metadati e che la fonte sia quella effettivamente dichiarata. Non sostituire le fonti con estrazioni, OCR o trascrizioni da immagini. Applicare la procedura editoriale standard formalizzata in `AGENTS.md`.

**Fatto quando**
- [ ] Inventariati, per ciascun fascicolo 4–10, tutti gli articoli, i contenuti editoriali e le didascalie presenti nei ReadingView nativi.
- [ ] Verificati i file HTML locali rispetto a `sourceBytes` e `sourceCrc` e usati come fonti primarie.
- [ ] Tradotti integralmente tutti i contenuti editoriali e tutte le didascalie, senza omissioni.
- [ ] Verificati mapping, confini dei paragrafi e associazioni figure/didascalie.
- [ ] Eseguiti i controlli tecnici e la verifica browser consolidata per ciascun fascicolo.
- [ ] Aggiornato il manifest esclusivamente per i record effettivamente presenti.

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
- [ ] Eseguita la verifica browser finale per ogni fascicolo prima di dichiararlo completato.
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
| RD-03 | ATTIVO |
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
