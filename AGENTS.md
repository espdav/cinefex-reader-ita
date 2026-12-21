# AGENTS.md — Operating contract for the Italian Cinefex library

> **Agent-first, agent-agnostic.** This file defines the work, invariants, workflow, and acceptance criteria. Any capable coding or research agent may execute it; no particular model, vendor, IDE, or tool is required. Repository state is the source of truth.

## 1. Mission

Maintain and complete the Italian localization of Cinefex Reader across the entire library, one issue at a time, without degrading the original reader.

The work includes:
1. Translating every editorial article in full.
2. Translating every textual caption and other editorial text associated with the article.
3. Preserving the original images and their exact association, order, and placement.
4. Making Italian content available to the reader and searchable wherever the project supports it.
5. Verifying completeness against the authoritative source before marking any issue complete.

Work autonomously: inspect the repository, determine the next concrete task, implement it, test it, update progress metadata, and commit the result. Do not stop at a plan or ask the user to repeat information already present here.

## 2. Non-negotiable source and content rules

### Authoritative sources

- Start from this fork and its current Git history/branch. Check the current repository state before making changes.
- For editorial translation, use the original, native Reading View HTML documents (for example `issues/1/assets/1.ReadingView.html` and `issues/1/assets/2.ReadingView.html`).
- Locate the corresponding native HTML in the repository before translating an issue. Inspect the actual `<page page-num="…">` elements and their contents. Page order in the file is not guaranteed to be numeric.
- If a native source document is not present, search the fork's tracked files, branches, and Git history for the original HTML. Do not silently substitute another representation. If the authoritative native HTML cannot be found, record the blocker and move to another issue for which valid source exists.
- A translation already present in `content/it/` is work in progress, not proof that its source or completeness has been verified.

### Explicitly prohibited

- **Never use Archive.org / Wayback Machine / Web Archive**, including to fetch, reconstruct, or verify source material.
- **Never use OCR**, OCR output, scan-derived transcription, image text recognition, or manual transcription from magazine page images as the basis for editorial translation.
- Do not use the search index/OCR corpus under `assets/data/search/text/` as an authoritative editorial source. It may contain recognition errors, omissions, or legacy drafts.
- Do not invent missing pages, paragraphs, headings, captions, quotations, or image associations.
- Do not translate from memory, summaries, snippets, search-result extracts, or incomplete source fragments.
- Do not alter, replace, regenerate, crop, or otherwise modify original magazine images as part of translation.
- Do not overwrite or modify the original English source HTML or English search data to insert Italian text.

If the source is missing or incomplete, leave the affected page unverified and document the exact source gap. Do not mark the issue complete.

## 3. Repository map and current implementation

Relevant paths:

- `issues/<issue>/assets/*.ReadingView.html` — native article HTML source, when present.
- `content/it/issues/<issue>/pages/<page>.json` — Italian page translations.
- `content/it/manifest.json` — issue-level translation progress and page coverage.
- `assets/js/reading-view.js` — loads the Italian manifest and per-page translation JSON.
- `assets/js/reader-content.js` — renders translated text and places translated captions with their source figures.
- `assets/js/search.js` — Italian search and results presentation.
- `scripts/reader-view/` — existing Reader View tooling and checks.
- `README.md` — project overview and user-facing status.

### Important implementation details

The runtime currently loads translations from:

`content/it/issues/<issue>/pages/<page padded to 3 digits>.json`

The manifest's `issues[issue].translated_pages` list determines which page JSON files are loaded. Keep that list synchronized with actual files. Preserve the existing schema and behavior unless a tested code change is necessary.

A typical translation record is:

```json
{
  "issue": 1,
  "page": "36",
  "heading": "",
  "source_file": "issues/1/assets/2.ReadingView.html",
  "source_heading": "",
  "translation": "Primo paragrafo.\n\nSecondo paragrafo.",
  "translation_status": "full_page_translation",
  "captions": ["Prima didascalia.", "Seconda didascalia."]
}
```

