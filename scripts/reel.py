"""Reel renderer (prototype): animated 1080x1920 Reels in the house style, no voice-over.

    python3 scripts/reel.py <reel.json> <out.mp4> [--still t1,t2,...]

reel.json: {"color": "#8CA392", "scenes": [{"dur": 3.4, "blocks": [...]}, ...]}
Blocks (stacked top-down inside the safe area 80..940 x 230..1480):
  {"t": "kicker", "text": "..."}                 small caps
  {"t": "head", "text": "...", "size": 104}      bold caps headline
  {"t": "text", "text": "...", "size": 46}       body line(s), \n allowed
  {"t": "list", "items": ["...", ...]}           items appear one by one, with arch bullets; an item may be [de, en]
  "sub": "..." on head/text adds a translation below (bilingual reels: German first, English smaller and italic)
  {"t": "picto", "items": ["heart"], "w": 360, "h": 260}
  {"t": "logo"}                                  round stamp + handle
Each block may carry "at": seconds after the scene start (default: staggered by 0.25 s; a negative value = already visible).
The first frame is the cover: put the hook (kicker + headline) of scene 1 at "at": -1 so it shows from frame 0.
A scene may set "field": true for a colour field behind the upper part.
Free composition (Paul, 5.12.): a scene whose blocks carry "b" (instead of "t") is composed freely from the
house building blocks in compose.py on the 1080 x 1920 page, exactly like a post (field, arch, circle, arcade,
gables, rule, dots, calendar, text, stack, picto, logo). Extra keys per block:
  "at": seconds after the scene start, "anim": rise|fade|left|right|grow|wipe|wipe-down|wipe-up|wipe-left|none,
  "d": animation length (default 0.5, wipes 0.7); a picto block may name its own pictogram in "picto" (default: the reel's "picto").
Scene keys: "dur", "bg": "cream"|"accent" (scene background), "blocks".
Every composed reel is checked (see CHECK_JS): text inside the Instagram safe area, calm gaps, minimum text size,
nothing touching text, the logo exactly once. Problems are printed and stop the render (use --force only to look).
Frames are captured with Playwright and piped straight into ffmpeg (no PNGs on disk).
Also writes cover.jpg (first frame) next to the video; the first frame is the Reel cover.
"""
import json, subprocess, sys, os, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import FONTS, CREAM, INK, SOFT, _LOGO, on
from pictos import scene as picto_scene

W, H, FPS = 1080, 1920, 30
import render as _RM
from compose import build as _build_compose
REEL_ROLE = {  # larger defaults than on posts: reels are watched small and fast
    "kicker": (38, "font-family:'LM Roman Caps 10';letter-spacing:4px"),
    "head":   (112, "font-weight:700;text-transform:uppercase;line-height:.95;letter-spacing:-1px"),
    "sub":    (46, "font-style:italic;line-height:1.3"),
    "meta":   (46, "line-height:1.35"),
    "date":   (140, "font-weight:700;line-height:.95;letter-spacing:-3px;white-space:nowrap"),
    "big":    (560, "font-weight:700;line-height:.85;letter-spacing:-14px;white-space:nowrap"),
}
COMPOSE = _build_compose({**vars(_RM), "PH": H, "ROLE": REEL_ROLE})
SAFE = dict(left=60, right=1000, right_low=930, low=1100, top=210, bottom=1520, min_size=34)
e = lambda s: html.escape((s or "").replace("·", ","))


def sub(b, size):
    """Optional translation under a block (bilingual reels): smaller, italic, softer."""
    return f'<div class="sub" style="font-size:{size}px">{e(b["sub"]).replace(chr(10), "<br>")}</div>' if b.get("sub") else ""


