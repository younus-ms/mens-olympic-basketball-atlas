#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyses_more.py -- the closing block: Africa detail and the remaining single-game records."""
import statistics

from analyses_core import (add, f1, f0, signed, sign_word, TEAM_AR, ARABIC_EDITION,
                           ENGLISH_EDITION, GAMES, TEAMS, EDS, OUT)

COMP = [g for g in GAMES if not g.get("forfeit") and g.get("total")]
AF = [t for t in TEAMS if t["africa"]]

# 1. Africa's shooting accuracy edition by edition
rows = []
for season in sorted(EDS):
    af = [t for t in TEAMS if t["season"] == season and t["africa"] and t.get("fg_pct")]
    if af:
        rows.append((season, statistics.mean([t["fg_pct"] for t in af]),
                     statistics.mean([t["fg_pct"] for t in TEAMS
                                      if t["season"] == season and t.get("fg_pct") and not t["africa"]])))
add("africa",
    "دقة تصويب الفرق الأفريقية: %s%% مقابل %s%% للعالم في 2024"
    % (f1([r for r in rows if r[0] == 2024][0][1]), f1([r for r in rows if r[0] == 2024][0][2])),
    "African shooting accuracy: %s%% against the world's %s%% in 2024"
    % (f1([r for r in rows if r[0] == 2024][0][1]), f1([r for r in rows if r[0] == 2024][0][2])),
    "نسبة التصويب من الملعب", "field-goal percentage",
    "أفريقيا — كل النسخ", "Africa — all editions", 2024,
    [("%d" % s, str(s), "%s / %s" % (f1(a), f1(b)), "أفريقيا / العالم", "Africa / world") for s, a, b in rows],
    "%s%% − %s%% = %+.1f نقطة مئوية"
    % (f1([r for r in rows if r[0] == 2024][0][1]), f1([r for r in rows if r[0] == 2024][0][2]),
       [r for r in rows if r[0] == 2024][0][1] - [r for r in rows if r[0] == 2024][0][2]),
    "%s%% − %s%% = %+.1f percentage points"
    % (f1([r for r in rows if r[0] == 2024][0][1]), f1([r for r in rows if r[0] == 2024][0][2]),
       [r for r in rows if r[0] == 2024][0][1] - [r for r in rows if r[0] == 2024][0][2]),
    "الدقة محسوبة من إجماليات صناديق الفرق، لا من متوسط نسب اللاعبين.",
    "Accuracy comes from the teams' box-score totals, not from averaging player rates.",
    "دقة الفرق الأفريقية في 2024 %s%% مقابل %s%% لبقية الفرق، أي %s نقطة مئوية."
    % (f1([r for r in rows if r[0] == 2024][0][1]), f1([r for r in rows if r[0] == 2024][0][2]),
       f1(abs([r for r in rows if r[0] == 2024][0][1] - [r for r in rows if r[0] == 2024][0][2]))),
    "In 2024 African teams shot %s%% against %s%% for everyone else."
    % (f1([r for r in rows if r[0] == 2024][0][1]), f1([r for r in rows if r[0] == 2024][0][2])),
    chart={"type": "africa_fg"})

# 2. Angola's streak
ang = sorted([t["season"] for t in TEAMS if t["code"] == "ANG"])
add("africa",
    "أنغولا: %d نسخ متتالية من 1992 إلى 2008" % len(ang),
    "Angola: %d consecutive editions from 1992 to 2008" % len(ang),
    "أطول سلسلة مشاركات أفريقية", "the longest African run of appearances",
    "أنغولا — 1992 إلى 2008", "Angola — 1992 to 2008", 2008,
    [("نسخ", "editions", len(ang), "نسخة", "editions"),
     ("أول نسخة", "first edition", ang[0], "", ""),
     ("آخر نسخة", "last edition", ang[-1], "", ""),
     ("فوز واحد فقط", "only wins", sum(t["wins"] for t in TEAMS if t["code"] == "ANG"), "مباراة", "games")],
    "%d − %d = %d سنوات بين أول وآخر نسخة" % (ang[-1], ang[0], ang[-1] - ang[0]),
    "%d − %d = %d years between first and last" % (ang[-1], ang[0], ang[-1] - ang[0]),
    "النسخ الأولمبية كل أربع سنوات، فخمس نسخ متتالية تعني حضورًا كاملًا في 16 سنة.",
    "Olympic tournaments come every four years, so five consecutive editions means 16 years of uninterrupted presence.",
    "لعبت أنغولا %d نسخ متتالية وفازت في %d مباراة فقط من %d."
    % (len(ang), sum(t["wins"] for t in TEAMS if t["code"] == "ANG"),
       sum(t["games"] for t in TEAMS if t["code"] == "ANG")),
    "Angola played %d consecutive editions and won only %d of %d games."
    % (len(ang), sum(t["wins"] for t in TEAMS if t["code"] == "ANG"),
       sum(t["games"] for t in TEAMS if t["code"] == "ANG")),
    chart={"type": "angola"})

