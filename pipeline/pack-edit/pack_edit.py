#!/usr/bin/env python3
"""pack-edit: raw video in -> preview edit in one Creator Skill Pack style (HyperFrames), done by Claude Code headless
through bin/llm (Grok -> Claude Opus 4.7; Codex removed 2026-12-10). Content Editor agent, 2026-10-22.

usage: pack_edit.py VIDEO --style business-short-form-reels [--title "Title"] [--notes "extra direction"] [--out DIR] [--dry]
Output (--out, default out/pack/<date>_<stem>): the preview render(s) (.mp4), report.md (what was chosen/invented), build files linked.
Chris reviews the preview; nothing is posted anywhere."""
import argparse, datetime as dt, json, os, re, subprocess, sys
from pathlib import Path

STYLES = {  # skill -> what it is for (shown in Content Studio)
    "business-short-form-reels": "Business reel: hook, full screen / split / animation, captions, motion graphics",
    "personal-short-form-reels": "Personal reel: fast cut, own B-roll, one-word captions",
    "explainer-panel-reel": "Close-ups + bottom panel with explainer animations",
    "glass-explainer-reel": "Panel edit with graphics on glass cards",
    "visual-essay-reel": "Dark reel, cut-out presenter, evidence wall",
    "broll-stacked-text-edit": "Tight cut, library B-roll, stacked text",
    "image-cluster-reel": "Presenter low, metaphor image clusters above",
    "cutout-backdrop-reel": "Presenter cut out over a full-screen image per idea",
    "cutout-grid-reel": "Presenter over a 2x2 image grid",
    "depth-ui-reel": "Real interfaces behind the head, chest captions",
    "ranking-format": "Tier list S-F",
    "split-reel": "Face on top, animations below",
    "fitted-stacked-captions": "Clean cut + fitted stacked captions (big emphasis word, small words fitted around it)",  # 2026-10-22: captions-only skill, pre-cut below
    "side-head-captions": "Clean cut + one small word at a time in the blank space beside the head",
    "ads-reel": "Ads: direct-response 9:16 ad (glass hook word, ruthless cut, red key words, icons, neon proof frames, hard-cut CTA)",  # 2026-10-22, Chris's new style
    "split-screen-document-plus-animations": "Split-Screen Lesson: notes document on the left, creator on the right (16:9)",  # 2026-10-22, site list
    "lesson-doc-builder": "Lesson Document: builds the on-screen teaching document (PDF + HTML), no video edit",  # 2026-10-22, site list  # 2026-10-22: Chris's own style, scripted (no LLM)
    "educational-youtube-editor": "Long-form 16:9 teaching edit",
    "youtube-clips": "Long-form video in, best standalone clips out (16:9 + 9:16 edits)",       # long-form group (2026-10-22 redesign)
    "coaching-call-clips": "Coaching / client call in, best standalone clips out",
}
ASPECTS = {"9:16": "1080x1920 vertical", "16:9": "1920x1080 horizontal", "1:1": "1080x1080 square"}
FINALS = ("testdata/raw_vsl", "testdata/main_body", "media-scratch/", "main_body_edited", "raw_vsl")  # finished videos: never re-edit

CLIP = """
CLIP MODE: this file is a clip that Content Studio's clip finder cut from one of Chris's FINISHED, already-edited videos
(hook first, then the clip, as straight cuts of the source). The footage is final-edited: do NOT cut anything out. No
silence, pause, filler, stutter or retake removal, no tightening, no re-ordering; keep every frame and Chris's natural
pauses. Skip the skill's own cut / clean-cut step and use this file as the cut. Only ADD the style: captions, graphics,
B-roll and layout, reframing to the output aspect. Use the hook line as the basis for the one-line on-screen title.
The source is 16:9 4K from his long-form set-up: work out the crops from a still."""

CAPTION_ONLY = {"fitted-stacked-captions"}  # caption-layer skills: pack_edit makes the clean cut first (reel-edit, no captions)

FITTED = """
CAPTION-ONLY STYLE: `fitted-stacked-captions` never cuts. The clean cut is already made for you (reel-edit: silences,
false starts and retakes removed, face-tracked {size}, -14 LUFS, NO captions): {cut} (cut list: {cuts}).
Use that file as the video, transcribe IT (not the raw file), plan the captions and run the skill's `sheet` until clean,
then render with `final` straight away (Content Studio is the review step, so do not stop at the preview). Keep the
skill's own fonts and colours from its setup; do not swap fonts. No B-roll, graphics, music or sound effects."""

