#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyses_records.py -- the rest of section 4, then sections 5 (records) and 6 (comparisons)."""
import statistics

from analyses_core import (add, f1, f0, signed, sign_word, TEAM_AR, ARABIC_EDITION,
                           ENGLISH_EDITION, GAMES, TEAMS, EDS, MEDALS, PLAYERS, OUT)

COMP = [g for g in GAMES if not g.get("forfeit") and g.get("total")]


def pg(t, key):
    v = t.get(key)
    return v


# ------------------------------------------- 4. TEAMS (continued) ------------
hosts = []
for season, ed in sorted(EDS.items()):
    hc = ed["host_country"]
    row = next((t for t in TEAMS if t["season"] == season and t["code"] == hc), None)
    if row:
        hosts.append((season, hc, row["final_rank"], row["wins"], row["losses"]))
add("teams",
    "الدولة المضيفة: لعبت %d من %d نسخة" % (len(hosts), len(EDS)),
    "The host nation played in %d of %d tournaments" % (len(hosts), len(EDS)),
    "نتائج الدولة المضيفة", "host nation's results",
    "— النسخ المضيفة", "— host editions", 2024,
    [("%d" % s, str(s), "%s: %s" % (c, ("المركز %d" % r) if r else "غير مصنّف"), "", "") for s, c, r, w, l in hosts],
    "عدد النسخ التي شاركت فيها الدولة المضيفة = %d" % len(hosts),
    "editions in which the host nation also played = %d" % len(hosts),
    "الدولة المضيفة تؤخذ من حقل hostCountryCode في جدول المباريات، وليس من قائمة خارجية.",
    "The host comes from the hostCountryCode field in the schedule, not from an outside list.",
    "لعبت الدولة المضيفة في %d نسخة، وأفضل مركز لمضيف كان %s."
    % (len(hosts), min([h[2] for h in hosts if h[2]] or [0])),
    "The host played in %d editions; the best host placing was %s."
    % (len(hosts), min([h[2] for h in hosts if h[2]] or [0])),
    chart={"type": "hosts"})

sizes = [(s, EDS[s]["teams"]) for s in sorted(EDS)]
add("teams",
    "حجم البطولة: من %d فريقًا في 1952 إلى %d" % (max(s[1] for s in sizes), min(s[1] for s in sizes)),
    "Field size: from %d teams in 1952 down to %d" % (max(s[1] for s in sizes), min(s[1] for s in sizes)),
    "عدد الفرق المشاركة", "teams in the tournament",
    "— كل النسخ", "— all editions", 2024,
    [("%d" % s, str(s), n, "فريق", "teams") for s, n in sizes],
    "%d − %d = %d فريقًا فرقًا بين أكبر وأصغر نسخة" % (max(s[1] for s in sizes), min(s[1] for s in sizes),
                                                       max(s[1] for s in sizes) - min(s[1] for s in sizes)),
    "%d − %d = %d teams between the largest and smallest field"
    % (max(s[1] for s in sizes), min(s[1] for s in sizes), max(s[1] for s in sizes) - min(s[1] for s in sizes)),
    "العدد يؤخذ من عدد الفرق التي لها صف في قائمة فرق النسخة، لا من عدد الفرق الظاهرة في المباريات.",
    "The count is the number of teams with a row in that edition's team list, not the number appearing in games.",
    "تقلّصت البطولة من %d فريقًا في 1952 إلى %d في النظام الحديث، أي بنسبة %s%%."
    % (max(s[1] for s in sizes), min(s[1] for s in sizes),
       f1(100.0 * (max(s[1] for s in sizes) - min(s[1] for s in sizes)) / max(s[1] for s in sizes))),
    "The tournament shrank from %d teams in 1952 to %d in the modern format, a %s%% cut."
    % (max(s[1] for s in sizes), min(s[1] for s in sizes),
       f1(100.0 * (max(s[1] for s in sizes) - min(s[1] for s in sizes)) / max(s[1] for s in sizes))),
    chart={"type": "field_size"})

