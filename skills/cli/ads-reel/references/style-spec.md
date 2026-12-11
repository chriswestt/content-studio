# Ads: style spec (from Chris's reference ad, instagram.com/p/Db_qN6ig11H, 89 s, 1080x1920 23.976 fps)

Frames: `ref-frames.jpg` (one every 3 s), `ref-hook.jpg` (first 3 s at 4 fps).

| Element | Reference | Engine (ads_engine.py) |
|---|---|---|
| Frame | 9:16, chest-up centred talking head, natural polished grade | camera full frame, no grade on the face |
| Hook | giant 3D glass word with glowing blue outline on frame one, speech at once | `hook.word`: glass gradient fill, 5 px #6FD3FF stroke, blue glow, 7-step extrusion, 0.85 s, impact SFX |
| Pacing | visual change every ~2.5-3 s, 10-15 % punch in/out | hard `scale` sets 100/112/105/114 % on word starts every `zoom_every` s; B-roll, icons, texts in between |
| Cut | no pauses, breaths, fillers | `ads_cut.py`: last take, silencedetect -36 dB / 0.12 s, pad 0.04 s |
| Captions | bold clean sans, white, subtle shadow, 3-6 words, centre third, red keywords, some ALL CAPS, hard cut, 90->100 % pop | Helvetica bold (Nimbus Sans Bold) 70 px at y 1060, `keywords` red #FF2E2E with own pop, `caps` phrases upper-case, caption pops 0.1 s |
| Icons | 2D animated icons popping with bounce + pop SFX (sales, money, systems, relationships, application form) | flat SVG set, elastic.out pop, y 1330, pop SFX |
| B-roll ~50 % | client photos with Ken Burns in glowing neon-blue rounded frames; dark "path to success" flowchart panning diagonally; stylised stock with cool grade + vignette | `photo`/`photos` (neon #5CC8FF frames, 1.00->1.14 zoom), `stat`, `flow` (navy, numbered phases on a dashed road, diagonal pan), `stock` (desaturated, blue tint, vignette) |
| Transitions | film burn / light leak; RGB split / glitch back to the face | orange light-leak blobs (screen) into B-roll; SVG RGB-split on the camera + red/cyan glitch bars out |
| Sound | quiet lo-fi bed, whooshes on cuts, pops on icons, glitch SFX | sfx.json events -> mix.py; synthesised stand-ins unless the sound folder has files; music only if a track is given |
| Structure | hook, mechanism, proof, objection handling as on-screen text, direct CTA, hard cut on last word | `texts` (red-edged objection box at y 420), `texts` `cta:true` (blue neon box at y 1460), END = last word + 0.06 s |
| Delivery | | -14 LUFS, -1.8 dBTP target (lands under -1.5), yuv420p tv range, phone copy |

> Public copy: the two reference frame sheets (ref-frames.jpg, ref-hook.jpg) were removed. They were stills from another creator's ad. Add your own reference ad frames here. style-spec.md describes the look in full.