# 3. Africa's trend of points per game
tr = []
for season in sorted(EDS):
    af = [t for t in TEAMS if t["season"] == season and t["africa"] and t["ppg_for_comp"]]
    if af:
        tr.append((season, statistics.mean([t["ppg_for_comp"] for t in af])))
add("africa",
    "تسجيل أفريقيا عبر النسخ: من %s إلى %s نقطة" % (f1(tr[0][1]), f1(tr[-1][1])),
    "Africa's scoring across editions: from %s to %s points" % (f1(tr[0][1]), f1(tr[-1][1])),
    "متوسط نقاط الفرق الأفريقية للمباراة", "mean African points per game",
    "أفريقيا — %d نسخة" % len(tr), "Africa — %d editions" % len(tr), 2024,
    [("%d" % s, str(s), f1(v), "نقطة", "pts") for s, v in tr],
    "%s − %s = %+.1f نقطة" % (f1(tr[-1][1]), f1(tr[0][1]), tr[-1][1] - tr[0][1]),
    "%s − %s = %+.1f points" % (f1(tr[-1][1]), f1(tr[0][1]), tr[-1][1] - tr[0][1]),
    "المتوسط بسيط داخل النسخة، فلا تتفوق نسخة بثلاثة فرق على نسخة بفريق واحد.",
    "The mean is simple within each edition, so an edition with three teams does not outvote one with a single team.",
    "ارتفع تسجيل الفرق الأفريقية %s نقطة بين أول وآخر نسخة فيها فريق أفريقي."
    % f1(tr[-1][1] - tr[0][1]),
    "African scoring rose %s points between the first and last edition with an African team."
    % f1(tr[-1][1] - tr[0][1]),
    chart={"type": "africa_trend"})

# 4. African teams against top-four opponents
top4_games = []
for g in COMP:
    for code in (g["team_a"], g["team_b"]):
        if code not in {t["code"] for t in AF}:
            continue
        opp = g["team_b"] if g["team_a"] == code else g["team_a"]
        r = next((t["final_rank"] for t in TEAMS if t["season"] == g["season"] and t["code"] == opp), None)
        if r and r <= 4:
            f, a, _ = (g["score_a"], g["score_b"], opp) if g["team_a"] == code else (g["score_b"], g["score_a"], opp)
            top4_games.append((g["season"], code, f, a))
w = sum(1 for x in top4_games if x[2] > x[3])
add("africa",
    "أفريقيا أمام الأربعة الكبار: %d فوز من %d مباراة" % (w, len(top4_games)),
    "Africa against the top four: %d wins from %d games" % (w, len(top4_games)),
    "نتائج الفرق الأفريقية أمام فرق المراكز 1-4", "African results against teams placed 1-4",
    "أفريقيا — كل النسخ", "Africa — all editions", 2024,
    [("مباريات", "games", len(top4_games), "مباراة", "games"),
     ("انتصارات", "wins", w, "مباراة", "games"),
     ("متوسط الفارق", "mean margin", "%+.1f" % statistics.mean([x[2] - x[3] for x in top4_games]), "نقطة", "pts"),
     ("نسبة الفوز", "win share", f1(100.0 * w / len(top4_games)), "%", "%")],
    "%d ÷ %d × 100 = %s%%" % (w, len(top4_games), f1(100.0 * w / len(top4_games))),
    "%d ÷ %d × 100 = %s%%" % (w, len(top4_games), f1(100.0 * w / len(top4_games))),
    "المراكز 1-4 تؤخذ من الترتيب النهائي للنسخة نفسها، وليس من تصنيف عالمي لاحق.",
    "The 1-4 placings come from that edition's final standings, not from a later world ranking.",
    "فازت الفرق الأفريقية في %d من %d مباراة أمام فرق المربع الأول، بفارق %s نقطة في المتوسط."
    % (w, len(top4_games), "%+.1f" % statistics.mean([x[2] - x[3] for x in top4_games])),
    "African teams won %d of %d games against top-four sides, by an average of %s points."
    % (w, len(top4_games), "%+.1f" % statistics.mean([x[2] - x[3] for x in top4_games])),
    chart={"type": "africa_top4"})