# biggest upset: winner placed worse than the loser at that edition
upsets = []
for g in COMP:
    if g["winner"] == "TIE":
        continue
    loser = g["team_b"] if g["winner"] == g["team_a"] else g["team_a"]
    wr = next((t["final_rank"] for t in TEAMS if t["season"] == g["season"] and t["code"] == g["winner"]), None)
    lr = next((t["final_rank"] for t in TEAMS if t["season"] == g["season"] and t["code"] == loser), None)
    if wr and lr and wr > lr:
        upsets.append((wr - lr, g, wr, lr))
upsets.sort(key=lambda x: -x[0])
u = upsets[0]
add("teams",
    "أكبر مفاجأة: %s تغلب على %s رغم فارق %d مركزًا" % (u[1]["winner"], u[1]["team_b"] if u[1]["winner"] == u[1]["team_a"] else u[1]["team_a"], u[0]),
    "Biggest upset: %s beat %s despite a %d-place gap" % (u[1]["winner"], u[1]["team_b"] if u[1]["winner"] == u[1]["team_a"] else u[1]["team_a"], u[0]),
    "فارق المراكز النهائية بين الفائز والخاسر", "gap in final placing between winner and loser",
    "— %s" % ARABIC_EDITION[u[1]["season"]], "— %s" % ENGLISH_EDITION[u[1]["season"]], u[1]["season"],
    [("الفائز", "winner", u[1]["winner"], "المركز %d" % u[3] if False else "المركز %d" % u[2], "rank %d" % u[2]),
     ("الخاسر", "loser", u[1]["team_b"] if u[1]["winner"] == u[1]["team_a"] else u[1]["team_a"],
      "المركز %d" % u[3], "rank %d" % u[3]),
     ("النتيجة", "score", "%d-%d" % (u[1]["score_a"], u[1]["score_b"]), u[1]["date"], u[1]["date"]),
     ("فارق المراكز", "placing gap", u[0], "مركز", "places")],
    "%d − %d = %d مركزًا" % (u[2], u[3], u[0]),
    "%d − %d = %d places" % (u[2], u[3], u[0]),
    "المركز النهائي يُقارن داخل النسخة نفسها فقط؛ لا تُقارن مراكز من نسخ مختلفة.",
    "Placings are compared inside the same edition only; placings from different editions are never mixed.",
    "أكبر مفاجأة في الأرشيف: %s (المركز %d) تغلبت على %s (المركز %d) بنتيجة %d-%d في %s."
    % (u[1]["winner"], u[2], u[1]["team_b"] if u[1]["winner"] == u[1]["team_a"] else u[1]["team_a"], u[3],
       u[1]["score_a"], u[1]["score_b"], u[1]["date"]),
    "The archive's biggest upset: %s (rank %d) beat %s (rank %d) %d-%d on %s."
    % (u[1]["winner"], u[2], u[1]["team_b"] if u[1]["winner"] == u[1]["team_a"] else u[1]["team_a"], u[3],
       u[1]["score_a"], u[1]["score_b"], u[1]["date"]),
    chart={"type": "upsets"})

# scoring leader of one edition (players)
pl = []
for row in PLAYERS:
    try:
        pl.append((int(row["season"]), row["name"], row["team_code"], float(row["pts"] or 0),
                   float(row["ppg"] or 0), int(float(row["games"] or 0))))
    except (TypeError, ValueError):
        continue
