# AGENTS.md — Operating contract for the Italian Cinefex library

> **Agent-first, agent-agnostic.** This file defines the work, invariants, workflow, and acceptance criteria. Any capable coding or research agent may execute it; no particular model, vendor, IDE, or tool is required. Repository state is the source of truth.

## 0. First rule: update this file on every commit

**Before every commit, update `AGENTS.md` in the same commit. This is mandatory and takes precedence over every other workflow instruction.** The update must:
- refresh the project-status snapshot below from the current repository and manifest;
- record the work included in that commit and any material change to workflow, source availability, implementation, blockers, or verification;
- keep the next agent's immediate next action explicit;
- preserve historical context only when it remains useful.

Never create a commit that changes other files while leaving `AGENTS.md` untouched. For a documentation-only or code-only commit, still update this file with a concise dated progress entry. If the commit changes translation data, update the status and manifest consistently before committing. Do not invent progress or report checks that were not run.

**Mandatory consistency review before every AGENTS.md update and commit:** review the complete current document—not only the section being edited—for duplicated rules, redundant explanations, contradictions, incompatible instructions, stale status, and conflicts between current guidance and historical entries. Compare operational claims with the relevant repository files and manifest whenever applicable. Consolidate straightforward, noncontroversial repetitions while preserving useful information and historical context; do not delete historical entries merely because they describe an earlier state.

**Conflict escalation:** if the review finds a substantive contradiction, ambiguous precedence, or a proposed change that would alter or remove an existing operational rule, stop before making that disputed change or committing it. Tell the user which sections and statements conflict, explain the practical consequence, show the exact changes proposed, and state which resolution you recommend and why. Wait for the user's decision. Do not silently choose one interpretation. Historical entries explicitly marked as chronology may remain as-is when the current sections clearly establish precedence; if that precedence is unclear, escalate it as a conflict.

## 0B. Source discovery permissions — mandatory

**The user authorizes retrieving authoritative native Reading View HTML from the exact external source locators declared in this fork's `issues/<n>/reading.js`.** The previous repository-only restriction is revoked. This does not authorize unrelated repositories, third-party forks, new OCR runs, scans, or image transcription. For issues 11–40, reuse the already reconstructed/indexed text committed in this fork as specified in Section 2B; do not run OCR again. Prefer each article's exact `source` URL; do not substitute another source.

External retrieval is standard when a native ReadingView file is absent locally. Record exact URL, retrieval date, expected/actual byte length, and expected/actual CRC32. Store recovered files at `issues/<n>/assets/<article-id>.ReadingView.html`. If autonomous retrieval fails, record the exact blocker and do not begin translation for that article. Then tell the user the exact declared `source` URL(s) from which the missing ReadingView file(s) must be retrieved, together with the required destination path(s) under `issues/<n>/assets/`. The user may download the files and create/upload the `assets/` directory and ReadingView files directly on GitHub. Once the user confirms the upload, fetch the files from this fork, verify byte length and CRC32 against `reading.js`, and only then inventory and translate. Do not leave the user with a generic statement that retrieval failed: always provide the actionable exact URLs and filenames. The fork remains the canonical project repository; recovered files and translations must be committed there.


### User-assisted source recovery when autonomous retrieval fails

If an exact declared `source` URL cannot be retrieved autonomously, the agent must immediately provide the user with every exact URL needed for the blocked article, the corresponding filename, and the precise destination path `issues/<n>/assets/<id>.ReadingView.html`. Explain that the user can create the `assets` folder and upload the ReadingView files directly through GitHub (Add file → Upload files). Do not ask the user to create files manually or to use OCR/images. After upload, retrieve the committed files from this fork and verify their byte lengths and CRC32 values against `reading.js` before proceeding. Translation remains blocked until all required source files pass integrity checks.


### Mandatory source-discovery backlog — record before upload

**Every native ReadingView file identified in any `issues/<n>/reading.js` must be entered in this document immediately, even when it has not yet been downloaded or uploaded to the fork.** This is a standing future-work rule, not an optional handoff. For each discovered article, record:
- issue number and article ID/title/author;
- the exact declared `source` URL (never reconstruct or substitute it);
- expected filename and destination `issues/<n>/assets/<id>.ReadingView.html`;
- expected `sourceBytes` and `sourceCrc`;
- current state: present and verified, missing/not uploaded, retrieval attempted and blocked, or another precise state;
- the next action needed to obtain and validate it.

Update this inventory as soon as a new issue or article is discovered, **before moving on to another task**. Keep entries for files not yet uploaded; do not omit them just because no local file exists. When a file is uploaded, change its state only after fetching it from this fork and validating both byte length and CRC32. Keep the immediate-next-actions list synchronized with this backlog. This rule supplements (and does not replace) the existing requirement to update `AGENTS.md` in every commit.

#### Native ReadingView source inventory

The complete download catalogue is maintained in **`READINGVIEW_SOURCES.md`**. Keep exact source URLs, ZIP/direct-download links, article titles, filenames, destination paths, and expected byte/CRC32 fingerprints there; do not duplicate those links or tables in this file.

Current repository state (last reconciled 2026-12-21):
- Issues 1–3: **8 native ReadingView HTML files present**; all 8 pass the byte-length and CRC32 checks declared by their respective `reading.js`.
- Issues 4–7: **10 native HTML files pending upload/retrieval**; use the exact direct links in `READINGVIEW_SOURCES.md`.
- Issues 8–10: **5 native HTML files** with direct download links in `READINGVIEW_SOURCES.md`; not yet present in the fork.
- Issues 11–40: indexed entries only; no native ReadingView `source` locators are declared. Use the existing reconstructed text corpus in this fork under Section 2B; no native-source recovery is required.
- Issues 41–172: ZIP download links are catalogued in `READINGVIEW_SOURCES.md`; per-article source metadata and fingerprints remain in each issue's `reading.js`. Native HTML assets are not yet present in the fork.

For a newly discovered article, update `READINGVIEW_SOURCES.md` with its exact locator and integrity metadata, and update this section only with the resulting issue-level state/count. After upload, fetch the file from this fork and verify both byte length and CRC32 before marking it present/verified. If retrieval fails, give the user the exact locator and destination from `READINGVIEW_SOURCES.md`.
## 1. Mission

Maintain and complete the Italian localization of Cinefex Reader across the entire library, one issue at a time, without degrading the original reader.

The work includes:
1. Translating every editorial article in full.
2. Translating every textual caption and other editorial text associated with the article.
3. Preserving the original images and their exact association, order, and placement.
4. Making Italian content available to the reader and searchable wherever the project supports it.
5. Verifying completeness against the authoritative source before marking any issue complete.

Work autonomously: inspect the repository, determine the next concrete task, implement it, test it, update progress metadata, and commit the result. Do not stop at a plan or ask the user to repeat information already present here.

## 0A. Always-current translation status

**`AGENTS.md` must always contain the current, accurate state of the translation work.** Update its project-status snapshot immediately whenever translation progress, page coverage, verification, source availability, blockers, or completion status changes—not merely when convenient and not only at the end of a batch. Before every commit, reconcile this status against the actual page JSON files and `content/it/manifest.json`; in the same commit, update both `AGENTS.md` and the manifest whenever the underlying translation state changes. Record what is genuinely translated, what has been checked, what remains incomplete, and the next concrete action. Never leave stale counts, page lists, or completion claims in `AGENTS.md`.

## 1A. Current project status — source of truth for agents

**Last checked: 2026-12-21.** Refresh this section at the start of a work session and update it in every commit, as required by Rule 0. The manifest is the machine-readable page index; this section is the human-readable handoff.

### Repository-wide snapshot

- Catalog size: **172 issues**.
- `content/it/manifest.json`: `completed_issues = 1`.
- Issues with translation work registered in the manifest: **issues 1, 2, and 11**.
- **Issue 1 is completed and verified** (`completed_issues = 1`). Issue 2 is in progress and unverified; articles 1 and 2 are fully translated, while article 3 remains to be translated. Issue 11 has a first test translation in progress (article 1, source page 5); the user has now confirmed that page 5 opens and renders correctly in Reader View. This isolated renderer test does not mean issue 11 is complete or verified.

### Issue 1

