# Corpus italiano Cinefex

Questa directory contiene gli artefatti di traduzione italiana del corpus OCR. Gli originali inglesi in `assets/data/search/text/` restano immutati.

## Regole

- Un fascicolo è `completed` solo quando ogni pagina testuale dell'OCR è stata tradotta integralmente.
- Conservare esattamente numero, ordine e struttura delle pagine e la chiamata `CinefexSearchData.register`.
- Non tradurre nomi propri, titoli di opere o crediti quando la traduzione altererebbe l'identificazione; tradurre invece testo editoriale, intestazioni, didascalie e sommari.
- Verificare sintassi JavaScript, conteggio delle pagine e assenza di testo inglese editoriale residuo prima di marcare un fascicolo come verificato.
- Non sovrascrivere mai i file originali inglesi.

## Stato

Il manifesto `manifest.json` elenca tutti i 172 fascicoli e i rispettivi file di destinazione. Al momento nessun fascicolo è dichiarato integralmente tradotto. Aggiornare lo stato solo dopo la verifica completa.

## Formato destinazione

`assets/data/search/it/text/{numero}.js`, con chiave di registrazione `it/text/{numero}`. Il corpus italiano dovrà essere collegato al motore di ricerca solo dopo che il relativo fascicolo e gli indici lessicali italiani sono disponibili.
