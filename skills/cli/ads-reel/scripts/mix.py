#!/usr/bin/env python3
"""ads-reel sound + delivery: voice (from the render) + SFX events (sfx.json) + optional lo-fi bed -> -14 LUFS / -1.5 dBTP,
yuv420p, hard end on the last word, plus a phone copy.

    python3 mix.py RENDER.mp4 sfx.json OUT_MASTER.mp4 [--music FILE] [--phone PHONE.mp4] [--sfx-dir DIR] [--no-sfx]

SFX files: whoosh.wav pop.wav glitch.wav burn.wav impact.wav, taken from (first that exists)
  --sfx-dir, ~/.claude/creator-profile/sfx/ads-reel/ (the creator's own sound folder), the skill's assets/sfx/
  (synthesised stand-ins from scripts/sfx_synth.sh). Each event's 'db' is its PEAK level in dBFS (whooshes ~-29, pops ~-31).
Music: --music FILE, else the first audio file in ~/.claude/creator-profile/music/ads-reel/; none = no music (default).
The bed sits ~22 dB under the voice with a 0.4 s fade in and stops dead on the last word (hard cut, no outro)."""
import argparse, glob, json, os, re, subprocess, sys

SK = os.path.expanduser("~/.claude/skills/ads-reel")  # fixed: mix.py is copied into each project
HOME = os.path.expanduser("~")

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, check=True)

def peak(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"max_volume: (-?[\d.]+)", r).group(1))

def lufs(f, af=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", (af + "," if af else "") + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("render"); ap.add_argument("sfx"); ap.add_argument("out")
    ap.add_argument("--music"); ap.add_argument("--phone"); ap.add_argument("--sfx-dir"); ap.add_argument("--no-sfx", action="store_true"); a = ap.parse_args()
    S = json.load(open(a.sfx)); END = float(S["end"]); ev = [] if a.no_sfx else S["events"]
    dirs = [d for d in (a.sfx_dir, f"{HOME}/.claude/creator-profile/sfx/ads-reel", f"{SK}/assets/sfx") if d and os.path.isdir(d) and os.listdir(d)]
    def find(n):
        for d in dirs:
            for ext in (".wav", ".mp3", ".aif", ".m4a"):
                if os.path.exists(f"{d}/{n}{ext}"): return f"{d}/{n}{ext}"
    if ev and not os.path.exists(f"{SK}/assets/sfx/pop.wav"): run([f"{SK}/scripts/sfx_synth.sh"])
    music = a.music or next(iter(sorted(glob.glob(f"{HOME}/.claude/creator-profile/music/ads-reel/*.[mwaMWA][pPaA4][3vV4]*"))), None)
    inputs = ["-i", a.render]; parts = []; k = 1; used = {}
    for e in ev:
        f = find(e["name"])
        if not f: continue
        if f not in used: used[f] = peak(f)
        g = e["db"] - used[f]; ms = int(e["t"] * 1000)
        inputs += ["-i", f]; parts.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g:.2f}dB,adelay={ms}|{ms}[s{k}]"); k += 1
    if music:
        inputs += ["-stream_loop", "-1", "-i", music]
        parts.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{END:.3f},volume=-24dB,afade=t=in:d=0.4[mus]"); k += 1
    mixin = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];" + ";".join(parts) + (";" if parts else "")
    labels = "[v]" + "".join(f"[s{i}]" for i in range(1, k - (1 if music else 0))) + ("[mus]" if music else "")
    n = labels.count("[")
    mix = mixin + (f"{labels}amix=inputs={n}:duration=first:normalize=0,atrim=0:{END:.3f}[mx]" if n > 1 else f"[v]atrim=0:{END:.3f}[mx]")
    tmp = a.out + ".mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", mix, "-map", "[mx]", "-ar", "48000", tmp], check=True)
    m = lufs(tmp)
    ln = ("loudnorm=I=-14:TP=-1.8:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**m)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.render, "-i", tmp, "-map", "0:v", "-map", "1:a", "-t", f"{END:.3f}",
                    "-vf", "scale=in_range=auto:out_range=tv,format=yuv420p", "-color_range", "tv", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-af", ln + ",aresample=48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out], check=True)
    os.remove(tmp)
    got = lufs(a.out)
    print(f"master: {a.out}  {float(got['input_i']):.1f} LUFS, TP {float(got['input_tp']):.1f} dBTP, {len(ev)} sfx from {dirs[0] if dirs else '-'}, music: {music or 'none'}")
    if a.phone:
        br = int(min(6000, 23 * 8000 / END - 160))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.out, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{br}k", "-maxrate", f"{br * 5 // 4}k", "-bufsize", "8000k",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.phone], check=True)
        print(f"phone:  {a.phone}")

if __name__ == "__main__":
    main()