NINE16 = {"ads-reel"}   # engine lays out 1080x1920 only: rendered 9:16, then fitted to the chosen frame (fit_frame)
# (2026-10-22: Chris's aspect choice is honoured for every video style; split-screen rebuilds its layout, no 16:9 force)
DOC_ONLY = {"lesson-doc-builder"}           # makes a document, not a video

ADS = """
ADS STYLE: follow ~/.claude/skills/ads-reel/SKILL.md end to end (ruthless cut with its ads_cut.py, re-transcribe, plan.json,
ads_engine.py, HyperFrames render, its mix.py for SFX + -14 LUFS + yuv420p). No proof photos exist yet: use generated images
and graphics (name them gen-*), never invent results; mark the CTA wording and any on-screen objection line Chris did not
say as PLACEHOLDER in report.md. Render the ad at 1080x1920 (its engine is 9:16 only; pack-edit fits it to the chosen frame afterwards). Name the master
"<Title> - 9x16 Ad.mp4" and the phone copy "<Title> - 9x16 Ad (phone).mp4"."""

SPLIT_LESSON = """
SPLIT-SCREEN LESSON: this style expects TWO tracks (camera + the notes document screen recording, e.g. a Tella export).
Content Studio uploads ONE file. If the file already shows the document beside Chris, use it as-is. If it is camera only,
build the notes document with the lesson-doc-builder skill from the transcript (his words, verbatim headings), render it as
a scrolling document track that follows what he says, and use that as the document side. Say which case it was in report.md."""

LESSON_DOC = """
LESSON DOCUMENT (no video edit): transcribe the upload (local transcription) and build the on-screen teaching document with
the lesson-doc-builder skill from what Chris says, in his own words; follow the skill's fixed teaching layout and his colours
and fonts from the profile. Deliver into the delivery folder: "<Title> - Lesson Document.pdf", the HTML version
("<Title> - Lesson Document.html", self-contained) and a PNG of the first screen ("<Title> - Lesson Document.png").
No .mp4. Where the talk has no material for a section, leave the section out rather than inventing it, and list it in report.md."""

def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])

def normalise(f):
    """Two-pass loudnorm to -14 LUFS / -1.5 dBTP; video stream copied. Skips files already within 1 LU."""
    m = lufs(f)
    if abs(float(m["input_i"]) + 14) <= 1.0: return float(m["input_i"])
    tmp = f.with_suffix(".norm.mp4")
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:"
          "measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**m)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", af, "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(f); return float(lufs(f)["input_i"])

def to_yuv420p(f):
    """Phones (iOS Photos) refuse full-range yuvj420p. Re-encode the video to limited-range yuv420p if needed; audio copied."""
    pf = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=pix_fmt", "-of", "csv=p=0", str(f)],
                        capture_output=True, text=True).stdout.strip()
    if pf == "yuv420p": return pf
    tmp = f.with_suffix(".yuv.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "scale=in_range=auto:out_range=tv,format=yuv420p", "-color_range", "tv",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(f); return f"{pf} -> yuv420p"

SIZE = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}

def dims(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])

def fit_frame(f, aspect):
    """Safety net for the chosen aspect (2026-10-22): if a render came out in another ratio (e.g. the Ads engine is 9:16 only),
    fit it into the chosen frame: the video whole and centred, over a blurred, darkened fill of itself (no black bars, nothing
    cropped). Renames a "9x16"-style ratio tag in the file name to the chosen one. Returns the (possibly new) path."""
    W, H = SIZE[aspect]; w, h = dims(f)
    if abs(w / h - W / H) < 0.02: return f, None
    tag = aspect.replace(":", "x"); new = f.with_name(re.sub(r"\b(9x16|16x9|1x1)\b", tag, f.name))
    tmp = f.with_suffix(".fit.mp4")
    vf = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:2,eq=brightness=-0.08[bg];"
          f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-filter_complex", vf, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "17", "-pix_fmt", "yuv420p", "-color_range", "tv", "-c:a", "copy", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(new)
    if new != f: f.unlink(missing_ok=True)
    return new, f"{w}x{h} -> {W}x{H} (fitted on blur)"

