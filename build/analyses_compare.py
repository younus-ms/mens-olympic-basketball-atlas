#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyses_compare.py -- section 6, the comparisons that need two sides."""
import statistics

from analyses_core import (add, f1, f0, signed, sign_word, TEAM_AR, ARABIC_EDITION,
                           ENGLISH_EDITION, GAMES, TEAMS, EDS, MEDALS, OUT)

EGY = [t for t in TEAMS if t["egypt"]]
AF = [t for t in TEAMS if t["africa"] and not t["egypt"]]
WLD = [t for t in TEAMS if not t["africa"]]


def mean(vals):
    vals = [v for v in vals if v is not None]
    return statistics.mean(vals) if vals else None


egy_ppg = mean([t["ppg_for_comp"] for t in EGY])
af_ppg = mean([t["ppg_for_comp"] for t in AF])
wld_ppg = mean([t["ppg_for_comp"] for t in WLD])
egy_opp = mean([t["ppg_against_comp"] for t in EGY])
af_opp = mean([t["ppg_against_comp"] for t in AF])
wld_opp = mean([t["ppg_against_comp"] for t in WLD])

add("compare",
    "مصر مقابل بقية أفريقيا: %s نقطة مقابل %s" % (f1(egy_ppg), f1(af_ppg)),
    "Egypt against the rest of Africa: %s points against %s" % (f1(egy_ppg), f1(af_ppg)),
    "متوسط النقاط المسجلة للمباراة", "mean points scored per game",
    "مصر مقابل أنغولا والسنغال ونيجيريا وغيرها", "Egypt against Angola, Senegal, Nigeria and the rest", 2024,
    [("مصر", "Egypt", f1(egy_ppg), "نقطة", "pts"),
     ("بقية أفريقيا", "rest of Africa", f1(af_ppg), "نقطة", "pts"),
     ("الفارق", "gap", "%+.1f" % (egy_ppg - af_ppg), "نقطة", "pts")],
    "%s − %s = %+.1f" % (f1(egy_ppg), f1(af_ppg), egy_ppg - af_ppg),
    "%s − %s = %+.1f" % (f1(egy_ppg), f1(af_ppg), egy_ppg - af_ppg),
    "متوسط بسيط لكل فريق-نسخة، فمصر بخمس مشاركات تزن خمس مرات، والسنغال بثلاث مشاركات ثلاث مرات.",
    "A simple mean over team-editions: Egypt's five entries weigh five times, Senegal's three weigh three.",
    "تسجل مصر %s نقطة للمباراة، أي %s من متوسط بقية الفرق الأفريقية (%s)."
    % (f1(egy_ppg), sign_word(egy_ppg - af_ppg, "ar"), f1(af_ppg)),
    "Egypt scores %s points a game, %s than the rest of Africa's %s."
    % (f1(egy_ppg), sign_word(egy_ppg - af_ppg, "en"), f1(af_ppg)),
    chart={"type": "egy_vs_africa"})

add("compare",
    "مصر مقابل العالم: %s نقطة مسجلة و%s مستقبلة" % (f1(egy_ppg), f1(egy_opp)),
    "Egypt against the world: %s scored, %s conceded" % (f1(egy_ppg), f1(egy_opp)),
    "متوسط النقاط في مباريات مصر", "mean points in Egypt's games",
    "مصر مقابل كل الفرق غير الأفريقية", "Egypt against every non-African team", 2024,
    [("مصر تسجل", "Egypt scores", f1(egy_ppg), "نقطة", "pts"),
     ("مصر تستقبل", "Egypt concedes", f1(egy_opp), "نقطة", "pts"),
     ("العالم يسجل", "the world scores", f1(wld_ppg), "نقطة", "pts"),
     ("العالم يستقبل", "the world concedes", f1(wld_opp), "نقطة", "pts")],
    "%s − %s = %+.1f" % (f1(egy_ppg), f1(egy_opp), egy_ppg - egy_opp),
    "%s − %s = %+.1f" % (f1(egy_ppg), f1(egy_opp), egy_ppg - egy_opp),
    "المقارنة بين متوسط تسجيل مصر ومتوسط استقبالها في مبارياتها الملعوبة نفسها.",
    "The comparison is between Egypt's own scoring and conceding averages in the same played games.",
    "فارق مصر %s نقطة للمباراة، مقابل %s نقطة للعالم: الفجوة الحقيقية %s نقطة."
    % ("%+.1f" % (egy_ppg - egy_opp), "%+.1f" % (wld_ppg - wld_opp),
       f1(abs((wld_ppg - wld_opp) - (egy_ppg - egy_opp)))),
    "Egypt's net is %s a game against the world's %s, a real gap of %s points."
    % ("%+.1f" % (egy_ppg - egy_opp), "%+.1f" % (wld_ppg - wld_opp),
       f1(abs((wld_ppg - wld_opp) - (egy_ppg - egy_opp)))),
    chart={"type": "egy_vs_world"})

