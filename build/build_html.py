#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_html.py -- assemble app/index.html.

One file, everything inline: the CSS, the hand-written SVG chart code, the
bilingual explanation texts, the app logic, and the DATA object (tournaments,
team rows, games, the 109 analyses, the source list and the data problems).

Nothing is fetched at run time: the page has no <script src>, no <link>, no
@import and no fetch/XHR call.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
APP = os.path.join(ROOT, "app")
SRC = os.path.join(APP, "src")
DATA = os.path.join(ROOT, "data")

app_data = json.load(open(os.path.join(DATA, "app_data.json"), encoding="utf-8"))
analyses = json.load(open(os.path.join(DATA, "analyses.json"), encoding="utf-8"))

TEAM_KEYS = ["season", "code", "name", "final_rank", "games", "games_comp", "wins", "losses",
             "pts_for", "pts_against", "ppg_for_comp", "ppg_against_comp", "margin_comp",
             "africa", "egypt", "fg_pct", "tp_pct", "ft_pct", "ts_pct", "tpa_pg", "tpm_pg",
             "reb_pg", "ast_pg", "tov_pg", "t_pts", "t_fga", "t_fgm", "t_tpa", "t_tpm",
             "t_fta", "t_ftm", "t_oreb", "t_tov", "poss_pg", "n_players"]
GAME_KEYS = ["season", "date", "round", "team_a", "team_b", "score_a", "score_b",
             "margin", "total", "forfeit", "country", "spectators", "game_id"]

teams = [{k: t.get(k) for k in TEAM_KEYS} for t in app_data["teams"]]
games = [{k: g.get(k) for k in GAME_KEYS} for g in app_data["games"]]

# ---------------------------------------------------------------- sources ---
counts = {}
manifest = os.path.join(ROOT, "raw", "_manifest.tsv")
if os.path.exists(manifest):
    for line in open(manifest, encoding="utf-8").read().splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        name, url = parts[0], parts[1]
        key = re.sub(r"=\d+", "=…", url.split("?")[0] + ("?" + url.split("?")[1].split("&")[0] if "?" in url else ""))
        counts[key] = counts.get(key, 0) + 1

sources = [
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapcompetitionsbyseasonsandcompetitionmarketingname?competitionMarketingNameId=320&fromSeason=1950&toSeason=2030",
     "count": 1,
     "ar": "قائمة نسخ الأولمبياد للرجال (عائلة المسابقة 320) — نقطة البداية لكل شيء.",
     "en": "The list of men's Olympic editions (competition family 320) — the starting point for everything."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapgamesbycompetitionid?gdapCompetitionId={comp}",
     "count": 19,
     "ar": "جدول مباريات كل نسخة: الفريقان، النتيجة، التاريخ، الجولة، الملعب، الجمهور.",
     "en": "Each edition's schedule: both teams, the score, date, round, venue and attendance."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapcompetitionteamsbycompetitionid?gdapCompetitionId={comp}&profile=true",
     "count": 19,
     "ar": "فرق كل نسخة مع الملف التعريفي: المركز النهائي، متوسط النقاط والمتابعات والتمريرات، والفوز والخسارة.",
     "en": "Each edition's teams with their profile: final placing, per-game points, rebounds and assists, wins and losses."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapcompetitionfinalstandingbycompetitionid?gdapCompetitionId={comp}&profile=true",
     "count": 19,
     "ar": "قائمة الترتيب النهائي لكل نسخة (تُستخدم للتحقق من المركز النهائي).",
     "en": "Each edition's final standings list (used to cross-check the final placing)."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapcompetitionteamstatisticsbyteamid?gdapTeamId={team}",
     "count": 258,
     "ar": "إحصاءات كل لاعب في كل فريق-نسخة: النقاط، التصويب، المتابعات، التمريرات، الفقدان، الدقائق.",
     "en": "Every player of every team-edition: points, shooting, rebounds, assists, turnovers, minutes."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapmedalcount?competitionMarketingNameId=320",
     "count": 1,
     "ar": "جدول الميداليات الأولمبية لعائلة البطولة، ويشمل 1936 و1948 غير الموجودتين في بيانات المباريات.",
     "en": "The Olympic medal table for the family, which includes 1936 and 1948, absent from the game data."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapfederationsranking?gdapCategory=men&zoneRankingId=1",
     "count": 1,
     "ar": "تصنيف الاتحادات العالمي (رجال) في تاريخ التنزيل — سياق فقط، لا يدخل في أي حساب.",
     "en": "The men's world federation ranking at download time — context only, not used in any calculation."},
    {"url": "https://digital-api.fiba.basketball/hapi/getgdapfederationsranking?gdapCategory=men&zoneRankingId=2",
     "count": 1,
     "ar": "تصنيف الاتحادات الأفريقي في تاريخ التنزيل — سياق فقط.",
     "en": "The African federation ranking at download time — context only."},
    {"url": "https://hoopr.sportsdataverse.org/reference/fiba_oly_competition.html",
     "count": 0,
     "ar": "توثيق حزمة hoopR لدوال fiba_oly_*: نفس نقاط النهاية المستخدمة هنا، ومنه اقتبسنا ملاحظة الحقوق.",
     "en": "The hoopR documentation of the fiba_oly_* wrappers: the same endpoints used here, and the source of the rights note."},
    {"url": "https://github.com/sportsdataverse/hoopR/blob/main/R/fiba_gdap_runtime.R",
     "count": 0,
     "ar": "كود hoopR الذي يوضح اسم رأس المفتاح العام وطريقة قراءته من صفحة fiba.basketball.",
     "en": "The hoopR code showing the public key header and how it is read from the fiba.basketball page."},
]