SIDE_HEAD = "/workspace/skills/side-head-captions/scripts/side_head.py"
# Run side_head.py with the pack python (OpenCV/numpy/MediaPipe) and the hf-env PATH (linux shims, Node 22 for stt), never the
# bare system python3: a box restart started the agent without hf-env and every Side head job failed on "No module named cv2".
PACK_PY = "/workspace/pipeline/bin/linux-shims/.venv-vision/bin/python"
def pack_env():
    env = dict(os.environ, PATH=f"/workspace/pipeline/bin/linux-shims:{Path.home()}/.local/opt/node22/bin:{Path.home()}/.local/bin:" + os.environ.get("PATH", ""))
    env["STT_ENGINE"] = "faster-whisper"  # 2026-12-03: Parakeet int8 gave garbage words; faster-whisper large-v3-turbo fp32 (bin/fw_transcribe.py)
    # Pin HyperFrames 0.8.186: stt.py runs `npx hyperframes transcribe`, which would otherwise auto-update.
    env["HYPERFRAMES_NO_UPDATE_CHECK"] = "1"
    env["HYPERFRAMES_NO_AUTO_INSTALL"] = "1"
    env["HYPERFRAMES_SKIP_SKILLS"] = "1"
    return env

def _norm_tokens(text):
    return [t for t in re.sub(r"[^a-z0-9' ]", " ", text.lower()).replace("'", "").split() if t]

FINAL_REVIEW = """You are the final quality check on a finished talking-head video by Chris West. Below are two machine transcripts of the FINAL render.
A = a clean-text transcript (judge wording by meaning, ignore small spelling slips; this model tends to silently merge repeated phrases).
B = a literal transcript from a different engine (it keeps every repeated phrase and stutter, but can contain a few junk words).
The cuts made while editing are marked ⟦JOIN n⟧ in A: the speaker's audio jumps there from one place in the raw take to another.
Look at every join and at the script as a whole for real problems:
- a word cut off or garbled at a join (half a word, "th" + "ey"), or a word clipped at the very start or end of the video
- a dangling fragment or broken sentence at a join (a lone "so"/"and"/"do", a sentence that stops or starts mid-thought)
- a line or section said twice anywhere (a restart or duplicate take that should have been dropped). CHECK B FOR THIS, A hides repeats.
  The hints below list repeated word runs found by machine; decide whether each is a real duplicate take or deliberate emphasis.
- lost meaning: a join that makes the next sentence not follow
- words that are not English or are clearly nonsense (bad transcription)
Do NOT flag: casual speech, swearing, deliberate repetition for emphasis, short natural pauses, lowercase starts.
Answer with ONLY JSON: {"ok": true} or {"ok": false, "problems": ["join 2: ... say what is wrong and which words to drop or keep", ...]}.
"""

_FILLER = {"um", "uh", "uhm", "erm", "hmm", "mm", "ah", "oh", "like", "so", "and", "the", "a", "to", "i", "it", "you", "that"}

_NUMS = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten", "11": "eleven", "12": "twelve",
         "13": "thirteen", "14": "fourteen", "15": "fifteen", "16": "sixteen", "17": "seventeen", "18": "eighteen", "19": "nineteen", "20": "twenty", "30": "thirty",
         "40": "forty", "50": "fifty", "60": "sixty", "70": "seventy", "80": "eighty", "90": "ninety", "100": "hundred", "1000": "thousand"}

def _tok_words(words):
    """[(token, word_index)] one token per caption word (apostrophes dropped; small numerals spelled out so "100" matches "hundred")."""
    out = []
    for i, w in enumerate(words):
        t = "".join(_norm_tokens(w["text"])); t = _NUMS.get(t, t)
        if t: out.append((t, i))
    return out

def _dropped_words(cap, others):
    """Words that EVERY independent transcript has but the captions lack (2026-12-03). Returns [(cap_word_index, token, other_word)]
    where the token is heard by all `others` at the same place in the caption list. One engine alone may hallucinate; two agreeing
    engines that are independent of the caption engine are trusted."""
    import difflib
    ct = _tok_words(cap); ctoks = [t for t, _ in ct]
    found = []
    for o in others:
        ot = _tok_words(o); otoks = [t for t, _ in ot]; hit = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ctoks, otoks, autojunk=False).get_opcodes():
            if tag in ("insert", "replace") and (j2 - j1) > (i2 - i1):
                have = set(ctoks[i1:i2])
                for j in range(j1, j2):
                    if otoks[j] not in have and otoks[j] not in ("um", "uh", "uhm", "hmm", "mm"): hit.setdefault((i1, otoks[j]), o[ot[j][1]])
        found.append(hit)
    agreed = []
    for (i, tok), ow in found[0].items():
        if all(any(abs(i - i2) <= 1 and tok == t2 for (i2, t2) in f) for f in found[1:]):
            agreed.append((ct[i][1] if i < len(ct) else len(cap), tok, ow))
    return sorted(agreed)

