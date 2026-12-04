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
Frames are captured with Playwright and piped straight into ffmpeg (no PNGs on disk).
Also writes cover.jpg (first frame) next to the video; the first frame is the Reel cover.
"""
import json, subprocess, sys, os, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import FONTS, CREAM, INK, SOFT, _LOGO, on
from pictos import scene as picto_scene

W, H, FPS = 1080, 1920, 30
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


def build(spec):
    color = spec["color"]
    scenes, t0 = [], 0.0
    for i, sc in enumerate(spec["scenes"]):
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
    s.querySelectorAll('.a').forEach(el=>{const p=ease((lt-(+el.dataset.at))/0.5);
      el.style.opacity=p; el.style.transform='translateY('+((1-p)*36)+'px)';});
  });
};"""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'{"".join(scenes)}<div class="bars">{bars}</div><script>{js}</script></body></html>'), t0


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    stills = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[3] == "--still" else None
    doc, total = build(spec)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(doc); pg.evaluate("document.fonts.ready.then(()=>fit())"); pg.wait_for_timeout(300)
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