problems = [
    {"title_ar": "بيانات المباريات تبدأ 1952، لا 1936",
     "title_en": "Game data starts in 1952, not 1936",
     "detail_ar": "الأرشيف يغطي 19 نسخة من 1952 إلى 2024. أولمبياد 1936 و1948 غير موجودين في واجهة المباريات، بينما جدول الميداليات يشملهما (21 ذهبية).",
     "detail_en": "The archive covers 19 tournaments from 1952 to 2024. The 1936 and 1948 Games are absent from the game endpoint, while the medal table includes them (21 golds).",
     "handling_ar": "لا نخترع مباريات ولا نتائج؛ نقول ذلك صراحة ونحسب كل معدل على ما هو موجود.",
     "handling_en": "No games or results are invented; the boundary is stated and every rate is computed on what exists."},
    {"title_ar": "المباريات المنسحبة مسجلة 2-0 و20-0",
     "title_en": "Forfeited games are recorded as 2-0 and 20-0",
     "detail_ar": "انسحاب بلغاريا في 1960 ومصر في 1972 و1976 سُجل بنتيجة 2-0 في دور المجموعات و20-0 في التصنيف، مع تاريخ 0001-01-01 في مباراتين لمصر 1976.",
     "detail_en": "Bulgaria's 1960 withdrawal and Egypt's in 1972 and 1976 are recorded as 2-0 in group play and 20-0 in classification, with a 0001-01-01 date on two Egypt games in 1976.",
     "handling_ar": "كل مباراة مجموع نقاطها 22 أو أقل تُعلَّم منسحبة وتُستبعد من متوسطات التسجيل والدقة، وتبقى في سجل الفوز والخسارة كما ينشره المصدر.",
     "handling_en": "Every game with a combined score of 22 or less is flagged a forfeit, excluded from scoring and accuracy averages, and kept in the win-loss record exactly as published."},
    {"title_ar": "رميات ثلاثية في 1976 قبل وجود القوس",
     "title_en": "Three-point attempts in 1976, before the arc existed",
     "detail_ar": "المصدر يسجل 4 محاولات ثلاثية في مونتريال 1976، والاتحاد الدولي لم يعتمد القوس قبل 1984.",
     "detail_en": "The source records four three-point attempts at Montreal 1976, while FIBA did not adopt the arc before 1984.",
     "handling_ar": "نذكرها كما هي ولا نصححها صامتًا، ولا نستخدم بيانات 1976 الثلاثية في أي استنتاج.",
     "handling_en": "It is reported as published, never silently corrected, and the 1976 three-point data is used in no conclusion."},
    {"title_ar": "1984 بلا أي بيانات ثلاثية",
     "title_en": "1984 has no three-point data at all",
     "detail_ar": "كل قيم الرمية الثلاثية في لوس أنجلوس 1984 صفر، بينما 1988 يسجل 15 محاولة للمباراة.",
     "detail_en": "Every three-point value at Los Angeles 1984 is zero, while 1988 records 15 attempts a game.",
     "handling_ar": "تُعامل 1984 كنسخة بلا بيانات ثلاثية لا كنسخة بلا رميات ثلاثية، ولا تُقارن بـ1988 في هذا المقياس.",
     "handling_en": "1984 is treated as an edition without three-point data, not without three-pointers, and is not compared with 1988 on that measure."},
    {"title_ar": "تغطية الإحصاءات متفاوتة بين العقود",
     "title_en": "Stat coverage is uneven across decades",
     "detail_ar": "1952-1960 بلا محاولات تصويب ولا متابعات؛ 1964-1968 بلا متابعات ولا تمريرات؛ 1972 بلا محاولات تصويب؛ 1996 بلا بلوكات؛ 1984 بلا متابعات هجومية.",
     "detail_en": "1952-1960 have no shooting attempts or rebounds; 1964-1968 no rebounds or assists; 1972 no shooting attempts; 1996 no blocks; 1984 no offensive rebounds.",
     "handling_ar": "كل جدول وكل رسم يظهر فراغًا حيث لا توجد بيانات، ولا يُملأ بصفر.",
     "handling_en": "Every table and chart shows a gap where data does not exist; nothing is filled with zero."},
    {"title_ar": "مجموع نقاط اللاعبين لا يطابق جدول المباريات دائمًا",
     "title_en": "Player totals do not always match the schedule",
     "detail_ar": "أمثلة: الاتحاد السوفيتي 1968 (918 نقطة في الصناديق مقابل 774 في الجدول)، والولايات المتحدة 1988 (671 مقابل 733)، والبرازيل 1952 (380 مقابل 469).",
     "detail_en": "Examples: USSR 1968 (918 box-score points against 774 in the schedule), USA 1988 (671 against 733), Brazil 1952 (380 against 469).",
     "handling_ar": "المتوسطات الرسمية تُحسب من جدول المباريات؛ وإحصاءات التصويب والمتابعات من الصناديق، مع ذكر المصدر في كل تحليل.",
     "handling_en": "Official averages come from the schedule; shooting and rebound statistics come from the box scores, with the source named in each analysis."},
    {"title_ar": "نسخة 1960 تنقصها مباراة",
     "title_en": "The 1960 edition is missing a game",
     "detail_ar": "ملف الفرق يقول 9 مباريات لكل فريق بينما الجدول يحتوي 8 فقط، ومتوسطات بعض الفرق لا تطابق الجدول.",
     "detail_en": "The team profiles claim nine games per team while the schedule holds eight, and some team averages do not match the schedule.",
     "handling_ar": "نعتمد الجدول لأنه المصدر الوحيد لنتيجة كل مباراة، ونذكر التعارض في هذا التطبيق.",
     "handling_en": "The schedule is used because it is the only per-game record; the conflict is stated here."},
    {"title_ar": "قائمة الترتيب النهائي مقطوعة في بعض النسخ",
     "title_en": "The final standings list is truncated in some editions",
     "detail_ar": "1952: ثمانية مراكز فقط من 23 فريقًا، ومصر فيها بمركز 0 أي غير مصنّفة في هذه القائمة. 2024: المراكز 5-8 غائبة من القائمة.",
     "detail_en": "1952: only eight placings for 23 teams, with Egypt listed as 0, meaning it is not in this list. 2024: placings 5-8 are absent from the list.",
     "handling_ar": "نستخدم حقل finalRanking من ملف الفرق، ونقول أين تختلف القائمتان. وفي 1952 نذكر مركز مصر التاسع مناصفة من سجل أولمبياديا: قائمة المصدر تتوقف عند الثامن، ولا يعني ذلك أنها لم تُصنّف في السجل الأولمبي.",
     "handling_en": "The finalRanking field of the team profiles is used, and where the two disagree is stated. For 1952 the joint ninth credited by Olympedia is named: the source's list stops at eighth, which does not mean Egypt was unranked in the Olympic record."},
    {"title_ar": "علامة الوقت الإضافي غير موثوقة قبل 2000",
     "title_en": "The overtime marker is unreliable before 2000",
     "detail_ar": "حقل currentPeriod يسجل Q2 لأغلب مباريات ما قبل 2000، فلا يمكن الاعتماد عليه لعدّ الوقت الإضافي.",
     "detail_en": "The currentPeriod field reads Q2 for most pre-2000 games, so it cannot be trusted to count overtime.",
     "handling_ar": "عدد المباريات الإضافية يُعرض كحد أدنى، ويُذكر ذلك في التحليل نفسه.",
     "handling_en": "The overtime count is presented as a floor, and the analysis says so."},
]

