#!/usr/bin/env python3
"""ads-reel engine: one HyperFrames 1080x1920 project from a cut + its word timings + plan.json.

    python3 ads_engine.py PROJECT_DIR           (reads PROJECT_DIR/plan.json, words.json, assets/cam.mp4; writes index.html + sfx.json)

Layers (bottom -> top): camera (punch-in/out zooms, carries the voice) -> B-roll (neon photo frames with Ken Burns,
diagonal-pan flowchart, graded 'stock' stills or clips with vignette) -> on-screen objection text -> captions
(3-6 words, centre third, red keywords, ALL CAPS phrases, 90->100% pop) -> icons (bouncy pop) -> hook word (frame 1)
-> transitions (film burn into B-roll, RGB split / glitch back to the talking head).
plan.json keys (all times are seconds on the CUT):
  title, hook {word, until}, keywords [..] (red), caps [..] (phrases shown in ALL CAPS), phrases [..] (optional caption
  lines in order; default: auto 3-6 words), beats [..] (optional punch times; default: every ~zoom_every s on the face),
  zoom_every (2.7), broll [{kind: photo|photos|flow|stat|stock, start, end, src | srcs [..] | steps [[label, text]..], title,
  label, value/prefix/suffix (stat)}], icons [{name, t, until}], texts [{text, start, end}], end (optional hard end; default last word end + 0.06)
Icons: money, sales, systems, relationships, form, calendar, chart, phone, rocket, check, clock, people, idea, warning.
The fonts are the pack's: main sans = Helvetica (Nimbus Sans on Linux) bold.
"""
import json, os, re, sys, html as H

