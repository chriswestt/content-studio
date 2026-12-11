"""Thin wrapper over the AttentionOS media-py cut engine (MIT), used as a plain CLI.
No AttentionOS agents, database or validators: just prep -> cut-plan -> render.

prep:     proxy + word-level whisper.cpp transcript + silence map + face analysis
cut-plan: silences, retakes (last full take wins), "cut that" notes, restarts, fillers -> keepRanges
render:   9:16 (reels) or 16:9 (long-form), captions, voice clean-up, loudness
"""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path("/workspace/pipeline")
MEDIA = str(ROOT / ".venv/bin/attentionos-media")
ASR_MODEL = os.environ.get("PIPELINE_ASR_MODEL", "whisper-base.en")

REEL_CUT = {}  # media-py defaults are tuned for reels (pauses <= 0.15 s)
LONG_CUT = {"maxPauseS": 0.45, "sentencePauseS": 0.3, "hookProtectS": 0.0, "retakeWindowS": 120.0,
            "islandMaxS": 0.5, "wordPadS": 0.08}

# After the last spoken word, keep this much air and no more (Chris, 2026-12-03: endings were dragging past the last line).
END_PAD = 0.20  # seconds; stay inside 0.15–0.30


def media(cmd, payload, log=None):
    r = subprocess.run([MEDIA, cmd], input=json.dumps(payload), capture_output=True, text=True)
    if log:
        Path(log).write_text(r.stderr[-20000:])
    try:
        out = json.loads(r.stdout)
    except Exception:
        raise RuntimeError(f"media-py {cmd} failed: {r.stderr[-1500:]}")
    if "error" in out:
        raise RuntimeError(f"media-py {cmd}: {out['error']}")
    return out


def prep(src, work, asr=True):
    work = Path(work).resolve(); work.mkdir(parents=True, exist_ok=True)
    p = {"source": str(src), "workDir": str(work), "contactSheet": False}
    p["asr"] = {"engine": "whispercpp", "model": ASR_MODEL, "language": "en"} if asr else {"engine": "none"}
    out = media("prep", p, work / "prep.log")
    (work / "prep.json").write_text(json.dumps(out, indent=1))
    return out


def cut_plan(prepped, options=None):
    audio = prepped["audio"]["path"] if isinstance(prepped["audio"], dict) else prepped["audio"]
    return media("cut-plan", {"audioPath": audio, "transcript": {"words": prepped["transcript"]["words"]},
                              "sourcePath": prepped["source"], "durationS": prepped["probe"]["durationS"],
                              "options": options or {}})


REVIEW_PROMPT = """You are the editor of a raw talking-head recording by Chris West. An automatic cutter already removed some takes and pauses.
Below is the whole transcript in order. Words that SURVIVED the cutter are numbered like [12]word. Text the cutter already deleted is shown as ⟦cut: ...⟧ (already deleted; each has an id like ⟦cut#4: ...⟧).
Read the surviving words top to bottom as the finished video and fix what is still wrong by telling me which numbered ranges to delete.

DELETE:
- False starts and restarts: when he stops and starts the line or section again, drop the FIRST attempt and keep the restart (the last clean attempt).
- Flubs, stutters, abandoned half-sentences, dangling fragments left behind by an earlier cut (a lone "Do" / "Fine" / "and" / "so" before a different sentence).
- Duplicated takes: the same point said two or more times (even when reworded or mis-heard by the speech-to-text); keep only the best, LAST complete take.
- Off-script talk that is not part of the video: talking to the AI tool, the editor or the camera setup, "wait", "hold on", "let me redo that", "cut that", reading notes.
- Whole early passages (even 30-60 seconds) when the same material is said again, more cleanly, later. The cutter often keeps scraps of an early attempt while the complete take comes later; the video must OPEN with the hook line of the final clean take, not with a scrap of an abandoned attempt.
KEEP everything else, word for word: unique content, deliberate repetition for emphasis (short punchy repeats like "No. No."), jokes, swearing.
Do not rewrite, reorder or merge. Do not worry about pauses or silence (handled elsewhere). The transcript is machine-made and has errors: judge by meaning.
Check every deletion against the ⟦cut⟧ markers: if the cutter removed a doubled word or a repeated phrase right next to a fragment, that fragment may be the real sentence: keep it so the sentence still reads whole.
After your deletions the surviving script must read as one coherent, complete video from the first word to the last. Never delete a whole unique idea.

The cutter is usually right about restarts and stutters ("you still come to me, you still DM me" -> keep only the restart; "20 a day, 10 a day" -> a restart, keep the last). Only list a ⟦cut#N⟧ under "restore" when removing it left a sentence broken or missing words, or removed something said only ONCE in the whole recording (a list item, a point with no clean repeat anywhere else: the cutter sometimes mislabels those as restarts) (e.g. "You don't care about ⟦cut: the job.⟧ The job is mindless", or "people want ⟦cut: money.⟧ Money is not everything"). Never restore a repeat, restart, stutter or earlier attempt just because it sounds fine.
Look hard at the first 60 seconds: the video must open on the hook of the final clean take, with no scrap of an earlier attempt in front of it. If the first surviving words come straight after a ⟦cut⟧ and do not read like a deliberate opening line (a sentence that continues someone's argument, a second attempt at something, a line he then says again in a better form a few sentences later), delete them.

Answer with ONLY a JSON object: {"remove": [[first_index, last_index, "short reason"], ...], "restore": [N, ...]} (indexes inclusive, from the numbers below). If nothing, {"remove": [], "restore": []}.

TRANSCRIPT:
"""