Fields:
- `issue`: numeric issue identifier.
- `page`: source `page-num`, stored as a string.
- `heading`: Italian heading where applicable; otherwise empty string.
- `source_file`: repository-relative authoritative native HTML source path.
- `source_heading`: original heading when useful for traceability.
- `translation`: complete Italian editorial text for that source page. Preserve paragraph boundaries with a blank line (`\n\n`). Use an empty string only when the page contains no editorial prose.
- `translation_status`: use a precise status, normally `full_page_translation`, `caption_translation`, or `partial_page_translation`. A draft must remain explicitly draft/unverified; never label a partial page as full.
- `captions`: optional array of Italian captions in the exact order of caption-bearing image groups on that source page. Preserve empty/missing captions as the source dictates; never shift a caption to another figure.
- Optional notes may record a specific unresolved source issue, but must not be used to disguise incomplete work.

The renderer associates caption strings with figures by source page and order. Therefore:
- Keep every caption in the page's `captions` array, not in `translation`.
- Do not combine captions into a single string.
- Do not add a caption as an editorial paragraph.
- Preserve the original figure/image group order exactly.
- Count caption-bearing groups in the native HTML, not just all images. Inspect unusual structures such as `img-group-not-for-gallery` separately.

### Legacy data warning

Some existing files in `content/it/` and older documentation may refer to OCR-derived search text, JavaScript search bundles, or older target paths. Those are legacy artifacts and are not authority for the current Reading View translation workflow. In particular, do not assume that `source_file` or `target_file` values in an older manifest entry describe the actual native article source. Verify the source path and runtime loading behavior in the current code before changing data formats.

## 4. Required workflow — repeat for each issue

### Step A — establish the real scope

1. Fetch/pull the latest `main`; inspect the working tree and recent commits.
2. Read this file, `README.md`, `content/it/manifest.json`, and the relevant Reader View implementation.
3. Find all native Reading View HTML files for the issue in the fork.
4. Parse every `<page page-num="…">` element. Record the exact page-number set and source order.
5. For each page, inventory:
   - article heading/byline if present;
   - all editorial paragraphs, quotations, lists, and textual headings;
   - every image group and its caption, if any;
   - pages that contain only images/captions or no editorial prose.
6. Compare this inventory with existing Italian JSON files. Identify missing, partial, duplicated, misnumbered, or incorrectly mapped translations.

Never infer page coverage from a consecutive page-number range. Some printed pages may be absent from the HTML source, and some source pages contain only images.

### Step B — translate completely

1. Translate directly from the full native HTML text, not from a summary or snippet.
2. Translate all editorial prose on the page, including quotations and continuations from prior pages.
3. Preserve meaning, technical terminology, names, film titles, credits, and historical context. Use consistent Italian terminology throughout the issue.
4. Keep paragraph boundaries and the original reading order.
5. Translate all textual captions and associate each with its original image group in the `captions` array.
6. Keep images unchanged.
7. Save one JSON file per source page using the zero-padded three-digit filename (for example `036.json`).
8. Use UTF-8 and valid JSON. Escape characters through a JSON serializer rather than manual string concatenation.

Do not mark a page full if any editorial paragraph, caption, heading, or continuation remains untranslated. If the page has captions only, use an empty `translation` and a caption-specific status.

### Step C — verify every page

For each source page, compare the native HTML and Italian record side by side:

- All source editorial paragraphs are represented, in the same order.
- No paragraph is truncated, duplicated, or assigned to the wrong page.
- All textual captions are translated, complete, and in the same order as the corresponding image groups.
- Captions remain captions and render below their own images.
- Heading/byline treatment is correct.
- Names, titles, credits, punctuation, and technical terms are consistent.
- The JSON parses and its `issue`, `page`, and `source_file` fields are correct.
- The manifest includes the page exactly once.

Check especially page-boundary continuations, source HTML pages that appear out of numeric order, image groups that refer to photographs from adjacent printed pages, and pages containing captions but no prose.

A useful programmatic check is to parse each native HTML `<page>`, enumerate caption-bearing image groups, and compare the count with the JSON `captions` array. This count check supplements, but never replaces, human comparison of every caption's meaning and mapping.

