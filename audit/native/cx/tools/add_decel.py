"""ratings-0.5-k10: ratings-0.4-k10 plus Deceleration = (Acceleration + Agility) / 2, rounded half up (owner, 16 Dec 2026)."""
import sys, copy, math, openpyxl
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
src, dst = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
def half_up(x): return int(math.floor(x + 0.5))
done = {}
for ws in wb.worksheets:
    h = [c.value for c in ws[1]]
    for acc, agi, new in (('Acceleration (rating)', 'Agility (rating)', 'Deceleration (rating)'), ('Acceleration', 'Agility', 'Deceleration')):
        if acc in h and agi in h:
            ia, ig = h.index(acc) + 1, h.index(agi) + 1
            col = ia + 1
            tables = [(n, ws.tables[n]) for n in list(ws.tables)]
            for n, _ in tables: del ws.tables[n]
            ws.insert_cols(col)
            ig2 = ig + (1 if ig >= col else 0)
            ws.cell(1, col, new)
            ws.cell(1, col)._style = copy.copy(ws.cell(1, ia)._style)
            n = 0
            for r in range(2, ws.max_row + 1):
                a, g = ws.cell(r, ia).value, ws.cell(r, ig2).value
                if a is None or g is None: continue
                ws.cell(r, col, half_up((a + g) / 2)); ws.cell(r, col)._style = copy.copy(ws.cell(r, ia)._style); n += 1
            ws.column_dimensions[get_column_letter(col)].width = ws.column_dimensions[get_column_letter(ia)].width
            if 'Ratings version' in h:
                iv = [c.value for c in ws[1]].index('Ratings version') + 1
                for r in range(2, ws.max_row + 1):
                    if ws.cell(r, iv).value == 'ratings-0.4': ws.cell(r, iv, 'ratings-0.5')
            for name, t in tables:
                ref_end = get_column_letter(ws.max_column) + str(ws.max_row)
                nt = Table(displayName=t.displayName, ref='A1:' + ref_end)
                nt.tableStyleInfo = t.tableStyleInfo
                ws.add_table(nt)
            done[ws.title] = n
            break
wb.save(dst)
print(len(done), 'sheets', sum(done.values()), 'cells', done.get('All 712 Players'), done.get('Player Ratings'))