top_pts = max(pl, key=lambda x: x[3])
top_ppg = max([x for x in pl if x[5] >= 4], key=lambda x: x[4])
add("teams",
    "هداف الأرشيف: %s بـ%d نقطة في %s" % (top_pts[1], top_pts[3], ARABIC_EDITION[top_pts[0]]),
    "The archive's top scorer: %s with %d points at %s" % (top_pts[1], top_pts[3], ENGLISH_EDITION[top_pts[0]]),
    "إجمالي نقاط لاعب في نسخة واحدة", "a player's total points in one tournament",
    "%s — %s" % (top_pts[1], ARABIC_EDITION[top_pts[0]]),
    "%s — %s" % (top_pts[1], ENGLISH_EDITION[top_pts[0]]), top_pts[0],
    [("إجمالي النقاط", "total points", f0(top_pts[3]), "نقطة", "points"),
     ("مباريات", "games", top_pts[5], "مباراة", "games"),
     ("نقاط/مباراة", "points per game", f1(top_pts[4]), "نقطة", "pts"),
     ("أعلى معدل (4 مباريات+)", "best rate (4+ games)", "%s — %s" % (top_ppg[1], f1(top_ppg[4])), "نقطة/مباراة", "pts")],
    "%d ÷ %d = %s" % (top_pts[3], top_pts[5], f1(top_pts[4])),
    "%d ÷ %d = %s" % (top_pts[3], top_pts[5], f1(top_pts[4])),
    "مجموع النقاط يؤثر فيه عدد المباريات، لذا يُعرض أعلى معدل منفصلًا مع شرط 4 مباريات على الأقل.",
    "A total rewards games played, so the best rate is shown separately with a four-game minimum.",
    "سجل %s أكبر مجموع نقاط (%d) بينما صاحب أعلى معدل هو %s (%s نقطة للمباراة)."
    % (top_pts[1], top_pts[3], top_ppg[1], f1(top_ppg[4])),
    "%s holds the largest total (%d) while the best rate belongs to %s (%s a game)."
    % (top_pts[1], top_pts[3], top_ppg[1], f1(top_ppg[4])),
    chart={"type": "scorers"})

first_tp = min([s for s in EDS if EDS[s]["tpa_pg"] and EDS[s]["tpa_pg"] > 1])
last_tp = max(EDS)
a, b = EDS[first_tp]["tpa_pg"], EDS[last_tp]["tpa_pg"]
add("teams",
    "الرمية الثلاثية: من %s محاولة في %s إلى %s في %s" % (f1(a), first_tp, f1(b), last_tp),
    "The three-pointer: from %s attempts a game in %s to %s in %s" % (f1(a), first_tp, f1(b), last_tp),
    "محاولات ثلاثية لكل فريق في المباراة", "three-point attempts per team per game",
    "— %s و%s" % (ARABIC_EDITION[first_tp], ARABIC_EDITION[last_tp]),
    "— %s and %s" % (ENGLISH_EDITION[first_tp], ENGLISH_EDITION[last_tp]), last_tp,
    [("%s" % first_tp, str(first_tp), f1(a), "محاولة/مباراة", "attempts/game"),
     ("%s" % last_tp, str(last_tp), f1(b), "محاولة/مباراة", "attempts/game"),
     ("النسبة", "ratio", "×%s" % f1(b / a), "", ""),
     ("الزيادة", "increase", f1(100.0 * (b - a) / a), "%", "%")],
    "%s ÷ %s = ×%s" % (f1(b), f1(a), f1(b / a)),
    "%s ÷ %s = ×%s" % (f1(b), f1(a), f1(b / a)),
    "أول نسخة بها بيانات ثلاثية حقيقية هي %d؛ نسخة 1976 تسجل 4 محاولات فقط وهي خطأ في المصدر لأن القوس لم يكن موجودًا."
    % first_tp,
    "The first edition with real three-point data is %d; 1976 records four attempts, a source error since the arc did not exist yet."
    % first_tp,
    "تضاعفت المحاولات الثلاثية ×%s بين %d و%d." % (f1(b / a), first_tp, last_tp),
    "Three-point attempts multiplied %s times between %d and %d." % (f1(b / a), first_tp, last_tp),
    chart={"type": "three_growth"})

