# CHANGELOG — Cinefex Reader italiano

Registro storico, in ordine cronologico inverso, delle modifiche effettivamente introdotte. Ogni commit ha una voce distinta con identificativo completo, motivo, file interessati e dettagli. Lo stato aperto resta nella [ROADMAP.md](ROADMAP.md); i dati tecnici di copertura restano nel [manifest](content/it/manifest.json).

**Nota sugli identificativi:** l'hash di un commit dipende dal contenuto del commit stesso e non può essere inserito nel medesimo contenuto senza creare un riferimento circolare. La voce del commit corrente viene quindi completata con il suo hash integrale nel successivo aggiornamento documentale. Le voci storiche precedenti al registro per commit sono conservate in fondo.

## Riepilogo

**Sincronizzazione CI:** ogni esecuzione GitHub Actions viene registrata automaticamente dopo la conclusione, anche se fallisce o viene annullata. I rapporti dettagliati sono in [ci-logs/](ci-logs/) e sono collegati alla voce del relativo commit.

- Il registro dettagliato per commit inizia con la riorganizzazione documentale del 21 dicembre 2026.
- Le voci storiche precedenti sono conservate senza riscriverne il contenuto; gli hash non registrati all'epoca non vengono inventati.
- Ultimo commit documentato prima della riconciliazione: 762d99fe4abd413c66bf35de68791ffc687dd628.
- La completezza dei commit successivi al commit-base 0e6683daa68b91236ea372f0db5515a140de10ac è ora verificata automaticamente in CI.

## Registro per commit

## 2026-12-21 · ci: reconcile all main-branch workflow runs

**Commit:** fae1e20ec679e3a03fbd1d5c73cf8479f23171d4
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- .github/workflows/ci-audit.yml — modified; +1/-2 righe
- AGENTS.md — modified; +1/-1 righe
- ROADMAP.md — modified; +1/-1 righe
- scripts/record-github-actions.py — modified; +10/-6 righe