def _kept_words(words, keep):
    out = []
    for w in words:
        m = (w["start"] + w["end"]) / 2
        if any(k["start"] <= m <= k["end"] for k in keep):
            out.append(w)
    return out


def _review_once(edit, words, tries=3, log=print, allow_restore=True, notes=""):
    """Second cut pass for Side head: an LLM reads what the deterministic cutter kept and removes leftover false starts,
    restarts, duplicated takes and flubs (keeps the last attempt). Raises if the model never answers, so a job fails loudly
    instead of captioning an uncut video. Adds the removals to edit['cuts'] (kind 'llm_review') and updates keepRanges/stats."""
    import re, time
    kept = _kept_words(words, edit["keepRanges"])
    if not kept:
        return edit
    ids = {id(w): i for i, w in enumerate(kept)}
    parts, gone, runs = [], [], []
    def flush():
        if gone:
            runs.append((gone[0]["start"], gone[-1]["end"]))
            parts.append(f"⟦cut#{len(runs) - 1}: " + " ".join(g["text"] for g in gone[:40]) + (" ..." if len(gone) > 40 else "") + "⟧"); gone.clear()
    for w in words:
        if id(w) in ids:
            flush(); parts.append(f"[{ids[id(w)]}]{w['text']}")
        else: gone.append(w)
    flush()
    text = " ".join(parts)
    last = None
    for n in range(1, tries + 1):
        out = ""
        try:
            r = subprocess.run(["/workspace/pipeline/bin/llm", "--tools", "none", "-"], input=REVIEW_PROMPT + text + (("\n\nA reviewer watched the previous render of this edit and found these problems; fix them in this pass:\n" + notes) if notes else ""), capture_output=True, text=True, timeout=1500)  # 2026-12-10: bin/llm kills a stalled model itself: Grok 420 s + Claude 900 s max (was 2400)
            out = r.stdout.strip()
            m = re.search(r"\{.*\}", out, re.S)
            if m is None:  # 2026-12-07 job 1208013801-8d39: bin/llm gave no answer (Claude spend limit + Codex usage limit); show why instead of "'NoneType' object has no attribute 'group'"
                why = " | ".join(l.strip() for l in r.stderr.splitlines() if l.strip().startswith("[llm]")) or r.stderr.strip()[-300:]
                raise RuntimeError(f"LLM gave no JSON answer (exit {r.returncode}): {why}")
            ans = json.loads(m.group(0))
            rem = [(int(a), int(b), str(why)) for a, b, why in ans.get("remove", [])]
            restore = [int(n) for n in ans.get("restore", []) if allow_restore and 0 <= int(n) < len(runs)]
            break
        except Exception as e:
            last = f"{e}; llm said: {out[-200:]}"
            log(f"[review] attempt {n}/{tries} failed: {last}")
            time.sleep(5)
    else:
        raise RuntimeError(f"LLM review pass failed after {tries} tries ({last}). Not captioning an uncut video.")
    keep = [dict(k) for k in edit["keepRanges"]]
    for n in restore:  # put back words the cutter wrongly removed
        keep.append({"start": max(0.0, runs[n][0] - 0.03), "end": runs[n][1] + 0.03})
    edit["cuts"] = [c for c in edit["cuts"] if not any(c["start"] - 0.05 <= runs[n][0] <= c["end"] for n in restore)]
    keep.sort(key=lambda k: k["start"]); merged = []
    for k in keep:
        if merged and k["start"] <= merged[-1]["end"] + 0.01: merged[-1]["end"] = max(merged[-1]["end"], k["end"])
        else: merged.append(dict(k))
    keep = merged
    added = []
    for a, b, why in sorted(rem):
        a = max(0, a); b = min(len(kept) - 1, b)
        if b < a: continue
        s = max(0.0, kept[a]["start"] - 0.03)
        e = kept[b]["end"] + 0.03
        # leave 0.08 s of room around the neighbouring kept words: whisper-base word starts run late, and a hard cut at
        # the next word's start clipped "You're" in job 1202215155-0987 (2026-12-03)
        if a > 0: s = min(kept[a - 1]["end"] + 0.08, kept[a]["start"])
        if b < len(kept) - 1: e = max(kept[b]["end"] + 0.03, kept[b + 1]["start"] - 0.08)
        new = []
        for k in keep:
            if e <= k["start"] or s >= k["end"]: new.append(k); continue
            if k["start"] < s - 0.05: new.append({"start": k["start"], "end": s})
            if k["end"] > e + 0.05: new.append({"start": e, "end": k["end"]})
        keep = new
        added.append({"start": round(s, 3), "end": round(e, 3), "kind": "llm_review", "reason": why,
                      "words": [w["text"] for w in kept[a:b + 1]]})
    keep = [k for k in keep if k["end"] - k["start"] > 0.1]
    # Trailing pad around an LLM cut / restore must not extend the edit past the last kept word.
    if keep and kept:
        last_w = [w for w in kept if w["end"] > keep[-1]["start"] and w["start"] < keep[-1]["end"]]
        if last_w and (last_w[-1]["end"] - last_w[-1]["start"]) <= 0.8:
            keep[-1]["end"] = min(keep[-1]["end"], last_w[-1]["end"] + END_PAD)
    edit["keepRanges"] = keep
    edit["cuts"] = sorted(edit["cuts"] + added, key=lambda c: c["start"])
    st = edit["stats"]; out_s = sum(k["end"] - k["start"] for k in keep)
    st.update({"outputS": round(out_s, 3), "removedS": round(st["sourceS"] - out_s, 3), "cutCount": len(edit["cuts"]), "keepCount": len(keep), "llmReviewCuts": len(added), "llmRestored": len(restore)})
    log(f"[review] LLM pass removed {len(added)} more span(s), restored {len(restore)} cutter removal(s): {st['removedS']:.1f}s removed in total")
    return edit