def block_html(b, color, field):
    t = b["t"]
    ink = on(color) if field else INK
    if t == "kicker":
        return f'<div class="caps">{e(b["text"])}</div>'
    if t == "head":
        sz = b.get("size", 104)
        return f'<div><div class="head" style="font-size:{sz}px">{e(b["text"])}</div>{sub(b, b.get("subsize", round(sz * .42)))}</div>'
    if t == "text":
        sz = b.get("size", 46)
        return f'<div><div class="txt" style="font-size:{sz}px">{e(b["text"]).replace(chr(10), "<br>")}</div>{sub(b, b.get("subsize", round(sz * .72)))}</div>'
    if t == "list":
        out = []
        for x in b["items"]:
            de, en = (x, "") if isinstance(x, str) else x
            tr = f'<div class="sub" style="font-size:40px">{e(en)}</div>' if en else ""
            out.append(f'<div class="li a"><span class="bul" style="background:{color}"></span><span><div>{e(de)}</div>{tr}</span></div>')
        return "".join(out)
    if t == "picto":
        acc = CREAM if field else color
        return f'<div style="width:{b.get("w", 360)}px;height:{b.get("h", 260)}px">{picto_scene(b["items"], acc, b.get("w", 360), b.get("h", 260), ink=ink)}</div>'
    if t == "logo":
        return (f'<div class="logo"><img src="data:image/png;base64,{_LOGO}" style="width:170px">'
                f'<span class="caps" style="font-size:40px">@phds_of_muenster</span></div>')
    raise ValueError(t)


def composed_scene(spec, sc, t0):
    color = spec["color"]
    bg = color if sc.get("bg") == "accent" else CREAM
    items = []
    for k, b in enumerate(sc["blocks"]):
        at, anim = b.get("at", 0.15 + 0.2 * k), b.get("anim", "rise")
        d = b.get("d", 0.7 if anim.startswith("wipe") else 0.5)
        blk = {x: v for x, v in b.items() if x not in ("at", "anim", "d", "picto")}
        inner = COMPOSE({"color": color, "picto": b.get("picto") or spec.get("picto"), "blocks": [blk]})
        items.append(f'<div class="a" data-at="{at:.2f}" data-anim="{anim}" data-d="{d}">{inner}</div>')
    return (f'<section class="sc cmp" data-t0="{t0:.2f}" data-dur="{sc["dur"]}" style="background:{bg}">'
            + "".join(items) + "</section>")


def build(spec):
    color = spec["color"]
    scenes, t0 = [], 0.0
    for i, sc in enumerate(spec["scenes"]):
        if any("b" in b for b in sc["blocks"]):
            scenes.append(composed_scene(spec, sc, t0)); t0 += sc["dur"]; continue
        field = sc.get("field", False)
        items, k = [], 0
        for b in sc["blocks"]:
            h = block_html(b, color, field)
            if b["t"] == "list":  # each item animates on its own
                for j, part in enumerate(h.split('<div class="li a">')[1:]):
                    at = b.get("at", 0.35 + 0.25 * k) + 0.45 * j
                    items.append(f'<div class="li a" data-at="{at:.2f}">{part}')
                k += 1
                continue
            at = b.get("at", 0.2 + 0.25 * k); k += 1
            items.append(f'<div class="a" data-at="{at:.2f}">{h}</div>')
        bg = f'<div class="fld" style="background:{color}"></div>' if field else ""
        ink = on(color) if field else INK
        scenes.append(f'<section class="sc" data-t0="{t0:.2f}" data-dur="{sc["dur"]}" style="color:{ink}">{bg}'
                      f'<div class="stack">{"".join(items)}</div></section>')
        t0 += sc["dur"]
    bars = "".join('<i><b></b></i>' for _ in spec["scenes"])
    css = FONTS + f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{CREAM};color:{INK};font-family:'LM Roman 10',serif;-webkit-font-smoothing:antialiased}}
.sc{{position:absolute;inset:0;opacity:0}}
.fld{{position:absolute;left:0;right:0;top:0;height:{H}px;transform-origin:top}}
.stack{{position:absolute;left:80px;right:130px;top:230px;bottom:430px;display:flex;flex-direction:column;justify-content:center;gap:44px}}
.caps{{font-family:'LM Roman Caps 10';letter-spacing:4px;font-size:40px}}
.head{{font-weight:700;text-transform:uppercase;line-height:.96;letter-spacing:-1px;overflow-wrap:normal;hyphens:manual}}
.txt{{line-height:1.25}}
.sub{{font-style:italic;opacity:.72;line-height:1.25;margin-top:10px}}
.li{{display:flex;gap:30px;align-items:flex-start;font-size:60px;line-height:1.15}}
.bul{{flex:none;width:40px;height:52px;border-radius:20px 20px 0 0;margin-top:8px}}
.logo{{display:flex;align-items:center;gap:26px}}
.cmp .a{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
.cmp .p{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden;background:none}}
.fit{{overflow:hidden;padding-bottom:.14em;margin-bottom:-.14em}}
.mark{{position:absolute}}
.bars{{position:absolute;left:80px;right:80px;top:120px;display:flex;gap:10px}}
.bars i{{flex:1;height:6px;border-radius:3px;background:{INK}22;overflow:hidden}}
.bars b{{display:block;height:100%;width:0;background:{INK}}}
"""
    js = """
