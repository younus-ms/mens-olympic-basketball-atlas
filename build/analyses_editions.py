#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyses_editions.py -- sections 3 (tournaments) and 4 (teams and champions)."""
import statistics

from analyses_core import (add, f1, f0, signed, sign_word, TEAM_AR, ARABIC_EDITION,
                           ENGLISH_EDITION, GAMES, TEAMS, EDS, MEDALS, OUT)

ALL_PPG = [e["ppg_team"] for e in EDS.values() if e["ppg_team"]]
MEAN_PPG = statistics.mean(ALL_PPG)


# --------------------------------------------------------- 3. TOURNAMENTS ----
for season in sorted(EDS):
    ed = EDS[season]
    ed_ar, ed_en = ARABIC_EDITION[season], ENGLISH_EDITION[season]
    champ = ed["champion"]
    champ_ar = TEAM_AR.get(champ, champ)
    diff = (ed["ppg_team"] - MEAN_PPG) if ed["ppg_team"] else None
    figs = [
        ("فرق", "teams", ed["teams"], "فريق", "teams"),
        ("مباريات", "games", ed["games"], "مباراة", "games"),
        ("إجمالي النقاط", "total points", f0(ed["points_total"]), "نقطة", "points"),
        ("نقاط الفريق/مباراة", "points per team per game", f1(ed["ppg_team"]), "نقطة", "pts"),
        ("متوسط الفارق", "average margin", f1(ed["margin_mean"]), "نقطة", "pts"),
        ("البطل", "champion", {"ar": champ_ar, "en": champ or "—"}, "", ""),
    ]
    if ed["forfeit_games"]:
        figs.append(("مباريات منسحبة", "forfeit games", ed["forfeit_games"], "مباراة", "games"))
    add("editions",
        "%s: %d فريقًا و%d مباراة بمعدل %s نقطة" % (ed_ar, ed["teams"], ed["games"], f1(ed["ppg_team"])),
        "%s: %d teams, %d games, %s points a team" % (ed_en, ed["teams"], ed["games"], f1(ed["ppg_team"])),
        "متوسط نقاط الفريق في المباراة", "points per team per game",
        "— " + ed_ar, "— " + ed_en, season,
        figs,
        "%s ÷ (2 × %d) = %s" % (f0(ed["points_total"]), ed["games"], f1(ed["ppg_team"])),
        "%s ÷ (2 × %d) = %s" % (f0(ed["points_total"]), ed["games"], f1(ed["ppg_team"])),
        "كل مباراة تُسهم بنقطتين في المقام لأن كل مباراة فيها فريقان؛ المباريات المنسحبة مستبعدة من هذا المتوسط.",
        "Each game contributes two team-scores, hence 2 × games in the denominator; forfeits are excluded from this average.",
        "بلغ متوسط الفريق %s نقطة في %s، وهو %s من متوسط كل النسخ (%s)، وفاز باللقب %s."
        % (f1(ed["ppg_team"]), ed_ar, sign_word(diff, "ar"), f1(MEAN_PPG), champ_ar),
        "Teams averaged %s points at %s, %s the all-edition mean of %s, and %s won the title."
        % (f1(ed["ppg_team"]), ed_en, sign_word(diff, "en"), f1(MEAN_PPG), champ or "—"),
        ("في هذه النسخة %d مباراة منسحبة مسجلة بنتيجة 2-0 أو 20-0 ولم تُلعب." % ed["forfeit_games"])
        if ed["forfeit_games"] else None,
        ("This edition records %d forfeited games scored 2-0 or 20-0 that were never played." % ed["forfeit_games"])
        if ed["forfeit_games"] else None,
        chart={"type": "edition", "season": season})