# Africa vs the world inside the same editions (matched comparison)
matched = []
for season in sorted(EDS):
    af = [t for t in TEAMS if t["season"] == season and t["africa"]]
    ot = [t for t in TEAMS if t["season"] == season and not t["africa"]]
    if af and ot:
        a = mean([t["ppg_for_comp"] for t in af])
        b = mean([t["ppg_for_comp"] for t in ot])
        matched.append((season, a, b, a - b))
avg_gap = mean([m[3] for m in matched])
add("compare",
    "أفريقيا داخل نفس النسخ: فارق %s نقطة عن بقية العالم" % f1(avg_gap),
    "Africa within the same editions: %s points behind the rest" % f1(avg_gap),
    "فرق النقاط بين الفرق الأفريقية وغيرها في النسخة نفسها", "point gap to non-African teams in the same edition",
    "— %d نسخة" % len(matched), "— %d editions" % len(matched), 2024,
    [("%d" % s, str(s), "%+.1f" % d, "نقطة", "pts") for s, a, b, d in matched],
    "(%s) ÷ %d = %s" % (" + ".join(signed(round(d)) for s, a, b, d in matched), len(matched), f1(avg_gap)),
    "(%s) ÷ %d = %s" % (" + ".join(signed(round(d)) for s, a, b, d in matched), len(matched), f1(avg_gap)),
    "المقارنة داخل النسخة نفسها تعزل تغيّر قواعد اللعب بين العقود، لأن كل فريقين يقاسان في الظروف نفسها.",
    "Comparing inside one edition removes rule changes across decades, because both sides are measured in the same conditions.",
    "تسجل الفرق الأفريقية أقل من بقية العالم بـ%s نقطة للمباراة في المتوسط، والفارق في 2024 هو %s نقطة."
    % (f1(abs(avg_gap)), f1(abs([m[3] for m in matched if m[0] == 2024][0]))),
    "African teams score %s points fewer than the rest of the field on average, and %s fewer in 2024."
    % (f1(abs(avg_gap)), f1(abs([m[3] for m in matched if m[0] == 2024][0]))),
    chart={"type": "africa_gap"})

