# words.json -> captions; on-screen text; index.html with the sound mix.   python3 scripts/build.py
import json, os
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
VO, END = 0.3, 47.4
ws = json.load(open("assets/words.json"))
FONT = '@font-face{font-family:"Archivo Black";src:url("assets/fonts/ArchivoBlack.woff2") format("woff2")}'
# --- captions: up to 3 words, never across punctuation
groups, g = [], []
for w in ws:
    g.append(w)
    if len(g) == 3 or w["text"][-1] in ".,?" or sum(len(x["text"]) for x in g) > 13: groups.append(g); g = []
if g: groups.append(g)
html, js = [], []
for i, g in enumerate(groups):
    html.append(f'<div id="cap-g{i}" class="cap-g">' + " ".join(f'<span id="cap-g{i}-w{j}" class="cap-w">{w["text"].strip(".,")}</span>' for j, w in enumerate(g)) + "</div>")
    a = max(0, g[0]["start"] + VO - 0.05); nxt = groups[i + 1][0]["start"] + VO - 0.05 if i + 1 < len(groups) else 99
    b = min(nxt, g[-1]["end"] + VO + 0.35)
    js.append(f'tl.fromTo("#cap-g{i}",{{opacity:0,y:24,scale:.92}},{{opacity:1,y:0,scale:1,duration:.12,ease:"back.out(2)"}},{a:.2f});')
    for j, w in enumerate(g):
        s, e = w["start"] + VO, w["end"] + VO
        js.append(f'tl.fromTo("#cap-g{i}-w{j}",{{color:"#fff3dc",scale:1}},{{color:"#ffcf4a",scale:1.08,duration:.07,ease:"power2.out",immediateRender:false}},{s:.2f});tl.to("#cap-g{i}-w{j}",{{color:"#fff3dc",scale:1,duration:.1}},{max(e, s + .09):.2f});')
    js.append(f'tl.to("#cap-g{i}",{{opacity:0,duration:.08}},{b - .08:.2f});tl.set("#cap-g{i}",{{opacity:0,visibility:"hidden"}},{b:.2f});')
def comp(cid, css, body, script):
    open(f"compositions/{cid}.html", "w").write(f"""<template>
  <style>{FONT}
    #root {{ position:absolute; inset:0; pointer-events:none; font-family:"Archivo Black",sans-serif; }}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>(function () {{ const tl = gsap.timeline({{ paused: true }});
{script}
window.__timelines = window.__timelines || {{}}; window.__timelines["{cid}"] = tl; }})();</script>
</template>
""")
comp("captions", """    .cap-g { position:absolute; left:0; width:1080px; top:1225px; padding:0 125px; box-sizing:border-box; text-align:center; opacity:0; font-size:74px; line-height:1.05; color:#fff3dc; -webkit-text-stroke:10px #24160f; paint-order:stroke fill; text-shadow:0 7px 0 rgba(36,22,15,.6); text-transform:uppercase; }
    .cap-w { display:inline-block; }""", "\n".join(html), "\n".join(js))
