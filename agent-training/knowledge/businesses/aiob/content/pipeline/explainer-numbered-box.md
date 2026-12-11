# Format: explainer with numbered box (Chris, 2026-10-27)

For list videos where Chris counts points off to camera ("number one... number six"). First used on the six-step offer philosophy take (`/workspace/edits/six-points/`). Status: preview sent; waiting on Chris's notes.

## What Chris asked for (his words)
"Captions below my chin, and then at the top just do like number one and then what it is and then maybe some visuals to represent what I'm saying, but don't ever move me or the camera out of the photo... just pop a little rectangle above my head."

## Rules
- Chris stays full frame and static the whole time: no reframing, punch-ins, zooms, panels or splits. Keep the source aspect (his phone takes are 1080x1920, 9:16). This is the difference from `explainer-panel-reel`, which puts him in a panel at the bottom. Don't use that skill's layout for this format.
- **Number box** above his head: a brand-green (#014421) rounded rectangle with a white number tile and a short point name ("3  Charge 10x"). It stays up until the next point replaces it (0.2 s crossfade). The intro before point 1 shows the video's premise ("My 6-step offer philosophy").
- **Visuals**: a row of small white icon circles with green line icons (Lucide) and one-word labels, just under the box. Each one fades in on the word that names it and clears when the point changes. Show only what he actually says; no invented proof.
- **Captions**: under the chin at a fixed height (no tracking, no bounce). 1 to 3 words, a hard swap on the word, in the explainer pack fonts (Nimbus Sans Bold, -0.05em tracking, white with a soft shadow). Emphasis words use Playfair Display Italic in a light green tint (#9BE3A8). That tint is provisional until Chris approves it.
- **Placement** comes from face tracking (YuNet every 5th frame). Put captions below the 95th-percentile chin, and keep the box and icons above the lowest hood or hair top. Check a still at the frame where he leans in most.
- **Cuts**: raw takes are usually tight already. Cut only clear flubs or retakes; jump cuts show on a static frame, so don't over-cut.

## How it's built
`/workspace/edits/six-points/build.py` is a reusable starting point. It uses PIL to render the overlay frames and pipes them to ffmpeg, which overlays them and normalises audio to -14 LUFS. A 95 s video renders in about 1 minute. `--still DIR t...` writes check stills. Transcription is the pack's local Parakeet (`explainer-panel-reel/scripts/01_prep.py`, `02_transcribe.py`). Re-run Parakeet on short segments to recover words it dropped (here, "Number three is").
