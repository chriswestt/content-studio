#!/usr/bin/env python3
"""One transcription door for every script in this pack.

    from stt import transcribe, el_key
    J = transcribe("audio.flac", diarize=False, keyterms=None)     # -> {"words": [{"text", "start", "end", "type": "word", "speaker_id"}], "_engine": ...}

    python3 stt.py <audio or video file> [out.json] [--diarize]    # command-line use

The result always has the ElevenLabs Scribe shape, whichever engine ran, so nothing downstream changes.

Engine = the "transcriber" answer in ~/.claude/creator-profile/profile.json (or $STT_ENGINE):
  elevenlabs  (recommended) ElevenLabs Scribe through the API. Most accurate words AND word edges, speaker labels,
              about $0.22 per hour of audio. Needs ELEVENLABS_API_KEY in the environment or the shell profile.
  local       Runs on this computer through HyperFrames (`npx hyperframes transcribe`: Parakeet if installed, else
              whisper.cpp). Free and private. Word edges are a little looser, so the tight cut needs a closer look,
              and there are NO speaker labels (long calls with several people are harder to read).
The key is never printed and never asked for in chat: the creator adds the export line to their shell profile themselves.
"""
import json, os, re, subprocess, sys, tempfile

HOME = os.path.expanduser("~")
PROFILE = os.path.expanduser(os.environ.get("CREATOR_PROFILE_DIR", "~/.claude/creator-profile")) + "/profile.json"
RC = (".zshrc", ".zprofile", ".zshenv", ".bashrc", ".bash_profile", ".profile")


def profile():
    return json.load(open(PROFILE)) if os.path.exists(PROFILE) else {}


def engine():
    return (os.environ.get("STT_ENGINE") or profile().get("transcriber") or "elevenlabs").lower()


def el_key(required=True):
    """ElevenLabs key from the environment, ~/.secrets/elevenlabs_api_key, or an `export ELEVENLABS_API_KEY=` line in the shell profile. Never printed."""
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        for rc in RC:
            p = f"{HOME}/{rc}"
            if os.path.exists(p):
                for line in open(p, errors="ignore"):
                    m = re.match(r"\s*(?:export\s+)?ELEVENLABS_API_KEY=(.*)", line)
                    if m:
                        k = m.group(1).strip().strip("\"'")
    if not k:
        secrets = os.path.join(HOME, ".secrets")
        for name in ("elevenlabs_api_key", "ELEVENLABS_API_KEY", "elevenlabs"):
            sp = os.path.join(secrets, name)
            if os.path.isfile(sp):
                try:
                    k = open(sp, errors="ignore").read().strip().strip("\"'")
                except OSError:
                    k = ""
                if k:
                    break
    if not k and required:
        sys.exit("ELEVENLABS_API_KEY not found (environment or shell profile). Ask the creator to add\n"
                 "  export ELEVENLABS_API_KEY=\"...\"\nto ~/.zshrc themselves (never ask for the key in chat), "
                 "or switch to local transcription: python3 setup/apply_profile.py --set transcriber=local")
    return k


def _elevenlabs(audio, diarize, keyterms, language, events, speakers=None):
    import requests
    key = el_key()
    data = {"timestamps_granularity": "word",
            "tag_audio_events": "true" if events else "false", "diarize": "true" if diarize else "false"}
    if language:
        data["language_code"] = language                                # None = let ElevenLabs detect the language
    if speakers:
        data["num_speakers"] = str(int(speakers))
    r = None
    for model in ("scribe_v2", "scribe_v1"):
        d = dict(data, model_id=model)
        fields = list(d.items()) + ([("keyterms", k) for k in keyterms] if keyterms and model == "scribe_v2" else [])
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": key}, data=fields,
                          files={"file": open(audio, "rb")}, timeout=3600)
        if r.ok:
            J = r.json()
            J["_engine"] = "elevenlabs/" + model
            return J
        print(model, r.status_code, r.text[:300])
        if r.status_code in (401, 403):                                 # a bad or under-permissioned key fails the same way on every model
            sys.exit("ElevenLabs rejected the key. Ask the creator to check the key in their shell profile has Speech to Text access.")
    r.raise_for_status()


