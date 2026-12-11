"""Thumbnail renderer: Chris's REAL frames/photos + big text + simple graphics, 1280x720.
Never generates or alters a face: the person layer is a real frame, only cut out (rembg segmentation).

usage:
  render_thumbs.py --text "I QUIT MY 9-5" --highlight "9-5" [--sub "small line"] [--object path.png | --object-text "$20K/mo"]
                   [--frame auto|/path/photo.jpg] [--variants 3] [--name slug] [--color "#FFD400"]
  render_thumbs.py --spec concepts.json     (list of {text, highlight, sub, layout, object_text, frame, name})
Layouts: right (person right, text left) · left-object (person left, object/number card right, arrow) · full (full-bleed frame, text over;
  "text_pos": "left" puts it top-left) · quote (post-style card with avatar + name + line on the left, person right)
Optional per concept: "frame" (path), "bg" [r,g,b], "color" (highlight box), "hl_text" [r,g,b] (highlighted word colour)
Output: /workspace/pipeline/out/thumbnails/<name>/v1.png.. + sheet.png
"""
import argparse, json, random, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1280, 720
LIB = Path("/workspace/pipeline/thumbnails/library")
FONT = str(Path.home() / ".cache/attentionos/font/Montserrat[wght].ttf")
OUT = Path("/workspace/pipeline/out/thumbnails")
BGS = [(14, 14, 18), (16, 32, 64), (60, 12, 12), (18, 40, 28)]
_session = None

def font(size, weight=900):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([weight])
    except Exception: pass
    return f

def cutout(path, face=None):
    global _session
    from rembg import new_session, remove
    _session = _session or new_session("u2net_human_seg")
    cache = LIB / "cutouts" / (Path(path).stem + ("_hs2" if face else "") + ".png"); cache.parent.mkdir(exist_ok=True)
    if cache.exists(): return Image.open(cache)
    src = Image.open(path).convert("RGB")
    if face:  # head + shoulders: from just above the hair to ~2.4 face-heights below the chin
        fx, fy, fw, fh = face
        box = (max(0, int(fx - 1.9 * fw)), max(0, int(fy - 0.75 * fh)), min(src.size[0], int(fx + 2.9 * fw)), min(src.size[1], int(fy + 3.4 * fh)))
        src = src.crop(box)
    im = remove(src, session=_session)
    if face: im = clean_cutout(im, src, (fx - box[0], fy - box[1], fw, fh))
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    im.save(cache); return im

