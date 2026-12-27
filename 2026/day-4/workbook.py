import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
w = b.w
ch, cf, ok = b.sheet('Chars'), b.sheet('Conflicts'), b.sheet('Periods')
b.fill(ch, 1, n, 1, w, lambda r, c: f'=IF({c}>LEN(Input!$A{r}),"?",MID(Input!$A{r},{c},1))')
# Conflicts column d: known, different colours exist d places apart
def conf(r, d):
    p, q = f'Chars!$A{r}:{L(w-d)}{r}', f'Chars!{L(1+d)}{r}:{L(w)}{r}'
    return f'=SUMPRODUCT(({p}<>{q})*({p}<>"?")*({q}<>"?"))'
b.fill(cf, 1, n, 1, w-1, conf)
# Periods column p: 0 when no conflict at any multiple of p
b.fill(ok, 1, n, 1, w, lambda r, p: '=' + ('+'.join(f'Conflicts!{L(m)}{r}' for m in range(p, w, p)) or '0'))
b.fill(ok, 1, n, w+1, w+1, lambda r, _: f'=MATCH(0,A{r}:{L(w)}{r},0)')
b.answer(1, f'=SUM(Periods!{L(w+1)}1:{L(w+1)}{n})')
# Part 2: one long barcode. Colours are 1-6, unknown and past-the-end are 0
g = b.sheet('Giant')
N, W = n*w, min(500, n*w-1)
g.append(['colour', 'distance', 'clash in first %d' % W, 'any clash', 'clash at a multiple', 'length'])
b.arr(g, 'F2', f'=SUM(LEN(Input!A1:A{n}))')
b.arr(g, 'G2', f'=CONCAT(Input!A1:A{n})')
b.fill(g, 2, N+1, 1, 1, lambda r, _: f'=IF({r-1}>F$2,0,FIND(MID(G$2,{r-1},1),"?roygbv")-1)')
clash = lambda d, m: f'SUMPRODUCT(A$2:A${m+1}*A{2+d}:A{m+1+d}*(A$2:A${m+1}<>A{2+d}:A{m+1+d}))'
b.fill(g, 2, N, 2, 2, lambda r, _: f'={r-1}')
b.fill(g, 2, N, 3, 3, lambda r, _: '='+clash(r-1, min(W, N-r+1)))
b.fill(g, 2, N, 4, 4, lambda r, _: f'=IF(OR(C{r}>0,B{r}>=F$2),C{r},{clash(r-1, N-r+1)})')
b.fill(g, 2, N, 5, 5, lambda r, _: f'=IF(OR(D{r}>0,B{r}>=F$2),D{r},SUMPRODUCT((MOD(B$2:B${N},B{r})=0)*D$2:D${N}))')
b.answer(2, f'=MATCH(0,Giant!E2:E{N},0)')
b.save()
