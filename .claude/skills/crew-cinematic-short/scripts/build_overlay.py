"""Build the HyperFrames text overlay (transparent) from shots.json.

usage: python3 build_overlay.py <project>/shots.json   ->  <project>/overlay/ (index.html + assets)
shots.json keys used here:
  duration, handle ("@crew3r"), captions (false), texts [...], end {...}
  checklist: {"start", "end", "top": 1440, "items": [{"at": t, "label": "INSULATION"}, ...]}  (numbered rows; the current one turns gold, done ones get a green tick)
  text card: {"start", "end", "headline", "tag", "sub", "pos": "top"|"mid", "flash": false,
              "count": {"from": 0, "to": 250, "fmt": "{:.0f} GAL", "field": "tag"|"headline", "dur": 0.8}}
  end card:  {"start", "headline", "line", "tag", "sub", "tagline"}
"""
import html, json, os, re, shutil, sys

cfg_path = sys.argv[1]; proj = os.path.dirname(os.path.abspath(cfg_path)); cfg = json.load(open(cfg_path))
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(proj, "overlay")
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True); os.makedirs(os.path.join(OUT, "vendor"), exist_ok=True)
for f in ("Anton.woff2", "JetBrainsMono-Bold.woff2"): shutil.copy(os.path.join(SK, "assets", "fonts", f), os.path.join(OUT, "assets", f))
shutil.copy(os.path.join(SK, "assets", "gsap.min.js"), os.path.join(OUT, "vendor", "gsap.min.js"))
logo = os.path.join(proj, "assets", "crew_logo.png")
if os.path.exists(logo): shutil.copy(logo, os.path.join(OUT, "assets", "crew_logo.png"))
json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "paths": {"assets": "assets"}}, open(os.path.join(OUT, "hyperframes.json"), "w"))

DUR = cfg["duration"]; END = cfg.get("end"); EMO = re.compile("([←-⇿☀-➿\U0001F000-\U0001FAFF]️?)")
def esc(s): return EMO.sub(r'<span class="emo">\1</span>', html.escape(s or ""))
def hsize(s): n = len(s or ""); return 150 if n <= 11 else 124 if n <= 15 else 100 if n <= 20 else 82
def tsize(s): n = len(s or ""); return "" if n <= 14 else ' style="font-size:76px"' if n <= 19 else ' style="font-size:60px"' if n <= 25 else ' style="font-size:48px"'
def ssize(s): n = len(s or ""); return "" if n <= 26 else ' style="font-size:28px;letter-spacing:2px"' if n <= 36 else ' style="font-size:24px;letter-spacing:1px"'

body, js = [], []
for i, t in enumerate(cfg.get("texts", [])):
    a, b = t["start"], t["end"]; top = 210 if t.get("pos", "top") == "top" else 760; cid = f"t{i}"
    inner = []
    if t.get("headline"): inner.append(f'<div class="hl" id="{cid}h" style="font-size:{hsize(t["headline"])}px">{esc(t["headline"])}</div>')
    if t.get("tag"): inner.append(f'<div class="tagw"><div class="tag" id="{cid}t"{tsize(t["tag"])}>{esc(t["tag"])}</div></div>')
    if t.get("sub"): inner.append(f'<div class="subw"><div class="sub" id="{cid}s"{ssize(t["sub"])}>{esc(t["sub"])}</div></div>')
    body.append(f'<div class="clip" id="{cid}" data-start="{a:.3f}" data-duration="{b - a:.3f}"><div class="card" style="top:{top}px">{"".join(inner)}</div></div>')
    if t.get("headline"): js.append(f'tl.fromTo("#{cid}h",{{y:34,opacity:0,scale:1.08}},{{y:0,opacity:1,scale:1,duration:.38,ease:"power3.out",immediateRender:false}},{a + .02:.3f});')
    if t.get("tag"): js.append(f'tl.fromTo("#{cid}t",{{scaleX:0,opacity:1}},{{scaleX:1,duration:.32,ease:"power4.out",immediateRender:false}},{a + .14:.3f});')
    if t.get("sub"): js.append(f'tl.fromTo("#{cid}s",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.3,ease:"power2.out",immediateRender:false}},{a + .26:.3f});')
    js.append(f'tl.to("#{cid} .card",{{opacity:0,duration:.14}},{b - .14:.3f});')
    if t.get("flash"): js.append(f'tl.fromTo("#flash",{{opacity:.55}},{{opacity:0,duration:.3,ease:"power2.out",immediateRender:false}},{a:.3f});')
    c = t.get("count")
    if c:
        sel = f'#{cid}{"t" if c.get("field", "tag") == "tag" else "h"}'
        dec = int(c["fmt"].split("{:.")[1].split("f")[0]) if "{:." in c["fmt"] else 0
        pre, post = c["fmt"].split("{")[0], c["fmt"].split("}")[-1]
        js.append(f'(() => {{ const o = {{ v: {c["from"]} }}; const el = document.querySelector("{sel}"); tl.to(o, {{ v: {c["to"]}, duration: {c.get("dur", .8)}, ease: "power2.out", onUpdate: () => {{ el.textContent = {json.dumps(pre)} + o.v.toFixed({dec}) + {json.dumps(post)}; }} }}, {a + .1:.3f}); tl.call(() => {{ el.textContent = {json.dumps(pre)} + ({c["from"]}).toFixed({dec}) + {json.dumps(post)}; }}, null, {a:.3f}); }})();')