# eras
eras = [("1952-1972", 1952, 1972), ("1976-1992", 1976, 1992), ("1996-2024", 1996, 2024)]
for label, a, b in eras:
    es = [EDS[s] for s in sorted(EDS) if a <= s <= b]
    ppg = statistics.mean([e["ppg_team"] for e in es if e["ppg_team"]])
    fg = statistics.mean([e["fg_pct"] for e in es if e["fg_pct"]]) if any(e["fg_pct"] for e in es) else None
    tp = statistics.mean([e["tpa_pg"] for e in es if e["tpa_pg"]]) if any(e["tpa_pg"] for e in es) else None
    mg = statistics.mean([e["margin_mean"] for e in es if e["margin_mean"]])
    add("editions",
        "العصر %s: %s نقطة للفريق و%s رمية ثلاثية للمباراة" % (label, f1(ppg), f1(tp) if tp else "بلا"),
        "The %s era: %s points a team and %s three-point attempts a game" % (label, f1(ppg), f1(tp) if tp else "no"),
        "متوسطات العصر", "era averages",
        "— %s" % label, "— %s" % label, b,
        [("نسخ", "editions", len(es), "نسخة", "editions"),
         ("نقاط/فريق/مباراة", "points per team per game", f1(ppg), "نقطة", "pts"),
         ("دقة التصويب", "field-goal accuracy", f1(fg) if fg else "غير متاح", "%", "%"),
         ("رميات ثلاثية/مباراة", "three-point attempts per game", f1(tp) if tp else "غير موجود", "رمية", "attempts"),
         ("متوسط الفارق", "average margin", f1(mg), "نقطة", "pts")],
        "متوسط بسيط لنسخ العصر (%d نسخة)" % len(es),
        "simple mean across the %d editions of the era" % len(es),
        "المتوسط غير مرجّح بعدد المباريات، فنسخة صغيرة مثل 2021 تزن مثل نسخة 1952 الكبيرة.",
        "The mean is not weighted by games, so a small edition such as 2021 weighs the same as the large 1952 one.",
        "في %s بلغ متوسط الفريق %s نقطة، ودقة التصويب %s، والرميات الثلاثية %s للمباراة."
        % (label, f1(ppg), f1(fg) if fg else "غير مسجلة", f1(tp) if tp else "غير موجودة"),
        "Across %s teams averaged %s points, shot %s and attempted %s three-pointers a game."
        % (label, f1(ppg), f1(fg) if fg else "an unrecorded rate", f1(tp) if tp else "no three-pointers"),
        ("الرميات الثلاثية غير موجودة قبل 1984 لأن الاتحاد الدولي لم يعتمد القوس قبل ذلك." if b <= 1972 else None),
        ("Three-pointers do not exist before 1984 because FIBA had not adopted the arc." if b <= 1972 else None),
        chart={"type": "era", "from": a, "to": b})

# ------------------------------------------------------------- 4. TEAMS ------
champ_count = {}
for ed in EDS.values():
    if ed["champion"]:
        champ_count[ed["champion"]] = champ_count.get(ed["champion"], 0) + 1
champ_sorted = sorted(champ_count.items(), key=lambda kv: -kv[1])
add("teams",
    "الأبطال: %d لقبًا ل%d دولة في %d نسخة" % (sum(champ_count.values()), len(champ_count), len(EDS)),
    "Champions: %d titles for %d nations across %d tournaments"
    % (sum(champ_count.values()), len(champ_count), len(EDS)),
    "عدد الألقاب لكل منتخب", "titles per nation",
    "— كل النسخ", "— all editions", 2024,
    [("%s" % TEAM_AR.get(c, c), c, n, "لقب", "titles") for c, n in champ_sorted],
    " + ".join(str(n) for _, n in champ_sorted) + " = %d" % sum(champ_count.values()),
    " + ".join(str(n) for _, n in champ_sorted) + " = %d" % sum(champ_count.values()),
    "اللقب يُنسب إلى الفريق صاحب المركز الأول في قائمة الترتيب النهائي لتلك النسخة.",
    "A title goes to the team with final placing 1 in that edition's standings.",
    "فازت الولايات المتحدة بـ%d لقبًا من %d، مقابل %d للاتحاد السوفيتي و%d لكل من يوغوسلافيا والأرجنتين."
    % (champ_count.get("USA", 0), len(EDS), champ_count.get("URS", 0),
       champ_count.get("YUG", 0)),
    "The United States won %d of %d titles, the Soviet Union %d, Yugoslavia and Argentina %d each."
    % (champ_count.get("USA", 0), len(EDS), champ_count.get("URS", 0), champ_count.get("YUG", 0)),
    chart={"type": "titles"})