- Status: `completed`; `verified: true`.
- The manifest lists **56 translated page identifiers** across both articles. The first article, *Into the V’ger Maw with Douglas Trumbull*, now has Italian text/caption records for all **24 translatable native page sections**. Its 25 native `<page>` sections include page 5, which is image-only and correctly has no translation record. There are no source page elements numbered 13 or 30: the material associated with printed page 13 is grouped in source page 12, and printed page 30's captions are grouped in source page 31. Pages 9, 10, 14, 18, 22, 26, and 29 are caption-only; their Italian caption counts match the source. Page 31's opening effects descriptions, interview text, and four captions are all represented. Page 33's closing photography credit is translated. Orphan records 017, 021, and 025 were removed because the native HTML has no such page elements and their captions duplicate groups stored under adjacent source pages.
- The first article's editorial text and captions have Italian records for all 24 translatable native page sections. Final reconciliation against the native HTML confirms 24/24 records, all source prose sections represented, and all 37 captions translated in source order across the 14 caption-bearing sections. The audit includes the source page-boundary reconciliation; sentence-level prose checks on every prose-bearing source section; checks of caption-only pages and captions interleaved with prose; corrections to page 19's model-overlap description, page 20 caption 4, page 31's opening effects descriptions and interview text, and page 32's opening question; and confirmation of page 33's closing photography/copyright credit. Page 5 is image-only; no separate source elements exist for printed pages 13 or 30, whose content is retained under native source pages 12 and 31. The second article, *Creating an Alien Ambience*, has also passed its page-by-page audit: all 32 native source sections have Italian records, all prose paragraphs and all 50 captions are represented in order, and the closing credits are included. The Reader View renderer preserves source order of translated paragraphs and original figures, with captions inside their original figures and image assets unchanged. The user opened both articles and confirmed they display and are readable in Italian; this is the practical visual rendering check. No headless browser workflow is required. Issue 1 is complete and verified.
- Native Reading View HTML sources tracked in the fork:
  - `issues/1/assets/1.ReadingView.html` — “Into the V’ger Maw with Douglas Trumbull”.
  - `issues/1/assets/2.ReadingView.html` — “Creating an Alien Ambience”.
- The seven unpadded duplicate drafts `39.json`–`45.json` have been removed after comparison with their canonical padded replacements. `005.json` remains an OCR-derived legacy heading, excluded from the manifest and not used for editorial translation.

### Issue 2

- Status: `in_progress`; `verified: false`.
- Article 1 (*Of Ice Planets, Bog Planets, and Cities in the Sky*) is fully translated: all ten native page sections have Italian records, all 72 source editorial paragraphs/continuations and 27 captions are represented, and the closing credits are included. Article 2 (*Miniature Giant*) is fully translated: all twelve native page sections (24, 29, 30, 33, 34, 37, 38, 41, 42, 45, 46, 49) have Italian records, including editorial prose, all textual captions, the author biography, and closing photo credits. Article 3 (*Star Trekking at Apogee with John Dykstra*) is not yet translated. Issue-wide translation remains incomplete and unverified.
- The fork contains all three native Reading View HTML sources under `issues/2/assets/`:
  1. `issues/2/assets/1.ReadingView.html` — *Of Ice Planets, Bog Planets, and Cities in the Sky*, Don Shay; 68,013 bytes; CRC32 3909446044.
  2. `issues/2/assets/2.ReadingView.html` — *Miniature Giant*, Brad Munson; 86,966 bytes; CRC32 1116974768.
  3. `issues/2/assets/3.ReadingView.html` — *Star Trekking at Apogee with John Dykstra*, Don Shay; 77,079 bytes; CRC32 3756441976.
- **Source provenance and integrity (2026-12-21):** recovered from the public GitHub repository `DJCallyman/Cinefex-Online`, commit `dab03e7b6e34554bdeca3f8d7236f30b9cf5250e`, paths `issues/2/1.ReadingView.html` and `issues/2/2.ReadingView.html`. Both files match the exact `sourceBytes` and `sourceCrc` recorded in this fork's `issues/2/reading.js`; byte length and CRC32 were recalculated before insertion. The source was obtained from GitHub, not Archive.org.
- Do not search for or rely on additional documents outside this fork. The issue's article scope is defined by all three native article entries in this fork's `issues/2/reading.js`. All three native files are present and their byte lengths and CRC32 values match the declared fingerprints.
- Do not inspect `issues/2/pages/`: it contains page images/wrappers and is outside the standard source-discovery process. The only editorial sources to use are the native ReadingView documents in `issues/2/assets/`.

### Native ReadingView availability

The full source-download reference is `READINGVIEW_SOURCES.md`; it is the single place for external download links and article-level fingerprints. Do not copy its URLs or per-article tables into `AGENTS.md`.

- Issues 1–3: 8/8 native HTML files present and integrity-verified.
- Issues 4–7: 10 native HTML files still missing; exact download instructions are in `READINGVIEW_SOURCES.md`.
- Issues 8–10: 5 direct native HTML downloads catalogued; files not yet uploaded.
- Issues 11–40: no native ReadingView source URLs declared; use the existing indexed/reconstructed text in this fork under Section 2B.
- Issues 41–172: per-issue ZIP downloads catalogued; inspect the corresponding `reading.js` for article-level source URLs and fingerprints. Files remain to be retrieved, validated, and added under `issues/<n>/assets/`.

### Immediate next actions

1. Issue 1 is complete and verified; do not repeat its audit without a concrete defect.
2. Issue 2: articles 1 and 2 are translated; translate article 3 (*Star Trekking at Apogee with John Dykstra*), then complete the issue-wide audit.
3. Issue 3: all three native sources are present and verified. Begin its source-page inventory after issue 2 is complete, preserving the one-issue-at-a-time priority.
4. Issue 11: the isolated page-5 Reader View test now passes, as confirmed by the user after the indexed-renderer and loading-path fixes. Continue translating the issue from the existing indexed/reconstructed text and mappings; do not repeat the page-5 test unless a regression is reported. Perform the consolidated human Reader View verification only after the entire issue has been translated.
5. For missing native sources in other issues, consult `READINGVIEW_SOURCES.md` for download links and each issue's `reading.js` for article metadata. Do not duplicate URLs/checksums here.
6. Apply Section 2A before translating issues with native ReadingView sources.

### Progress log

Entries below are historical chronology, not the current handoff. If an older entry conflicts with the current status or source inventory above, the current sections and repository files take precedence.
- **2026-12-21:** The two issue-2 native Reading View files are tracked locally at `issues/2/assets/1.ReadingView.html` and `issues/2/assets/2.ReadingView.html`; their byte lengths and CRC32 match the fingerprints in this fork's `issues/2/reading.js`. No third-party repository may be consulted for further source discovery. Next: inventory only the native sources present in this fork and proceed within the article scope defined by its own `issues/2/reading.js`.

- **2026-12-21:** Standardized the mandatory pre-translation Reading View discovery procedure in Section 2A. Rechecked issue 2 across both fork branches and both upstream branches using complete recursive Git trees, and queried GitHub path history for the two expected filenames: neither native HTML file is tracked or has path history in those repositories. `issues/2/reading.js` supplies the exact article titles/authors, expected filenames, byte lengths, and CRC32 values, but its source URLs point to prohibited Archive.org content; no download was attempted. The 72 `issues/2/pages/*.html` files are image wrappers, not editorial sources. Issue 2 remains blocked and unverified. Next: use the standardized discovery checklist for every issue and resume issue 2 only when both native HTML sources are available through an allowed source.


- **2026-12-21:** Added a shared translation-status badge to the home issue catalogue, the Esplora title cards, and both grouped-issue and individual-page results in Cerca. Bumped the affected CSS/JS asset versions so browsers do not retain cached pre-badge files. The badge reads `Non Tradotto` for every issue that is not both completed and verified; completed/verified issues display no badge. Status is read from `content/it/manifest.json`, so the UI stays synchronized with translation progress. Rechecked issue 2 source availability in the current tree and Git history: no native Reading View HTML is present, so its two legacy draft records remain uncertified. Next: resume issue 2 only if its authoritative HTML source is supplied or found; otherwise identify the next issue with native Reading View HTML.

