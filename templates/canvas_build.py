# writes the six artboards from one shared head/foot so fonts and logo stay identical
import json, pathlib
P = pathlib.Path('/home/claude/canvas/project')
INK, CREAM, SOFT = '#1E1B18', '#F3ECDD', '#625B52'
PAL = {'sage':'#8CA392','blue':'#93A3BA','sand':'#E0B66A','clay':'#D08B71','mauve':'#AE93A6','rose':'#DDA0A0'}
OPTS = list(PAL.values())
HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
@font-face{font-family:"LMR";src:url(/_blob/53ce1dca7a6ed2ecd1191293b5aca158);font-weight:400;font-style:normal}
@font-face{font-family:"LMR";src:url(/_blob/657ecc6e373573c5be14edef6c419af3);font-weight:700;font-style:normal}
@font-face{font-family:"LMR";src:url(/_blob/d62134f4ad1c8ff069f59bb784579264);font-weight:400;font-style:italic}
@font-face{font-family:"LMRCaps";src:url(/_blob/fbd5420cea318e87f9ae632617efb169)}
body{margin:0}
</style>
</helmet>
'''
def foot(props, vals):
    p = dict(props); p['$preview'] = {'width':1080,'height':1350}
    body = ', '.join(f"{k}: this.props.{k} ?? '{v}'" for k,v in vals.items())
    return ('</x-dc>\n<script type="text/x-dc" data-dc-script data-props=\'%s\'>\n'
            'class Component extends DCLogic {\n  renderVals() {\n    return { %s };\n  }\n}\n</script>\n</body>\n</html>\n') % (json.dumps(p, ensure_ascii=False), body)
def accent(default):
    return {'accent':{'editor':'color','default':default,'options':[default]+[o for o in OPTS if o!=default]}}
LOGO_URL = '/_blob/3ed3eee30448a714359f1b0cfd44af4a'
MARK = '<img src="/_blob/3ed3eee30448a714359f1b0cfd44af4a" alt="PhD Representatives, University of Muenster" style="width: 84px; height: auto">'
LOGO = '<img src="/_blob/3ed3eee30448a714359f1b0cfd44af4a" alt="PhD Representatives, University of Muenster" style="position: absolute; %s; width: 112px; height: auto">'
ROOT = '<div style="width: 1080px; height: 1350px; position: relative; overflow: hidden; background: #F3ECDD; color: #1E1B18; font-family: LMR, serif">'
FIT = 'overflow-wrap: break-word; hyphens: auto'
def w(name, title, html, props, vals):
    (P/name).write_text(HEAD % title + html + '\n' + foot(props, vals))

# S1 Bogen
w('Main.dc.html', 'S1 Bogen – Single Event Post', f'''{ROOT}
  <div style="position: absolute; left: 80px; right: 80px; top: 80px; font-size: 128px; font-weight: 700; line-height: 0.9; letter-spacing: -2px; text-transform: uppercase; {FIT}">Mental<br>Health</div>
  <div style="position: absolute; left: 150px; right: 150px; top: 450px; bottom: 0; background: {{{{accent}}}}; color: #1E1B18; border-radius: 390px 390px 0 0; display: flex; flex-direction: column; align-items: center; text-align: center; padding-top: 210px">
    <div style="font-family: LMRCaps, serif; font-size: 28px; letter-spacing: 3px">CERes Workshop</div>
    <div style="font-size: 128px; font-weight: 700; line-height: 1; margin-top: 24px; letter-spacing: -3px; white-space: nowrap">21–22 Jan</div>
    <div style="font-size: 38px; font-style: italic; margin-top: 24px">Thu 13–17 h, Fri 9–13 h</div>
    <div style="font-size: 32px; font-style: italic; margin-top: 64px">Register by 14 Jan</div>
  </div>
  {LOGO % 'left: 26px; bottom: 30px'}
