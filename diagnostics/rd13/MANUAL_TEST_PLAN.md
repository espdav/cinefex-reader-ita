# RD-13 — Piano delle verifiche manuali

Questo documento contiene la sequenza operativa dei sei test manuali richiesti per la validazione del prototipo RD-13. Lo stato dei test e i criteri complessivi di completamento restano nella [ROADMAP](../../ROADMAP.md), sezione RD-13. Le regole vincolanti restano in [AGENTS.md](../../AGENTS.md), in particolare RL-14, RL-15 e RL-30.

## Regole comuni

- Eseguire i test nell'ordine indicato. È possibile distribuirli su più sessioni.
- Per ogni test registrare uno dei tre esiti: **Sì — nessun problema**, **Problemi**, **Non eseguito**.
- Annotare in un unico rapporto errori, messaggi, contatori, passaggi non riusciti e riferimenti agli screenshot.
- Non cancellare la cache durante questa sequenza e non modificare o spostare file locali.
- Non provocare artificialmente errori di rete, quota, permessi o integrità.
- Non avviare download globale massivo su Android. Il pilota deve restare limitato.
- La cartella locale configurata o in attesa di permessi mantiene RD-13 completamente inattivo. Gli handler e i controlli esistenti di «File locali» non vanno modificati.
- Un test non eseguito o non riproducibile non equivale a un test superato.
- Se si verifica un problema che potrebbe compromettere dati o impedire la lettura, interrompere quel test e annotare l'accaduto.

## 1. PC — Priorità Reader e scheduler combinato

**Preparazione**