for code in ("USA", "URS", "YUG"):
    rows = [t for t in TEAMS if t["code"] == code]
    g = sum(t["games"] for t in rows)
    w = sum(t["wins"] for t in rows)
    pts = sum(t["pts_for"] for t in rows)
    pa = sum(t["pts_against"] for t in rows)
    add("teams",
        "%s في الأرشيف: %d فوز من %d مباراة" % (TEAM_AR.get(code, code), w, g),
        "%s in the archive: %d wins from %d games" % (code, w, g),
        "نسبة الفوز وفارق النقاط", "win share and point margin",
        "%s — %d نسخة" % (TEAM_AR.get(code, code), len(rows)),
        "%s — %d editions" % (code, len(rows)), max(t["season"] for t in rows),
        [("نسخ", "editions", len(rows), "نسخة", "editions"),
         ("مباريات", "games", g, "مباراة", "games"),
         ("نسبة الفوز", "win share", f1(100.0 * w / g), "%", "%"),
         ("نقاط/مباراة", "points per game", f1(pts / g), "نقطة", "pts"),
         ("فارق/مباراة", "margin per game", "%+.1f" % ((pts - pa) / g), "نقطة", "pts")],
        "%d ÷ %d × 100 = %s%%" % (w, g, f1(100.0 * w / g)),
        "%d ÷ %d × 100 = %s%%" % (w, g, f1(100.0 * w / g)),
        "كل نسخ الفريق في الأرشيف تُجمع معًا، بغض النظر عن تغيّر اسم الدولة أو نظامها السياسي.",
        "All of the team's editions in the archive are pooled, whatever the state's later name or system.",
        "%s فازت في %s%% من مبارياتها بفارق %s نقطة للمباراة."
        % (TEAM_AR.get(code, code), f1(100.0 * w / g), f1((pts - pa) / g)),
        "%s won %s%% of its games by an average margin of %s points."
        % (code, f1(100.0 * w / g), f1((pts - pa) / g)))

top_medals = MEDALS[:5]
add("teams",
    "جدول الميداليات: %d ذهبية ل%d دولة" % (top_medals[0]["gold"], len(MEDALS)),
    "The medal table: %d golds for %d nations" % (top_medals[0]["gold"], len(MEDALS)),
    "الميداليات بحسب جدول المصدر", "medals per the source's table",
    "— كل الأولمبياد", "— all Games", 2024,
    [("%s" % TEAM_AR.get(m["code"], m["code"]), m["code"],
      "%d/%d/%d" % (m["gold"] or 0, m["silver"] or 0, m["bronze"] or 0), "ذهب/فضة/برونز", "gold/silver/bronze")
     for m in top_medals],
    "عدد الذهبيات = مجموع totalFirstRank في جدول المصدر",
    "golds = the sum of totalFirstRank in the source's table",
    "الجدول يشمل أولمبياد 1936 و1948 وهما غير موجودين في بيانات المباريات، فعدد المشاركات قد يزيد عن عدد النسخ في الأرشيف.",
    "The table includes 1936 and 1948, which are absent from the game data, so participation counts can exceed the editions in this archive.",
    "تتصدر الولايات المتحدة الجدول بـ%d ذهبية، ثم الاتحاد السوفيتي بـ%d، ثم يوغوسلافيا بـ%d."
    % (top_medals[0]["gold"], MEDALS[1]["gold"], MEDALS[2]["gold"]),
    "The United States lead with %d golds, ahead of the Soviet Union (%d) and Yugoslavia (%d)."
    % (top_medals[0]["gold"], MEDALS[1]["gold"], MEDALS[2]["gold"]),
    "الميداليات محسوبة على كل تاريخ الأولمبياد بينما مباريات هذا الأرشيف تبدأ 1952.",
    "Medals span every Olympic tournament while this archive's games start in 1952.",
    chart={"type": "medals"})


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return num / den if den else None


pairs = [(t["final_rank"], t["ppg_for_comp"]) for t in TEAMS
         if t["final_rank"] and t["ppg_for_comp"]]