# 1992 vs 2024
a92, a24 = EDS[1992], EDS[2024]
add("compare",
    "برشلونة 1992 مقابل باريس 2024: %s مقابل %s نقطة" % (f1(a92["ppg_team"]), f1(a24["ppg_team"])),
    "Barcelona 1992 against Paris 2024: %s against %s points" % (f1(a92["ppg_team"]), f1(a24["ppg_team"])),
    "مقاييس اللعب في نسختين", "playing measures in two editions",
    "— 1992 و2024", "— 1992 and 2024", 2024,
    [("نقاط/فريق/مباراة", "points per team per game", "%s → %s" % (f1(a92["ppg_team"]), f1(a24["ppg_team"])), "", ""),
     ("محاولات ثلاثية", "three-point attempts", "%s → %s" % (f1(a92["tpa_pg"]), f1(a24["tpa_pg"])), "لكل مباراة", "per game"),
     ("دقة التصويب", "field-goal accuracy", "%s%% → %s%%" % (f1(a92["fg_pct"]), f1(a24["fg_pct"])), "", ""),
     ("متوسط الفارق", "average margin", "%s → %s" % (f1(a92["margin_mean"]), f1(a24["margin_mean"])), "نقطة", "pts")],
    "%s − %s = %+.1f نقطة" % (f1(a24["ppg_team"]), f1(a92["ppg_team"]), a24["ppg_team"] - a92["ppg_team"]),
    "%s − %s = %+.1f points" % (f1(a24["ppg_team"]), f1(a92["ppg_team"]), a24["ppg_team"] - a92["ppg_team"]),
    "المقارنة بين نسختين بنظام 12 فريقًا وعدد مباريات مختلف، فالمتوسطات لكل فريق وليس إجماليات.",
    "Both editions use 12 teams but a different number of games, so the comparison uses per-team averages.",
    "زادت المحاولات الثلاثية %s%% بينما تغيّر متوسط النقاط %s نقطة فقط: السلوك تغيّر أكثر من الناتج."
    % (f1(100.0 * (a24["tpa_pg"] - a92["tpa_pg"]) / a92["tpa_pg"]), f1(a24["ppg_team"] - a92["ppg_team"])),
    "Three-point attempts rose %s%% while scoring moved only %s points: behaviour changed more than output."
    % (f1(100.0 * (a24["tpa_pg"] - a92["tpa_pg"]) / a92["tpa_pg"]), f1(a24["ppg_team"] - a92["ppg_team"])),
    chart={"type": "compare_editions", "a": 1992, "b": 2024})

# USA vs field
usa = [t for t in TEAMS if t["code"] == "USA"]
usa_g = sum(t["games"] for t in usa)
usa_w = sum(t["wins"] for t in usa)
usa_ppg = sum(t["pts_for"] for t in usa) / usa_g
usa_opp = sum(t["pts_against"] for t in usa) / usa_g
add("compare",
    "الولايات المتحدة مقابل البطولة: %s نقطة مقابل %s" % (f1(usa_ppg), f1(wld_ppg)),
    "The United States against the field: %s points against %s" % (f1(usa_ppg), f1(wld_ppg)),
    "متوسط التسجيل ونسبة الفوز", "scoring average and win share",
    "الولايات المتحدة — كل النسخ", "United States — all editions", 2024,
    [("نقاط/مباراة", "points per game", f1(usa_ppg), "نقطة", "pts"),
     ("نسبة الفوز", "win share", f1(100.0 * usa_w / usa_g), "%", "%"),
     ("فارق/مباراة", "margin per game", "%+.1f" % (usa_ppg - usa_opp), "نقطة", "pts"),
     ("مباريات", "games", usa_g, "مباراة", "games")],
    "%d ÷ %d × 100 = %s%%" % (usa_w, usa_g, f1(100.0 * usa_w / usa_g)),
    "%d ÷ %d × 100 = %s%%" % (usa_w, usa_g, f1(100.0 * usa_w / usa_g)),
    "الولايات المتحدة لعبت كل النسخ في الأرشيف (19 نسخة) ولم تغب إلا في 1980.",
    "The United States appear in every edition of this archive (19); the only absence is 1980.",
    "فازت الولايات المتحدة في %s%% من %d مباراة بفارق %s نقطة، أي %s نقطة أكثر من متوسط العالم."
    % (f1(100.0 * usa_w / usa_g), usa_g, f1(usa_ppg - usa_opp), f1(usa_ppg - wld_ppg)),
    "The United States won %s%% of %d games by %s points, %s more than the field averages."
    % (f1(100.0 * usa_w / usa_g), usa_g, f1(usa_ppg - usa_opp), f1(usa_ppg - wld_ppg)),
    "غياب 1980 لم يكن رياضيًا (مقاطعة أولمبياد موسكو) ولم يظهر في الأرشيف كخسارة.",
    "The 1980 absence was political (the Moscow boycott) and does not appear in the archive as a loss.")