</div>''', accent(PAL['sage']), {'accent':PAL['sage']})

# S2 Großes Datum
w('S2-Datum.dc.html', 'S2 Großes Datum – Single Event Post', f'''{ROOT}
  <div style="position: absolute; right: -20px; top: -60px; font-size: 600px; font-weight: 700; line-height: 1; letter-spacing: -30px; color: {{{{accent}}}}">25</div>
  <div style="position: absolute; left: 80px; top: 90px; font-family: LMRCaps, serif; font-size: 28px; letter-spacing: 3px">CERes Workshop</div>
  <div style="position: absolute; left: 76px; top: 136px; font-size: 88px; font-weight: 700; line-height: 1">Jan</div>
  <div style="position: absolute; left: 80px; right: 80px; top: 650px">
    <div style="font-size: 96px; font-weight: 700; line-height: 0.95; letter-spacing: -1px; text-transform: uppercase; {FIT}">Disputations&shy;training</div>
    <div style="font-size: 40px; font-style: italic; margin-top: 26px; color: #625B52">Prepare your defence</div>
  </div>
  <div style="position: absolute; left: 0; right: 0; bottom: 0; height: 230px; background: {{{{accent}}}}; color: #1E1B18; padding: 50px 80px; box-sizing: border-box; display: flex; justify-content: space-between; align-items: flex-start">
    <div style="font-size: 36px; line-height: 1.4">
      <div>Mon + Tue, 9–16 h</div>
      <div>Zoom, in German</div>
    </div>
    <div style="font-size: 32px; line-height: 1.45; text-align: right; font-style: italic">
      <div>Register by 18 Jan</div>
    </div>
  </div>
  {LOGO % 'right: 80px; bottom: 280px'}
</div>''', accent(PAL['blue']), {'accent':PAL['blue']})

# S3 Farbfeld (keeps Paul's arcade offset top 733px)
arc = ' '.join(f'M{10+120*i} 118 V56 A50 50 0 0 1 {110+120*i} 56 V118' for i in range(9))
p3 = accent(PAL['sand']); p3['onAccent'] = {'editor':'color','default':INK,'options':[INK,CREAM]}
w('S3-Farbfeld.dc.html', 'S3 Farbfeld – Single Event Post', f'''{ROOT}
  <div style="position: absolute; left: 0; right: 0; top: 0; height: 760px; box-sizing: border-box; background: {{{{accent}}}}; color: {{{{onAccent}}}}; padding: 96px 80px 0">
    <div style="font-family: LMRCaps, serif; font-size: 28px; letter-spacing: 3px">CERes Workshop</div>
    <div style="font-size: 100px; font-weight: 700; line-height: 0.95; letter-spacing: -1px; text-transform: uppercase; margin-top: 30px; {FIT}">Professional Networking</div>
    <div style="font-size: 40px; font-style: italic; margin-top: 34px">Network on purpose</div>
  </div>
  <svg aria-hidden="true" width="1080" height="118" viewBox="0 0 1080 118" style="position: absolute; left: 0; top: 733px">
    <path d="{arc}" fill="none" stroke="{{{{accent}}}}" stroke-width="4"></path>
  </svg>
  <div style="position: absolute; left: 80px; right: 80px; top: 950px; display: flex; align-items: flex-end; justify-content: space-between">
    <div style="font-size: 116px; font-weight: 700; line-height: 0.9; letter-spacing: -3px; white-space: nowrap">3 + 10 Feb</div>
    <div style="font-size: 34px; line-height: 1.4; text-align: right">
      <div>10–13 h</div>
      <div>13–17 h</div>
    </div>
  </div>
  <div style="position: absolute; left: 80px; bottom: 60px; font-size: 32px; font-style: italic">Register by 27 Jan</div>
  {LOGO % 'right: 80px; bottom: 50px'}
</div>''', p3, {'accent':PAL['sand'],'onAccent':INK})

EV = [('Tue','2','Logik und Argumentation','Zoom, in German, register by 26 Jan',PAL['blue']),
      ('Wed','3','Professional networking','CERes, register by 27 Jan',PAL['sand']),
      ('Fri','5','Professor at a UAS?','Zoom, register by 29 Jan',PAL['clay'])]

# W1 Liste
items = '\n'.join(f'''    <div style="display: flex; gap: 44px; align-items: center">
      <div style="width: 160px; height: 200px; flex: none; background: {c}; color: #1E1B18; border-radius: 80px 80px 0 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-bottom: 18px; box-sizing: border-box">
        <div style="font-family: LMRCaps, serif; font-size: 26px; letter-spacing: 3px">{d}</div>
        <div style="font-size: 84px; font-weight: 700; line-height: 1">{n}</div>
      </div>
      <div style="min-width: 0">
        <div style="font-size: 54px; font-weight: 700; line-height: 1.05; {FIT}">{t}</div>
        <div style="font-size: 32px; font-style: italic; margin-top: 12px; color: #625B52">{m}</div>
      </div>
    </div>''' for d,n,t,m,c in EV)
w('W1-Liste.dc.html', 'W1 Liste – Weekly Overview', f'''{ROOT}
  <div style="position: absolute; left: 80px; top: 80px; font-family: LMRCaps, serif; font-size: 28px; letter-spacing: 3px">1–7 February</div>
  <div style="position: absolute; left: 76px; right: 80px; top: 124px; font-size: 132px; font-weight: 700; line-height: 0.9; letter-spacing: -2px; text-transform: uppercase; {FIT}">Upcoming</div>
  <div style="position: absolute; left: 80px; right: 80px; top: 380px; display: flex; flex-direction: column; gap: 64px">
{items}
  </div>
  {LOGO % 'left: 80px; bottom: 56px'}
