#!/usr/bin/env python3
"""Daily reels markdown -> clean Word doc: per reel Original (clickable), Format, Hook, Script, On-screen text, Caption. Audit/internal fields stay out.
2026-12-06: added Original + Format (December exact-copy rule).
2026-12-09: keep [CHRIS TO CONFIRM ...] flags on continuation lines (they were silently stripped, leaving broken sentences).
2026-12-10: reel title = quoted part after the last " — " (format names with quotes no longer break it).
2026-12-09 (CS filming day): also keeps "What the original does", "Format / how to film" and "Edit notes" fields.
  --full-title keeps the whole heading (format + title); --keep-brackets keeps [0-3s] timing beats."""
import re, sys
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.shared import OxmlElement, qn
import docx.opc.constants as C

URL = re.compile(r'https?://[^\s)\]>·]+')

def add_text_with_links(par, text):
    pos = 0
    for m in URL.finditer(text):
        if m.start() > pos: par.add_run(text[pos:m.start()])
        url = m.group(0).rstrip('.,')
        rid = par.part.relate_to(url, C.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
        r = OxmlElement('w:r'); rp = OxmlElement('w:rPr')
        c = OxmlElement('w:color'); c.set(qn('w:val'), '0563C1'); rp.append(c)
        u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rp.append(u)
        r.append(rp); t = OxmlElement('w:t'); t.text = url; t.set(qn('xml:space'), 'preserve'); r.append(t)
        h.append(r); par._p.append(h)
        pos = m.start() + len(url)
    if pos < len(text): par.add_run(text[pos:])

KEEP = {'original': 'Original', 'format original': 'Format original', 'topic original': 'Topic original', 'what the original does': 'What the original does', 'format / how to film': 'Format / how to film', 'edit notes': 'Edit notes', 'format': 'Format', 'hook': 'Hook', 'script': 'Script', 'on-screen text': 'On-screen text', 'on-screen': 'On-screen text', 'caption': 'Caption'}

FULL_TITLE = '--full-title' in sys.argv
KEEP_BRACKETS = '--keep-brackets' in sys.argv

def parse(src):
    reels, cur, field = [], None, None
    for line in open(src, encoding='utf-8').read().splitlines():
        s = line.strip()
        m = re.match(r'^##\s+\d+\.\s*(.*)', s)
        if m:
            title = m.group(1)
            tail = title.rsplit(' — ', 1)[-1] if ' — ' in title else title
            q = re.search(r'^\s*["“](.+)["”]\s*$', tail) or re.search(r'["“](.+?)["”]\s*$', title)
            cur = {'title': title.replace('**','') if FULL_TITLE else (q.group(1) if q else tail), 'fields': {}}
            reels.append(cur); field = None; continue
        if cur is None or not s or s in ('---', '***'):
            continue
        f = re.match(r'^\*\*([^*:]+):\*\*\s*(.*)', s)
        if f:
            key = f.group(1).strip().lower()
            field = KEEP.get(key)
            if field:
                cur['fields'].setdefault(field, [])
                if f.group(2): cur['fields'][field].append(f.group(2))
            continue
        if field:
            t = s.lstrip('> ').strip()
            cur['fields'][field].append(t if KEEP_BRACKETS else re.sub(r'\[(?!CHRIS)[A-Za-z0-9_\- ]+\]\s*', '', t))
    return reels

def build(reels, dst, date):
    doc = Document()
    doc.styles['Normal'].font.name = 'Calibri'; doc.styles['Normal'].font.size = Pt(11)
    doc.add_heading(f'Reels for {date}', 0)
    for i, r in enumerate(reels, 1):
        doc.add_heading(f'{i}. {r["title"]}', 1)
        for label in ('Original', 'Format original', 'Topic original', 'What the original does', 'Format', 'Format / how to film', 'Hook', 'Script', 'On-screen text', 'Edit notes', 'Caption'):
            lines = r['fields'].get(label)
            if not lines: continue
            p = doc.add_paragraph(); p.add_run(label).bold = True
            for l in lines:
                txt = l.replace('**', '').strip('"') if label == 'Hook' else l.replace('**', '')
                add_text_with_links(doc.add_paragraph(), txt)
    doc.save(dst)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, dst = args[0], args[1]
    date = re.search(r'\d{4}-\d{2}-\d{2}', src).group(0)
    build(parse(src), dst, date); print(dst)
