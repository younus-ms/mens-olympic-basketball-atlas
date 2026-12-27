#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch.py -- download every raw file the Olympic Basketball Atlas is built from.

Source: FIBA GDAP public data API (digital-api.fiba.basketball/hapi), the same
endpoints the hoopR / SportsDataverse `fiba_oly_*` wrappers call
(https://hoopr.sportsdataverse.org/reference/fiba_oly_competition.html).

Every request below is written out with its exact URL in `URLS` and the full URL
of each individual call is appended to raw/_manifest.tsv with its sha256, so the
download can be reproduced byte for byte.

The subscription key is the PUBLIC key that fiba.basketball ships in every page
as NEXT_CLIENT_APIM_SUBSCRIPTION_KEY. It is re-read from the live page on each
run and the documented value is used only if the page cannot be read.

Run:  python3 fetch.py [--out ../raw]
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://digital-api.fiba.basketball/hapi"
KEY_PAGE = "https://www.fiba.basketball/en"
KEY_HEADER = "Ocp-Apim-Subscription-Key"
FALLBACK_KEY = "898cd5e7389140028ecb42943c47eb74"  # public key documented by hoopR (2026-10-12)
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/129.0 Safari/537.36")

# Family id 320 = "Men's Olympic Basketball Tournament" in FIBA's competition
# marketing-name registry (the same family the hoopR fiba_oly_* aliases use).
OLY_FAMILY = 320
FIRST_SEASON = 1950

URLS = {
    "editions": API + "/getgdapcompetitionsbyseasonsandcompetitionmarketingname"
                      "?competitionMarketingNameId=320&fromSeason=1950&toSeason=2030",
    "schedule": API + "/getgdapgamesbycompetitionid?gdapCompetitionId={comp}",
    "teams": API + "/getgdapcompetitionteamsbycompetitionid?gdapCompetitionId={comp}&profile=true",
    "standings": API + "/getgdapcompetitionfinalstandingbycompetitionid?gdapCompetitionId={comp}&profile=true",
    "team_stats": API + "/getgdapcompetitionteamstatisticsbyteamid?gdapTeamId={team}",
    "medals": API + "/getgdapmedalcount?competitionMarketingNameId=320",
    "world_ranking": API + "/getgdapfederationsranking?gdapCategory=men&zoneRankingId=1",
    "africa_ranking": API + "/getgdapfederationsranking?gdapCategory=men&zoneRankingId=2",
}


def api_key():
    try:
        req = urllib.request.Request(KEY_PAGE, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            page = r.read().decode("utf-8", "replace")
        import re
        m = re.search(r'NEXT_CLIENT_APIM_SUBSCRIPTION_KEY[\\"]*:\s*[\\"]*([0-9a-f]{32})', page)
        if m:
            return m.group(1), "live page"
    except Exception as exc:  # noqa: BLE001 - the page is optional, key has a documented fallback
        print("  key page unreadable (%s); using documented public key" % exc, file=sys.stderr)
    return FALLBACK_KEY, "documented fallback"


def get(url, key, tries=4):
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                KEY_HEADER: key,
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "User-Agent": UA,
            })
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
                return raw
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + 3 * attempt)
                continue
            raise
        except Exception as exc:  # noqa: BLE001 - network flake, retried
            last = exc
            time.sleep(2 + 3 * attempt)
    raise RuntimeError("failed: %s (%s)" % (url, last))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "raw"))
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    manifest = open(os.path.join(out, "_manifest.tsv"), "w", encoding="utf-8")
    manifest.write("file\turl\tsha256\tbytes\n")

    key, src = api_key()
    print("subscription key: %s" % src)

    def save(name, url):
        body = get(url, key)
        path = os.path.join(out, name)
        with open(path, "wb") as fh:
            fh.write(body)
        manifest.write("%s\t%s\t%s\t%d\n" % (name, url, hashlib.sha256(body).hexdigest(), len(body)))
        manifest.flush()
        print("  %-34s %8d bytes" % (name, len(body)))
        return json.loads(body.decode("utf-8"))

    print("editions")
    editions = save("editions_320.json", URLS["editions"])
    playable = [e for e in editions if (e.get("status") or "").lower() in ("closed", "completed")]
    print("  %d editions listed, %d finished" % (len(editions), len(playable)))

    seasons = []
    team_jobs = []
    for e in sorted(playable, key=lambda x: x["season"]):
        comp = e["competitionId"]
        season = e["season"]
        seasons.append((season, comp))
        print("edition %s (comp %s)" % (season, comp))
        games = save("schedule_%s.json" % season, URLS["schedule"].format(comp=comp))
        teams = save("teams_%s.json" % season, URLS["teams"].format(comp=comp))
        try:
            save("standings_%s.json" % season, URLS["standings"].format(comp=comp))
        except Exception as exc:  # noqa: BLE001 - recorded, not fatal
            print("    standings unavailable: %s" % exc, file=sys.stderr)
        team_ids = sorted({t["teamId"] for t in teams if t.get("teamId")})
        print("  %d games, %d teams" % (len(games) if isinstance(games, list) else -1, len(team_ids)))
        for tid in team_ids:
            team_jobs.append(("teamstats_%s_%s.json" % (season, tid), URLS["team_stats"].format(team=tid)))
        time.sleep(0.2)

    print("team statistics (%d calls)" % len(team_jobs))
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock()

    def job(pair):
        name, url = pair
        body = get(url, key)
        with lock:
            with open(os.path.join(out, name), "wb") as fh:
                fh.write(body)
            manifest.write("%s\t%s\t%s\t%d\n" % (name, url, hashlib.sha256(body).hexdigest(), len(body)))
            manifest.flush()
        return name

    done = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(job, team_jobs):
            done += 1
            if done % 50 == 0:
                print("  %d/%d" % (done, len(team_jobs)))
    print("  %d/%d team files" % (done, len(team_jobs)))

    print("medals + ranking")
    for name, url in (("medals_320.json", URLS["medals"]),
                      ("ranking_world.json", URLS["world_ranking"]),
                      ("ranking_africa.json", URLS["africa_ranking"])):
        try:
            save(name, url)
        except Exception as exc:  # noqa: BLE001 - context only
            print("  %s unavailable: %s" % (name, exc), file=sys.stderr)

    with open(os.path.join(out, "_editions_used.json"), "w", encoding="utf-8") as fh:
        json.dump([{"season": s, "competitionId": c} for s, c in seasons], fh, indent=1)
    manifest.close()
    print("done -> %s" % out)


if __name__ == "__main__":
    main()
