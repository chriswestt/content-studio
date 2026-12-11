#!/usr/bin/env python3
"""longform2docx: Chris's long-form script markdown (# title, ## Titles / Thumbnail text / Intro / Outline, ### Section N) -> clean .docx.
usage: longform2docx.py script.md out.docx"""
import re, sys
from docx import Document
from docx.shared import Pt
src, dst = sys.argv[1], sys.argv[2]
doc = Document(); doc.styles['Normal'].font.name = 'Calibri'; doc.styles['Normal'].font.size = Pt(11)
for line in open(src, encoding='utf-8').read().splitlines():
    s = line.strip()
    if not s: continue
    m = re.match(r'^(#{1,3})\s+(.*)', s)
    if m: doc.add_heading(m.group(2), level={1: 0, 2: 1, 3: 2}[len(m.group(1))]); continue
    m = re.match(r'^\d+\.\s+(.*)', s)
    if m: doc.add_paragraph(m.group(1), style='List Number'); continue
    if s.startswith('- '): doc.add_paragraph(s[2:], style='List Bullet'); continue
    doc.add_paragraph(s)
doc.save(dst); print(dst)
