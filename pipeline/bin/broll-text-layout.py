# Lay out the title: balanced line breaks, max ~80% of frame width, placed at --y
# and clamped to the Instagram safe area.
import itertools, sys
from pathlib import Path
from PIL import ImageFont

title = sys.argv[1].replace("\\n", "\n")
dest = Path(sys.argv[2])
font_path = sys.argv[3]
y_frac = float(sys.argv[4])
keep_breaks = sys.argv[5] == "1"
max_lines = int(sys.argv[6])

FRAME_W, FRAME_H = 1080, 1920
# Chris (2026-12-08): on-screen text well inside the side borders. Max text width
# ~80% of the frame = at least 108px margin on each side of 1080.
MAX_W = int(FRAME_W * 0.80)  # 864
DEFAULT_SIZE = 78  # ~1.5x the original 52
SPACING_RATIO = 72 / 52  # original line-top gap / fontsize
MIN_SIZE = 24

def border_for(size: int) -> int:
    return max(5, round(size * 5 / 52))

def line_width(text: str, size: int) -> int:
    # PIL is a close match to ffmpeg drawtext; add outline plus a few px of slack.
    font = ImageFont.truetype(font_path, size)
    box = font.getbbox(text)
    return (box[2] - box[0]) + 2 * border_for(size) + 4

def fits(lines, size) -> bool:
    return max(line_width(ln, size) for ln in lines) <= MAX_W

def largest_size(lines) -> int:
    size = DEFAULT_SIZE
    while size > MIN_SIZE and not fits(lines, size):
        size -= 1
    return size

def imbalance(lines, size) -> float:
    ws = [line_width(ln, size) for ln in lines]
    return (max(ws) - min(ws)) / max(ws)

def splits(words, k):
    for cuts in itertools.combinations(range(1, len(words)), k - 1):
        idx = (0,) + cuts + (len(words),)
        yield [" ".join(words[idx[i]:idx[i + 1]]) for i in range(k)]

given = [ln.strip() for ln in title.split("\n") if ln.strip()]
if not given:
    sys.exit("title is empty")
words = " ".join(given).split()

if keep_breaks:
    # Old behaviour: use the line breaks as typed (more than 2 typed lines get merged to 2).
    lines = given if len(given) <= 2 else [" ".join(given[:-1]), given[-1]]
else:
    # Balanced line breaking (Chris, 2026-12-08): top and bottom lines should be
    # roughly equal width. Pick the line count/break that keeps the font biggest
    # within the 80% width, then has the smallest width difference between lines.
    # Ties go to fewer lines. Explicit \n in TITLE is ignored here.
    # 1) biggest font that fits the 80% width wins (so a long title gets split
    #    instead of shrunk onto one tiny line),
    # 2) then the smallest width difference between lines,
    # 3) then fewer lines.
    cands = []
    for k in range(1, min(max_lines, len(words)) + 1):
        for p in splits(words, k):
            s = largest_size(p)
            cands.append((-s, round(imbalance(p, s), 2), k, p))
    cands.sort(key=lambda c: c[:3])
    lines = cands[0][3]

size = largest_size(lines)
border = border_for(size)
spacing = int(round(size * SPACING_RATIO))
block_h = (len(lines) - 1) * spacing + size
center = y_frac * FRAME_H
y1 = int(round(center - block_h / 2))
# Instagram safe area (Chris, 2026-12-06): text top no higher than 15% down,
# nothing below 65%. Any --y is clamped into that band.
pad = border
safe_top = int(round(0.15 * FRAME_H)) + pad
safe_bottom = int(round(0.65 * FRAME_H)) - pad
if y1 < safe_top:
    y1 = safe_top
if y1 + block_h > safe_bottom:
    y1 = max(safe_top, safe_bottom - block_h)

for i, ln in enumerate(lines, 1):
    (dest / f"line{i}.txt").write_text(ln, encoding="utf-8")
(dest / "nlines.txt").write_text(str(len(lines)), encoding="utf-8")
(dest / "fontsize.txt").write_text(str(size), encoding="utf-8")
(dest / "borderw.txt").write_text(str(border), encoding="utf-8")
(dest / "spacing.txt").write_text(str(spacing), encoding="utf-8")
(dest / "y1.txt").write_text(str(y1), encoding="utf-8")
widths = [line_width(ln, size) for ln in lines]
margins = [((FRAME_W - wd) // 2) for wd in widths]
print(
    f"fontsize={size} borderw={border} y1={y1} spacing={spacing} y_frac={y_frac} lines={len(lines)} "
    f"widths={widths} side_margins~={margins}",
    file=sys.stderr,
)
for ln in lines:
    print("  | " + ln, file=sys.stderr)