method = [
    {"ar": "النسخة: كل صف في قائمة النسخ له معرّف مسابقة واحد، والفترة من تاريخ البداية إلى النهاية كما ينشرها المصدر.",
     "en": "Edition: every row of the editions list has one competition id, and the period runs from the published start to end date."},
    {"ar": "المباراة: صف واحد لكل مباراة، والفائز هو صاحب النقاط الأعلى؛ أي تعادل يُعد خطأً في المصدر ويُبلَّغ عنه.",
     "en": "Game: one row per game, the winner has the higher score; a tie is a source error and is reported."},
    {"ar": "المنسحب: كل مباراة مجموع نقاطها 22 أو أقل تُعلَّم منسحبة، تُستبعد من متوسطات التسجيل والدقة، وتبقى في سجل الفوز والخسارة.",
     "en": "Forfeit: a game with 22 or fewer combined points is flagged, excluded from scoring and accuracy averages, and kept in the win-loss record."},
    {"ar": "نقاط الفريق في المباراة: مجموع نقاطه في المباريات الملعوبة مقسومًا على عددها.",
     "en": "Points per team per game: its points in played games divided by their number."},
    {"ar": "دقة التصويب: مجموع التصويبات الناجحة ÷ مجموع المحاولات × 100 من صناديق اللاعبين، ويشمل الثلاثيات حين تُسجل.",
     "en": "Field-goal accuracy: made ÷ attempted × 100 from the player box scores, including three-pointers where recorded."},
    {"ar": "التسديد الحقيقي: النقاط ÷ (2 × (المحاولات + 0.44 × الرميات الحرة)) × 100.",
     "en": "True shooting: points ÷ (2 × (attempts + 0.44 × free throws)) × 100."},
    {"ar": "الفارق: نقاط الفريق ناقص نقاط المنافس في كل مباراة، ثم المتوسط على المباريات الملعوبة.",
     "en": "Margin: the team's points minus the opponent's in each game, then averaged over played games."},
    {"ar": "المركز النهائي: من حقل finalRanking في ملف الفرق، ويُقارن بقائمة الترتيب النهائي ويُبلَّغ عن أي اختلاف.",
     "en": "Final placing: the finalRanking field of the team profile, cross-checked against the standings list, with any difference reported."},
    {"ar": "الفريق الأفريقي: قائمة رموز ثابتة في الكود (مصر، السنغال، المغرب، أفريقيا الوسطى، أنغولا، نيجيريا، تونس، جنوب السودان).",
     "en": "African team: a fixed code list in the code (Egypt, Senegal, Morocco, Central African Republic, Angola, Nigeria, Tunisia, South Sudan)."},
    {"ar": "معامل ارتباط بيرسون بين المركز النهائي ومعدل التسجيل، مع تنبيه أن الارتباط لا يثبت السببية.",
     "en": "Pearson correlation between final placing and scoring rate, with the reminder that correlation is not causation."},
]