1. Sul PC aprire il [prototipo RD-13 sull'issue 1](https://espdav.github.io/cinefex-reader-ita/issues/1/index.html?rd13-prototype=1).
2. Verificare che la cartella locale non sia collegata; non cancellare né modificare la cartella.
3. Aprire «Informazioni su questo lettore» e individuare «Spazio di archiviazione».
4. Attivare «Prefetch dei fascicoli visitati».
5. Aprire «Diagnostica download». Prima di iniziare la prova di priorità, controllare che il Reader funzioni normalmente.

**Verifica**

6. Aprire una pagina dell'articolo e osservare nella diagnostica l'attività relativa alla pagina corrente.
7. Attivare il download globale: il toggle deve avviare automaticamente la sessione, senza un pulsante separato «Avvia».
8. Mentre il globale è in corso, navigare tra più pagine dell'issue 1.
9. Controllare che la pagina corrente abbia precedenza su Prefetch, copertine e Globale; le richieste inferiori devono essere sospese/riaccodate quando necessario, senza commit parziali.
10. Ripetere il controllo essenziale in Modalità Pagina, Reading Mode e Fit.
11. Ripetere la verifica di priorità sugli issue 12 (renderer indicizzato) e 132 (interactive), senza trasformare la prova in un download massivo.
12. Verificare che URL identici siano deduplicati, che resti un solo trasferimento attivo e che la lettura non attenda il completamento della cache.
13. Selezionare EN e IT e controllare che il comportamento resti coerente.

**Esito atteso:** priorità Reader rispettata in tutte le modalità e nei tre issue pilota; un solo trasferimento attivo, deduplicazione e nessun blocco della lettura.

## 2. PC — Precaricamento delle 172 copertine

1. Individuare il controllo «Precaricamento copertine», indipendente da Prefetch e download globale.
2. Attivarlo.
3. Verificare che il contatore dedicato usi il formato `x/172` e aumenti soltanto per risorse complete e verificate.
4. Attendere che vengano elaborate alcune copertine; non è necessario attendere tutte le 172 se il comportamento di coda è già osservabile.
5. Disattivare il precaricamento mentre è attivo: il trasferimento della copertina deve arrestarsi senza eliminare quelle già completate.
6. Riattivarlo: il contatore deve ricostruirsi e la coda deve includere soltanto le copertine mancanti.
7. Verificare che la coda copertine resti indipendente dal globale e subordinata alla pagina che si sta leggendo.
8. Controllare la disponibilità delle copertine in home, Browse/Esplora, Search e sidepanel Contents.

**Esito atteso:** contatore coerente, toggle indipendente, arresto e ripresa corretti, nessun download duplicato.

## 3. PC — Protezione della cartella locale

1. Selezionare una cartella tramite il controllo esistente «Cambia cartella».
2. Se il browser richiede l'autorizzazione, concederla con la normale procedura.
3. Verificare che la cartella risulti collegata e accessibile.
4. Controllare che RD-13 diventi inattivo: nessun lookup della cache, enqueue, download on-demand/globale, scrittura o eviction.
5. Aprire alcune pagine e verificare che il Reader continui a funzionare.
6. Se una risorsa non è disponibile nella cartella locale, verificare il fallback diretto all'URL Archive.org originale, senza consultare o alimentare RD-13. Non creare artificialmente una risorsa mancante.
7. Verificare che i controlli, i messaggi e lo stato della sezione «File locali» siano invariati.
8. Verificare visivamente che «Cancella cache» sia presente, ma **non premerlo in questa sequenza**.
9. Se durante una sessione successiva si presenta naturalmente lo stato «permessi da riconnettere», annotare il risultato; non revocare appositamente i permessi per provocarlo.

**Esito atteso:** cartella locale prioritaria, RD-13 completamente inattivo e nessuna modifica a file, handle, indice o permessi locali.

## 4. PC — Chiusura e riapertura durante il download

1. Scollegare la modalità locale usando esclusivamente il normale controllo previsto, senza cancellare o alterare la cartella.
2. Con il globale attivo, attendere che la diagnostica mostri una risorsa effettivamente in trasferimento.
3. Annotare lo stato visibile e chiudere la scheda del Reader.
4. Riaprire il prototipo dallo stesso indirizzo.
5. Verificare che il Reader si apra normalmente.
6. Riaprire «Diagnostica download».
7. Verificare che il globale sia in pausa e richieda un'azione esplicita «Riprendi», senza riavviarsi automaticamente.
8. Verificare che le risorse già completate e i checkpoint siano conservati e che la risorsa interrotta non sia registrata come completata.
9. Riprendere soltanto se la diagnostica e il Reader sono regolari.

**Esito atteso:** riapertura corretta, globale non riavviato automaticamente, completati/checkpoint conservati e nessun asset parziale considerato valido.

## 5. Android — Lenovo TB-8705F

Usare la PWA già installata; non reinstallarla. Questa è una sola sessione consolidata, non una nuova matrice di prove.

1. Aprire il Reader e navigare nell'issue 1.
2. Verificare apertura delle pagine, immagini e font.
3. Attivare un pilota limitato, non il download globale massivo.
4. Verificare che il Reader resti utilizzabile durante il trasferimento.
5. Mettere in pausa e riprendere.
6. Chiudere la PWA e riaprirla.
7. Verificare che le risorse completate siano conservate e che la risorsa interrotta non sia considerata completa.
8. Se possibile, verificare offline soltanto le risorse già completate.
9. Verificare il fallback remoto per una risorsa non disponibile localmente.
10. Controllare che non compaiano errori che impediscano la lettura.

**Esito atteso:** lettura stabile, pilota limitato, pausa/ripresa, riapertura e fallback funzionanti. Se il Lenovo non supera la sessione, non abilitare il bulk su questo dispositivo.

## 6. Android — Pixel 10a

Usare la PWA già installata; non reinstallarla. Eseguire una sola sessione consolidata.

1. Aprire la PWA e navigare nell'issue 1.
2. Verificare pagine, immagini e font.
3. Attivare un pilota limitato.
4. Controllare che il Reader resti utilizzabile durante il trasferimento.
5. Verificare pausa e ripresa.
6. Chiudere e riaprire la PWA.
7. Verificare la conservazione delle risorse completate e il trattamento della risorsa interrotta.
8. Se possibile, verificare offline le risorse già completate.
9. Verificare il fallback remoto per le risorse mancanti.
10. Controllare che non compaiano errori o blocchi del Reader.

**Esito atteso:** funzionamento stabile e coerente con il PC e con il Lenovo. Il superamento di questo test non autorizza da solo il download massivo: valgono tutti i gate di rollout della ROADMAP e RL-30.

## Rapporto unico

Per ciascuno dei sei test registrare uno solo dei seguenti valori:

- **Sì:** test eseguito e nessun problema.
- **Problemi:** test eseguito, ma è stata rilevata almeno un'anomalia.
- **Non eseguito:** test non svolto o non completabile.

Aggiungere in fondo note libere con:
- numero del test;
- dispositivo e modalità;
- messaggio di errore esatto, se presente;
- contatore/stato diagnostico osservato;
- passaggio in cui si è verificato il problema;
- riferimento o screenshot, se disponibile.

Inviare tutti e sei gli esiti e le note in un unico messaggio. I risultati verranno confrontati con le caselle RD-13 della ROADMAP; non ripetere test già superati e non dichiarare RD-13 completata finché tutti i gate previsti non risultano dimostrati.

## Limiti della prova

Questa sequenza non richiede test inter-scheda per la preemption Reader, che non è una garanzia implementata. Non ripete CORS, IndexedDB, inventari o misurazioni già superati. Non include la cancellazione effettiva della cache né la promozione/rollback finale: restano soggetti ai criteri specifici della ROADMAP RD-13.