r_rank = pearson([p[0] for p in pairs], [p[1] for p in pairs])
add("teams",
    "علاقة المركز النهائي بمعدل التسجيل: معامل ارتباط %s" % f1(r_rank, 2),
    "Final placing against scoring rate: a correlation of %s" % f1(r_rank, 2),
    "معامل ارتباط بيرسون", "Pearson correlation coefficient",
    "— %d فريق-نسخة" % len(pairs), "— %d team-editions" % len(pairs), 2024,
    [("عدد المشاهدات", "observations", len(pairs), "فريق-نسخة", "team-editions"),
     ("المعامل", "coefficient", f1(r_rank, 2), "", ""),
     ("المعامل مربعًا", "coefficient squared", f1(r_rank * r_rank, 3), "", "")],
    "r = Σ[(x−x̄)(y−ȳ)] ÷ √[Σ(x−x̄)² × Σ(y−ȳ)²] = %s" % f1(r_rank, 2),
    "r = Σ[(x−x̄)(y−ȳ)] ÷ √[Σ(x−x̄)² × Σ(y−ȳ)²] = %s" % f1(r_rank, 2),
    "المركز 1 هو الأفضل، لذا ارتباط سالب قوي يعني أن تسجيل النقاط يرتبط بمركز أفضل؛ الارتباط لا يثبت السببية.",
    "Placing 1 is best, so a strong negative r means higher scoring goes with better placings; correlation is not causation.",
    "المعامل %s يعني أن %s%% من تباين المركز يفسّره معدل التسجيل وحده، والباقي يعود للدفاع والقرعة والمستوى."
    % (f1(r_rank, 2), f1(100 * r_rank * r_rank, 1)),
    "The coefficient %s means scoring rate alone explains %s%% of the variation in placing; defence, the draw and team strength account for the rest."
    % (f1(r_rank, 2), f1(100 * r_rank * r_rank, 1)),
    chart={"type": "scatter_rank"})

best_ts = max([t for t in TEAMS if t.get("ts_pct") and t["games_comp"] >= 4], key=lambda t: t["ts_pct"])
add("teams",
    "أعلى كفاءة تسديد: %s في %s بنسبة %s%%" % (TEAM_AR.get(best_ts["code"], best_ts["code"]),
                                                ARABIC_EDITION[best_ts["season"]], f1(best_ts["ts_pct"])),
    "The most efficient shooting: %s at %s, %s%% true shooting"
    % (best_ts["code"], ENGLISH_EDITION[best_ts["season"]], f1(best_ts["ts_pct"])),
    "نسبة التسديد الحقيقية TS%%", "true shooting percentage",
    "%s — %s" % (TEAM_AR.get(best_ts["code"], best_ts["code"]), ARABIC_EDITION[best_ts["season"]]),
    "%s — %s" % (best_ts["code"], ENGLISH_EDITION[best_ts["season"]]), best_ts["season"],
    [("نقاط", "points", f0(best_ts["t_pts"]), "نقطة", "points"),
     ("تصويبات محاولة", "field goals attempted", f0(best_ts["t_fga"]), "تصويبة", "attempts"),
     ("رميات حرة محاولة", "free throws attempted", f0(best_ts["t_fta"]), "رمية", "free throws"),
     ("TS%", "true shooting", f1(best_ts["ts_pct"]), "%", "%")],
    "%s ÷ (2 × (%s + 0.44 × %s)) × 100 = %s%%"
    % (f0(best_ts["t_pts"]), f0(best_ts["t_fga"]), f0(best_ts["t_fta"]), f1(best_ts["ts_pct"])),
    "%s ÷ (2 × (%s + 0.44 × %s)) × 100 = %s%%"
    % (f0(best_ts["t_pts"]), f0(best_ts["t_fga"]), f0(best_ts["t_fta"]), f1(best_ts["ts_pct"])),
    "المعامل 0.44 تقدير شائع لتحويل الرمية الحرة إلى ما يعادل محاولة تسجيل، ويُطبَّق هنا على كل الفرق بالتساوي.",
    "The 0.44 weight is the standard estimate that converts a free throw into an equivalent scoring attempt; it is applied to every team alike.",
    "%s في %s هي أعلى كفاءة تسديد في الأرشيف بين الفرق التي لعبت 4 مباريات على الأقل."
    % (TEAM_AR.get(best_ts["code"], best_ts["code"]), ARABIC_EDITION[best_ts["season"]]),
    "%s at %s posted the archive's best true-shooting rate among teams with at least four games."
    % (best_ts["code"], ENGLISH_EDITION[best_ts["season"]]),
    chart={"type": "ts_leaders"})

print("editions + teams part A appended: %d" % len(OUT))