ICONS = {  # flat 2D icons, 200x200 viewBox, bright fills that read on skin and on dark B-roll
 "money": '<rect x="18" y="58" width="164" height="92" rx="14" fill="#2fbf71" stroke="#0e5c33" stroke-width="6"/><circle cx="100" cy="104" r="28" fill="#c9f7dc" stroke="#0e5c33" stroke-width="6"/><text x="100" y="117" font-size="38" font-weight="800" text-anchor="middle" fill="#0e5c33" font-family="HelvB,Helvetica,sans-serif">$</text><rect x="34" y="40" width="164" height="92" rx="14" fill="none" stroke="#2fbf71" stroke-width="6" opacity=".55"/>',
 "sales": '<path d="M30 150 L80 100 L110 128 L170 60" fill="none" stroke="#2fbf71" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><path d="M140 56 H174 V90" fill="none" stroke="#2fbf71" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><rect x="22" y="160" width="156" height="10" rx="5" fill="#ffffff"/>',
 "systems": '<g transform="translate(100 100)"><circle r="46" fill="#ffd23f" stroke="#7a5a00" stroke-width="6"/>' + "".join(f'<rect x="-12" y="-72" width="24" height="30" rx="6" fill="#ffd23f" stroke="#7a5a00" stroke-width="6" transform="rotate({a})"/>' for a in range(0, 360, 45)) + '<circle r="18" fill="#fff" stroke="#7a5a00" stroke-width="6"/></g>',
 "relationships": '<circle cx="66" cy="70" r="26" fill="#ffb4a2" stroke="#6b2f22" stroke-width="6"/><circle cx="134" cy="70" r="26" fill="#a2d2ff" stroke="#1f4a6b" stroke-width="6"/><path d="M24 160c4-34 24-50 42-50s38 16 42 50z" fill="#ff7b6b" stroke="#6b2f22" stroke-width="6"/><path d="M92 160c4-34 24-50 42-50s38 16 42 50z" fill="#5aa9ff" stroke="#1f4a6b" stroke-width="6"/><path d="M100 46c-8-12-26-8-26 6 0 12 26 26 26 26s26-14 26-26c0-14-18-18-26-6z" fill="#ff3b5c"/>',
 "form": '<rect x="44" y="26" width="112" height="150" rx="12" fill="#ffffff" stroke="#24324a" stroke-width="6"/><rect x="74" y="16" width="52" height="24" rx="8" fill="#5aa9ff" stroke="#24324a" stroke-width="6"/>' + "".join(f'<rect x="64" y="{y}" width="20" height="20" rx="4" fill="#2fbf71"/><rect x="92" y="{y+6}" width="48" height="8" rx="4" fill="#9fb0c8"/>' for y in (60, 96, 132)),
 "calendar": '<rect x="28" y="40" width="144" height="132" rx="16" fill="#fff" stroke="#24324a" stroke-width="6"/><rect x="28" y="40" width="144" height="38" rx="16" fill="#ff4d4d"/><rect x="28" y="62" width="144" height="16" fill="#ff4d4d"/>' + "".join(f'<rect x="{x}" y="{y}" width="22" height="20" rx="4" fill="{c}"/>' for x, y, c in ((48, 92, "#cfd8e6"), (89, 92, "#cfd8e6"), (130, 92, "#2fbf71"), (48, 128, "#cfd8e6"), (89, 128, "#cfd8e6"), (130, 128, "#cfd8e6"))),
 "chart": '<rect x="30" y="110" width="30" height="60" rx="6" fill="#5aa9ff"/><rect x="85" y="80" width="30" height="90" rx="6" fill="#ffd23f"/><rect x="140" y="40" width="30" height="130" rx="6" fill="#2fbf71"/><rect x="20" y="172" width="160" height="8" rx="4" fill="#fff"/>',
 "phone": '<rect x="62" y="18" width="76" height="164" rx="18" fill="#24324a"/><rect x="70" y="34" width="60" height="122" rx="8" fill="#5aa9ff"/><circle cx="100" cy="168" r="6" fill="#fff"/><path d="M84 92l12 12 22-24" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
 "rocket": '<path d="M100 18c34 20 46 62 34 104H66C54 80 66 38 100 18z" fill="#fff" stroke="#24324a" stroke-width="6"/><circle cx="100" cy="74" r="16" fill="#5aa9ff" stroke="#24324a" stroke-width="6"/><path d="M66 122l-24 22 30 4zM134 122l24 22-30 4z" fill="#ff4d4d" stroke="#24324a" stroke-width="5"/><path d="M84 132h32l-16 46z" fill="#ffd23f"/>',
 "check": '<circle cx="100" cy="100" r="76" fill="#2fbf71" stroke="#0e5c33" stroke-width="6"/><path d="M64 102l26 26 48-54" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>',
 "clock": '<circle cx="100" cy="100" r="76" fill="#fff" stroke="#24324a" stroke-width="8"/><path d="M100 54v50l32 20" fill="none" stroke="#ff4d4d" stroke-width="12" stroke-linecap="round"/>',
 "people": '<circle cx="100" cy="62" r="28" fill="#ffd23f" stroke="#24324a" stroke-width="6"/><path d="M50 168c4-44 26-62 50-62s46 18 50 62z" fill="#5aa9ff" stroke="#24324a" stroke-width="6"/><circle cx="44" cy="84" r="18" fill="#ffb4a2" stroke="#24324a" stroke-width="5"/><circle cx="156" cy="84" r="18" fill="#ffb4a2" stroke="#24324a" stroke-width="5"/>',
 "idea": '<path d="M100 22a56 56 0 0 0-32 102c8 6 12 14 12 22h40c0-8 4-16 12-22a56 56 0 0 0-32-102z" fill="#ffd23f" stroke="#7a5a00" stroke-width="6"/><rect x="78" y="152" width="44" height="24" rx="6" fill="#9fb0c8" stroke="#24324a" stroke-width="5"/>',
 "warning": '<path d="M100 22L184 170H16z" fill="#ffd23f" stroke="#7a5a00" stroke-width="7" stroke-linejoin="round"/><rect x="92" y="70" width="16" height="56" rx="8" fill="#24324a"/><circle cx="100" cy="146" r="10" fill="#24324a"/>',
}
ICONS["automation"] = ICONS["systems"]; ICONS["growth"] = ICONS["sales"]; ICONS["leads"] = ICONS["people"]; ICONS["application"] = ICONS["form"]

def load_words(p):
    out = []
    for w in json.load(open(p)):
        if isinstance(w, dict):
            if w.get("event"): continue
            out.append((float(w.get("s", w.get("start", 0))), float(w.get("e", w.get("end", 0))), str(w.get("w", w.get("word", w.get("text", ""))))))
        else: out.append((float(w[0]), float(w[1]), str(w[2])))
    return [w for w in out if w[2].strip()]