def _repeats(words, n=4, window=30):
    """Word runs of >= n tokens that occur twice within `window` words (a restart / duplicate take). Returns text hints with the time."""
    t = [("".join(_norm_tokens(w["text"])), w) for w in words]; t = [(x, w) for x, w in t if x]
    toks = [x for x, _ in t]; hints, seen = [], set()
    for i in range(len(toks) - n):
        gram = tuple(toks[i:i + n])
        if len(set(gram)) < 3: continue
        for j in range(i + 1, min(len(toks) - n + 1, i + window)):
            if tuple(toks[j:j + n]) == gram and gram not in seen and not all(x in _FILLER for x in gram):
                seen.add(gram); hints.append(f'"{" ".join(gram)}..." said at {t[i][1]["start"]:.1f}s and again at {t[j][1]["start"]:.1f}s')
    # Near-copy with one number changed ("doing 20 a day" / "doing 10 a day"): often a restart. The LLM decides vs emphasis.
    is_num = lambda x: x.isdigit() or x in _NUMS or x in _NUMS.values()
    for n2 in (4, 5):
        for i in range(len(toks) - n2):
            for j in range(i + n2, min(len(toks) - n2 + 1, i + window)):  # non-overlapping, nearby
                a, b = toks[i:i + n2], toks[j:j + n2]
                diffs = [k for k in range(n2) if a[k] != b[k]]
                if len(diffs) == 1 and is_num(a[diffs[0]]) and is_num(b[diffs[0]]):
                    key = ("~", tuple(a), tuple(b))  # 2026-12-10: lists are unhashable; crashed final_review on jobs 1210021847-1717 and 1210031007-2131
                    if key not in seen:
                        seen.add(key); hints.append(f'"{" ".join(a)}..." at {t[i][1]["start"]:.1f}s and similar "{" ".join(b)}..." at {t[j][1]["start"]:.1f}s (possible number restart; keep the last take if it is a correction)')
    return hints

def _transcribe_check(video, cutdir):
    """The final render, transcribed by three engines: A faster-whisper large-v3-turbo fp32 (same text engine as the captions),
    B Parakeet (literal, independent, keeps repeats), C faster-whisper small.en fp32 (independent weights)."""
    d = cutdir / "side-head"; d.mkdir(parents=True, exist_ok=True)
    fa, fb, fc = d / "final_check.json", d / "final_check_parakeet.json", d / "final_check_small.json"
    for f in (fa, fb, fc): f.unlink(missing_ok=True)
    r = subprocess.run(["/usr/bin/python3", "/workspace/pipeline/bin/fw_transcribe.py", str(video), str(fa)], capture_output=True, text=True)
    if r.returncode or not fa.exists(): raise RuntimeError("final review could not transcribe the render: " + (r.stderr or r.stdout)[-300:])
    env = dict(pack_env(), STT_ENGINE="local")
    subprocess.run([PACK_PY if os.path.exists(PACK_PY) else sys.executable, "/workspace/skills/side-head-captions/scripts/stt.py", str(video), str(fb)], capture_output=True, text=True, env=env)
    subprocess.run(["/usr/bin/python3", "/workspace/pipeline/bin/fw_transcribe.py", str(video), str(fc)], capture_output=True, text=True,
                   env=dict(os.environ, FW_MODEL="Systran/faster-whisper-small.en"))
    load = lambda f: json.loads(f.read_text())["words"] if f.exists() else None
    return load(fa), load(fb), load(fc)

