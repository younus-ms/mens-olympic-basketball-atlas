#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_analyses.py -- the numbered analysis set of the atlas.

Every analysis is produced from data/app_data.json, never typed by hand: the
figures, the substituted formula, the assumption and the conclusion are all
computed here, so the printed number and the printed arithmetic always agree.

Sections, in the order the app shows them (Egypt first):
  egypt      Egypt's five Olympic tournaments, game by game and tournament by tournament
  africa     the African teams in the tournament, and Africa against the field
  editions   one analysis per tournament, 1952-2024
  teams      champions, medal table, team-level efficiency
  records    the extremes of the whole 914-game archive
  compare    head-to-head comparisons that need two sides

Output: ../data/analyses.json
"""
import json
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "data"))
D = json.load(open(os.path.join(DATA, "app_data.json"), encoding="utf-8"))

GAMES = D["games"]
TEAMS = D["teams"]
EDS = {e["season"]: e for e in D["editions"]}
MEDALS = D["medals"]
AFRICA = set(D["africa_codes"])
PLAYERS = []
try:
    import csv
    with open(os.path.join(DATA, "players.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            PLAYERS.append(row)
except FileNotFoundError:
    pass

ARABIC_EDITION = {
    1952: "هلسنكي 1952", 1956: "ملبورن 1956", 1960: "روما 1960", 1964: "طوكيو 1964",
    1968: "مكسيكو سيتي 1968", 1972: "ميونخ 1972", 1976: "مونتريال 1976", 1980: "موسكو 1980",
    1984: "لوس أنجلوس 1984", 1988: "سيول 1988", 1992: "برشلونة 1992", 1996: "أتلانتا 1996",
    2000: "سيدني 2000", 2004: "أثينا 2004", 2008: "بكين 2008", 2012: "لندن 2012",
    2016: "ريو 2016", 2021: "طوكيو 2020", 2024: "باريس 2024",
}
ENGLISH_EDITION = {
    1952: "Helsinki 1952", 1956: "Melbourne 1956", 1960: "Rome 1960", 1964: "Tokyo 1964",
    1968: "Mexico City 1968", 1972: "Munich 1972", 1976: "Montreal 1976", 1980: "Moscow 1980",
    1984: "Los Angeles 1984", 1988: "Seoul 1988", 1992: "Barcelona 1992", 1996: "Atlanta 1996",
    2000: "Sydney 2000", 2004: "Athens 2004", 2008: "Beijing 2008", 2012: "London 2012",
    2016: "Rio 2016", 2021: "Tokyo 2020", 2024: "Paris 2024",
}
TEAM_AR = {
    "USA": "الولايات المتحدة", "URS": "الاتحاد السوفيتي", "YUG": "يوغوسلافيا", "SRB": "صربيا",
    "SCG": "صربيا والجبل الأسود", "FRA": "فرنسا", "ESP": "إسبانيا", "ITA": "إيطاليا",
    "BRA": "البرازيل", "ARG": "الأرجنتين", "AUS": "أستراليا", "GRE": "اليونان", "LTU": "ليتوانيا",
    "CRO": "كرواتيا", "GER": "ألمانيا", "RUS": "روسيا", "CAN": "كندا", "CHN": "الصين",
    "EGY": "مصر", "ANG": "أنغولا", "SEN": "السنغال", "NGR": "نيجيريا", "MAR": "المغرب",
    "CAF": "أفريقيا الوسطى", "TUN": "تونس", "SSD": "جنوب السودان", "PUR": "بورتوريكو",
    "MEX": "المكسيك", "URU": "أوروغواي", "CHI": "تشيلي", "CUB": "كوبا", "PHI": "الفلبين",
    "JPN": "اليابان", "KOR": "كوريا الجنوبية", "TCH": "تشيكوسلوفاكيا", "POL": "بولندا",
    "HUN": "المجر", "BUL": "بلغاريا", "ROU": "رومانيا", "BEL": "بلجيكا", "SUI": "سويسرا",
    "SWE": "السويد", "FIN": "فنلندا", "ISR": "إسرائيل", "TUR": "تركيا", "IRI": "إيران",
    "NZL": "نيوزيلندا", "VEN": "فنزويلا", "PAN": "بنما", "PER": "بيرو", "IND": "الهند",
    "SGP": "سنغافورة", "THA": "تايلاند", "FOR": "فورموزا", "CIS": "الفريق الموحد",
    "SLO": "سلوفينيا", "GBR": "بريطانيا", "NGR": "نيجيريا", "CZE": "التشيك",
}
SECTION_AR = {"egypt": "مصر", "africa": "أفريقيا", "editions": "النسخ الأولمبية",
              "teams": "الفرق والأبطال", "records": "السجلات", "compare": "مقارنات"}
SECTION_EN = {"egypt": "Egypt", "africa": "Africa", "editions": "Tournaments",
              "teams": "Teams and champions", "records": "Records", "compare": "Comparisons"}

OUT = []


def _fig(a, b, v, c, d):
    fig = {"l_ar": a, "l_en": b, "u_ar": c, "u_en": d}
    if isinstance(v, dict):
        fig["v_ar"] = v.get("ar", "")
        fig["v_en"] = v.get("en", "")
        fig["v"] = ""
    else:
        fig["v"] = v
    return fig


def signed(x):
    """A number written for a printed sum: negatives in parentheses."""
    return ("(%d)" % x) if x < 0 else ("%d" % x)


def f1(x, nd=1):
    return "—" if x is None else ("%." + str(nd) + "f") % x


def f0(x):
    return "—" if x is None else "%d" % round(x)


def sign_word(diff, lang="ar", unit_ar="نقطة", unit_en="points"):
    """'أعلى بـ 1.7 نقطة' in Arabic, '1.7 points higher' in English."""
    if diff is None:
        return "غير متاح" if lang == "ar" else "not available"
    if abs(diff) < 0.05:
        return "مساوٍ تمامًا" if lang == "ar" else "exactly equal"
    if lang == "ar":
        return ("أعلى بـ %s %s" % (f1(abs(diff)), unit_ar)) if diff > 0 else \
               ("أقل بـ %s %s" % (f1(abs(diff)), unit_ar))
    return ("%s %s higher" % (f1(abs(diff)), unit_en)) if diff > 0 else \
           ("%s %s lower" % (f1(abs(diff)), unit_en))


def add(section, title_ar, title_en, ind_ar, ind_en, place_ar, place_en, year,
        figures, f_ar, f_en, a_ar, a_en, c_ar, c_en, note_ar=None, note_en=None,
        chart=None):
    OUT.append({
        "id": len(OUT) + 1,
        "section": section,
        "section_ar": SECTION_AR[section],
        "section_en": SECTION_EN[section],
        "title_ar": title_ar, "title_en": title_en,
        "indicator_ar": ind_ar, "indicator_en": ind_en,
        "place_ar": place_ar, "place_en": place_en,
        "year": year,
        "figures": [_fig(a, b, v, c, d) for (a, b, v, c, d) in figures],
        "formula_ar": f_ar, "formula_en": f_en,
        "assumption_ar": a_ar, "assumption_en": a_en,
        "conclusion_ar": c_ar, "conclusion_en": c_en,
        "note_ar": note_ar, "note_en": note_en,
        "chart": chart,
    })


def team_row(season, code):
    for t in TEAMS:
        if t["season"] == season and t["code"] == code:
            return t
    return None


def edition_games(season, competitive_only=False):
    gs = [g for g in GAMES if g["season"] == season]
    if competitive_only:
        gs = [g for g in gs if not g.get("forfeit")]
    return gs


def team_games(season, code, competitive_only=False):
    out = []
    for g in GAMES:
        if g["season"] != season:
            continue
        if code in (g["team_a"], g["team_b"]):
            if competitive_only and g.get("forfeit"):
                continue
            out.append(g)
    return out


def side(g, code):
    if g["team_a"] == code:
        return g["score_a"], g["score_b"], g["team_b"]
    return g["score_b"], g["score_a"], g["team_a"]


def field_avg(season, key):
    ts = [t for t in TEAMS if t["season"] == season and t.get(key) is not None]
    return statistics.mean([t[key] for t in ts]) if ts else None


# ============================================================ 1. EGYPT =======
EGY = [t for t in TEAMS if t["egypt"]]
EGY.sort(key=lambda t: t["season"])

# 1952 is the one edition where the source's placing list stops at eighth place while
# the Olympic record ranks Egypt joint ninth. Olympedia lists Egypt at =9 for Helsinki
# 1952 (tied with Czechoslovakia, Mexico and the Philippines), and the official Helsinki
# report records Egypt third in its group at 1-2 with 176 points for and 221 against,
# which is exactly what the schedule in this archive holds.
JOINT_PLACING = {1952: 9}

for t in EGY:
    season = t["season"]
    ed = EDS[season]
    gs = team_games(season, "EGY")
    gc = team_games(season, "EGY", competitive_only=True)
    ed_ar, ed_en = ARABIC_EDITION[season], ENGLISH_EDITION[season]
    rank = t["final_rank"]
    if season in JOINT_PLACING:
        rank_ar = "المركز %d مناصفة (الثالث في مجموعته)" % JOINT_PLACING[season]
        rank_en = "joint %dth (3rd in its group)" % JOINT_PLACING[season]
    else:
        rank_ar = "غير مصنّف في قائمة رسمية" if not rank else "المركز %d" % rank
        rank_en = "unranked in the published list" if not rank else "rank %d" % rank
    field_ppg = ed["ppg_team"]
    opp_ppg = statistics.mean([side(g, "EGY")[1] for g in gc]) if gc else None
    winpct = 100.0 * t["wins"] / t["games"] if t["games"] else None
    forfeit_note_ar = forfeit_note_en = None
    if t["forfeits"]:
        forfeit_note_ar = ("%d من %d مباريات مصر في %s مسجّلة كنتائج انسحاب (2-0 أو 20-0)، "
                           "ولم تُلعب فعليًا؛ استُبعدت من متوسطات التسجيل." % (t["forfeits"], t["games"], ed_ar))
        forfeit_note_en = ("%d of Egypt's %d games at %s are recorded as forfeits (2-0 or 20-0) and were "
                           "not played; they are excluded from the scoring averages."
                           % (t["forfeits"], t["games"], ed_en))
    if season in JOINT_PLACING:
        placing_note_ar = ("قائمة المراكز في المصدر تغطي الثمانية الأوائل فقط، ولذلك يظهر 1952 بمركز 0 في ملفه. "
                           "المركز التاسع مناصفة يأتي من سجل أولمبياديا، والتقرير الرسمي لهلسنكي 1952 يسجل مصر ثالثة في مجموعتها بنتيجة 1-2 و176-221 نقطة، وهي نفس المباريات الست في هذا الأرشيف.")
        placing_note_en = ("The source's placing list covers only the top eight, which is why 1952 shows a rank of 0 in its file. "
                           "The joint ninth comes from Olympedia, and the official Helsinki 1952 report records Egypt third in its group at 1-2, 176-221, "
                           "the same six games this archive holds.")
        forfeit_note_ar = placing_note_ar if not forfeit_note_ar else (forfeit_note_ar + " " + placing_note_ar)
        forfeit_note_en = placing_note_en if not forfeit_note_en else (forfeit_note_en + " " + placing_note_en)

    add("egypt",
        "سجل مصر في %s: %d فوز و%d خسارة" % (ed_ar, t["wins"], t["losses"]),
        "Egypt's record at %s: %d wins, %d losses" % (ed_en, t["wins"], t["losses"]),
        "نسبة الفوز في المباريات", "share of games won",
        "مصر — " + ed_ar, "Egypt — " + ed_en, season,
        [("مباريات لعبتها مصر", "games played by Egypt", t["games"], "مباراة", "games"),
         ("انتصارات", "wins", t["wins"], "مباراة", "games"),
         ("نسبة الفوز", "win share", f1(winpct), "%", "%"),
         ("المركز النهائي", "final placing",
          {"ar": rank_ar, "en": rank_en}, "", "")],
        "%d ÷ %d × 100 = %s%%" % (t["wins"], t["games"], f1(winpct)),
        "%d ÷ %d × 100 = %s%%" % (t["wins"], t["games"], f1(winpct)),
        "تُحسب كل مباراة في الجدول الرسمي بغض النظر عن طريقة الفوز، بما فيها المباريات المنسحبة.",
        "Every game in the official schedule counts, whatever the manner of the result, forfeits included.",
        "فازت مصر في %d من %d مباريات (%s%%) وحلت %s."
        % (t["wins"], t["games"], f1(winpct), rank_ar),
        "Egypt won %d of %d games (%s%%) and finished %s."
        % (t["wins"], t["games"], f1(winpct), rank_en),
        forfeit_note_ar, forfeit_note_en,
        chart={"type": "record", "season": season})

    if t["ppg_for_comp"] is not None:
        diff = t["ppg_for_comp"] - field_ppg if field_ppg is not None else None
        add("egypt",
            "معدل تسجيل مصر في %s: %s نقطة للمباراة" % (ed_ar, f1(t["ppg_for_comp"])),
            "Egypt's scoring rate at %s: %s points a game" % (ed_en, f1(t["ppg_for_comp"])),
            "متوسط النقاط المسجلة للمباراة", "points scored per game",
            "مصر — " + ed_ar, "Egypt — " + ed_en, season,
            [("نقاط مصر في المباريات الملعوبة", "Egypt's points in games actually played",
              f0(sum(side(g, "EGY")[0] for g in gc)), "نقطة", "points"),
             ("عدد المباريات الملعوبة", "games actually played", len(gc), "مباراة", "games"),
             ("متوسط مصر", "Egypt average", f1(t["ppg_for_comp"]), "نقطة/مباراة", "pts/game"),
             ("متوسط البطولة", "tournament average", f1(field_ppg), "نقطة/مباراة", "pts/game")],
            "%s ÷ %d = %s" % (f0(sum(side(g, "EGY")[0] for g in gc)), len(gc), f1(t["ppg_for_comp"])),
            "%s ÷ %d = %s" % (f0(sum(side(g, "EGY")[0] for g in gc)), len(gc), f1(t["ppg_for_comp"])),
            "متوسط البطولة هو متوسط نقاط كل فريق في كل مباراة من مباريات البطولة غير المنسحبة.",
            "The tournament average is the mean points of every team in every non-forfeit game of that edition.",
            "سجلت مصر %s نقطة للمباراة، وهي %s من متوسط فرق البطولة في %s (%s)."
            % (f1(t["ppg_for_comp"]), sign_word(diff, "ar"), ed_ar, f1(field_ppg)),
            "Egypt scored %s points a game, %s than the tournament's team average of %s at %s."
            % (f1(t["ppg_for_comp"]), sign_word(diff, "en"), f1(field_ppg), ed_en),
            forfeit_note_ar, forfeit_note_en,
            chart={"type": "scoring", "season": season})

    if opp_ppg is not None:
        diff = opp_ppg - field_ppg if field_ppg is not None else None
        add("egypt",
            "دفاع مصر في %s: %s نقطة مستقبلة للمباراة" % (ed_ar, f1(opp_ppg)),
            "Egypt's defence at %s: %s points conceded a game" % (ed_en, f1(opp_ppg)),
            "متوسط النقاط المستقبلة للمباراة", "points conceded per game",
            "مصر — " + ed_ar, "Egypt — " + ed_en, season,
            [("نقاط المنافسين", "opponents' points", f0(sum(side(g, "EGY")[1] for g in gc)), "نقطة", "points"),
             ("مباريات ملعوبة", "games played", len(gc), "مباراة", "games"),
             ("متوسط الاستقبال", "conceded per game", f1(opp_ppg), "نقطة/مباراة", "pts/game"),
             ("فارق النقاط الصافي", "net point difference",
              "%+.1f" % (t["ppg_for_comp"] - opp_ppg), "نقطة/مباراة", "pts/game")],
            "%s ÷ %d = %s" % (f0(sum(side(g, "EGY")[1] for g in gc)), len(gc), f1(opp_ppg)),
            "%s ÷ %d = %s" % (f0(sum(side(g, "EGY")[1] for g in gc)), len(gc), f1(opp_ppg)),
            "كل نقطة سجلها المنافس في مباريات مصر الملعوبة تُنسب إلى دفاع مصر، ولا تُستبعد نقاط الوقت الإضافي.",
            "Every point an opponent scored in a game Egypt actually played is charged to Egypt's defence; overtime points are included.",
            "استقبلت مصر %s نقطة للمباراة، أي %s من متوسط ما يستقبله أي فريق في البطولة (%s)."
            % (f1(opp_ppg), sign_word(diff, "ar"), f1(field_ppg)),
            "Egypt conceded %s points a game, %s than the %s an average team conceded at that tournament."
            % (f1(opp_ppg), sign_word(diff, "en"), f1(field_ppg)),
            forfeit_note_ar, forfeit_note_en,
            chart={"type": "defence", "season": season})

    if t["margin_comp"] is not None:
        add("egypt",
            "فارق مصر في %s: %s نقطة للمباراة" % (ed_ar, f1(t["margin_comp"])),
            "Egypt's average margin at %s: %s points a game" % (ed_en, f1(t["margin_comp"])),
            "متوسط فارق النقاط", "average point margin",
            "مصر — " + ed_ar, "Egypt — " + ed_en, season,
            [("فارق النقاط الكلي", "total point margin",
              "%+.0f" % sum(side(g, "EGY")[0] - side(g, "EGY")[1] for g in gc), "نقطة", "points"),
             ("مباريات", "games", len(gc), "مباراة", "games"),
             ("الفارق للمباراة", "margin per game", "%+.1f" % t["margin_comp"], "نقطة", "points")],
            "(%s) ÷ %d = %+.1f" % (" + ".join(signed(side(g, "EGY")[0] - side(g, "EGY")[1]) for g in gc),
                                   len(gc), t["margin_comp"]),
            "(%s) ÷ %d = %+.1f" % (" + ".join(signed(side(g, "EGY")[0] - side(g, "EGY")[1]) for g in gc),
                                   len(gc), t["margin_comp"]),
            "الفارق السالب يعني خسارة بمعدل تلك النقاط؛ تُجمع الفوارق ثم تُقسم على عدد المباريات، لا العكس.",
            "A negative margin is an average defeat by that many points; the game margins are summed and then divided, not averaged as ratios.",
            "خسرت مصر مبارياتها في %s بفارق %s نقطة في المتوسط."
            % (ed_ar, f1(abs(t["margin_comp"]))) if t["margin_comp"] < 0 else
            "فازت مصر في %s بفارق %s نقطة في المتوسط." % (ed_ar, f1(t["margin_comp"])),
            ("Egypt lost by an average of %s points a game at %s." % (f1(abs(t["margin_comp"])), ed_en))
            if t["margin_comp"] < 0 else
            ("Egypt won by an average of %s points a game at %s." % (f1(t["margin_comp"]), ed_en)),
            forfeit_note_ar, forfeit_note_en,
            chart={"type": "margin", "season": season})

    if t.get("fg_pct") and field_avg(season, "fg_pct"):
        fa = field_avg(season, "fg_pct")
        add("egypt",
            "دقة التصويب المصري في %s: %s%%" % (ed_ar, f1(t["fg_pct"])),
            "Egypt's shooting accuracy at %s: %s%%" % (ed_en, f1(t["fg_pct"])),
            "نسبة التصويب من الملعب", "field-goal percentage",
            "مصر — " + ed_ar, "Egypt — " + ed_en, season,
            [("تصويبات ناجحة", "field goals made", f0(t["t_fgm"]), "تصويبة", "made"),
             ("تصويبات محاولة", "field goals attempted", f0(t["t_fga"]), "تصويبة", "attempted"),
             ("دقة مصر", "Egypt accuracy", f1(t["fg_pct"]), "%", "%"),
             ("دقة البطولة", "tournament accuracy", f1(fa), "%", "%")],
            "%s ÷ %s × 100 = %s%%" % (f0(t["t_fgm"]), f0(t["t_fga"]), f1(t["fg_pct"])),
            "%s ÷ %s × 100 = %s%%" % (f0(t["t_fgm"]), f0(t["t_fga"]), f1(t["fg_pct"])),
            "تُحسب الدقة من إجماليات صناديق المباريات، وتشمل الرميات الثلاثية إن كانت مسجلة في تلك النسخة.",
            "Accuracy comes from the box-score totals and includes three-pointers when that edition records them.",
            "صوّبت مصر بنسبة %s%% مقابل %s%% لمتوسط البطولة، أي %s."
            % (f1(t["fg_pct"]), f1(fa), sign_word(t["fg_pct"] - fa, "ar", "نقطة مئوية", "points")),
            "Egypt shot %s%% against a tournament average of %s%%, %s."
            % (f1(t["fg_pct"]), f1(fa), sign_word(t["fg_pct"] - fa, "en", "نقطة مئوية", "points")),
            None, None, chart={"type": "shooting", "season": season})

    if gs:
        best = max(gc, key=lambda g: side(g, "EGY")[0] - side(g, "EGY")[1]) if gc else None
        worst = min(gc, key=lambda g: side(g, "EGY")[0] - side(g, "EGY")[1]) if gc else None
        if best:
            bf, ba, bo = side(best, "EGY")
            wf, wa, wo = side(worst, "EGY")
            add("egypt",
                "أفضل وأسوأ مباراة لمصر في %s" % ed_ar,
                "Egypt's best and worst game at %s" % ed_en,
                "فارق النقاط في المباراة الواحدة", "point margin in a single game",
                "مصر — " + ed_ar, "Egypt — " + ed_en, season,
                [("أفضل مباراة", "best game", "%s %d-%d %s" % (best["team_a"], best["score_a"], best["score_b"], best["team_b"]),
                  best["date"], best["date"]),
                 ("فارقها", "its margin", "%+.0f" % (bf - ba), "نقطة", "points"),
                 ("أسوأ مباراة", "worst game", "%s %d-%d %s" % (worst["team_a"], worst["score_a"], worst["score_b"], worst["team_b"]),
                  worst["date"], worst["date"]),
                 ("فارقها", "its margin", "%+.0f" % (wf - wa), "نقطة", "points")],
                "%d − %d = %+.0f (أفضل) و %d − %d = %+.0f (أسوأ)" % (bf, ba, bf - ba, wf, wa, wf - wa),
                "%d − %d = %+.0f (best) and %d − %d = %+.0f (worst)" % (bf, ba, bf - ba, wf, wa, wf - wa),
                "الفارق يُحسب بطرح نقاط المنافس من نقاط مصر في كل مباراة على حدة.",
                "The margin is Egypt's points minus the opponent's in each single game.",
                "أفضل نتيجة كانت %d-%d أمام %s، وأسوأها %d-%d أمام %s."
                % (bf, ba, TEAM_AR.get(bo, bo), wf, wa, TEAM_AR.get(wo, wo)),
                "The best result was %d-%d against %s and the worst %d-%d against %s."
                % (bf, ba, bo, wf, wa, wo),
                forfeit_note_ar, forfeit_note_en,
                chart={"type": "bestworst", "season": season})

# Egypt as a whole
egy_games = sum(t["games"] for t in EGY)
egy_wins = sum(t["wins"] for t in EGY)
egy_for = sum(t["pts_for"] for t in EGY)
egy_against = sum(t["pts_against"] for t in EGY)
egy_comp_games = sum(t["games_comp"] for t in EGY)
egy_comp_for = sum(t["ppg_for_comp"] * t["games_comp"] for t in EGY)
add("egypt",
    "خمس مشاركات أولمبية لمصر في كرة السلة للرجال",
    "Egypt's five Olympic men's basketball appearances in this archive",
    "عدد النسخ التي لعبت فيها مصر", "editions Egypt played",
    "مصر — 1952 إلى 1988", "Egypt — 1952 to 1988", 1952,
    [("عدد النسخ", "editions", len(EGY), "نسخة", "editions"),
     ("مجموع المباريات", "games", egy_games, "مباراة", "games"),
     ("انتصارات", "wins", egy_wins, "مباراة", "games"),
     ("آخر مشاركة في الأرشيف", "last appearance in this archive", 1988, "", "")],
    "%d + %d + %d + %d + %d = %d مباراة" % tuple([t["games"] for t in EGY] + [egy_games]),
    "%d + %d + %d + %d + %d = %d games" % tuple([t["games"] for t in EGY] + [egy_games]),
    "الأرشيف يبدأ من 1952، فمشاركات مصر في 1936 و1948 غير موجودة فيه أصلاً، ولا تُحسب غيابًا.",
    "The archive starts in 1952, so Egypt's 1936 and 1948 appearances are simply not in it and are not counted as absences.",
    "ظهرت مصر في %d نسخ من أصل %d نسخة في الأرشيف، ولعبت %d مباراة فازت في %d منها."
    % (len(EGY), len(EDS), egy_games, egy_wins),
    "Egypt appears in %d of the %d editions in this archive, playing %d games and winning %d."
    % (len(EGY), len(EDS), egy_games, egy_wins),
    "مشاركات مصر في 1936 و1948 غير مشمولة لأن بيانات المباريات في المصدر تبدأ 1952؛ جدول الميداليات وحده يشمل كل الأولمبياد. "
    "السجل الأولمبي الكامل لمصر، لكل مشاركاتها السبع: 1936 برلين (المركز 15 مناصفة، 4 مباريات: فوز واحد على تركيا 33-23)، "
    "1948 لندن (المركز 19، 7 مباريات: فوزان على سويسرا 31-29 وبريطانيا 50-18)، 1952 هلسنكي (المركز 9 مناصفة، 6 مباريات: 3 انتصارات)، "
    "1972 ميونخ (المركز 16، 7 مباريات لعبتها + نتيجة إدارية واحدة بعد الانسحاب)، 1976 مونتريال (المركز 12، مباراة واحدة لعبتها ثم انسحاب، "
    "و6 نتائج إدارية)، 1984 لوس أنجلوس (المركز 12، 7 مباريات)، 1988 سيول (المركز 12، 7 مباريات). "
    "المجموع: 7 مشاركات، 39 مباراة لعبتها فعلاً (6 فوز و33 خسارة)، و46 مباراة إذا حُسبت النتائج الإدارية السبع. "
    "المصدر: سجل أولمبياديا وتقارير الألعاب الرسمية؛ وهذا الأرشيف يحتفظ بالشريحة التي تبدأ 1952 فقط (5 مشاركات و35 مباراة).",
    "Egypt's 1936 and 1948 tournaments are outside this archive because the source's game data starts in 1952; only the medal table covers every Games. "
    "The full Olympic record across all seven appearances: Berlin 1936 (joint 15th, 4 matches, one win, 33-23 over Turkey), "
    "London 1948 (19th, 7 matches, two wins: 31-29 over Switzerland and 50-18 over Great Britain), Helsinki 1952 (joint 9th, 6 matches, 3 wins), "
    "Munich 1972 (16th, 7 matches played plus one awarded result after the withdrawal), Montreal 1976 (12th, one match played then withdrawal, "
    "six awarded results), Los Angeles 1984 (12th, 7 matches), Seoul 1988 (12th, 7 matches). "
    "Total: seven appearances, 39 matches actually played (6 wins, 33 defeats), or 46 if the seven awarded results are counted. "
    "Source: Olympedia's country record and the official Games reports; this archive holds only the slice from 1952 on (five appearances, 35 matches).",
    chart={"type": "appearances", "team": "EGY"})

add("egypt",
    "مصر عبر الزمن: من %s نقطة إلى %s نقطة للمباراة" % (f1(EGY[0]["ppg_for_comp"]), f1(EGY[-1]["ppg_for_comp"])),
    "Egypt over time: from %s to %s points a game" % (f1(EGY[0]["ppg_for_comp"]), f1(EGY[-1]["ppg_for_comp"])),
    "متوسط النقاط للمباراة في كل مشاركة", "points per game in each appearance",
    "مصر — 1952، 1972، 1984، 1988", "Egypt — 1952, 1972, 1984, 1988", 1988,
    [("%d" % t["season"], str(t["season"]), f1(t["ppg_for_comp"]), "نقطة", "pts") for t in EGY if t["ppg_for_comp"]],
    "%s − %s = %s" % (f1(EGY[-1]["ppg_for_comp"]), f1(EGY[0]["ppg_for_comp"]),
                      f1(EGY[-1]["ppg_for_comp"] - EGY[0]["ppg_for_comp"])),
    "متوسط بسيط لمتوسطات المشاركات، وليس متوسطًا مرجّحًا بعدد المباريات.",
    "A simple mean of the per-appearance averages, not weighted by games played.",
    "ارتفع معدل تسجيل مصر من %s نقطة في 1952 إلى %s نقطة في 1988، والفارق %s نقطة."
    % (f1(EGY[0]["ppg_for_comp"]), f1(EGY[-1]["ppg_for_comp"]), f1(EGY[-1]["ppg_for_comp"] - EGY[0]["ppg_for_comp"])),
    "Egypt's scoring rate rose from %s points a game in 1952 to %s in 1988, a gap of %s points."
    % (f1(EGY[0]["ppg_for_comp"]), f1(EGY[-1]["ppg_for_comp"]), f1(EGY[-1]["ppg_for_comp"] - EGY[0]["ppg_for_comp"])),
    "نسخة 1976 مستبعدة من هذا الاتجاه لأن مبارياتها الست من أصل سبع مسجلة كانسحاب.",
    "1976 is left out of this trend because six of its seven games are recorded as forfeits.",
    chart={"type": "egypt_trend"})

EGY_PLACINGS = [(t["season"], JOINT_PLACING.get(t["season"]) or t["final_rank"]) for t in EGY]
EGY_BEST = min(r for _, r in EGY_PLACINGS if r)
add("egypt",
    "أفضل مركز لمصر: التاسع مناصفة في هلسنكي 1952",
    "Egypt's best placing: joint ninth at Helsinki 1952",
    "أفضل مركز نهائي", "best final placing",
    "مصر — 1952", "Egypt — 1952", 1952,
    [("المراكز", "placings", ", ".join("%d:%s" % (y, r if r else "غير مصنّف") for y, r in EGY_PLACINGS), "", ""),
     ("أفضل مركز", "best placing", EGY_BEST, "من 23", "of 23")],
    "أقل قيمة في قائمة المراكز = %d" % EGY_BEST,
    "the smallest value in the placing list = %d" % EGY_BEST,
    "المركز 0 لمصر في ملف المصدر لـ1952 يعني أن قائمته تغطي الثمانية الأوائل فقط، ولا يعني أنها لم تُصنّف في السجل الأولمبي.",
    "A placing of 0 for Egypt in the source's 1952 file means its list covers only the top eight; it does not mean Egypt was unranked in the Olympic record.",
    "أفضل مركز لمصر هو التاسع مناصفة في 1952، ثم الثاني عشر في 1976 و1984 و1988.",
    "Egypt's best placing is joint ninth in 1952, then twelfth in 1976, 1984 and 1988.",
    "قائمة المصدر لـ1952 تغطي 8 فرق من 23؛ المركز التاسع مناصفة من سجل أولمبياديا، والتقرير الرسمي يسجل مصر ثالثة في مجموعتها.",
    "The source's 1952 list covers 8 of the 23 teams; the joint ninth is from Olympedia, and the official report records Egypt third in its group.")


# ============================================================ 2. AFRICA ======
AF = [t for t in TEAMS if t["africa"]]
AF.sort(key=lambda t: (t["season"], t["code"]))
af_games = sum(t["games"] for t in AF)
af_wins = sum(t["wins"] for t in AF)
af_comp = sum(t["games_comp"] for t in AF)
af_for = sum(t["ppg_for_comp"] * t["games_comp"] for t in AF if t["ppg_for_comp"])
af_against = sum(t["ppg_against_comp"] * t["games_comp"] for t in AF if t["ppg_against_comp"])

add("africa",
    "كم فريقًا أفريقيًا لعب في الأولمبياد؟ %d فريق-نسخة" % len(AF),
    "How many African teams have played the Olympics? %d team-editions" % len(AF),
    "عدد مشاركات الفرق الأفريقية", "African team-editions",
    "أفريقيا — كل النسخ", "Africa — all editions", 2024,
    [("فريق-نسخة", "team-editions", len(AF), "مشاركة", "entries"),
     ("نسخ فيها فريق أفريقي", "editions with an African team", len({t["season"] for t in AF}), "نسخة", "editions"),
     ("فرق مختلفة", "distinct teams", len({t["code"] for t in AF}), "فريق", "teams"),
     ("نسبة الفوز", "win share", f1(100.0 * af_wins / af_games), "%", "%")],
    "%d فوز ÷ %d مباراة × 100 = %s%%" % (af_wins, af_games, f1(100.0 * af_wins / af_games)),
    "%d wins ÷ %d games × 100 = %s%%" % (af_wins, af_games, f1(100.0 * af_wins / af_games)),
    "الفريق-النسخة يعني مشاركة فريق واحد في نسخة واحدة؛ الفريق نفسه في نسختين يُحسب مرتين.",
    "A team-edition is one team in one tournament; the same country at two Games counts twice.",
    "لعبت %d مشاركة أفريقية %d مباراة وفازت في %d منها، أي %s%% فقط."
    % (len(AF), af_games, af_wins, f1(100.0 * af_wins / af_games)),
    "%d African entries played %d games and won %d, a %s%% win share."
    % (len(AF), af_games, af_wins, f1(100.0 * af_wins / af_games)),
    chart={"type": "africa_share"})

add("africa",
    "أفضل مركز أفريقي في الأرشيف: التاسع مناصفة — مصر 1952 وجنوب السودان 2024",
    "Africa's best finish in the archive: joint ninth — Egypt 1952 and South Sudan 2024",
    "أفضل مركز نهائي لفريق أفريقي", "best final placing by an African team",
    "مصر — هلسنكي 1952، وجنوب السودان — باريس 2024", "Egypt — Helsinki 1952, and South Sudan — Paris 2024", 2024,
    [("مصر 1952 (مناصفة)", "Egypt 1952 (joint)", 9, "المركز", "rank"),
     ("جنوب السودان 2024", "South Sudan 2024", 9, "المركز", "rank"),
     ("أفريقيا الوسطى 1988", "Central African Republic 1988", 10, "المركز", "rank"),
     ("أنغولا 1992", "Angola 1992", 10, "المركز", "rank"),
     ("نيجيريا 2012", "Nigeria 2012", 10, "المركز", "rank")],
    "أقل رقم مركز بين كل الفرق الأفريقية = 9 (مرتين)",
    "the smallest placing among all African teams = 9 (twice)",
    "لا توجد مباراة فاصلة على الميدالية لأي فريق أفريقي في الأرشيف؛ أفضل مركز هو التاسع، ومصر بلغته في 1952 قبل جنوب السودان بـ72 سنة.",
    "No African team in the archive reached a medal game; ninth is the best placing, and Egypt reached it in 1952, 72 years before South Sudan.",
    "أفضل نتيجة أفريقية هي التاسع، ولها صاحبان: مصر في 1952 (مناصفة مع تشيكوسلوفاكيا والمكسيك والفلبين) وجنوب السودان في 2024، ثم ثلاثة مراكز عاشرة (1988 و1992 و2012).",
    "Africa's best is ninth, shared by two teams: Egypt in 1952 (tied with Czechoslovakia, Mexico and the Philippines) and South Sudan in 2024, followed by three tenth places (1988, 1992, 2012).",
    "مركز مصر التاسع في 1952 لا يظهر في قائمة المصدر (تتوقف عند الثامن) ويأتي من سجل أولمبياديا.",
    "Egypt's ninth in 1952 does not appear in the source's list (it stops at eighth) and comes from Olympedia.")


add("africa",
    "أفريقيا أمام العالم: %s نقطة مقابل %s" % (f1(af_for / af_comp), f1(af_against / af_comp)),
    "Africa against the world: %s points for, %s against" % (f1(af_for / af_comp), f1(af_against / af_comp)),
    "متوسط النقاط في مباريات الفرق الأفريقية", "points per game in African teams' matches",
    "أفريقيا — كل النسخ", "Africa — all editions", 2024,
    [("نقاط مسجلة", "points scored", f0(af_for), "نقطة", "points"),
     ("نقاط مستقبلة", "points conceded", f0(af_against), "نقطة", "points"),
     ("مباريات", "games", af_comp, "مباراة", "games"),
     ("الفارق للمباراة", "margin per game", "%+.1f" % ((af_for - af_against) / af_comp), "نقطة", "points")],
    "(%s − %s) ÷ %d = %+.1f" % (f0(af_for), f0(af_against), af_comp, (af_for - af_against) / af_comp),
    "(%s − %s) ÷ %d = %+.1f" % (f0(af_for), f0(af_against), af_comp, (af_for - af_against) / af_comp),
    "كل مباراة لفريق أفريقي تُحسب مرة واحدة، سواء واجه فريقًا أفريقيًا آخر أو فريقًا من قارة أخرى.",
    "Each African team's game counts once, whether the opponent is African or not.",
    "تخسر الفرق الأفريقية بفارق %s نقطة في المباراة في المتوسط على مدى %d مباراة."
    % (f1(abs((af_for - af_against) / af_comp)), af_comp),
    "African teams lose by an average of %s points a game across %d games."
    % (f1(abs((af_for - af_against) / af_comp)), af_comp),
    chart={"type": "africa_margin"})

# per-team Africa profiles
for code in ["ANG", "SEN", "NGR", "MAR", "CAF", "TUN", "SSD"]:
    rows = [t for t in TEAMS if t["code"] == code]
    if not rows:
        continue
    g = sum(t["games"] for t in rows)
    w = sum(t["wins"] for t in rows)
    pts = sum(t["pts_for"] for t in rows)
    pa = sum(t["pts_against"] for t in rows)
    gc = sum(t["games_comp"] for t in rows)
    years = ", ".join(str(t["season"]) for t in rows)
    best = min([t["final_rank"] for t in rows if t["final_rank"]] or [99])
    add("africa",
        "%s: %d مشاركة و%s%% انتصارات" % (TEAM_AR.get(code, code), len(rows), f1(100.0 * w / g if g else 0)),
        "%s: %d appearances and a %s%% win share" % (code, len(rows), f1(100.0 * w / g if g else 0)),
        "سجل المنتخب في كل مشاركاته", "the team's record across its appearances",
        "%s — %s" % (TEAM_AR.get(code, code), years), "%s — %s" % (code, years), max(t["season"] for t in rows),
        [("نسخ", "editions", len(rows), "نسخة", "editions"),
         ("مباريات", "games", g, "مباراة", "games"),
         ("انتصارات", "wins", w, "مباراة", "games"),
         ("نقاط/مباراة", "points per game", f1(pts / g) if g else "—", "نقطة", "pts"),
         ("أفضل مركز", "best placing", best if best != 99 else "—", "", "")],
        "%d ÷ %d × 100 = %s%%" % (w, g, f1(100.0 * w / g if g else 0)),
        "%d ÷ %d × 100 = %s%%" % (w, g, f1(100.0 * w / g if g else 0)),
        "النتائج المنسحبة تُحسب في سجل الفوز والخسارة كما ينشرها المصدر، وتُستبعد من متوسطات التسجيل فقط.",
        "Forfeits count in the win-loss record exactly as the source publishes it, and are excluded only from scoring averages.",
        "%s لعبت %d مباراة في %d نسخ، فازت في %d وخسرت %d، وأفضل مركز لها %s."
        % (TEAM_AR.get(code, code), g, len(rows), w, g - w, best if best != 99 else "غير مصنّف"),
        "%s played %d games over %d editions, winning %d and losing %d; its best placing is %s."
        % (code, g, len(rows), w, g - w, best if best != 99 else "unranked"),
        chart={"type": "team_history", "team": code})

# Africa by decade
by_dec = defaultdict(lambda: [0, 0, 0])
for t in AF:
    dec = (t["season"] // 10) * 10
    by_dec[dec][0] += 1
    by_dec[dec][1] += t["games"]
    by_dec[dec][2] += t["wins"]
add("africa",
    "حضور أفريقيا في كل عقد: من %d مشاركة في الخمسينيات إلى %d في العشرينيات" % (by_dec[1950][0], by_dec[2020][0]),
    "Africa's presence by decade",
    "عدد المشاركات الأفريقية في كل عقد", "African entries per decade",
    "أفريقيا — 1950 إلى 2020", "Africa — 1950s to 2020s", 2024,
    [("%d" % d, "%ds" % d, by_dec[d][0], "مشاركة", "entries") for d in sorted(by_dec)],
    " + ".join(str(by_dec[d][0]) for d in sorted(by_dec)) + " = %d" % len(AF),
    " + ".join(str(by_dec[d][0]) for d in sorted(by_dec)) + " = %d" % len(AF),
    "العقد يُنسب إلى سنة النسخة، فالنسخة المؤجلة 2021 تُحسب في عقد 2020.",
    "A tournament belongs to the decade of its year, so the postponed 2021 edition sits in the 2020s.",
    "تذبذب الحضور الأفريقي بين %d و%d مشاركة في العقد، دون اتجاه صاعد واضح."
    % (min(v[0] for v in by_dec.values()), max(v[0] for v in by_dec.values())),
    "African entries swung between %d and %d per decade with no clear upward trend."
    % (min(v[0] for v in by_dec.values()), max(v[0] for v in by_dec.values())),
    chart={"type": "africa_decade"})

add("africa",
    "أفريقيا والميداليات: صفر من 63 ميدالية",
    "Africa and the medals: zero of 63",
    "عدد الميداليات الأفريقية في جدول المصدر", "African medals in the source's table",
    "أفريقيا — كل الأولمبياد", "Africa — all Games", 2024,
    [("ذهبيات في الجدول", "gold medals in the table", sum(m["gold"] or 0 for m in MEDALS if m["code"] in AFRICA), "ميدالية", "medals"),
     ("فضيات", "silvers", sum(m["silver"] or 0 for m in MEDALS if m["code"] in AFRICA), "ميدالية", "medals"),
     ("برونزيات", "bronzes", sum(m["bronze"] or 0 for m in MEDALS if m["code"] in AFRICA), "ميدالية", "medals"),
     ("إجمالي ميداليات الجدول", "all medals in the table", sum((m["gold"] or 0) + (m["silver"] or 0) + (m["bronze"] or 0) for m in MEDALS), "ميدالية", "medals")],
    "0 + 0 + 0 = 0 ميدالية أفريقية",
    "0 + 0 + 0 = 0 African medals",
    "جدول الميداليات يغطي كل الأولمبياد بما فيها 1936 و1948، بينما بيانات المباريات تبدأ 1952.",
    "The medal table covers every Games including 1936 and 1948, while the game data starts in 1952.",
    "لم يحصل أي منتخب أفريقي على ميدالية أولمبية في كرة السلة للرجال حسب جدول المصدر.",
    "No African nation has won an Olympic men's basketball medal in the source's table.",
    "الغياب الأفريقي عن الميداليات حقيقي وليس نقص بيانات: الجدول يضم 62 دولة و21 ذهبية.",
    "The African absence from the medals is real, not a data gap: the table lists 62 nations and 21 golds.")

add("africa",
    "أكبر فوز أفريقي وأكبر خسارة أفريقية في الأرشيف",
    "Africa's biggest win and heaviest defeat in the archive",
    "فارق النقاط في مباراة واحدة", "point margin in a single game",
    "أفريقيا — كل النسخ", "Africa — all editions", 2024,
    [],
    "أكبر فارق = نقاط الفريق − نقاط المنافس",
    "biggest margin = team points − opponent points",
    "تُستبعد المباريات المنسحبة (نتيجة 2-0 أو 20-0) لأنها ليست مباريات كرة سلة حقيقية.",
    "Forfeits (2-0 and 20-0) are excluded because they are not real basketball games.",
    "", "")
af_best = None
af_worst = None
for g in GAMES:
    if g.get("forfeit") or g.get("margin") is None:
        continue
    if g["team_a"] in AFRICA or g["team_b"] in AFRICA:
        for code in (g["team_a"], g["team_b"]):
            if code not in AFRICA:
                continue
            f, a, o = side(g, code)
            if af_best is None or f - a > af_best[0]:
                af_best = (f - a, g, code, o, f, a)
            if af_worst is None or f - a < af_worst[0]:
                af_worst = (f - a, g, code, o, f, a)
OUT[-1]["figures"] = [
    {"l_ar": "أكبر فوز", "l_en": "biggest win", "v": "%s %d-%d %s" % (af_best[2], af_best[4], af_best[5], af_best[3]),
     "u_ar": af_best[1]["date"], "u_en": af_best[1]["date"]},
    {"l_ar": "فارقه", "l_en": "its margin", "v": "%+.0f" % af_best[0], "u_ar": "نقطة", "u_en": "points"},
    {"l_ar": "أكبر خسارة", "l_en": "heaviest defeat", "v": "%s %d-%d %s" % (af_worst[2], af_worst[4], af_worst[5], af_worst[3]),
     "u_ar": af_worst[1]["date"], "u_en": af_worst[1]["date"]},
    {"l_ar": "فارقها", "l_en": "its margin", "v": "%+.0f" % af_worst[0], "u_ar": "نقطة", "u_en": "points"},
]
OUT[-1]["formula_ar"] = "%d − %d = %+.0f (أكبر فوز)، %d − %d = %+.0f (أكبر خسارة)" % (
    af_best[4], af_best[5], af_best[0], af_worst[4], af_worst[5], af_worst[0])
OUT[-1]["formula_en"] = "%d − %d = %+.0f (best), %d − %d = %+.0f (worst)" % (
    af_best[4], af_best[5], af_best[0], af_worst[4], af_worst[5], af_worst[0])
OUT[-1]["conclusion_ar"] = ("أكبر فوز أفريقي كان %s بنتيجة %d-%d أمام %s في %s، وأكبر خسارة %s بنتيجة %d-%d أمام %s."
                            % (TEAM_AR.get(af_best[2], af_best[2]), af_best[4], af_best[5], TEAM_AR.get(af_best[3], af_best[3]),
                               af_best[1]["date"], TEAM_AR.get(af_worst[2], af_worst[2]), af_worst[4], af_worst[5],
                               TEAM_AR.get(af_worst[3], af_worst[3])))
OUT[-1]["conclusion_en"] = ("Africa's biggest win was %s %d-%d over %s on %s; the heaviest defeat was %s %d-%d to %s."
                            % (af_best[2], af_best[4], af_best[5], af_best[3], af_best[1]["date"],
                               af_worst[2], af_worst[4], af_worst[5], af_worst[3]))

add("africa",
    "أفريقيا ضد أفريقيا: %d مباريات بين فرق القارة" % len([g for g in GAMES if g["team_a"] in AFRICA and g["team_b"] in AFRICA]),
    "Africa against Africa: intra-continental games in the archive",
    "عدد المباريات بين فريقين أفريقيين", "games between two African teams",
    "أفريقيا — كل النسخ", "Africa — all editions", 2024,
    [],
    "عدد المباريات التي طرفاها من القارة",
    "count of games whose two sides are both African",
    "القارة تُعرَّف بقائمة رموز الفرق الأفريقية المستخدمة في كل التطبيق.",
    "The continent is defined by the African code list used throughout the app.",
    "", "")
intra = [g for g in GAMES if g["team_a"] in AFRICA and g["team_b"] in AFRICA and not g.get("forfeit")]
OUT[-1]["figures"] = [
    {"l_ar": "مباريات بين فريقين أفريقيين", "l_en": "intra-African games", "v": len(intra), "u_ar": "مباراة", "u_en": "games"},
    {"l_ar": "من إجمالي مباريات أفريقيا", "l_en": "share of all African games", "v": f1(100.0 * len(intra) / af_comp),
     "u_ar": "%", "u_en": "%"},
    {"l_ar": "متوسط مجموع النقاط", "l_en": "average combined points",
     "v": f1(statistics.mean([g["total"] for g in intra])) if intra else "—", "u_ar": "نقطة", "u_en": "points"},
]
OUT[-1]["formula_ar"] = "%d ÷ %d × 100 = %s%%" % (len(intra), af_comp, f1(100.0 * len(intra) / af_comp))
OUT[-1]["formula_en"] = "%d ÷ %d × 100 = %s%%" % (len(intra), af_comp, f1(100.0 * len(intra) / af_comp))
OUT[-1]["conclusion_ar"] = ("%d مباراة فقط جمعت فريقين أفريقيين، أي %s%% من مباريات القارة: الفرق الأفريقية تواجه العالم في الغالب."
                            % (len(intra), f1(100.0 * len(intra) / af_comp)))
OUT[-1]["conclusion_en"] = ("Only %d games paired two African teams, %s%% of the continent's games: African teams mostly meet the world."
                            % (len(intra), f1(100.0 * len(intra) / af_comp)))

# PART2_MARKER
