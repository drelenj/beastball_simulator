"""ratings-0.6-k10: ratings-0.5-k10 plus the Archer rating split (owner, 18 Dec 2026):
Archery (top agent) = the old Disruption value; Disruption (carrier) kept; Suppression (off-ball) = the old Disruption value;
'Archery Accuracy' renamed 'Bow Accuracy'. Filled wherever a Disruption value exists (the 65 Archers);
non-Archers have no Archer ratings, as non-Keepers have no Goalkeeping."""
import sys, copy, openpyxl
from openpyxl.worksheet.table import Table
from openpyxl.utils import get_column_letter
src, dst = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
done = {}
for ws in wb.worksheets:
    h = [c.value for c in ws[1]]
    for suf in (' (rating)', ''):
        d = 'Disruption' + suf
        if d not in h: continue
        tables = [(n, ws.tables[n]) for n in list(ws.tables)]
        for n, _ in tables: del ws.tables[n]
        idx = h.index(d) + 1
        ws.insert_cols(idx)           # Archery before Disruption
        ws.insert_cols(idx + 2)       # Suppression after Disruption
        di = idx + 1
        for col, name in ((idx, 'Archery' + suf), (idx + 2, 'Suppression' + suf)):
            ws.cell(1, col, name); ws.cell(1, col)._style = copy.copy(ws.cell(1, di)._style)
            ws.column_dimensions[get_column_letter(col)].width = ws.column_dimensions[get_column_letter(di)].width
        n = 0
        for r in range(2, ws.max_row + 1):
            v = ws.cell(r, di).value
            if v is None: continue
            for col in (idx, idx + 2):
                ws.cell(r, col, v); ws.cell(r, col)._style = copy.copy(ws.cell(r, di)._style)
            n += 1
        h2 = [c.value for c in ws[1]]
        a = 'Archery Accuracy' + suf
        if a in h2: ws.cell(1, h2.index(a) + 1, 'Bow Accuracy' + suf)
        if 'Ratings version' in h2:
            iv = h2.index('Ratings version') + 1
            for r in range(2, ws.max_row + 1):
                if ws.cell(r, iv).value == 'ratings-0.5': ws.cell(r, iv, 'ratings-0.6')
        for name, t in tables:
            nt = Table(displayName=t.displayName, ref='A1:' + get_column_letter(ws.max_column) + str(ws.max_row))
            nt.tableStyleInfo = t.tableStyleInfo
            ws.add_table(nt)
        done[ws.title] = n
        break
wb.save(dst)
print(len(done), 'sheets', sum(done.values()), 'players filled', done.get('All 712 Players'), done.get('Player Ratings'))