def llm_review(edit, words, log=print, passes=2, notes=""):
    """Two review passes (the second one only removes), so a scrap the first pass missed still goes."""
    for i in range(passes):
        edit = _review_once(edit, words, log=log, allow_restore=(i == 0), notes=notes)
    return edit


def refine_boundaries(edit, words, audio_path, log=print):
    """Final polish of every cut edge using the accurate word list (2026-12-03): a kept range must start just before its first whole
    word and end just after its last whole word, at the quietest 10 ms frame nearby. Fixes clipped first/last words ("You're",
    "It's") and mid-word joins; drops kept ranges that hold no word (pure breath/silence)."""
    import numpy as np
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, dtype=np.float32)
    n = 160; fr = len(a) // n
    if fr < 10: return edit
    en = 20 * np.log10(np.sqrt((a[: fr * n].reshape(fr, n) ** 2).mean(1)) + 1e-7); en = np.convolve(en, np.ones(3) / 3, mode="same")
    dur = len(a) / 16000.0
    def valley(lo, hi):
        lo, hi = max(0.0, lo), min(dur, hi)
        if hi <= lo: return None
        i0, i1 = int(lo * 100), max(int(lo * 100) + 1, int(hi * 100))
        return (i0 + int(np.argmin(en[i0:i1]))) / 100.0
    ws = sorted(words, key=lambda w: w["start"]); out = []
    for k in edit["keepRanges"]:
        inside = [w for w in ws if k["start"] <= (w["start"] + w["end"]) / 2 <= k["end"]]
        if not inside: continue                                   # no spoken word in this range: drop it
        f, l = inside[0], inside[-1]
        prev = next((w for w in reversed(ws) if w["end"] <= f["start"] + 0.01 and w is not f), None)
        nxt = next((w for w in ws if w["start"] >= l["end"] - 0.01 and w is not l), None)
        gb = (f["start"] - prev["end"]) if prev else 9.0           # free gap before / after: words that touch (Parakeet edges often do) leave no room
        ga = (nxt["start"] - l["end"]) if nxt else 9.0
        pb, pa = min(0.04, max(0.0, gb * 0.5)), min(0.04, max(0.0, ga * 0.5))
        s0 = valley(f["start"] - min(0.22, gb * 0.8), f["start"] - pb - 0.005) if gb > 0.05 else None
        e0 = valley(l["end"] + pa + 0.005, l["end"] + min(0.15, ga * 0.8)) if ga > 0.05 else None
        start = min(s0 if s0 is not None else f["start"] - pb, f["start"] - pb)
        end = max(e0 if e0 is not None else l["end"] + pa, l["end"] + pa)
        if k["start"] == 0.0 or start < 0: start = max(0.0, start)
        # Smeared word times can leave seconds of dead air (e.g. "license" timed 2 s past where speech ended).
        # Pull start/end to the real onset/offset in this range, keeping a 60 ms pad.
        win0, win1 = max(0.0, min(start, f["start"]) - 0.05), min(dur, max(end, l["end"]) + 0.05)
        i0, i1 = int(win0 * 100), max(int(win0 * 100) + 1, int(win1 * 100))
        active = [i for i, v in enumerate(en[i0:i1]) if v > -50]
        if active:
            onset, offset = win0 + active[0] / 100.0, win0 + active[-1] / 100.0
            if start < onset - 0.08: start = onset - 0.06
            if end > offset + 0.08: end = offset + 0.06
        out.append({"start": round(max(0.0, start), 3), "end": round(min(dur, end), 3)})
    merged = []
    for k in out:
        if merged and k["start"] <= merged[-1]["end"] + 0.02: merged[-1]["end"] = max(merged[-1]["end"], k["end"])
        else: merged.append(k)
    if merged:
        edit["keepRanges"] = merged
        st = edit["stats"]; o = sum(k["end"] - k["start"] for k in merged)
        st.update({"outputS": round(o, 3), "removedS": round(st["sourceS"] - o, 3), "keepCount": len(merged)})
        log(f"[refine] cut edges snapped to whole words: {len(merged)} kept range(s), {o:.1f}s")
    return trim_ending(edit, words, audio_path, log=log)