# 5. Egypt's games against African opponents
egy_af = []
for g in COMP:
    if g["season"] and "EGY" in (g["team_a"], g["team_b"]):
        opp = g["team_b"] if g["team_a"] == "EGY" else g["team_a"]
        if opp in {t["code"] for t in AF}:
            f, a, _ = (g["score_a"], g["score_b"], opp) if g["team_a"] == "EGY" else (g["score_b"], g["score_a"], opp)
            egy_af.append((g["season"], opp, f, a))
wins_af = sum(1 for x in egy_af if x[2] > x[3])
add("africa",
    "مصر أمام الفرق الأفريقية: %d مباراة و%d فوز" % (len(egy_af), wins_af),
    "Egypt against African teams: %d games, %d wins" % (len(egy_af), wins_af),
    "سجل مصر في المباريات الأفريقية الخالصة", "Egypt's record in all-African games",
    "مصر — 1952 و1972", "Egypt — 1952 and 1972", 1972,
    [("%d ضد %s" % (s, o), "%d v %s" % (s, o), "%d-%d" % (f, a), "", "") for s, o, f, a in egy_af],
    "%d ÷ %d × 100 = %s%%" % (wins_af, len(egy_af), f1(100.0 * wins_af / len(egy_af))),
    "%d ÷ %d × 100 = %s%%" % (wins_af, len(egy_af), f1(100.0 * wins_af / len(egy_af))),
    "المباريات المنسحبة مستبعدة، ولو كانت بين فريقين أفريقيين.",
    "Forfeits are excluded, even between two African teams.",
    "لعبت مصر %d مباريات أمام فرق أفريقية وفازت في %d منها فقط." % (len(egy_af), wins_af),
    "Egypt played %d games against African opponents and won %d."
    % (len(egy_af), wins_af),
    chart={"type": "egy_africa"})

# 6. Most points by one team in a game
best_team = max(COMP, key=lambda g: max(g["score_a"], g["score_b"]))
f, a = max(best_team["score_a"], best_team["score_b"]), min(best_team["score_a"], best_team["score_b"])
who = best_team["team_a"] if best_team["score_a"] > best_team["score_b"] else best_team["team_b"]
add("records",
    "أعلى رصيد لفريق في مباراة: %s بـ%d نقطة" % (who, f),
    "Most points by one team in a game: %s with %d" % (who, f),
    "نقاط فريق واحد في مباراة", "one team's points in a game",
    "%s — %s" % (who, ARABIC_EDITION[best_team["season"]]),
    "%s — %s" % (who, ENGLISH_EDITION[best_team["season"]]), best_team["season"],
    [("النتيجة", "score", "%d-%d" % (best_team["score_a"], best_team["score_b"]), best_team["date"], best_team["date"]),
     ("الفريق", "team", who, "", ""),
     ("الفارق", "margin", f0(best_team["margin"]), "نقطة", "points")],
    "%d نقطة في 40 دقيقة = %s نقطة في الدقيقة" % (f, f1(f / 40.0)),
    "%d points in 40 minutes = %s points a minute" % (f, f1(f / 40.0)),
    "المباراة 40 دقيقة نظامية؛ الوقت الإضافي لا يُحتسب في القسمة.",
    "A game is 40 regulation minutes; overtime is not counted in the division.",
    "أعلى رصيد %d نقطة سجله %s في %s، بمعدل %s نقطة في الدقيقة."
    % (f, who, best_team["date"], f1(f / 40.0)),
    "The highest single-team total is %d by %s on %s, %s points a minute."
    % (f, who, best_team["date"], f1(f / 40.0)),
    chart={"type": "record_game", "game_id": best_team["game_id"]})

