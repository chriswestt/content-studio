---
name: ads-reel
description: Ads - turn one raw talking-head take into a fast, direct-response 9:16 ad reel built in HyperFrames. A giant glass word with a glowing blue outline on frame one as the pattern interrupt, then speech straight away; a ruthless cut (every pause, breath, filler and failed take gone); a visual change every ~2.5-3 s (hard 10-15% punch-in/out zooms on the same footage); bold clean captions of 3-6 words in the centre third with key words in red, some phrases in ALL CAPS, hard-cut in sync with a 90->100% pop; flat 2D icons that pop in with a bounce and a pop sound for abstract ideas (sales, money, systems, relationships, an application form); B-roll for about half the runtime (proof photos with a Ken Burns zoom in glowing neon-blue rounded frames, a dark "path to success" flowchart that pans diagonally, cool-graded stock-style shots with a vignette); film-burn / light-leak transitions into B-roll and an RGB-split glitch back to the face; quiet sound design (whooshes, pops, glitches, optional lo-fi bed); ad structure hook -> mechanism -> proof -> objection handling on screen -> direct CTA, ending on a hard cut on the last word. -14 LUFS, yuv420p. Use whenever the creator says "ads", "ad reel", "make this an ad", "direct response edit", "edit this like the ad", "Ads style", or picks Ads in Content Studio. Also for one part alone (just the ruthless cut, just the captions, the sound pass, a re-render).
---

# Ads

Reference: an Instagram ad reel Chris sent (`references/ref-frames.jpg` and `references/style-spec.md`
show what was taken from it). Built on the pack: HyperFrames for every frame, the pack's transcriber
(`business-short-form-reels/scripts/stt.py`), the pack's caption font (Helvetica bold, which shows as Nimbus Sans on
this Linux box), and the `glass-explainer-reel` / `business-short-form-reels` habits for safe zones and checking frames.

## Step 0: setup gate (every session, before anything else)

Run `python3 ~/.claude/skills/ads-reel/setup/status.py`.
- `"configured": false` -> read `setup/SETUP.md` and ask its questions one at a time (build-first mode: use the
  defaults it lists and report them instead of asking).
- `"configured": true` -> read `~/.claude/creator-profile/profile.json` and
  `~/.claude/creator-profile/notes/ads-reel.md`. Rules under `## Style overrides` there win over this file.

## Your setup

| | |
|---|---|
| Creator | Chris West · AIOB · @chriswesst |
| Caption font | the pack's main sans: Helvetica bold (Nimbus Sans Bold on Linux). Never swap fonts. |
| Key-word colour | red #FF2E2E · neon frames / hook glow #5CC8FF on #2FA8FF |
| Proof photos | `~/.claude/creator-profile/proof/` (client photos, screenshots, results). EMPTY at setup: ask for them; never invent results |
| Sound folder | `~/.claude/creator-profile/sfx/ads-reel/` (whoosh, pop, glitch, burn, impact). Empty = synthesised stand-ins in `assets/sfx/` |
| Music | `~/.claude/creator-profile/music/ads-reel/` (lo-fi bed). Empty = no music |
| Finished videos | /workspace/pipeline/out/pack/<slug> (Content Studio delivers from there) |
| Working style | build-first |

## The style (summary; `references/style-spec.md` is the full list)

- **9:16, 1080x1920, 30 fps.** Chest-up, centred talking head, natural polished grade (no heavy LUT on the face).
- **Hook (frame one):** one giant word in 3D glass with a glowing blue outline (`hook.word`), on screen from frame 1
  for ~0.85 s with an impact hit, over the creator. Speech starts immediately: never a silent intro. Captions start
  as the word leaves.
- **Pacing:** something changes every ~2.5-3 s: a hard punch zoom (100 / 112 / 105 / 114 %) on a word start, a
  B-roll in, an icon, an on-screen line. Hard punches also hide every jump cut on the face.
- **Ruthless cut:** keep the LAST complete take of every line, then cut every pause, breath and filler inside it
  (`scripts/ads_cut.py`, pad 0.04 s). Read the re-transcribed cut back as a script before building.
- **Captions:** 3-6 words, white, bold, subtle shadow, centred in the middle third (y 1060), hard cut in sync, the
  whole caption pops 90->100 %; key words in red with their own pop on the word; set phrases in ALL CAPS (`caps`).
  When a framed photo or stat card is up, the caption drops below it (y 1340).
- **Icons:** flat 2D (`engine/ads_engine.py` ICONS: money, sales, systems, relationships, form, calendar, chart,
  phone, rocket, check, clock, people, idea, warning) pop in with an elastic bounce and a pop sound, below the caption.
  One per abstract idea, never two at once.
