#!/usr/bin/env python3
"""Convert a simple markdown file (headings, bold, bullets, links) to .docx."""
import re, sys
from docx import Document
from docx.shared import Pt

def add_runs(p, text):
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1 (\2)', text)
    for part in re.split(r'(\*\*[^*]+\*\*)', text):
        if part.startswith('**') and part.endswith('**'):
            p.add_run(part[2:-2]).bold = True
        elif part:
            p.add_run(part.replace('`', ''))

def convert(src, dst):
    doc = Document()
    doc.styles['Normal'].font.name = 'Calibri'
    doc.styles['Normal'].font.size = Pt(11)
    for line in open(src, encoding='utf-8').read().splitlines():
        s = line.strip()
        if not s or s in ('---', '***'):
            continue
        m = re.match(r'^(#{1,4})\s+(.*)', s)
        if m:
            doc.add_heading(m.group(2).replace('**', ''), level=min(len(m.group(1)), 3))
        elif re.match(r'^[-*]\s+', s):
            add_runs(doc.add_paragraph(style='List Bullet'), re.sub(r'^[-*]\s+', '', s))
        elif re.match(r'^\d+\.\s+', s):
            add_runs(doc.add_paragraph(style='List Number'), re.sub(r'^\d+\.\s+', '', s))
        elif s.startswith('>'):
            add_runs(doc.add_paragraph(style='Quote'), s.lstrip('> '))
        else:
            add_runs(doc.add_paragraph(), s)
    doc.save(dst)

if __name__ == '__main__':
    convert(sys.argv[1], sys.argv[2])
    print(sys.argv[2])
