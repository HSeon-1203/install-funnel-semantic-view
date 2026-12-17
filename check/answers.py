"""열 개 질문의 답을 SQL 없이 원천 CSV 에서 다시 계산한다. SQL 과 같은 실수를 하지 않도록 식도 따로 쓴다."""
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from statistics import median

RAW = Path(__file__).parents[1] / "data/raw"
KST, HOUR, DAY = timedelta(hours=9), timedelta(hours=1), timedelta(days=1)


def rows(name):
    with open(RAW / f"{name}.csv", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def when(text):
    return datetime.fromisoformat(text) + KST


def tenth(x, unit="0.1"):
    return float(Decimal(x).quantize(Decimal(unit), ROUND_HALF_UP))


def pct(a, b):
    return tenth(Decimal(100) * a / b) if b else None


def share(group, hit):
    return pct(sum(1 for p in group if hit(p)), len(group))


def mid(values):
    return tenth(median(values), "1")


def load():
    games = {g["game_id"]: g for g in rows("games")}
    ads = {c["campaign_id"]: (c["campaign_name"], c["media"]) for c in rows("campaigns")}
    born, made, entered, log = {}, defaultdict(list), defaultdict(list), defaultdict(dict)
    accounts = []
    for r in rows("raw_signups"):
        t = when(r["signed_up_at"])
        born[r["account_id"]] = t
        made[r["install_id"]].append(t)
        accounts.append((r["game_id"], r["install_id"], t.date()))
    for r in rows("raw_logins"):
        entered[r["install_id"]].append((when(r["logged_in_at"]), r["account_id"]))
    for r in rows("raw_step_logs"):
        t, mine, code = when(r["logged_at"]), log[r["install_id"]], int(r["step_code"])
        mine[code] = min(t, mine.get(code, t))

    people, day_of = [], {}
    for r in rows("raw_installs"):
        t0, g = when(r["installed_at"]), games[r["game_id"]]
        seen = datetime.fromisoformat(g["collected_until"]) - t0
        mine = sorted(t for t in made[r["install_id"]] if t <= t0 + 7 * DAY)
        day_of[r["install_id"]] = t0.date()
        people.append({
            "game": r["game_id"], "name": g["game_name"], "genre": g["genre"], "os": r["os"], "day": t0.date(), "seen": seen,
            "ad": ads.get(r["campaign_id"], ("이름 미등록",) * 2) if r["campaign_id"] else ("오가닉",) * 2,
            "wait": mine[0] - t0 if mine else None, "same_day": bool(mine) and mine[0].date() == t0.date(), "accounts": len(mine),
            "back": any(t <= t0 + DAY and born[a] < t0 for t, a in entered[r["install_id"]]),
            "countable": t0.date() >= date.fromisoformat(g["step_log_from"]) and seen >= DAY,
            "at": {c: (t - t0).total_seconds() for c, t in log[r["install_id"]].items() if t - t0 <= DAY},
        })
    return games, people, [(g, d, (d - day_of[i]).days if i in day_of else None) for g, i, d in accounts]


def signed(group, hours):
    old = [p for p in group if p["seen"] >= hours * HOUR]
    return share(old, lambda p: p["wait"] is not None and p["wait"] <= hours * HOUR)


def answers():
    games, people, accounts = load()
    order = defaultdict(list)
    for s in sorted(rows("step_master"), key=lambda s: int(s["step_order"])):
        order[s["game_id"], s["line"]].append((int(s["step_code"]), s["step_name"]))
    pick = lambda a, b, **k: [p for p in people if a <= p["day"] <= b and all(p[f] == v for f, v in k.items())]
    at = lambda group, code: [p for p in group if code in p["at"]]

    q1 = []
    for g in "ABC":
        base, steps = pick(date(2025, 3, 24), date(2025, 4, 6), game=g, countable=True), order[g, "main"]
        for i, (code, name) in enumerate(steps):
            here, last = at(base, code), i + 1 == len(steps)
            q1.append([games[g]["game_name"], i + 1, name, len(here), pct(len(here), len(base)),
                       None if last else pct(len(at(here, steps[i + 1][0])), len(here)), mid(p["at"][code] for p in here)])

    steps = order["A", "main"]
    two = [pick(date(2025, 3, 3), date(2025, 4, 6), game="A"), pick(date(2025, 4, 7), date(2025, 4, 20), game="A")]
    part = lambda g, hit: Decimal(100) * sum(1 for p in g if hit(p)) / len(g)
    q2 = [["설치 → 24시간 안 가입 (전체)"] + [part(g, lambda p: p["wait"] is not None and p["wait"] <= DAY) for g in two],
          ["설치 → 앱 실행"] + [part(g, lambda p: steps[0][0] in p["at"]) for g in two]]
    for (c1, n1), (c2, n2) in zip(steps, steps[1:]):
        q2.append([f"{n1} → {n2}"] + [part(at(g, c1), lambda p: c2 in p["at"]) for g in two])
    q2 = [[name, tenth(a), tenth(b), tenth(b - a)] for name, a, b in q2]

    q3 = []
    for os in ("android", "ios"):
        for monday in (date(2025, 3, 31) + w * 7 * DAY for w in range(4)):
            began = at(pick(monday, monday + 6 * DAY, game="A", os=os), 20)
            ended = at(began, 30)
            q3.append([os, monday, mid(p["at"][30] - p["at"][20] for p in ended), pct(len(ended), len(began))])

    q4 = []
    for monday in (date(2025, 4, 21) + w * 7 * DAY for w in range(3)):
        g = pick(monday, monday + 6 * DAY, game="A")
        q4.append([monday, len(g), sum(p["seen"] >= 7 * DAY for p in g)] + [signed(g, h) for h in (1, 24, 72, 168)])

    q5 = []
    for day in (date(2025, 4, 12) + n * DAY for n in range(7)):
        g, new = pick(day, day, game="C"), [late for game, d, late in accounts if game == "C" and d == day]
        known = [x for x in new if x is not None]
        q5.append([day, len(g), len(new), pct(len(new), len(g)), signed(g, 24), share(g, lambda p: p["same_day"]), share(known, lambda x: x >= 1)])

    q6 = []
    for label, a, b in (("평소 (3/24 ~ 4/20)", date(2025, 3, 24), date(2025, 4, 20)), ("이벤트 (4/21 ~ 5/10)", date(2025, 4, 21), date(2025, 5, 10))):
        g = pick(a, b, game="B")
        q6.append([label, len(g), share([p for p in g if p["seen"] >= DAY], lambda p: p["back"]), signed(g, 24), signed([p for p in g if not p["back"]], 24)])

    old, by_ad = pick(date(2025, 3, 3), date(2025, 5, 4)), defaultdict(list)
    for p in old:
        by_ad[p["name"], *p["ad"]].append(p)
    q7 = [[*k, len(g), signed(g, 24), signed(g, 168)] for k, g in sorted(by_ad.items(), key=lambda x: (x[0][0], -len(x[1])))]

    q8 = []
    for g in "ABC":
        mine = [p for p in old if p["game"] == g]
        joined = [p for p in mine if p["accounts"]]
        q8.append([games[g]["game_name"], games[g]["genre"], len(mine), sum(p["accounts"] > 1 for p in joined), share(joined, lambda p: p["accounts"] > 1)])

    q9 = []
    for g in "ABC":
        base = pick(date(2025, 3, 24), date(2025, 5, 10), game=g, os="ios", countable=True)
        shown = at(base, 15)
        q9.append([games[g]["game_name"], len(base), len(shown), pct(len(shown), len(base)), pct(len(at(shown, 16)), len(shown))])

    q10 = []
    for os in ("android", "ios"):
        began = at(pick(date(2025, 3, 3), date(2025, 5, 10), game="C", os=os), 70)
        ended = at(began, 80)
        q10.append([os, len(began), pct(len(ended), len(began)), mid(p["at"][80] - p["at"][70] for p in ended)])
    return {"q1": q1, "q2": q2, "q3": q3, "q4": q4, "q5": q5, "q6": q6, "q7": q7, "q8": q8, "q9": q9, "q10": q10}