# --- on-screen text
T = lambda i, a, b, frm="scale:.4,rotation:-8": f'tl.fromTo("#{i}",{{opacity:0,{frm}}},{{opacity:1,scale:1,rotation:0,x:0,y:0,duration:.32,ease:"back.out(1.9)"}},{a});tl.to("#{i}",{{opacity:0,duration:.14}},{b});'
stars = "".join(f'<svg id="st{i}" class="st" viewBox="0 0 24 24"><path d="M12 1.6l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.7l-6.4 3.5L7 14.100l-5.300-5 7.200-.9z" fill="{"#ffc93c" if i < 4 else "#d9cbb0"}" stroke="#24160f" stroke-width="1.6" stroke-linejoin="round"/></svg>' for i in range(5))
comp("titles", """    .t { position:absolute; left:0; width:1080px; display:flex; justify-content:center; }
    .b { opacity:0; text-align:center; color:#fff3dc; -webkit-text-stroke:14px #24160f; paint-order:stroke fill; text-shadow:0 9px 0 rgba(36,22,15,.65); text-transform:uppercase; line-height:.95; white-space:nowrap; }
    .y { color:#ffcf4a; } .tilt { transform:rotate(-3deg); }
    #card { opacity:0; width:740px; padding:32px 24px 34px; background:#fff3dc; border:10px solid #24160f; border-radius:36px; box-shadow:0 14px 0 rgba(36,22,15,.55); text-align:center; color:#24160f; }
    .st { width:92px; height:92px; margin:0 8px; } .c1 { font-size:52px; line-height:1.08; margin-top:16px; } .c2 { font-size:38px; color:#b5301f; margin-top:14px; }""",
"""<div class="t tilt" style="top:235px"><div id="ti" class="b"><div style="font-size:92px">Parachuting</div><div style="font-size:124px" class="y">Beavers</div><div style="font-size:56px;margin-top:14px">True story, 1948</div></div></div>
<div class="t tilt" style="top:235px"><div id="yr" class="b"><div style="font-size:170px" class="y">1948</div><div style="font-size:72px">Idaho, USA</div></div></div>
<div class="t" style="top:235px"><div id="n76" class="b y" style="font-size:290px">76</div></div>
<div class="t tilt" style="top:235px"><div id="ger" class="b"><div style="font-size:112px" class="y">Geronimo</div><div style="font-size:64px;margin-top:8px">Test pilot</div></div></div>
<div class="t" style="top:235px"><div id="j1" class="b" style="font-size:120px">Jump <span class="y">#1</span></div></div>
<div class="t" style="top:235px"><div id="j2" class="b" style="font-size:120px">Jump <span class="y">#2</span></div></div>
<div class="t tilt" style="top:235px"><div id="fc" class="b y" style="font-size:112px">First class</div></div>
<div class="t" style="top:235px"><div id="c76" class="b"><div style="font-size:270px" class="y">76</div><div style="font-size:78px">jumped</div></div></div>
<div class="t" style="top:235px"><div id="c75" class="b"><div style="font-size:270px" class="y">75</div><div style="font-size:78px">survived</div></div></div>
<div class="t" style="top:985px"><div id="card"><div>""" + stars + """</div><div class="c1">75 of 76 passengers survived</div><div class="c2">Would you fly with them?</div></div></div>""",
"\n".join([T("ti", .75, 3.0), T("yr", 6.1, 7.75), T("n76", 12.36, 13.36), T("ger", 28.52, 29.62), T("j1", 30.36, 30.95), T("j2", 32.74, 33.24), T("fc", 34.75, 36.5), T("c76", 38.36, 40.3, "scale:.4"), T("c75", 40.42, 42.1, "scale:1.7"),
 'tl.fromTo("#card",{opacity:0,y:260},{opacity:1,y:0,duration:.4,ease:"back.out(1.6)"},44.35);'] + [f'tl.fromTo("#st{i}",{{scale:0,rotation:-60}},{{scale:1,rotation:0,duration:.26,ease:"back.out(2.5)"}},{44.6 + i * .11:.2f});' for i in range(5)]))
# --- sound mix: id, file, start, volume, (duration, fade)
A = [("vo", "vo", VO, 1), ("music", "music", 0, .12, END, 1.4), ("chute0", "sfx-chute", .02, .55), ("wind0", "sfx-whoosh", 0, .2), ("gnaw", "sfx-gnaw", 5.8, 1), ("fall", "sfx-crate", 8.12, .8), ("wh3", "sfx-whoosh", 13.35, .25), ("wh1", "sfx-whoosh", 5.55, .18),
 ("truck", "sfx-crate", 16.05, .35), ("horse", "sfx-horse", 18.6, .5), ("ding1", "sfx-ding", 21.83, .32), ("chute1", "sfx-chute", 22.7, .4), ("plane1", "sfx-plane", 24.2, .2, 3.6, 1.2), ("whg", "sfx-whoosh", 28.0, .3), ("land1", "sfx-crate", 30.3, .9), ("up", "sfx-whoosh", 30.92, .4), ("chute2", "sfx-chute", 32.0, .3), ("land2", "sfx-crate", 32.68, 1),
 ("cabin", "sfx-plane", 33.36, .09, 4.8, .5), ("ding2", "sfx-ding", 34.45, .32), ("plane2", "sfx-plane", 38.2, .2, 4.2, 1), ("chute3", "sfx-chute", 38.3, .4), ("wh10", "sfx-whoosh", 42.05, .2), ("plane3", "sfx-plane", 42.3, .13, 4.6, 1.4), ("ding3", "sfx-ding", 45.15, .32)]
aud = "\n".join(f'      <audio id="a-{a[0]}" src="assets/{a[1]}.mp3" data-start="{a[2]}" data-track-index="{i + 4}" data-volume="{a[3]}"' + (f' data-duration="{a[4]}" data-fade-out="{a[5]}"' if len(a) > 4 else "") + "></audio>" for i, a in enumerate(A))
# default: the pre-rendered 3D picture (assets/film.mp4, from scripts/plate.mjs). LIVE=1: draw the 3D live in the page.
import sys
live = os.environ.get("LIVE") == "1"
FILM = f'<canvas id="film" class="clip" data-start="0" data-duration="{END}" data-track-index="1" data-layout-allow-overflow></canvas>' if live else f'<video id="film" class="clip" src="assets/film.mp4" data-start="0" data-duration="{END}" data-track-index="1" muted playsinline></video>'
LIVE = '    <script type="module" src="assets/render.js"></script>\n' if live else ""
open("index.html", "w").write(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Parachuting Beavers</title>
    <script src="assets/gsap.min.js"></script>
    <style>{FONT}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #1f6cc4; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #film {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
      {FILM}
      <div id="titles" data-composition-id="titles" data-composition-src="compositions/titles.html" data-start="0" data-duration="{END}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{END}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:10"></div>
{aud}
    </div>
    <script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
{LIVE}  </body>
</html>
""")
