"""Append December 2026 batches (Dec 11-31) to calendar.csv.
Dec 5-10 are covered by the re-scheduled Nov 25-30 backlog (schedule/2026-12-05..10.json)."""
import csv, datetime as dt, sys, collections
sys.path.insert(0, '.')
from melodies import M
TIMES = ["16:00", "18:00", "21:00", "00:00", "03:00"]; LEVELS = ["Easy", "Easy", "Medium", "Medium", "Hard"]
THEME = {0: ("Classical Hits", ["classical"]), 1: ("Folk Songs Around the World", ["folk"]), 2: ("Movie & Cartoon Classics", ["movie", "classical"]),
         3: ("Opera & Ballet", ["opera", "classical"]), 4: ("Kids Songs", ["kids"]), 5: ("Party & Celebration", ["party", "folk", "kids"]),
         6: ("HARD MODE Sunday", ["classical", "movie", "opera", "folk", "kids", "party"])}
old = list(csv.DictReader(open('calendar.csv', encoding='utf-8')))
last_used, uses = {}, collections.Counter()
for r in old:
    o = dt.date.fromisoformat(r['batch_date']).toordinal(); last_used[r['melody']] = max(last_used.get(r['melody'], 0), o); uses[r['melody']] += 1
def pick(cats, day, level=None, hard_fmt=False, mix=False):
    cands = [k for k, m in M.items() if m["cat"] in cats and k != "auld_lang_syne" and not (m.get("only_hard") and not hard_fmt)]
    def score(k):
        gap = day - last_used.get(k, -99)
        ci = 0 if mix else cats.index(M[k]["cat"])
        return (gap < 7, uses.get(k, 0), bool(M[k].get("check")), ci, 0 if (level is None or M[k]["level"] == level) else 1, -gap)
    k = min(cands, key=score); last_used[k] = day; uses[k] += 1; return k
rows = []
for day in range(11, 32):
    d = dt.date(2026, 12, day); o = d.toordinal(); theme, cats = THEME[d.weekday()]
    nx = 5 if day in (24, 25) else (3 if day < 24 else 0)
    for s in range(5):
        lvl = LEVELS[s]; fmt = "normal"; th = theme
        if day == 31 and s == 2:
            k = "auld_lang_syne"; th = "New Year's Eve"; lvl = M[k]["level"]; last_used[k] = o; uses[k] += 1
        elif s >= 5 - nx:
            k = pick(["xmas"], o); th = "Christmas Countdown" if day < 25 else "Christmas Day"; lvl = M[k]["level"] if s < 4 else "Hard"
            if s == 4 and M[k]["level"] != "Hard": fmt = "three_notes"
        elif d.weekday() == 6:
            fmt = ["three_notes", "backwards", "double_speed", "three_notes", "backwards"][s]; lvl = "Hard"
            k = pick(cats, o, hard_fmt=fmt == "three_notes", mix=True)
        else:
            k = pick(cats, o, lvl)
            if s == 4 and M[k]["level"] != "Hard": fmt = "three_notes"
        pd = d if s < 3 else d + dt.timedelta(days=1)
        rows.append(dict(batch_date=d.isoformat(), slot=s + 1, post_date=pd.isoformat(), time=TIMES[s], theme=th, format=fmt, melody=k, level=lvl))
with open('calendar.csv', 'a', newline='', encoding='utf-8') as f:
    csv.DictWriter(f, fieldnames=list(rows[0])).writerows(rows)
print(len(rows), "rows added")