def _audio_energy(audio_path):
    """10 ms RMS energy (dBFS) of a mono 16 kHz decode, plus duration in seconds."""
    import numpy as np
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                     capture_output=True).stdout, dtype=np.float32)
    n = 160
    fr = len(a) // n
    if fr < 1:
        return None, 0.0
    en = 20 * np.log10(np.sqrt((a[: fr * n].reshape(fr, n) ** 2).mean(1)) + 1e-7)
    return en, len(a) / 16000.0


def last_speech_t(en, t0, t1):
    """End time of the last real spoken run in [t0, t1].

    A run starts at speech-level energy and continues through quieter decay/sibilants. Short holes
    inside a word or phrase are merged. After a run ends, a later short burst (breath, chair, mouth
    click) is ignored; a later phrase long enough to be speech is kept, even after a pause.
    """
    if en is None or len(en) < 5:
        return None
    SPEECH, TAIL, MIN_RUN, GAP_MERGE = -35.0, -45.0, 0.12, 0.35
    i0 = max(0, int(round(t0 * 100)))
    i1 = min(len(en), max(i0 + 1, int(round(t1 * 100))))
    runs, in_run, start, last = [], False, None, None
    for i in range(i0, i1):
        v = en[i]
        if not in_run:
            if v > SPEECH:
                in_run, start, last = True, i, i
        else:
            if v > TAIL:
                last = i
            elif (i - last) / 100.0 >= GAP_MERGE:
                runs.append((start / 100.0, last / 100.0))
                in_run, start, last = False, None, None
    if in_run:
        runs.append((start / 100.0, last / 100.0))
    kept = []
    for r in runs:
        if r[1] - r[0] >= MIN_RUN or (kept and r[0] - kept[-1][1] < GAP_MERGE):
            kept.append(r)
    return kept[-1][1] if kept else None