def _local(audio, language):
    """HyperFrames' local transcriber. Writes transcript.json ([{text, start, end}]) into a temp dir."""
    with tempfile.TemporaryDirectory() as d:
        cmd = ["npx", "-y", "hyperframes", "transcribe", os.path.abspath(audio), "--json", "-d", d]
        if language and language != "en":
            cmd += ["--language", language, "--model", "small"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        tp = f"{d}/transcript.json"
        if r.returncode != 0 or not os.path.exists(tp):
            raise RuntimeError("local transcription failed:\n" + (r.stderr or r.stdout)[-1200:] +
                     "\nCheck `npx hyperframes doctor`, or use ElevenLabs.")
        meta = {}
        try:
            meta = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            pass
        W = json.load(open(tp))
    words = [{"text": w["text"].strip(), "start": float(w["start"]), "end": float(w["end"]), "type": "word", "speaker_id": "speaker_0"}
             for w in W if w.get("text", "").strip()]
    for a, b in zip(words, words[1:]):                                   # whisper can give a word a zero or negative length
        if a["end"] <= a["start"]:
            a["end"] = min(a["start"] + 0.12, b["start"]) if b["start"] > a["start"] else a["start"] + 0.08
    return {"words": words, "text": " ".join(w["text"] for w in words),
            "_engine": "local/" + str(meta.get("engine", "whisper")) + "/" + str(meta.get("model", ""))}


def _norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def _retime(words, ref):
    """Words come from faster-whisper (accurate text, but DTW word edges drift 0.3-0.6 s around pauses); `ref` is Parakeet's word
    list (junky text, accurate edges). Match identical words (difflib), take the reference edges for them, and spread the
    words between matches evenly. Needs >= 50% of words matched, else the faster-whisper edges are kept."""
    import difflib
    a = [_norm(w["text"]) for w in words]; b = [_norm(w["text"]) for w in ref]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    t0 = [None] * len(words); t1 = [None] * len(words); n = 0
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            if a[blk.a + k]:
                t0[blk.a + k], t1[blk.a + k] = ref[blk.b + k]["start"], ref[blk.b + k]["end"]; n += 1
    if n < 0.5 * len(words):
        return words
    i = 0
    while i < len(words):                                   # fill the unmatched runs between anchors
        if t0[i] is not None: i += 1; continue
        j = i
        while j < len(words) and t0[j] is None: j += 1
        lo = t1[i - 1] if i > 0 else words[i]["start"]
        hi = t0[j] if j < len(words) else words[j - 1]["end"]
        if hi <= lo: lo, hi = words[i]["start"], words[j - 1]["end"]
        w8 = [max(1, len(a[k])) for k in range(i, j)]; tot = sum(w8); acc = lo
        for k, wt in zip(range(i, j), w8):
            t0[k] = acc; acc += (hi - lo) * wt / tot; t1[k] = acc
        i = j
    out = []
    for w, s0, e0 in zip(words, t0, t1):
        out.append(dict(w, start=float(s0), end=float(max(e0, s0 + 0.08))))
    for x, y in zip(out, out[1:]):                          # keep order, no overlaps
        if y["start"] < x["start"]: y["start"] = x["start"]
        if x["end"] > y["start"] and y["start"] > x["start"]: x["end"] = y["start"]
    return out


def _fasterwhisper(audio):
    """faster-whisper large-v3-turbo, CPU float32 (bin/fw_transcribe.py) for the TEXT; Parakeet only for word EDGES. Parakeet int8 /
    whisper int8 output random foreign junk words on this box (2026-12-03), but Parakeet's timings are the best we have."""
    with tempfile.TemporaryDirectory() as d:
        out = f"{d}/w.json"
        r = subprocess.run(["/usr/bin/python3", "/workspace/pipeline/bin/fw_transcribe.py", os.path.abspath(audio), out], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out):
            raise RuntimeError("faster-whisper transcription failed:\n" + (r.stderr or r.stdout)[-1200:])
        J = json.load(open(out))
    try:
        ref = _local(audio, "en")["words"]
        J["words"] = _retime(J["words"], ref)
        J["_engine"] += "+parakeet-timing"
    except Exception as err:
        print("Parakeet timing pass skipped, keeping faster-whisper word edges:", str(err)[:200], flush=True)
    return J


def transcribe(audio, diarize=False, keyterms=None, language="en", events=True, speakers=None):
    """language=None lets ElevenLabs detect it. speakers = a known number of people (ElevenLabs only)."""
    e = engine()
    if e in ("faster-whisper", "fasterwhisper", "fw"):
        try:
            return _fasterwhisper(audio)
        except RuntimeError as err:                 # never fall back to the int8 Parakeet: fail loudly, or use ElevenLabs if a key exists
            print(str(err), flush=True)
            if el_key(required=False):
                print("faster-whisper failed; falling back to ElevenLabs.", flush=True)
                return _elevenlabs(audio, diarize, keyterms, language, events, speakers)
            raise SystemExit(str(err))
    if e.startswith("eleven"):
        return _elevenlabs(audio, diarize, keyterms, language, events, speakers)
    if diarize:
        print("NOTE local transcription has no speaker labels: every word is marked speaker_0. Work out who is speaking from what is said.")
    print("NOTE local transcription: word edges are looser than ElevenLabs. Check the tight cut for clipped words before rendering.")
    try:
        return _local(audio, language)
    except RuntimeError as err:
        print(str(err), flush=True)
        if el_key(required=False):
            print("Local transcription unavailable (Parakeet/whisper missing or failed); falling back to ElevenLabs.", flush=True)
            return _elevenlabs(audio, diarize, keyterms, language, events, speakers)
        raise SystemExit(str(err))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    src = args[0]
    tmp = None
    if not src.lower().endswith((".wav", ".flac", ".mp3", ".m4a")):
        tmp = tempfile.mktemp(suffix=".flac")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", tmp], check=True)
    J = transcribe(tmp or src, diarize="--diarize" in sys.argv)
    out = args[1] if len(args) > 1 else os.path.splitext(src)[0] + ".words.json"
    json.dump(J, open(out, "w"))
    print(J["_engine"], len(J["words"]), "words ->", out)
    if tmp:
        os.remove(tmp)
