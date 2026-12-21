# Stato della localizzazione editoriale

Ultimo aggiornamento: 2026-12-21.

## Pubblicazione

- Il workflow GitHub Actions `Deploy static site to GitHub Pages` (run 23, commit `7eda6bd`) si è concluso con esito **success** il 21 dicembre 2026.
- Il deploy include la correzione della navigazione: `archive-nav` resta allineata a destra e il selettore IT/EN è l'ultima voce del menu.
- URL configurato: https://espdav.github.io/cinefex-reader-ita/

## Implementato

- Dizionario italiano dell'interfaccia in `assets/js/i18n.js`, applicato alle viste principali e ai lettori dei fascicoli.
- Selettore IT/EN con preferenza conservata in `localStorage`.
- Glossario tecnico iniziale in `src/i18n/glossary.it.json`.
- Strutture di lavoro `content/en/` e `content/it/`.
- Date dei fascicoli mostrate in italiano nel catalogo e nel riquadro di ripresa lettura quando è selezionato IT.
- Workflow di pubblicazione GitHub Pages attivo e verificato.

## Non completato — traduzione editoriale

- **Nessuno dei 172 file OCR è ancora tradotto integralmente.** I file in `assets/data/search/text/` contengono ancora il testo inglese.
- Il motore di ricerca interroga il corpus inglese; non esiste ancora un corpus italiano collegato alla ricerca.
- `content/en/` e `content/it/` sono strutture preparatorie, non copie complete delle edizioni.
- La traduzione integrale dei metadati, dei contenuti OCR e la verifica end-to-end delle viste restano da eseguire.

## Criterio di completamento

Un fascicolo può essere dichiarato tradotto solo dopo la traduzione integrale di tutti i testi OCR delle sue pagine, il mantenimento della struttura `CinefexSearchData.register`, il controllo sintattico e il test nel lettore e nella ricerca. Le scansioni originali restano invariate.

**Stato complessivo: sito pubblicato; interfaccia italiana parziale; traduzione editoriale integrale non completata.**