def clean_cutout(im, src, face):
    """Drop background the segmenter kept around the head (plant leaves: the old 'green blob').
    Clears everything above the hair line and clearly green pixels above the chin, then keeps the biggest blob."""
    import numpy as np
    fx, fy, fw, fh = face; a = np.array(im.split()[-1]).astype(np.float32)
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w]
    keep = yy >= fy - fh * 0.23  # nothing above the hair line (the chair back may stay: Chris liked it in the 12f0 set)
    hsv = np.array(src.convert("HSV")).astype(np.int32)
    import cv2
    green = ((hsv[..., 0] > 40) & (hsv[..., 0] < 100) & (hsv[..., 1] > 65) & (hsv[..., 2] > 8)).astype(np.uint8)  # leaves: hue ~50-80, sat 70+; hoodie/hair sat < 45
    green[int(fy + fh * 0.95):] = 0  # only around the head: dark hoodies can read as green
    k = max(9, (int(fw * 0.05) // 2) * 2 + 1)  # treat leaves as solid shapes, not pixel noise, so the edge stays smooth
    green = cv2.dilate(cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((5, 5), np.uint8))
    green = cv2.morphologyEx(green, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    green = (cv2.GaussianBlur(green.astype(np.float32), (0, 0), k / 2) > 0.4).astype(np.uint8)  # round off the JPEG-block steps
    a = a * keep * (1 - green)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 40).astype(np.uint8), 8)  # keep only the biggest blob (drops floating leaf tips)
    if n > 2: a = a * cv2.dilate((lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), np.ones((5, 5), np.uint8))
    m = (a > 40).astype(np.uint8); ext = np.pad(1 - m, 1, constant_values=1)  # fill holes inside the silhouette (they showed the white rim through)
    cv2.floodFill(ext, None, (0, 0), 2); holes = ext[1:-1, 1:-1] == 1
    a[holes] = 255
    al = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.copy(); out.putalpha(al)
    return out

def pick_frames(n, prefer_clean=True, seed=None):
    idx = json.loads((LIB / "index.json").read_text())
    clean = [e for e in idx if e.get("clean")]
    pool = clean if (prefer_clean and len(clean) >= n) else idx
    # best-scored frames, one per source video, a little shuffled so variants differ
    seen, out = set(), []
    for e in sorted(pool, key=lambda e: -e["score"]):
        if e["source"] in seen: continue
        seen.add(e["source"]); out.append(e)
    rnd = random.Random(seed); top = out[: max(n * 3, 6)]; rnd.shuffle(top)
    return top[:n]

def place_person(canvas, frame_path, entry, side="right", height=1.18):
    cut = cutout(frame_path, (entry or {}).get("face"))
    target_h = int(H * height)
    s = target_h / cut.size[1]; person = cut.resize((max(1, int(cut.size[0] * s)), target_h), Image.LANCZOS)
    if person.size[0] > W * 0.62:  # very wide cutouts (landscape frames): trim to the person's centre
        cx = person.size[0] // 2; half = int(W * 0.31)
        person = person.crop((cx - half, 0, cx + half, person.size[1]))
    # soft white rim so the person pops off the background
    rim = person.split()[-1].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    glow = Image.new("RGBA", person.size, (255, 255, 255, 0)); glow.putalpha(rim.point(lambda a: int(a * 0.9)))
    x = W - person.size[0] + int(person.size[0] * 0.05) if side == "right" else -int(person.size[0] * 0.05)
    y = H - person.size[1]
    canvas.alpha_composite(glow, (x, y)); canvas.alpha_composite(person, (x, y))
    return x, person.size[0]

def wrap(text, f, maxw, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + ([cur] if cur else [])

def draw_text(canvas, text, highlight, box, color, max_size=150, align="left", hl_text=(10, 10, 10), ink=None, upper=True):
    d = ImageDraw.Draw(canvas); x0, y0, x1, y1 = box; size = max_size
    text = text.upper() if upper else text
    while size > 40:
        f = font(size); lines = wrap(text, f, x1 - x0, d)
        lh = int(size * 1.02)
        if len(lines) * lh <= (y1 - y0) and len(lines) <= 4: break
        size -= 6
    hl = {(w.upper() if upper else w).strip(".,!?") for w in (highlight or "").split()}
    y = y0 + ((y1 - y0) - len(lines) * lh) // 2
    for ln in lines:
        lw = d.textlength(ln, font=f); x = x0 if align == "left" else x0 + ((x1 - x0) - lw) // 2
        for i, w in enumerate(ln.split()):
            ww = d.textlength(w, font=f)
            if w.strip(".,!?") in hl:  # highlighted word: colour box behind, dark text
                pad = int(size * 0.08)
                d.rounded_rectangle((x - pad, y + int(size * 0.06), x + ww + pad, y + int(size * 1.02)), radius=pad, fill=color)
                d.text((x, y), w, font=f, fill=hl_text)
            elif ink:  # plain dark text (on a white card)
                d.text((x, y), w, font=f, fill=ink)
            else:
                d.text((x, y), w, font=f, fill="white", stroke_width=max(4, size // 18), stroke_fill=(0, 0, 0))
            x += ww + d.textlength(" ", font=f)
        y += lh

def card_text(canvas, text, box):
    d = ImageDraw.Draw(canvas); x0, y0, x1, y1 = box; size = 200
    while size > 30:
        f = font(size); lines = wrap(text.upper(), f, x1 - x0 - 50, d)
        if len(lines) * size * 1.05 <= (y1 - y0 - 40) and all(d.textlength(l, font=f) <= x1 - x0 - 50 for l in lines): break
        size -= 8
    y = y0 + ((y1 - y0) - int(len(lines) * size * 1.05)) // 2
    for l in lines:
        d.text((x0 + ((x1 - x0) - d.textlength(l, font=f)) // 2, y), l, font=f, fill=(12, 12, 12)); y += int(size * 1.05)

def arrow(canvas, start, end, color=(255, 40, 40), width=18):
    d = ImageDraw.Draw(canvas); d.line([start, end], fill=color, width=width)
    import math
    ang = math.atan2(end[1] - start[1], end[0] - start[0]); L = 46
    pts = [end, (end[0] - L * math.cos(ang - 0.5), end[1] - L * math.sin(ang - 0.5)),
           (end[0] - L * math.cos(ang + 0.5), end[1] - L * math.sin(ang + 0.5))]
    d.polygon(pts, fill=color)

def background(bg, frame_path=None, vignette=0.55):
    if frame_path:  # blurred, darkened real frame as backdrop
        im = ImageOps.fit(Image.open(frame_path).convert("RGB"), (W, H)).filter(ImageFilter.GaussianBlur(18))
        im = Image.blend(im, Image.new("RGB", (W, H), bg), 0.6)
    else:
        im = Image.new("RGB", (W, H), bg)
        vign = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(v * vignette))
        im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, vign)
    return im.convert("RGBA")

def render(c, entry, out, color):
    layout = c.get("layout", "right"); fp = c.get("frame_path") or entry["file"]
    bg = tuple(c.get("bg") or BGS[hash(c.get("text", "")) % len(BGS)]); hl = tuple(c.get("hl_text") or (10, 10, 10))
    if layout == "full":
        src = Image.open(fp).convert("RGB")
        if src.size[1] > src.size[0]:  # vertical source: blurred backdrop + real frame panel on the right, text left
            canv = background(bg, fp)
            fx, fy, fw, fh = entry.get("face") or (0, src.size[1] * 0.3, src.size[0], src.size[0] * 0.5)
            ch = min(src.size[1], int(fh * 3.2)); cw = min(src.size[0], int(ch * 0.8))
            cx = fx + fw / 2; left = int(max(0, min(src.size[0] - cw, cx - cw / 2)))
            top = int(max(0, min(src.size[1] - ch, fy - fh * 0.9)))
            panel = src.crop((left, top, left + cw, top + ch)).resize((int(H * cw / ch), H))
            canv.paste(panel, (W - panel.size[0], 0))
            draw_text(canv, c["text"], c.get("highlight"), (50, 50, W - panel.size[0] - 30, H - 50), color)
        else:
            if c.get("crop"): src = src.crop(tuple(c["crop"]))  # [x0, y0, x1, y1] in source pixels, e.g. to move Chris right of the text
            canv = ImageOps.fit(src, (W, H)).convert("RGBA")
            shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
            for i in range(H // 2):
                sd.line([(0, i), (W, i)], fill=(0, 0, 0, int(170 * (1 - i / (H / 2)))))
            if c.get("text_pos") == "left":  # raw frame, text top-left over a left-side shade (Iman/Liam "I'm leaving..." style)
                shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
                for i in range(int(W * 0.6)):
                    sd.line([(i, 0), (i, H)], fill=(0, 0, 0, int(150 * (1 - i / (W * 0.6)))))
                canv.alpha_composite(shade)
                draw_text(canv, c["text"], c.get("highlight"), (60, 40, int(W * 0.56), int(H * 0.6)), color, max_size=c.get("size", 140), hl_text=hl)
            else:
                canv.alpha_composite(shade)
                draw_text(canv, c["text"], c.get("highlight"), (60, 30, W - 60, 330), color, align="center", hl_text=hl)
    elif layout == "left-object":
        canv = background(bg)
        px, pw = place_person(canv, fp, entry, side="left", height=0.95)
        card = (int(W * 0.52), 70, W - 50, H - 200)
        if c.get("object"):
            ob = ImageOps.contain(Image.open(c["object"]).convert("RGBA"), (card[2] - card[0], card[3] - card[1]))
            canv.alpha_composite(ob, (card[0] + (card[2] - card[0] - ob.size[0]) // 2, card[1]))
        else:
            d = ImageDraw.Draw(canv); d.rounded_rectangle(card, radius=28, fill=(255, 255, 255))
            card_text(canv, c.get("object_text") or c.get("highlight") or "", card)
        arrow(canv, (pw - 40, int(H * 0.62)), (card[0] - 14, int(H * 0.45)))
        draw_text(canv, c["text"], c.get("highlight"), (int(W * 0.47), H - 190, W - 40, H - 25), color, max_size=86, align="center")
    elif layout == "quote":  # Hormozi-style post card left (avatar + name + big line), Chris cut-out right
        canv = background(bg, vignette=c.get("vignette", 0.55))
        place_person(canv, fp, entry, side="right", height=1.0)
        card = (50, 150, int(W * 0.58), H - 120); d = ImageDraw.Draw(canv)
        d.rounded_rectangle((card[0] + 8, card[1] + 10, card[2] + 8, card[3] + 10), radius=34, fill=(0, 0, 0, 120))
        d.rounded_rectangle(card, radius=34, fill=(255, 255, 255))
        av = Image.open(c.get("avatar") or fp).convert("RGB"); fx, fy, fw, fh = entry.get("face") or c.get("avatar_face") or (0, 0, *av.size)
        m = int(max(fw, fh) * 0.62); cx, cy = fx + fw // 2, fy + int(fh * 0.45)
        av = av.crop((cx - m, cy - m, cx + m, cy + m)).resize((96, 96), Image.LANCZOS)
        mask = Image.new("L", (96, 96), 0); ImageDraw.Draw(mask).ellipse((0, 0, 95, 95), fill=255)
        canv.paste(av, (card[0] + 34, card[1] + 30), mask)
        d.text((card[0] + 148, card[1] + 50), c.get("name", "Chris West"), font=font(40, 800), fill=(15, 15, 15))
        draw_text(canv, c["text"], c.get("highlight"), (card[0] + 36, card[1] + 140, card[2] - 30, card[3] - 30), color, max_size=110,
                  hl_text=hl, ink=(15, 15, 15), upper=False)
    else:  # right
        canv = background(bg)
        place_person(canv, fp, entry, side="right", height=1.0)
        draw_text(canv, c["text"], c.get("highlight"), (50, 50, int(W * 0.58), H - 50), color, max_size=c.get("size", 150), hl_text=hl)
        if c.get("sub"):
            d = ImageDraw.Draw(canv); d.text((54, H - 70), c["sub"].upper(), font=font(34, 800), fill=(235, 235, 235))
    canv.convert("RGB").save(out, quality=95)
    return out

def sheet(paths, out):
    ims = [Image.open(p).resize((640, 360)) for p in paths]
    s = Image.new("RGB", (640 * len(ims) + 20 * (len(ims) - 1), 360), (255, 255, 255))
    for i, im in enumerate(ims): s.paste(im, (i * 660, 0))
    s.save(out)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--text"); ap.add_argument("--highlight"); ap.add_argument("--sub")
    ap.add_argument("--object"); ap.add_argument("--object-text"); ap.add_argument("--frame", default="auto")
    ap.add_argument("--variants", type=int, default=3); ap.add_argument("--name"); ap.add_argument("--color", default="#FFD400")
    ap.add_argument("--spec"); ap.add_argument("--layouts", default="right,left-object,full")
    a = ap.parse_args(argv)
    concepts = json.loads(Path(a.spec).read_text()) if a.spec else []
    if not concepts:
        lays = a.layouts.split(",")
        concepts = [{"text": a.text, "highlight": a.highlight, "sub": a.sub, "object": a.object,
                     "object_text": a.object_text, "layout": lays[i % len(lays)], "frame": a.frame} for i in range(a.variants)]
    name = a.name or re.sub(r"[^a-z0-9]+", "-", (concepts[0].get("name") or concepts[0]["text"]).lower()).strip("-")[:40]
    od = OUT / name; od.mkdir(parents=True, exist_ok=True)
    autos = pick_frames(len(concepts), seed=name)
    idx = {e["file"]: e for e in json.loads((LIB / "index.json").read_text())}
    paths = []
    for i, c in enumerate(concepts):
        fr = c.get("frame") or "auto"
        entry = autos[i % len(autos)] if fr == "auto" else idx.get(fr, {"file": fr})
        p = render(c, entry, od / f"v{i + 1}.png", c.get("color") or a.color); paths.append(p)
        print(p, "<-", entry["file"])
    sheet(paths, od / "sheet.png")
    (od / "concepts.json").write_text(json.dumps(concepts, indent=1))
    return od

if __name__ == "__main__":
    main()