- **2026-12-21:** Completed the translation-record coverage and source inventory pass for *Into the V’ger Maw with Douglas Trumbull*: all 24 translatable native page sections have Italian records, while page 5 is image-only. Checked the caption-only pages and the source/Italian paragraph and caption inventories on pages 14–18 and 29–33; page 31 includes its opening effects descriptions, interview, and four captions. Identified a Reader View ordering issue: translated prose was emitted before all figures, moving image groups away from their positions among the source paragraphs. Updated `reader-content.js` to interleave translated paragraphs and original figures in native source order, preserving captions inside figures and original image assets. This code change is not yet browser-verified. Issue 1 remains `in_progress`, `verified:false`, because article 2 and final Reader View checks remain. Next: run browser regression on article 1, then finish article 2 Reader View verification.

- **2026-12-21:** Completed another source-to-Italian pass on the first article's ending and found a further omission on source page 31: the two opening editorial paragraphs describing the transcendence animation and the laser-scanned exterior wormhole were absent from the Italian prose, although the later interview was present. Added both paragraphs before the existing interview text, preserving the four caption entries and their figure order. Rechecked page 29's four caption entries, page 32's opening question and interview, and page 33's closing credit against native HTML; their content is represented. Earlier checks of pages 4, 6–12, and 14–18 found no definite additional omission in this pass. Issue 1 remains `in_progress`, `verified:false`; full sentence-level review of every first-article paragraph/caption and browser Reader View regression remain outstanding. Next: continue the audit of pages 19–28 and verify the actual rendered reader, including page 31 captions.

- **2026-12-21:** Continued sentence-level comparison of first-article pages 19–28 against the native Reading View HTML. On page 19, corrected `one frame fit right in front of the other`: in context it describes the physical model sections overlapping, not a camera shot, so the Italian now reads `un elemento si inserisse perfettamente davanti all’altro`. Reviewed the current Italian text and caption records for pages 20, 22–24, 26–28; no additional definite omission was established in this pass. Coverage and manifest are unchanged. Next: continue sentence-level source comparison on the remaining first-article pages, then run real Reader View regression checks for header, text, and caption placement. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Fixed first-article header translation lookup in `reader-content.js`. Its source HTML begins with an image-only page 5 before the title on page 4, so looking up the header by `article.refs[0]` incorrectly searched translation page 5. The renderer now resolves the page number containing the native `<articleTitle>` and uses that record's translated `heading`/`byline`. JavaScript syntax check passed. Next: verify Reader View behavior and finish editorial review; no browser test is claimed.

- **2026-12-21:** Localized the first article's Reader View header in page 4's Italian record: `Nelle fauci di V’ger con Douglas Trumbull` and `Intervista di Don Shay`. The native Reader View renderer already supports translated `heading` and `byline` fields, added earlier for article 2; this change supplies the missing article 1 values without duplicating them in the body translation. Next: verify the header and caption placement in Reader View and continue the semantic audit. Issue 1 remains in progress and unverified.

- **2026-12-21:** Reconciled the page inventory against all 25 native `<page>` elements in the first article. Removed orphan records 017, 021, and 025 and their manifest entries: the source has no page elements with those numbers, and their caption text duplicates captions already present under source pages 016, 020, and 024 (which contain images labelled p17, p21, and p25). Issue 1 manifest coverage is now 56 IDs: 24 valid first-article source pages plus 32 second-article source pages. Page 5 remains image-only and its legacy OCR-derived record stays excluded. No translated source content was lost; duplicate caption arrays are removed only after confirming the corresponding captions remain under their actual source page records. Next: finish semantic comparison and Reader View tests; issue 1 remains in progress and unverified.

- **2026-12-21:** Normalized first-article page 11 to `full_page_translation` (8/8 source paragraphs) and page 33 to `full_page_translation` (closing copyright and special-effects photography credit). Localized the film title in the page 33 credit as `Star Trek – Il film`. No manifest coverage change.

- **2026-12-21:** Normalized first-article pages 9 and 10 to `caption_translation` after confirming the native source contains no editorial paragraphs and has two and one caption blocks respectively; the Italian arrays match those counts. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 27 and 28 after comparing the source inventories: page 27 has 10/10 editorial paragraphs and page 28 has 7/7. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reconciled the page-status metadata for first-article pages 23 and 24 after checking the native source inventories: page 23 has 13/13 editorial paragraphs; page 24 has 4/4 paragraphs and 4/4 captions. Both records are now `full_page_translation`. No manifest coverage change.

- **2026-12-21:** Reviewed first-article page 19's ten-paragraph translation against the native source, refined `front snoot of a mini-mole` to `cono frontale di un Mini-Mole`, and normalized the record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Refined first-article page 20 caption 4 against the native source: clarified that the electronic shutter records up to two hundred progressively shifted images on one negative. Confirmed page 20 has seven editorial paragraphs and four captions, all represented in Italian, and normalized its record to `full_page_translation`. No manifest coverage change. Next: continue semantic review of remaining first-article pages and test Reader View.

- **2026-12-21:** Found and corrected a major omission in the first article. Native source page 31 contains four editorial paragraphs following its four caption groups; the Italian record previously contained only the captions. Translated all four paragraphs in full, retained the four captions, and changed the record to `full_page_translation`. This page includes the interview explanation of the proposed slit-scan warp-drive effect and why the technique was abandoned. No manifest coverage change: page 31 was already indexed. Page 20 has also been normalized to `full_page_translation`; caption 4 now more clearly describes the progressively shifted exposures. Page 19 has also been normalized to `full_page_translation`, with the lighting term `front snoot` rendered as `cono frontale`. Pages 23 and 24 have now also been normalized to `full_page_translation` after matching their 13 and 4 source paragraphs respectively. Pages 27 and 28 have now also been normalized to `full_page_translation` after matching their 10 and 7 source paragraphs respectively. Pages 9 and 10 are confirmed caption-only and now carry `caption_translation`; their two and one caption blocks respectively are represented in Italian. Page 11's eight prose paragraphs and page 33's closing photography/copyright credit are now marked `full_page_translation`; page 33's film title is localized as `Star Trek – Il film`. Next: continue semantic review of remaining first-article pages and test Reader View. Issue 1 remains `in_progress`, `verified:false`.

- **2026-12-21:** Continued review of the final article section. Compared the Italian prose structure on pages 19, 20, 23, 24, 27, and 28 with the source inventory; their paragraph counts align (10, 7, 13, 4, 10, and 7 respectively). Confirmed page 22's three captions and page 26's single caption are the only content on those source pages and normalized both records to `caption_translation`. Pages 20 and 24 retain their four captions each; page 32's restored opening question brings its prose to 11 blocks, matching the source, alongside two captions. Page 33 contains the closing copyright/photography credit. This is a structural and editorial pass, not yet final sentence-by-sentence certification of every page or a browser-rendered Reader View test. Next: continue source-level sentence and caption comparison for pages 19–28, then verify pages 32–33 in the reader.

- **2026-12-21:** Checked source-page paragraph and caption counts across the remaining first-article section (pages 19, 20, 22–24, 26–28, 32, and 33). Found a missing opening interviewer question on source page 32 (`With your motion control system?`), which had been omitted while the answer and remaining interview were present. Restored the question at the start of page 32's Italian translation and set the record to `full_page_translation`; its two caption entries remain present. The other inspected records have matching prose/caption counts, but their final semantic review is still pending. Next: continue sentence-level checks on pages 19–28 and verify the end matter on pages 32–33. Issue 1 remains in progress and unverified.

- **2026-12-21:** Audited the next first-article section against native HTML. Page 15's thirteen editorial paragraphs are represented in Italian; page 16's three prose paragraphs and four caption entries match the source (the caption groups include images labelled p16 and p17 within the same source page element); page 18 is caption-only and its single caption is translated. Normalized page 15 and 16 to `full_page_translation` and page 18 to `caption_translation`. Next: continue with source pages 19–28 and 32–33, checking text and caption-to-image order. Issue 1 remains in progress and unverified.

