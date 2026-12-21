# Native ReadingView downloads

Direct links below address the file endpoint, not the Archive.org preview page. Opening a direct file URL starts the download in the browser; it does not require using Ctrl+S.

Prefer the complete issue ZIP when available. Extract the native *.ReadingView.html files from the ZIP and place them in the indicated issues/<n>/assets/ directory. After upload, validate exact byte length and CRC32 against that issue's reading.js.

## Issue 1 — ZIP completo

[Scarica il fascicolo Cinefex 1980 n. 001](https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip)

File ReadingView richiesti: `1.ReadingView.html` e `2.ReadingView.html` → `issues/1/assets/`. Entrambi sono già presenti nel fork e verificati rispetto a dimensione e CRC32 dichiarati in `issues/1/reading.js`.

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
- Complete audit for issues 8–172 is appended below: direct HTML endpoints for issues 8–10, no declared native source for indexed-only issues 11–40, and per-issue ZIP downloads for every source-backed issue from 41–172.
- The authoritative expected byte size and CRC32 for every file are recorded in the corresponding issues/<n>/reading.js and repeated above for upload verification.


## Issues 8–10 — direct HTML download

Per questi tre fascicoli i `reading.js` dichiarano endpoint HTML singoli e non un percorso ZIP. Non ho inventato ZIP alternativi.