def norm(t): return re.sub(r"[^a-z0-9']", "", t.lower())

def phrases_auto(W):
    """3-6 words per caption; break on sentence punctuation (when >=2 words), long gaps or 6 words."""
    out, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        nxt = W[i + 1] if i + 1 < len(W) else None
        end_p = bool(re.search(r"[.!?]$", w[2])); comma = w[2].endswith(",")
        gap = (nxt[0] - w[1]) if nxt else 9
        if not nxt or len(cur) >= 6 or (end_p and len(cur) >= 2) or (gap > 0.32 and len(cur) >= 3) or (comma and len(cur) >= 4):
            out.append(cur); cur = []
    if cur: out.append(cur)
    m = []      # fold one-word stragglers into the previous caption when it stays <= 6 words
    for g in out:
        if len(g) == 1 and m and len(m[-1]) < 6 and not re.search(r"[.!?]$", W[m[-1][-1]][2]): m[-1] += g
        else: m.append(g)
    return m

def phrases_given(W, lines):
    out, k = [], 0
    for ln in lines:
        n = len(ln.split()); out.append(list(range(k, min(k + n, len(W))))); k += n
    if k < len(W): out.append(list(range(k, len(W))))
    return [g for g in out if g]

def build(P):
    plan = json.load(open(os.path.join(P, "plan.json")))
    W = load_words(os.path.join(P, "words.json"))
    END = float(plan.get("end") or (W[-1][1] + 0.06))          # HARD CUT ON THE LAST WORD: no outro
    title = plan.get("title", "Ad")
    KEY = {norm(k) for k in plan.get("keywords", [])}
    CAPS = [norm_phrase.split() for norm_phrase in (" ".join(norm(x) for x in c.split()) for c in plan.get("caps", []))]
    groups = phrases_given(W, plan["phrases"]) if plan.get("phrases") else phrases_auto(W)
    BR = sorted(plan.get("broll", []), key=lambda b: b["start"])
    sfx = []; css = []; body = []; js = []
    hook = plan.get("hook") or {}
    hook_until = float(hook.get("until", 0.9)) if hook.get("word") else 0

    # ---------------- camera + punch zooms (hard, on the beat; alternate 100 / 112 / 106 %)
    face_beats = plan.get("beats")
    if not face_beats:
        ev, t = [], 0.0
        step = float(plan.get("zoom_every", 2.7))
        bounds = [0.0] + [x for b in BR for x in (b["start"], b["end"])] + [END]
        for b in BR: ev.append(("b", b["start"], b["end"]))
        t = 0.0; face_beats = []
        while t < END - 0.6:
            inb = next((b for b in BR if b["start"] - 0.05 <= t < b["end"]), None)
            if inb: t = inb["end"]; face_beats.append(round(t, 3)); continue
            # snap to the nearest word start so the punch lands on speech (hides any jump cut)
            ws = min((w[0] for w in W if abs(w[0] - (t + step)) < 0.9), key=lambda x: abs(x - (t + step)), default=t + step)
            nb = next((b["start"] for b in BR if t < b["start"] < ws), None)
            t = nb if nb else ws
            if t < END - 0.6 and not nb: face_beats.append(round(t, 3))
    levels = [1.0, 1.12, 1.05, 1.14, 1.0, 1.1]
    js.append("tl.set('#vCam',{scale:1.06,transformOrigin:'50% 38%'},0);")
    for k, t in enumerate(sorted(set(face_beats))):
        s = levels[(k + 1) % len(levels)]
        js.append(f"tl.set('#vCam',{{scale:{s}}},{t});")
        if k % 2 == 0 and not any(abs(t - b["start"]) < 0.3 or abs(t - b["end"]) < 0.3 for b in BR): sfx.append((t - 0.12, "whoosh", -30))

    # ---------------- B-roll
    for i, b in enumerate(BR):
        a, e = float(b["start"]), float(b["end"]); d = round(e - a, 3); kid = f"br{i}"; kind = b.get("kind", "photo")
        if kind in ("photo", "photos"):
            srcs = b.get("srcs") or [b["src"]]
            n = len(srcs); w = {1: 820, 2: 470, 3: 318}[min(n, 3)]; h = {1: 1120, 2: 760, 3: 540}[min(n, 3)]; gap = 26
            x0 = (1080 - (n * w + (n - 1) * gap)) // 2
            cards = "".join(f'<div class="nf" id="{kid}c{j}" style="left:{x0 + j * (w + gap)}px;top:{(1920 - h) // 2 - 80}px;width:{w}px;height:{h}px"><div class="kb" id="{kid}k{j}" style="background-image:url(\'{H.escape(s)}\')"></div></div>' for j, s in enumerate(srcs[:3]))
            lab = f'<div class="brl" style="top:{(1920 - h) // 2 - 80 + h + 30}px">{H.escape(b["label"])}</div>' if b.get("label") else ""
            body.append(f'<div id="{kid}" class="clip br br-photo" data-start="{a}" data-duration="{d}" data-track-index="5">{cards}{lab}</div>')
            for j in range(min(n, 3)):
                js.append(f"tl.fromTo('#{kid}c{j}',{{scale:.82,opacity:0}},{{scale:1,opacity:1,duration:.42,ease:'back.out(2.4)'}},{a + j * 0.18});")
                js.append(f"tl.fromTo('#{kid}k{j}',{{scale:1.0,xPercent:{-2 if j % 2 else 2}}},{{scale:1.14,xPercent:0,duration:{d},ease:'none'}},{a});")
                if j: sfx.append((a + j * 0.18, "pop", -34))
        elif kind == "flow":
            steps = b.get("steps") or [["Phase 1", "Step one"], ["Phase 2", "Step two"], ["Phase 3", "Step three"], ["Phase 4", "Step four"]]
            pts = [(260 + (k % 2) * 760, 520 + k * 430) for k in range(len(steps))]
            road = "M " + " ".join(f"{x} {y}" if k == 0 else f"C {pts[k-1][0]} {pts[k-1][1] + 260}, {x} {y - 260}, {x} {y}" for k, (x, y) in enumerate(pts))
            nodes = "".join(f'<div class="fn" style="left:{x - 230 + (300 if k % 2 == 0 else -300)}px;top:{y - 110}px"><b>{H.escape(str(s[0]))}</b><span>{H.escape(str(s[1]))}</span></div><div class="fc" style="left:{x - 44}px;top:{y - 44}px">{k + 1}</div>' for k, ((x, y), s) in enumerate(zip(pts, steps)))
            ttl = H.escape(b.get("title", "YOUR PATH TO SUCCESS"))
            hgt = 520 + len(steps) * 430 + 300
            body.append(f'<div id="{kid}" class="clip br br-flow" data-start="{a}" data-duration="{d}" data-track-index="5"><div class="fwrap" id="{kid}w" style="height:{hgt}px"><div class="ft">{ttl}</div><svg class="froad" width="2000" height="{hgt}"><path d="{road}" stroke="#05070c" stroke-width="70" fill="none" stroke-linecap="round"/><path d="{road}" stroke="#ffffff" stroke-width="6" fill="none" stroke-dasharray="26 22"/></svg>{nodes}</div><div class="vig"></div></div>')
            js.append(f"tl.fromTo('#{kid}w',{{x:20,y:-40,scale:.86}},{{x:-260,y:{-max(120, hgt * 0.86 - 1750):.0f},scale:.86,duration:{d},ease:'sine.inOut'}},{a});")
        elif kind == "stat":      # a number the creator SAYS (never an invented result), counted up inside a neon frame over a dimmed photo
            num = float(b.get("value", 0)); pre = b.get("prefix", ""); suf = b.get("suffix", "")
            bg = f'<div class="kb sbg" id="{kid}k0" style="background-image:url(\'{H.escape(b["src"])}\')"></div>' if b.get("src") else ""
            body.append(f'<div id="{kid}" class="clip br br-photo" data-start="{a}" data-duration="{d}" data-track-index="5"><div class="nf" id="{kid}c0" style="left:110px;top:520px;width:860px;height:760px">{bg}<div class="sv"><b id="{kid}n">{H.escape(pre)}0</b><span>{H.escape(b.get("label", ""))}</span></div></div></div>')
            js.append(f"tl.fromTo('#{kid}c0',{{scale:.82,opacity:0}},{{scale:1,opacity:1,duration:.42,ease:'back.out(2.4)'}},{a});")
            if bg: js.append(f"tl.fromTo('#{kid}k0',{{scale:1.0}},{{scale:1.14,duration:{d},ease:'none'}},{a});")
            js.append(f"(function(){{const c={{n:0}},el=document.getElementById('{kid}n');tl.fromTo(c,{{n:0}},{{n:{num},duration:{min(1.1, d * 0.6):.2f},ease:'power2.out',onUpdate:function(){{el.textContent='{pre}'+Math.round(c.n).toLocaleString('en-US')+'{H.escape(suf)}';}}}},{a + 0.15});}})();")
            sfx.append((a + 0.15, "pop", -33))
        elif kind == "stock":
            src = b["src"]; isv = src.lower().endswith((".mp4", ".mov", ".webm"))
            inner = (f'<video id="{kid}v" class="sk" src="{H.escape(src)}" muted playsinline data-start="{a}" data-duration="{d}" data-track-index="6"></video>' if isv
                     else f'<div class="sk" id="{kid}v" style="background-image:url(\'{H.escape(src)}\')"></div>')
            body.append(f'<div id="{kid}" class="clip br br-stock" data-start="{a}" data-duration="{d}" data-track-index="5">{inner}<div class="tint"></div><div class="vig"></div></div>')
            js.append(f"tl.fromTo('#{kid}v',{{scale:1.04}},{{scale:1.16,duration:{d},ease:'none'}},{a});")
        # transitions: film burn / light leak INTO B-roll, RGB split + glitch BACK to the talking head
        body.append(f'<div id="{kid}burn" class="clip burn" data-start="{max(0, a - 0.22)}" data-duration="0.62" data-track-index="40"><i></i><i></i></div>')
        js.append(f"tl.fromTo('#{kid}burn',{{opacity:0}},{{opacity:1,duration:.2,ease:'power2.out'}},{max(0, a - 0.22)});tl.to('#{kid}burn',{{opacity:0,duration:.38,ease:'power2.in'}},{a + 0.02});"
                  f"tl.fromTo('#{kid}burn i',{{xPercent:-30,scale:.8}},{{xPercent:30,scale:1.3,duration:.62,ease:'none'}},{max(0, a - 0.22)});")
        sfx.append((a - 0.25, "whoosh", -29)); sfx.append((a - 0.2, "burn", -33))
        if e < END - 0.2:
            body.append(f'<div id="{kid}gl" class="clip glitch" data-start="{e}" data-duration="0.26" data-track-index="41">' + "".join(f'<i style="top:{y}px;height:{hh}px;background:{c}"></i>' for y, hh, c in ((180, 40, "rgba(255,0,60,.55)"), (620, 90, "rgba(0,220,255,.45)"), (980, 26, "rgba(255,255,255,.5)"), (1320, 70, "rgba(255,0,60,.45)"), (1610, 34, "rgba(0,220,255,.5)"))) + '</div>')
            js.append(f"rgb({e},0.26);")
            sfx.append((e - 0.03, "glitch", -31))

    # ---------------- on-screen objection text (top of the centre band)
    for i, t in enumerate(plan.get("texts", [])):
        a, e = float(t["start"]), float(t["end"])
        body.append(f'<div id="ob{i}" class="clip ob{" cta" if t.get("cta") else ""}" data-start="{a}" data-duration="{round(e - a, 3)}" data-track-index="24"><span>{H.escape(t["text"])}</span></div>')
        js.append(f"tl.fromTo('#ob{i} span',{{y:-30,opacity:0}},{{y:0,opacity:1,duration:.25,ease:'back.out(2)'}},{a});")
        sfx.append((a - 0.05, "pop", -33))

    # ---------------- captions (hard cut in sync; key words pop 90->100 % and turn red)
    for gi, g in enumerate(groups):
        a = W[g[0]][0]
        if a >= END: break
        if a < hook_until - 0.05: a = max(a, hook_until)      # the hook word owns frame one; captions start under it
        nxt = W[groups[gi + 1][0]][0] if gi + 1 < len(groups) else END
        e = min(nxt, W[g[-1]][1] + 0.5, END)
        if e - a < 0.05: continue
        toks = [W[k][2] for k in g]; nt = [norm(x) for x in toks]
        caps = set()
        for cp in CAPS:
            for s in range(len(nt) - len(cp) + 1):
                if nt[s:s + len(cp)] == cp: caps.update(range(s, s + len(cp)))
        spans = []
        for j, (k, tok) in enumerate(zip(g, toks)):
            txt = re.sub(r"(?<![0-9])[,;:\u2026\"]|[,;:\u2026\"](?![0-9])", "", tok)
            if j in caps: txt = txt.upper()
            red = nt[j] in KEY
            spans.append(f'<b id="c{gi}w{j}" class="{"rd" if red else ""}">{H.escape(txt)}</b>')
            if red: js.append(f"tl.fromTo('#c{gi}w{j}',{{scale:.9}},{{scale:1,duration:.14,ease:'back.out(3)'}},{max(a, W[k][0])});")
        low = any(b.get("kind", "photo") in ("photo", "photos", "stat") and max(0, min(e, b["end"]) - max(a, b["start"])) > 0.5 * (e - a) for b in BR)
        body.append(f'<div id="cap{gi}" class="clip cap{" low" if low else ""}" data-start="{round(a, 3)}" data-duration="{round(e - a, 3)}" data-track-index="30"><span id="cs{gi}">{" ".join(spans)}</span></div>')
        js.append(f"tl.fromTo('#cs{gi}',{{scale:.9}},{{scale:1,duration:.1,ease:'power2.out'}},{round(a, 3)});")

    # ---------------- icons (bouncy pop + pop SFX)
    for i, ic in enumerate(plan.get("icons", [])):
        t = float(ic["t"]); u = float(ic.get("until", t + 1.6)); svg = ICONS.get(ic["name"], ICONS["idea"])
        x = ic.get("x", 540); y = ic.get("y", 1330)
        body.append(f'<div id="ic{i}" class="clip icon" data-start="{t}" data-duration="{round(u - t, 3)}" data-track-index="32" style="left:{x - 110}px;top:{y - 110}px"><svg viewBox="0 0 200 200" width="220" height="220">{svg}</svg></div>')
        js.append(f"tl.fromTo('#ic{i} svg',{{scale:0,rotation:-14}},{{scale:1,rotation:0,duration:.5,ease:'elastic.out(1.1,.45)'}},{t});tl.to('#ic{i} svg',{{scale:0,duration:.16,ease:'power2.in'}},{u - 0.16});")
        sfx.append((t, "pop", -31))

    # ---------------- hook word (frame one)
    if hook.get("word"):
        wd = H.escape(hook["word"].upper()); fs = max(120, min(300, int(930 / (0.74 * max(3, len(wd))))))
        body.append(f'<div id="hook" class="clip hookl" data-start="0" data-duration="{hook_until}" data-track-index="45"><div class="hk" id="hk" style="font-size:{fs}px"><span class="hx">{wd}</span><span class="hg">{wd}</span></div></div>')
        js.append(f"tl.fromTo('#hk',{{scale:1.18,rotationX:18}},{{scale:1,rotationX:8,duration:{hook_until},ease:'power3.out'}},0);tl.to('#hk',{{opacity:0,scale:1.25,filter:'blur(12px)',duration:.14,ease:'power2.in'}},{hook_until - 0.14});")
        sfx.append((0.0, "impact", -26))

    # ---------------- write index.html
    idx = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><title>{H.escape(title)} - Ads 9x16</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family: "HelvB"; src: local("Helvetica Neue Bold"), local("HelveticaNeue-Bold"), local("Helvetica Bold"), local("Helvetica-Bold"), local("Nimbus Sans Bold"), local("NimbusSans-Bold"); font-weight: 700; }}
