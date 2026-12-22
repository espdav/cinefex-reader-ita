# Cinefex Reader MCP — prototipo

Questa directory contiene il generatore del corpus inglese e il primo Worker MCP remoto. Il progetto è in sviluppo: il Worker compila, ma non è ancora pubblicato e non è ancora collegato a un bucket R2 reale.

## Corpus

Generazione locale:

```bash
python mcp/build_corpus.py --strict --output build/mcp-corpus
```

Il generatore riutilizza esclusivamente:
- `assets/data/search/text/<issue>.js`;
- `issues/<issue>/reading.js`;
- `assets/data/catalog.js`.

Non esegue OCR, non scarica fonti e non legge le traduzioni italiane. L'inventario verificato in CI comprende 172 fascicoli, 14.864 pagine associate ad articoli, 81.692 termini, 878 shard e circa 68 MB.

Struttura prodotta:
- `meta.json`;
- `issues/<issue>.json`;
- `words/<prefix>.json`.

Le pagine sono registrate alla granularità `page_text`: l'indice inglese esistente aggrega il testo a livello di pagina e non consente di distinguere in modo affidabile prosa e didascalie.

## Worker MCP

Endpoint previsto: `https://<worker-host>/mcp`.

Health check: `https://<worker-host>/health`.

Strumenti read-only:
- `search_catalog`: ricerca AND lessicale con varianti inglesi, filtri per fascicolo/anno e paginazione;
- `get_article`: metadati e brevi estratti delle pagine di un articolo;
- `get_page`: testo indicizzato di una pagina e relativo link Reader;
- `get_issue`: inventario degli articoli di un fascicolo.

Per una domanda italiana, il client deve conservare la domanda originale in `query` e fornire in `query_variants` fino a tre formulazioni inglesi brevi. Il server cerca esclusivamente nel corpus inglese. I risultati riportano fascicolo, articolo, autore, pagina, estratto inglese e URL Reader verificato.

Il Worker usa Cloudflare Agents SDK e Streamable HTTP stateless. Il binding R2 è denominato `CORPUS`; `CORPUS_PREFIX` identifica lo snapshot del corpus pubblicato. Il generatore crea gli oggetti, ma il processo di pubblicazione/versionamento su R2 non è ancora implementato.

## Stato e vincoli prima della pubblicazione

- Cloudflare Workers + R2 è un candidato, non una scelta definitiva.
- Il nome del bucket in `wrangler.toml` è provvisorio e il bucket non è stato creato.
- Non sono configurati account, token o segreti Cloudflare.
- Non eseguire `npm run deploy` finché upload atomico del corpus, benchmark, rate limiting, controllo di accesso e test sui client non sono completati.
- L'endpoint attuale è read-only e non richiede autenticazione; non va pubblicato così com'è prima di aver definito le protezioni contro abuso e consumo incontrollato.
- GitHub Actions esegue test Python, build rigoroso del corpus e dry-run Wrangler in una copia temporanea, senza includere `node_modules` nell'artefatto GitHub Pages.

Comandi di sviluppo:

```bash
cd mcp
npm install
npm run dry-run
npm run dev
```