fga = [(s, EDS[s]["games"], sum(t["t_fga"] for t in TEAMS if t["season"] == s)) for s in sorted(EDS)]
fga = [(s, g, v / (2.0 * g)) for s, g, v in fga if v and g]
add("teams",
    "وتيرة اللعب: محاولات التصويب من %s إلى %s للمباراة" % (f1(fga[0][2]), f1(fga[-1][2])),
    "Pace: field-goal attempts from %s to %s a game" % (f1(fga[0][2]), f1(fga[-1][2])),
    "محاولات تصويب لكل فريق في المباراة", "field-goal attempts per team per game",
    "— من %d إلى %d" % (fga[0][0], fga[-1][0]), "— %d to %d" % (fga[0][0], fga[-1][0]), fga[-1][0],
    [("%d" % s, str(s), f1(v), "محاولة/مباراة", "attempts/game") for s, _, v in fga],
    "%s ÷ (2 × %d) = %s" % (f0(sum(t["t_fga"] for t in TEAMS if t["season"] == fga[-1][0])),
                            EDS[fga[-1][0]]["games"], f1(fga[-1][2])),
    "%s ÷ (2 × %d) = %s" % (f0(sum(t["t_fga"] for t in TEAMS if t["season"] == fga[-1][0])),
                            EDS[fga[-1][0]]["games"], f1(fga[-1][2])),
    "محاولات التصويب مؤشر بديل عن عدد الحيازات، ويجب قراءتها مع دقة التصويب لأن الرمية الثلاثية ترفع النقاط دون رفع المحاولات.",
    "Attempts proxy possessions and must be read with accuracy, since a three-pointer adds points without adding attempts.",
    "انخفضت المحاولات من %s إلى %s للمباراة، أي %s%%، ومع ذلك ارتفعت النقاط لأن قيمة المحاولة زادت."
    % (f1(fga[0][2]), f1(fga[-1][2]), f1(100.0 * (fga[-1][2] - fga[0][2]) / fga[0][2])),
    "Attempts fell from %s to %s a game (%s%%), yet scoring rose because each attempt is worth more."
    % (f1(fga[0][2]), f1(fga[-1][2]), f1(100.0 * (fga[-1][2] - fga[0][2]) / fga[0][2])),
    chart={"type": "pace"})

ftp = [(s, EDS[s]["ft_pct"]) for s in sorted(EDS) if EDS[s]["ft_pct"]]
add("teams",
    "الرمية الحرة: من %s%% في %d إلى %s%% في %d" % (f1(ftp[0][1]), ftp[0][0], f1(ftp[-1][1]), ftp[-1][0]),
    "The free throw: from %s%% in %d to %s%% in %d" % (f1(ftp[0][1]), ftp[0][0], f1(ftp[-1][1]), ftp[-1][0]),
    "نسبة الرميات الحرة الناجحة", "free-throw percentage",
    "— %d و%d" % (ftp[0][0], ftp[-1][0]), "— %d and %d" % (ftp[0][0], ftp[-1][0]), ftp[-1][0],
    [("%d" % s, str(s), f1(v), "%", "%") for s, v in ftp],
    "%s%% − %s%% = %s نقطة مئوية" % (f1(ftp[-1][1]), f1(ftp[0][1]), f1(ftp[-1][1] - ftp[0][1])),
    "%s%% − %s%% = %s percentage points" % (f1(ftp[-1][1]), f1(ftp[0][1]), f1(ftp[-1][1] - ftp[0][1])),
    "النسبة محسوبة من إجمالي الرميات الحرة في النسخة، وليست متوسطًا لنسب الفرق.",
    "The rate is computed from the edition's total free throws, not as a mean of team rates.",
    "ارتفعت دقة الرمية الحرة %s نقطة مئوية بين %d و%d."
    % (f1(ftp[-1][1] - ftp[0][1]), ftp[0][0], ftp[-1][0]),
    "Free-throw accuracy rose %s percentage points between %d and %d."
    % (f1(ftp[-1][1] - ftp[0][1]), ftp[0][0], ftp[-1][0]),
    chart={"type": "ft"})

champ_margins = []
for season, ed in sorted(EDS.items()):
    row = next((t for t in TEAMS if t["season"] == season and t["code"] == ed["champion"]), None)
    if row and row.get("margin_comp") is not None:
        champ_margins.append((season, ed["champion"], row["margin_comp"], ed["margin_mean"]))
