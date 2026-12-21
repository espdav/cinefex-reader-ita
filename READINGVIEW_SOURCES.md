# Native ReadingView downloads

Direct links below address the file endpoint, not the Archive.org preview page. Opening a direct file URL starts the download in the browser; it does not require using Ctrl+S.

Prefer the complete issue ZIP when available. Extract the native *.ReadingView.html files from the ZIP and place them in the indicated issues/<n>/assets/ directory. After upload, validate exact byte length and CRC32 against that issue's reading.js.

## Issue 2 — ZIP available

[Download the complete Cinefex 1980 No. 002 ZIP](https://archive.org/download/CineFex_1980/CineFex%201980%20No%20002.zip)

Required files: 1.ReadingView.html, 2.ReadingView.html, 3.ReadingView.html → issues/2/assets/. All three are already present and verified.

## Issue 3 — ZIP available

[Download the complete Cinefex 1980 No. 003 ZIP](https://archive.org/download/CineFex_1980/CineFex%201980%20No%20003.zip)

Required files: 1.ReadingView.html, 2.ReadingView.html, 3.ReadingView.html → issues/3/assets/. All three are already present and verified.

## Issue 4 — two direct HTML downloads

No per-issue ZIP locator is declared by issues/4/reading.js; these exact file endpoints download the native HTML directly.

- [1.ReadingView.html — Outland](https://archive.org/download/CineFex_1981/CineFex%201981/4/1.ReadingView.html) → issues/4/assets/1.ReadingView.html (119,260 bytes; CRC32 3921947761)
- [2.ReadingView.html — The Altered States of Altered States](https://archive.org/download/CineFex_1981/CineFex%201981/4/2.ReadingView.html) → issues/4/assets/2.ReadingView.html (159,831 bytes; CRC32 3167825787)

## Issue 5 — four direct HTML downloads

No per-issue ZIP locator is declared by issues/5/reading.js.

- [1.ReadingView.html — Ray Harryhausen - Acting without the Lumps](https://archive.org/download/CineFex_1981/CineFex%201981/5/1.ReadingView.html) → issues/5/assets/1.ReadingView.html (66,011 bytes; CRC32 695816620)
- [2.ReadingView.html — Clash of the (Foot-Tall) Titans](https://archive.org/download/CineFex_1981/CineFex%201981/5/2.ReadingView.html) → issues/5/assets/2.ReadingView.html (96,859 bytes; CRC32 3447427624)
- [3.ReadingView.html — Roy Arbogast](https://archive.org/download/CineFex_1981/CineFex%201981/5/3.ReadingView.html) → issues/5/assets/3.ReadingView.html (46,450 bytes; CRC32 1958891371)
- [4.ReadingView.html — Caveman: The Real Stars](https://archive.org/download/CineFex_1981/CineFex%201981/5/4.ReadingView.html) → issues/5/assets/4.ReadingView.html (87,815 bytes; CRC32 535507919)

## Issue 6 — three direct HTML downloads

No per-issue ZIP locator is declared by issues/6/reading.js.

- [1.ReadingView.html — Computer Imaging – An Apple for the Dreamsmiths](https://archive.org/download/CineFex_1981/CineFex%201981/6/1.ReadingView.html) → issues/6/assets/1.ReadingView.html (122,216 bytes; CRC32 2029834813)
- [2.ReadingView.html — DRAGONSLAYER](https://archive.org/download/CineFex_1981/CineFex%201981/6/2.ReadingView.html) → issues/6/assets/2.ReadingView.html (138,175 bytes; CRC32 3660917412)
- [3.ReadingView.html — The Wrath of God ... and Other Illusions](https://archive.org/download/CineFex_1981/CineFex%201981/6/3.ReadingView.html) → issues/6/assets/3.ReadingView.html (77,875 bytes; CRC32 580425854)

## Issue 7 — one direct HTML download

No per-issue ZIP locator is declared by issues/7/reading.js.

- [1.ReadingView.html — Willis O'Brien – Creator of the Impossible](https://archive.org/download/CineFex_1982/CineFex%201982/7/1.ReadingView.html) → issues/7/assets/1.ReadingView.html (291,528 bytes; CRC32 1684048315)

## Notes

- These links target download endpoints, not HTML preview pages, so they should start downloading directly.
- Issue 2 and issue 3 have ZIP-first links. For issues 4–7, only the exact individual HTML source locators are currently confirmed in repository metadata; this document deliberately does not guess archive ZIP filenames.
- The full repository-tree audit found no native ReadingView assets for issues 8–172. Their individual reading.js source locators are not yet included here; the download-link audit is therefore not complete beyond issue 7.
- The authoritative expected byte size and CRC32 for every file are recorded in the corresponding issues/<n>/reading.js and repeated above for upload verification.
