"""Builds tools/page_map/PDF-2026-to-ADT-page-map.xlsx: 2026 PDF page -> ADT slides, and the reverse.
Run match_text.py first (it writes pagemap.json into $PAGEMAP_DIR)."""
import json, glob, os, collections, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
S = os.environ.get('PAGEMAP_DIR') or os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(S + '/pagemap.json'))
texts = json.load(open('content/i18n/sq-XK/texts.json'))
pages = json.load(open('content/pages.json'))
order = [p['section_id'] for p in pages]; label = {p['section_id']: p.get('page_number') for p in pages}
title = {}
for f in glob.glob('tools/specs/*.json'):
    for s in json.load(open(f)).get('screens', []):
        title[s['id']] = ' '.join(texts.get(s.get('title', ''), '').split())
# pages that are only a picture: the screen that now shows that picture
PICT = {9: 'pg008_sec001', 11: 'pg010_sec003', 57: 'pg056_sec001', 113: 'pg112_sec001', 121: 'pg120_sec001', 123: 'pg122_sec001'}
FRONT = {1: 'Kopertina (cover)', 3: 'Përmbajtja (contents)', 4: 'Përmbajtja (contents, continued)'}
def ranges(idx):
    r = []
    for i in idx:
        if r and i == r[-1][1] + 1: r[-1][1] = i
        else: r.append([i, i])
    return ', '.join(str(a) if a == b else f'{a}–{b}' for a, b in r)
out = []; inv = collections.defaultdict(list)
for r in rows:
    n = r['page']
    scr = {s for s, c in r['matched'].items() if c >= 12} | {s for s in order if int(s[2:5]) == n}
    note = ''
    if n in PICT:
        scr.add(PICT[n]); note = f'Picture-only page of the lesson that starts on page {n - 1}; its pictures are shown inside that lesson.'
    if n == 2: note = 'Blank page in the PDF (inside cover); nothing to show.'
    if n == 127: note = 'Second page of the self-check; continues on the same ADT screen as page 126.'
    scr = sorted(scr, key=order.index)
    for s in scr: inv[s].append(n)
    idx = [order.index(s) + 1 for s in scr]
    out.append([n, next((title[s] for s in scr if title.get(s)), '') or FRONT.get(n, ''), ranges(idx), len(scr),
                ', '.join(s + '.html' for s in scr), note])
F = 'Arial'; thin = Side(style='thin', color='D0D0D0'); B = Border(left=thin, right=thin, top=thin, bottom=thin)
def sheet(ws, cols, widths, data, centre=()):
    ws.append(cols)
    for i, c in enumerate(ws[1]):
        c.font = Font(name=F, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F4E78')
        c.alignment = Alignment(wrap_text=True, vertical='center'); c.border = B
        ws.column_dimensions[c.column_letter].width = widths[i]
    ws.row_dimensions[1].height = 36; ws.freeze_panes = 'A2'
    for d in data:
        ws.append(d)
        for i, c in enumerate(ws[ws.max_row]):
            c.font = Font(name=F); c.border = B
            c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if i in centre else None)
    ws.auto_filter.ref = ws.dimensions
wb = Workbook(); ws = wb.active; ws.title = 'PDF page to ADT'
sheet(ws, ['PDF page (2026 edition)', 'Lesson', 'ADT slide number(s)', 'Number of ADT slides', 'ADT screen files', 'Note'],
      [11, 42, 16, 11, 60, 62], out, centre=(0, 2, 3))
rev = [[i + 1, ', '.join(map(str, sorted(inv.get(s, [])))), label.get(s), title.get(s, ''), s + '.html'] for i, s in enumerate(order)]
sheet(wb.create_sheet('ADT slide to PDF page'),
      ['ADT slide number', 'PDF page(s) (2026 edition)', '"Printo faqen" label in the reader', 'Lesson', 'ADT screen file'],
      [10, 16, 16, 42, 26], rev, centre=(0, 1, 2))
w = wb.create_sheet('How to read this')
for t in ['Book: Shoqëria dhe Mjedisi 4. PDF: the 2026 edition (Shoqeria dhe mjedisi 4 Baze.pdf, 129 pages). In this edition the printed page number equals the PDF page number.',
          'ADT slide number = the position of the screen in the reader: the number on the left in the page list (Lista e faqeve) and in the "n/257" counter at the bottom of the screen.',
          'One PDF page usually becomes several ADT slides (story, questions, information box, activity).',
          'The mapping is automatic: the text of each PDF page is matched against the text on every ADT screen. Pages that are only a picture are mapped to the screen that shows that picture.',
          f'Generated on {datetime.date.today().isoformat()} from the current state of the book ({len(order)} slides).']:
    w.append([t])
w.column_dimensions['A'].width = 140
for r in w.iter_rows():
    for c in r: c.font = Font(name=F); c.alignment = Alignment(wrap_text=True, vertical='top')
wb.save('tools/page_map/PDF-2026-to-ADT-page-map.xlsx')
print('pages without slides:', [o[0] for o in out if not o[3]], '| slides without a PDF page:', [r[0] for r in rev if not r[1]])
print('label differs:', [(r[0], r[1], r[2]) for r in rev if r[2] and str(r[2]) not in r[1].split(', ')])
for o in out[7:12]: print(o[:4])