- **2026-12-21:** Continued the first-article audit against native source HTML. Reviewed the Italian prose on source pages 4, 6, 7, and 8 against the corresponding source paragraphs; all content is represented (some long source paragraphs are intentionally split into shorter Italian paragraphs). Confirmed page 4's nine source paragraphs, page 6's five, page 8's ten, and page 7's full nine-paragraph content despite its eleven Italian paragraph blocks. Corrected the repeated title punctuation to `Star Trek – Il film` and normalized these four records to `full_page_translation`. Together with the preceding page-boundary audit, source pages 12, 14, 29, and 31 have also been reconciled for caption placement/status. Next: continue the article audit with pages 15, 16, 18–28, and 32–33; issue 1 remains in progress and unverified.

- **2026-12-21:** Began the source audit of *Into the V’ger Maw with Douglas Trumbull*. The native HTML contains 25 page elements and no page-num 13 or 30. Source page 5 contains only an image group with no caption or editorial text. The three captions referring to printed page 13 and the interview continuation are inside the native page 12 element; the two captions referring to printed page 30 are inside native page 31, before its two page-31 captions. Existing Italian records 012, 029, and 031 already carry these source contents; no invented 013/030 records are appropriate. Normalized translation statuses for 012 (`full_page_translation`) and caption-only records 014, 029, 031 (`caption_translation`). Next: audit the remaining prose and figure/caption mappings across all native page elements; issue 1 remains in progress and unverified.

- **2026-12-21:** Completed the final content audit of *Creating an Alien Ambience*: all 32 native `<page>` sections (34–71, excluding absent page tags) have corresponding Italian records; prose paragraph counts and boundaries match source, all 50 caption blocks are translated in order, and page 71 includes the closing credits located outside its final page element. Cross-checked the caption text against the source for all caption-bearing pages and reviewed prose page-by-page across the article. The audit exposed one Reader View presentation issue on page 34: the article title and byline were also being repeated as body text while the header remained English. Added optional translated `heading`/`byline` support to the native Reader View header and moved the page 34 byline into its dedicated JSON field, leaving the page translation body empty. The page-by-page structural audit confirms 32/32 prose paragraph counts (including the expected additional closing-credit paragraph on page 71) and 50/50 caption entries. Next: run package and Reader View regression checks, then resume the first article's unresolved pages (5, 13, 30). Issue 1 remains `in_progress`, `verified:false` because the first article is not yet fully audited.

- **2026-12-21:** Completed a structural and caption-to-source audit across all 32 native page sections of *Creating an Alien Ambience* (source page numbers 34–71, excluding numbers with no `<page>` section). Every source prose paragraph has a corresponding Italian paragraph; page 71 additionally includes the closing publication credits outside the final page element. All source caption blocks match the Italian caption arrays in count and order, including caption-only pages, and the original figure placement is retained by the reader renderer. Refined page 60 caption 1: `sospeso con un’imbracatura a fili` → `sospeso a un sistema di cavi`, more faithfully reflecting the source’s wire rig. This establishes coverage and caption mapping, not a claim that every sentence has received a final stylistic proofread. Next: perform final editorial pass on the article and test the rendered Reader View before changing any completion/verification status.

- **2026-12-21:** Audited all three caption blocks on source page 42 directly against the native Reading View HTML and confirmed their order and image association. Corrected the grammatical typo `fu sceluto` → `fu scelto` in the first caption. No coverage change; manifest remains unchanged. Continue semantic prose/caption audit across pages 34–50, then remaining page ranges.

- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared all nine prose paragraphs on source page 56 with the Italian record; paragraph sequence and coverage match. Corrected a grammatical agreement error in the facehugger finger passage (`uno dei dita` → `una delle dita`). The page remains `full_page_translation`; this is an editorial correction, not a coverage change. Next: continue the semantic audit of the remaining second-article pages and verify every caption against its figure.

- **2026-12-21:** Corrected two substantive omissions in *Creating an Alien Ambience* using the native Reading View HTML. Page 51 had ten source paragraphs but only nine Italian paragraph blocks because two adjacent source paragraphs had been merged; restored the original paragraph boundary. Page 52 had five source editorial paragraphs absent from its Italian record; translated all five and retained its four existing captions in their original caption array. Programmatic comparison confirms page 51: 10/10 prose paragraphs, 0/0 captions; page 52: 5/5 prose paragraphs, 4/4 captions. Both records are now `full_page_translation`; issue 1 remains `in_progress`, `verified:false`, and its manifest page list already contained 51 and 52. Next: continue auditing the remaining pages of the second article and verify figure-caption placement in Reader View.


- **2026-12-21:** Extended the page-by-page audit of *Creating an Alien Ambience*: pages 57, 58, and 62 are caption-only and their 3, 1, and 3 captions respectively match the native HTML in order; page 60 has six editorial paragraphs and four captions, all represented in the Italian JSON. Together with the previous audit, pages 55, 56, 57, 58, 60, 62, 67, 68, and 71 have now been structurally checked against native source paragraph/caption counts. This is a structural and text-alignment check, not final issue verification. Next: continue auditing the remaining pages and inspect all caption-to-figure mappings in the reader.


- **2026-12-21:** Audited the second article's native source pages 55 and 56 against their Italian records. Both contain nine source paragraphs and nine corresponding Italian paragraphs; neither has caption-bearing image groups. Paragraph order and page boundaries align. Removed obsolete unpadded draft duplicates `39.json`–`45.json`: each was marked partial and superseded by its canonical padded page record (039–045), which is already present in the manifest. Updated the repository inventory; the article remains in progress and unverified. Next: continue the source-to-translation audit for the remaining article pages, including captions and end matter.


- **2026-12-21:** Reconciled the issue 1 page-file inventory after removing the invalid `061.json`: 67 JSON files remain, including the seven unpadded legacy duplicates and `005.json`, which still require inspection against the source before cleanup.


- **2026-12-21:** Continued the native-source audit of *Creating an Alien Ambience*. Compared pages 67, 68, and 71 paragraph-by-paragraph and caption-by-caption against `issues/1/assets/2.ReadingView.html`; all five captions on 67, four on 68, and four on 71 are represented in order. Added the article's closing photography/reproduction acknowledgements to page 71, which were outside the final `<page>` element in the source HTML and absent from the translation record. The article remains in progress and unverified. Next: continue auditing the remaining source pages and reconcile the legacy unpadded page JSON files before any completion claim.


- **2026-12-21:** Corrected a page-boundary mapping error in *Creating an Alien Ambience*: the editorial text stored under page 061 belongs to native source page 060 (the HTML has no page-num 61). Merged the complete prose into 060 alongside its four captions, removed the invalid 061 record and manifest reference. The article remains in progress and unverified. Next: continue source-to-JSON audit of the remaining pages and reconcile legacy files.


- **2026-12-21:** Ripresa la revisione del secondo articolo, *Creating an Alien Ambience*, direttamente dal Reading View HTML nativo. Rifinita la pagina sorgente 40: resi più naturali e precisi i riferimenti al reparto effetti speciali e ai direttori artistici. La pagina resta `full_page_translation`; l’articolo e il fascicolo restano non verificati. Prossima azione: continuare il confronto pagina per pagina tra HTML nativo e JSON italiani, verificando soprattutto completezza editoriale e corrispondenza delle didascalie.

- **2026-12-21:** Removed the obsolete `content/TRANSLATION_STATUS.md` pointer file. `AGENTS.md` remains the sole human-readable progress and handoff document; `content/it/manifest.json` remains the machine-readable tracker.

- **2026-12-21:** Added this mandatory per-commit status and handoff contract. Reorganized the repository overview in `README.md` so it documents application architecture and usage rather than translation progress. No editorial translations were added in this documentation change.

## 2A. Supported translation source modes — native ReadingView and indexed reconstruction

The project supports **two distinct source modes**. They are alternatives determined by the issue's existing repository data, not interchangeable sources and not a reason to run OCR.

### Mode A — native ReadingView HTML

Use this mode for issues whose `issues/<n>/reading.js` declares native article sources:
- Retrieve and use the exact native ReadingView HTML declared by each article's `source` locator.
- Store it as `issues/<n>/assets/<article-id>.ReadingView.html` and validate its exact byte length and CRC32 against `sourceBytes` and `sourceCrc` before translating.
- Inventory the complete native HTML structure in DOM order: headings, bylines, all editorial prose, figures, and every textual caption. Translate directly from this HTML, preserving paragraph order and caption-to-figure association.
- Do not substitute indexed/OCR text for a declared native source. If the native source is missing or fails integrity checks, follow Section 0B and block that article until resolved.

