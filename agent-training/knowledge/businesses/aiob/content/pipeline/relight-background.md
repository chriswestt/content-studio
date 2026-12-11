# Background swap and relighting for reels (Content Editor, CE-13, 2026-12-06)

Chris wants to change his background, his lighting and more on reels, following Brian Mark's AI lighting guide (https://brian-mark-ai-lighting-guide.ammedia05.chatgpt.site/). Chris will NOT use Higgsfield (2026-12-06), so no Higgsfield.

## What the guide does
1. Film one clean vertical take: still camera, even light, simple background, face and hands visible. Say the lighting names in order (Rim, Butterfly, Down, Golden Hour, Hard, Soft, Three-Point, Side, Rembrandt, Spotlight, Window), snapping once for each change. Keep an untouched original.
2. Upload that clip to a video-edit AI model (Higgsfield running FLUX.3 Video Edit or Kling edit mode) with one long relight prompt per look: "Relight the uploaded source video. Change only the illumination... Preserve the exact person, face, clothing, hands, lip movements, room, camera and timing..." plus the look (for example warm amber rim light on head and shoulders). One generation per look, always from the clean original, never from a previous result.
3. Check each result for lighting direction, face/hand/lip-sync drift, flicker. Redo with a tighter prompt or another model.
4. Edit in CapCut: original audio on the bottom, AI clip over it, light changes cut on each snap, AI audio muted.
5. Typewriter label card at chest level ("/Golden Hour"), then freeze a still of each look into a 3x3 grid and do a fast 300% -> 100% pull-back with the CTA ("comment GAME") on top.
So the only AI part is step 2: a video-to-video edit model. The rest is normal editing we can already do (snaps and cuts, labels, freeze grid, zoom).

## What the box has (checked 2026-12-06)
- No GPU (no nvidia-smi), 8 CPU cores, 15 GB RAM, ffmpeg 7.1, onnxruntime, numpy, opencv-headless (installed).
- ~/.secrets has no key for fal.ai, Replicate, Runway, Luma, Kling, Veo, OpenAI or ElevenLabs. Nothing paid can run until Chris adds a key.
- So: local matting works (CPU), real AI relighting does not.

## Built and tested: `/workspace/pipeline/bin/reel-bg-swap` (free, CPU)
`reel-bg-swap IN.mp4 OUT.mp4 --bg IMAGE_OR_VIDEO --look golden|rim|window|cool|spotlight|none [--start S --duration D --height 1280 --strength 1.0 --compare --pre FFMPEG_FILTER]`
- Person matting: RobustVideoMatting (MobileNetV3 ONNX, model at `/workspace/edit-work/relight-bg/models/rvm_mobilenetv3_fp32.onnx`, from the RVM GitHub release). Temporal, so hair and hands stay stable. About 3 frames/s on this box at 720x1280 (a 7s reel takes about 70s).
- Composite: matte tightened slightly, foreground colour pulled toward the new background, light wrap (new background bleeds onto the subject's edge), then the look: tint, a key-light gradient across the subject, a thin rim band built from the matte, vignette, dimmed background. Original audio is kept. `--compare` writes before | swap only | swap + look.
- Background can be a photo or a looping video. Generated backgrounds are saved in `/workspace/media/backgrounds/` (studio-dark-walnut.jpg so far, made with the built-in image generator).
- Honest quality: the background swap is convincing on seated close-ups (hair, mic, hands, hoodie edges are clean, no halo). On a far-away standing shot it works too, but he looks a bit "placed" because there is no floor contact or shadow. The relight look is a grade plus a gradient: it changes mood and colour (warm, cool, dark spotlight) but does NOT really move the light or create shadow shapes. Rembrandt, Butterfly and Down lighting (shadow patterns on the face) cannot be faked this way.
- Black clothing on a dark background loses separation, so pick a mid-tone or lit background for dark hoodies.
- Previews: `/workspace/edit-work/relight-bg/preview_seated_before_swap_look_720p.mp4` (seated close-up, 7s, before | swap | swap+golden), `.../preview_dock_before_swap_look_720p.mp4` (standing on a dock, 8s), looks sheet `.../looks_sheet.jpg` (original, rim, window, cool, spotlight). Test footage was raw hook footage from `/workspace/pipeline/testdata/raw_hooks/` (read only), not the VSL or any final edit.

## Paid options for real relighting (list prices found 2026-12-06, per 10s reel; not used, not verified by running)
Video-edit models take his clip plus a prompt like the guide's and return the same clip relit. All need a key and a test for face and lip-sync drift.
| Option | About 10s cost |
|---|---|
| Wan 2.7 Edit on fal.ai, 720p $0.10/s | about $1.00 (1080p about $1.50) |
| Gemini Omni Flash Edit on fal.ai, 720p | about $0.80 |
| MiniMax H3 Max Relight on fal.ai (made for relight with a lighting reference; price from a third-party table, check) | about $0.80 at 768p, $1.60 at 1080p |
| Kling O3 Edit on fal.ai $0.126/s | about $1.26 |
| Kling 4.0 Edit on fal.ai (input + output billed) | about $1.90 (720p), $2.80 (1080p) |
| Luma Ray 3.2 video-to-video on fal.ai | $2.16 (720p), $4.32 (1080p) |
| Runway Aleph 2.0 API $0.28/s (min $0.56) | $2.80 |
Rough plan: a guide-style reel with 11 looks of about 1 to 2s each only needs about 15 to 20s of generated footage (cut each look around its snap), so about $2 to $6 total. IC-Light (the classic image relighter) needs a GPU and is image-only; per-frame use on video flickers, so it is not worth it here. Replicate/fal hosted IC-Light versions have the same flicker problem.
Input limits: Aleph takes up to 30s; the fal edit models take 3 to 30s.

## Other things from the guide
- Outfit change, weather, props, new room: the same video-edit models do these with a prompt ("change his hoodie to a navy suit jacket, keep everything else"). Scene changes are better done locally with reel-bg-swap plus a generated background, which is free and keeps his face untouched.
- Moving backgrounds (a video loop behind him) work locally with `--bg video.mp4`.
- The label card, freeze-frame 3x3 grid and zoom pull-back are plain editing and can be built with ffmpeg or HyperFrames. Not built yet.

## Rules that still apply
- Third-party edit models receive his footage, so only send fresh raw clips he approves, never the VSL or finals. Keep an untouched original.
- Mute generated-clip audio; keep his real audio. Show a preview and get notes before any final.
- No posting without his go-ahead.
