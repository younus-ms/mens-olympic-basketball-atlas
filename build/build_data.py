#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_data.py -- turn the raw FIBA GDAP JSON in ../raw into tidy CSVs plus the
single JSON the app embeds.

Inputs  (all downloaded by fetch.py, all in ../raw):
  editions_320.json           the 19 finished men's Olympic editions GDAP knows
  schedule_<season>.json      one row per game, both teams and both scores
  teams_<season>.json         one row per team, with profile (final ranking, per-game averages)
  standings_<season>.json     final ranking list
  teamstats_<season>_<id>.json  every player of that team at that edition
  medals_320.json             FIBA medal table for the family (all Olympics, incl. 1936/1948)
  ranking_world.json, ranking_africa.json  FIBA federation ranking at fetch time

Outputs (../data):
  games.csv, team_editions.csv, players.csv, editions.csv, medals.csv, app_data.json, QA.md

Nothing here guesses a value: a missing field stays empty, and every mismatch
between two raw sources is written to QA.md and flagged in app_data.json.
"""
import csv
import json
import os
import statistics
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.abspath(os.path.join(HERE, "..", "raw"))
OUT = os.path.abspath(os.path.join(HERE, "..", "data"))
os.makedirs(OUT, exist_ok=True)

AFRICA = {"EGY", "SEN", "MAR", "CAF", "ANG", "NGR", "TUN", "SSD", "RSA", "ALG", "MLI",
          "CIV", "CMR", "COD", "MOZ", "GAB", "ZIM", "CHA", "TOG", "KEN", "LBA", "SUD",
          "BUR", "GUI", "GHA", "UGA", "TAN", "ETH", "ZAM", "BOT", "MAD", "MRI"}

qa = []          # list of (severity, text)


def q(sev, text):
    qa.append((sev, text))


def load(name, default=None):
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def fnum(x):
    if x is None or x == "":
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v


def r(x, n=2):
    return None if x is None else round(float(x), n)


# ---------------------------------------------------------------- editions ---
editions_raw = load("editions_320.json", [])
used = load("_editions_used.json", [])
used_ids = {e["competitionId"]: e["season"] for e in used}

editions = []
for e in sorted(editions_raw, key=lambda x: x["season"]):
    if e["competitionId"] not in used_ids:
        continue
    editions.append({
        "season": e["season"],
        "comp": e["competitionId"],
        "name": e["officialName"],
        "start": e["start"],
        "end": e["end"],
        "status": e["status"],
        "zone": (e.get("zoneInformation") or {}).get("zoneOfficialName"),
    })
SEASONS = [e["season"] for e in editions]

# -------------------------------------------------------------------- games ---
games = []
team_games = defaultdict(list)          # (season, code) -> list of game dicts
for ed in editions:
    season, comp = ed["season"], ed["comp"]
    rows = load("schedule_%s.json" % season, [])
    seen = Counter()
    for g in rows:
        a, b = g.get("teamA") or {}, g.get("teamB") or {}
        sa, sb = fnum(g.get("teamAScore")), fnum(g.get("teamBScore"))
        key = (season, g.get("gameDateTime"), a.get("code"), b.get("code"))
        seen[key] += 1
        if seen[key] > 1:
            q("warn", "%s: duplicate game row %s (%s vs %s)" % (season, g.get("gameId"), a.get("code"), b.get("code")))
        if sa is None or sb is None:
            q("error", "%s: game %s (%s vs %s) has no score" % (season, g.get("gameId"), a.get("code"), b.get("code")))
        row = {
            "season": season, "comp": comp, "game_id": g.get("gameId"),
            "date": (g.get("gameDateTime") or "")[:10],
            "round": (g.get("round") or {}).get("roundName"),
            "round_type": (g.get("round") or {}).get("roundType"),
            "group": g.get("groupPairingCode"),
            "team_a": a.get("code"), "team_a_name": a.get("officialName"), "team_a_id": a.get("teamId"),
            "team_a_org": a.get("organisationId"),
            "team_b": b.get("code"), "team_b_name": b.get("officialName"), "team_b_id": b.get("teamId"),
            "team_b_org": b.get("organisationId"),
            "score_a": sa, "score_b": sb,
            "period": g.get("currentPeriod"),
            "venue": g.get("venueName"), "city": g.get("hostCity"), "country": g.get("hostCountryCode"),
            "spectators": fnum(g.get("spectators")), "capacity": fnum(g.get("venueCapacity")),
            "status": g.get("statusCode"),
        }
        if sa is not None and sb is not None:
            row["winner"] = row["team_a"] if sa > sb else (row["team_b"] if sb > sa else "TIE")
            row["margin"] = abs(sa - sb)
            row["total"] = sa + sb
            row["forfeit"] = row["total"] <= 22
            if sa == sb:
                q("error", "%s: game %s (%s vs %s) is a tie %s-%s, which basketball cannot end in"
                  % (season, g.get("gameId"), a.get("code"), b.get("code"), int(sa), int(sb)))
        games.append(row)
        for side, opp, code, other, sfor, sag in (("a", b, a.get("code"), b.get("code"), sa, sb),
                                                 ("b", a, b.get("code"), a.get("code"), sb, sa)):
            if code and sfor is not None:
                team_games[(season, code)].append({
                    "game_id": g.get("gameId"), "date": row["date"], "round": row["round"],
                    "opponent": other, "for": sfor, "against": sag,
                    "home": bool(row["country"] and row["country"] == code),
                    "group": row["group"],
                    "forfeit": (sfor + sag) <= 22,
                })

# -------------------------------------------------------------------- teams ---
teams = []
players = []
rank_by_team = {}
for ed in editions:
    season, comp = ed["season"], ed["comp"]
    tro = load("teams_%s.json" % season, [])
    standings = load("standings_%s.json" % season, {}) or {}
    st_rows = standings.get("standings") if isinstance(standings, dict) else None
    st_rank = {}
    if st_rows:
        for s in st_rows:
            t = (s.get("team") or {})
            if t.get("teamCode"):
                st_rank[t["teamCode"]] = s.get("finalRank")
    for t in tro:
        prof = t.get("profile") or {}
        code = t.get("teamCode") or prof.get("code")
        tid = t.get("teamId")
        gl = team_games.get((season, code), [])
        wins = sum(1 for x in gl if x["for"] > x["against"])
        losses = sum(1 for x in gl if x["for"] < x["against"])
        glc = [x for x in gl if not x.get("forfeit")]
        pts_for = sum(x["for"] for x in gl)
        pts_against = sum(x["against"] for x in gl)
        row = {
            "season": season, "comp": comp, "team_id": tid, "org_id": t.get("organisationId"),
            "code": code, "name": prof.get("name") or t.get("shortName"),
            "final_rank": prof.get("finalRanking"),
            "standings_rank": st_rank.get(code),
            "games": len(gl), "wins": wins, "losses": losses,
            "games_comp": len(glc), "forfeits": len(gl) - len(glc),
            "pts_for": pts_for, "pts_against": pts_against,
            "ppg_for": r(pts_for / len(gl)) if gl else None,
            "ppg_against": r(pts_against / len(gl)) if gl else None,
            "ppg_for_comp": r(sum(x["for"] for x in glc) / len(glc)) if glc else None,
            "ppg_against_comp": r(sum(x["against"] for x in glc) / len(glc)) if glc else None,
            "margin_comp": r(sum(x["for"] - x["against"] for x in glc) / len(glc)) if glc else None,
            "profile_ppg": fnum(prof.get("pointsPerGame")),
            "profile_rpg": fnum(prof.get("reboundsPerGame")),
            "profile_apg": fnum(prof.get("assistsPerGame")),
            "profile_w": prof.get("totalGamesWon"),
            "profile_l": prof.get("totalGamesLost"),
            "africa": code in AFRICA,
            "egypt": code == "EGY",
        }
        # player totals -> team totals
        pr = load("teamstats_%s_%s.json" % (season, tid), {}) or {}
        plist = pr.get("playerInCompetitionTeamStatistics") if isinstance(pr, dict) else None
        if not plist:
            q("warn", "%s: no player statistics for %s (team %s)" % (season, code, tid))
            plist = []
        agg = defaultdict(float)
        for p in plist:
            players.append({
                "season": season, "team_code": code, "team_id": tid,
                "player_id": p.get("playerId"),
                "name": ("%s %s" % (p.get("firstName") or "", p.get("lastName") or "")).strip(),
                "number": p.get("uniformNumber"),
                "games": p.get("totalGamesPlayed"),
                "ppg": fnum(p.get("pointsPerGame")), "rpg": fnum(p.get("reboundsPerGame")),
                "apg": fnum(p.get("assistsPerGame")), "mpg": r((fnum(p.get("playTimeInSecondsPerGame")) or 0) / 60.0),
                "pts": fnum(p.get("totalPoints")), "reb": fnum(p.get("totalRebounds")),
                "oreb": fnum(p.get("totalReboundsOffensive")), "dreb": fnum(p.get("totalReboundsDefensive")),
                "ast": fnum(p.get("totalAssists")), "stl": fnum(p.get("totalSteals")),
                "blk": fnum(p.get("totalBlocks")), "tov": fnum(p.get("totalTurnovers")),
                "pf": fnum(p.get("totalFouls")),
                "fgm": fnum(p.get("totalFieldGoalsMade")), "fga": fnum(p.get("totalFieldGoalsAttempted")),
                "tpm": fnum(p.get("totalThreePointsMade")), "tpa": fnum(p.get("totalThreePointsAttempted")),
                "ftm": fnum(p.get("totalFreeThrowsMade")), "fta": fnum(p.get("totalFreeThrowsAttempted")),
                "eff": fnum(p.get("totalEfficiency")),
                "secs": fnum(p.get("totalPlayTimeInSeconds")),
            })
            for k, src in (("pts", "totalPoints"), ("reb", "totalRebounds"), ("ast", "totalAssists"),
                           ("stl", "totalSteals"), ("blk", "totalBlocks"), ("tov", "totalTurnovers"),
                           ("pf", "totalFouls"), ("fgm", "totalFieldGoalsMade"), ("fga", "totalFieldGoalsAttempted"),
                           ("tpm", "totalThreePointsMade"), ("tpa", "totalThreePointsAttempted"),
                           ("ftm", "totalFreeThrowsMade"), ("fta", "totalFreeThrowsAttempted"),
                           ("oreb", "totalReboundsOffensive"), ("dreb", "totalReboundsDefensive"),
                           ("eff", "totalEfficiency"), ("secs", "totalPlayTimeInSeconds"),
                           ("t2m", "totalTwoPointsMade"), ("t2a", "totalTwoPointsAttempted")):
                v = fnum(p.get(src))
                if v is not None:
                    agg[k] += v
        row.update({("t_" + k): (r(v) if v is not None else None) for k, v in agg.items()})
        row["n_players"] = len(plist)
        row["fg_pct"] = r(100 * agg["fgm"] / agg["fga"]) if agg["fga"] else None
        row["tp_pct"] = r(100 * agg["tpm"] / agg["tpa"]) if agg["tpa"] else None
        row["ft_pct"] = r(100 * agg["ftm"] / agg["fta"]) if agg["fta"] else None
        if agg["fga"]:
            row["ts_pct"] = r(100 * agg["pts"] / (2 * (agg["fga"] + 0.44 * agg["fta"])))
            row["efg_pct"] = r(100 * (agg["fgm"] + 0.5 * agg["tpm"]) / agg["fga"])
            row["pps"] = r(agg["pts"] / agg["fga"])
        if row["games"]:
            row["tpa_pg"] = r(agg["tpa"] / row["games"])
            row["tpm_pg"] = r(agg["tpm"] / row["games"])
            row["reb_pg"] = r(agg["reb"] / row["games"])
            row["ast_pg"] = r(agg["ast"] / row["games"])
            row["tov_pg"] = r(agg["tov"] / row["games"])
            row["stl_pg"] = r(agg["stl"] / row["games"])
            row["blk_pg"] = r(agg["blk"] / row["games"])
            row["pf_pg"] = r(agg["pf"] / row["games"])
            row["fga_pg"] = r(agg["fga"] / row["games"])
            row["fta_pg"] = r(agg["fta"] / row["games"])
            row["ast_tov"] = r(agg["ast"] / agg["tov"]) if agg["tov"] else None
            row["poss_total"] = r(agg["fga"] + 0.44 * agg["fta"] - agg["oreb"] + agg["tov"])
            row["poss_pg"] = (r((agg["fga"] + 0.44 * agg["fta"] - agg["oreb"] + agg["tov"]) / len(glc))
                              if glc and agg["fga"] and agg["oreb"] else None)
        # cross-checks
        if row["games"] and row["profile_ppg"] is not None:
            if abs(row["profile_ppg"] - (row["ppg_for"] or 0)) > 0.6:
                q("warn", "%s %s: profile pointsPerGame %.2f vs schedule-computed %.2f"
                  % (season, code, row["profile_ppg"], row["ppg_for"]))
        if row["profile_w"] is not None and row["games"] and row["profile_w"] + (row["profile_l"] or 0) != row["games"]:
            q("warn", "%s %s: profile W+L=%s but schedule has %d games"
              % (season, code, (row["profile_w"] or 0) + (row["profile_l"] or 0), row["games"]))
        if row["games"] and agg.get("pts") is not None and abs(agg["pts"] - pts_for) > 1:
            q("warn", "%s %s: player total points %d vs schedule points %d"
              % (season, code, int(agg["pts"]), int(pts_for)))
        if row["final_rank"] is not None and row["standings_rank"] is not None and row["final_rank"] != row["standings_rank"]:
            q("warn", "%s %s: profile finalRanking %s vs standings list %s"
              % (season, code, row["final_rank"], row["standings_rank"]))
        teams.append(row)
        rank_by_team[(season, code)] = row["final_rank"]

# standings list coverage
for ed in editions:
    season = ed["season"]
    standings = load("standings_%s.json" % season, {}) or {}
    st_rows = standings.get("standings") if isinstance(standings, dict) else None
    n_teams = sum(1 for t in teams if t["season"] == season)
    n_st = len(st_rows or [])
    if n_st != n_teams:
        q("warn", "%s: standings list has %d teams, teams endpoint has %d" % (season, n_st, n_teams))

# ------------------------------------------------------------------ editions ---
ed_rows = []
for ed in editions:
    season = ed["season"]
    gs = [g for g in games if g["season"] == season]
    ts = [t for t in teams if t["season"] == season]
    scored = [g for g in gs if "total" in g and not g.get("forfeit")]
    forfeits = [g for g in gs if g.get("forfeit")]
    total_pts = sum(g["total"] for g in scored)
    agg = defaultdict(float)
    for t in ts:
        for k, v in t.items():
            if k.startswith("t_") and isinstance(v, (int, float)):
                agg[k] += v
    row = {
        "season": season, "comp": ed["comp"], "name": ed["name"],
        "start": ed["start"], "end": ed["end"],
        "teams": len(ts), "games": len(gs),
        "points_total": total_pts,
        "forfeit_games": len(forfeits),
        "ppg_team": r(total_pts / (2 * len(scored))) if scored else None,
        "margin_mean": r(statistics.mean([g["margin"] for g in scored])) if scored else None,
        "close_games": sum(1 for g in scored if g["margin"] <= 5),
        "blowouts": sum(1 for g in scored if g["margin"] >= 20),
        "ot_games": sum(1 for g in gs if (g.get("period") or "").startswith("OT")),
        "fg_pct": r(100 * agg["t_fgm"] / agg["t_fga"]) if agg["t_fga"] else None,
        "tp_pct": r(100 * agg["t_tpm"] / agg["t_tpa"]) if agg["t_tpa"] else None,
        "ft_pct": r(100 * agg["t_ftm"] / agg["t_fta"]) if agg["t_fta"] else None,
        "tpa_pg": r(agg["t_tpa"] / (2 * len(scored))) if scored else None,
        "tpm_pg": r(agg["t_tpm"] / (2 * len(scored))) if scored else None,
        "reb_pg": r(agg["t_reb"] / (2 * len(scored))) if scored else None,
        "ast_pg": r(agg["t_ast"] / (2 * len(scored))) if scored else None,
        "tov_pg": r(agg["t_tov"] / (2 * len(scored))) if scored else None,
        "pf_pg": r(agg["t_pf"] / (2 * len(scored))) if scored else None,
        "ts_pct": r(100 * agg["t_pts"] / (2 * (agg["t_fga"] + 0.44 * agg["t_fta"]))) if agg["t_fga"] else None,
        "champion": next((t["code"] for t in ts if t["final_rank"] == 1), None),
        "runner_up": next((t["code"] for t in ts if t["final_rank"] == 2), None),
        "third": next((t["code"] for t in ts if t["final_rank"] == 3), None),
        "africa_teams": sorted({t["code"] for t in ts if t["africa"]}),
        "egypt": any(t["egypt"] for t in ts),
        "host_country": next((g["country"] for g in gs if g.get("country")), None),
        "spectators_sum": sum(g["spectators"] for g in gs if g.get("spectators")) or None,
        "players": sum(1 for p in players if p["season"] == season),
    }
    ed_rows.append(row)

# sanity: one champion per edition
for e in ed_rows:
    if not e["champion"]:
        q("error", "%s: no team has finalRanking 1" % e["season"])

# ------------------------------------------------------------------- medals ---
medals_raw = load("medals_320.json", [])
medals = []
for m in medals_raw:
    medals.append({
        "code": m.get("fibaCode"), "name": m.get("teamName"), "org_id": m.get("organisationId"),
        "zone": m.get("teamZoneCode"),
        "gold": m.get("totalFirstRank"), "silver": m.get("totalSecondRank"),
        "bronze": m.get("totalThirdRank"), "participations": m.get("totalParticipations"),
    })
medals.sort(key=lambda m: (-(m["gold"] or 0), -(m["silver"] or 0), -(m["bronze"] or 0)))
sum_gold = sum(m["gold"] or 0 for m in medals)
q("info", "medal table: %d nations, %d gold medals listed" % (len(medals), sum_gold))

rankings = {}
for key, fn in (("world", "ranking_world.json"), ("africa", "ranking_africa.json")):
    d = load(fn, {})
    items = d.get("items") if isinstance(d, dict) else (d if isinstance(d, list) else [])
    rankings[key] = {
        "as_of": d.get("asOfDate") if isinstance(d, dict) else None,
        "zone": d.get("zoneRankingOfficialName") if isinstance(d, dict) else None,
        "items": [{"world_rank": x.get("worldRank"), "zone_rank": x.get("zoneRank"),
                   "code": x.get("fibaCode"), "name": x.get("countryName"),
                   "points": x.get("currentPoints")} for x in items],
    }

# -------------------------------------------------------------------- write ---
def write_csv(name, rows):
    if not rows:
        return
    keys = []
    for row in rows:
        for k in row:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for row in rows:
            w.writerow(row)


write_csv("games.csv", games)
write_csv("team_editions.csv", teams)
write_csv("players.csv", players)
write_csv("editions.csv", ed_rows)
write_csv("medals.csv", medals)

app = {
    "generated_from": "FIBA GDAP public API (digital-api.fiba.basketball/hapi), fetched by build/fetch.py",
    "editions": ed_rows,
    "games": games,
    "teams": teams,
    "medals": medals,
    "rankings": rankings,
    "africa_codes": sorted(AFRICA),
    "qa": [{"level": s, "text": t} for s, t in qa],
    "counts": {"editions": len(ed_rows), "games": len(games), "team_editions": len(teams),
               "players": len(players), "medals": len(medals)},
}
with open(os.path.join(OUT, "app_data.json"), "w", encoding="utf-8") as fh:
    json.dump(app, fh, ensure_ascii=False, separators=(",", ":"))

with open(os.path.join(OUT, "QA.md"), "w", encoding="utf-8") as fh:
    fh.write("# Data QA from build_data.py\n\n")
    fh.write("counts: %s\n\n" % json.dumps(app["counts"]))
    for sev in ("error", "warn", "info"):
        rows = [t for s, t in qa if s == sev]
        fh.write("## %s (%d)\n\n" % (sev, len(rows)))
        for t in rows:
            fh.write("- %s\n" % t)
        fh.write("\n")

print(json.dumps(app["counts"]))
print("QA: %d errors, %d warnings, %d notes -> %s"
      % (sum(1 for s, _ in qa if s == "error"), sum(1 for s, _ in qa if s == "warn"),
         sum(1 for s, _ in qa if s == "info"), os.path.join(OUT, "QA.md")))
