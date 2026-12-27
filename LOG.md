# LOG — Men's Olympic Basketball Atlas

Built 26 December 2026. All times EET.

## 1. Source discovery
- The task named the hoopR / SportsDataverse FIBA men's Olympic data. The hoopR reference page (`hoopr.sportsdataverse.org/reference/fiba_oly_competition.html`) documents the `fiba_oly_*` wrappers; their transport layer (`R/fiba_gdap_runtime.R`) shows the endpoints, the `Ocp-Apim-Subscription-Key` header and the public key that fiba.basketball ships in every page.
- Decision: call the same GDAP endpoints directly instead of running R. Same data, exact URLs, reproducible from Python.
- Editions endpoint with family 320 returned 20 editions: 19 finished (1952–2024) and LA 2028 (Initial, no games). 1936 and 1948 are not in the game data at all.

## 2. Download (`build/fetch.py`)
- 321 files, 7.4 MB: editions, 19 schedules, 19 team lists, 19 standings lists, 258 team-statistics files, medal table, world and African rankings.
- First run failed twice: the API gzips its responses (fixed with `--compressed` equivalent), and the team-statistics calls were serial (moved to an 8-thread pool, 258 calls in ~40 s).
- `raw/_manifest.tsv` records every file with its URL and sha256.

## 3. Data build (`build/build_data.py`)
- Produced `games.csv` (914), `team_editions.csv` (258), `players.csv` (3,068), `editions.csv` (19), `medals.csv` (62), `app_data.json`, and `QA.md` with every cross-check.
- Cross-checks that fired (58 warnings, 0 errors): profile points-per-game against the schedule (e.g. 1976 Italy 87.3 vs 75.1), profile W+L against the schedule (1960 claims 9 games, the schedule has 8), player total points against the schedule (1968 USSR 918 vs 774; 1988 USA 671 vs 733), profile finalRanking against the standings list, and the 1952 standings list covering 8 of 23 teams.
- Forfeits: games with a combined score of 22 or less are flagged (Bulgaria 1960 ×3, Egypt 1972 ×1, Egypt 1976 ×6, two of them dated 0001-01-01). They stay in the win-loss record as published and are excluded from scoring averages. This is why Egypt's 1976 shows 64 points in one played game rather than 9.1 a game.

## 4. Analyses (`build/analyses_*.py`)
- 109 numbered analyses in six sections, Egypt first: 31 Egypt, 19 Africa, 22 tournaments, 18 teams, 9 records, 10 comparisons.
- Every figure, formula, assumption and conclusion is generated from the data, so a printed number and its printed arithmetic cannot drift apart.
- Fixed during authoring: a bilingual-text figure for the 1952 "unranked" placing, signed sums in the margin formula, and the difference wording ("higher/lower") that was printing one character.

## 5. App (`app/src/*` → `app/index.html`)
- One file, 639 KB: CSS, chart code, explanations, app logic and the DATA object inline. The build checks for `src=`, `@import`, `fetch(` and external `.js`/`.css` references and reports zero.
- Screens: overview, series, comparison, simulation, analyses, sources. Language toggle persists in localStorage.
- Four simulations: Egypt's 1988 scoring model, the margin model, a 20,000-bracket knockout model on the 2024 field with a bisection for the rating that gives a 50% semi-final chance, and a linear three-point trend with a reverse year calculation.

## 6. Verification (`verify/`)
- `selftest.js` (CDP, no puppeteer): every screen, every select, every range input, the search box, all 109 analysis cards, in both languages. Result: 218 cards opened, 0 JavaScript errors, language persisted across a reload.
- `verify_independent.py` + `readfigures.js`: the Python half recomputes 25 figures straight from `raw/` with its own logic (never reading `app_data.json`); the Node half reads the figure the page actually prints in headless Chrome. Result: 25/25.
- Two verifier mismatches were real definition questions, not app bugs: the African win share includes forfeits (as the app states) and the "score" figure prints "108-130" (max parsed). Both were settled by fixing the check, not the app.
- One real app bug found by reading the screenshots: the simulation sliders showed 50 while the model still used the initial 46, because state was not read from the inputs at start-up. Fixed by initialising state from the slider values, then rebuilding and re-running both checks.

## 7. Visual review
- All 14 screenshots inspected. Fixed after review: the duplicate `id` on the comparison fields, the stale simulation state above, and the three-point reverse calculation that returned 1961 for a target already passed (now says "already passed before 2024").

## 8. Upload
- Project folder «كرة السلة الأولمبية للرجال — Men's Olympic Basketball Atlas» inside the Open Data Drive folder. Every item uploaded private; `shared=false` checked after upload. Files re-downloaded and sha256 compared with the tested copies.

## 9. Correction of 27 December 2026 — Egypt's 1952 placing and the all-time record
- **What was wrong:** analysis 1 printed Egypt's 1952 placing as "unranked in the published list", and analysis 31 made 12th Egypt's best placing. Both rested on the source's standings list, which stops at eighth for 1952.
- **What settles it:** the official report of the Helsinki 1952 Games (pp. 673-676) records Egypt third in Group 4 at 1-2, 176-221, and its final placings table also stops at eighth. Olympedia's event page lists four teams at =9 — Czechoslovakia, Mexico, the Philippines and Egypt — and its country record gives Egypt =9 for Helsinki 1952. FIBA's own archive page for Egypt 1952 lists the same six matches at 60.5 points a game.
- **Changes:** analysis 1 now prints "joint 9th (3rd in its group)" with a note naming both sources; analysis 31 is now "Egypt's best placing: joint ninth at Helsinki 1952" with the placings list 1952:9, 1972:16, 1976:12, 1984:12, 1988:12; analysis 33 is now "Africa's best finish: joint ninth — Egypt 1952 and South Sudan 2024"; the Sources screen's truncated-standings entry says the same; analysis 29's note carries the full seven-appearance record (39 matches played, 6 wins, 33 defeats, 46 with the seven awarded results), sourced to the official reports and Olympedia.
- **What did not change:** no game data, no count, no other figure. 109 analyses, 914 games, 258 team-editions.
- **Verification after the change:** `verify_independent.py` 25/25 against the rendered page, `selftest.js` 218 cards opened with 0 JavaScript errors, 14 screenshots regenerated, the analysis-card shot now shows the corrected record note.