def trim_ending(edit, words, audio_path, log=print):
    """Clamp the last kept range so the edit ends END_PAD (0.15–0.3 s) after the last real spoken
    word. Parakeet often smears the last word 1–4 s into silence, and a -50 dB energy trim treats
    later breaths or room noise as speech — both left endings dragging (Chris, 2026-12-03).
    Never extends the end; never cuts mid-thought (only the silence after the last word)."""
    keep = edit.get("keepRanges") or []
    if not keep:
        return edit
    en, dur = _audio_energy(audio_path)
    if en is None:
        return edit
    k = dict(keep[-1])
    ls = last_speech_t(en, k["start"], min(dur, k["end"] + 0.05))
    if ls is None:
        # no speech in the last range: drop it and try the new last range
        if len(keep) == 1:
            return edit
        edit = dict(edit, keepRanges=keep[:-1])
        return trim_ending(edit, words, audio_path, log=log)
    new_end = min(k["end"], max(ls + 0.15, min(ls + END_PAD, ls + 0.30)))
    new_end = round(max(k["start"] + 0.05, new_end), 3)
    if new_end >= k["end"] - 0.01:
        return edit
    keep = list(keep[:-1]) + [{**k, "end": new_end}]
    edit = dict(edit, keepRanges=keep)
    st = edit.setdefault("stats", {})
    o = sum(x["end"] - x["start"] for x in keep)
    st.update({"outputS": round(o, 3), "removedS": round(st.get("sourceS", o) - o, 3), "keepCount": len(keep)})
    log(f"[end-trim] last keep ended {k['end'] - ls:.2f}s after speech; now {END_PAD:.2f}s after last word ({k['end']:.2f} -> {new_end:.2f})")
    return edit


def clamp_caption_words(words, audio_path, dur=None, log=print):
    """Stop the last caption at the real speech end + END_PAD, and slide a last word that was timed
    into the trailing silence back onto the audio so a tight end-trim does not hide it."""
    if not words:
        return words
    en, adur = _audio_energy(audio_path)
    d = adur if dur is None else min(dur, adur or dur)
    if not d:
        return words
    w = words[-1]
    t0 = max(0.0, min(d, w["start"]) - 8.0)
    ls = last_speech_t(en, t0, d) if en is not None else None
    end = min(d, (ls + END_PAD) if ls is not None else w["end"])
    if w["end"] > end + 0.01:
        log(f"[end-trim] last caption '{w['text']}' held to {w['end']:.2f}s; clipping to {end:.2f}s")
        w["end"] = round(end, 3)
    if ls is not None and w["start"] > ls - 0.05:
        prev = words[-2]["end"] if len(words) > 1 else 0.0
        new_start = round(max(prev, ls - 0.28), 3)
        if new_start < w["start"] - 0.02:
            log(f"[end-trim] last caption '{w['text']}' started after speech; moving {w['start']:.2f} -> {new_start:.2f}")
            w["start"] = new_start
        if w["end"] <= w["start"]:
            w["end"] = round(min(end, w["start"] + 0.20), 3)
    return words


STT_PY = "/workspace/skills/side-head-captions/scripts/stt.py"