avg_champ = statistics.mean([c[2] for c in champ_margins])
avg_field = statistics.mean([c[3] for c in champ_margins])
add("teams",
    "البطل يفوز بفارق %s نقطة مقابل %s لمتوسط البطولة" % (f1(avg_champ), f1(avg_field)),
    "Champions win by %s points a game against a field average of %s" % (f1(avg_champ), f1(avg_field)),
    "متوسط فارق البطل مقابل متوسط البطولة", "champion's margin against the field's",
    "— %d نسخة" % len(champ_margins), "— %d editions" % len(champ_margins), 2024,
    [("%d" % s, str(s), "%+.1f" % m, "نقطة", "pts") for s, c, m, f in champ_margins],
    "(%s) ÷ %d = %s" % (" + ".join(signed(round(m)) for s, c, m, f in champ_margins), len(champ_margins), f1(avg_champ)),
    "(%s) ÷ %d = %s" % (" + ".join(signed(round(m)) for s, c, m, f in champ_margins), len(champ_margins), f1(avg_champ)),
    "متوسط الفارق يُحسب على مباريات البطل غير المنسحبة فقط، ومتوسط البطولة على كل مبارياتها غير المنسحبة.",
    "The champion's margin uses its non-forfeit games only; the field average uses every non-forfeit game.",
    "يفوز البطل بفارق %s نقطة في المتوسط، أي %s نقطة أكثر من متوسط الفارق في البطولة (%s)."
    % (f1(avg_champ), f1(avg_champ - avg_field), f1(avg_field)),
    "Champions win by %s points a game, %s more than the field's average margin of %s."
    % (f1(avg_champ), f1(avg_champ - avg_field), f1(avg_field)),
    chart={"type": "champion_margin"})

buckets = {"1-4": [], "5-8": [], "9-12": []}
for t in TEAMS:
    if not t["final_rank"] or not t["ppg_for_comp"]:
        continue
    if t["final_rank"] <= 4:
        buckets["1-4"].append(t["ppg_for_comp"])
    elif t["final_rank"] <= 8:
        buckets["5-8"].append(t["ppg_for_comp"])
    elif t["final_rank"] <= 12:
        buckets["9-12"].append(t["ppg_for_comp"])
means = {k: statistics.mean(v) for k, v in buckets.items() if v}
add("teams",
    "التسجيل بحسب شريحة المركز: %s نقطة للمتصدرين مقابل %s للمتأخرين"
    % (f1(means.get("1-4")), f1(means.get("9-12"))),
    "Scoring by placing band: %s points for the top four, %s for 9-12"
    % (f1(means.get("1-4")), f1(means.get("9-12"))),
    "متوسط النقاط بحسب شريحة المركز النهائي", "mean points by final-placing band",
    "— كل النسخ", "— all editions", 2024,
    [("%s" % k, k, f1(means[k]), "نقطة/مباراة", "pts/game") for k in ("1-4", "5-8", "9-12") if k in means],
    "متوسط بسيط لكل فريق-نسخة داخل الشريحة",
    "simple mean over the team-editions in each band",
    "كل فريق-نسخة يزن بالتساوي بغض النظر عن عدد مبارياته.",
    "Each team-edition weighs the same regardless of how many games it played.",
    "تسجل فرق المراكز 1-4 %s نقطة للمباراة مقابل %s لفرق 9-12، والفارق %s نقطة."
    % (f1(means.get("1-4")), f1(means.get("9-12")), f1(means.get("1-4") - means.get("9-12"))),
    "Top-four teams score %s points a game against %s for 9-12 teams, a gap of %s points."
    % (f1(means.get("1-4")), f1(means.get("9-12")), f1(means.get("1-4") - means.get("9-12"))),
    chart={"type": "bands"})