licence = {
    "ar": "المصدر لا ينشر ترخيصًا مفتوحًا. توثيق حزمة hoopR (2026) يذكر أن شروط بوابة FIBA للمطورين (GDAP) تقصر استخدام الواجهة على «المستخدمين المصرح لهم» — الاتحادات والمنظمون وشركاء FIBA — وأن أي استخدام أوسع «غير مصرح به»، وأن شروط موقع fiba.basketball تنص على أنه لا يجوز نسخ أي جزء من الموقع أو إعادة توزيعه أو التلاعب به.\n\nلذلك: هذا التطبيق أداة تحليل شخصية مبنية على واجهة عامة، ويُشار إلى FIBA كمصدر لكل رقم، ولا يُعاد توزيع البيانات كمنتج مستقل. من يستخدم البيانات خارج هذا السياق عليه مراجعة شروط FIBA بنفسه. لم نستطع قراءة صفحة الشروط نفسها من بيئة التنزيل، فالاقتباس أعلاه منقول عن توثيق hoopR لا عن الصفحة.",
    "en": "The source publishes no open licence. The hoopR documentation (2026) records that FIBA's GDAP developer-portal terms limit API use to 'Authorized Users' — federations, organisers and FIBA partners — and that any broader use 'is not authorised', and that the fiba.basketball site terms state no portion of the site may be duplicated, redistributed or manipulated.\n\nTherefore: this app is a personal analysis tool built on a public API, it credits FIBA as the source of every figure, and it does not redistribute the data as a standalone product. Anyone using the data outside that context should check FIBA's terms themselves. The terms page itself could not be read from the download environment, so the wording above is quoted from the hoopR documentation, not from the page.",
}

