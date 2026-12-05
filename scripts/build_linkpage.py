"""Build the 'link in bio' page from the event table export.
Usage: python3 build_linkpage.py <events.json> <bio_links.json> <outdir> [build-date]
Static HTML, fonts beside it. Only events starting within the next month are shown. A small script hides events that are over or more than a month away and fills
'From our latest posts' by today's date, so the page stays right between rebuilds.
"""
import json, sys, html
from datetime import date, timedelta
from pathlib import Path
ev = json.load(open(sys.argv[1])); links = json.load(open(sys.argv[2])); out = Path(sys.argv[3])
built = date.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else date.today()
CAT = {"Wohlbefinden":"#8CA392","Workshop":"#93A3BA","Networking":"#E0B66A","Karriere":"#D08B71","Schreiben":"#AE93A6","Social":"#DDA0A0","Info":"#C9BFAE"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MONTH = "January February March April May June July August September October November December".split()
e = lambda s: html.escape(s or "")
MARK = '<img src="logo.png" alt="PhD Representatives, University of Muenster" width="72" height="73">'

def card(x):
    d = date.fromisoformat(x["start"]); dl = None if x.get("noreg") else x.get("deadline")
    if x.get("noreg"):                      # no registration (e.g. Walk & Talk): just info
        dltxt = "Info"
    elif x.get("full"):                       # fully booked according to the event table
        dltxt = "Fully booked"
    elif dl and not x.get("dl_est"):          # only confirmed deadlines are shown
        dltxt = f'Register by {int(dl[8:])} {MON[int(dl[5:7])-1]}'
    else:
        dltxt = "Register now"
    return f'''<a class="ev" href="{e(x['url'])}" data-end="{x['end']}" data-start="{x['start']}" data-post="{x.get('post') or ''}" data-deadline="{dl or ''}" data-est="{1 if x.get('dl_est') else 0}" data-full="{1 if x.get('full') else 0}" rel="noopener">
  <span class="arch" style="background:{CAT.get(x.get('cat'),'#C9BFAE')}"><b>{d.day}</b><small>{MON[d.month-1]}</small></span>
  <span class="txt"><strong>{e(x['title'])}</strong><span class="when">{e(x['when'])}</span><span class="meta">{e(x['meta'])}</span>
  <span class="dl">{e(dltxt)}</span></span><span class="go" aria-hidden="true">&rarr;</span></a>'''

def link(l):
    if not l.get("url"):
        return f'<div class="lk off"><span><strong>{e(l["label"])}</strong><span class="meta">{e(l["sub"])}</span></span><span class="soon">link follows</span></div>'
    return f'<a class="lk" href="{e(l["url"])}" rel="noopener"><span><strong>{e(l["label"])}</strong><span class="meta">{e(l["sub"])}</span></span><span class="go" aria-hidden="true">&rarr;</span></a>'

# Paul, 5.12.: only events coming up within the next month (the script below keeps this true between rebuilds)
horizon = (built + timedelta(days=45)).isoformat()
up = sorted([x for x in ev if x["end"] >= built.isoformat() and x["start"] <= horizon], key=lambda x: x["start"])
months, cur = [], None
for x in up:
    m = x["start"][:7]
    if m != cur:
        months.append(f'<h3 data-month="{m}">{MONTH[int(m[5:])-1]} {m[:4]}</h3>'); cur = m
    months.append(card(x))

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PhDs of Münster: events and links</title>
<meta name="description" content="Workshops, events and support for doctoral researchers in Münster.">
<style>
@font-face{{font-family:LMR;src:url(fonts/lmroman10-regular.otf);font-weight:400}}
@font-face{{font-family:LMR;src:url(fonts/lmroman10-bold.otf);font-weight:700}}
@font-face{{font-family:LMR;src:url(fonts/lmroman10-italic.otf);font-style:italic}}
@font-face{{font-family:LMRCaps;src:url(fonts/lmromancaps10-regular.otf)}}
*{{box-sizing:border-box}}
body{{margin:0;background:#F3ECDD;color:#1E1B18;font:18px/1.4 LMR,Georgia,serif}}
main{{max-width:560px;margin:0 auto;padding:36px 20px 48px}}
header{{display:flex;align-items:center;gap:14px}}
.word{{font-family:LMRCaps,serif;letter-spacing:2px;font-size:20px;line-height:1.1}}
h1{{font-size:40px;line-height:1;text-transform:uppercase;letter-spacing:-.5px;margin:34px 0 8px}}
.lead{{font-style:italic;color:#625B52;margin:0 0 8px}}
h2{{font-family:LMRCaps,serif;font-weight:400;letter-spacing:2px;font-size:17px;color:#625B52;margin:38px 0 10px}}
h3{{font-size:22px;margin:26px 0 6px}}
a{{color:inherit;text-decoration:none}}
.ev,.lk{{display:flex;align-items:center;gap:16px;padding:14px 0;border-bottom:1px solid #DDD2BF;min-height:64px}}
.ev:focus-visible,.lk:focus-visible{{outline:2px solid #1E1B18;outline-offset:4px}}
.arch{{flex:none;width:58px;height:72px;border-radius:29px 29px 0 0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:6px}}
.arch b{{font-size:26px;line-height:1}}.arch small{{font-family:LMRCaps,serif;font-size:13px;letter-spacing:1px}}
.txt{{flex:1;min-width:0;display:flex;flex-direction:column}}
.txt strong,.lk strong{{font-size:19px;line-height:1.2}}
.when,.meta,.dl{{font-size:15px;color:#625B52}}.when{{color:#1E1B18}}.dl{{font-style:italic}}
.ev.closed .dl{{color:#9A3B22}}
.go{{flex:none;font-size:22px}}
.lk span:first-child{{flex:1;display:flex;flex-direction:column}}
.lk.off{{opacity:.6}}.soon{{font-size:14px;font-style:italic}}
footer{{margin-top:44px;font-size:14px;color:#625B52}}
footer a{{text-decoration:underline}}
</style></head>
<body><main>
<header>{MARK}<span class="word">PhDs of<br>Münster</span></header>
<h1>Events &amp; links</h1>
<p class="lead">Workshops, events and support for doctoral researchers in Münster.</p>
<section id="latest" hidden><h2>From our latest posts</h2><div id="latest-list"></div></section>
<section><h2>Upcoming events</h2>
{"".join(months)}
<p id="none" hidden>No upcoming events listed right now. Check the CERes programme below.</p>
</section>
<section><h2>Stay in the loop</h2>{"".join(link(l) for l in links["stay"])}</section>
<section><h2>Support and programmes</h2>{"".join(link(l) for l in links["support"])}</section>
<footer>PhD representatives in the AStA, University of Münster<br>
<a href="{e(links.get("imprint", "https://www.asta.ms"))}">Imprint</a>&nbsp;&nbsp;&nbsp;<a href="{e(links.get("privacy", "https://www.asta.ms"))}">Privacy</a></footer>
</main>
<script>
(function(){{
  var t=new Date(),d=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
  var ago=new Date(t.getTime()-14*864e5).toISOString().slice(0,10), shown=0, latest=[];
  var m=new Date(t.getFullYear(),t.getMonth()+1,t.getDate()),lim=m.getFullYear()+'-'+String(m.getMonth()+1).padStart(2,'0')+'-'+String(m.getDate()).padStart(2,'0');
  document.querySelectorAll('.ev').forEach(function(a){{
    if(a.dataset.end<d||a.dataset.start>lim){{a.remove();return}}
    if(a.dataset.deadline&&a.dataset.deadline<d&&a.dataset.full!=='1'){{
      if(a.dataset.est!=='1'){{a.remove();return}}
      a.classList.add('closed');a.querySelector('.dl').textContent='Registration may be closed, check the event page'}}
    shown++;
    if(a.dataset.post&&a.dataset.post<=d&&a.dataset.post>=ago) latest.push(a);
  }});
  document.querySelectorAll('h3[data-month]').forEach(function(h){{var n=h.nextElementSibling;if(!n||!n.classList.contains('ev'))h.remove()}});
  if(!shown)document.getElementById('none').hidden=false;
  latest.sort(function(a,b){{return b.dataset.post.localeCompare(a.dataset.post)}}).slice(0,4).forEach(function(a){{
    document.getElementById('latest-list').appendChild(a.cloneNode(true))}});
  if(latest.length)document.getElementById('latest').hidden=false;
}})();
</script>
</body></html>'''
out.mkdir(parents=True, exist_ok=True)
assert "·" not in page
(out / "index.html").write_text(page, encoding="utf-8")
print("events:", len(up))