# ------------------------------------------------------------- 5. RECORDS ----
hi = max(COMP, key=lambda g: g["total"])
add("records",
    "أعلى مجموع نقاط في مباراة: %d في %s" % (hi["total"], ARABIC_EDITION[hi["season"]]),
    "Highest-scoring game: %d points at %s" % (hi["total"], ENGLISH_EDITION[hi["season"]]),
    "مجموع نقاط الفريقين", "combined points",
    "%s ضد %s — %s" % (TEAM_AR.get(hi["team_a"], hi["team_a"]), TEAM_AR.get(hi["team_b"], hi["team_b"]),
                       ARABIC_EDITION[hi["season"]]),
    "%s v %s — %s" % (hi["team_a"], hi["team_b"], ENGLISH_EDITION[hi["season"]]), hi["season"],
    [("النتيجة", "score", "%d-%d" % (hi["score_a"], hi["score_b"]), hi["date"], hi["date"]),
     ("المجموع", "total", f0(hi["total"]), "نقطة", "points"),
     ("الفارق", "margin", f0(hi["margin"]), "نقطة", "points"),
     ("الجولة", "round", hi["round"], "", "")],
    "%d + %d = %d" % (hi["score_a"], hi["score_b"], hi["total"]),
    "%d + %d = %d" % (hi["score_a"], hi["score_b"], hi["total"]),
    "المباريات المنسحبة مستبعدة لأن نتائجها المسجلة (2-0) ليست نتيجة لعب حقيقية.",
    "Forfeits are excluded because their recorded 2-0 is not a played result.",
    "أعلى مجموع في %d مباراة هو %d نقطة، والنتيجة %d-%d في %s."
    % (len(COMP), hi["total"], hi["score_a"], hi["score_b"], hi["date"]),
    "Across %d played games the highest total is %d, in the %d-%d game of %s."
    % (len(COMP), hi["total"], hi["score_a"], hi["score_b"], hi["date"]),
    chart={"type": "record_game", "game_id": hi["game_id"]})

lo = min(COMP, key=lambda g: g["total"])
add("records",
    "أقل مجموع نقاط في مباراة: %d في %s" % (lo["total"], ARABIC_EDITION[lo["season"]]),
    "Lowest-scoring game: %d points at %s" % (lo["total"], ENGLISH_EDITION[lo["season"]]),
    "مجموع نقاط الفريقين", "combined points",
    "%s ضد %s — %s" % (TEAM_AR.get(lo["team_a"], lo["team_a"]), TEAM_AR.get(lo["team_b"], lo["team_b"]),
                       ARABIC_EDITION[lo["season"]]),
    "%s v %s — %s" % (lo["team_a"], lo["team_b"], ENGLISH_EDITION[lo["season"]]), lo["season"],
    [("النتيجة", "score", "%d-%d" % (lo["score_a"], lo["score_b"]), lo["date"], lo["date"]),
     ("المجموع", "total", f0(lo["total"]), "نقطة", "points"),
     ("الفارق", "margin", f0(lo["margin"]), "نقطة", "points"),
     ("الجولة", "round", lo["round"], "", "")],
    "%d + %d = %d" % (lo["score_a"], lo["score_b"], lo["total"]),
    "%d + %d = %d" % (lo["score_a"], lo["score_b"], lo["total"]),
    "المقارنة تشمل كل المباريات الملعوبة فقط، وليس المنسحبة.",
    "Only played games are compared, never forfeits.",
    "أقل مجموع نقاط %d في مباراة %d-%d بتاريخ %s."
    % (lo["total"], lo["score_a"], lo["score_b"], lo["date"]),
    "The lowest combined total is %d, in the %d-%d game of %s."
    % (lo["total"], lo["score_a"], lo["score_b"], lo["date"]),
    chart={"type": "record_game", "game_id": lo["game_id"]})

