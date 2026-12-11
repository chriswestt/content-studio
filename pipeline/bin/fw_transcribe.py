#!/usr/bin/env python3
"""fw_transcribe: accurate local word-timed transcription for Side head captions (2026-12-03).
faster-whisper large-v3-turbo on CPU in float32. NEVER int8: on this box int8 (Parakeet int8 and whisper int8 alike) turns
speech into random foreign-language junk ("every single month" -> "vari naflege sluhkum"); float32 is clean.
usage: fw_transcribe.py AUDIO_OR_VIDEO OUT.json [--prompt "extra vocab"]   -> ElevenLabs-Scribe-shaped JSON {"words": [...], "_engine": ...}
~0.3x realtime on 8 cores (a 4 min reel ~80 s). Model: $FW_MODEL (default deepdml/faster-whisper-large-v3-turbo-ct2, cached in ~/.cache/huggingface)."""
import json, os, subprocess, sys
import numpy as np

VOCAB = "Chris West, AIOB, AI agency, Claude, Claude Code, ChatGPT, Grok, n8n, DM, Instagram, YouTube, cold email, sales calls."

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    src, out = a[0], a[1]
    prompt = VOCAB
    if "--prompt" in sys.argv: prompt = VOCAB + " " + sys.argv[sys.argv.index("--prompt") + 1]
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    from faster_whisper import WhisperModel
    model = os.environ.get("FW_MODEL", "deepdml/faster-whisper-large-v3-turbo-ct2")
    M = WhisperModel(model, device="cpu", compute_type="float32", cpu_threads=os.cpu_count() or 4)
    seg, _ = M.transcribe(audio, language="en", word_timestamps=True, beam_size=5, temperature=0.0,
                          condition_on_previous_text=False, initial_prompt=prompt)
    words = [{"text": w.word.strip(), "start": float(w.start), "end": float(w.end), "type": "word", "speaker_id": "speaker_0"}
             for s in seg for w in s.words if w.word.strip()]
    for x, y in zip(words, words[1:]):  # whisper can give a word a zero length
        if x["end"] <= x["start"]: x["end"] = min(x["start"] + 0.12, y["start"]) if y["start"] > x["start"] else x["start"] + 0.08
    json.dump({"words": words, "text": " ".join(w["text"] for w in words), "_engine": "local/faster-whisper/" + model.split("/")[-1] + "-fp32"}, open(out, "w"))
    print(f"fw_transcribe: {len(words)} words from {len(audio)/16000:.0f}s of audio -> {out}")

if __name__ == "__main__":
    main()
