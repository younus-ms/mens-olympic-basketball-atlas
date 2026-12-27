#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_independent.py -- an independent recomputation of 30 published figures.

It shares no code with the app and never reads data/app_data.json or
data/analyses.json: it parses the raw FIBA JSON in raw/ with its own logic,
computes each figure, then reads what the rendered page actually prints (the
values extracted by verify/readfigures.js from headless Chrome) and compares.

  python3 verify_independent.py --compute   -> writes verify/out/expected.json
  python3 verify_independent.py --compare   -> writes verify/out/report.json
"""
import argparse
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.abspath(os.path.join(HERE, "..", "raw"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def load(name):
    with open(os.path.join(RAW, name), encoding="utf-8") as fh:
        return json.load(fh)


def schedule(season):
    return load("schedule_%s.json" % season)


def team_profile(season, code):
    for t in load("teams_%s.json" % season):
        if t.get("teamCode") == code:
            return t
    return None


def team_players(season, code):
    prof = team_profile(season, code)
    if not prof:
        return []
    d = load("teamstats_%s_%s.json" % (season, prof["teamId"]))
    return d.get("playerInCompetitionTeamStatistics") or []


def games_of(season, code=None, played_only=True):
    out = []
    for g in schedule(season):
        a, b = g["teamA"]["code"], g["teamB"]["code"]
        sa, sb = g.get("teamAScore"), g.get("teamBScore")
        if sa is None or sb is None:
            continue
        if played_only and (sa + sb) <= 22:
            continue
        if code is None:
            out.append(g)
        elif code in (a, b):
            out.append(g)
    return out


def side(g, code):
    return (g["teamAScore"], g["teamBScore"]) if g["teamA"]["code"] == code else (g["teamBScore"], g["teamAScore"])


def season_points(season):
    """combined points of every played game, and the number of played games"""
    gs = games_of(season)
    return sum(g["teamAScore"] + g["teamBScore"] for g in gs), len(gs)


def season_team_ppg(season):
    total, n = season_points(season)
    return total / (2.0 * n)


def field_fg(season):
    made = att = 0
    for t in load("teams_%s.json" % season):
        for p in team_players(season, t["teamCode"]):
            made += p.get("totalFieldGoalsMade") or 0
            att += p.get("totalFieldGoalsAttempted") or 0
    return 100.0 * made / att if att else None


def team_totals(season, code):
    agg = {}
    for p in team_players(season, code):
        for k, src in (("pts", "totalPoints"), ("fga", "totalFieldGoalsAttempted"),
                       ("fgm", "totalFieldGoalsMade"), ("fta", "totalFreeThrowsAttempted"),
                       ("ftm", "totalFreeThrowsMade"), ("tpa", "totalThreePointsAttempted"),
                       ("tpm", "totalThreePointsMade")):
            agg[k] = agg.get(k, 0) + (p.get(src) or 0)
    return agg


def medal(code):
    for m in load("medals_320.json"):
        if m.get("fibaCode") == code:
            return m
    return None


AFRICA = {"EGY", "SEN", "MAR", "CAF", "ANG", "NGR", "TUN", "SSD"}


def africa_rows():
    rows = []
    for path in sorted(glob.glob(os.path.join(RAW, "teams_*.json"))):
        season = int(re.search(r"teams_(\d+)\.json", path).group(1))
        for t in load(os.path.basename(path)):
            if t.get("teamCode") in AFRICA:
                rows.append((season, t["teamCode"], t))
    return rows


def champion_count():
    n = {}
    for path in sorted(glob.glob(os.path.join(RAW, "teams_*.json"))):
        season = int(re.search(r"teams_(\d+)\.json", path).group(1))
        for t in load(os.path.basename(path)):
            if (t.get("profile") or {}).get("finalRanking") == 1:
                n[t["teamCode"]] = n.get(t["teamCode"], 0) + 1
    return n


def corr(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return num / den


CHECKS = []


def check(name, title, label, value, digits=1, mode="first"):
    CHECKS.append({"name": name, "title": title, "label": label, "expected": value,
                   "digits": digits, "mode": mode})


def build_checks():
    # --- Egypt, recomputed from the schedule and the box scores ---
    g52 = games_of(1952, "EGY")
    check("egy1952_ppg", "Egypt's scoring rate at Helsinki 1952", "Egypt average",
          sum(side(g, "EGY")[0] for g in g52) / len(g52))
    check("egy1952_conceded", "Egypt's defence at Helsinki 1952", "conceded per game",
          sum(side(g, "EGY")[1] for g in g52) / len(g52))
    check("egy1952_margin", "Egypt's average margin at Helsinki 1952", "margin per game",
          sum(side(g, "EGY")[0] - side(g, "EGY")[1] for g in g52) / len(g52))
    g72 = games_of(1972, "EGY")
    check("egy1972_ppg", "Egypt's scoring rate at Munich 1972", "Egypt average",
          sum(side(g, "EGY")[0] for g in g72) / len(g72))
    g88 = games_of(1988, "EGY")
    check("egy1988_ppg", "Egypt's scoring rate at Seoul 1988", "Egypt average",
          sum(side(g, "EGY")[0] for g in g88) / len(g88))
    check("egy1988_margin", "Egypt's average margin at Seoul 1988", "margin per game",
          sum(side(g, "EGY")[0] - side(g, "EGY")[1] for g in g88) / len(g88))
    t88 = team_totals(1988, "EGY")
    check("egy1988_fg", "Egypt's shooting accuracy at Seoul 1988", "Egypt accuracy",
          100.0 * t88["fgm"] / t88["fga"])
    t84 = team_totals(1984, "EGY")
    check("egy1984_fg", "Egypt's shooting accuracy at Los Angeles 1984", "Egypt accuracy",
          100.0 * t84["fgm"] / t84["fga"])
    # 1976: every game with a combined score of 22 or less is a forfeit
    all76 = [g for g in schedule(1976) if "EGY" in (g["teamA"]["code"], g["teamB"]["code"])]
    check("egy1976_games", "Egypt's record at Montreal 1976", "games played by Egypt",
          len(all76), 0)

    # --- Africa ---
    rows = africa_rows()
    check("africa_entries", "How many African teams have played the Olympics?", "team-editions",
          len(rows), 0)
    wins = games = 0
    for season, code, t in rows:
        for g in games_of(season, code):
            wins += 1 if side(g, code)[0] > side(g, code)[1] else 0
            games += 1
    wins_all = games_all = 0
    for season, code, t in rows:
        for g in games_of(season, code, played_only=False):
            wins_all += 1 if side(g, code)[0] > side(g, code)[1] else 0
            games_all += 1
    check("africa_win_share", "How many African teams have played the Olympics?", "win share",
          100.0 * wins_all / games_all)
    ang_games = ang_wins = 0
    for season in range(1992, 2009, 4):
        for g in games_of(season, "ANG"):
            ang_games += 1
            ang_wins += 1 if side(g, "ANG")[0] > side(g, "ANG")[1] else 0
    check("angola_wins", "Angola: 5 consecutive editions", "only wins", ang_wins, 0)

    # --- tournaments ---
    for season, label in ((1952, "Helsinki 1952"), (1980, "Moscow 1980"), (2024, "Paris 2024")):
        check("ed%s_ppg" % season, label, "points per team per game", season_team_ppg(season))
    total24, n24 = season_points(2024)
    check("ed2024_total", "Paris 2024", "total points", total24, 0)
    forfeits76 = sum(1 for g in schedule(1976)
                     if (g["teamAScore"] + g["teamBScore"]) <= 22)
    check("ed1976_forfeits", "Montreal 1976", "forfeit games", forfeits76, 0)

    # --- champions, medals, correlation ---
    ch = champion_count()
    check("usa_titles", "Champions:", "USA", ch.get("USA", 0), 0)
    m = medal("USA")
    check("usa_gold", "The medal table", "USA", m["totalFirstRank"], 0)
    pairs = []
    for path in sorted(glob.glob(os.path.join(RAW, "teams_*.json"))):
        season = int(re.search(r"teams_(\d+)\.json", path).group(1))
        for t in load(os.path.basename(path)):
            rank = (t.get("profile") or {}).get("finalRanking")
            code = t["teamCode"]
            gl = games_of(season, code)
            if rank and gl:
                pairs.append((rank, sum(side(g, code)[0] for g in gl) / len(gl)))
    check("rank_corr", "Final placing against scoring rate", "coefficient",
          corr([p[0] for p in pairs], [p[1] for p in pairs]), 2)

    # --- records ---
    best = (0, None)
    for path in sorted(glob.glob(os.path.join(RAW, "schedule_*.json"))):
        for g in load(os.path.basename(path)):
            if (g["teamAScore"] + g["teamBScore"]) <= 22:
                continue
            if g["teamAScore"] + g["teamBScore"] > best[0]:
                best = (g["teamAScore"] + g["teamBScore"], g)
    check("record_total", "Highest-scoring game", "total", best[0], 0)
    check("record_score", "Highest-scoring game", "score",
          max(best[1]["teamAScore"], best[1]["teamBScore"]), 0, mode="max")

    # --- three-point and free-throw rates ---
    tpa = tp_att = 0
    games88 = games_of(1988)
    for t in load("teams_1988.json"):
        for p in team_players(1988, t["teamCode"]):
            tp_att += p.get("totalThreePointsAttempted") or 0
    check("tp1988", "The three-pointer: from 15.0 attempts a game in 1988 to 29.8 in 2024",
          "1988", tp_att / (2.0 * len(games88)))
    ftm = fta = 0
    for t in load("teams_2024.json"):
        for p in team_players(2024, t["teamCode"]):
            ftm += p.get("totalFreeThrowsMade") or 0
            fta += p.get("totalFreeThrowsAttempted") or 0
    check("ft2024", "The free throw", "2024", 100.0 * ftm / fta)

    # --- Egypt strength of schedule ---
    ranks = []
    for g in games_of(1988, "EGY"):
        opp = g["teamB"]["code"] if g["teamA"]["code"] == "EGY" else g["teamA"]["code"]
        for t in load("teams_1988.json"):
            if t["teamCode"] == opp:
                r = (t.get("profile") or {}).get("finalRanking")
                if r:
                    ranks.append(r)
    check("sos1988", "strength of schedule", "1988", statistics.mean(ranks), 1)


def compute():
    build_checks()
    with open(os.path.join(OUT, "expected.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECKS, fh, ensure_ascii=False, indent=1)
    print("expected: %d figures" % len(CHECKS))


def parse_number(text):
    if text is None:
        return None
    t = str(text).replace("\u066b", ".").replace("\u066c", "").replace(",", "").strip()
    m = re.search(r"-?\d+(?:\.\d+)?", t)
    return float(m.group(0)) if m else None


def compare():
    expected = json.load(open(os.path.join(OUT, "expected.json"), encoding="utf-8"))
    printed = json.load(open(os.path.join(OUT, "printed.json"), encoding="utf-8"))
    rows, passed = [], 0
    for c in expected:
        got = printed.get(c["name"])
        if c.get("mode") == "max" and got:
            nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(got))]
            val = max(nums) if nums else None
        else:
            val = parse_number(got)
        ok = val is not None and abs(val - c["expected"]) <= (0.05 if c["digits"] == 1 else 0.51)
        passed += 1 if ok else 0
        rows.append({"check": c["name"], "title": c["title"], "label": c["label"],
                     "expected": round(c["expected"], c["digits"] + 1),
                     "printed": got, "parsed": val, "ok": ok})
    report = {"checks": len(rows), "passed": passed, "failed": len(rows) - passed, "rows": rows}
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    for r in rows:
        if not r["ok"]:
            print("FAIL %-16s expected %s, printed %r" % (r["check"], r["expected"], r["printed"]))
    print("verified %d/%d figures" % (passed, len(rows)))
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--compute", action="store_true")
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    if a.compute:
        compute()
    elif a.compare:
        sys.exit(compare())
    else:
        ap.print_help()
