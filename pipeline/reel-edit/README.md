# reel-edit
`reel-edit/run.sh VIDEO [--captions bold-pop|clean|boxed|subtitle|none] [--lufs -14] [--no-cuts] [--rotate auto|0|90|180|270] [--out DIR]`

Raw vertical take in, postable reel out. Transcribes with whisper.cpp (base.en, word timestamps), cuts silences, false starts and
retakes (keeps the last attempt), normalises to −14 LUFS (−1.5 dBTP), burns in bold word-pop captions, exports 1080×1920.
Sideways-stored phone files are auto-rotated (face detection on 4 rotations).

Output (`out/reels/<name>/` or `--out`): `edited.mp4`, `cuts.md` (every cut with the reason and words removed), `edit.json`, `transcript.txt`, `summary.json`.
Input is a RAW take. Tested: raw hook "how many times" 11.9 s → 10.0 s (retake removed) in 11 s; a posted reel (DeIgdncx8cr) with an added fake retake 44.7 → 37.6 s.