# Egypt 1984 vs 1988
e84 = next(t for t in EGY if t["season"] == 1984)
e88 = next(t for t in EGY if t["season"] == 1988)
add("compare",
    "مصر 1984 مقابل 1988: %s%% تصويب مقابل %s%%" % (f1(e84["fg_pct"]), f1(e88["fg_pct"])),
    "Egypt 1984 against 1988: %s%% shooting against %s%%" % (f1(e84["fg_pct"]), f1(e88["fg_pct"])),
    "تطوّر أداء مصر بين نسختين متتاليتين", "Egypt's change between two consecutive editions",
    "مصر — 1984 و1988", "Egypt — 1984 and 1988", 1988,
    [("نقاط/مباراة", "points per game", "%s → %s" % (f1(e84["ppg_for_comp"]), f1(e88["ppg_for_comp"])), "", ""),
     ("دقة التصويب", "field-goal accuracy", "%s%% → %s%%" % (f1(e84["fg_pct"]), f1(e88["fg_pct"])), "", ""),
     ("رميات ثلاثية/مباراة", "three-point attempts per game", "%s → %s" % (f1(e84["tpa_pg"]), f1(e88["tpa_pg"])), "", ""),
     ("المركز", "placing", "%s → %s" % (e84["final_rank"], e88["final_rank"]), "", "")],
    "%s − %s = %+.1f نقطة" % (f1(e88["ppg_for_comp"]), f1(e84["ppg_for_comp"]), e88["ppg_for_comp"] - e84["ppg_for_comp"]),
    "%s − %s = %+.1f points" % (f1(e88["ppg_for_comp"]), f1(e84["ppg_for_comp"]), e88["ppg_for_comp"] - e84["ppg_for_comp"]),
    "1984 لا تسجل أي رمية ثلاثية في المصدر، لذا لا يمكن عزو تغيّر 1988 إلى القوس وحده.",
    "1984 records no three-point attempts at all in the source, so the 1988 change cannot be credited to the arc alone.",
    "بقي المركز 12 في النسختين، وتحسّن التسجيل %s نقطة بينما تحسّنت الدقة %s نقطة مئوية."
    % (f1(e88["ppg_for_comp"] - e84["ppg_for_comp"]), f1(e88["fg_pct"] - e84["fg_pct"])),
    "The placing stayed 12th in both, while scoring improved %s points and accuracy %s percentage points."
    % (f1(e88["ppg_for_comp"] - e84["ppg_for_comp"]), f1(e88["fg_pct"] - e84["fg_pct"])),
    "بيانات 1984 الثلاثية مفقودة في المصدر (كل القيم صفر)، و1988 أول نسخة بها أرقام ثلاثية حقيقية لمصر.",
    "The source has no 1984 three-point data (all zeros); 1988 is the first edition with real three-point numbers for Egypt.",
    chart={"type": "compare_teams", "a": "EGY", "b": "EGY", "season_a": 1984, "season_b": 1988})

