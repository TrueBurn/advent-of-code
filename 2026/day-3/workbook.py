import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
w = b.w
g = b.sheet('Grid')
b.fill(g, 1, n, 1, w, lambda r, c: f'=IF(MID(Input!$A{r},{c},1)="#",1,0)')
# Squares sheet: row a, column b+1 counts squares whose side is the vector (a down, b right); b=0 is grid-aligned
s = b.sheet('Squares')
m = min(n, w)
def squares(a, c):
    k = c - 1
    h = a + k
    if h >= m: return None
    q = lambda dr, dc: f'Grid!{L(1+dc)}{1+dr}:{L(w-h+dc)}{n-h+dr}'
    return f'=SUMPRODUCT({q(0,a)}*{q(a,h)}*{q(h,k)}*{q(k,0)})'
for a in range(1, m):
    b.fill(s, a, a, 1, m-a, squares)
b.answer(1, f'=SUM(Squares!A1:A{m-1})')
b.answer(2, f'=SUM(Squares!A1:{L(m-1)}{m-1})')
b.save()