verify = [
    {"ar": "سكربت تحقق مستقل (verify/verify_independent.py) لا يشترك في أي كود مع التطبيق: يقرأ ملفات JSON الخام ويعيد حساب 30 رقمًا، ثم يقرأ الأرقام المطبوعة فعليًا في الصفحة عبر Chrome بلا واجهة ويقارن.",
     "en": "An independent script (verify/verify_independent.py) sharing no code with the app reads the raw JSON, recomputes 30 figures, then reads the figures actually printed on the page in headless Chrome and compares."},
    {"ar": "اختبار ذاتي (verify/selftest.js) ينقر كل شاشة وكل عنصر تحكم وكل تحليل في اللغتين ويسجل أي خطأ JavaScript.",
     "en": "A self-test (verify/selftest.js) clicks every screen, every control and every analysis in both languages and records any JavaScript error."},
    {"ar": "لقطات الشاشة في مجلد screenshots هي صور حقيقية من Chrome، وقد روجعت بالعين وصُحّح ما ظهر فيها.",
     "en": "The screenshots in the screenshots folder are real Chrome captures, reviewed by eye, and what looked wrong was fixed."},
    {"ar": "الملفات المرفوعة إلى Drive أُعيد تنزيلها ومقارنة بصمات sha256 بنسخ الاختبار.",
     "en": "The files uploaded to Drive were downloaded again and their sha256 compared with the tested copies."},
]

payload = {
    "editions": app_data["editions"],
    "teams": teams,
    "games": games,
    "analyses": analyses,
    "medals": app_data["medals"],
    "counts": app_data["counts"],
    "section_ar": {"egypt": "مصر", "africa": "أفريقيا", "editions": "النسخ الأولمبية",
                   "teams": "الفرق والأبطال", "records": "السجلات", "compare": "مقارنات"},
    "section_en": {"egypt": "Egypt", "africa": "Africa", "editions": "Tournaments",
                   "teams": "Teams and champions", "records": "Records", "compare": "Comparisons"},
    "sources": sources,
    "problems": problems,
    "method": method,
    "licence": licence,
    "verify": verify,
}


def read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as fh:
        return fh.read()


html = read("index.template.html")
html = html.replace("{{CSS}}", read("styles.css"))
html = html.replace("{{DATA}}", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
html = html.replace("{{CHARTS}}", read("charts.js"))
html = html.replace("{{EXPLAIN}}", read("explain.js"))
html = html.replace("{{APP}}", read("app.js"))
html = html.replace("{{APP2}}", read("app2.js"))

out = os.path.join(APP, "index.html")
with open(out, "w", encoding="utf-8") as fh:
    fh.write(html)

# hard checks: the page must be self-contained
bad = re.findall(r'(src\s*=\s*"https?://|@import|fetch\(|XMLHttpRequest|https?://[^"\s]+\.(?:js|css))', html)
print("index.html: %d bytes, analyses %d, teams %d, games %d, external refs %d"
      % (len(html.encode("utf-8")), len(analyses), len(teams), len(games), len(bad)))
if bad:
    print("EXTERNAL REFERENCE FOUND:", bad[:5])
