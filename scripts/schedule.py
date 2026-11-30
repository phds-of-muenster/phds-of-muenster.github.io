"""Assign upload days for single-event posts (rules v3, agreed 30.11.2026).
- Posting starts tomorrow (TODAY+1). Events starting within 14 days are 'dringend':
  they go out tomorrow, several on the same day if needed.
- target = start - 21 days, minus the blackout days (24.12.-01.01.) that fall inside
  that window, so January events are posted before the holiday break.
- latest = deadline - 1 (or start - 2 if no deadline); Mon-Fri only; max 1 per day;
  max 3 per ISO week (4 if the week has more than 3 'Hoch').
- 'Hoch' first by start date, then 'Mittel'; search target, earlier, then later.
"""
from datetime import date, timedelta as td
import json, sys
D=date.fromisoformat
TODAY=D(sys.argv[3]) if len(sys.argv)>3 else D("2026-11-30")
TOMORROW=TODAY+td(1)
BLACK=(D("2026-12-24"),D("2027-01-01"))
ev=json.load(open(sys.argv[1]))
used={}; week={}; res={}
iso=lambda d: d.isocalendar()[:2]
def blk(a,b):  # blackout days within [a,b]
    lo,hi=max(a,BLACK[0]),min(b,BLACK[1]); return max(0,(hi-lo).days+1)
def ok(d): return d.weekday()<5 and not (BLACK[0]<=d<=BLACK[1]) and d not in used
hoch={}
for e in ev:
    if e["rel"]=="Hoch": w=iso(D(e["start"])-td(21)); hoch[w]=hoch.get(w,0)+1
cap=lambda w: 4 if hoch.get(w,0)>3 else 3
def place(e):
    s=D(e["start"])
    if (s-TOMORROW).days<=14: return TOMORROW, "dringend"
    t=s-td(21)
    for _ in range(10): t=s-td(21+blk(t,s))  # iterate until stable
    dl=D(e["deadline"]) if e.get("deadline") else None
    latest=(dl-td(1)) if dl else s-td(2)
    t=min(max(t,TOMORROW),latest)
    cands=[t-td(i) for i in range((t-TOMORROW).days+1)]+[t+td(i) for i in range(1,(latest-t).days+1)]
    for d in cands:
        if ok(d) and week.get(iso(d),0)<cap(iso(d)): return d, ""
    return None, "kein Slot"
for rel in ("Hoch","Mittel"):
    for e in sorted([x for x in ev if x["rel"]==rel], key=lambda x:x["start"]):
        d,why=place(e)
        if d:
            used.setdefault(d,e["id"]); week[iso(d)]=week.get(iso(d),0)+1
        res[e["id"]]={"date":d.isoformat() if d else None,"note":why}
for k,v in sorted(res.items(), key=lambda kv: kv[1]["date"] or "9"):
    d=D(v["date"]) if v["date"] else None
    print(v["date"], d.strftime("%a") if d else "", "KW", iso(d)[1] if d else "", k, v["note"])
json.dump(res,open(sys.argv[2],"w"),indent=1)