- **B-roll ~50% of the runtime** (the engine prints the share; aim for 40-55 %):
  - `photo` / `photos` (1-3): real proof photos with a Ken Burns zoom inside glowing neon-blue rounded frames.
  - `stat`: a number the creator SAYS, counted up in a neon frame over a dimmed photo.
  - `flow`: a dark navy "path to success" flowchart (title, numbered phases on a dashed road) that pans diagonally.
  - `stock`: a stylised stock-style shot (image or clip) with a cool grade, blue tint and vignette.
  Where the creator has no asset: generated images and graphics (say which). **No copyrighted footage, ever.**
  **Never invent proof**: no fake client photos, screenshots or results. A stat shows only a number the creator says.
- **Transitions:** film burn / light leak INTO every B-roll; RGB split + glitch bars BACK to the talking head.
- **Sound:** whooshes on fast cuts and B-roll entries, pops on icons and text, glitch on the way back, impact on the
  hook word; optional quiet lo-fi bed ~22 dB under the voice. Peaks: whoosh ~-29 dBFS, pop ~-31, glitch ~-31.
- **Ad structure:** hook -> mechanism (flowchart / systems icons) -> proof (photos / stat) -> objection handling as
  on-screen text (`texts`, red-edged box at the top of the centre band) -> direct CTA (`texts` with `"cta": true`,
  blue neon box) -> hard cut on the last word (no outro, no end card).
- **Delivery:** -14 LUFS integrated, -1.5 dBTP, yuv420p limited range, plus a phone copy.

## Workflow

`SK=~/.claude/skills/ads-reel` · `S=$SK/scripts` · `PS=~/.claude/skills/side-head-captions/scripts` (pack pieces) ·
work `W=/workspace/edit-work/<slug>` · project `/workspace/edit-projects/<slug>-ads` · `OUT=/workspace/pipeline/out/pack/<slug>`.
`source /workspace/pipeline/bin/hf-env` in every shell first.

1. **Orient + transcribe the raw take.** Phone files stored sideways: `/workspace/pipeline/reel-edit/run.sh RAW
   --captions none --out $W/re` once and use `$W/re/work/oriented.mp4` (upright). Then
   `STT_ENGINE=local python3 $PS/stt.py $W/oriented.mp4 $W/raw_words.json` and print the words with their index.
2. **Choose takes.** Write `$W/keep.json` = `{"keep": [[first, last], ...], "drop_words": [fillers]}` (word indices,
   LAST complete take of every line, in order). `python3 $S/ads_cut.py $W/oriented.mp4 $W/raw_words.json $W/keep.json $W`.
3. **Re-transcribe the cut** (`stt.py $W/cut.mp4 $W/cut_words.json`), convert to `[{s,e,w}]` words.json, and read
   it back as a script: every line once, nothing clipped. Fix keep.json and re-cut if not.
4. **Scaffold:** `$S/new_project.sh <slug> $W/cut.mp4 $W/words.json`.
5. **Plan** (`plan.json`, times on the cut): hook word, keywords (red), caps phrases, B-roll windows (aim ~50 %, each
   2-3 s, start them on a word start), icons, objection texts, CTA. Show the plan as a small table in the report.
   Put generated images in `assets/broll/` (name them `gen-*.jpg` so the report can list them).
6. **Build + check:** `python3 ads_engine.py . && npx hyperframes lint && npx hyperframes snapshot --at <hook, every
   B-roll, every icon, CTA> -o snaps --no-end`; open the contact sheet. Captions must not sit on a card; the hook word
   must fit the frame.
7. **Render:** `npx hyperframes render -o renders/raw-render.mp4 --fps 30 --quality looks --skill general-video`.
8. **Sound + deliver:** `python3 $S/mix.py renders/raw-render.mp4 sfx.json "$OUT/<Title> - 9x16 Ad.mp4" --phone "$OUT/<Title> - 9x16 Ad (phone).mp4"`
   (adds SFX from the sound folder or the synthesised stand-ins, optional music, -14 LUFS, yuv420p, hard end).
   Check `ffprobe` says yuv420p and the length ends on the last word.
9. **Report:** the plan table, every generated image or stand-in, every placeholder line (CTA wording, objection
   lines not said by the creator), sound source (synthesised or the creator's), music (none unless given).

## Gotchas
- Anything on the root timeline that should sit above the camera needs `position:absolute` and a z-index above 1
  (the camera video is z-index 1); an unstyled clip wrapper paints under the video.
- Local transcription word edges are loose (whisper base stretches words across pauses): `ads_cut.py` uses
  silencedetect inside each kept range, so pick takes by index and let it find the real gaps.
- `hyperframes lint` warns `nested_structure_needs_subcomposition` for clip wrappers: harmless here (same as the pack).
- The RGB split is an SVG filter on the camera only; B-roll leaves with a glitch-bar overlay on top of it.

## Related
`business-short-form-reels` (engine habits, transcriber, safe zones) · `glass-explainer-reel` (glass and neon
look) · `fitted-stacked-captions` (an alternative caption layer) · `hyperframes*` (framework rules).