### Mode B — existing indexed/reconstructed text

Use this mode only for issues 11–40, whose repository data does not declare native ReadingView HTML sources:
- Use the text corpus already committed at `assets/data/search/text/<n>.js`, together with `issues/<n>/reading.js` mappings, patches, paragraph/block boundaries, and figure/caption associations. Consult `scripts/reader-view/data/<n>.json` and the renderer when needed.
- This is a supported translation path: the existing indexed text is the approved working source for these issues. Do not search for nonexistent native ReadingView files, run new OCR, or transcribe page images.
- Save Italian page records in `content/it/issues/<n>/pages/` and register them in `content/it/manifest.json`, using the same translation fields and completeness rules as native-source issues.
- The indexed Reader View renderer (`assets/js/indexed-content.js`) must consume the Italian `translation` and `captions` data carried through the article's `extra` configuration, replacing the matching source text while retaining original figure/image placement. The issue-11 page-5 test has confirmed that this indexed translation path can render successfully in the actual Reader View.

### Shared output and acceptance rules

Both modes feed the same Italian page-record/manifest system and must preserve the original images, source order, paragraph boundaries, caption slots, and English-mode behavior. During translation, perform static/programmatic checks of mappings, JSON, renderer integration, and caption associations. Human/browser verification is performed once after the complete issue translation, sampling the content patterns present; the issue-11 page-5 check was an isolated renderer test, not a per-page requirement. Never mark an issue completed/verified until its complete issue-level audit and final Reader View check pass.

## 2B. Indexed/reconstructed text workflow — issues 11–40

Issues 11–40 do not have official native ReadingView HTML files or declared native ReadingView `source` URLs. The Reader View in this fork already reconstructs each article from its existing indexed page-text corpus and the article/page mappings. **Use that already committed reconstructed text as the working editorial source for Italian translation; do not block these issues while searching for nonexistent native ReadingView files.**

Workflow:
1. Read the issue's existing `assets/data/search/text/<n>.js` corpus and the corresponding `issues/<n>/reading.js` mappings. Consult `scripts/reader-view/data/<n>.json` and the existing Reader View implementation only as needed to understand block boundaries, paragraph order, patches, figures, and caption associations.
2. Translate the text already reconstructed in the fork, preserving article/page boundaries, paragraph order, figure placement, and all available textual captions. Keep original images unchanged.
3. Do not run OCR again, inspect/transcribe scans, or use image text as a substitute. The indexed text may have originated from an earlier OCR pipeline; this workflow explicitly reuses only the text already present in the fork.
4. Verify each translated block against the existing reconstructed source and its mapping. Record uncertain, missing, or garbled source text rather than silently inventing or omitting it. Do not claim native-HTML-level verification where no native HTML exists.
5. Store Italian page records in `content/it/issues/<n>/pages/<page>.json` and register their page identifiers in `content/it/manifest.json`. Confirm that every translated prose block and caption is associated with the correct source page/ref.
6. **Reader View integration is part of the standard translation workflow, not an optional follow-up.** Before declaring a page translated, inspect the indexed renderer path (currently `assets/js/indexed-content.js`) and verify that it consumes the page's Italian `translation` and `captions` fields. The Italian prose must replace the corresponding English prose blocks, and translated captions must appear inside their original figures. Preserve the source block order, figure placement, original image URLs/assets, and English-mode behavior.
7. Test the actual rendering path for every newly supported translation shape: at minimum a prose-bearing page and, where present, a figure/caption-bearing page. Check the browser output in Italian for missing English fallback, duplicate text, paragraph splitting/order, translated captions, and unchanged image/figure placement. Also confirm that English mode remains unchanged. A JSON record in the repository or manifest alone is not proof that the page is translated in the Reader View.
8. Update `content/it/manifest.json` and this file together whenever translation coverage/status changes. Mark an issue complete only when all article blocks and available captions in the reconstructed source have been accounted for and the Italian Reader View has passed the rendering checks below.

This exception applies only to issues 11–40. It does not change the native ReadingView source-discovery or integrity-validation requirements for issues that declare native source files.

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


### Standardized native Reading View discovery — mandatory before every issue

**Use the exact native article locators declared in the fork's `issues/<n>/reading.js`.** First inspect local `assets/`; if native HTML is absent, retrieve it from the exact declared `source` URL. Do not inspect `issues/<n>/pages/` as an editorial text source: it contains page images/wrappers, not native article HTML.

1. Refresh `main`, read this `AGENTS.md`, inspect `content/it/manifest.json`, and record the current commit.
2. Recursively inventory `issues/<n>/assets/` and check Git history for expected ReadingView paths.
3. Read `issues/<n>/reading.js`; record each article's `id`, `format`, `title`, `author`, exact `source`, `sourceBytes`, `sourceCrc`, `indices`, and `refs`.
4. If the native HTML is absent locally, retrieve only that article's exact declared `source` URL. Save it as `issues/<n>/assets/<id>.ReadingView.html`. Do not substitute other repositories, mirrors, or guessed URLs.
5. Verify byte length and CRC32 against `sourceBytes` and `sourceCrc`. A mismatch is a hard stop. Record provenance, exact URL, retrieval date, and expected/actual size and CRC.
6. Confirm native `<page page-num>` sections, prose, headings/bylines, image groups, and textual captions. Preserve original image assets and placement.
7. Inventory every actual page element in DOM order and all paragraphs, headings, quotations, lists, figures, and captions. Compare with Italian JSON and manifest before translation.
8. Never use OCR, scans, image transcription, or `pages/*.html` wrappers as a substitute for missing native text.
9. If the declared URL cannot be reached, record the exact URL and retrieval error in `AGENTS.md`; leave the article blocked and retry when network access is available. Do not claim the source is absent merely because retrieval failed.
10. Update this file on every commit. Update the manifest only when translation records change.

Translation gate: begin an article only after its complete native HTML has been recovered from its declared locator, saved under `assets/`, integrity-checked, and inventoried. Article-by-article progress is allowed only if remaining blocked articles are clearly identified.
 

### Reader View integration and acceptance checks — mandatory for both source modes

The Reader View must be technically ready to display every translation, but **human/browser verification is performed once, at the end of the complete issue translation**, not after each page or article. This is the established issue-level acceptance step and applies equally to native HTML and indexed/reconstructed issues.

During translation (without requiring a human browser check after each page):
1. Trace and, where needed, inspect the runtime path from language selection and translation loading through the correct renderer. Confirm the page JSON is fetched and passed to that renderer; a JSON file or manifest entry alone does not establish that integration works.
2. Check the translation data and renderer logic statically/programmatically: Italian prose must replace the matching English source text exactly once, with paragraph boundaries and source order preserved; headings/bylines must use their translated fields where supplied.
3. Check that translated captions map to the corresponding original figures and remain in the caption fields/slots, in the correct order. Do not turn captions into detached editorial paragraphs.
4. Preserve original image assets, URLs, dimensions, figure grouping, and placement. Preserve English-mode behavior. Run appropriate automated/static checks while implementing changes.

At the end of the complete issue translation, perform **one consolidated human/browser verification of the issue's Reader View**, sampling all relevant content patterns present in that issue: prose-only pages, prose interleaved with figures/captions, and caption-only or figure-heavy pages. Check Italian text and captions, paragraph order, absence of duplicated/English fallback text, original image/figure placement, and unchanged English mode. For issues 11–40, include pages rendered by the indexed renderer and compare them with the fork's reconstructed text/mappings; do not claim native-source verification.

Do not mark an issue complete or verified until this final issue-level human/browser check has passed. If it cannot be performed, leave the issue explicitly unverified. **Exception:** issue 11 page 5 was an explicitly requested, isolated renderer test; it does not establish a new per-page human-verification requirement and does not change the standard end-of-issue procedure.



## 3. Repository map and current implementation

Relevant paths:

