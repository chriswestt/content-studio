# Free course (3h38m) intro: replicating Albert Olgaard's intro (mKyaNr3jK-E)

2026-12-07, Content Editor (Grok Bot). Chris asked for the same public-figure clips, the same music and SFX, and different captions. Internal only.

- Working files: `/workspace/edit-work/intro-replication/`. That holds the breakdown md, the contact sheet, `clips/`, and the 720p preview `mKyaNr3jK-E-replica-preview-720p.mp4`, whose `build/build.py` resumes if interrupted. The reference and its sources are in `/workspace/reference-videos/mKyaNr3jK-E/` (`sources/`).
- Clip sources, all traced by audio cross-correlation:
  - Cleo Abram × Sam Altman, https://www.youtube.com/watch?v=hmtuvNfytjM, around 23:21–24:00
  - Alex Hormozi, "How to Win With AI in 2026", https://www.youtube.com/watch?v=9q5ojtkqsBs, 0:00–0:02.6 and 0:28.5–0:36.6. The star, tweet and bar graphics are already part of his edit.
  - Russell Brunson, https://www.youtube.com/watch?v=h3t4Tlwfteo, 0:00–0:04.4. The NYT graphics are part of his edit.
- Not traced: the "headphones guy" line at ref 0:28.9–0:30.3. It's credited to Brunson on screen but isn't in that video. There's no Iman Gadzhi clip anywhere in the intro.
- The music isn't identified (there's no credit and no fingerprint tool). The bed and SFX were added by Albert's editor, since the Cleo source has no music. The preview uses the reference's Demucs no_vocals stem. Before publishing, either Chris OKs that or we license a cinematic trailer bed plus impacts.
- For this intro only, Chris explicitly wants the SFX (impacts, flashes, scroll ticks, a riser). That overrides his usual no-SFX rule.
- Technique worth reusing: Demucs (`/workspace/tools/demucs-venv`, `--two-stems vocals`) to split a reference into voice and music+SFX, plus numpy FFT cross-correlation to find exact source in/outs.

## v2 (2026-12-07 evening): full replica, no host section
- The cold open (ref 0:00–0:41.26) hard-cuts into Chris's own edited free-course intro (`edits/new-clip-1116/preview/free_course_intro_overlays_preview_v8.mp4`, the latest render). Deliverables are `/workspace/edit-work/intro-replication/free-course-intro-replica-v2-1080p.mp4` and `-720p.mp4`. Renderer and notes are in `intro-replication/v2/` and the breakdown md.
- Caption look that copies this reference style: Instrument Serif Italic in white with a soft white glow, plus key words in Poppins Bold with a blue chrome gradient and glow. Words build in one by one, with a blur-in on the chrome words.
- Technique: measure caption boxes by diffing reference frames against the matched source frames, and fit crops and zooms by template search. Then review with side-by-side sheets (`v2/sbs.py`).
- The stock sites (Pexels, Pixabay, Mixkit) refuse fetches from the box, so filmed-looking B-roll was generated instead (GenerateVideo/GenerateImage).
- Chris supplies screen-recording inserts himself when asked. For this one, the Claude headline slot is 2.54 s at ref 0:05.26–0:07.80.