window.fit=()=>document.querySelectorAll(".head").forEach(h=>{let f=parseFloat(h.style.fontSize);h.style.overflow="hidden";while(h.scrollWidth>h.clientWidth+1&&f>40){f-=2;h.style.fontSize=f+"px"}h.style.overflow="";});
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
window.setT=function(t){
  const scs=[...document.querySelectorAll('.sc')], bars=[...document.querySelectorAll('.bars b')];
  scs.forEach((s,i)=>{const t0=+s.dataset.t0,d=+s.dataset.dur,lt=t-t0;
    bars[i].style.width=(Math.min(Math.max(lt/d,0),1)*100)+'%';
    const vis=lt>=0&&lt<d; s.style.opacity=vis?(lt>d-0.25?(d-lt)/0.25:1):0;
    const f=s.querySelector('.fld'); if(f) f.style.transform='scaleY('+(i===0?1:ease(lt/0.6))+')';
    s.querySelectorAll('.a').forEach(el=>{const an=el.dataset.anim||'rise', p=an==='none'?(lt>=+el.dataset.at?1:0):ease((lt-(+el.dataset.at))/(+el.dataset.d||0.5));
      anim(el,an,p);});
  });
};
const bbox=el=>{let r=null;el.querySelectorAll('.p > *').forEach(c=>{const b=c.getBoundingClientRect();
  r=r?{l:Math.min(r.l,b.left),t:Math.min(r.t,b.top),r:Math.max(r.r,b.right),b:Math.max(r.b,b.bottom)}:{l:b.left,t:b.top,r:b.right,b:b.bottom};});
  return r||{l:0,t:0,r:1080,b:1920};};
window.initAnim=()=>document.querySelectorAll('.cmp .a').forEach(el=>{el._bb=bbox(el);
  el.style.transformOrigin=((el._bb.l+el._bb.r)/2)+'px '+((el._bb.t+el._bb.b)/2)+'px';});
function anim(el,an,p){const b=el._bb,W=1080,H=1920;el.style.clipPath='';el.style.transform='';el.style.opacity=1;
  if(an==='rise'){el.style.opacity=p;el.style.transform='translateY('+((1-p)*36)+'px)';}
  else if(an==='fade'||an==='none'){el.style.opacity=p;}
  else if(an==='left'){el.style.opacity=p;el.style.transform='translateX('+(-(1-p)*70)+'px)';}
  else if(an==='right'){el.style.opacity=p;el.style.transform='translateX('+((1-p)*70)+'px)';}
  else if(an==='grow'){el.style.opacity=Math.min(1,p*1.6);el.style.transform='scale('+(0.82+0.18*p)+')';}
  else if(b&&an==='wipe'){el.style.clipPath='inset(0 '+(W-(b.l+p*(b.r-b.l)))+'px 0 0)';}
  else if(b&&an==='wipe-left'){el.style.clipPath='inset(0 0 0 '+(b.l+(1-p)*(b.r-b.l))+'px)';}
  else if(b&&an==='wipe-down'){el.style.clipPath='inset(0 0 '+(H-(b.t+p*(b.b-b.t)))+'px 0)';}
  else if(b&&an==='wipe-up'){el.style.clipPath='inset('+(b.t+(1-p)*(b.b-b.t))+'px 0 0 0)';}
  if(p<=0&&!an.startsWith('wipe'))el.style.opacity=0;
  if(p<=0&&an.startsWith('wipe'))el.style.opacity=0;}
window.fitAll=()=>document.querySelectorAll('.fit').forEach(t=>{let fs=parseFloat(getComputedStyle(t).fontSize);const min=fs*0.55;
  while(t.scrollWidth>t.clientWidth+1&&fs>min){fs-=2;t.style.fontSize=fs+'px';}});