def final_review(video, cutdir, caption_words_json, log=print):
    """Final check before a Side head job can finish (2026-12-03): transcribe the FINAL render with three engines, flag caption words that
    two independent engines hear but the captions lack (returned as fixes), flag repeated runs, and have bin/llm read the transcripts with
    the cut joins marked. Returns (ok, problems, fixes) where fixes = [(caption_word_index, token, independent_word)] to insert."""
    import difflib
    try: fin, par, sm = _transcribe_check(video, cutdir)
    except RuntimeError as e: return False, [str(e)], []
    problems, fixes = [], []
    cap = json.loads(Path(caption_words_json).read_text())["words"]
    cn = _norm_tokens(" ".join(w["text"] for w in cap))
    for nm, o in (("faster-whisper", fin), ("Parakeet", par), ("small.en", sm)):
        if o: log(f"[pack-edit] final review: captions vs {nm} transcript of the final render: {difflib.SequenceMatcher(None, cn, _norm_tokens(' '.join(w['text'] for w in o)), autojunk=False).ratio():.0%} match")
    indep = [o for o in (par, sm) if o]
    if len(indep) == 2:
        fixes = _dropped_words(cap, indep)
        if fixes: log("[pack-edit] final review: caption words missing that both independent engines hear: " + ", ".join(f"'{t}' at {cap[min(i, len(cap) - 1)]['start']:.1f}s" for i, t, _ in fixes))
    else:
        log("[pack-edit] final review: WARNING only one independent transcript available; dropped-word check skipped")
    if difflib.SequenceMatcher(None, cn, _norm_tokens(" ".join(w["text"] for w in fin)), autojunk=False).ratio() < 0.85:
        problems.append("captions do not match the audio of the final render (less than 85% of words agree)")
    keep = json.loads((cutdir / "edit.json").read_text())["keepRanges"]
    joins, acc = [], 0.0
    try: src_words = json.loads((cutdir / "work" / "words_accurate.json").read_text())["words"]
    except Exception: src_words = None
    for i, k in enumerate(keep[:-1]):
        acc += k["end"] - k["start"]
        gap0, gap1 = k["end"], keep[i + 1]["start"]  # a join only counts if the cut removed spoken words; plain pause trims are not joins
        if src_words is None or any(gap0 - 0.02 <= (w["start"] + w["end"]) / 2 <= gap1 + 0.02 for w in src_words): joins.append(acc)
    parts, ji = [], 0
    for w in fin:
        while ji < len(joins) and w["start"] >= joins[ji] - 0.05: parts.append(f"⟦JOIN {ji + 1}⟧"); ji += 1
        parts.append(w["text"])
    while ji < len(joins): parts.append(f"⟦JOIN {ji + 1}⟧"); ji += 1
    hints = _repeats(par or fin) + [h for h in _repeats(fin) if h not in _repeats(par or [])]
    prompt = FINAL_REVIEW + "\nREPEAT HINTS: " + ("; ".join(hints) if hints else "none found") + "\n\nTRANSCRIPT A:\n" + " ".join(parts) \
             + "\n\nTRANSCRIPT B (literal):\n" + (" ".join(w["text"] for w in par) if par else "(unavailable)")
    last = ""
    for n in range(3):
        o = subprocess.run(["/workspace/pipeline/bin/llm", "--tools", "none", "-"], input=prompt, capture_output=True, text=True, timeout=1500)  # 2026-12-10: bounded
        try:
            ans = json.loads(re.search(r"\{.*\}", o.stdout, re.S).group(0)); break
        except Exception: last = " | ".join(l.strip() for l in o.stderr.splitlines() if l.strip().startswith("[llm]")) or (o.stdout or o.stderr)[-200:]
    else:
        return False, problems + ["final review: the LLM did not answer: " + last], fixes
    if not ans.get("ok", False): problems += [str(x) for x in ans.get("problems", [])] or ["final review: LLM flagged the cut without details"]
    return (not problems and not fixes), problems, fixes

def apply_caption_fixes(words_json, fixes, log=print):
    """Insert the words two independent engines heard into the caption list (timing from the literal engine, clamped between neighbours)."""
    J = json.loads(Path(words_json).read_text()); W = J["words"]
    for idx, tok, ow in sorted(fixes, key=lambda f: -f[0]):
        prev = W[idx - 1] if idx > 0 else None; nxt = W[idx] if idx < len(W) else None
        st, en = float(ow["start"]), float(ow["end"])
        if prev: st = max(st, prev["start"] + 0.06)
        if nxt: en = min(en, nxt["end"] - 0.06)
        if en - st < 0.12: en = st + 0.12
        if prev and prev["end"] > st: prev["end"] = st
        if nxt and nxt["start"] < en: nxt["start"] = en
        W.insert(idx, {**{k: v for k, v in (prev or nxt or {}).items() if k not in ("text", "start", "end")}, "text": ow["text"], "start": round(st, 3), "end": round(en, 3)})
        log(f"[pack-edit] caption fix: inserted '{ow['text']}' at {st:.2f}s")
    Path(words_json).write_text(json.dumps(J))

