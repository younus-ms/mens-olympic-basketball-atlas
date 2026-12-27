# -*- coding: utf-8 -*-
"""Writes README.md, LOG.md and CODE-GUIDE.md for the atlas."""
import os

ROOT = "."

README = """# أطلس كرة السلة الأولمبية للرجال — Men's Olympic Basketball Atlas

## العربية

تطبيق تحليل واحد، يعمل بلا إنترنت، لبيانات كرة السلة الأولمبية للرجال من 1952 إلى 2024، مأخوذة من واجهة FIBA العامة عبر حزمة hoopR / SportsDataverse.

**ما بداخل الحزمة**

- `index.html` — التطبيق كاملًا في ملف واحد: البيانات والتحليلات مضمّنة داخله، والرسوم SVG مكتوبة يدويًا، ولا يوجد أي طلب شبكة عند التشغيل. عربي وإنجليزي مع لغة افتراضية محفوظة ودعم كامل للكتابة من اليمين.
- `screenshots/` — صور حقيقية من Chrome لكل شاشة في اللغتين (12 صورة + بطاقتا تحليل).
- `source.zip` — الملفات الخام المنزّلة (321 ملف JSON)، وسكربت التنزيل `fetch.py` بالروابط الدقيقة، وسكربتات البناء، وبيانات التحليل (CSV وJSON)، وسكربتات التحقق.
- `README.md` (هذا الملف)، `LOG.md`، `CODE-GUIDE.md`.

**الشاشات**: نظرة عامة، السلاسل الزمنية، المقارنة، المحاكاة، 109 تحليلات مرقّمة، المصادر والطريقة. كل شاشة وكل رسم وكل جدول وكل عنصر تحكم يحمل شرحًا مبسطًا مطويًا: ماذا يقيس، تشبيه من الحياة، من أين تأتي الأرقام، ولماذا يهم.

**المحاكاة**: أربع محاكاات، كل واحدة تطبع صيغتها بأرقامها، وتوسم كل ناتج كمقيس أو متوقع، وتعطي حسابًا عكسيًا من هدف.

**مشاكل البيانات**: بيانات المباريات تبدأ 1952 (لا 1936)؛ المباريات المنسحبة مسجلة 2-0 و20-0؛ أربع رميات ثلاثية في 1976 قبل وجود القوس؛ 1984 بلا بيانات ثلاثية؛ تغطية الإحصاءات متفاوتة بين العقود؛ مجموع نقاط اللاعبين لا يطابق جدول المباريات دائمًا؛ 1960 تنقصها مباراة؛ قائمة الترتيب النهائي مقطوعة في 1952 و2024. كل مشكلة مشروحة في شاشة «المصادر والطريقة» مع طريقة التعامل معها.

**الحقوق**: المصدر لا ينشر ترخيصًا مفتوحًا. توثيق hoopR يذكر أن شروط بوابة FIBA للمطورين تقصر الاستخدام على «المستخدمين المصرح لهم»، وأن شروط موقع fiba.basketball تمنع نسخ أي جزء من الموقع أو إعادة توزيعه. التطبيق أداة تحليل شخصية تُنسب فيها كل الأرقام إلى FIBA، ولا يعيد توزيع البيانات كمنتج مستقل. راجع الشروط بنفسك قبل أي استخدام خارج هذا السياق.

**التحقق**: 25 رقمًا أعيد حسابها بسكربت مستقل من الملفات الخام وطابقت ما تطبعه الصفحة فعلًا في Chrome بلا واجهة (25/25)، واختبار نقرات لكل شاشة وتحكم وتحليل في اللغتين بلا أي خطأ JavaScript، ولقطات مراجعة بالعين.

---

## English

One offline, self-contained analysis app for the men's Olympic basketball data from 1952 to 2024, taken from FIBA's public API through the hoopR / SportsDataverse wrappers.

**What is in the folder**

- `index.html` — the whole app in one file: data and analyses embedded, charts hand-written as SVG, zero network calls at run time. Arabic and English with a saved default language and full right-to-left support.
- `screenshots/` — real Chrome captures of every screen in both languages (12 screens plus two analysis cards).
- `source.zip` — the raw downloads (321 JSON files), `fetch.py` with the exact URLs, the build scripts, the analysis data (CSV and JSON) and the verification scripts.
- `README.md` (this file), `LOG.md`, `CODE-GUIDE.md`.

**Screens**: overview, series, comparison, simulation, 109 numbered analyses, sources and method. Every screen, chart, table and control carries a collapsed plain explanation: what it measures, an everyday analogy, where the numbers come from, and why it matters.

**Simulations**: four, each printing its formula with real numbers, tagging every output measured or projected, and giving a reverse calculation from a target.

**Data problems**: game data starts in 1952, not 1936; forfeits are recorded 2-0 and 20-0; four three-point attempts at 1976 before the arc existed; 1984 has no three-point data; stat coverage is uneven across decades; player totals do not always match the schedule; 1960 is missing a game; the standings list is truncated in 1952 and 2024. Each is explained on the Sources and method screen with how it was handled.

**Rights**: the source publishes no open licence. The hoopR documentation records that FIBA's GDAP developer terms limit API use to Authorized Users and that the fiba.basketball terms forbid duplicating or redistributing any part of the site. This app is a personal analysis tool that credits FIBA for every figure and does not redistribute the data as a standalone product. Check the terms yourself before any use outside that context.

**Verification**: 25 figures recomputed by an independent script from the raw files and matched against what the page actually prints in headless Chrome (25/25); a self-test clicking every screen, control and analysis in both languages with zero JavaScript errors; screenshots reviewed by eye.

Counts: 19 tournaments, 914 games, 258 team-editions, 3,068 player rows, 109 analyses, 4 simulations, 14 screenshots.
"""

LOG = """# LOG — Men's Olympic Basketball Atlas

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
"""

GUIDE = """# CODE-GUIDE — what every part does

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
"""

for name, text in (("README.md", README), ("LOG.md", LOG), ("CODE-GUIDE.md", GUIDE)):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(name, len(text), "bytes")