| Issue | Articolo | Titolo | Autore | Download diretto | Destinazione | Bytes | CRC32 |
|---:|---:|---|---|---|---|---:|---:|
| 8 | 1 | Tronic Imagery | Peter Sørensen | [Download HTML](https://archive.org/download/CineFex_1982/CineFex%201982/8/1.ReadingView.html) | `issues/8/assets/1.ReadingView.html` | 126071 | 2702311664 |
| 8 | 2 | silent running | Pamela Duncan | [Download HTML](https://archive.org/download/CineFex_1982/CineFex%201982/8/2.ReadingView.html) | `issues/8/assets/2.ReadingView.html` | 117412 | 259567861 |
| 9 | 1 | Blade Runner - 2020 Foresight | Don Shay | [Download HTML](https://archive.org/download/CineFex_1982/CineFex%201982/9/1.ReadingView.html) | `issues/9/assets/1.ReadingView.html` | 292902 | 3118148370 |
| 10 | 1 | Stilling the Restless Animus | Paul Mandell | [Download HTML](https://archive.org/download/CineFex_1982/CineFex%201982/10/1.ReadingView.html) | `issues/10/assets/1.ReadingView.html` | 174115 | 528093807 |
| 10 | 2 | Mach 5 Effects - The Apogee of Firefox | Paul M. Sammon | [Download HTML](https://archive.org/download/CineFex_1982/CineFex%201982/10/2.ReadingView.html) | `issues/10/assets/2.ReadingView.html` | 140636 | 89566031 |

## Issues 11–40 — nessuna fonte ReadingView nativa dichiarata

Tutti gli articoli in `issues/11/reading.js`–`issues/40/reading.js` sono `indexed` e non hanno un campo `source` per HTML ReadingView nativo. Quindi non esiste un URL di download ReadingView dichiarato da riportare per questi fascicoli. Non ho creato link ZIP ipotetici.

## Issues 41–126 — ZIP completi

I link ZIP sono endpoint di download diretti estratti dal prefisso `.zip` delle URL `source` dichiarate nei rispettivi `reading.js`. Il conteggio indica il numero di file ReadingView nativi con una fonte dichiarata; il file `reading.js` collegato contiene titoli, autori, nomi, URL individuali, dimensioni e CRC32 di ogni articolo.

| Issue | Formato | ReadingView scaricabili | ZIP completo | Metadata articoli |
|---:|---|---:|---|---|
| 41 | native | 2 | [ZIP completo](https://archive.org/download/CineFex_1990/CineFex%201990%20No%2041.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/41/reading.js) |
| 42 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1990/CineFex%201990%20No%2042.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/42/reading.js) |
| 43 | native | 2 | [ZIP completo](https://archive.org/download/CineFex_1990/CineFex%201990%20No%2043.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/43/reading.js) |
| 44 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1990/CineFex%201990%20No%2044.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/44/reading.js) |
| 45 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1991/CineFex%201991%20No%20045.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/45/reading.js) |
| 46 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1991/CineFex%201991%20No%20046.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/46/reading.js) |
| 47 | native | 1 | [ZIP completo](https://archive.org/download/CineFex_1991/CineFex%201991%20No%20047.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/47/reading.js) |
| 48 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1991/CineFex%201991%20No%20048.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/48/reading.js) |
| 49 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1992/CineFex%201992%20No%20049.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/49/reading.js) |
| 50 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1992/CineFex%201992%20No%20050.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/50/reading.js) |
| 51 | native | 7 | [ZIP completo](https://archive.org/download/CineFex_1992/CineFex%201992%20No%20051.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/51/reading.js) |
| 52 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1992/CineFex%201992%20No%20052.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/52/reading.js) |
| 53 | native | 8 | [ZIP completo](https://archive.org/download/CineFex_1993/CineFex%201993%20No%20053.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/53/reading.js) |
| 54 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1993/CineFex%201993%20No%20054.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/54/reading.js) |
| 55 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1993/CineFex%201993%20No%20055.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/55/reading.js) |
| 56 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1993/CineFex%201993%20No%20056.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/56/reading.js) |
| 57 | native | 9 | [ZIP completo](https://archive.org/download/CineFex_1994/CineFex%201994%20No%20057.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/57/reading.js) |
| 58 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1994/CineFex%201994%20No%20058.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/58/reading.js) |
| 59 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1994/CineFex%201994%20No%20059.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/59/reading.js) |
| 60 | native | 12 | [ZIP completo](https://archive.org/download/CineFex_1994/CineFex%201994%20No%20060.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/60/reading.js) |
| 61 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1995/CineFex%201995%20No%20061.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/61/reading.js) |
| 62 | native | 8 | [ZIP completo](https://archive.org/download/CineFex_1995/CineFex%201995%20No%20062.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/62/reading.js) |
| 63 | native | 13 | [ZIP completo](https://archive.org/download/CineFex_1995/CineFex%201995%20No%20063.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/63/reading.js) |
| 64 | native | 11 | [ZIP completo](https://archive.org/download/CineFex_1995/CineFex%201995%20No%20064.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/64/reading.js) |
| 65 | native | 5 | [ZIP completo](https://archive.org/download/CineFex_1996/CineFex%201996%20No%20065.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/65/reading.js) |
| 66 | native | 9 | [ZIP completo](https://archive.org/download/CineFex_1996/CineFex%201996%20No%20066.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/66/reading.js) |
| 67 | native | 10 | [ZIP completo](https://archive.org/download/CineFex_1996/CineFex%201996%20No%20067.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/67/reading.js) |
| 68 | native | 8 | [ZIP completo](https://archive.org/download/CineFex_1996/CineFex%201996%20No%20068.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/68/reading.js) |
| 69 | native | 8 | [ZIP completo](https://archive.org/download/CineFex_1997/CineFex%201997%20No%20069.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/69/reading.js) |
| 70 | native | 5 | [ZIP completo](https://archive.org/download/CineFex_1997/CineFex%201997%20No%20070.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/70/reading.js) |
| 71 | native | 6 | [ZIP completo](https://archive.org/download/CineFex_1997/CineFex%201997%20No%20071.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/71/reading.js) |
| 72 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_1997/CineFex%201997%20No%20072.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/72/reading.js) |
| 73 | native | 7 | [ZIP completo](https://archive.org/download/Cinefex_1998/CineFex%201998%20No%20073.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/73/reading.js) |
| 74 | native | 7 | [ZIP completo](https://archive.org/download/Cinefex_1998/CineFex%201998%20No%20074.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/74/reading.js) |
| 75 | native | 6 | [ZIP completo](https://archive.org/download/Cinefex_1998/CineFex%201998%20No%20075.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/75/reading.js) |
| 76 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_1999/CineFex%201999%20No%20076.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/76/reading.js) |
| 77 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_1999/CineFex%201999%20No%20077.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/77/reading.js) |
| 78 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_1999/CineFex%201999%20No%20078.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/78/reading.js) |
| 79 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_1999/CineFex%201999%20No%20079.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/79/reading.js) |
| 80 | native | 6 | [ZIP completo](https://archive.org/download/Cinefex_2000/CineFex%202000%20No%20080.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/80/reading.js) |
| 81 | native | 6 | [ZIP completo](https://archive.org/download/Cinefex_2000/CineFex%202000%20No%20081.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/81/reading.js) |
| 82 | native | 6 | [ZIP completo](https://archive.org/download/Cinefex_2000/CineFex%202000%20No%20082.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/82/reading.js) |
| 83 | native | 5 | [ZIP completo](https://archive.org/download/Cinefex_2000/CineFex%202000%20No%20083.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/83/reading.js) |
| 84 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2001/CineFex%202001%20No%20084.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/84/reading.js) |
| 85 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2001/CineFex%202001%20No%20085.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/85/reading.js) |
| 86 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2001/CineFex%202001%20No%20086.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/86/reading.js) |
| 87 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2001/CineFex%202001%20No%20087.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/87/reading.js) |
| 88 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2002/CineFex%202002%20No%20088.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/88/reading.js) |
| 89 | native | 3 | [ZIP completo](https://archive.org/download/cinefex_2002/CineFex%202002%20No%20089.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/89/reading.js) |
| 90 | native | 2 | [ZIP completo](https://archive.org/download/cinefex_2002/CineFex%202002%20No%20090.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/90/reading.js) |
| 91 | native | 3 | [ZIP completo](https://archive.org/download/cinefex_2002/CineFex%202002%20No%20091.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/91/reading.js) |
| 92 | native | 3 | [ZIP completo](https://archive.org/download/cinefex_2003/CineFex%202003%20No%20092.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/92/reading.js) |
| 93 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2003/CineFex%202003%20No%20093.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/93/reading.js) |
| 94 | native | 3 | [ZIP completo](https://archive.org/download/cinefex_2003/CineFex%202003%20No%20094.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/94/reading.js) |
| 95 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2003/CineFex%202003%20No%20095.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/95/reading.js) |
| 96 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2004/CineFex%202004%20No%20096.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/96/reading.js) |
| 97 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2004/CineFex%202004%20No%20097.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/97/reading.js) |
| 98 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2004/CineFex%202004%20No%20098.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/98/reading.js) |
| 99 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2004/CineFex%202004%20No%20099.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/99/reading.js) |
| 100 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_2005/CineFex%202005%20No%20100.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/100/reading.js) |
| 101 | native | 3 | [ZIP completo](https://archive.org/download/CineFex_2005/CineFex%202005%20No%20101.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/101/reading.js) |
| 102 | native | 5 | [ZIP completo](https://archive.org/download/CineFex_2005/CineFex%202005%20No%20102.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/102/reading.js) |
| 103 | native | 7 | [ZIP completo](https://archive.org/download/CineFex_2005/CineFex%202005%20No%20103.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/103/reading.js) |
| 104 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2006/CineFex%202006%20No%20104.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/104/reading.js) |
| 105 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2006/CineFex%202006%20No%20105.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/105/reading.js) |
| 106 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2006/CineFex%202006%20No%20106.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/106/reading.js) |
| 107 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2006/CineFex%202006%20No%20107.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/107/reading.js) |
| 108 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2007/CineFex%202007%20No%20108.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/108/reading.js) |
| 109 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2007/CineFex%202007%20No%20109.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/109/reading.js) |
| 110 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2007/CineFex%202007%20No%20110.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/110/reading.js) |
| 111 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2007/CineFex%202007%20No%20111.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/111/reading.js) |
| 112 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2008/CineFex%202008%20No%20112.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/112/reading.js) |
| 113 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2008/CineFex%202008%20No%20113.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/113/reading.js) |
| 114 | native | 6 | [ZIP completo](https://archive.org/download/cinefex_2008/CineFex%202008%20No%20114.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/114/reading.js) |
| 115 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2008/CineFex%202008%20No%20115.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/115/reading.js) |
| 116 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2009/CineFex%202009%20No%20116.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/116/reading.js) |
| 117 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2009/CineFex%202009%20No%20117.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/117/reading.js) |
| 118 | native | 5 | [ZIP completo](https://archive.org/download/cinefex_2009/CineFex%202009%20No%20118.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/118/reading.js) |
| 119 | native | 3 | [ZIP completo](https://archive.org/download/cinefex_2009/CineFex%202009%20No%20119.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/119/reading.js) |
| 120 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2010/CineFex%202010%20No%20120-123/CineFex%202010%20No%20120.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/120/reading.js) |
| 121 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2010/CineFex%202010%20No%20120-123/CineFex%202010%20No%20121.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/121/reading.js) |
| 122 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2010/CineFex%202010%20No%20120-123/CineFex%202010%20No%20122.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/122/reading.js) |
| 123 | native | 4 | [ZIP completo](https://archive.org/download/cinefex_2010/CineFex%202010%20No%20120-123/CineFex%202010%20No%20123.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/123/reading.js) |
| 124 | native | 4 | [ZIP completo](https://archive.org/download/Cinefex_2011/CineFex%202011%20No%20124-127/CineFex%202011%20No%20124.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/124/reading.js) |
| 125 | native | 4 | [ZIP completo](https://archive.org/download/Cinefex_2011/CineFex%202011%20No%20124-127/CineFex%202011%20No%20125.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/125/reading.js) |
| 126 | native | 4 | [ZIP completo](https://archive.org/download/Cinefex_2011/CineFex%202011%20No%20124-127/CineFex%202011%20No%20126.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/126/reading.js) |

## Issues 127–172 — ZIP completi

Questi fascicoli usano ReadingView interattivi (`readingViewN.html`); il fascicolo 172 contiene un elemento `mank` e quattro elementi `interactive`. Tutti i link puntano direttamente allo ZIP completo.

| Issue | Formato | ReadingView scaricabili | ZIP completo | Metadata articoli |
|---:|---|---:|---|---|
| 127 | interactive | 4 | [ZIP completo](https://archive.org/download/Cinefex_2011/CineFex%202011%20No%20124-127/CineFex%202011%20No%20127.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/127/reading.js) |
| 128 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2012/CineFex%202012%20No%20128-131/CineFex%202012%20No%20128.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/128/reading.js) |
| 129 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2012/CineFex%202012%20No%20128-131/CineFex%202012%20No%20129.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/129/reading.js) |
| 130 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2012/CineFex%202012%20No%20128-131/CineFex%202012%20No%20130.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/130/reading.js) |
| 131 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2012/CineFex%202012%20No%20128-131/CineFex%202012%20No%20131.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/131/reading.js) |
| 132 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2013/CineFex%20Magazine%202013%2C%20No.%20132-135/CineFex%202013%20No%20132.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/132/reading.js) |
| 133 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2013/CineFex%20Magazine%202013%2C%20No.%20132-135/CineFex%202013%20No%20133.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/133/reading.js) |
| 134 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2013/CineFex%20Magazine%202013%2C%20No.%20132-135/CineFex%202013%20No%20134.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/134/reading.js) |
| 135 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2013/CineFex%20Magazine%202013%2C%20No.%20132-135/CineFex%202013%20No%20135.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/135/reading.js) |
| 136 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2014/CineFex%202014%20No%20136-139/CineFex%202014%20No%20136.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/136/reading.js) |
| 137 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2014/CineFex%202014%20No%20136-139/CineFex%202014%20No%20137.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/137/reading.js) |
| 138 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2014/CineFex%202014%20No%20136-139/CineFex%202014%20No%20138.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/138/reading.js) |
| 139 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2014/CineFex%202014%20No%20136-139/CineFex%202014%20No%20139.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/139/reading.js) |
| 140 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2015/CineFex%202015%20No%20140-144/CineFex%202015%20No%20140.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/140/reading.js) |
| 141 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2015/CineFex%202015%20No%20140-144/CineFex%202015%20No%20141.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/141/reading.js) |
| 142 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2015/CineFex%202015%20No%20140-144/CineFex%202015%20No%20142.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/142/reading.js) |
| 143 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2015/CineFex%202015%20No%20140-144/CineFex%202015%20No%20143.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/143/reading.js) |
| 144 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2015/CineFex%202015%20No%20140-144/CineFex%202015%20No%20144.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/144/reading.js) |
| 145 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2016/CineFex%202016%20No%20145.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/145/reading.js) |
| 146 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2016/CineFex%202016%20No%20146.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/146/reading.js) |
| 147 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2016/CineFex%202016%20No%20147.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/147/reading.js) |
| 148 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2016/CineFex%202016%20No%20148.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/148/reading.js) |
| 149 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2016/CineFex%202016%20No%20149.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/149/reading.js) |
| 150 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2016/CineFex%202016%20No%20150.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/150/reading.js) |
| 151 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2017/CineFex%202017%20No%20151.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/151/reading.js) |
| 152 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2017/CineFex%202017%20No%20152.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/152/reading.js) |
| 153 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2017/CineFex%202017%20No%20153.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/153/reading.js) |
| 154 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2017/CineFex%202017%20No%20154.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/154/reading.js) |
| 155 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2017/CineFex%202017%20No%20155.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/155/reading.js) |
| 156 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2017/CineFex%202017%20No%20156.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/156/reading.js) |
| 157 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2018/CineFex%202018%20No%20157.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/157/reading.js) |
| 158 | interactive | 6 | [ZIP completo](https://archive.org/download/cinefex_2018/CineFex%202018%20No%20158.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/158/reading.js) |
| 159 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2018/CineFex%202018%20No%20159.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/159/reading.js) |
| 160 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2018/CineFex%202018%20No%20160.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/160/reading.js) |
| 161 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2018/CineFex%202018%20No%20161.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/161/reading.js) |
| 162 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2018/CineFex%202018%20No%20162.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/162/reading.js) |
| 163 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2019/CineFex%202019%20No%20163.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/163/reading.js) |
| 164 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2019/CineFex%202019%20No%20164.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/164/reading.js) |
| 165 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2019/CineFex%202019%20No%20165.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/165/reading.js) |
| 166 | interactive | 4 | [ZIP completo](https://archive.org/download/cinefex_2019/CineFex%202019%20No%20166.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/166/reading.js) |
| 167 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2019/CineFex%202019%20No%20167.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/167/reading.js) |
| 168 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2019/CineFex%202019%20No%20168.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/168/reading.js) |
| 169 | interactive | 8 | [ZIP completo](https://archive.org/download/cinefex_2020/CineFex%202020%20No%20169.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/169/reading.js) |
| 170 | interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2020/CineFex%202020%20No%20170.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/170/reading.js) |
| 171 | interactive | 6 | [ZIP completo](https://archive.org/download/cinefex_2020/CineFex%202020%20No%20171.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/171/reading.js) |
| 172 | mank + interactive | 5 | [ZIP completo](https://archive.org/download/cinefex_2021/CineFex%202021%20No%20172.zip) | [reading.js](https://github.com/espdav/cinefex-reader-ita/blob/main/issues/172/reading.js) |

## Esito audit 8–172

- Fascicoli 8–10: 5 HTML nativi, link diretti individuali.
- Fascicoli 11–40: 30 fascicoli indicizzati senza URL `source` per ReadingView nativi.
- Fascicoli 41–126: 86 ZIP completi individuati, con fonti native dichiarate; i fascicoli 55, 70 e 113 hanno anche articoli indicizzati senza HTML nativo.
- Fascicoli 127–172: 46 ZIP completi individuati con fonti ReadingView interattive/miste.
- Ogni riga ZIP collega il `reading.js` corrispondente per verificare esattamente filename, URL e checksum dei singoli file.
- Tutti gli endpoint `/download/` avviano il download del file e non richiedono Ctrl+S.