</div>''', {}, {})

# W2 Wochenleiste
active = {'Tue':PAL['blue'],'Wed':PAL['sand'],'Fri':PAL['clay']}
bars = []
for i,d in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun']):
    sty = f'background: {active[d]}; color: #1E1B18' if d in active else 'border: 2px solid #C9BFAE; border-bottom: none; color: #857B6E'
    bars.append(f'''    <div style="flex: 1; height: 220px; {sty}; border-radius: 60px 60px 0 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-bottom: 14px; box-sizing: border-box">
      <div style="font-family: LMRCaps, serif; font-size: 22px; letter-spacing: 2px">{d}</div>
      <div style="font-size: 52px; font-weight: 700; line-height: 1">{i+1}</div>
    </div>''')
rows = '\n'.join(f'''    <div style="display: flex; gap: 32px; align-items: flex-start">
      <div style="width: 40px; height: 52px; flex: none; margin-top: 4px; background: {c}; border-radius: 20px 20px 0 0"></div>
      <div style="min-width: 0">
        <div style="font-size: 50px; font-weight: 700; line-height: 1.1; {FIT}">{t}</div>
        <div style="font-size: 32px; font-style: italic; color: #625B52">{m}</div>
      </div>
    </div>''' for d,n,t,m,c in EV)
w('W2-Woche.dc.html', 'W2 Wochenleiste – Weekly Overview', f'''{ROOT}
  <div style="position: absolute; left: 80px; top: 80px; font-family: LMRCaps, serif; font-size: 28px; letter-spacing: 3px">1–7 February</div>
  <div style="position: absolute; left: 76px; right: 80px; top: 124px; font-size: 116px; font-weight: 700; line-height: 0.9; letter-spacing: -2px; text-transform: uppercase; {FIT}">Upcoming<br>Events</div>
  <div style="position: absolute; left: 80px; right: 80px; top: 440px; display: flex; gap: 12px; align-items: flex-end; border-bottom: 2px solid #1E1B18">
{chr(10).join(bars)}
  </div>
  <div style="position: absolute; left: 80px; right: 80px; top: 740px; display: flex; flex-direction: column; gap: 44px">
{rows}
  </div>
  {LOGO % 'right: 80px; bottom: 56px'}
</div>''', {}, {})

# W3 Farbbänder
bands = '\n'.join(f'''    <div style="flex: 1; background: {c}; color: #1E1B18; display: flex; align-items: center; gap: 44px; padding: 0 80px">
      <div style="width: 170px; flex: none">
        <div style="font-family: LMRCaps, serif; font-size: 26px; letter-spacing: 3px">{d}</div>
        <div style="font-size: 92px; font-weight: 700; line-height: 0.95">{n}<span style="font-size: 40px"> Feb</span></div>
      </div>
      <div style="min-width: 0">
        <div style="font-size: 54px; font-weight: 700; line-height: 1.05; {FIT}">{t}</div>
        <div style="font-size: 32px; font-style: italic; margin-top: 10px">{m}</div>
      </div>
    </div>''' for d,n,t,m,c in EV)
w('W3-Baender.dc.html', 'W3 Farbbänder – Weekly Overview', f'''<div style="width: 1080px; height: 1350px; overflow: hidden; background: #F3ECDD; color: #1E1B18; font-family: LMR, serif; display: flex; flex-direction: column">
  <div style="height: 320px; flex: none; box-sizing: border-box; padding: 80px 80px 0">
    <div style="font-family: LMRCaps, serif; font-size: 28px; letter-spacing: 3px">1–7 February</div>
    <div style="font-size: 132px; font-weight: 700; line-height: 0.9; letter-spacing: -2px; text-transform: uppercase; margin-top: 18px; {FIT}">Upcoming</div>
  </div>
  <div style="flex: 1; display: flex; flex-direction: column">
{bands}
  </div>
  <div style="height: 100px; flex: none; display: flex; align-items: center; justify-content: space-between; padding: 0 80px">
    <div style="font-size: 30px; font-style: italic">All links in bio</div>
    {MARK}
  </div>
</div>''', {}, {})
