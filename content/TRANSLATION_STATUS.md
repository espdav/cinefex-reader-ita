# Stato della localizzazione editoriale

Ultimo aggiornamento: 2026-12-21.

## Implementato
- Dizionario UI italiano in `assets/js/i18n.js`.
- Glossario tecnico in `src/i18n/glossary.it.json`.
- Struttura di lavoro `content/en/` e `content/it/`.
- Date dei fascicoli mostrate in italiano nel catalogo e nel riquadro di ripresa lettura, rispettando la preferenza IT/EN.

## Da completare
- Traduzione integrale del corpus OCR: 172 file in `assets/data/search/text/`.
- Copie originali e traduzioni editoriali complete sotto `content/en/` e `content/it/`.
- Collegamento del corpus italiano al motore di ricerca.
- Localizzazione e verifica di tutti i metadati, template e viste.
- Test end-to-end e pubblicazione verificata.

## Criterio di completamento
Un fascicolo sarà marcato tradotto solo dopo la traduzione integrale di tutti i testi OCR delle sue pagine, il mantenimento della struttura `CinefexSearchData.register`, il controllo sintattico e il test nel lettore. Le scansioni originali restano invariate.