@font-face {{ font-family: "HelvR"; src: local("Helvetica Neue"), local("Helvetica"), local("Nimbus Sans"), local("NimbusSans-Regular"); font-weight: 400; }}
body {{ margin:0; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; }}
#vCam {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; z-index:1; }}
.br {{ position:absolute; inset:0; z-index:5; overflow:hidden; }}
.br-photo {{ background:radial-gradient(circle at 50% 42%, #0e1a2e 0%, #05070c 70%); }}
.nf {{ position:absolute; border-radius:44px; overflow:hidden; border:5px solid #5cc8ff; box-shadow:0 0 18px #2fa8ff, 0 0 60px rgba(47,168,255,.65), inset 0 0 24px rgba(47,168,255,.5); background:#0b1220; }}
.kb {{ position:absolute; inset:0; background-size:cover; background-position:center; }}
.brl {{ position:absolute; left:80px; right:80px; text-align:center; font:700 44px/1.15 "HelvB",Helvetica,sans-serif; color:#fff; letter-spacing:-.02em; text-shadow:0 3px 12px rgba(0,0,0,.7); }}
.br-flow {{ background:linear-gradient(160deg,#0d1b33,#07101f 60%,#050a14); }}
.fwrap {{ position:absolute; left:0; top:0; width:2000px; transform-origin:0 0; }}
.ft {{ position:absolute; left:120px; top:180px; font:700 150px/1 "HelvB",Helvetica,sans-serif; letter-spacing:.04em; color:#fff; white-space:nowrap; }}
.froad {{ position:absolute; left:0; top:0; }}
.fn {{ position:absolute; width:460px; padding:30px 34px; border-radius:22px; background:rgba(30,44,70,.92); border:2px solid rgba(160,190,230,.35); box-shadow:0 20px 50px rgba(0,0,0,.5); color:#fff; }}
.fn b {{ display:block; font:700 34px/1 "HelvB",Helvetica,sans-serif; letter-spacing:.08em; margin-bottom:14px; }}
.fn span {{ font:400 32px/1.25 "HelvR",Helvetica,sans-serif; color:#d6e2f5; }}
.fc {{ position:absolute; width:88px; height:88px; border-radius:50%; background:#fff; color:#0d1b33; font:700 46px/88px "HelvB",Helvetica,sans-serif; text-align:center; box-shadow:0 0 0 8px #05070c; }}
.br-stock .sk {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; background-size:cover; background-position:center; filter:saturate(.75) contrast(1.12) brightness(.88) hue-rotate(-8deg); }}
.tint {{ position:absolute; inset:0; background:linear-gradient(180deg,rgba(20,60,120,.28),rgba(5,15,40,.35)); mix-blend-mode:multiply; }}
.vig {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,.72) 100%); pointer-events:none; }}
.ob {{ position:absolute; inset:0; z-index:24; pointer-events:none; }}
.ob span {{ position:absolute; left:90px; right:90px; top:420px; text-align:center; font:700 64px/1.1 "HelvB",Helvetica,sans-serif; letter-spacing:-.02em; color:#fff; padding:26px 30px; border-radius:26px; background:rgba(5,8,14,.72); border:3px solid #ff3b3b; box-shadow:0 0 30px rgba(255,59,59,.45); }}
.ob.cta span {{ border-color:#5cc8ff; box-shadow:0 0 18px #2fa8ff, 0 0 50px rgba(47,168,255,.6); top:1460px; font-size:58px; }}
.sbg {{ filter:brightness(.38) saturate(.8); }}
.sv {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:22px; }}
.sv b {{ font:700 150px/1 "HelvB",Helvetica,sans-serif; letter-spacing:-.04em; color:#fff; text-shadow:0 0 30px rgba(47,168,255,.8); }}
.sv span {{ font:700 52px/1 "HelvB",Helvetica,sans-serif; color:#cfe9ff; letter-spacing:.06em; text-transform:uppercase; }}
.cap {{ position:absolute; inset:0; z-index:30; pointer-events:none; }}
.cap span {{ position:absolute; left:80px; right:80px; top:1060px; text-align:center; font:700 70px/1.08 "HelvB",Helvetica,sans-serif; letter-spacing:-.025em; color:#fff; text-shadow:0 4px 14px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6); transform-origin:50% 50%; }}
.cap.low span {{ top:1340px; }}
.cap b {{ display:inline-block; font-weight:700; }}
.cap b.rd {{ color:#ff2e2e; }}
.icon {{ position:absolute; width:220px; height:220px; z-index:32; filter:drop-shadow(0 10px 18px rgba(0,0,0,.45)); }}
.hookl {{ position:absolute; inset:0; z-index:45; pointer-events:none; }}
.hk {{ position:absolute; left:0; right:0; top:700px; text-align:center; font-family:"HelvB",Helvetica,sans-serif; font-weight:700; letter-spacing:-.02em; line-height:1; perspective:900px; transform-style:preserve-3d; }}
.hk span {{ position:absolute; left:0; right:0; top:0; }}
.hx {{ color:#0a2a5c; text-shadow:0 2px 0 #0d3577,0 4px 0 #0d3577,0 6px 0 #0b2e66,0 8px 0 #0a295c,0 10px 0 #082251,0 12px 0 #061b42,0 14px 0 #051636,0 30px 40px rgba(0,0,0,.6); }}
.hg {{ background:linear-gradient(180deg,rgba(255,255,255,.95) 0%,rgba(200,235,255,.55) 45%,rgba(120,190,255,.35) 55%,rgba(230,248,255,.85) 100%); -webkit-background-clip:text; background-clip:text; color:transparent; -webkit-text-stroke:5px #6fd3ff; filter:drop-shadow(0 0 14px #2fa8ff) drop-shadow(0 0 40px rgba(47,168,255,.8)); }}
.burn {{ position:absolute; inset:0; z-index:40; pointer-events:none; mix-blend-mode:screen; overflow:hidden; }}
.burn i {{ position:absolute; width:1400px; height:1400px; border-radius:50%; filter:blur(60px); }}
.burn i:nth-child(1) {{ left:-300px; top:200px; background:radial-gradient(circle,rgba(255,170,60,.95),rgba(255,80,20,.6) 40%,rgba(255,40,0,0) 70%); }}
.burn i:nth-child(2) {{ left:200px; top:900px; background:radial-gradient(circle,rgba(255,240,200,.9),rgba(255,140,40,.4) 45%,rgba(255,60,0,0) 70%); }}
.glitch {{ position:absolute; inset:0; z-index:41; pointer-events:none; mix-blend-mode:screen; }}
.glitch i {{ position:absolute; left:0; width:1080px; }}
</style></head>
<body>
<svg width="0" height="0" style="position:absolute"><filter id="rgbf" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
<feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r"/><feOffset id="rgbR" in="r" dx="0" dy="0" result="ro"/>
<feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb"/><feOffset id="rgbB" in="gb" dx="0" dy="0" result="gbo"/>
<feBlend in="ro" in2="gbo" mode="screen"/></filter></svg>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{round(END, 3)}" data-fps="30">
<video id="vCam" src="assets/cam.mp4" playsinline data-has-audio="true" data-start="0" data-duration="{round(END, 3)}" data-track-index="0"></video>
{chr(10).join(body)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
function rgb(t, d) {{ const p = {{ v: 0 }}, R = document.getElementById('rgbR'), B = document.getElementById('rgbB');
  tl.set('#vCam', {{ filter: 'url(#rgbf)' }}, t);
  tl.fromTo(p, {{ v: 1 }}, {{ v: 0, duration: d, ease: 'power2.out', onUpdate: function () {{ R.setAttribute('dx', (26 * p.v).toFixed(1)); B.setAttribute('dx', (-26 * p.v).toFixed(1)); }} }}, t);
  tl.fromTo('#vCam', {{ x: 22 }}, {{ x: 0, duration: d, ease: 'steps(5)' }}, t);
  tl.set('#vCam', {{ filter: 'none' }}, t + d); }}
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>"""
    open(os.path.join(P, "index.html"), "w").write(idx)
    sfx = sorted((round(max(0, t), 3), n, g) for t, n, g in sfx if t < END)
    json.dump({"end": round(END, 3), "events": [{"t": t, "name": n, "db": g} for t, n, g in sfx]}, open(os.path.join(P, "sfx.json"), "w"), indent=0)
    br_t = sum(min(b["end"], END) - b["start"] for b in BR)
    print(f"index.html: {END:.2f}s, {len(groups)} captions, {len(BR)} B-roll ({br_t / END * 100:.0f}% of runtime), {len(plan.get('icons', []))} icons, {len(sfx)} sfx events, {len(set(face_beats))} punch zooms")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else ".")