### Step D — update progress truthfully

After page JSON files have been saved and checked:
1. Update `content/it/manifest.json` for the issue.
2. Add only source page numbers that have an actual corresponding translation JSON file.
3. Keep page identifiers as strings and sort numerically, without duplicates.
4. Set issue `status` to `in_progress` until every source page is fully translated and verified.
5. Keep `verified: false` until the complete issue has passed the final audit.
6. Only then set `status: "completed"`, `verified: true`, and update `completed_issues` consistently.

Do not count a caption-only page as missing if all of its source captions are translated. Conversely, do not count a page as complete merely because its JSON file exists.

### Step E — test the reader and search

At minimum:
- Validate all changed JSON files with a JSON parser.
- Confirm every manifest page resolves to its expected JSON path.
- Confirm there are no duplicate or nonexistent page references.
- Check JavaScript syntax for any changed JS files.
- Run relevant existing checks, including:
  `python3 scripts/verify-package.py`
  and, when Reader View code or data structures change:
  `python3 scripts/reader-view/build.py --check`
  `python3 -m unittest discover -s scripts/reader-view -p 'test_*.py'`
- Test the affected article in the actual reader in Italian and English. Verify text flow, figure placement, caption placement, page navigation, and no regression to the English view.
- Test Italian search with translated words from the changed pages. Verify the result cards and page results still match the English reader's layout and behavior.

Do not make unrelated refactors while translating unless required to unblock or correct the translation workflow.

### Step F — publish and report

- Commit coherent, reviewable changes to the current working branch. Use descriptive commit messages that identify issue and page range.
- Do not overwrite concurrent work. Before writing, refresh the target file and use its current version/SHA. If another agent has changed the same file, reconcile instead of blindly retrying.
- Keep source HTML and images untouched.
- Report the exact issue/pages completed, pages still missing or blocked, checks run, and commit hash.
- Never claim the whole issue or library is complete unless the manifest and full source audit support that claim.

## 5. Multi-agent coordination

Multiple agents may work on separate issues or disjoint page ranges.

- Assign one agent as the issue integrator. It owns the issue manifest, final page-coverage audit, and completion status.
- Other agents may translate disjoint page ranges and create their page JSON files.
- Do not let multiple agents update the same manifest concurrently. Send page lists and verification evidence to the integrator, who performs one reconciled manifest update.
- Avoid assigning overlapping page ranges. Treat the source HTML page number, not printed-page assumptions, as the unit of ownership.
- Shared code changes to `reader-content.js`, `reading-view.js`, or `search.js` require coordination and regression tests; translation agents should not edit these files unnecessarily.
- Before committing, fetch the latest branch and reconcile any changed files. Never force-push or discard another agent's work.
- Each agent must leave a concise handoff: source file(s) inspected, exact pages changed, captions translated, validation performed, remaining uncertainties, and commit SHA.

## 6. Autonomy and decision policy

Proceed without asking the user when the repository and source make the next step clear.

When blocked:
- First inspect the fork, tracked files, Git history, and existing project documentation.
- Do not work around a missing authoritative source by using prohibited sources or OCR.
- Record the blocker precisely and continue with another independently actionable issue if possible.
- Ask the user only when a decision genuinely requires user input or repository access that no available agent/tool can obtain.

Prefer complete, verified page translations over superficial coverage across many issues. Preserve the original reader's behavior and design. Never sacrifice source fidelity, caption placement, or translation completeness to increase progress counts.

## 7. Definition of done

An issue is done only when:
- Every source `<page page-num>` in every authoritative native Reading View HTML document for that issue has been accounted for.
- Every editorial text block and textual caption has a complete Italian translation.
- Every caption is mapped to the correct original image group and remains below that image in Reader View.
- All original images and English source files remain unchanged.
- The per-page JSON data and manifest are consistent.
- Automated checks and an actual reader review pass.
- The manifest says `completed` and `verified: true` only after this audit.

The entire library is done only when the same definition is satisfied for every issue in the catalog.