blow = max(COMP, key=lambda g: g["margin"])
add("records",
    "أكبر فوز بفارق: %d نقطة (%s)" % (blow["margin"], ARABIC_EDITION[blow["season"]]),
    "Biggest blowout: %d points at %s" % (blow["margin"], ENGLISH_EDITION[blow["season"]]),
    "فارق النقاط", "point margin",
    "%s ضد %s — %s" % (TEAM_AR.get(blow["team_a"], blow["team_a"]), TEAM_AR.get(blow["team_b"], blow["team_b"]),
                       ARABIC_EDITION[blow["season"]]),
    "%s v %s — %s" % (blow["team_a"], blow["team_b"], ENGLISH_EDITION[blow["season"]]), blow["season"],
    [("النتيجة", "score", "%d-%d" % (blow["score_a"], blow["score_b"]), blow["date"], blow["date"]),
     ("الفارق", "margin", f0(blow["margin"]), "نقطة", "points"),
     ("المجموع", "total", f0(blow["total"]), "نقطة", "points")],
    "%d − %d = %d" % (max(blow["score_a"], blow["score_b"]), min(blow["score_a"], blow["score_b"]), blow["margin"]),
    "%d − %d = %d" % (max(blow["score_a"], blow["score_b"]), min(blow["score_a"], blow["score_b"]), blow["margin"]),
    "الفارق يُحسب بالقيمة المطلقة حتى لو كان الفائز هو الفريق ب.",
    "The margin is absolute, whichever side won.",
    "أكبر فارق في الأرشيف %d نقطة في مباراة %d-%d بين %s و%s."
    % (blow["margin"], blow["score_a"], blow["score_b"], blow["team_a"], blow["team_b"]),
    "The largest margin is %d in the %d-%d game between %s and %s."
    % (blow["margin"], blow["score_a"], blow["score_b"], blow["team_a"], blow["team_b"]),
    chart={"type": "record_game", "game_id": blow["game_id"]})

close = min(COMP, key=lambda g: g["margin"])
add("records",
    "أقرب مباراة: فارق %d نقطة" % close["margin"],
    "Closest game: a %d-point margin" % close["margin"],
    "أقل فارق نقاط في مباراة", "smallest winning margin",
    "%s ضد %s — %s" % (TEAM_AR.get(close["team_a"], close["team_a"]), TEAM_AR.get(close["team_b"], close["team_b"]),
                       ARABIC_EDITION[close["season"]]),
    "%s v %s — %s" % (close["team_a"], close["team_b"], ENGLISH_EDITION[close["season"]]), close["season"],
    [("النتيجة", "score", "%d-%d" % (close["score_a"], close["score_b"]), close["date"], close["date"]),
     ("الفارق", "margin", f0(close["margin"]), "نقطة", "points"),
     ("الجولة", "round", close["round"], "", "")],
    "%d − %d = %d" % (max(close["score_a"], close["score_b"]), min(close["score_a"], close["score_b"]), close["margin"]),
    "%d − %d = %d" % (max(close["score_a"], close["score_b"]), min(close["score_a"], close["score_b"]), close["margin"]),
    "كرة السلة لا تنتهي بالتعادل، فأقل فارق ممكن هو نقطة واحدة؛ أول مباراة بهذا الفارق تُعرض هنا.",
    "Basketball cannot end level, so one point is the smallest possible margin; the first such game is shown.",
    "أقرب مباراة انتهت %d-%d بفارق %d نقطة، وعدد المباريات بفارق نقطة واحدة هو %d."
    % (close["score_a"], close["score_b"], close["margin"], sum(1 for g in COMP if g["margin"] == 1)),
    "The closest game finished %d-%d; %d games in the archive were decided by a single point."
    % (close["score_a"], close["score_b"], sum(1 for g in COMP if g["margin"] == 1)),
    chart={"type": "close_games"})