window.check=function(i,S){const sc=document.querySelectorAll('.sc')[i], bad=[];
  if(!sc.classList.contains('cmp'))return bad;
  const rect=el=>{const r=document.createRange();r.selectNodeContents(el);return r.getBoundingClientRect();};
  const T=[...sc.querySelectorAll('.gapchk')].filter(x=>x.textContent.trim()).map(el=>({el,b:rect(el),t:el.textContent.trim().slice(0,24),
    bleed:el.classList.contains('bleed'),stack:el.closest('.stk'),fs:parseFloat(getComputedStyle(el).fontSize)}));
  const hit=(a,b,g)=>Math.max(a.left-b.right,b.left-a.right)<g&&Math.max(a.top-b.bottom,b.top-a.bottom)<g;
  for(const x of T){
    if(x.el.classList.contains('fit')&&x.el.scrollWidth>x.el.clientWidth+1)bad.push('does not fit: '+x.t);
    if(x.bleed)continue;
    const right=x.b.bottom>S.low?S.right_low:S.right;
    if(x.b.left<S.left||x.b.right>right||x.b.top<S.top||x.b.bottom>S.bottom)bad.push('outside the safe area: '+x.t);
    if(x.fs<S.min_size)bad.push('text too small ('+x.fs+' px): '+x.t);}
  for(let a=0;a<T.length;a++)for(let c=a+1;c<T.length;c++){const A=T[a],B=T[c];
    if(A.bleed||B.bleed||(A.stack&&A.stack===B.stack))continue;
    if(hit(A.b,B.b,18))bad.push('too close: '+A.t+' / '+B.t);}
  for(const el of sc.querySelectorAll('.lineck, .mark')){const r=el.getBoundingClientRect();
    for(const x of T)if(!x.bleed&&hit(r,x.b,20))bad.push('touches text: '+(el.classList.contains('mark')?'logo':'line')+' / '+x.t);}
  for(const pic of sc.querySelectorAll('.picto')){let r=null;
    for(const g of pic.querySelectorAll('svg > *')){const b=g.getBoundingClientRect();
      r=r?{left:Math.min(r.left,b.left),top:Math.min(r.top,b.top),right:Math.max(r.right,b.right),bottom:Math.max(r.bottom,b.bottom)}:b;}
    if(r)for(const x of T)if(hit(r,x.b,12)){bad.push('pictogram touches text: '+x.t);break;}}
  const dur=+sc.dataset.dur;
  sc.querySelectorAll('.a').forEach(el=>{if(+el.dataset.at+(+el.dataset.d||0.5)>dur-0.6)bad.push('appears too late to be read');});
  return bad;};"""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'{"".join(scenes)}<div class="bars">{bars}</div><script>{js}</script></body></html>'), t0


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    stills = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[3] == "--still" else None
    doc, total = build(spec)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(doc); pg.evaluate("document.fonts.ready.then(()=>{fit();fitAll();initAnim();})"); pg.wait_for_timeout(400)
        bad, t0 = [], 0.0
        for i, sc in enumerate(spec["scenes"]):
            pg.evaluate(f"setT({t0 + sc['dur'] - 0.3})")
            bad += [f"scene {i + 1}: {x}" for x in pg.evaluate(f"check({i}, {json.dumps(SAFE)})")]
            t0 += sc["dur"]
        if any("b" in b for sc in spec["scenes"] for b in sc["blocks"]):
            n_logo = sum(1 for sc in spec["scenes"] for b in sc["blocks"] if b.get("b") == "logo" or b.get("t") == "logo")
            if n_logo != 1: bad.append(f"logo must appear exactly once (found {n_logo})")
        print("problems:", bad or "none")
        if bad and "--force" not in sys.argv and not stills: b.close(); sys.exit(1)
        if stills:
            for t in stills:
                pg.evaluate(f"setT({t})"); pg.screenshot(path=f"{out}_{t:05.2f}.jpg", type="jpeg", quality=92)
            b.close(); return
        tmp = out + ".part.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                               "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
        n = int(total * FPS)
        for i in range(n):
            pg.evaluate(f"setT({i / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); rc = ff.wait(); b.close()
        if rc != 0: sys.exit("ffmpeg failed")
        os.replace(tmp, out)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-frames:v", "1", "-q:v", "2", str(Path(out).with_name("cover.jpg"))], check=True)
        print(f"{out}: {n} frames, {total:.1f} s, cover.jpg written")


if __name__ == "__main__":
    main()
