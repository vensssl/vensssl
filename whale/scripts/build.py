# words.json -> overlay.html: the Beavers captions and titles, on this film's timeline.   python3 scripts/build.py
import json, os
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
ws = json.load(open("assets/audio/words.json")); groups, g = [], []
for w in ws:
    g.append(w)
    if len(g) == 3 or w["text"][-1] in ".,?" or sum(len(x["text"]) for x in g) > 13: groups.append(g); g = []
html, js = [], []
for i, g in enumerate(groups):
    html.append(f'<div id="g{i}" class="cap-g">' + " ".join(f'<span id="g{i}w{j}" class="cap-w">{w["text"].strip(".,")}</span>' for j, w in enumerate(g)) + "</div>")
    a = max(0, g[0]["start"] - .05); nxt = groups[i + 1][0]["start"] - .05 if i + 1 < len(groups) else 99; b = min(nxt, g[-1]["end"] + .35)
    js.append(f'tl.fromTo("#g{i}",{{opacity:0,y:24,scale:.92}},{{opacity:1,y:0,scale:1,duration:.12,ease:"back.out(2)"}},{a:.2f});')
    for j, w in enumerate(g): js.append(f'tl.fromTo("#g{i}w{j}",{{color:"#fff3dc",scale:1}},{{color:"#ffcf4a",scale:1.08,duration:.07,ease:"power2.out",immediateRender:false}},{w["start"]:.2f});tl.to("#g{i}w{j}",{{color:"#fff3dc",scale:1,duration:.1}},{max(w["end"], w["start"] + .09):.2f});')
    js.append(f'tl.to("#g{i}",{{opacity:0,duration:.08}},{b - .08:.2f});')
T = lambda i, a, b, frm="scale:.4,rotation:-8": f'tl.fromTo("#{i}",{{opacity:0,{frm}}},{{opacity:1,scale:1,rotation:0,duration:.32,ease:"back.out(1.9)"}},{a});tl.to("#{i}",{{opacity:0,duration:.14}},{b});'
stars = "".join(f'<svg id="st{i}" class="st" viewBox="0 0 24 24"><path d="M12 1.6l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.7l-6.4 3.5L7 14.100l-5.300-5 7.200-.9z" fill="{"#ffc93c" if i < 1 else "#d9cbb0"}" stroke="#24160f" stroke-width="1.6" stroke-linejoin="round"/></svg>' for i in range(5))
t = lambda i, *l, tilt=True, cls="": f'<div class="t{" tilt" if tilt else ""}" style="top:235px"><div id="{i}" class="b {cls}">' + "".join(f'<div style="font-size:{s}px{";margin-top:10px" if k else ""}" class="{c}">{x}</div>' for k, (x, s, c) in enumerate(l)) + "</div></div>"
titles = t("ti", ("Exploding", 112, ""), ("Whale", 170, "y"), ("True story, 1970", 56, "")) + t("w8", ("8 tons", 190, "y"), tilt=False) + t("dy", ("Half a ton", 118, "y"), ("of dynamite", 84, "")) + t("m4", ("400 m", 190, "y"), ("away", 84, ""), tilt=False) + t("sth", ("Still there", 124, "y")) + f'<div class="t" style="top:215px"><div id="card"><div>{stars}</div><div class="c1">Whale removed: 0%</div><div class="c2">Would you hire them again?</div></div></div>'
js += [T("ti", .75, 4.2), T("w8", 7.5, 8.75), T("dy", 14.1, 15.9), T("m4", 28.3, 29.8, "scale:1.7"), T("sth", 31.95, 32.95), 'tl.fromTo("#card",{opacity:0,y:-260},{opacity:1,y:0,duration:.4,ease:"back.out(1.6)"},36.0);'] + [f'tl.fromTo("#st{i}",{{scale:0,rotation:-60}},{{scale:1,rotation:0,duration:.26,ease:"back.out(2.5)"}},{36.25 + i * .11:.2f});' for i in range(5)]
open("overlay.html", "w").write(f"""<!doctype html><meta charset="utf-8"><script src="/beavers/assets/gsap.min.js"></script><style>@font-face{{font-family:"Archivo Black";src:url("/beavers/assets/fonts/ArchivoBlack.woff2") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:"Archivo Black",sans-serif}}
.cap-g{{position:absolute;left:0;width:1080px;top:1225px;padding:0 125px;text-align:center;opacity:0;font-size:74px;line-height:1.05;color:#fff3dc;-webkit-text-stroke:10px #24160f;paint-order:stroke fill;text-shadow:0 7px 0 rgba(36,22,15,.6);text-transform:uppercase}} .cap-w{{display:inline-block}}
.t{{position:absolute;left:0;width:1080px;display:flex;justify-content:center}} .b{{opacity:0;text-align:center;color:#fff3dc;-webkit-text-stroke:14px #24160f;paint-order:stroke fill;text-shadow:0 9px 0 rgba(36,22,15,.65);text-transform:uppercase;line-height:.95;white-space:nowrap}} .y{{color:#ffcf4a}} .tilt{{transform:rotate(-3deg)}}
#card{{opacity:0;width:740px;padding:32px 24px 34px;background:#fff3dc;border:10px solid #24160f;border-radius:36px;box-shadow:0 14px 0 rgba(36,22,15,.55);text-align:center;color:#24160f}} .st{{width:92px;height:92px;margin:0 8px}} .c1{{font-size:52px;line-height:1.08;margin-top:16px}} .c2{{font-size:38px;color:#b5301f;margin-top:14px}}</style>
{titles}{"".join(html)}<script>const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.seek=(t)=>{{tl.seek(t,false);}};</script>""")
