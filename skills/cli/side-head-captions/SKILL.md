---
name: side-head-captions
description: Side head captions - Chris West's own caption style. One small white word at a time (Chris's brand font Neue Haas Grotesk Display Pro Bold, soft shadow) appearing instantly with the speech in one fixed spot, placed in the blank space BESIDE the speaker's head, always on the SAME side for the whole clip at about eye level, never over the face, head, hat or body and never in the Instagram UI zones. Use when Chris says "side head", "side head captions", "one word beside my head", "small word in the blank space", or picks the "Side head" card in Content Studio. Caption-only: the clean cut comes first (reel-edit / longform-edit); no B-roll, graphics, music or sound effects. Works for 9:16 (default), 1:1 and 16:9.
---

# Side head captions

Custom style for Chris West (AIOB), built 2026-10-22 from his reference frame (`/workspace/uploads/style-refs/side-head-ref.png`:
the single word "donkey", small, white, bold, in the empty wall beside a talking head at eye level).

## The look
- ONE word on screen at a time, appearing INSTANTLY as it is spoken and off when the next word starts (or 0.5 s after it
  ends if he pauses). SEAMLESS (Chris, 2026-10-22, v3): no pop, scale, bounce, fade or slide-in, and no per-word position
  jitter: each word replaces the last in exactly the same spot, centred on a fixed anchor (`\an5\pos`), so word width
  never makes it jump.
- Small: font size ~5.8% of the frame's short side (63 px on 1080 wide = ~4.2% cap height, like the reference). ONE size per
  clip: picked once from the 95th-percentile word width vs the narrowest gap (never below 60% of normal). Only a rare
  outlier word that would not fit centred on the anchor shrinks (never below 45%), staying on the same anchor; it never
  moves to the other side, and is only nudged inward as a last resort.
- White, clean sans: Chris's brand font **Neue Haas Grotesk Display Pro, 75 Bold**
  (`/workspace/knowledge/businesses/aiob/brand/fonts/NeueHaasDisplay-Bold.ttf`; Bold matches the stroke of the reference,
  `--weight Medium` is the lighter option). This is a Side head-only exception to "captions use the pack's fonts" (Chris,
  2026-10-22). Only the chosen TTF is given to libass (`<work>/fonts/`), so it cannot fall back to another weight; if the
  file is missing it falls back to Nimbus Sans Bold and says so. Soft blurred shadow for legibility only, no outline, no box.
- Lowercase like the reference (`--case as-is` keeps the transcript's casing; "I" and acronyms stay upper). His words
  verbatim, swearing included; punctuation dropped.

## Placement (how it decides where the word goes)
1. Face track: OpenCV YuNet (the same model as the Linux face shim in `/workspace/pipeline/bin/linux-shims/`) every 0.1 s.
   The speaker's face = the most confident, biggest box that stays near the last one (hands can score as faces).
2. Shots: a cut is a spike in frame difference well above the local motion level. Inside a shot a new spot is set only
   when the head moves more than 6% of the frame width or changes size by 20% (punch-ins). So the word stays put
   within a shot and is re-evaluated at cuts and big head moves; no jitter.
3. ONE SIDE PER CLIP (Chris, 2026-10-22): before placing anything, the side is locked for the whole clip. For every
   tracked frame it measures the free room left and right of the head box (inside the safe area); the side with the
   larger 25th-percentile room (then median) wins. The text never switches sides mid-clip, not at cuts, not for long words.
   Per spot: the head box is the union of the faces in that span, expanded for hair/hat (+70% of face height above,
   +20% of face width each side), plus a shoulder box from the chin down. The word goes in the locked side's gap at eye
   level, kept above the shoulders. The ANCHOR is held: a new spot keeps the previous anchor unless the word no longer fits
   that gap or the head really moved (> 12% of W or > 8% of H); then the first word at the new anchor glides there over
   0.4 s (`\move`), never a jump. No per-word re-centring.
4. Safe area (9:16): 6% margin left, top 12%, bottom 30% (IG caption/username), right 16% (like/comment column) below
   half height, 7% above it. 1:1 and 16:9: 5% / 8% / 15% margins.
5. Within the free gap it tries a few nearby spots (±7% height, three x positions) and picks the plainest, not-too-bright
   patch (edge density + brightness, since the text is white) closest to eye level.

## Workflow
`source /workspace/pipeline/bin/hf-env` first in every shell.

From Content Studio / the CLI (does everything, no LLM, ~1-2 min for a 1-minute take):
```
/workspace/pipeline/pack-edit/run.sh RAW.mp4 --style side-head-captions [--aspect 9:16|1:1|16:9] [--title "..."] [--out DIR]
```
That runs the clean cut (9:16: `reel-edit --captions none`, face-tracked vertical; 1:1 / 16:9: `longform-edit`, frame kept,
then cropped around the face), then the script below, then -14 LUFS and the yuv420p check, and writes `report.md`.

By hand on an already-cut video:
```
S=~/.claude/skills/side-head-captions/scripts/side_head.py
python3 $S CUT.mp4 "OUT/Title - 9x16 Reel (Side head).mp4" [--aspect keep|9:16|1:1|16:9] [--words words.json] \
        [--case lower|as-is] [--size 0.058] [--lead 0.03] [--work DIR] [--debug DIR/check]
```
- Transcript: `scripts/stt.py` (the pack's transcription door; local Parakeet through HyperFrames on this box). Cached as
  `words.json` in the work folder; pass `--words` to re-render without re-transcribing (e.g. after fixing a misheard word).
- Working files (words.json, side_head.ass, placements.json) go in `--work` (default `/workspace/edit-work/side-head/<name>`),
  never in the delivery folder (Content Studio uploads that folder as-is).
- `--debug DIR` writes check frames (red = face, orange = head box, green = word) for the first word of every spot and for
  any word that overlaps the head box or touches the frame edge, and prints how many were flagged. Look at them before
  delivering; it is a check for eyes, not a gate.

## Checks before delivery
- Open the check frames: the word sits in blank space, beside the head, at about eye level, whole and inside the frame.
- Play the first 5 s and one cut: words land with the speech and swap in place; step frame by frame across a few swaps, the word centre must not move (v3 test: 90 swaps, max 2 px).
- Fix misheard words in `words.json` and re-render with `--words`.
- Output: H.264 yuv420p (tv range), -14 LUFS, audio from the clean cut. Nothing is posted; Chris reviews in Content Studio.

## Limits
- One speaker. With two faces it follows the most confident one near the last position.
- 16:9 from a vertical take is a tight crop (forehead can be cut); landscape takes give a proper 16:9.
- Hands are not tracked: a big gesture at eye level can pass under a word for a moment.