def accurate_words(src, work, log=print):
    """Word list for CUTTING that is accurate in text AND timing: faster-whisper large-v3-turbo (fp32) text with Parakeet word edges
    (stt.py, STT_ENGINE=faster-whisper). whisper-base.en (the media-py default) smears word edges by 0.3-0.8 s, which clipped
    "You're" / "It's" and spliced restarts mid-word (2026-12-03). Raises if it fails: no quiet fallback to the bad words."""
    work = Path(work); work.mkdir(parents=True, exist_ok=True); cache = work / "words_accurate.json"
    if not cache.exists():
        home = Path.home()
        env = dict(os.environ, PATH=f"/workspace/pipeline/bin/linux-shims:{home}/.local/opt/node22/bin:{home}/.local/bin:" + os.environ.get("PATH", ""),
                   STT_ENGINE="faster-whisper", HYPERFRAMES_NO_UPDATE_CHECK="1", HYPERFRAMES_NO_AUTO_INSTALL="1", HYPERFRAMES_SKIP_SKILLS="1")
        log("[accurate-words] transcribing the source (faster-whisper large-v3-turbo + Parakeet timing)")
        r = subprocess.run(["python3", STT_PY, str(src), str(cache) + ".tmp"], capture_output=True, text=True, env=env)
        if r.returncode or not Path(str(cache) + ".tmp").exists():
            raise RuntimeError("accurate transcription failed: " + (r.stderr or r.stdout)[-600:])
        os.replace(str(cache) + ".tmp", cache)
    J = json.loads(cache.read_text())
    return [{"text": w["text"], "start": float(w["start"]), "end": float(w["end"]), "confidence": 0.9} for w in J["words"] if w.get("type", "word") == "word" and w["text"].strip()]


def no_cuts(prepped):
    d = prepped["probe"]["durationS"]
    return {"keepRanges": [{"start": 0.0, "end": d}], "cuts": [], "stats": {"sourceS": d, "outputS": d, "removedS": 0}}


SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}  # Content Studio aspect choices (2026-10-22)


def render(prepped, edit, out, work, vertical=True, captions="bold-pop", emphasis=None, loudness=-14.0, parallel=None, size=None):
    """vertical picks the pacing (reel motion vs calm long-form); size=(w, h) overrides the frame (default 1080x1920 / 1920x1080)."""
    proxy = prepped["proxy"]["path"] if isinstance(prepped["proxy"], dict) else prepped["proxy"]
    dur = sum(k["end"] - k["start"] for k in edit["keepRanges"])
    plan = {
        "version": 1, "format": "raw-talking-head",
        "source": {"media": {"path": proxy, "durationS": prepped["probe"]["durationS"]},
                   "transcript": {"language": "en", "words": prepped["transcript"]["words"]},
                   "timeMap": {"fps": 30, "keepRanges": edit["keepRanges"]}},
        "layout": {"segments": [{"mode": "full", "start": 0, "dur": round(dur, 3)}]},
        "captions": {"style": captions if captions else "none", "emphasisWords": emphasis or []},
        "audio": {"loudness": loudness, "truePeak": -1},
        "export": {"w": size[0], "h": size[1], "fps": 30} if size else {"w": 1080, "h": 1920, "fps": 30} if vertical else {"w": 1920, "h": 1080, "fps": 30},
    }
    if not vertical:  # long-form: no jump-cut zooms or punch-ins, keep it natural
        plan["motion"] = {"jumpCutZoom": 0, "punchIns": "off", "hookPush": False}
    (Path(work) / "plan.json").write_text(json.dumps(plan, indent=1))
    return media("render", {"plan": plan, "assets": {}, "output": str(out), "workDir": str(Path(work) / "render"), **({"parallel": parallel} if parallel else {})},
                 Path(work) / "render.log")


def cut_report(edit, words, title):
    """Human-readable list of every cut with its reason and the words removed."""
    def ts(s):
        return f"{int(s // 60):02d}:{s % 60:05.2f}"
    st = edit.get("stats", {})
    L = [f"# Edit decisions: {title}", "",
         f"Source {st.get('sourceS', 0):.1f}s -> output {st.get('outputS', 0):.1f}s "
         f"({st.get('removedS', 0):.1f}s removed in {len(edit.get('cuts', []))} cuts).", "",
         "| Source time | Length | Kind | Reason | Words removed |", "|---|---|---|---|---|"]
    for c in edit.get("cuts", []):
        w = " ".join(x["text"] for x in words if x["start"] >= c["start"] - 0.01 and x["end"] <= c["end"] + 0.01)
        L.append(f"| {ts(c['start'])}-{ts(c['end'])} | {c['end'] - c['start']:.2f}s | {c.get('kind', '')} | "
                 f"{(c.get('reason') or '').replace('|', '/')} | {w[:120].replace('|', '/')} |")
    flags = edit.get("flags") or []
    if flags:
        L += ["", "## Flags to check", *[f"- {json.dumps(f)[:200]}" for f in flags]]
    return "\n".join(L) + "\n"


FACE_MODEL = str(Path.home() / ".cache/attentionos/face/face_detection_yunet_2023mar.onnx")
ROT = {90: "transpose=1", 270: "transpose=2", 180: "transpose=1,transpose=1"}