# SSD 2024 vs ANG 1992
ssd = next(t for t in TEAMS if t["code"] == "SSD" and t["season"] == 2024)
ang = next(t for t in TEAMS if t["code"] == "ANG" and t["season"] == 1992)
add("compare",
    "جنوب السودان 2024 مقابل أنغولا 1992: أفضل مشاركتين أفريقيتين",
    "South Sudan 2024 against Angola 1992: Africa's two best entries",
    "مقارنة بين أفضل فريقين أفريقيين في الأرشيف", "the two best African entries compared",
    "جنوب السودان 2024 وأنغولا 1992", "South Sudan 2024 and Angola 1992", 2024,
    [("المركز", "placing", "%d مقابل %d" % (ssd["final_rank"], ang["final_rank"]), "", ""),
     ("فوز/خسارة", "wins/losses", "%d-%d مقابل %d-%d" % (ssd["wins"], ssd["losses"], ang["wins"], ang["losses"]), "", ""),
     ("نقاط/مباراة", "points per game", "%s مقابل %s" % (f1(ssd["ppg_for_comp"]), f1(ang["ppg_for_comp"])), "", ""),
     ("فارق/مباراة", "margin per game", "%s مقابل %s" % ("%+.1f" % ssd["margin_comp"], "%+.1f" % ang["margin_comp"]), "", "")],
    "%d − %d = %d مركزًا" % (ang["final_rank"], ssd["final_rank"], ang["final_rank"] - ssd["final_rank"]),
    "%d − %d = %d places" % (ang["final_rank"], ssd["final_rank"], ang["final_rank"] - ssd["final_rank"]),
    "النسختان تفصل بينهما 32 سنة ونظاما لعب مختلفان، فالمقارنة توضيحية وليست حكمًا على من هو الأفضل.",
    "Thirty-two years and two competition formats separate them, so this compares records, not quality.",
    "جنوب السودان 2024 تقدمت مركزًا واحدًا على أنغولا 1992 (%d مقابل %d)، مع فارق نقاط %s مقابل %s."
    % (ssd["final_rank"], ang["final_rank"], "%+.1f" % ssd["margin_comp"], "%+.1f" % ang["margin_comp"]),
    "South Sudan 2024 finished one place above Angola 1992 (%d against %d), with margins of %s against %s."
    % (ssd["final_rank"], ang["final_rank"], "%+.1f" % ssd["margin_comp"], "%+.1f" % ang["margin_comp"]),
    chart={"type": "compare_africa"})

# 1952 vs 2024
a52 = EDS[1952]
add("compare",
    "1952 مقابل 2024: %d فريقًا بمعدل %s نقطة مقابل %d فريقًا بمعدل %s"
    % (a52["teams"], f1(a52["ppg_team"]), a24["teams"], f1(a24["ppg_team"])),
    "1952 against 2024: %d teams at %s points against %d teams at %s"
    % (a52["teams"], f1(a52["ppg_team"]), a24["teams"], f1(a24["ppg_team"])),
    "تغيّر شكل البطولة ومعدل التسجيل", "change in field size and scoring rate",
    "— 1952 و2024", "— 1952 and 2024", 2024,
    [("فرق", "teams", "%d → %d" % (a52["teams"], a24["teams"]), "", ""),
     ("مباريات", "games", "%d → %d" % (a52["games"], a24["games"]), "", ""),
     ("نقاط/فريق/مباراة", "points per team per game", "%s → %s" % (f1(a52["ppg_team"]), f1(a24["ppg_team"])), "", ""),
     ("دقة التصويب", "field-goal accuracy", "غير مسجلة → %s%%" % f1(a24["fg_pct"]), "", "")],
    "%s − %s = %+.1f نقطة" % (f1(a24["ppg_team"]), f1(a52["ppg_team"]), a24["ppg_team"] - a52["ppg_team"]),
    "%s − %s = %+.1f points" % (f1(a24["ppg_team"]), f1(a52["ppg_team"]), a24["ppg_team"] - a52["ppg_team"]),
    "1952 لا تسجل محاولات تصويب ولا متابعات، فالمقارنة ممكنة على النقاط فقط.",
    "1952 records neither attempts nor rebounds, so only scoring can be compared.",
    "زاد معدل التسجيل %s نقطة بينما تقلّص عدد الفرق من %d إلى %d."
    % (f1(a24["ppg_team"] - a52["ppg_team"]), a52["teams"], a24["teams"]),
    "Scoring rose %s points while the field shrank from %d teams to %d."
    % (f1(a24["ppg_team"] - a52["ppg_team"]), a52["teams"], a24["teams"]))

# Egypt's strength of schedule
sos = []
for t in EGY:
    ranks = []
    for g in GAMES:
        if g["season"] != t["season"] or g.get("forfeit"):
            continue
        if "EGY" not in (g["team_a"], g["team_b"]):
            continue
        opp = g["team_b"] if g["team_a"] == "EGY" else g["team_a"]
        r = next((x["final_rank"] for x in TEAMS if x["season"] == g["season"] and x["code"] == opp), None)
        if r:
            ranks.append(r)
    if ranks:
        sos.append((t["season"], statistics.mean(ranks), len(ranks)))