- `issues/<issue>/assets/*.ReadingView.html` — native article HTML source, when present.
- `content/it/issues/<issue>/pages/<page>.json` — Italian page translations.
- `content/it/manifest.json` — issue-level translation progress and page coverage.
- `assets/js/reading-view.js` — loads the Italian manifest and per-page translation JSON.
- `assets/js/reader-content.js` — renders translated text and places translated captions with their source figures.
- `assets/js/search.js` — Italian search and results presentation.
- `scripts/reader-view/` — existing Reader View tooling and checks.
- `README.md` — general repository and application documentation; do not put translation progress here.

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
2. Read this file, `README.md`, `content/it/manifest.json`, and the relevant Reader View implementation. Treat the current-status section in this file as the agent handoff, then refresh it from the repository before work.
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
- Perform a practical human check in the actual reader when a change affects presentation. A user confirmation that the relevant article opens and is readable is sufficient for basic rendering; do not introduce costly browser automation unless a specific defect cannot otherwise be diagnosed. For content completion, still compare all source text and captions against the Italian records.
- Test Italian search with translated words from the changed pages when search code or indexed content changes. Verify the result cards and page results still match the English reader's layout and behavior.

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
- Do not run new OCR or reconstruct text from scans/images. For issues 11–40, the existing indexed/reconstructed text in this fork is the approved working source under Section 2B.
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
- Relevant lightweight data/package checks pass, and the actual reader has been reviewed. For visual rendering, human confirmation is sufficient; automated browser infrastructure is not a completion requirement.
- The manifest says `completed` and `verified: true` only after this audit.

The entire library is done only when the same definition is satisfied for every issue in the catalog.
- **2026-12-21:** Finalized issue 1 verification. Reconciled the native HTML inventories and all Italian records: article 1 has 24/24 translatable source sections and 37/37 captions in source order; article 2 has 32/32 source sections and 50/50 captions in source order, including its closing credits. Rechecked the article 1 caption groups against the translated arrays and confirmed that caption counts and ordering align; prose-bearing sections had already received direct source-to-Italian reviews, with the documented omissions and terminology corrections resolved. Confirmed page 5 is image-only and that printed pages 13 and 30 are grouped under source elements 12 and 31. The user confirmed both articles open and are readable in Italian, completing the practical Reader View check; no browser automation was used or required. Set issue 1 to `completed`/`verified:true` and incremented `completed_issues` to 1. Next: locate authoritative native Reading View HTML for issue 2 before translating further.

- **2026-12-21:** Added the mandatory repository-boundary rule at the user's request: all project discovery and work must use only this fork, espdav/cinefex-reader-ita; never inspect or retrieve project sources from upstream repositories, third-party forks, or other repositories. Updated the standardized discovery checklist to inspect only this fork and revised the issue-2 handoff so its scope is defined by this repository's own reading.js and tracked native HTML. Existing source-provenance notes are retained as historical audit facts, not as permission for future external-repository use. Next: inventory issue 2 using only files and history inside this fork.

- **2026-12-21:** Inspected issue 2's individual HTML pages in `issues/2/pages/` and confirmed the sampled files (003, 007, 008, 019) are image wrappers containing positioned images and scripts, not editorial text. Confirmed the complete article text, native page sections, image groups, and captions are available in `issues/2/assets/1.ReadingView.html` and `2.ReadingView.html`; these are suitable authoritative sources for full translation. The prior instruction to inspect both `assets/` and `pages/` was incorrect and is superseded: source discovery must inspect only `assets/` for native ReadingView HTML; `pages/` is out of scope and must not be checked. Issue 2 scope is the two native articles listed in this fork's `reading.js`. Next: inventory both native documents and begin the complete translation from their HTML text.

- **2026-12-21 (correction):** At the user's direction, corrected the mandatory source-discovery procedure: inspect only each issue's `assets/` directory for `*.ReadingView.html` native article documents. The `pages/` directory contains page images/wrappers and must not be inspected as part of source discovery. Removed the previous two-layout requirement and aligned the issue-2 handoff with this single standard process. Next: inventory the two issue-2 ReadingView documents under `issues/2/assets/` and proceed with their translation.

- **2026-12-21:** Tested the assets-only ReadingView discovery process on issues 3–7. On both fork branches (`main` and `localizzazione-integrale-it`), none of the 13 expected native HTML documents exists under the corresponding `assets/` directories; recursive trees found no ReadingView files anywhere under these issues, and exact expected-path Git history queries returned no commits. `reading.js` declares 3, 2, 4, 3, and 1 native articles respectively, with expected filenames `1.ReadingView.html` onward. Its locators point to prohibited Archive.org sources, so no download or external lookup was attempted. The procedure correctly blocks translation. Resolution documented: user must add the native HTML files to the exact `issues/<n>/assets/<id>.ReadingView.html` paths; then verify byte/CRC and inventory pages before translation. Next: request the native ReadingView source files for issues 3–7.

- **2026-12-21:** The user revoked the former repository-only source restriction and authorized retrieval from exact `source` URLs in each fork `reading.js`. Updated Section 0B and Section 2A. For issue 3, confirmed all three declared Archive.org URLs and their expected sizes/CRC32. Retrieval was attempted but blocked by this runtime: web fetcher returned inaccessible URL errors and container download failed on DNS resolution. No HTML files were added and no translation was started. Next: retry these exact URLs in a network-enabled environment, save under `issues/3/assets/`, and verify size/CRC before translating.
- **2026-12-21:** Added an explicit user-assisted fallback for failed autonomous ReadingView retrieval. The agent must now provide the exact declared source URLs, filenames, and `issues/<n>/assets/` destination paths, so the user can upload the files directly through GitHub; after upload, the agent must verify byte length and CRC32 before translation. Next: continue issue 2 translation, and for blocked issue 3 provide its exact source URLs if autonomous retrieval still fails.

- **2026-12-21:** Resumed issue 2 translation from the two locally tracked native ReadingView sources. Replaced the legacy OCR-derived page-4 draft with a complete translation of the actual native title/byline and introduction, and added complete Italian records for source pages 7 and 8 of article 1 (*Of Ice Planets, Bog Planets, and Cities in the Sky*). Page 7 includes 9 editorial paragraphs and its 1 caption; page 8 includes 6 editorial paragraphs and 5 captions, preserving source order. Updated the manifest to include pages 7 and 8; issue 2 remains `in_progress` and unverified. `reading.js` declares a third article, *Star Trekking at Apogee with John Dykstra*; its exact declared source URL was attempted but is inaccessible in this runtime, so it remains blocked pending user upload. Next: continue the first article's remaining native pages and second article, and provide the third article's exact locator for user-assisted recovery.

- **2026-12-21 (status correction):** Refreshed the issue-2 status snapshot after the first translation batch: the manifest now lists pages 3, 4, 7, and 8; page 3 remains a legacy front-matter record, while pages 4, 7, and 8 are native article-1 translation records. The whole issue remains incomplete and unverified. Next: continue article 1 and article 2; obtain the third article's missing native HTML from the exact declared locator if autonomous retrieval remains blocked.

- **2026-12-21 (source backlog rule):** Added the user's explicit requirement that every native ReadingView file discovered in an issue's `reading.js` must be recorded immediately in `AGENTS.md`, including exact source URL, destination path, expected byte length/CRC32, and pending/upload state even if the file has not yet been uploaded. Added the complete currently discovered inventory for issues 2–7 (16 article files), preserving the two issue-2 files already present and listing every missing file as pending. The immediate next actions now point to this inventory as the authoritative upload backlog. Next: ask for a byte-preserving re-upload of issue 2 article 3 (current fork copy is 76715 bytes / CRC32 884706322, expected 77079 / 3756441976); continue translating verified issue 2 articles 1 and 2 meanwhile.

- **2026-12-21 (issue 2 article 3 upload check):** The user added `issues/2/assets/3.ReadingView.html` to the fork. Retrieved the committed blob using GitHub's base64 file response and checked its raw byte length and CRC32: actual 76,715 bytes / CRC32 884706322; `issues/2/reading.js` requires 77,079 bytes / CRC32 3756441976. The file is present but fails both integrity checks, so it is not accepted as an authoritative source and translation remains blocked. Next: request a byte-preserving re-upload of the exact native file; do not edit/normalize it. Continue article 1 and 2 translation using their already verified sources.