def side_head(src, out, a, title):
    """Side head (caption-only, scripted, no LLM): clean cut first, then side_head.py. 9:16 = reel-edit (face-tracked vertical);
    1:1 / 16:9 = longform-edit (frame kept), then side_head.py crops around the face to the ratio.
    2026-12-03: cut + captions are followed by a final review of the finished render; on a problem it re-cuts once with the problems
    as notes, and if it still fails the job fails (render moved to out/rejected/, never to Finished)."""
    notes, recut, fixed = "", False, 0
    for attempt in range(4):
        rc, v, cutdir = _side_head_once(src, out, a, title, notes)
        if a.clip or a.dry or rc != 0: return rc
        ok, problems, fixes = final_review(v, cutdir, cutdir / "side-head" / "words.json", log=lambda m: print(m, flush=True))
        if ok:
            print("[pack-edit] final review: OK", flush=True); return 0
        print("[pack-edit] final review found problems: " + " | ".join(problems + [f"caption missing '{t}'" for _, t, _ in fixes]), flush=True)
        if fixes and not problems and fixed < 2:  # captions only: add the missing words and caption again (the cut is fine)
            apply_caption_fixes(cutdir / "side-head" / "words.json", fixes, log=lambda m: print(m, flush=True)); fixed += 1; notes = ""
            v.unlink(missing_ok=True); print("[pack-edit] re-captioning with the missing words added", flush=True); continue
        if problems and not recut:
            recut, notes = True, " ; ".join(problems); print("[pack-edit] re-cutting once with those notes", flush=True)
            v.unlink(missing_ok=True); continue
        rej = Path("/workspace/pipeline/out/rejected") / out.name; rej.mkdir(parents=True, exist_ok=True)
        try: v.replace(rej / v.name)
        except Exception: pass
        (out / "report.md").unlink(missing_ok=True)
        print(f"[pack-edit] side head FAILED final review: {' | '.join(problems)}. Render kept in {rej} (not in Finished).", flush=True)
        return 1
    return 1