sos_mean = mean([s[1] for s in sos])
add("compare",
    "قوة جدول مصر: متوسط مركز منافسيها %s" % f1(sos_mean),
    "Egypt's strength of schedule: opponents averaged placing %s" % f1(sos_mean),
    "متوسط المركز النهائي لمنافسي مصر", "mean final placing of Egypt's opponents",
    "مصر — كل مشاركاتها", "Egypt — every appearance", 1988,
    [("%d" % s, str(s), f1(m), "متوسط مركز %d منافس" % n, "mean rank of %d opponents" % n) for s, m, n in sos],
    "(%s) ÷ %d = %s" % (" + ".join(f1(s[1]) for s in sos), len(sos), f1(sos_mean)),
    "(%s) ÷ %d = %s" % (" + ".join(f1(s[1]) for s in sos), len(sos), f1(sos_mean)),
    "متوسط المراكز يُحسب على مباريات مصر الملعوبة فقط، والمركز 1 يعني منافسًا أقوى.",
    "The mean uses only games Egypt actually played, and a lower number means a stronger opponent.",
    "واجهت مصر منافسين متوسط مركزهم %s، أي فرق من النصف الأعلى من الجدول في معظم الأحيان."
    % f1(sos_mean),
    "Egypt's opponents averaged placing %s, which means mostly teams from the upper half of the table."
    % f1(sos_mean),
    chart={"type": "sos"})

# Africa best vs worst edition
af_eds = []
for season in sorted(EDS):
    af = [t for t in TEAMS if t["season"] == season and t["africa"]]
    if af:
        af_eds.append((season, mean([t["ppg_for_comp"] for t in af]),
                       mean([t["ppg_against_comp"] for t in af])))
best_af = max(af_eds, key=lambda x: x[1] - x[2])
worst_af = min(af_eds, key=lambda x: x[1] - x[2])
add("compare",
    "أفضل نسخة أفريقية: %s بفارق %s، وأسوأها %s بفارق %s"
    % (best_af[0], "%+.1f" % (best_af[1] - best_af[2]), worst_af[0], "%+.1f" % (worst_af[1] - worst_af[2])),
    "Africa's best edition is %s at %s, its worst %s at %s"
    % (best_af[0], "%+.1f" % (best_af[1] - best_af[2]), worst_af[0], "%+.1f" % (worst_af[1] - worst_af[2])),
    "فارق النقاط للفرق الأفريقية في كل نسخة", "African teams' point difference per edition",
    "— %d نسخة فيها فريق أفريقي" % len(af_eds), "— %d editions with an African team" % len(af_eds), 2024,
    [("%d" % s, str(s), "%+.1f" % (f - a), "نقطة", "pts") for s, f, a in af_eds],
    "%s − %s = %+.1f" % (f1(best_af[1]), f1(best_af[2]), best_af[1] - best_af[2]),
    "%s − %s = %+.1f" % (f1(best_af[1]), f1(best_af[2]), best_af[1] - best_af[2]),
    "الفارق متوسط لكل فريق أفريقي في النسخة، فنسخة بفريق واحد تزن كنسخة بثلاثة فرق.",
    "The difference is the mean across the edition's African teams, so an edition with one team weighs like one with three.",
    "أفضل فارق أفريقي %s نقطة في %d، وأسوأه %s نقطة في %d."
    % ("%+.1f" % (best_af[1] - best_af[2]), best_af[0], "%+.1f" % (worst_af[1] - worst_af[2]), worst_af[0]),
    "Africa's best differential is %s in %d and its worst %s in %d."
    % ("%+.1f" % (best_af[1] - best_af[2]), best_af[0], "%+.1f" % (worst_af[1] - worst_af[2]), worst_af[0]),
    chart={"type": "africa_editions"})

print("compare appended: %d" % len(OUT))
