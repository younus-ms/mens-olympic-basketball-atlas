# CODE-GUIDE — what every part does

The project has three layers: download, build, and the single-file app. Nothing in the app calls the network; everything it shows is computed before the file is written.

## 1. `build/fetch.py` — the download
- `URLS` holds every endpoint with its exact query string. `{comp}` and `{team}` are filled per edition and per team.
- `api_key()` reads the public `NEXT_CLIENT_APIM_SUBSCRIPTION_KEY` from the fiba.basketball page (the same trick hoopR uses) and falls back to the documented key.
- `get()` retries 429/5xx four times and un-gzips the body.
- `main()` walks the editions, saves schedule/teams/standings per edition, then fires the 258 team-statistics calls through an 8-thread pool, and finally the medal table and the two rankings. Every save appends `name, url, sha256, bytes` to `raw/_manifest.tsv`.

## 2. `build/build_data.py` — raw JSON to tidy rows
- `AFRICA` is the fixed code list used everywhere; `q()` collects QA lines.
- Games loop: one row per game with both teams, both scores, margin, total, round, venue, spectators; a game is flagged `forfeit` when the combined score is 22 or less; a tie is an error (basketball cannot end level).
- Teams loop: joins the schedule (games, wins, points) with the team profile (finalRanking, per-game averages) and with the player box scores (summed into team totals), then derives FG%, 3P%, FT%, TS%, eFG%, points per shot and possessions per game. It cross-checks profile against schedule against box score and writes every mismatch to `QA.md`.
- Editions loop: aggregates to one row per tournament (teams, games, points, margin, close games, blowouts, forfeits, shooting rates, champion, African teams, host).
- Writes `games.csv`, `team_editions.csv`, `players.csv`, `editions.csv`, `medals.csv`, `app_data.json` and `QA.md`.

## 3. `build/analyses_core.py`, `analyses_editions.py`, `analyses_records.py`, `analyses_compare.py`, `analyses_more.py` — the 109 analyses
- `add()` is the only constructor. It takes the section, both titles, the indicator, place and year, the figure list, the substituted formula, the assumption and the conclusion, and appends one record with a running id.
- `_fig()` lets a figure carry a translated text value (used for "unranked") while numbers stay numbers.
- `f1`, `f0`, `signed`, `sign_word` do the formatting so that "higher/lower" and signed sums are never written by hand.
- Each module loops over real rows (Egypt's five editions, the African team-editions, every tournament, the records) and writes its text with the computed values inline.
- `build/build_analyses.py` imports the modules in screen order, renumbers ids 1..N and writes `data/analyses.json`.

## 4. `build/build_html.py` — assembly
- Loads `app_data.json` and `analyses.json`, trims the team and game fields the app uses, and adds the source list, the data-problem list, the method list, the licence text and the verification list.
- Reads `app/src/index.template.html`, `styles.css`, `charts.js`, `explain.js`, `app.js`, `app2.js` and substitutes them into the template placeholders.
- Prints a self-containment check: any external `src=`, `@import`, `fetch(` or remote `.js`/`.css` would be reported.

## 5. `app/src/charts.js` — the charts
- `el()` and `txt()` build SVG nodes with `createElementNS`; `niceTicks()` chooses round axis values; `frame()` sets the plot box.
- `lineChart()` draws axes, gridlines, one path and one dot per point with a `<title>` tooltip.
- `barChart()` draws a single series with optional rotated labels; `groupedBars()` draws two series per group with a legend.
- `scatterChart()` draws points and a dashed least-squares line computed in the function itself.

## 6. `app/src/explain.js` — the plain explanations
- `EXPL` is a dictionary keyed by screen part; every entry has `what`, `analogy`, `source` and `why`, each in Arabic and English.
- `explain(key)` in `app.js` renders it as a collapsed `<details>` block.

## 7. `app/src/app.js` — state, language, overview, series
- `state` holds the language, the current screen and the selections of every control; `localStorage` keeps the language.
- `applyStatic()` swaps every `data-ar` / `data-en` element and sets `dir`.
- `show()` / `renderScreen()` switch screens and re-render the active one.
- `scopeValue()` computes any metric for any scope (all teams, Africa, Egypt, top four, everyone else) inside one edition; `renderSeries()` plots and tabulates it.

## 8. `app/src/app2.js` — comparison, simulation, analyses, sources, boot
- `teamAggregate()` pools a nation's team-editions; `editionAggregate()` reads one tournament; `renderComparison()` draws paired bars and a table.
- `renderSimulation()` runs the four models. `egypt1988()` supplies the measured inputs; `mulberry32()` is a seeded RNG so every run gives the same bracket result; the semi-final probability is 20,000 seeded brackets and the reverse uses a 30-step bisection.
- `renderAnalyses()` filters by section and by search text and prints one `<details>` card per analysis, with the figures carrying `data-figure` for the verifier.
- `renderSources()` prints the URLs, the licence text, the data problems, the method and the verification list.
- `bind()` wires every control, reading the slider values into state before the first render; `boot()` restores the language and opens the overview.

## 9. `verify/`
- `cdp.js` — a minimal Chrome DevTools Protocol client (built-in WebSocket, no npm install).
- `selftest.js` — clicks every screen, control and analysis in both languages and fails on any JS error.
- `verify_independent.py` — recomputes 25 figures from `raw/` with its own code, then compares with `printed.json`.
- `readfigures.js` — reads the figures the page actually prints.
- `shots.js` — the screenshots.

## 27 December 2026 — the 1952 placing and the all-time note
- `JOINT_PLACING = {1952: 9}` in `build/analyses_core.py` is the one place where the app overrides the source's placing field, because FIBA's 1952 standings list stops at eighth. It is used by the per-season record card, by "Egypt's best placing" and by "Africa's best finish". If a future edition needs the same treatment, add it there, not in the data.
- The all-time record note lives on analysis 29 (`analyses_core.py`, the "Egypt as a whole" block). It is a note, not a figure: the archive's own counts stay 1952-2024 and are unchanged.
- `verify/verify_independent.py` does not check placing text, so the 25 figures it compares are unaffected; run it anyway after any change, and re-run `verify/selftest.js`.
