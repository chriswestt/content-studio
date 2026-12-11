#!/usr/bin/env python3
"""outline2docx: board-outline markdown (#, ##, ###, '- ', '  - ') -> clean .docx with nested bullets.
Same look as longform2docx.py (Calibri 11) but keeps sub-bullet nesting. usage: outline2docx.py in.md out.docx"""
import re, sys
from docx import Document
from docx.shared import Pt
src, dst = sys.argv[1], sys.argv[2]
doc = Document(); doc.styles['Normal'].font.name = 'Calibri'; doc.styles['Normal'].font.size = Pt(11)
def add_runs(p, text):
    for part in re.split(r'(\*\*[^*]+\*\*)', text):
        if part.startswith('**') and part.endswith('**'): p.add_run(part[2:-2]).bold = True
        elif part: p.add_run(part)
for line in open(src, encoding='utf-8').read().splitlines():
    if not line.strip(): continue
    m = re.match(r'^(#{1,3})\s+(.*)', line.strip())
    if m: doc.add_heading(m.group(2), level={1: 0, 2: 1, 3: 2}[len(m.group(1))]); continue
    m = re.match(r'^(\s*)[-*]\s+(.*)', line)
    if m:
        depth = len(m.group(1).replace('\t', '  ')) // 2
        style = 'List Bullet' if depth == 0 else ('List Bullet 2' if depth == 1 else 'List Bullet 3')
        add_runs(doc.add_paragraph(style=style), m.group(2)); continue
    add_runs(doc.add_paragraph(), line.strip())
doc.save(dst); print(dst)