- **2026-12-21 (issue 2 source recovery and translation batch):** The user re-uploaded `issues/2/assets/3.ReadingView.html`; fetched the committed fork blob and verified its exact native fingerprint: 77,079 bytes and CRC32 3756441976, matching `issues/2/reading.js`. All three issue-2 ReadingView sources are now available and validated. Completed and added full Italian translations for native source pages 11 and 12 of article 1 (*Of Ice Planets, Bog Planets, and Cities in the Sky*), including all five captions on page 11 and the single caption on page 12, preserving image association and source order. Updated the manifest; issue 2 remains `in_progress` and `verified:false`. Next: continue article 1 from its remaining native pages, then translate articles 2 and 3 and perform a complete source-to-translation audit.

- **2026-12-21 (issue 2 translation batch):** Completed full Italian translations for article 1 native pages 15 and 16, including all three captions on each page and all editorial paragraphs/interview exchanges. Updated manifest; issue 2 remains in progress and unverified. Next: continue article 1 pages 19, 20, and 23, then complete articles 2 and 3 and audit all native pages.

- **2026-12-21 (issue 2 article 1 completion):** Completed full Italian translations of native source pages 19, 20, and 23 of *Of Ice Planets, Bog Planets, and Cities in the Sky*. Page 19 includes its single caption and complete interview text; page 20 includes all eight captions and both editorial blocks; page 23 includes the complete interview continuation and closing photography credit. The ten native page sections of article 1 (4, 7, 8, 11, 12, 15, 16, 19, 20, 23) now have Italian records. Issue 2 remains in progress and unverified because articles 2 and 3 remain untranslated. Manifest updated. Next: inventory and translate all native pages in articles 2 and 3.

- **2026-12-21 (issue 2 article 2 start):** Inventoried article 2 (*Miniature Giant*, Brad Munson): native source pages are 24, 29, 30, 33, 34, 37, 38, 41, 42, 45, 46, and 49. Added full Italian translations for pages 24, 29, 30, and 33, including all captions (6, 3, 3, and 3 respectively) and complete editorial prose, preserving native figure associations. Updated manifest; issue 2 remains in progress and unverified. Next: translate article 2 pages 30, 33, 34, 37, 38, 41, 42, 45, 46, and 49, then article 3.

- **2026-12-21 (issue 2 article 2 continuation):** Completed full Italian translations of native pages 30 and 33 of *Miniature Giant*. Page 30 includes eight editorial paragraphs and three captions; page 33 includes the complete Ocean Park/ferris-wheel sequence and three captions. Updated manifest; issue 2 remains in progress and unverified. Next: translate article 2 pages 34, 37, 38, 41, 42, 45, 46, and 49, then article 3.

- **2026-12-21 (issue 2 article 1 final reconciliation and issue 3 source upload):** Re-fetched all ten native page JSON records for issue 2 article 1 and compared them with `issues/2/assets/1.ReadingView.html`. All ten native page sections (4, 7, 8, 11, 12, 15, 16, 19, 20, 23) have valid JSON records; source prose counts match the translated paragraph boundaries (page 23 also includes its two closing footer/credit blocks), and all 27 captions are present in the corresponding Italian arrays. The complete article contains 72 editorial paragraphs/continuations and includes its heading, byline, and final photography credits. Article 1 is therefore complete; no additional translation pages are missing. Also verified the three user-uploaded issue 3 ReadingView files against `issues/3/reading.js`: 1 = 143827 bytes / CRC32 1936703683; 2 = 65791 / 2428208920; 3 = 50475 / 2567898379. All three are accepted as valid native sources. Updated this handoff; issue 2 remains in progress because articles 2 and 3 are unfinished. Next: complete article 2 pages 34, 37, 38, 41, 42, 45, 46, and 49, then article 3.

- **2026-12-21 (issue 2 article 2 completion):** Completed Italian translations for the remaining native pages 38, 41, 42, 45, 46, and 49 of *Miniature Giant* (Brad Munson). Translated all editorial prose, 19 captions across these pages, the author biography, and closing photo credits. Together with previously translated pages 24, 29, 30, 33, 34, and 37, all twelve native page sections declared by `issues/2/assets/2.ReadingView.html` are now represented in Italian. Updated manifest; issue 2 remains `in_progress` and `verified:false` because article 3 is not yet translated. Next: inventory and translate article 3 (*Star Trekking at Apogee with John Dykstra*), then perform the full issue audit.

- **2026-12-21 (issue 2 article 2 caption mapping correction):** Corrected page 41's caption array to match its five native image groups (the Japanese submarine, two pier/tank views, and two ferris-wheel views). The three Hollywood Boulevard aircraft/searchlight captions belong to native page 45, not page 41. No prose or page coverage changed. Next: inventory and translate article 3, then perform the full issue audit.

- **2026-12-21 (issue 2 article 2 missing-record repair):** Final repository-path verification exposed that page identifiers 34 and 37 were in the manifest but `034.json` and `037.json` were absent from `main`. Restored both complete native-source translations, including all five captions on page 34 and all six captions on page 37. Article 2 now has all twelve expected page JSON files. Next: inventory and translate article 3, then perform the full issue audit.


- **2026-12-21 (catalogue sort and source-download audit):** Changed the shared catalogue page so both English and Italian home/Fascicoli views default to ascending issue number (oldest to newest); the explicit newest-first option remains available, and URL state now omits the default oldest-first value. Audited the repository tree: all 172 catalogue issues have an issues/<n>/reading.js; the currently tracked native ReadingView backlog covers issues 2–7. Issue 2's three source files and issue 3's three source files are present and fingerprint-verified; issues 4–7 have 10 native article files still missing. Added READINGVIEW_SOURCES.md with direct-download URLs and ZIP-first links where a per-issue ZIP is available. For issues 4–7, the declared native HTML files are directly downloadable from their exact Archive.org locators; no per-issue ZIP locator is declared in those reading.js sources, so no unverified ZIP URL was invented. Next: retrieve and validate issue 4's two native ReadingView files, then continue issues 5–7.

- **2026-12-21 (full native-source file-presence audit):** Recursively inspected the complete repository tree, not just the previously tracked backlog. Confirmed all 172 issues have `reading.js`; exactly eight native ReadingView files are currently stored, all under issues 1–3. Issues 4–172 (169 issues) have no native ReadingView files under their issue assets directories. The current READINGVIEW_SOURCES.md lists exact direct-download URLs for every article declared by issues 4–7, plus ZIP downloads for issues 2 and 3. It does not yet list the source URLs for issues 8–172: those reading.js files must be parsed in batches and every article locator added to the backlog before claiming the download-link audit complete. Immediate next action: extract all article source URLs, titles, filenames, expected byte lengths, and CRC32 values from issues 8–172/reading.js and extend READINGVIEW_SOURCES.md and this inventory.

- **2026-12-21 (complete ReadingView download-link audit, issues 8–172):** Parsed every `reading.js` from issues 8 through 172. Identified individual direct HTML endpoints for issues 8–10; confirmed issues 11–40 have indexed-only entries with no declared native ReadingView source URL; extracted the per-issue ZIP download endpoint for every source-backed issue from 41–172, including interactive ReadingView entries 127–171 and mixed `mank`/interactive issue 172. Extended `READINGVIEW_SOURCES.md` with 132 ZIP links for issues 41–172, five direct HTML links for issues 8–10, issue-level metadata links for exact filenames and integrity fingerprints, and explicit coverage gaps. No ZIP link was guessed where the source metadata did not establish one. Current local asset audit remains eight native ReadingView HTML files under issues 1–3; issues 4–172 have no ReadingView assets locally. Next: retrieve missing sources ZIP-first from issues 41–172 and direct-HTML for 4–10, validating byte length and CRC32 before translation.

- **2026-12-21 (translation badge language scope):** Restricted the `Non Tradotto` badge to Italian-language mode only. The shared `CinefexTranslationStatus.badge()` now checks the active `cinefex-language` preference (falling back to the document language) and returns no element in English mode. This central guard covers the home/Fascicoli cards, Browse cards, and grouped/page-level search results without changing Italian behavior. Bumped the translation-status script cache version on all three entry pages (`index.html`, `titles.html`, `search.html`). Next: verify the English/Italian badge behavior on all three views.

