# CHANGELOG — Cinefex Reader italiano

Registro storico, in ordine cronologico inverso, delle modifiche effettivamente introdotte. Ogni commit ha una voce distinta con identificativo completo, motivo, file interessati e dettagli. Lo stato aperto resta nella [ROADMAP.md](ROADMAP.md); i dati tecnici di copertura restano nel [manifest](content/it/manifest.json).

**Nota sugli identificativi:** l'hash di un commit dipende dal contenuto del commit stesso e non può essere inserito nel medesimo contenuto senza creare un riferimento circolare. La voce del commit corrente viene quindi completata con il suo hash integrale nel successivo aggiornamento documentale. Le voci storiche precedenti al registro per commit sono conservate in fondo.

## Riepilogo

- La cronologia dal commit-base 0e6683daa68b91236ea372f0db5515a140de10ac al commit 16a1ad015507b310e95342844e8eebe1834cc207 è stata riconciliata manualmente: 21 commit, ognuno con una voce distinta.
- Ogni voce spiega la motivazione, i file e le modifiche, oltre agli esiti CI realmente osservati; gli esiti sono collegati ai run ufficiali GitHub.
- I rapporti automatici e i relativi file sono stati rimossi. Il CHANGELOG viene scritto dall'agente; scripts/verify-changelog.py ne controlla soltanto l'integrità.
- Le voci storiche anteriori al commit-base restano conservate.

## Registro per commit

## 21 dicembre 2026 · Sincronizzazione della registrazione del caricamento locale

**Commit:** 93e25eb30415c2621abf89c206d177f8a24b689b  
**Perché:** completare la registrazione del commit che aveva introdotto il caricamento locale delle fonti native e aggiornare lo stato effettivo della pipeline Pages. La sincronizzazione precedente aveva duplicato la voce del commit 3d20001; le due osservazioni dello stesso run sono ora consolidate nel suo esito finale.

**File e modifiche**
- CHANGELOG.md: registrato il commit fbe83f0124bcae7a39019e7658f4ed3814077089 con il risultato reale della pipeline; eliminata la seconda voce duplicata di 3d20001 e mantenuta la sua informazione finale.
- CHANGELOG.md: aggiunta questa voce distinta per la sincronizzazione documentale.

**GitHub Actions:** il run [50910257966](https://github.com/espdav/cinefex-reader-ita/actions/runs/50910257966) si è concluso con `failure`. I controlli CHANGELOG e Reader View statico e i 6 test Python sono riusciti; la preparazione delle fonti si è fermata su 10 URL ZIP degli issue 41–44, nei quali il percorso interno HTML contiene separatori codificati `%2F`. Sono state validate 495 fonti, di cui 487 scaricate. I test browser e il deploy sono stati saltati.

## 21 dicembre 2026 · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 98b84865aa5eb77136431698986f79686b4ff46a  
**Perché:** il primo fix per i percorsi ZIP decodificava correttamente i separatori %2F, ma il controllo di sicurezza del nome manteneva un confronto troppo restrittivo e non intercettava un singolo backslash codificato. La correzione rende esplicito il controllo del carattere separatore Windows.

**File e modifiche**
- scripts/prepare-readingview-sources.py: corretto il controllo dei backslash nel nome HTML, mantenendo la decodifica dell'intero percorso prima dell'estrazione del basename.
- scripts/reader-view/test_source_preparation.py: il test di regressione copre un backslash codificato nel nome.
- AGENTS.md: precisato che anche un singolo backslash rende non sicuro il nome.
- ROADMAP.md: specificato che i casi di codifica e i separatori non sicuri hanno copertura unitaria.
- CHANGELOG.md: registrati il commit precedente, il fix e lo stato osservato della relativa CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) risultava `failure` al momento della sincronizzazione; il suo esito sarà aggiornato dopo la conclusione.

## 21 dicembre 2026 · Correzione del controllo dei separatori nei nomi sorgente

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** correggere il controllo di sicurezza che, nella prima implementazione del parsing degli URL ZIP, non riconosceva un singolo backslash codificato nel nome. Il primo test CI ha individuato la regressione prima del recupero delle fonti.

**File e modifiche**
- scripts/prepare-readingview-sources.py: controllo del backslash reso esplicito tramite il carattere `chr(92)`, così da rifiutare anche un singolo separatore Windows.
- AGENTS.md: chiarito che i nomi non sicuri includono un singolo backslash e che i casi devono avere test di regressione.
- ROADMAP.md: mantenuta aperta RD-09 e precisato che la preparazione, il browser test e la pubblicazione devono ancora concludersi.
- CHANGELOG.md: registrati il commit precedente e il risultato della prima esecuzione CI.

**GitHub Actions:** il run [50915448560](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915448560) è terminato con `failure`: CHANGELOG e audit statico erano superati, ma uno dei 10 test unitari falliva perché il controllo del backslash non riconosceva un singolo carattere. La correzione è stata introdotta in questo commit.

## 21 dicembre 2026 · Sincronizzazione manuale della cronologia e stato della verifica

**Commit:** 16a1ad015507b310e95342844e8eebe1834cc207  
**Perché:** registrare il commit che corregge il test di sicurezza e distinguere il fallimento del primo tentativo dal nuovo controllo ancora in corso.

**File e modifiche**
- CHANGELOG.md: registrati il commit 98b84865aa5eb77136431698986f79686b4ff46a e il run 50915448560, con la causa del fallimento e il successivo fix.
- AGENTS.md: precisata la copertura obbligatoria dei test di regressione del preparatore.
- ROADMAP.md: aggiornato il criterio tecnico di RD-09 senza dichiarare completato il ripristino.

**GitHub Actions:** il run [50915569507](https://github.com/espdav/cinefex-reader-ita/actions/runs/50915569507) è `in_progress` all'ultima consultazione. CHANGELOG e audit statico sono superati; la preparazione delle fonti native è in corso. Test browser e deploy non sono ancora iniziati.

## Commit corrente — hash da registrare nel successivo aggiornamento documentale

**Data:** 21 dicembre 2026  
**Perché:** sincronizzare manualmente la cronologia e lo stato osservato della pipeline senza interrompere il run Pages in corso.

**File e modifiche**
- AGENTS.md: aggiunta la copertura test di regressione per il parsing sicuro dei percorsi ZIP.
- ROADMAP.md: precisato che preparazione, test browser e deploy restano da completare.
- CHANGELOG.md: registrati i commit 98b84865aa5eb77136431698986f79686b4ff46a e 16a1ad015507b310e95342844e8eebe1834cc207, con gli esiti CI osservati.

**Controlli:** consultati commit e run GitHub. Aggiornamento esclusivamente documentale con [skip ci]; il run 50915569507 prosegue sul commit applicativo precedente.