# 7. Fewest points by one team
worst_team = min(COMP, key=lambda g: min(g["score_a"], g["score_b"]))
f2 = min(worst_team["score_a"], worst_team["score_b"])
who2 = worst_team["team_a"] if worst_team["score_a"] < worst_team["score_b"] else worst_team["team_b"]
add("records",
    "أقل رصيد لفريق في مباراة: %s بـ%d نقطة" % (who2, f2),
    "Fewest points by one team in a game: %s with %d" % (who2, f2),
    "نقاط فريق واحد في مباراة", "one team's points in a game",
    "%s — %s" % (who2, ARABIC_EDITION[worst_team["season"]]),
    "%s — %s" % (who2, ENGLISH_EDITION[worst_team["season"]]), worst_team["season"],
    [("النتيجة", "score", "%d-%d" % (worst_team["score_a"], worst_team["score_b"]), worst_team["date"], worst_team["date"]),
     ("الفريق", "team", who2, "", ""),
     ("الفارق", "margin", f0(worst_team["margin"]), "نقطة", "points")],
    "%d ÷ 40 = %s نقطة في الدقيقة" % (f2, f1(f2 / 40.0)),
    "%d ÷ 40 = %s points a minute" % (f2, f1(f2 / 40.0)),
    "الحد الأدنى الملعوب فقط؛ نتائج الانسحاب 2-0 و20-0 ليست مباريات.",
    "Played games only; the 2-0 and 20-0 forfeits are not games.",
    "أقل رصيد %d نقطة سجله %s في %s، أي %s نقطة في الدقيقة."
    % (f2, who2, worst_team["date"], f1(f2 / 40.0)),
    "The lowest single-team total is %d by %s on %s, %s points a minute."
    % (f2, who2, worst_team["date"], f1(f2 / 40.0)),
    chart={"type": "record_game", "game_id": worst_team["game_id"]})

# 8. best team field-goal accuracy in a team-edition
bst = max([t for t in TEAMS if t.get("fg_pct") and t["games_comp"] >= 4], key=lambda t: t["fg_pct"])
add("teams",
    "أدق فريق في نسخة: %s في %s بنسبة %s%%" % (bst["code"], ARABIC_EDITION[bst["season"]], f1(bst["fg_pct"])),
    "The most accurate team in one edition: %s at %s, %s%%" % (bst["code"], ENGLISH_EDITION[bst["season"]], f1(bst["fg_pct"])),
    "نسبة التصويب من الملعب", "field-goal percentage",
    "%s — %s" % (TEAM_AR.get(bst["code"], bst["code"]), ARABIC_EDITION[bst["season"]]),
    "%s — %s" % (bst["code"], ENGLISH_EDITION[bst["season"]]), bst["season"],
    [("تصويبات ناجحة", "made", f0(bst["t_fgm"]), "تصويبة", "made"),
     ("محاولات", "attempted", f0(bst["t_fga"]), "تصويبة", "attempted"),
     ("الدقة", "accuracy", f1(bst["fg_pct"]), "%", "%"),
     ("مباريات", "games", bst["games_comp"], "مباراة", "games")],
    "%s ÷ %s × 100 = %s%%" % (f0(bst["t_fgm"]), f0(bst["t_fga"]), f1(bst["fg_pct"])),
    "%s ÷ %s × 100 = %s%%" % (f0(bst["t_fgm"]), f0(bst["t_fga"]), f1(bst["fg_pct"])),
    "شرط 4 مباريات على الأقل يمنع فريقًا لعب مباراة واحدة من تصدّر القائمة.",
    "A four-game minimum stops a team that played a single game from topping the list.",
    "أدق فريق في نسخة واحدة هو %s في %s بنسبة %s%%."
    % (TEAM_AR.get(bst["code"], bst["code"]), ARABIC_EDITION[bst["season"]], f1(bst["fg_pct"])),
    "The most accurate team-edition is %s at %s, shooting %s%%."
    % (bst["code"], ENGLISH_EDITION[bst["season"]], f1(bst["fg_pct"])),
    chart={"type": "fg_leaders"})