## v3 fix 3 (2026-12-07 ~8:45 PM PT)
- Avatar icon ("One Person", 20.26-23.68): `avatar_icon()` in v3/render.py now draws a round head + small gap + shoulders made of an upper half-ellipse dome and a lower half-ellipse base (joined at vertical tangents, no corners). White 88% + soft shadow. Shoulder width AV_SIZE=500, silhouette centre (AV_CX, AV_CY) = (612, 296) in ref coords. "One Person" crosses the neck/upper-shoulder area. A soft dark drop shadow from the glyph shapes of One/Person/company (`Word.drop_shadow`) is drawn onto the icon.
- "WE ALL KNEW THAT WOULD HAPPEN" (29.04-30.28): moved up into the empty top-left of the NYT article (line boxes y 42-238). Feathered rounded backdrop: background blurred 9px and darkened 45%, fades in over 0.15 s. The headline stays clear below.
- CEO label (0-0.76): side-by-side row had no room to grow (E of WERE on the left, Altman's hair on the right). The OpenAI logo is now stacked above "CEO of OpenAI" (logo height 46 vs 34; text fit width 178 vs 170). Text centre (907, 262), logo centre (893, 202).
- Previous v3 files backed up in /workspace/edit-work/intro-replication/v3-prev/. Audio of the new render is identical (md5).
- Note: render.py runs the full render when imported (argparse at module level). Don't import it; exec extracted functions instead.

## v4 (2026-12-07 ~10:45 PM PT) — Chris's v3 notes
Working dir /workspace/edit-work/intro-replication/v4/ (render.py, assemble.py). v3 files untouched.
- One Person icon: fully opaque solid white with two small dark eye cut-outs (`avatar_icon(size,shade)`). "One" and "company" share font size (company's fit) and baseline (ONE_BASE=312 ref px). A tight dark halo plus drop shadow keeps the white serif readable where it crosses the white icon.
- Altman "more than a billion dollars": rolling $ counter (white serif) from ref 23.70, lands as chrome "$1B" exactly on "billion" (ref 24.24, whisper word timing). 'a/Billion/dollars' words and the old "$1 BILLION" caption removed.
- Teams of Hundreds (ref 35.44-37.14): `claude_scene` now draws rows of the same eye-hole icons in perspective (front rows big, about 11 rows), popping in front-to-back over ~0.8 s. Slow push-in, dark soft backdrop behind the caption.
- Headphones-VO / NYT section (ref 29.04-33.02) cut. Replaced with a real Mark Cuban clip: SXSW LIVE "50% of Small Businesses Fail, Don't Be One of Them: Mark Cuban | SXSW LIVE" https://www.youtube.com/watch?v=vkJfCMycJRk, 28:01.12-28:06.78. Words: "starting today, I would spend every waking minute learning about AI" (the full sentence starts 27:57: "I mean if I was 16, 18, 20, 21 starting today..."). Wide shot until the show's own camera cut at 28:02.50 (cropped 1.9x on Cuban), then the close-up. Glitch in, green/pink/teal glitch out into the white flash + impact. Credit: SXSW. Local file sources/cuban/cuban_sxsw_1665.webm (section from 27:45).
- Timing: output = ref until 29.04, Cuban 29.04-34.70, then ref shifted by SHIFT=+1.68 s (`render_out`). Cold open is now 42.93 s (1288 frames); total 130.03 s.
- Audio: Cuban's real audio, level-matched to Altman (+2 dB trim). Under Cuban the bed is spliced from SFX-free pad stretches of the reference bed (ref 29.40-30.05, 25.80-27.35, 22.00-23.60, 16.00-17.10, 120 ms equal-power crossfades). From output 33.83 it's the ref bed shifted, so the riser dip and the 33.02 impact land on the new flash, and the 41.26 impact lands on the cut into Chris's intro.
- Other real Cuban options found: dTU18NxGLeM is a repost of the same SXSW answer. B9QllGC6QYo ("What Everyone Is Getting Wrong About AI") ~27-28 min: "I would start by learning one of the frontier models, probably Claude".

## v5 (2026-12-08) — Chris's v4 notes
Working dir /workspace/edit-work/intro-replication/v5/ (render.py, assemble.py, matte.py, bill100.png). v4 files untouched.
- Caption style change (Chris): key words are now FLAT brand type, not blurry chrome. Neue Haas Display Black (brand/fonts), uppercase, flat blue (38,128,255), one subtle hard drop shadow (offset ~3.5%/4.5% of size, 55% black), no glow, bevel or gradient. Style 'chrome' in render_text now means this; new style 'brand' = same but white Neue Haas Bold. Chris's style reference: /workspace/edit-work/intro-replication/chris-assets/caption-style-ref.png (flat heavy sans caps + flat logos).
- Opening: "IF I WERE" removed. One centred row: white OpenAI logo + "CEO of OpenAI" (brand white), then the hand-drawn arrow draws from under the row to Altman's face.
- Kid-in-cinema beat: marquee banner and chart lines removed; 40 procedural falling/flipping $100 bills (generated bill image, depth blur, a few flying across).
- Altman "possible now": no left blur, no "NOW" quotes; white serif "now." pops on the word, then a red underline draws left to right under it.
- One-person company: avatar icon and One/Person/company words removed. Huge "1-PERSON COMPANY" (Neue Haas Black, white, ~1095 ref px wide, baseline y 262) builds word by word on Altman's "one / person / company" (21.84 / 22.04 / 22.24) and sits BEHIND Cleo and Sam via a RobustVideoMatting matte (v5/matte.py → onep_matte.npy, same frames as render's Vid). Background (not the people) dims 30% so the white reads; composited at output resolution before the zoom.
- Timing extensions: Sam now finishes "dollars" (+0.12 s, Sam seg to ref 24.74, $1B still lands on "billion" at 24.24); Brunson finishes "...a billion-dollar company with AI" (+0.16 s, src to 4.54). Cuban now starts at output 29.32; SHIFT=+1.96 s after it. Cold open 43.23 s (1297 frames).
- Teams-of-hundreds audio bug (v4): audio piece was cut mid-"hundreds" and then jumped to a silence plus a different offset (1.3 s off the picture after the cut back). Fix: one continuous Altman take through "hundreds" (offset 1396.14, same as picture), crowd shot ends at ref 36.84, back on camera with picture and audio both at offset 1399.58 ("learn how to use these tools and come up with a great idea"), single gain for both pieces. Fade to black moved to ref 39.30-39.68 (after "idea").
- Bed: slips 0.12 s at output 23.0 and 0.16 s at 27.0 (both plain pad stretches), so the Brunson cut hit and the Cuban glitch hit stay on their cuts; rest as v4.

## v6 (2026-12-08 ~1:00 AM PT) — Chris's last change to v5
Working dir /workspace/edit-work/intro-replication/v6/. v5 files untouched.
- Kid-in-cinema beat (3.12-4.42): the full-frame money rain is removed. Money now rains/flies INSIDE the movie screen the kid is looking at, clipped to the screen rectangle, and passes behind the kid (RVM matte of the kid, v6/kid_matte.npy).
- Screen tracking: the generated kid clip's camera drifts up over the beat (~40 px). The screen rectangle was tracked per frame by template-matching the four screen corners in source space (kid_screen_rects.npy, smoothed), and the effect is composited in source space before the renderer's zoom, so it follows both the source drift and the zoom.
- Screen glow: the bright screen is recoloured to a luminous version of brand green #014421 (same hue, ~149°, saturation ~0.9, much higher brightness; brighter hot-spot in the centre, the screen's own vignette kept). Soft green spill is added outside the screen onto the walls/room and the kid (blurred screen emission, additive).
- Nothing else changed: audio is bit-identical to v5 (md5 of the audio stream matches); video outside 3.12-4.42 differs only by re-encode noise.
- Durations: cold open 43.233 s (1297 frames at 30 fps, video-only file v6/coldopen_1920.mp4); Chris's intro v8 87.100 s (2613 frames, /workspace/edits/new-clip-1116/preview/free_course_intro_overlays_preview_v8.mp4); combined v6 130.333 s, v8 starts at frame 1297 = 43.2333 s.