def detect_rotation(src, samples=4):
    """Phones sometimes store a take sideways with no rotation flag. The face detector scores an upright
    face highest, so try all four rotations on a few frames and keep the clear winner (else 0)."""
    import cv2, numpy as np
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                               capture_output=True, text=True).stdout or 0)
    det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (320, 320), 0.5)
    rots = {0: None, 90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}
    tot = {r: 0.0 for r in rots}
    for i in range(samples):
        t = dur * (i + 0.5) / samples
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", "-vf", "scale=480:-2",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        img = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR) if b else None
        if img is None: continue
        for r, code in rots.items():
            im = img if code is None else cv2.rotate(img, code)
            det.setInputSize((im.shape[1], im.shape[0])); _, f = det.detect(im)
            tot[r] += 0.0 if f is None else float(max(x[-1] for x in f))
    best = max(tot, key=tot.get)
    return best if best and tot[best] > tot[0] + 0.06 * samples else 0


def oriented(src, work, rotate="auto"):
    """Return a path to an upright copy of src (or src itself when it is already upright)."""
    r = detect_rotation(src) if rotate == "auto" else int(rotate or 0) % 360
    if not r:
        return Path(src), 0
    out = Path(work).resolve() / "oriented.mp4"; out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", ROT[r], "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "17", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    return out, r


def is_vertical(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[1]) > int(o[0])


def render_plain(src, keep, out, work, vertical=False, lufs=-14.0, parallel=3, log=print, size=None):
    """Low-memory renderer for long-form (no captions/motion): encode each kept range with ffmpeg, concat, then
    two-pass loudnorm to `lufs` / -1.5 dBTP. media-py's render mixes the whole program's audio in numpy (~10 GB for a
    24-min output), which doesn't fit on the box."""
    import json as _j, re as _re, subprocess as sp
    from concurrent.futures import ThreadPoolExecutor
    seg = Path(work) / "segments"; seg.mkdir(parents=True, exist_ok=True)
    W, Hh = size or ((1080, 1920) if vertical else (1920, 1080))
    if size:  # a chosen frame (Content Studio aspect): centre-crop to fill it, no bars
        vf = f"scale={W}:{Hh}:force_original_aspect_ratio=increase,crop={W}:{Hh},fps=30,format=yuv420p"
    else:     # frame kept: letterbox only if the source ratio differs
        vf = f"scale={W}:{Hh}:force_original_aspect_ratio=decrease,pad={W}:{Hh}:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p"
    def one(i_k):
        i, k = i_k; f = seg / f"{i:05d}.mkv"
        if f.exists() and f.stat().st_size > 0: return f
        tmp = seg / f"{i:05d}.tmp.mkv"
        sp.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{k['start']:.3f}", "-i", str(src), "-t", f"{k['end'] - k['start']:.3f}",
                "-vf", vf, "-af", f"afade=t=in:d=0.012,afade=t=out:st={max(0.0, k['end'] - k['start'] - 0.012):.3f}:d=0.012",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "3",
                "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(tmp)], check=True)
        tmp.rename(f); return f
    files, done = [], 0
    with ThreadPoolExecutor(parallel) as ex:
        for f in ex.map(one, list(enumerate(keep))):
            files.append(f); done += 1
            if done % 20 == 0 or done == len(keep): log(f"[render] {done}/{len(keep)} parts")
    lst = Path(work) / "segments.txt"; lst.write_text("".join(f"file '{f}'\n" for f in files))
    log("[render] measuring loudness")
    m = sp.run(["ffmpeg", "-hide_banner", "-f", "concat", "-safe", "0", "-i", str(lst), "-vn",
                "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    meas = _j.loads(_re.findall(r"\{[^{}]*\}", m.stderr)[-1])
    af = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
          f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true,aresample=48000,alimiter=limit=0.84:level=false")
    log("[render] writing final")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "copy", "-af", af,
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    chk = sp.run(["ffmpeg", "-hide_banner", "-i", str(out), "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    fin = _j.loads(_re.findall(r"\{[^{}]*\}", chk.stderr)[-1])
    return {"loudness": {"integratedLufs": float(fin["input_i"]), "truePeakDbtp": float(fin["input_tp"])}}