chk = cfg.get("checklist")
if chk:
    rows = []; top = chk.get("top", 1440); items = chk["items"]; a0, a1 = chk["start"], chk["end"]
    for k, it in enumerate(items):
        rows.append(f'<div class="ckrow" id="ck{k}" style="top:{top + k * 74}px"><span class="ckn" id="ckn{k}">{k + 1}</span><span class="ckl" id="ckl{k}">{esc(it["label"])}</span></div>')
        js.append(f'tl.fromTo("#ck{k}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.3,ease:"power3.out",immediateRender:false}},{it["at"]:.3f});')
        js.append(f'tl.set("#ckn{k}",{{backgroundColor:"#FFD23F",color:"#111"}},{it["at"]:.3f});')
        done = items[k + 1]["at"] if k + 1 < len(items) else chk.get("last_done", a1 - .3)
        js.append(f'tl.set("#ckn{k}",{{backgroundColor:"#15803D",color:"#fff",textContent:"✓"}},{done:.3f});tl.set("#ckl{k}",{{opacity:.62}},{done:.3f});')
    body.append(f'<div class="clip" id="ckC" data-start="{a0:.3f}" data-duration="{a1 - a0:.3f}"><div class="ckpanel" style="top:{top - 22}px;height:{len(items) * 74 + 30}px"></div>{"".join(rows)}</div>')
    js.append(f'tl.to("#ckC",{{opacity:0,duration:.25}},{a1 - .25:.3f});')

caps = []
if cfg.get("captions"):
    W = json.load(open(os.path.join(proj, "words.json"))); ch = [W[i:i + 3] for i in range(0, len(W), 3)]
    stop = END["start"] if END else DUR
    for k, grp in enumerate(ch):
        a = grp[0]["s"] - .04; b = min((ch[k + 1][0]["s"] - .04) if k + 1 < len(ch) else grp[-1]["e"] + .5, stop)
        if a >= stop: break
        caps.append(f'<div class="capl" id="k{k}">{esc(" ".join(w["w"] for w in grp).upper())}</div>')
        js.append(f'tl.set("#k{k}",{{opacity:1}},{a:.3f});tl.set("#k{k}",{{opacity:0}},{b:.3f});')

endhtml = ""
if END:
    e = END["start"]
    endhtml = f'''<div class="clip" id="endC" data-start="{e:.3f}" data-duration="{DUR - e:.3f}">
      <div class="abs" id="eDim" style="inset:0;background:rgba(5,8,14,.66);opacity:0"></div>
      {'<img class="abs" id="eLogo" src="assets/crew_logo.png" style="left:390px;top:300px;width:300px;opacity:0" />' if os.path.exists(logo) else ''}
      <div class="card" style="top:{560 if os.path.exists(logo) else 520}px">
        <div class="hl" id="eH" style="font-size:150px">{esc(END.get("headline", "FOLLOW CREW"))}</div>
        <div class="subw"><div class="sub" id="eL">{esc(END.get("line", "FOR MORE HOME TIPS LIKE THIS"))}</div></div>
        <div class="tagw" style="margin-top:46px"><div class="tag" id="eT" style="font-size:104px;padding:14px 40px">{esc(END.get("tag", "(605) 965-2727"))}</div></div>
        <div class="subw"><div class="sub" id="eS"{ssize(END.get("sub", "CREW RESTORATION & CONSTRUCTION · CREW3R.COM"))}>{esc(END.get("sub", "CREW RESTORATION & CONSTRUCTION · CREW3R.COM"))}</div></div>
        <div class="hl" id="eG" style="font-size:72px;margin-top:40px">{esc(END.get("tagline", "WE ARE THE CREW THAT CARES ❤️"))}</div>
      </div></div>'''
    js += [f'tl.to("#eDim",{{opacity:1,duration:.5}},{e:.3f});',
           *( [f'tl.fromTo("#eLogo",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2)",immediateRender:false}},{e + .1:.3f});'] if os.path.exists(logo) else []),
           f'tl.fromTo("#eH",{{y:40,opacity:0}},{{y:0,opacity:1,duration:.4,ease:"power3.out",immediateRender:false}},{e + .15:.3f});',
           f'tl.fromTo("#eL",{{opacity:0}},{{opacity:1,duration:.3,immediateRender:false}},{e + .45:.3f});',
           f'tl.fromTo("#eT",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"power4.out",immediateRender:false}},{e + .9:.3f});',
           f'tl.fromTo("#eT",{{scale:1}},{{scale:1.05,duration:.25,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}},{e + 1.4:.3f});',
           f'tl.fromTo("#eS",{{opacity:0}},{{opacity:1,duration:.3,immediateRender:false}},{e + 1.3:.3f});',
           f'tl.fromTo("#eG",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)",immediateRender:false}},{e + 1.9:.3f});']

page = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="vendor/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: 'Anton'; src: url('assets/Anton.woff2') format('woff2'); }}
      @font-face {{ font-family: 'JBMono'; src: url('assets/JetBrainsMono-Bold.woff2') format('woff2'); font-weight: 700; }}
      @font-face {{ font-family: 'Noto Color Emoji'; src: local('Noto Color Emoji'); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: transparent; }}
      #root {{ position: relative; width: 1080px; height: 1920px; color: #fff; font-family: 'Anton', 'Noto Color Emoji', sans-serif; }}
      .clip {{ position: absolute; inset: 0; pointer-events: none; }}
      .abs {{ position: absolute; }}
      .card {{ position: absolute; left: 0; width: 1080px; display: flex; flex-direction: column; align-items: center; }}
      .hl {{ font-family: 'Anton', 'Noto Color Emoji', sans-serif; line-height: 1.0; letter-spacing: 1px; text-transform: uppercase; text-align: center; max-width: 1000px; text-shadow: 0 6px 26px rgba(0,0,0,.65), 0 2px 4px rgba(0,0,0,.5); }}
      .tagw, .subw {{ display: flex; justify-content: center; margin-top: 18px; }}
      .tag {{ font-family: 'Anton', 'Noto Color Emoji', sans-serif; font-size: 96px; line-height: 1.05; background: #D7261E; color: #fff; padding: 8px 30px 10px; text-transform: uppercase; box-shadow: 0 12px 30px rgba(0,0,0,.45); transform-origin: 50% 50%; white-space: nowrap; }}
      .sub {{ font-family: 'JBMono', 'Noto Color Emoji', monospace; font-weight: 700; font-size: 34px; letter-spacing: 4px; background: rgba(8,10,16,.72); color: #fff; padding: 8px 18px; text-transform: uppercase; white-space: nowrap; }}
      .emo {{ font-family: 'Noto Color Emoji'; }}
      .ckpanel {{ position: absolute; left: 40px; width: 560px; border-radius: 22px; background: rgba(8,10,16,.62); }}
      .ckrow {{ position: absolute; left: 60px; height: 62px; display: flex; align-items: center; gap: 18px; opacity: 0; }}
      .ckn {{ width: 52px; height: 52px; border-radius: 26px; background: rgba(255,255,255,.18); color: #fff; display: flex; align-items: center; justify-content: center; font-family: 'Anton', sans-serif; font-size: 32px; }}
      .ckl {{ font-family: 'JBMono', monospace; font-weight: 700; font-size: 34px; letter-spacing: 3px; color: #fff; text-transform: uppercase; }}
      .capl {{ position: absolute; left: 0; width: 1080px; top: 1640px; text-align: center; font-family: 'JBMono', monospace; font-weight: 700; font-size: 44px; letter-spacing: 2px; opacity: 0; text-shadow: 0 4px 14px rgba(0,0,0,.8); }}
      #handle {{ position: absolute; left: 0; width: 1080px; top: 52px; text-align: center; font-family: 'JBMono', monospace; font-weight: 700; font-size: 28px; letter-spacing: 2px; color: rgba(255,255,255,.78); text-shadow: 0 2px 8px rgba(0,0,0,.6); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div class="clip" id="handleC" data-start="0" data-duration="{(END['start'] if END else DUR):.3f}"><div id="handle">{esc(cfg.get("handle", "@crew3r"))}</div></div>
      {"".join(body)}
      <div class="clip" id="capsC" data-start="0" data-duration="{DUR}">{"".join(caps)}</div>
      {endhtml}
      <div class="clip" id="flash" data-start="0" data-duration="{DUR}" style="background:#fff;opacity:0"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {" ".join(js)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(os.path.join(OUT, "index.html"), "w").write(page)
print("overlay ->", os.path.join(OUT, "index.html"), f"{len(cfg.get('texts', []))} text cards")
