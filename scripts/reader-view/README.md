> **Ambito e limite:** questa guida descrive i formati e gli strumenti di costruzione del Reader View. Non autorizza nuove estrazioni OCR, trascrizioni da immagini o l'uso di scansioni come fonte editoriale per le traduzioni. Per le traduzioni Cinefex si applicano le regole di [AGENTS.md](../../AGENTS.md), RL-05–RL-10. Il proofreading documentato qui opera sui testi e sui mapping già presenti nel repository.

# Reader view tools

The reviewed layouts are in `data/`, with one JSON file per issue. They contain the paragraph order, photo placement, source references and text corrections used by Reader view. The builder writes these into each issue’s `reading.js` file.

Python 3.9 or later is required. The tools use the standard library.

## Building

From the repository root:

```sh
python3 scripts/reader-view/build.py --check
python3 scripts/reader-view/build.py
```

`--check` validates the layouts and compares them with the generated reader files. It checks page references, article assignments, text positions, correction ranges and the checksums of any search text used by the articles. All layouts are checked before any files are written.

To build a separate copy:

```sh
python3 scripts/reader-view/build.py --output /tmp/cinefex-reading
```

This writes `issues/<number>/reading.js` under the output folder. It uses the repository’s existing catalogue and search text. Native article HTML is loaded from the fork-local file `issues/<number>/assets/<source filename>` first. Only when that file is missing or unreachable does the reader try the exact original URL stored in `issues/<number>/reading.js`. Native files are uploaded manually; this builder does not download them. Magazine page images and local-folder browsing are separate reader features.

## Proofreading

You can export the text fragments used by reconstructed articles for review:

```sh
python3 scripts/reader-view/proofread.py export review.json --issues 11,12,15,16
```

Each entry records its article, source page and original text. Edit the `text` value only when a correction is supported by the already-authorized source text for that article. Keep the other fields as they are; do not reconstruct text from page images. Leave out `--issues` to export all reconstructed articles.

Check the corrections, then apply them:

```sh
python3 scripts/reader-view/proofread.py check review.json
python3 scripts/reader-view/proofread.py apply review.json
python3 scripts/reader-view/build.py
```

The tool checks that each fragment still matches the exported version. Corrections are stored in the layout files as replacements against the source text. The search index and original magazine files stay unchanged. After rebuilding, run the prescribed technical checks and inspect the affected Reader View layout; do not use images to generate or transcribe editorial text.

Review files contain article text. Keep them in your working folder and delete them when you have finished with them.

## Layout formats

- `native` uses the original ReadingView HTML, with image references and any source-specific corrections.
- `interactive` assembles the original text lines into paragraphs. Its gallery entries set where photographs and captions appear.
- `indexed` takes text from the search index. Blocks describe paragraphs, headings and photographs. Each text part identifies a page and character range, with any reviewed corrections alongside it.
- `mank` retains the paragraph mapping for the first Reader view article, in issue 172.

Gallery placement and paragraph order are stored in the reviewed layouts. Edit those choices in `data/` only when authorized source data supports the change, then rebuild. Character positions use JavaScript’s UTF-16 indexing, which the proofreading tool handles automatically.

The OCR tools are documented in [../indexing](../indexing/README.md). Running OCR again can change the page text and invalidate existing positions. Do not rerun OCR for the Italian translation workflow. Preserve existing indexed text and mappings; if an authorized source-text change is made for a separate indexing maintenance task, update affected mappings and run the builder’s check before publishing.

## Checks

```sh
python3 -m unittest discover -s scripts/reader-view -p 'test_*.py'
python3 scripts/reader-view/build.py --check
```

Coverage and source-check summaries are recorded in [docs/READER-VIEW.json](../../docs/READER-VIEW.json). The file [docs/VERIFICATION.json](../../docs/VERIFICATION.json) is a retained historical verification report from the original reader project. Its browser results describe that earlier project state; they are not current browser-test results for this fork. The current fork workflow runs only the static Reader View audit and Python unit tests; it does not run automated browser tests.