# 9. highest-scoring edition by three-point volume
tp = max(EDS.values(), key=lambda e: e["tpa_pg"] or 0)
add("records",
    "أكثر نسخة اعتمادًا على القوس: %s بـ%s محاولة ثلاثية للمباراة" % (ARABIC_EDITION[tp["season"]], f1(tp["tpa_pg"])),
    "The most arc-dependent edition: %s with %s three-point attempts a game" % (ENGLISH_EDITION[tp["season"]], f1(tp["tpa_pg"])),
    "محاولات ثلاثية لكل فريق في المباراة", "three-point attempts per team per game",
    "— %s" % ARABIC_EDITION[tp["season"]], "— %s" % ENGLISH_EDITION[tp["season"]], tp["season"],
    [("محاولات ثلاثية", "three-point attempts", f1(tp["tpa_pg"]), "لكل مباراة", "per game"),
     ("ناجحة", "made", f1(tp["tpm_pg"]), "لكل مباراة", "per game"),
     ("الدقة", "accuracy", f1(tp["tp_pct"]), "%", "%"),
     ("نقاط الفريق", "points per team", f1(tp["ppg_team"]), "نقطة", "pts")],
    "%s ÷ %s × 100 = %s%%" % (f1(tp["tpm_pg"]), f1(tp["tpa_pg"]), f1(tp["tp_pct"])),
    "%s ÷ %s × 100 = %s%%" % (f1(tp["tpm_pg"]), f1(tp["tpa_pg"]), f1(tp["tp_pct"])),
    "المحاولات لكل مباراة محسوبة من إجمالي محاولات كل الفرق مقسومًا على عدد نقاط الفريق في المباريات.",
    "Attempts per game come from all teams' attempts divided by the number of team-games.",
    "%s أعلى نسخة في المحاولات الثلاثية (%s)، وبذلك سبقت 2024 (%s) بفارق %s محاولة."
    % (ARABIC_EDITION[tp["season"]], f1(tp["tpa_pg"]), f1(EDS[2024]["tpa_pg"]),
       f1(tp["tpa_pg"] - EDS[2024]["tpa_pg"])),
    "%s leads on three-point volume (%s a game), ahead of 2024 (%s) by %s attempts."
    % (ENGLISH_EDITION[tp["season"]], f1(tp["tpa_pg"]), f1(EDS[2024]["tpa_pg"]),
       f1(tp["tpa_pg"] - EDS[2024]["tpa_pg"])))

# 10. most assists per game team-edition
ast = max([t for t in TEAMS if t.get("ast_pg") and t["games_comp"] >= 4], key=lambda t: t["ast_pg"])
add("teams",
    "أكثر فريق تمريرًا للكرة: %s في %s بـ%s تمريرة حاسمة" % (ast["code"], ARABIC_EDITION[ast["season"]], f1(ast["ast_pg"])),
    "The best ball movement: %s at %s with %s assists a game" % (ast["code"], ENGLISH_EDITION[ast["season"]], f1(ast["ast_pg"])),
    "التمريرات الحاسمة للمباراة", "assists per game",
    "%s — %s" % (TEAM_AR.get(ast["code"], ast["code"]), ARABIC_EDITION[ast["season"]]),
    "%s — %s" % (ast["code"], ENGLISH_EDITION[ast["season"]]), ast["season"],
    [("تمريرات حاسمة", "assists", f0(ast["t_ast"]), "تمريرة", "assists"),
     ("مباريات", "games", ast["games_comp"], "مباراة", "games"),
     ("لكل مباراة", "per game", f1(ast["ast_pg"]), "تمريرة", "assists"),
     ("نسبة التمرير للفقدان", "assist-to-turnover", f1(ast.get("ast_tov")), "", "")],
    "%s ÷ %d = %s" % (f0(ast["t_ast"]), ast["games_comp"], f1(ast["ast_pg"])),
    "%s ÷ %d = %s" % (f0(ast["t_ast"]), ast["games_comp"], f1(ast["ast_pg"])),
    "التمريرة الحاسمة تُسجل في صندوق المباراة حسب تقدير المسجل، وهو تقدير بشري يختلف بين النسخ.",
    "An assist is whatever the scorer recorded, a human judgement that varies between editions.",
    "%s سجل %s تمريرة حاسمة للمباراة في %s، وهي أعلى نسبة في الأرشيف."
    % (TEAM_AR.get(ast["code"], ast["code"]), f1(ast["ast_pg"]), ARABIC_EDITION[ast["season"]]),
    "%s recorded %s assists a game at %s, the highest rate in the archive."
    % (ast["code"], f1(ast["ast_pg"]), ENGLISH_EDITION[ast["season"]]),
    "تسجيل التمريرات الحاسمة غير متساوٍ بين النسخ (1988 يسجل 9.8 للمباراة مقابل 20.8 في 2024)، فالمقارنة بين العقود محدودة.",
    "Assist recording is uneven across editions (1988 records 9.8 a game against 20.8 in 2024), so cross-decade comparison is limited.",
    chart={"type": "assist_leaders"})

print("more appended: %d" % len(OUT))
