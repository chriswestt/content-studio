# thumbnails
`thumbnails/run.sh --text "I MADE \$20K A MONTH AND HATED IT" --highlight HATED [--object-text "\$20K/mo"] [--variants 3]`
`thumbnails/run.sh --spec concepts.json --name NAME` (what youtube-package uses) · `thumbnails/run.sh library [VIDEO_OR_DIR ...]` (rebuild the frame library)

1280×720, 4 layouts (plus **quote**: Hormozi-style post card with Chris's avatar, name and line, cut-out right; and `"text_pos": "left"` for full landscape frames): **right** (cut-out of Chris right, big text left), **left-object** (Chris left, white card with a number/word, red arrow),
**full** (real frame; vertical sources become a frame panel on a blurred backdrop). Only real photos/frames of Chris are used, never generated faces.
The library (`library/index.json`, 149 frames) holds the sharpest, most frontal frames from raw footage and posted reels (raw/clean frames preferred).
Frames come from Chris's finished videos and raw hooks. Cut-outs: rembg u2net_human_seg, cached in `library/cutouts/` (`*_hs2.png`). Since 2026-10-22 `clean_cutout` removes the plant the segmenter used to keep above Chris's head (the "green blob"): nothing above the hair line, green leaves around the head removed, biggest blob kept, holes filled. Output: `out/thumbnails/<name>/v1-3.png`, `sheet.png`.
