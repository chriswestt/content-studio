# Ads (ads-reel)

Chris's direct-response ad style, built 2026-10-22 from his reference ad. Raw take in, 9:16 ad out
(HyperFrames). See SKILL.md for the workflow and references/style-spec.md for what was taken from the reference.

Pieces: `scripts/ads_cut.py` (ruthless cut), `engine/ads_engine.py` (plan.json -> HyperFrames index.html + sfx.json),
`scripts/mix.py` (SFX, optional music, -14 LUFS, yuv420p, phone copy), `scripts/sfx_synth.sh` (stand-in SFX),
`scripts/new_project.sh` (scaffold), `setup/` (status + questions). Uses `side-head-captions/scripts/stt.py` (same transcriber; public copy change)
for transcription. Test render: /workspace/pipeline/out/pack/ads-test/ (project /workspace/edit-projects/ads-test-ads).