### GitHub Actions — run 50905886901, tentativo 1
- **Esito:** failure; [run #2](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905886901), ID 50905886901.
- **Rapporto:** [ci-logs/50905886901-attempt-1.md](ci-logs/50905886901-attempt-1.md).
- **Step non superati:** nessuno.

### GitHub Actions — run 50905889541, tentativo 1
- **Esito:** cancelled; [run #232](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905889541), ID 50905889541.
- **Rapporto:** [ci-logs/50905889541-attempt-1.md](ci-logs/50905889541-attempt-1.md).
- **Step non superati:** deploy: Install browser test dependencies (cancelled).
## 2026-12-21 · ci: automate post-run changelog and diagnostics

**Commit:** 2b1c1aa60f30a40bc1f9e1b0d9460c1ac7bffad0
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- .github/workflows/ci-audit.yml — added; +55/-0 righe
- CHANGELOG.md — modified; +20/-0 righe
- ROADMAP.md — modified; +2/-1 righe

### GitHub Actions — run 50905640685, tentativo 1
- **Esito:** cancelled; [run #231](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905640685), ID 50905640685.
- **Rapporto:** [ci-logs/50905640685-attempt-1.md](ci-logs/50905640685-attempt-1.md).
- **Step non superati:** deploy: Test every Reader View article in English and Italian (cancelled).


## 2026-12-21 · fix: validate changelog hashes independently of CI completion

**Commit:** 7c0eea265cdac058c622ca74168f32923de03f6e
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- scripts/verify-changelog.py — modified; +30/-44 righe

### GitHub Actions — run 50905337762, tentativo 1
- **Esito:** cancelled; [run #229](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905337762), ID 50905337762.
- **Rapporto:** [ci-logs/50905337762-attempt-1.md](ci-logs/50905337762-attempt-1.md).
- **Step non superati:** deploy: Test every Reader View article in English and Italian (cancelled).


## 2026-12-21 · Strengthen AGENTS consistency review rule

**Commit:** 95f49e8854c74000b5196b7ce7ebbdfd533511fa
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +7/-0 righe

### GitHub Actions — run 50895302905, tentativo 1
- **Esito:** success; [run #214](https://github.com/espdav/cinefex-reader-ita/actions/runs/50895302905), ID 50895302905.
- **Rapporto:** [ci-logs/50895302905-attempt-1.md](ci-logs/50895302905-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Document native and indexed translation modes; confirm issue 11 page 5

**Commit:** 3b657c93023ef953f23c12f1328428616fefe930
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +28/-2 righe

### GitHub Actions — run 50894805623, tentativo 1
- **Esito:** success; [run #213](https://github.com/espdav/cinefex-reader-ita/actions/runs/50894805623), ID 50894805623.
- **Rapporto:** [ci-logs/50894805623-attempt-1.md](ci-logs/50894805623-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Refresh indexed Reader View cache keys

**Commit:** 772c478b436957fed074e57f099d1903f708ff5b
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- issues/113/index.html — modified; +1/-1 righe
- issues/55/index.html — modified; +1/-1 righe
- issues/70/index.html — modified; +1/-1 righe

### GitHub Actions — run 50893189389, tentativo 1
- **Esito:** success; [run #212](https://github.com/espdav/cinefex-reader-ita/actions/runs/50893189389), ID 50893189389.
- **Rapporto:** [ci-logs/50893189389-attempt-1.md](ci-logs/50893189389-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Guard indexed Reader View cache versions

**Commit:** ccf69cdd6290e1286657ba471524687286a4c813
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- scripts/verify-reader-view.py — modified; +2/-0 righe

### GitHub Actions — run 50893059982, tentativo 1
- **Esito:** failure; [run #211](https://github.com/espdav/cinefex-reader-ita/actions/runs/50893059982), ID 50893059982.
- **Rapporto:** [ci-logs/50893059982-attempt-1.md](ci-logs/50893059982-attempt-1.md).
- **Step non superati:** deploy: Validate repository package and Reader View (failure).


## 2026-12-21 · Run focused Reader View validation before deploy

**Commit:** 5f2ad3def574d7bd419f945a9300a0ee5bd5f9b4
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- .github/workflows/pages.yml — modified; +0/-1 righe
- AGENTS.md — modified; +2/-0 righe
- scripts/verify-reader-view.py — modified; +1/-1 righe

### GitHub Actions — run 50892860332, tentativo 1
- **Esito:** success; [run #210](https://github.com/espdav/cinefex-reader-ita/actions/runs/50892860332), ID 50892860332.
- **Rapporto:** [ci-logs/50892860332-attempt-1.md](ci-logs/50892860332-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Audit and guard Reader View loading across issues

**Commit:** ae1f4d3d426192bfb079266f47604e972c7221bf
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- .github/workflows/pages.yml — modified; +5/-0 righe
- AGENTS.md — modified; +2/-0 righe
- assets/js/indexed-content.js — modified; +2/-0 righe
- assets/js/reading-view.js — modified; +5/-2 righe
- issues/11/index.html — modified; +1/-1 righe
- issues/12/index.html — modified; +1/-1 righe
- issues/13/index.html — modified; +1/-1 righe
- issues/14/index.html — modified; +1/-1 righe
- issues/15/index.html — modified; +1/-1 righe
- issues/16/index.html — modified; +1/-1 righe
- issues/17/index.html — modified; +1/-1 righe
- issues/18/index.html — modified; +1/-1 righe
- issues/19/index.html — modified; +1/-1 righe
- issues/20/index.html — modified; +1/-1 righe
- issues/21/index.html — modified; +1/-1 righe
- issues/22/index.html — modified; +1/-1 righe
- issues/23/index.html — modified; +1/-1 righe
- issues/24/index.html — modified; +1/-1 righe
- issues/25/index.html — modified; +1/-1 righe
- issues/26/index.html — modified; +1/-1 righe
- issues/27/index.html — modified; +1/-1 righe
- issues/28/index.html — modified; +1/-1 righe
- issues/29/index.html — modified; +1/-1 righe
- issues/30/index.html — modified; +1/-1 righe
- issues/31/index.html — modified; +1/-1 righe
- issues/32/index.html — modified; +1/-1 righe
- issues/33/index.html — modified; +1/-1 righe
- issues/34/index.html — modified; +1/-1 righe
- issues/35/index.html — modified; +1/-1 righe
- issues/36/index.html — modified; +1/-1 righe
- issues/37/index.html — modified; +1/-1 righe
- issues/38/index.html — modified; +1/-1 righe
- issues/39/index.html — modified; +1/-1 righe
- issues/40/index.html — modified; +1/-1 righe
- scripts/verify-reader-view.py — added; +238/-0 righe

### GitHub Actions — run 50892689163, tentativo 1
- **Esito:** failure; [run #209](https://github.com/espdav/cinefex-reader-ita/actions/runs/50892689163), ID 50892689163.
- **Rapporto:** [ci-logs/50892689163-attempt-1.md](ci-logs/50892689163-attempt-1.md).
- **Step non superati:** deploy: Validate repository package and Reader View (failure).


## 2026-12-21 · Fix indexed Reader View loading for issue 11

**Commit:** ff94bc8961e1391f5e99c7e9f3f66f8f459e9396
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- assets/js/reader-content.js — modified; +1/-1 righe
- issues/11/index.html — modified; +1/-1 righe

### GitHub Actions — run 50891458209, tentativo 1
- **Esito:** success; [run #208](https://github.com/espdav/cinefex-reader-ita/actions/runs/50891458209), ID 50891458209.
- **Rapporto:** [ci-logs/50891458209-attempt-1.md](ci-logs/50891458209-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Clarify end-of-issue human Reader View review

**Commit:** 17c34ae5d92c5dcadbde50054c1bfc9a32600cb3
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +12/-9 righe

### GitHub Actions — run 50891061101, tentativo 1
- **Esito:** success; [run #207](https://github.com/espdav/cinefex-reader-ita/actions/runs/50891061101), ID 50891061101.
- **Rapporto:** [ci-logs/50891061101-attempt-1.md](ci-logs/50891061101-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Standardize Reader View translation verification

**Commit:** 9088101f8855c8855c307cb195b3fc6df7286190
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +23/-3 righe

### GitHub Actions — run 50890868132, tentativo 1
- **Esito:** success; [run #206](https://github.com/espdav/cinefex-reader-ita/actions/runs/50890868132), ID 50890868132.
- **Rapporto:** [ci-logs/50890868132-attempt-1.md](ci-logs/50890868132-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Correct indexed translation paragraph splitting

**Commit:** 933c78783825185a7b2248d0087a5fc7aa2ca8d7
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- assets/js/indexed-content.js — modified; +1/-1 righe

### GitHub Actions — run 50890593574, tentativo 1
- **Esito:** success; [run #205](https://github.com/espdav/cinefex-reader-ita/actions/runs/50890593574), ID 50890593574.
- **Rapporto:** [ci-logs/50890593574-attempt-1.md](ci-logs/50890593574-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Fix Italian translations in indexed Reader View

**Commit:** 17907fa28e817cc6ed0c821fc4f66447387525c9
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- assets/js/indexed-content.js — modified; +25/-2 righe

### GitHub Actions — run 50890549945, tentativo 1
- **Esito:** cancelled; [run #204](https://github.com/espdav/cinefex-reader-ita/actions/runs/50890549945), ID 50890549945.
- **Rapporto:** [ci-logs/50890549945-attempt-1.md](ci-logs/50890549945-attempt-1.md).
- **Step non superati:** deploy: Upload site (cancelled).


## 2026-12-21 · Show red and orange Italian translation status badges

**Commit:** 7745da31bae2802bcaaee23ea85fea9abd06938f
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-1 righe
- assets/css/library.css — modified; +1/-1 righe
- assets/js/translation-status.js — modified; +9/-4 righe
- index.html — modified; +1/-1 righe
- search.html — modified; +1/-1 righe
- titles.html — modified; +1/-1 righe

### GitHub Actions — run 50890211040, tentativo 1
- **Esito:** success; [run #203](https://github.com/espdav/cinefex-reader-ita/actions/runs/50890211040), ID 50890211040.
- **Rapporto:** [ci-logs/50890211040-attempt-1.md](ci-logs/50890211040-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Add issue 1 source link and test issue 11 translation

**Commit:** 98aca82b66d642336a416ab740fccfa92bb0a5a6
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +5/-2 righe
- READINGVIEW_SOURCES.md — modified; +6/-0 righe
- content/it/issues/11/pages/005.json — added; +11/-0 righe
- content/it/manifest.json — modified; +4/-2 righe

### GitHub Actions — run 50889809671, tentativo 1
- **Esito:** success; [run #202](https://github.com/espdav/cinefex-reader-ita/actions/runs/50889809671), ID 50889809671.
- **Rapporto:** [ci-logs/50889809671-attempt-1.md](ci-logs/50889809671-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Document indexed text workflow for issues 11–40

**Commit:** c16463d1bde884cf0066cdb0f9a58b9a4af2c32a
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +23/-7 righe

### GitHub Actions — run 50889374834, tentativo 1
- **Esito:** success; [run #201](https://github.com/espdav/cinefex-reader-ita/actions/runs/50889374834), ID 50889374834.
- **Rapporto:** [ci-logs/50889374834-attempt-1.md](ci-logs/50889374834-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Consolidate ReadingView source documentation in AGENTS

**Commit:** b4ca82b6c087a2290377be2e87d4b0bc278597d6
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +25/-66 righe

### GitHub Actions — run 50887779646, tentativo 1
- **Esito:** success; [run #200](https://github.com/espdav/cinefex-reader-ita/actions/runs/50887779646), ID 50887779646.
- **Rapporto:** [ci-logs/50887779646-attempt-1.md](ci-logs/50887779646-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Show translation status badges only in Italian mode

**Commit:** 136aca1455b422cea9e0ba60a6167a489cc3a493
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- assets/js/translation-status.js — modified; +3/-1 righe
- index.html — modified; +1/-1 righe
- search.html — modified; +1/-1 righe
- titles.html — modified; +1/-1 righe

### GitHub Actions — run 50887447207, tentativo 1
- **Esito:** success; [run #199](https://github.com/espdav/cinefex-reader-ita/actions/runs/50887447207), ID 50887447207.
- **Rapporto:** [ci-logs/50887447207-attempt-1.md](ci-logs/50887447207-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Complete ReadingView download inventory for issues 8-172

**Commit:** 9d13ec088bd6953db6d26456d43893b11bc3a348
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- READINGVIEW_SOURCES.md — modified; +173/-1 righe

### GitHub Actions — run 50886885364, tentativo 1
- **Esito:** success; [run #198](https://github.com/espdav/cinefex-reader-ita/actions/runs/50886885364), ID 50886885364.
- **Rapporto:** [ci-logs/50886885364-attempt-1.md](ci-logs/50886885364-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Record full ReadingView asset audit across all issues

**Commit:** fcd6120d7ce96c66314fced6208eebc8fff1cf20
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-2 righe
- READINGVIEW_SOURCES.md — modified; +1/-0 righe

### GitHub Actions — run 50885825301, tentativo 1
- **Esito:** success; [run #197](https://github.com/espdav/cinefex-reader-ita/actions/runs/50885825301), ID 50885825301.
- **Rapporto:** [ci-logs/50885825301-attempt-1.md](ci-logs/50885825301-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Default issue catalogue to oldest first and document ReadingView downloads

**Commit:** fecf113aceb8f34b5a1fb377d9562e0038d3eb71
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +5/-2 righe
- READINGVIEW_SOURCES.md — added; +53/-0 righe
- assets/js/library.js — modified; +1/-1 righe
- index.html — modified; +1/-1 righe

### GitHub Actions — run 50885739794, tentativo 1
- **Esito:** cancelled; [run #196](https://github.com/espdav/cinefex-reader-ita/actions/runs/50885739794), ID 50885739794.
- **Rapporto:** [ci-logs/50885739794-attempt-1.md](ci-logs/50885739794-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).


## 2026-12-21 · Restore missing issue 2 article 2 page records

**Commit:** 85baf2af43962848f71fc9fbfd805d06bfe1944b
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/2/pages/034.json — added; +17/-0 righe
- content/it/issues/2/pages/037.json — added; +18/-0 righe
- content/it/manifest.json — modified; +2/-0 righe

### GitHub Actions — run 50884622429, tentativo 1
- **Esito:** success; [run #195](https://github.com/espdav/cinefex-reader-ita/actions/runs/50884622429), ID 50884622429.
- **Rapporto:** [ci-logs/50884622429-attempt-1.md](ci-logs/50884622429-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Correct issue 2 article 2 page 41 caption mapping

**Commit:** 3582a64068e82073203d195a04ae8827c5f94f1d
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- content/it/issues/2/pages/041.json — modified; +5/-3 righe

### GitHub Actions — run 50884451957, tentativo 1
- **Esito:** success; [run #194](https://github.com/espdav/cinefex-reader-ita/actions/runs/50884451957), ID 50884451957.
- **Rapporto:** [ci-logs/50884451957-attempt-1.md](ci-logs/50884451957-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Complete issue 2 article 2 Italian translation

**Commit:** 56c95e3313a7ed7c2f2231866a9031063502b398
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/2/pages/038.json — added; +17/-0 righe
- content/it/issues/2/pages/041.json — added; +15/-0 righe
- content/it/issues/2/pages/042.json — added; +13/-0 righe
- content/it/issues/2/pages/045.json — added; +15/-0 righe
- content/it/issues/2/pages/046.json — added; +17/-0 righe
- content/it/issues/2/pages/049.json — added; +14/-0 righe
- content/it/manifest.json — modified; +7/-1 righe

### GitHub Actions — run 50884395338, tentativo 1
- **Esito:** cancelled; [run #193](https://github.com/espdav/cinefex-reader-ita/actions/runs/50884395338), ID 50884395338.
- **Rapporto:** [ci-logs/50884395338-attempt-1.md](ci-logs/50884395338-attempt-1.md).
- **Step non superati:** deploy: Upload site (cancelled).


## 2026-12-21 · Refresh translation status and verify issue 3 sources

**Commit:** 1296d4e48a333bb33db9d864abf695614233cc9f
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +12/-10 righe

### GitHub Actions — run 50883908638, tentativo 1
- **Esito:** success; [run #192](https://github.com/espdav/cinefex-reader-ita/actions/runs/50883908638), ID 50883908638.
- **Rapporto:** [ci-logs/50883908638-attempt-1.md](ci-logs/50883908638-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Translate issue 2 article 2 pages 30 and 33

**Commit:** 8dc37d2f9e493130bd340a65c4d75982d61d6943
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-2 righe
- content/it/issues/2/pages/030.json — added; +15/-0 righe
- content/it/issues/2/pages/033.json — added; +15/-0 righe
- content/it/manifest.json — modified; +3/-1 righe

### GitHub Actions — run 50883564887, tentativo 1
- **Esito:** success; [run #191](https://github.com/espdav/cinefex-reader-ita/actions/runs/50883564887), ID 50883564887.
- **Rapporto:** [ci-logs/50883564887-attempt-1.md](ci-logs/50883564887-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Translate issue 2 article 2 pages 24 and 29

**Commit:** 384371aa22d7a467b98c6bb2167194124af2d02e
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/2/pages/024.json — added; +18/-0 righe
- content/it/issues/2/pages/029.json — added; +15/-0 righe
- content/it/manifest.json — modified; +3/-1 righe

### GitHub Actions — run 50883411969, tentativo 1
- **Esito:** success; [run #190](https://github.com/espdav/cinefex-reader-ita/actions/runs/50883411969), ID 50883411969.
- **Rapporto:** [ci-logs/50883411969-attempt-1.md](ci-logs/50883411969-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Translate issue 2 article 1 remaining pages

**Commit:** 63cf3f92c3b873dc2d74c5117bc64a52ee1c5c32
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/2/pages/019.json — added; +13/-0 righe
- content/it/issues/2/pages/020.json — added; +20/-0 righe
- content/it/issues/2/pages/023.json — added; +11/-0 righe
- content/it/manifest.json — modified; +4/-1 righe

### GitHub Actions — run 50883260158, tentativo 1
- **Esito:** success; [run #189](https://github.com/espdav/cinefex-reader-ita/actions/runs/50883260158), ID 50883260158.
- **Rapporto:** [ci-logs/50883260158-attempt-1.md](ci-logs/50883260158-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Add files via upload

**Commit:** c1bfdb2fbd5fb9e005a834978704637428f6ca09
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/3/assets/1.ReadingView.html — added; +455/-0 righe
- issues/3/assets/2.ReadingView.html — added; +203/-0 righe
- issues/3/assets/3.ReadingView.html — modified; +189/-1 righe

### GitHub Actions — run 50882949053, tentativo 1
- **Esito:** success; [run #188](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882949053), ID 50882949053.
- **Rapporto:** [ci-logs/50882949053-attempt-1.md](ci-logs/50882949053-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Translate issue 2 article 1 pages 15-16

**Commit:** 0d65e7307038064d7d02fc28c4931a33ed6a611c
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/2/pages/015.json — added; +15/-0 righe
- content/it/issues/2/pages/016.json — added; +15/-0 righe
- content/it/manifest.json — modified; +3/-1 righe

### GitHub Actions — run 50882898004, tentativo 1
- **Esito:** cancelled; [run #187](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882898004), ID 50882898004.
- **Rapporto:** [ci-logs/50882898004-attempt-1.md](ci-logs/50882898004-attempt-1.md).
- **Step non superati:** deploy: Upload site (cancelled).


## 2026-12-21 · Create 3.ReadingView.html

**Commit:** cf0c835bddb44762cef0990b4c92abe8b5477faf
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/3/assets/3.ReadingView.html — added; +1/-0 righe

### GitHub Actions — run 50882877665, tentativo 1
- **Esito:** cancelled; [run #186](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882877665), ID 50882877665.
- **Rapporto:** [ci-logs/50882877665-attempt-1.md](ci-logs/50882877665-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Delete issues/3/assets/3.ReadingView.html

**Commit:** af545e8bf3f6302c7080d626290bb94b1c3c39b8
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/3/assets/3.ReadingView.html — removed; +0/-1 righe

### GitHub Actions — run 50882808823, tentativo 1
- **Esito:** cancelled; [run #185](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882808823), ID 50882808823.
- **Rapporto:** [ci-logs/50882808823-attempt-1.md](ci-logs/50882808823-attempt-1.md).
- **Step non superati:** deploy: Upload site (cancelled).


## 2026-12-21 · Create 3.ReadingView.html

**Commit:** 764b82cbf777830f2f73aa97d4827f608c7f69ad
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/3/assets/3.ReadingView.html — added; +1/-0 righe

### GitHub Actions — run 50882774654, tentativo 1
- **Esito:** cancelled; [run #184](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882774654), ID 50882774654.
- **Rapporto:** [ci-logs/50882774654-attempt-1.md](ci-logs/50882774654-attempt-1.md).
- **Step non superati:** deploy: Checkout (cancelled).


## 2026-12-21 · Translate issue 2 article 1 pages 11-12

**Commit:** fce2d03e3becc8c11cefe906c0a70f780be46f23
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +8/-4 righe
- content/it/issues/2/pages/011.json — added; +17/-0 righe
- content/it/issues/2/pages/012.json — added; +13/-0 righe
- content/it/manifest.json — modified; +3/-1 righe

### GitHub Actions — run 50882749749, tentativo 1
- **Esito:** cancelled; [run #183](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882749749), ID 50882749749.
- **Rapporto:** [ci-logs/50882749749-attempt-1.md](ci-logs/50882749749-attempt-1.md).
- **Step non superati:** deploy: Set up job (cancelled).


## 2026-12-21 · Add files via upload

**Commit:** bc2b2efbd94000a84b4f454b43e65cbc913c175d
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/2/assets/3.ReadingView.html — added; +366/-0 righe

### GitHub Actions — run 50882402828, tentativo 1
- **Esito:** success; [run #182](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882402828), ID 50882402828.
- **Rapporto:** [ci-logs/50882402828-attempt-1.md](ci-logs/50882402828-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Delete issues/2/assets/3.ReadingView.html

**Commit:** a44435200ef35682d577de7fa9135476accb1b3d
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/2/assets/3.ReadingView.html — removed; +0/-366 righe

### GitHub Actions — run 50882326547, tentativo 1
- **Esito:** cancelled; [run #181](https://github.com/espdav/cinefex-reader-ita/actions/runs/50882326547), ID 50882326547.
- **Rapporto:** [ci-logs/50882326547-attempt-1.md](ci-logs/50882326547-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).


## 2026-12-21 · Record issue 2 article 3 source integrity mismatch

**Commit:** c53fb2d9271bf28d3a31f75a4f440905a9092ee5
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-2 righe

### GitHub Actions — run 50881974323, tentativo 1
- **Esito:** success; [run #180](https://github.com/espdav/cinefex-reader-ita/actions/runs/50881974323), ID 50881974323.
- **Rapporto:** [ci-logs/50881974323-attempt-1.md](ci-logs/50881974323-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Added 3.ReadingView.html to issues/2/assets

**Commit:** 299965b0cda0359fcd6ae76ba2c7f689b64e44f5
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- issues/2/assets/3.ReadingView.html — added; +366/-0 righe

### GitHub Actions — run 50881830518, tentativo 1
- **Esito:** cancelled; [run #179](https://github.com/espdav/cinefex-reader-ita/actions/runs/50881830518), ID 50881830518.
- **Rapporto:** [ci-logs/50881830518-attempt-1.md](ci-logs/50881830518-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).


## 2026-12-21 · Document all discovered ReadingView source files

**Commit:** 67e2969ce50c463a97adef4b6d15c8b6359cbf50
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +61/-1 righe

### GitHub Actions — run 50881363781, tentativo 1
- **Esito:** success; [run #178](https://github.com/espdav/cinefex-reader-ita/actions/runs/50881363781), ID 50881363781.
- **Rapporto:** [ci-logs/50881363781-attempt-1.md](ci-logs/50881363781-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Refresh issue 2 translation status snapshot

**Commit:** e1e1da7c219c13704310721f80d5550637b4fdb6
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe

### GitHub Actions — run 50880977385, tentativo 1
- **Esito:** success; [run #177](https://github.com/espdav/cinefex-reader-ita/actions/runs/50880977385), ID 50880977385.
- **Rapporto:** [ci-logs/50880977385-attempt-1.md](ci-logs/50880977385-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Translate issue 2 article 1 pages 4 and 7–8

**Commit:** a0c0a515e8f1ad6dfd5c780342fbe1c668f2a795
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-2 righe
- content/it/issues/2/pages/004.json — modified; +7/-8 righe
- content/it/issues/2/pages/007.json — added; +13/-0 righe
- content/it/issues/2/pages/008.json — added; +17/-0 righe
- content/it/manifest.json — modified; +3/-1 righe

### GitHub Actions — run 50880931901, tentativo 1
- **Esito:** cancelled; [run #176](https://github.com/espdav/cinefex-reader-ita/actions/runs/50880931901), ID 50880931901.
- **Rapporto:** [ci-logs/50880931901-attempt-1.md](ci-logs/50880931901-attempt-1.md).
- **Step non superati:** deploy: Checkout (cancelled).


## 2026-12-21 · Document user-assisted ReadingView source recovery

**Commit:** eaa2df79ac9300850547373af6a963924b59924b
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +7/-2 righe

### GitHub Actions — run 50880571095, tentativo 1
- **Esito:** success; [run #175](https://github.com/espdav/cinefex-reader-ita/actions/runs/50880571095), ID 50880571095.
- **Rapporto:** [ci-logs/50880571095-attempt-1.md](ci-logs/50880571095-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Allow declared external ReadingView source retrieval

**Commit:** 0b840082dabac64a27b87023ff9d1edea5d2dba4
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +37/-33 righe

### GitHub Actions — run 50879673729, tentativo 1
- **Esito:** success; [run #174](https://github.com/espdav/cinefex-reader-ita/actions/runs/50879673729), ID 50879673729.
- **Rapporto:** [ci-logs/50879673729-attempt-1.md](ci-logs/50879673729-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Document ReadingView source blockers for issues 3–7

**Commit:** 6f0c0734961d3cd720c7a436a706e4cea44173a8
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +21/-2 righe

### GitHub Actions — run 50878207086, tentativo 1
- **Esito:** success; [run #173](https://github.com/espdav/cinefex-reader-ita/actions/runs/50878207086), ID 50878207086.
- **Rapporto:** [ci-logs/50878207086-attempt-1.md](ci-logs/50878207086-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Correct ReadingView source discovery procedure

**Commit:** 63f5781ba5d4ba4cadbbc730da99ab5ceaf03367
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +19/-19 righe

### GitHub Actions — run 50877891611, tentativo 1
- **Esito:** success; [run #172](https://github.com/espdav/cinefex-reader-ita/actions/runs/50877891611), ID 50877891611.
- **Rapporto:** [ci-logs/50877891611-attempt-1.md](ci-logs/50877891611-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Document both issue source HTML layouts

**Commit:** 1eee804a855946a78927d432a27db049b2f78f55
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +14/-3 righe

### GitHub Actions — run 50877407298, tentativo 1
- **Esito:** success; [run #171](https://github.com/espdav/cinefex-reader-ita/actions/runs/50877407298), ID 50877407298.
- **Rapporto:** [ci-logs/50877407298-attempt-1.md](ci-logs/50877407298-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Restrict project work to this repository

**Commit:** 12669bf20f043d87d1ec836c38d5d3bd48c33e6d
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +12/-4 righe

### GitHub Actions — run 50876518712, tentativo 1
- **Esito:** success; [run #170](https://github.com/espdav/cinefex-reader-ita/actions/runs/50876518712), ID 50876518712.
- **Rapporto:** [ci-logs/50876518712-attempt-1.md](ci-logs/50876518712-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Add verified native Reading View sources for issue 2

**Commit:** 6aeab465df964f568b650b0e8375f811b74b6fa9
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +11/-8 righe
- issues/2/assets/1.ReadingView.html — added; +306/-0 righe
- issues/2/assets/2.ReadingView.html — added; +449/-0 righe

### GitHub Actions — run 50876194076, tentativo 1
- **Esito:** success; [run #169](https://github.com/espdav/cinefex-reader-ita/actions/runs/50876194076), ID 50876194076.
- **Rapporto:** [ci-logs/50876194076-attempt-1.md](ci-logs/50876194076-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Document standardized Reading View source discovery

**Commit:** fcf18014a7010774383787ea7ead0e203023bf3e
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +28/-5 righe

### GitHub Actions — run 50875783932, tentativo 1
- **Esito:** success; [run #168](https://github.com/espdav/cinefex-reader-ita/actions/runs/50875783932), ID 50875783932.
- **Rapporto:** [ci-logs/50875783932-attempt-1.md](ci-logs/50875783932-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Refresh asset versions for translation badges

**Commit:** 50134ded059a124a166f2a929416e7066c9cf0de
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +1/-1 righe
- index.html — modified; +1/-1 righe
- search.html — modified; +1/-1 righe
- titles.html — modified; +1/-1 righe

### GitHub Actions — run 50874688227, tentativo 1
- **Esito:** success; [run #167](https://github.com/espdav/cinefex-reader-ita/actions/runs/50874688227), ID 50874688227.
- **Rapporto:** [ci-logs/50874688227-attempt-1.md](ci-logs/50874688227-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Show Italian translation status across issue listings

**Commit:** 6b15c42297172fe421972a702ed2205d2c0fd23b
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +5/-3 righe
- assets/css/library.css — modified; +2/-0 righe
- assets/js/library.js — modified; +2/-2 righe
- assets/js/search.js — modified; +3/-2 righe
- assets/js/titles.js — modified; +2/-1 righe
- assets/js/translation-status.js — added; +27/-0 righe
- index.html — modified; +1/-1 righe
- search.html — modified; +1/-1 righe
- titles.html — modified; +1/-1 righe

### GitHub Actions — run 50874577632, tentativo 1
- **Esito:** success; [run #166](https://github.com/espdav/cinefex-reader-ita/actions/runs/50874577632), ID 50874577632.
- **Rapporto:** [ci-logs/50874577632-attempt-1.md](ci-logs/50874577632-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Complete and verify Italian translation of issue 1

**Commit:** 99b394b9d056f3b39e63b44694e3b452e727ceab
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +8/-8 righe
- content/it/manifest.json — modified; +3/-3 righe

### GitHub Actions — run 50873588704, tentativo 1
- **Esito:** success; [run #165](https://github.com/espdav/cinefex-reader-ita/actions/runs/50873588704), ID 50873588704.
- **Rapporto:** [ci-logs/50873588704-attempt-1.md](ci-logs/50873588704-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Reconcile AGENTS verification history and remaining work

**Commit:** b0656622f212137b536cfd6a1d2c7cf880b7b51b
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +5/-5 righe

### GitHub Actions — run 50873148123, tentativo 1
- **Esito:** success; [run #164](https://github.com/espdav/cinefex-reader-ita/actions/runs/50873148123), ID 50873148123.
- **Rapporto:** [ci-logs/50873148123-attempt-1.md](ci-logs/50873148123-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Use human Reader View verification; remove browser CI overhead

**Commit:** bb992683ee87082559c2c5cc1d1036b78312ab70
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- .github/workflows/reader-view-regression.yml — removed; +0/-31 righe
- AGENTS.md — modified; +5/-5 righe
- scripts/reader-view/browser_smoke.py — removed; +0/-65 righe

### GitHub Actions — run 50872908730, tentativo 1
- **Esito:** success; [run #163](https://github.com/espdav/cinefex-reader-ita/actions/runs/50872908730), ID 50872908730.
- **Rapporto:** [ci-logs/50872908730-attempt-1.md](ci-logs/50872908730-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Add headless Chromium regression for issue 1 Reader View

**Commit:** 94fc7ef3841a6bd1f038408e9e587489e0d36419
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- .github/workflows/reader-view-regression.yml — added; +31/-0 righe
- AGENTS.md — modified; +3/-2 righe
- scripts/reader-view/browser_smoke.py — added; +65/-0 righe

### GitHub Actions — run 50872423217, tentativo 1
- **Esito:** success; [run #162](https://github.com/espdav/cinefex-reader-ita/actions/runs/50872423217), ID 50872423217.
- **Rapporto:** [ci-logs/50872423217-attempt-1.md](ci-logs/50872423217-attempt-1.md).
- **Step non superati:** nessuno.

### GitHub Actions — run 50872423282, tentativo 1
- **Esito:** failure; [run #1](https://github.com/espdav/cinefex-reader-ita/actions/runs/50872423282), ID 50872423282.
- **Rapporto:** [ci-logs/50872423282-attempt-1.md](ci-logs/50872423282-attempt-1.md).
- **Step non superati:** reader-view: Validate repository package (failure).
## 2026-12-21 · Preserve source order in translated article figures

**Commit:** 423ddafd5ac1302883649b35c65917e6cb677889
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +7/-6 righe
- assets/js/reader-content.js — modified; +26/-4 righe

### GitHub Actions — run 50871640918, tentativo 1
- **Esito:** success; [run #161](https://github.com/espdav/cinefex-reader-ita/actions/runs/50871640918), ID 50871640918.
- **Rapporto:** [ci-logs/50871640918-attempt-1.md](ci-logs/50871640918-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Restore opening effects description on article page 31

**Commit:** a78514a971628be9d5c69fa6ef5ffb069ca7d4ce
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- content/it/issues/1/pages/031.json — modified; +1/-1 righe

### GitHub Actions — run 50870980727, tentativo 1
- **Esito:** success; [run #160](https://github.com/espdav/cinefex-reader-ita/actions/runs/50870980727), ID 50870980727.
- **Rapporto:** [ci-logs/50870980727-attempt-1.md](ci-logs/50870980727-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Clarify overlapping V'ger model sections on page 19

**Commit:** 981a5a1b67892302009e77f09e5fc924682774a5
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- content/it/issues/1/pages/019.json — modified; +1/-1 righe

### GitHub Actions — run 50869773686, tentativo 1
- **Esito:** success; [run #159](https://github.com/espdav/cinefex-reader-ita/actions/runs/50869773686), ID 50869773686.
- **Rapporto:** [ci-logs/50869773686-attempt-1.md](ci-logs/50869773686-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Resolve article header translation from native title page

**Commit:** c20d8543324eed238311a494cc41446a7b3eeecc
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- assets/js/reader-content.js — modified; +2/-1 righe

### GitHub Actions — run 50869330241, tentativo 1
- **Esito:** success; [run #158](https://github.com/espdav/cinefex-reader-ita/actions/runs/50869330241), ID 50869330241.
- **Rapporto:** [ci-logs/50869330241-attempt-1.md](ci-logs/50869330241-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Localize first article Reader View title and byline

**Commit:** c6a96e703a531f425ca6d4d7b291210886b810bb
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-2 righe
- content/it/issues/1/pages/004.json — modified; +3/-2 righe

### GitHub Actions — run 50869215508, tentativo 1
- **Esito:** success; [run #157](https://github.com/espdav/cinefex-reader-ita/actions/runs/50869215508), ID 50869215508.
- **Rapporto:** [ci-logs/50869215508-attempt-1.md](ci-logs/50869215508-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Remove orphaned duplicate caption page records

**Commit:** 921298145a22efca4825eb0d5469e9ff88b40d1a
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/017.json — removed; +0/-13 righe
- content/it/issues/1/pages/021.json — removed; +0/-13 righe
- content/it/issues/1/pages/025.json — removed; +0/-14 righe
- content/it/manifest.json — modified; +0/-3 righe

### GitHub Actions — run 50869017164, tentativo 1
- **Esito:** success; [run #156](https://github.com/espdav/cinefex-reader-ita/actions/runs/50869017164), ID 50869017164.
- **Rapporto:** [ci-logs/50869017164-attempt-1.md](ci-logs/50869017164-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Normalize first article pages 11 and 33 translation status

**Commit:** a31d0b0862fb46337dee78db66516e93500a8add
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/011.json — modified; +2/-2 righe
- content/it/issues/1/pages/033.json — modified; +3/-3 righe

### GitHub Actions — run 50868872547, tentativo 1
- **Esito:** success; [run #155](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868872547), ID 50868872547.
- **Rapporto:** [ci-logs/50868872547-attempt-1.md](ci-logs/50868872547-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Mark first article pages 9 and 10 as caption translations

**Commit:** b596801735fe39df9b91a1879e1283d5d4e97624
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/009.json — modified; +2/-2 righe
- content/it/issues/1/pages/010.json — modified; +2/-2 righe

### GitHub Actions — run 50868812024, tentativo 1
- **Esito:** cancelled; [run #154](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868812024), ID 50868812024.
- **Rapporto:** [ci-logs/50868812024-attempt-1.md](ci-logs/50868812024-attempt-1.md).
- **Step non superati:** deploy: Checkout (cancelled).


## 2026-12-21 · Normalize verified prose coverage for pages 27 and 28

**Commit:** 44ae53aa86f513b814abc0bedd7df0014428eb49
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/027.json — modified; +2/-2 righe
- content/it/issues/1/pages/028.json — modified; +2/-2 righe

### GitHub Actions — run 50868748027, tentativo 1
- **Esito:** cancelled; [run #153](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868748027), ID 50868748027.
- **Rapporto:** [ci-logs/50868748027-attempt-1.md](ci-logs/50868748027-attempt-1.md).
- **Step non superati:** deploy: Upload site (cancelled).


## 2026-12-21 · Normalize verified prose coverage for pages 23 and 24

**Commit:** 4563d26410ab48bb707c53ba9246b82754dbf471
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/023.json — modified; +2/-2 righe
- content/it/issues/1/pages/024.json — modified; +2/-2 righe

### GitHub Actions — run 50868694645, tentativo 1
- **Esito:** cancelled; [run #152](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868694645), ID 50868694645.
- **Rapporto:** [ci-logs/50868694645-attempt-1.md](ci-logs/50868694645-attempt-1.md).
- **Step non superati:** deploy: Checkout (cancelled).


## 2026-12-21 · Refine first article page 19 technical terminology

**Commit:** d772efc8458062cafdbd57b4cf47b566d9ab4f12
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/019.json — modified; +3/-3 righe

### GitHub Actions — run 50868621920, tentativo 1
- **Esito:** cancelled; [run #151](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868621920), ID 50868621920.
- **Rapporto:** [ci-logs/50868621920-attempt-1.md](ci-logs/50868621920-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).


## 2026-12-21 · Refine first article page 20 caption translation

**Commit:** 35c74147cfd0c98d43d768f94185bbfe87ce3302
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/020.json — modified; +3/-3 righe

### GitHub Actions — run 50868563628, tentativo 1
- **Esito:** cancelled; [run #150](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868563628), ID 50868563628.
- **Rapporto:** [ci-logs/50868563628-attempt-1.md](ci-logs/50868563628-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Translate missing editorial prose on first article page 31

**Commit:** ac50b9e55a6a1a259ce516aed473ac399beb053b
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +4/-2 righe
- content/it/issues/1/pages/031.json — modified; +2/-2 righe

### GitHub Actions — run 50868476520, tentativo 1
- **Esito:** cancelled; [run #149](https://github.com/espdav/cinefex-reader-ita/actions/runs/50868476520), ID 50868476520.
- **Rapporto:** [ci-logs/50868476520-attempt-1.md](ci-logs/50868476520-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).


## 2026-12-21 · Record caption-only pages in first article audit

**Commit:** fc225439f2f8911f97c52d94f438fee968b782ce
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/022.json — modified; +2/-2 righe
- content/it/issues/1/pages/026.json — modified; +2/-2 righe

### GitHub Actions — run 50867944536, tentativo 1
- **Esito:** success; [run #148](https://github.com/espdav/cinefex-reader-ita/actions/runs/50867944536), ID 50867944536.
- **Rapporto:** [ci-logs/50867944536-attempt-1.md](ci-logs/50867944536-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Restore missing opening question on article page 32

**Commit:** 72133af3309e4dfa4bf6a65d3af603247fd62137
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/032.json — modified; +3/-3 righe

### GitHub Actions — run 50867808840, tentativo 1
- **Esito:** success; [run #147](https://github.com/espdav/cinefex-reader-ita/actions/runs/50867808840), ID 50867808840.
- **Rapporto:** [ci-logs/50867808840-attempt-1.md](ci-logs/50867808840-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Audit article pages 15 through 18

**Commit:** f4e2be02985d18f0ab4ef2d620ceb43dd4b2c6ba
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/015.json — modified; +2/-2 righe
- content/it/issues/1/pages/016.json — modified; +2/-2 righe
- content/it/issues/1/pages/018.json — modified; +2/-2 righe

### GitHub Actions — run 50867688603, tentativo 1
- **Esito:** success; [run #146](https://github.com/espdav/cinefex-reader-ita/actions/runs/50867688603), ID 50867688603.
- **Rapporto:** [ci-logs/50867688603-attempt-1.md](ci-logs/50867688603-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Audit opening pages of Douglas Trumbull article

**Commit:** 5c2b39ecab9b7563eb151053994e3e6ab7762184
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +3/-1 righe
- content/it/issues/1/pages/004.json — modified; +3/-3 righe
- content/it/issues/1/pages/006.json — modified; +2/-2 righe
- content/it/issues/1/pages/007.json — modified; +2/-2 righe
- content/it/issues/1/pages/008.json — modified; +2/-2 righe

### GitHub Actions — run 50867588656, tentativo 1
- **Esito:** cancelled; [run #145](https://github.com/espdav/cinefex-reader-ita/actions/runs/50867588656), ID 50867588656.
- **Rapporto:** [ci-logs/50867588656-attempt-1.md](ci-logs/50867588656-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Audit first article page boundaries and caption-only records

**Commit:** 395c15941c0d8644c00bcbf4193fb95d470899ac
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +6/-3 righe
- content/it/issues/1/pages/012.json — modified; +2/-2 righe
- content/it/issues/1/pages/014.json — modified; +2/-2 righe
- content/it/issues/1/pages/029.json — modified; +2/-2 righe
- content/it/issues/1/pages/031.json — modified; +2/-2 righe

### GitHub Actions — run 50867414182, tentativo 1
- **Esito:** success; [run #144](https://github.com/espdav/cinefex-reader-ita/actions/runs/50867414182), ID 50867414182.
- **Rapporto:** [ci-logs/50867414182-attempt-1.md](ci-logs/50867414182-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Record complete article 2 verification counts

**Commit:** 0b8d9a5de6f4e5b213c985bf06ed4bc5e7619599
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +1/-1 righe

### GitHub Actions — run 50866908638, tentativo 1
- **Esito:** success; [run #143](https://github.com/espdav/cinefex-reader-ita/actions/runs/50866908638), ID 50866908638.
- **Rapporto:** [ci-logs/50866908638-attempt-1.md](ci-logs/50866908638-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Localize article 2 title and byline in Reader View

**Commit:** 04991255a0fe8470d28073384f7cefbae303b771
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +6/-5 righe
- assets/js/reader-content.js — modified; +3/-2 righe
- content/it/issues/1/pages/034.json — modified; +4/-3 righe

### GitHub Actions — run 50866695971, tentativo 1
- **Esito:** success; [run #142](https://github.com/espdav/cinefex-reader-ita/actions/runs/50866695971), ID 50866695971.
- **Rapporto:** [ci-logs/50866695971-attempt-1.md](ci-logs/50866695971-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Refine page 60 caption and record article coverage audit

**Commit:** 9b282366be097704d5d2a03ad107d9bb69e709b2
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- content/it/issues/1/pages/060.json — modified; +1/-1 righe

### GitHub Actions — run 50866320238, tentativo 1
- **Esito:** success; [run #141](https://github.com/espdav/cinefex-reader-ita/actions/runs/50866320238), ID 50866320238.
- **Rapporto:** [ci-logs/50866320238-attempt-1.md](ci-logs/50866320238-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Correct page 42 caption and record source audit

**Commit:** 999cb9a936cacfecd1a3186cb2faf7a15ab2d519
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- content/it/issues/1/pages/042.json — modified; +2/-2 righe

### GitHub Actions — run 50866058188, tentativo 1
- **Esito:** success; [run #140](https://github.com/espdav/cinefex-reader-ita/actions/runs/50866058188), ID 50866058188.
- **Rapporto:** [ci-logs/50866058188-attempt-1.md](ci-logs/50866058188-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Correct page 56 Italian grammar and record audit

**Commit:** 1d906d50de79c3f1c3a22e5f7ccc2ec3d6d824e1
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +2/-0 righe
- content/it/issues/1/pages/056.json — modified; +2/-2 righe

### GitHub Actions — run 50865907769, tentativo 1
- **Esito:** success; [run #139](https://github.com/espdav/cinefex-reader-ita/actions/runs/50865907769), ID 50865907769.
- **Rapporto:** [ci-logs/50865907769-attempt-1.md](ci-logs/50865907769-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · Complete Italian prose for article pages 51–52

**Commit:** f8a8e6b3f8c6009252f82fb4c7ffd674b4b53673
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- AGENTS.md — modified; +8/-5 righe
- content/it/issues/1/pages/051.json — modified; +2/-2 righe
- content/it/issues/1/pages/052.json — modified; +3/-3 righe

### GitHub Actions — run 50864239118, tentativo 1
- **Esito:** success; [run #138](https://github.com/espdav/cinefex-reader-ita/actions/runs/50864239118), ID 50864239118.
- **Rapporto:** [ci-logs/50864239118-attempt-1.md](ci-logs/50864239118-attempt-1.md).
- **Step non superati:** nessuno.


## 2026-12-21 · ci: add GitHub Actions run recorder

**Commit:** d30d7ac9706bfa87fc049bc69acd904fa24b2a1c
**Perché:** Motivazione non dettagliata nel messaggio Git; il rapporto elenca file e verifiche.

**File modificati**
- scripts/record-github-actions.py — added; +91/-0 righe

### GitHub Actions — run 50905513101, tentativo 1
- **Esito:** cancelled; [run #230](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905513101), ID 50905513101.
- **Rapporto:** [ci-logs/50905513101-attempt-1.md](ci-logs/50905513101-attempt-1.md).
- **Step non superati:** deploy: Install browser test dependencies (cancelled).


## 21 dicembre 2026 · Correzione del controllo CHANGELOG

**Commit:** 4de6de66aa2e0ba55cea1d24f255ee5b2d7de82b  
**Perché:** correggere il controllo del registro e l'ordinamento delle voci provvisorie.

**GitHub Actions:** run [50904486010](https://github.com/espdav/cinefex-reader-ita/actions/runs/50904486010), conclusione **failure**. Job deploy: fallito lo step «Validate CHANGELOG against Git history». Diagnostica: Expected exactly one pending current-commit entry, found 2. Il deploy non è stato eseguito. Il problema ha mostrato che il controllo non poteva pretendere un'unica voce provvisoria mentre le registrazioni post-CI erano asincrone; la regola è stata corretta nel commit successivo.

### GitHub Actions — run 50904486010, tentativo 1
- **Esito:** failure; [run #227](https://github.com/espdav/cinefex-reader-ita/actions/runs/50904486010), ID 50904486010.
- **Rapporto:** [ci-logs/50904486010-attempt-1.md](ci-logs/50904486010-attempt-1.md).
- **Step non superati:** deploy: Validate CHANGELOG against Git history (failure).
## 21 dicembre 2026 · Definizione del registro automatico GitHub Actions

**Commit:** e63e6ec29fc907e0e0f8a33d72e4fe8a3bdc6c9a  
**Perché:** stabilire la procedura automatica per registrare nel CHANGELOG gli esiti positivi, negativi e annullati dei workflow, con rapporti dettagliati.

**File modificati**
- AGENTS.md: aggiornate RL-17 e RL-23; introdotta RL-24 per la registrazione post-run.
- ROADMAP.md: aggiunto il criterio di archiviazione di ogni run concluso.
- CHANGELOG.md: rimossi segnaposto duplicati e aggiunto il collegamento ai rapporti CI.

**GitHub Actions:** run [50905304060](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905304060), conclusione **cancelled**. La pipeline è stata sostituita da una successiva esecuzione prima del completamento; non risultano verifiche di pubblicazione superate da questo run.

### GitHub Actions — run 50905304060, tentativo 1
- **Esito:** cancelled; [run #228](https://github.com/espdav/cinefex-reader-ita/actions/runs/50905304060), ID 50905304060.
- **Rapporto:** [ci-logs/50905304060-attempt-1.md](ci-logs/50905304060-attempt-1.md).
- **Step non superati:** deploy: Checkout (cancelled).
## 21 dicembre 2026 · Verifica automatica della completezza del CHANGELOG

**Commit:** bcc2e370aae2b6186a54cce699821a7797a0e955  
**Perché:** evitare che modifiche reali restino senza una voce nel registro e intercettare omissioni prima della pubblicazione.

**File e modifiche**
- scripts/verify-changelog.py: aggiunto il controllo Git che richiede una voce per ogni commit successivo al commit-base documentato, un solo hash completo per voce e una sola voce provvisoria per HEAD.
- .github/workflows/pages.yml: impostato fetch-depth: 0 e aggiunta la verifica della cronologia prima dei test Reader View e del deploy.
- AGENTS.md: introdotta RL-23, che rende obbligatorio il controllo automatico del CHANGELOG.
- ROADMAP.md: aggiunto il controllo della cronologia ai criteri di chiusura di RD-09.
- CHANGELOG.md: riconciliati i commit 4aa7258ce01415c9717f805c1cb61aa687a53804 e a2d1aafcfeb91d8b9bb0d80d895ef6b7281aed3c.

**Verifiche:** il controllo statico e la CI di questo commit non sono stati completati prima della correzione successiva; la prima esecuzione è stata sostituita e non è considerata superata.

### GitHub Actions — run 50904382600, tentativo 1
- **Esito:** cancelled; [run #226](https://github.com/espdav/cinefex-reader-ita/actions/runs/50904382600), ID 50904382600.
- **Rapporto:** [ci-logs/50904382600-attempt-1.md](ci-logs/50904382600-attempt-1.md).
- **Step non superati:** deploy: Validate CHANGELOG against Git history (failure).
## 21 dicembre 2026 · Allineamento del verificatore dei cache key distribuiti

**Commit:** a2d1aafcfeb91d8b9bb0d80d895ef6b7281aed3c  
**Perché:** il nuovo test browser era stato bloccato da una regola statica che cercava ancora il vecchio cache key readerfix2, mentre i 172 fascicoli distribuivano già readerfix3.

**File e modifiche**
- scripts/verify-reader-view.py: aggiornato il controllo del cache key degli articoli indicizzati da readerfix2 a readerfix3.
- AGENTS.md: precisato che la verifica statica dei cache key deve corrispondere agli asset effettivamente distribuiti.
- ROADMAP.md: aggiunto il controllo esplicito dei cache key alla checklist di ripristino Reader View.
- CHANGELOG.md: completata la registrazione del commit precedente e documentata la correzione.

**Verifiche:** il controllo statico e i test Python risultano superati nel workflow GitHub Actions. Il test browser è stato avviato ma non è stato attestato come superato; il workflow è stato sostituito dalla successiva esecuzione CI e non viene considerato una verifica end-to-end conclusa.

### GitHub Actions — run 50902766451, tentativo 1
- **Esito:** cancelled; [run #225](https://github.com/espdav/cinefex-reader-ita/actions/runs/50902766451), ID 50902766451.
- **Rapporto:** [ci-logs/50902766451-attempt-1.md](ci-logs/50902766451-attempt-1.md).
- **Step non superati:** deploy: Test every Reader View article in English and Italian (cancelled).
## 21 dicembre 2026 · Test browser end-to-end e correzioni del renderer

**Commit:** 4aa7258ce01415c9717f805c1cb61aa687a53804  
**Perché:** correggere il doppio inserimento delle traduzioni native e introdurre una prova browser reale, bloccante per la pubblicazione, in sostituzione dell'affidamento ai soli controlli statici.

**File e modifiche**
- assets/js/reader-content.js: rimosso il primo ciclo che inseriva i paragrafi italiani prima di ricostruire la sequenza originale di paragrafi e figure, evitando la duplicazione del testo.
- assets/js/reading-view.js: gli errori nel caricamento dei record italiani non vengono più ignorati; i log identificano fase, fonte e causa.
- issues/*/index.html: aggiornati i cache key di reader-content.js e reading-view.js in tutti i 172 fascicoli.
- scripts/test-reader-browser.py: aggiunto il test Playwright che tenta il caricamento di ogni articolo in entrambe le lingue e registra gli errori per fascicolo e articolo.
- .github/workflows/pages.yml: aggiunta l'esecuzione browser prima del deploy.
- AGENTS.md: introdotta RL-22 per rendere obbligatorio il test browser end-to-end.
- ROADMAP.md: aggiunta RD-09 con priorità massima per ripristino e verifica completa del Reader View.

**Verifiche:** il primo workflow è fallito nella validazione statica perché il verificatore controllava ancora il cache key precedente; di conseguenza il test browser non è stato avviato e il deploy è stato correttamente bloccato. La correzione è registrata nel commit successivo.

### GitHub Actions — run 50902614926, tentativo 1
- **Esito:** failure; [run #224](https://github.com/espdav/cinefex-reader-ita/actions/runs/50902614926), ID 50902614926.
- **Rapporto:** [ci-logs/50902614926-attempt-1.md](ci-logs/50902614926-attempt-1.md).
- **Step non superati:** deploy: Validate repository package and Reader View (failure).
## 21 dicembre 2026 · Riorganizzazione della ROADMAP e ordine operativo

**Commit:** 762d99fe4abd413c66bf35de68791ffc687dd628  
**Perché:** rendere immediatamente leggibili priorità, sequenza di esecuzione e dipendenze, distinguendo il lavoro attivo da quello successivo e futuro.

**File e modifiche**
- ROADMAP.md: introdotta la struttura ADESSO / PROSSIMO / PIÙ AVANTI, con riepilogo di stato, priorità, momento di esecuzione, fascicolo e dipendenze; aggiunti criteri verificabili per ogni attività.
- ROADMAP.md: riconosciuto come concluso il lavoro di traduzione dell'articolo 3 del fascicolo 2; mantenuta separata la verifica finale del fascicolo.
- AGENTS.md: precisato che ogni attività della roadmap deve indicare quando si svolge e da quali attività dipende.
- CHANGELOG.md: registrata la riorganizzazione documentale.

**Verifiche:** confrontata la roadmap con lo stato delle traduzioni e con i file del repository.

### GitHub Actions — run 50899474152, tentativo 1
- **Esito:** failure; [run #222](https://github.com/espdav/cinefex-reader-ita/actions/runs/50899474152), ID 50899474152.
- **Rapporto:** [ci-logs/50899474152-attempt-1.md](ci-logs/50899474152-attempt-1.md).
- **Step non superati:** deploy: Deploy (failure).
## 21 dicembre 2026 · Revisione editoriale e manifest del fascicolo 2

**Commit:** 5bb02283cadc12191a4d3d41a1d0b892f98b1c6a  
**Perché:** correggere una descrizione non fedele alla fonte e riallineare i riferimenti tecnici alle pagine italiane realmente presenti.

**File e modifiche**
- content/it/issues/2/pages/059.json: sostituito «stazione spaziale fluttuante» con «antenna spaziale fluttuante», coerentemente con la descrizione di Epsilon 9 nella fonte nativa.
- content/it/manifest.json: riconciliato l'elenco delle pagine tradotte del fascicolo 2, mantenendo identificatori unici e ordinamento numerico.
- ROADMAP.md: portata RD-02 a IN CORSO, perché la traduzione dell'articolo 3 era terminata e restava l'audit del fascicolo.
- Controlli: verificati i riferimenti unici del manifest e la presenza dei record indicati.

### GitHub Actions — run 50898948279, tentativo 1
- **Esito:** success; [run #221](https://github.com/espdav/cinefex-reader-ita/actions/runs/50898948279), ID 50898948279.
- **Rapporto:** [ci-logs/50898948279-attempt-1.md](ci-logs/50898948279-attempt-1.md).
- **Step non superati:** nessuno.
## 21 dicembre 2026 · Fascicolo 2, articolo 3 — completamento delle pagine 68 e 71

**Commit:** 29a7e2a8b28d529a57c9a9a1e628139b02eb63b8  
**Perché:** completare le ultime sezioni mancanti dell'intervista e portare a termine la copertura editoriale dell'articolo.

**File e modifiche**
- content/it/issues/2/pages/068.json e 071.json: aggiunti i testi italiani completi e tutte le didascalie testuali delle due pagine.
- content/it/manifest.json: aggiunti i riferimenti 68 e 71.
- ROADMAP.md: chiusa RD-01 e lasciata aperta la verifica complessiva del fascicolo 2.
- Controlli: confronto strutturale con le sezioni native; conteggio dei paragrafi e delle didascalie mantenuto rispetto alla fonte.

### GitHub Actions — run 50898747884, tentativo 1
- **Esito:** cancelled; [run #220](https://github.com/espdav/cinefex-reader-ita/actions/runs/50898747884), ID 50898747884.
- **Rapporto:** [ci-logs/50898747884-attempt-1.md](ci-logs/50898747884-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).
## 21 dicembre 2026 · Fascicolo 2, articolo 3 — pagine 64 e 67

**Commit:** cc8ab96b247101de8f1969c19f409a6379bc597c  
**Perché:** proseguire la traduzione integrale dell'intervista mantenendo l'allineamento tra fonte, record pagina e manifest.

**File e modifiche**
- content/it/issues/2/pages/064.json e 067.json: aggiunte le traduzioni editoriali e le didascalie delle due sezioni.
- content/it/manifest.json: aggiunti i riferimenti alle pagine 64 e 67.
- CHANGELOG.md: registrata la terza tranche dell'articolo.
- Controlli: verificata la corrispondenza delle sezioni e delle didascalie con il contenuto nativo.

### GitHub Actions — run 50898587188, tentativo 1
- **Esito:** cancelled; [run #219](https://github.com/espdav/cinefex-reader-ita/actions/runs/50898587188), ID 50898587188.
- **Rapporto:** [ci-logs/50898587188-attempt-1.md](ci-logs/50898587188-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).
## 21 dicembre 2026 · Fascicolo 2, articolo 3 — pagine 59, 60 e 63

**Commit:** 58d225df3c3f220848ed687e62c2a50c19e54563  
**Perché:** estendere la traduzione alle sezioni successive dell'intervista senza alterare la struttura del Reader View.

**File e modifiche**
- content/it/issues/2/pages/059.json, 060.json e 063.json: aggiunti i testi editoriali italiani e le didascalie corrispondenti.
- content/it/manifest.json: aggiunti i tre riferimenti pagina.
- CHANGELOG.md: registrata la seconda tranche.
- Controlli: confrontati conteggi e associazioni delle didascalie con le sezioni native; la pagina 59 è stata successivamente corretta nel commit 5bb02283cadc12191a4d3d41a1d0b892f98b1c6a.

### GitHub Actions — run 50898447203, tentativo 1
- **Esito:** cancelled; [run #218](https://github.com/espdav/cinefex-reader-ita/actions/runs/50898447203), ID 50898447203.
- **Rapporto:** [ci-logs/50898447203-attempt-1.md](ci-logs/50898447203-attempt-1.md).
- **Step non superati:** deploy: Deploy (cancelled).
## 21 dicembre 2026 · Fascicolo 2, articolo 3 — pagine 50, 51, 52, 55 e 56

**Commit:** b21437eaba2512d5f3259e8af2823260f3455997  
**Perché:** avviare la traduzione integrale dell'articolo dopo la validazione della sua fonte nativa.

**File e modifiche**
- content/it/issues/2/pages/050.json, 051.json, 052.json, 055.json e 056.json: creati i record italiani per le prime cinque sezioni tradotte, con titolo e byline nella pagina 50.
- content/it/manifest.json: registrate le pagine tradotte.
- ROADMAP.md: portata RD-01 a IN CORSO.
- Controlli: verificata la struttura dei record e il mantenimento delle didascalie nelle rispettive figure.

### GitHub Actions — run 50898217511, tentativo 1
- **Esito:** success; [run #217](https://github.com/espdav/cinefex-reader-ita/actions/runs/50898217511), ID 50898217511.
- **Rapporto:** [ci-logs/50898217511-attempt-1.md](ci-logs/50898217511-attempt-1.md).
- **Step non superati:** nessuno.
## 21 dicembre 2026 · Chiarimento delle regole documentali

**Commit:** 438fd96f9dffaac88ca25c1d66ec82059e5630c0  
**Perché:** eliminare ambiguità sugli stati della roadmap e rendere esplicito l'aggiornamento documentale coordinato.

**File e modifiche**
- AGENTS.md: chiarita la gestione della data e l'obbligo di aggiornamento dei documenti principali a ogni commit.
- ROADMAP.md: corretto lo stato di RD-01 in DA FARE, perché la traduzione non era ancora iniziata in quel momento.
- CHANGELOG.md: registrati i chiarimenti sulle regole e sugli stati.
- Controlli: confrontata la sequenza degli stati con la cronologia dei commit successivi.

### GitHub Actions — run 50897761005, tentativo 1
- **Esito:** failure; [run #216](https://github.com/espdav/cinefex-reader-ita/actions/runs/50897761005), ID 50897761005.
- **Rapporto:** [ci-logs/50897761005-attempt-1.md](ci-logs/50897761005-attempt-1.md).
- **Step non superati:** deploy: Deploy (failure).
## 21 dicembre 2026 · Riorganizzazione iniziale della documentazione

**Commit:** cbd9f7cf77adac90d0300f070d69848cdd2e26f3  
**Perché:** separare regole permanenti, lavoro futuro e cronologia, evitando che AGENTS.md diventasse un registro di avanzamento.

**File e modifiche**
- AGENTS.md: ridotto da documento operativo misto a insieme di regole e rimandi; introdotti i codici RL-xx.
- ROADMAP.md: creato come sede dello stato e delle attività ancora da svolgere, con codici RD-xx.
- CHANGELOG.md: creato per conservare la cronologia trasferita da AGENTS.md.
- Controlli: verificata la presenza dei tre documenti e la separazione iniziale delle rispettive responsabilità.

### GitHub Actions — run 50897655797, tentativo 1
- **Esito:** cancelled; [run #215](https://github.com/espdav/cinefex-reader-ita/actions/runs/50897655797), ID 50897655797.
- **Rapporto:** [ci-logs/50897655797-attempt-1.md](ci-logs/50897655797-attempt-1.md).
- **Step non superati:** nessuno.
## 21 dicembre 2026 · Standard documentali per tutti i Markdown

**Commit:** 0e6683daa68b91236ea372f0db5515a140de10ac  
**Perché:** rendere le regole documentali applicabili a tutti i Markdown e rimuovere istruzioni locali obsolete o in conflitto con il flusso autorizzato.

**File e modifiche**
- AGENTS.md: ampliati RL-14–RL-18 e aggiunta RL-21 per definire responsabilità univoche, formato di ciascun documento, registrazione per commit, risoluzione del vincolo dell'hash e audit di tutti i Markdown.
- ROADMAP.md: rimossa l'attività RD-01 ormai conclusa; RD-02 non dipende più da un'attività completata e la roadmap contiene soltanto lavoro aperto o futuro.
- content/it/README.md, scripts/indexing/README.md e scripts/reader-view/README.md: chiariti gli ambiti locali, rimosse indicazioni obsolete o non autorizzate.
- CHANGELOG.md: introdotto il registro distinto per commit, con motivazioni, file e dettagli.

**Controlli:** confrontato l'inventario dei Markdown tracciati; riviste le istruzioni locali; controllati i collegamenti interni modificati.

### GitHub Actions — run 50900710973, tentativo 1
- **Esito:** success; [run #223](https://github.com/espdav/cinefex-reader-ita/actions/runs/50900710973), ID 50900710973.
- **Rapporto:** [ci-logs/50900710973-attempt-1.md](ci-logs/50900710973-attempt-1.md).
- **Step non superati:** nessuno.
## Cronologia precedente

- **2026-12-21:** The two issue-2 native Reading View files are tracked locally at `issues/2/assets/1.ReadingView.html` and `issues/2/assets/2.ReadingView.html`; their byte lengths and CRC32 match the fingerprints in this fork's `issues/2/reading.js`. No third-party repository may be consulted for further source discovery. Next: inventory only the native sources present in this fork and proceed within the article scope defined by its own `issues/2/reading.js`.

- **2026-12-21:** Standardized the mandatory pre-translation Reading View discovery procedure in Section 2A. Rechecked issue 2 across both fork branches and both upstream branches using complete recursive Git trees, and queried GitHub path history for the two expected filenames: neither native HTML file is tracked or has path history in those repositories. `issues/2/reading.js` supplies the exact article titles/authors, expected filenames, byte lengths, and CRC32 values, but its source URLs point to prohibited Archive.org content; no download was attempted. The 72 `issues/2/pages/*.html` files are image wrappers, not editorial sources. Issue 2 remains blocked and unverified. Next: use the standardized discovery checklist for every issue and resume issue 2 only when both native HTML sources are available through an allowed source.


- **2026-12-21:** Added a shared translation-status badge to the home issue catalogue, the Esplora title cards, and both grouped-issue and individual-page results in Cerca. Bumped the affected CSS/JS asset versions so browsers do not retain cached pre-badge files. The badge reads `Non Tradotto` for every issue that is not both completed and verified; completed/verified issues display no badge. Status is read from `content/it/manifest.json`, so the UI stays synchronized with translation progress. Rechecked issue 2 source availability in the current tree and Git history: no native Reading View HTML is present, so its two legacy draft records remain uncertified. Next: resume issue 2 only if its authoritative HTML source is supplied or found; otherwise identify the next issue with native Reading View HTML.

- **2026-12-21:** Completed the translation-record coverage and source inventory pass for *Into the V’ger Maw with Douglas Trumbull*: all 24 translatable native page sections have Italian records, while page 5 is image-only. Checked the caption-only pages and the source/Italian paragraph and caption inventories on pages 14–18 and 29–33; page 31 includes its opening effects descriptions, interview, and four captions. Identified a Reader View ordering issue: translated prose was emitted before all figures, moving image groups away from their positions among the source paragraphs. Updated `reader-content.js` to interleave translated paragraphs and original figures in native source order, preserving captions inside figures and original image assets. This code change is not yet browser-verified. Issue 1 remains `in_progress`, `verified:false`, because article 2 and final Reader View checks remain. Next: run browser regression on article 1, then finish article 2 Reader View verification.

- **2026-12-21:** Completed another source-to-Italian pass on the first article's ending and found a further omission on source page 31: the two opening editorial paragraphs describing the transcendence animation and the laser-scanned exterior wormhole were absent from the Italian prose, although the later interview was present. Added both paragraphs before the existing interview text, preserving the four caption entries and their figure order. Rechecked page 29's four caption entries, page 32's opening question and interview, and page 33's closing credit against native HTML; their content is represented. Earlier checks of pages 4, 6–12, and 14–18 found no definite additional omission in this pass. Issue 1 remains `in_progress`, `verified:false`; full sentence-level review of every first-article paragraph/caption and browser Reader View regression remain outstanding. Next: continue the audit of pages 19–28 and verify the actual rendered reader, including page 31 captions.

- **2026-12-21:** Continued sentence-level comparison of first-article pages 19–28 against the native source. On page 19, corrected `one frame fit right in front of the other`: in context it describes the physical model sections overlapping, not a camera shot, so the Italian now reads `un elemento si inserisse perfettamente davanti all’altro`. Reviewed the current Italian text and caption records for pages 20, 22–24, 26–28; no additional definite omission was established in this pass. Coverage and manifest are unchanged. Next: continue sentence-level source comparison on the remaining first-article pages, then run real Reader View regression checks for header, text, and caption placement. Issue 1 remains `in_progress`, `verified:false`.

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



