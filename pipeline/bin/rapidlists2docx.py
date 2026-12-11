#!/usr/bin/env python3
"""Rapid-list reels markdown -> Word doc (same styling as reels2docx.py: Calibri 11, one heading per reel).
Per reel: Format and filming setup, Persistent on-screen title, Target length, Script, On-screen text, Editor notes, Caption.
Anything else in the md (intro, internal audit, sources) is dropped.
usage: rapidlists2docx.py reels.md out.docx"""
import re, sys
from docx import Document
from docx.shared import Pt

LABELS = [('filming setup', 'Format and filming setup'), ('persistent on-screen title', 'Persistent on-screen title'),
          ('target length', 'Target length'), ('script', 'Script'), ('on-screen text', 'On-screen text'),
          ('editor notes', 'Editor notes'), ('caption', 'Caption')]
KEEP = dict(LABELS)

def parse(src):
    reels, cur, field = [], None, None
    for line in open(src, encoding='utf-8').read().splitlines():
        s = line.strip()
        m = re.match(r'^##\s+(\d+)\.\s*(.*)', s)
        if m:
            cur = {'heading': m.group(2), 'topic': '', 'fields': {}}
            reels.append(cur); field = None; continue
        if re.match(r'^##\s', s):      # unnumbered section (audit etc.) ends the reels
            cur = None; field = None; continue
        if cur is None or not s or s in ('---', '***'):
            continue
        f = re.match(r'^\*\*([^*:]+):\*\*\s*(.*)', s)
        if f:
            key = f.group(1).strip().lower()
            if key == 'topic area':
                cur['topic'] = f.group(2).strip(); field = None; continue
            field = KEEP.get(key)
            if field:
                cur['fields'].setdefault(field, [])
                if f.group(2): cur['fields'][field].append(f.group(2))
            continue
        if field:
            cur['fields'][field].append(s)
    return reels

def build(reels, dst, date):
    doc = Document()
    doc.styles['Normal'].font.name = 'Calibri'; doc.styles['Normal'].font.size = Pt(11)
    doc.add_heading(f'Rapid-list reels for {date}', 0)
    for i, r in enumerate(reels, 1):
        head, o = '', True
        for ch in r['heading']:
            if ch == '"': head += '“' if o else '”'; o = not o
            else: head += ch
        doc.add_heading(f'{i}. {head}' + (f' [{r["topic"]}]' if r['topic'] else ''), 1)
        for _, label in LABELS:
            lines = r['fields'].get(label)
            if not lines: continue
            p = doc.add_paragraph(); p.add_run(label).bold = True
            for l in lines:
                l = l.replace('**', '')
                if label == 'Editor notes' and l.startswith('- '):
                    doc.add_paragraph(l[2:], style='List Bullet')
                else:
                    doc.add_paragraph(l)
    doc.save(dst)

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    date = re.search(r'\d{4}-\d{2}-\d{2}', src).group(0)
    build(parse(src), dst, date); print(dst)
