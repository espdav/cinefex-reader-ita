# Dati della traduzione italiana

Questa directory contiene i record JSON della Vista lettura italiana, organizzati per fascicolo e pagina, e il manifest tecnico.

## Struttura

- manifest.json registra la copertura tecnica e lo stato di verifica dei fascicoli.
- issues/<numero>/pages/<pagina>.json contiene il testo editoriale tradotto e le didascalie associate alle figure.
- I riferimenti alle fonti e i relativi controlli d'integrità sono documentati in READINGVIEW_SOURCES.md e nei metadati del singolo fascicolo.

I dati originali inglesi e le immagini non vengono sostituiti dai record italiani. La struttura applicativa e il comportamento del Reader sono descritti nel README principale.

## Regole di progetto

Le regole vincolanti per fonti, completezza, didascalie, manifest e verifica sono esclusivamente in AGENTS.md, in particolare RL-05–RL-13. Questo README descrive soltanto la collocazione dei dati e non mantiene uno stato duplicato delle traduzioni.