def _side_head_once(src, out, a, title, notes=""):
    slug = f"sidehead_{__import__('zlib').crc32(str(out).encode()):08x}_{out.name}"
    cutdir = Path("/workspace/edit-work") / slug
    if a.clip:  # clip-finder clip: already a straight cut of finished footage; no clean cut (2026-10-22)
        cmd, cut = None, src
    elif a.aspect == "9:16":
        cmd, cut = ["/workspace/pipeline/reel-edit/run.sh", str(src), "--captions", "none", "--review", "--out", str(cutdir)], cutdir / "edited.mp4"
    else:
        cmd, cut = ["/workspace/pipeline/longform-edit/run.sh", str(src), "--review", "--out", str(cutdir)], cutdir / "final.mp4"
    if cmd and notes: cmd += ["--notes", notes]
    if cmd:
        print(f"[pack-edit] side head: clean cut first ({Path(cmd[0]).parent.name}: accurate transcript + cutter + LLM mistake/duplicate review, no captions)", flush=True)
        if a.dry: print(" ".join(cmd)); return 0, None, cutdir
        # After a failed caption step (e.g. Parakeet missing), reuse the clean cut, but ONLY if it was made from this same source
        # file AND went through the review pass (and no retry notes are pending). Anything else is cut again from scratch (2026-12-02).
        stamp = cutdir / "source.json"; st = src.stat()
        me = {"src": str(src), "size": st.st_size, "mtime": int(st.st_mtime), "aspect": a.aspect, "review": True, "accurate": True}
        try: same = (not notes) and cut.exists() and json.loads(stamp.read_text()) == me and json.loads((cutdir / "summary.json").read_text()).get("review") is True
        except Exception: same = False
        if same:
            print(f"[pack-edit] side head: reusing clean cut {cut} (same source, review pass done)", flush=True)
        else:
            if cut.exists(): print("[pack-edit] side head: existing cut is from a different source, had no review pass, or needs a re-cut; cutting again", flush=True)
            stamp.unlink(missing_ok=True); cut.unlink(missing_ok=True); (cutdir / "side-head" / "words.json").unlink(missing_ok=True)
            r = subprocess.run(cmd, stdout=sys.stdout, stderr=sys.stdout)
            if r.returncode or not cut.exists():
                print(f"[pack-edit] side head FAILED: the clean cut step failed (rc={r.returncode}). Not captioning the uncut video.", flush=True)
                return (r.returncode or 1), None, cutdir
            sm = json.loads((cutdir / "summary.json").read_text())
            if sm.get("review") is not True:
                print("[pack-edit] side head FAILED: clean cut did not run the review pass. Not captioning.", flush=True); return 1, None, cutdir
            stamp.write_text(json.dumps(me))
            print(f"[pack-edit] side head: clean cut done: {sm.get('cuts')} cuts, {sm.get('sourceMin', sm.get('sourceS'))} -> {sm.get('outputMin', sm.get('outputS'))}", flush=True)
    else:
        print("[pack-edit] side head: clip is final footage, no clean cut", flush=True)
        if a.dry: return 0, None, cutdir
        cutdir.mkdir(parents=True, exist_ok=True)
    wj = cutdir / "side-head" / "words.json"  # captions must come from faster-whisper; drop any word list made by an older engine (Parakeet int8 = junk)
    try:
        if wj.exists() and "faster-whisper" not in json.loads(wj.read_text()).get("_engine", ""): wj.unlink()
    except Exception: wj.unlink(missing_ok=True)
    name = f"{title} - {a.aspect.replace(':', 'x')} Reel (Side head).mp4"
    print(f"[pack-edit] side head: placing one word at a time beside the head", flush=True)
    r = subprocess.run([PACK_PY if os.path.exists(PACK_PY) else sys.executable, SIDE_HEAD, str(cut), str(out / name), "--aspect", a.aspect, "--work", str(cutdir / "side-head"),
                        "--debug", str(cutdir / "side-head" / "check")], stdout=sys.stdout, stderr=sys.stdout, env=pack_env())
    v = out / name
    if v.exists():
        print(f"[pack-edit] loudness {v.name}: {normalise(v):.1f} LUFS", flush=True)
        print(f"[pack-edit] pixel format {v.name}: {to_yuv420p(v)}", flush=True)
        (out / "report.md").write_text(f"# Side head: {title}\n\nSource: {src.name}\nClean cut: {cut} (cut list {cutdir / 'cuts.md'})\n"
            f"Captions: one word at a time, Neue Haas Grotesk Display Pro Bold (Chris's brand font, Side head only), white with a soft shadow, beside the head in blank space, one side for the whole clip.\n"
            f"Placements and check frames: {cutdir / 'side-head'}\nOutput: {name} ({a.aspect}), -14 LUFS, yuv420p.\n")
    return (r.returncode if v.exists() else (r.returncode or 1)), v, cutdir

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--style", default="business-short-form-reels")
    ap.add_argument("--title", default=""); ap.add_argument("--notes", default=""); ap.add_argument("--out"); ap.add_argument("--dry", action="store_true")
    ap.add_argument("--aspect", default="9:16", choices=list(ASPECTS), help="output aspect ratio (Content Studio upload choice)")
    ap.add_argument("--clip", action="store_true", help="input is a clip-finder clip of finished footage: add the style only, cut nothing")
    a = ap.parse_args(); src = Path(a.video).resolve()
    if a.style not in STYLES: sys.exit(f"unknown style {a.style}; one of: {', '.join(STYLES)}")
    # Public copy: Creator Skill Pack styles are not bundled. Fail clearly instead of sending Claude after a missing SKILL.md.
    _sk_dirs = [Path.home() / ".claude/skills" / a.style, Path("/workspace/skills") / a.style]
    if not any((d / 'SKILL.md').exists() for d in _sk_dirs):
        _have = [s for s in STYLES if (Path('/workspace/skills') / s / 'SKILL.md').exists() or (Path.home() / '.claude/skills' / s / 'SKILL.md').exists()]
        sys.exit(f"style '{a.style}' is not installed on this box (no SKILL.md). Installed styles: {', '.join(_have) or 'none'}. "
                 "Plain cut (reel-edit) and clean cut (longform-edit) need no style skill.")
    if any(k in str(src) for k in FINALS): sys.exit(f"{src.name} is a finished video (VSL / main body / posted reel). Pack styles only edit raw takes.")
    out = Path(a.out or f"/workspace/pipeline/out/pack/{dt.date.today()}_{src.stem}").resolve(); out.mkdir(parents=True, exist_ok=True)
    extra = ""
    if a.style == "side-head-captions":
        title = a.title or src.stem.split("_", 2)[-1].replace("_", " ").replace("-", " ").title()
        rc = side_head(src, out, a, title); print(f"[pack-edit] done rc={rc}", flush=True); sys.exit(rc)
    if a.style in CAPTION_ONLY:
        cutdir = Path("/workspace/edit-work") / f"cleancut_{__import__('zlib').crc32(str(out).encode()):08x}_{out.name}"
        cmd = ["/workspace/pipeline/reel-edit/run.sh", str(src), "--captions", "none", "--aspect", a.aspect, "--out", str(cutdir)] + (["--no-cuts"] if a.clip else [])
        print(f"[pack-edit] clean cut first (reel-edit {a.aspect}, no captions)", flush=True)
        if not a.dry: subprocess.run(cmd, check=True, stdout=sys.stdout, stderr=sys.stdout)
        if a.clip: print("[pack-edit] clip mode: reframe only (reel-edit --no-cuts), nothing cut", flush=True)
        extra = FITTED.format(cut=cutdir / "edited.mp4", cuts=cutdir / "cuts.md", size="x".join(map(str, SIZE[a.aspect])))
    if a.clip and a.style == "ads-reel": extra += "\nCLIP MODE OVERRIDES the Ads ruthless cut: do NOT run ads_cut.py; use the clip as-is (transcribe it for word timings).\n"
    if a.clip and a.style in CAPTION_ONLY: extra += "\nThe clean cut above was made with --no-cuts (clip mode): it is only reframed, nothing was removed.\n"
    extra += {"ads-reel": ADS, "split-screen-document-plus-animations": SPLIT_LESSON, "lesson-doc-builder": LESSON_DOC}.get(a.style, "")
    title = a.title or src.stem.split("_", 2)[-1].replace("_", " ").replace("-", " ").title()
    task = f"""You are the Content Editor for Chris West (AIOB). Edit ONE raw video with the `{a.style}` skill
(~/.claude/skills/{a.style}/SKILL.md). Setup is done: read ~/.claude/creator-profile/profile.json and the notes files
(~/.claude/creator-profile/notes/all-styles.md and notes/{a.style}.md if present); rules there win over SKILL.md.
This is a Linux box: run `source /workspace/pipeline/bin/hf-env` in every shell first (Node 22, HyperFrames, local
transcription, Linux stand-ins for the Mac-only pieces). Work in build-first mode: do not ask questions, decide and report.

Raw file: {src}
Title: {title}
Extra direction from Chris: {a.notes or "none"}{CLIP if a.clip else ""}{extra}
Output aspect ratio: {a.aspect} ({ASPECTS[a.aspect]}). Chris picked this at upload. If the style is designed for another ratio, keep the style's look
and rebuild its layout for {a.aspect} (do not letterbox); name the files with the ratio (e.g. "- {a.aspect.replace(':', 'x')} Reel").
Deliver into: {out}
- Keep the CUT file, crops (hf-media) and project in /workspace/edit-work/<slug>/ and /workspace/edit-projects/; put ONLY the finished preview .mp4 (master + phone copy) and report.md in the delivery folder (it is uploaded to Content Studio as-is).
- Follow the skill's workflow end to end, render ONE preview (no sound effects unless a sfx map exists, no music).
- End the edit 0.15-0.3 s after the last spoken word (no lingering silence, filler, held caption or overlay after he finishes talking).
- Use the source's real frame rate when cutting (pass --fps to the cut step if it isn't 23.976).
- Render with pixel format yuv420p (limited/tv range), never yuvj420p: phones refuse to save full-range files. (It is also checked after you finish.)
- Loudness is normalised to -14 LUFS automatically after you finish; don't spend time on it.
- Never invent proof (client results, numbers, DMs, screenshots). Keep Chris's words verbatim, swearing included.
- Write {out}/report.md: the plan table, what you chose, every stand-in or invented detail, and the output file names.
- Do not post, upload or message anything."""
    if a.dry: print(task); return
    (out / "task.md").write_text(task)
    print(f"[pack-edit] {a.style}: editing {src.name} (Claude Code via bin/llm); rendering when done", flush=True)
    env = dict(os.environ, PATH=f"/workspace/pipeline/bin/linux-shims:{Path.home()}/.local/opt/node22/bin:{Path.home()}/.local/bin:" + os.environ.get("PATH", ""))
    r = subprocess.run(["/workspace/pipeline/bin/llm", "--tools", "shell", "--cwd", "/workspace", "-"], input=task, text=True, env=env,
                       stdout=open(out / "agent.md", "w"), stderr=sys.stdout)
    if a.style not in DOC_ONLY:
        for v in sorted(out.glob("*.mp4")):
            try:
                _, how = fit_frame(v, a.aspect)
                if how: print(f"[pack-edit] frame {v.name}: {how}", flush=True)
            except Exception as e: print(f"[pack-edit] frame fit failed on {v.name}: {e}", flush=True)
    vids = sorted(out.glob("*.mp4"))
    for v in vids:
        try: print(f"[pack-edit] loudness {v.name}: {normalise(v):.1f} LUFS", flush=True)
        except Exception as e: print(f"[pack-edit] loudness step failed on {v.name}: {e}", flush=True)
        try: print(f"[pack-edit] pixel format {v.name}: {to_yuv420p(v)}", flush=True)
        except Exception as e: print(f"[pack-edit] yuv420p step failed on {v.name}: {e}", flush=True)
    print(f"[pack-edit] done rc={r.returncode}; {len(vids)} video(s): " + ", ".join(v.name for v in vids), flush=True)
    if a.style in DOC_ONLY:
        docs = sorted(list(out.glob("*.pdf")) + list(out.glob("*.html")))
        print(f"[pack-edit] done rc={r.returncode}; {len(docs)} document file(s): " + ", ".join(d.name for d in docs), flush=True)
        sys.exit(r.returncode or (0 if docs else 1))
    sys.exit(r.returncode or (0 if vids else 1))

if __name__ == "__main__":
    main()