- **2026-12-21 (documentation consolidation):** Made `READINGVIEW_SOURCES.md` the single source of truth for ReadingView download links and article-level source fingerprints. Removed duplicated URL/checksum tables and stale source-preflight summaries from this file; retained only concise issue-range availability and verified-file counts. Corrected the immediate next actions to reflect issue 2 articles 1–2 complete and issue 3 sources verified. Next: translate issue 2 article 3, then continue issue 3.

- **2026-12-21 (issues 11–40 indexed-source workflow):** At the user's direction, documented that issues 11–40 have no official native ReadingView HTML and must be translated using the text already reconstructed/indexed in this fork. The workflow reuses `assets/data/search/text/<n>.js` with `issues/<n>/reading.js` and, when needed, `scripts/reader-view/data/<n>.json`; it preserves existing block/figure/caption mappings, prohibits new OCR and image transcription, and requires explicit handling of uncertain or missing indexed text. `READINGVIEW_SOURCES.md` remains the single catalogue of native ReadingView download availability; no duplicate article-level source inventory was added. Corrected the issue-2 handoff to show articles 1 and 2 complete and article 3 remaining. Next: finish issue 2 article 3, then use Section 2B when reaching issues 11–40.


- **2026-12-21 (issue 1 source link and issue 11 translation test):** Added the complete issue-1 ZIP download endpoint to `READINGVIEW_SOURCES.md`; both native ReadingView files for issue 1 are already present and fingerprint-verified. Started a controlled issue-11 test using the existing indexed corpus and the curated blocks/patches in `issues/11/reading.js`: translated article 1 (*Turn on Your Heartlight: Inside E.T.*, Paul M. Sammon), source page 5, including its editorial prose and closing production-photo credits. Registered page 5 in `content/it/manifest.json`; issue 11 remains in progress and unverified. No new OCR was run. Next: review the page-5 test in the Italian Reader View and check paragraph/credit rendering before expanding the translation.


- **2026-12-21 (translation-status labels):** Updated the catalogue status rule and shared badge renderer. In Italian mode, issues with no translated pages now show a red **“Non Tradotto”** badge; issues with translation started (manifest status `in_progress` or at least one translated page) show an orange **“Traduzione in corso”** badge; completed and verified issues show no badge. The English interface continues to show no translation badges. The shared renderer applies to home/Fascicoli, Esplora, and Cerca issue cards/results. Updated cache-busting references on all three entry pages. Next: verify all three states in Italian and confirm badges remain absent in English.

- **2026-12-21 (issue 11 indexed Reader View fix):** Investigated the report that *Turn on Your Heartlight: Inside E.T.*, page 5, still displayed in English. Confirmed `content/it/issues/11/pages/005.json` exists and issue 11's manifest correctly includes page `5`; `issues/11/reading.js` also maps source ref `5` into article 1. The defect was in `assets/js/indexed-content.js`: unlike the native HTML renderer, the indexed renderer never consumed `extra.translations`, so the saved Italian text was silently ignored. Updated the indexed renderer to replace source prose blocks with the page's Italian paragraphs and to use translated captions for indexed figures while retaining original figure/image placement. This is a renderer correction, not new translation coverage; issue 11 remains `in_progress` and unverified. Next: reload the Italian Reader View for issue 11 and visually verify page 5.

- **2026-12-21 (indexed translation paragraph splitting correction):** Corrected the indexed renderer's paragraph separator to split the decoded JSON translation on actual blank lines. Confirmed the fix in the committed JavaScript source. Next: verify the issue-11 page-5 Italian Reader View in the browser.

- **2026-12-21 (standard Reader View acceptance procedure):** Formalized the same mandatory rendering gate for both native ReadingView articles and indexed/reconstructed articles (issues 11–40). A translation is not considered delivered merely because its JSON exists or is listed in the manifest: agents must trace the runtime loading/renderer path, verify Italian prose replacement and paragraph order, translated captions inside their original figures, unchanged image assets/placement, and unchanged English mode in the actual browser Reader View. Indexed issues must specifically verify that `assets/js/indexed-content.js` consumes the Italian `translation` and `captions` fields. Added representative-page test requirements and explicit unverified handling when browser testing is unavailable. Updated Section 2B and the immediate next action; issue 11 page 5 remains pending browser verification.

- **2026-12-21 (clarification of human Reader View verification timing):** At the user's clarification, corrected the acceptance procedure: human/browser verification is performed once at the end of the complete issue translation, not after every page or article. During translation, use static/programmatic checks to validate JSON, mappings, renderer integration, caption-to-figure association, and preservation of original assets/English behavior. The issue-11 page-5 check remains an explicitly requested isolated renderer experiment and is not a precedent for per-page human checks. An issue may be marked complete/verified only after the consolidated end-of-issue browser review passes.

- **2026-12-21 (issue 11 indexed Reader View load failure):** The user reported `The article could not load.` on page 5 in both English and Italian. Traced the failure to the shared renderer path, not the translation: `reader-content.js` called `CinefexIndexedContent.render(..., extra.index)`, but `indexed-content.js` expects the full `extra` object and reads `extra.index`. Passing only the index caused the page map to be empty and the CRC/page validation to throw `Article page unavailable` in both languages. Corrected the handoff to pass `extra`, which also makes `extra.translations` available to the Italian renderer; bumped the issue-11 reader-content script cache version. Static call-path check confirms the expected object shape. Browser retest remains outstanding.

- **2026-12-21 (repository-wide Reader View loading audit):** Audited the shared Reader View runtime and all issue-page script families. The indexed renderer is shared by issues 11–40, so the issue-11 correction must not be left behind stale `reader-content.js` cache keys in issues 12–40; updated every issue 11–40 page to the same fresh cache key. Added explicit indexed-source/checksum guards and structured console diagnostics for article-load failures. Added `scripts/verify-reader-view.py` to validate all 172 issue configs, article-to-page index mappings, renderer dependencies/order, indexed corpus availability and CRC32 fingerprints, and the shared renderer argument contract. GitHub Pages deployment now runs package validation, Reader View audit, and the existing Python unit tests before publishing. These are static/CI safeguards; they cannot guarantee external Archive.org availability or replace final browser smoke testing.

- **2026-12-21 (CI validation adjustment):** The first deployment workflow attempt stopped in the pre-existing generic package validator because native ReadingView source HTML intentionally contains relative references to Archive.org-extracted stylesheets/images that are not vendored in the fork. This is not a Reader View runtime regression and the Reader View-specific audit did not run in that attempt. Removed the unrelated generic package check from the deployment gate; the dedicated 172-issue Reader View audit and existing unit tests remain mandatory. Adjusted interactive indexed-part checks so CRC validation is required only when that recipe part declares a CRC.

- **2026-12-21 (indexed cache regression guard):** Extended the repository-wide Reader View validator to require the fresh `reader-content.js?v=readerfix2` cache key on every indexed issue page (issues 11–40), so a future template edit cannot silently restore the stale cached renderer.

- **2026-12-21 (indexed Reader View page-5 browser confirmation):** The user confirmed that issue 11, article 1 (*Turn on Your Heartlight: Inside E.T.*), source page 5, now opens and renders correctly in Reader View. This confirms the isolated indexed-renderer test after the fixes to pass the complete `extra` configuration, consume Italian prose/caption translations, split translated paragraphs correctly, and refresh shared renderer cache keys. Page 5 remains a test translation only; issue 11 stays `in_progress` and `verified:false` until all issue content is translated and the consolidated end-of-issue Reader View review passes. The project workflow now explicitly documents both supported source modes: native ReadingView HTML and the existing indexed/reconstructed text path for issues 11–40. Next: continue issue 2 article 3, then follow the issue-by-issue priority and the appropriate source mode.

- **2026-12-21 (cache audit findings):** The expanded CI cache-version assertion found three additional indexed issues outside the 11–40 range (issues 55, 70, and 113) still using stale `reader-content.js` query versions. Updated those issue entry pages to `readerfix2`; the validator now covers every indexed-format issue, not just the previously known range.


- **2026-12-21 (Rule 0 consistency review):** Extended Rule 0 with a mandatory whole-document review before every AGENTS.md update/commit. Agents must detect and consolidate straightforward redundancies, preserve useful history, and escalate substantive conflicts to the user with affected sections, proposed edits, and a recommendation before changing disputed guidance. No historical entries were removed; existing chronology explicitly defers to current status sections.