ots = [g for g in GAMES if (g.get("period") or "").startswith("OT")]
add("records",
    "الوقت الإضافي: %d مباراة مسجلة" % len(ots),
    "Overtime: %d recorded games" % len(ots),
    "عدد المباريات التي امتدت لوقت إضافي", "games that went to overtime",
    "— كل النسخ", "— all editions", 2024,
    [("مباريات إضافية", "overtime games", len(ots), "مباراة", "games"),
     ("من إجمالي المباريات", "share of all games", f1(100.0 * len(ots) / len(GAMES)), "%", "%"),
     ("إضافيين مرتين", "double overtime", sum(1 for g in ots if g["period"] == "OT2"), "مباراة", "games")],
    "%d ÷ %d × 100 = %s%%" % (len(ots), len(GAMES), f1(100.0 * len(ots) / len(GAMES))),
    "%d ÷ %d × 100 = %s%%" % (len(ots), len(GAMES), f1(100.0 * len(ots) / len(GAMES))),
    "حقل currentPeriod في المصدر يسجل Q2 لأغلب مباريات ما قبل 2000، لذا العدد المذكور هو حد أدنى لا حد أقصى.",
    "The source's currentPeriod field reads Q2 for most pre-2000 games, so this count is a floor, not a ceiling.",
    "%d مباراة فقط تحمل علامة وقت إضافي صريحة في المصدر، أي %s%% من الأرشيف."
    % (len(ots), f1(100.0 * len(ots) / len(GAMES))),
    "Only %d games carry an explicit overtime marker in the source, %s%% of the archive."
    % (len(ots), f1(100.0 * len(ots) / len(GAMES))),
    "غياب العلامة لا يعني عدم وجود وقت إضافي، بل يعني أن المصدر لم يسجله.",
    "A missing marker does not mean no overtime was played; it means the source did not record one.")

best_ed_ppg = max(EDS.values(), key=lambda e: e["ppg_team"] or 0)
worst_ed_ppg = min(EDS.values(), key=lambda e: e["ppg_team"] or 999)
add("records",
    "أعلى نسخة تسجيلًا: %s بـ%s نقطة، وأقلها %s بـ%s"
    % (ARABIC_EDITION[best_ed_ppg["season"]], f1(best_ed_ppg["ppg_team"]),
       ARABIC_EDITION[worst_ed_ppg["season"]], f1(worst_ed_ppg["ppg_team"])),
    "The highest-scoring edition is %s (%s), the lowest %s (%s)"
    % (ENGLISH_EDITION[best_ed_ppg["season"]], f1(best_ed_ppg["ppg_team"]),
       ENGLISH_EDITION[worst_ed_ppg["season"]], f1(worst_ed_ppg["ppg_team"])),
    "متوسط نقاط الفريق في المباراة", "points per team per game",
    "— %d و%d" % (best_ed_ppg["season"], worst_ed_ppg["season"]),
    "— %d and %d" % (best_ed_ppg["season"], worst_ed_ppg["season"]), best_ed_ppg["season"],
    [("%d" % best_ed_ppg["season"], str(best_ed_ppg["season"]), f1(best_ed_ppg["ppg_team"]), "نقطة", "pts"),
     ("%d" % worst_ed_ppg["season"], str(worst_ed_ppg["season"]), f1(worst_ed_ppg["ppg_team"]), "نقطة", "pts"),
     ("الفارق", "gap", f1(best_ed_ppg["ppg_team"] - worst_ed_ppg["ppg_team"]), "نقطة", "pts")],
    "%s − %s = %s" % (f1(best_ed_ppg["ppg_team"]), f1(worst_ed_ppg["ppg_team"]),
                      f1(best_ed_ppg["ppg_team"] - worst_ed_ppg["ppg_team"])),
    "%s − %s = %s" % (f1(best_ed_ppg["ppg_team"]), f1(worst_ed_ppg["ppg_team"]),
                      f1(best_ed_ppg["ppg_team"] - worst_ed_ppg["ppg_team"])),
    "الفارق بين النسختين يعكس تغيّر قواعد اللعب وقيمة الرمية، لا تغيّر مهارة اللاعبين وحدها.",
    "The gap between editions reflects rule and shot-value changes, not player skill alone.",
    "الفرق بين أعلى وأقل نسخة %s نقطة للمباراة، وهو أكبر من الفرق بين بطل ومتوسط البطولة في أي نسخة."
    % f1(best_ed_ppg["ppg_team"] - worst_ed_ppg["ppg_team"]),
    "The spread between the best and worst editions is %s points a game."
    % f1(best_ed_ppg["ppg_team"] - worst_ed_ppg["ppg_team"]),
    chart={"type": "edition_ppg"})

print("records appended: %d" % len(OUT))
