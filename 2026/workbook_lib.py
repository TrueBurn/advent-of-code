"""Workbook layout helpers shared by every day's workbook.py (no puzzle logic)."""
import re, sys
from openpyxl import Workbook
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.formula import ArrayFormula

NEW = r'\b(LET|SEQUENCE|XLOOKUP|XMATCH|UNIQUE|TEXTSPLIT|TEXTJOIN|FILTER|SORT|SORTBY|BASE|CONCAT|IFNA|BITAND|BITOR|BITXOR|BITRSHIFT|BITLSHIFT|DECIMAL|VSTACK|HSTACK|TOCOL|TOROW|TAKE|DROP|CHOOSECOLS|CHOOSEROWS|WRAPROWS|WRAPCOLS|EXPAND|MINIFS|MAXIFS|IFS|SWITCH|DAYS|XOR|MUNIT|TAKE)\('

def f(text):
    """Add the xlsx prefixes: _xlfn. for newer functions, _xlpm. for LET names (written _name)."""
    text = re.sub(NEW, lambda m: ('_xlfn._xlws.' if m[1] in ('FILTER', 'SORT') else '_xlfn.') + m[1] + '(', text)
    return re.sub(r'(?<![A-Za-z0-9_.])_((?!xl)[a-z]\w*)', r'_xlpm.\1', text)

class Book:
    def __init__(self):
        self.lines = open(sys.argv[1]).read().rstrip('\n').split('\n')
        self.n, self.w = len(self.lines), max(map(len, self.lines))
        self.wb = Workbook()
        ws = self.wb.active
        ws.title = 'Input'
        for i, line in enumerate(self.lines, 1):
            if line:
                ws.cell(i, 1, line).data_type = 's'
        a = self.sheet('Answer')
        a['A1'], a['A2'] = 'Part 1', 'Part 2'

    def sheet(self, name):
        return self.wb.create_sheet(name)

    def arr(self, ws, ref, text):
        ws[ref.split(':')[0]] = ArrayFormula(ref, f(text))

    def fill(self, ws, r1, r2, c1, c2, fn):
        """fn(r, c) returns the formula text for each cell of the range."""
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                ws.cell(r, c, f(fn(r, c)))

    def answer(self, part, text, array=False):
        a = self.wb['Answer']
        if array: self.arr(a, f'B{part}', text)
        else: a[f'B{part}'] = f(text)

    def save(self):
        self.wb.save(sys.argv[2])
