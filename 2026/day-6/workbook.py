import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
e = b.sheet('Edges')
e.append(['light', 'others', 'other 1', 'other 2', 'other 3', 'other 4'])
b.fill(e, 2, n+1, 1, 1, lambda r, _: f'=VALUE(LEFT(Input!A{r-1},FIND("-",Input!A{r-1})-1))')
b.fill(e, 2, n+1, 2, 2, lambda r, _: f'=SUBSTITUTE(MID(Input!A{r-1},FIND("-",Input!A{r-1})+1,99),",",REPT(" ",50))')
b.fill(e, 2, n+1, 3, 6, lambda r, c: f'=IFERROR(VALUE(TRIM(MID($B{r},{(c-3)*50+1},50))),0)')
# Directed: every wire in both directions, sorted by source so one MATCH finds a light's neighbours
d = b.sheet('Directed')
m = 8*n
d.append(['from', 'to', 'sorted from', 'sorted to'])
def side(r, c):
    i, k = (r-2)//8+2, (r-2)%8
    a, o = f'Edges!A{i}', f'Edges!{L(3+k%4)}{i}'
    return f'=IF({o}=0,0,{(a, o)[(k//4+c-1)%2]})'
b.fill(d, 2, m+1, 1, 2, side)
b.arr(d, f'C2:D{m+1}', f'=SORT(A2:B{m+1},{{1,2}},{{1,1}})')
l = b.sheet('Lights')
N = 3*n
l.append(['light', 'first row', 'nb1', 'nb2', 'nb3', 'nb4', 'degree'])
b.arr(l, f'A2:A{N+1}', f'=IFERROR(SORT(UNIQUE(Directed!C2:C{m+1})),-1)')
b.fill(l, 2, N+1, 2, 2, lambda r, _: f'=IF(A{r}>0,MATCH(A{r},Directed!C$2:C${m+1},0),0)')
b.fill(l, 2, N+1, 3, 6, lambda r, c: f'=IF($B{r}=0,0,IF(INDEX(Directed!$C$2:$C${m+5},$B{r}+{c-3})=$A{r},INDEX(Directed!$D$2:$D${m+5},$B{r}+{c-3}),0))')
b.fill(l, 2, N+1, 7, 7, lambda r, _: f'=COUNTIF(C{r}:F{r},">0")')
# Grid: start in a corner; each cell is the shared neighbour of the cells above and left (0 = outside)
K = int(N**.5) + 1
g, x = b.sheet('Grid'), b.sheet('GridRow')
nb = lambda r, c: f'INDEX(Lights!$C$2:$F${N+1},GridRow!{L(c)}{r},0)'
def cell(r, c):
    if (r, c) == (1, 1): return f'=INDEX(Lights!A2:A{N+1},MATCH(2,Lights!G2:G{N+1},0))'
    if r + c == 3: return f'=INDEX(Lights!{"C" if c == 2 else "D"}2:{"C" if c == 2 else "D"}{N+1},GridRow!A1)'
    if r == 1: return f'=IFERROR(SUMPRODUCT({nb(1,c-1)}*({nb(1,c-1)}<>{L(c-2)}1)*({nb(1,c-1)}<>{L(c-1)}2)),0)'
    if c == 1: return f'=IFERROR(SUMPRODUCT({nb(r-1,1)}*({nb(r-1,1)}<>A{r-2})*({nb(r-1,1)}<>B{r-1})),0)'
    return f'=IFERROR(SUMPRODUCT(({nb(r-1,c)}=TRANSPOSE({nb(r,c-1)}))*({nb(r-1,c)}<>{L(c-1)}{r-1})*{nb(r-1,c)}),0)'
b.fill(x, 1, K, 1, K, lambda r, c: f'=IF(Grid!{L(c)}{r}=0,NA(),MATCH(Grid!{L(c)}{r},Lights!$A$2:$A${N+1},0))')
b.fill(g, 1, K, 1, K, cell)
side_ = f'COUNTIF(Grid!A1:{L(K)}1,">0")'
b.answer(1, f'=INDEX(Grid!A1:{L(K)}{K},({side_}+1)/2,({side_}+1)/2)')
# Part 2: optional arguments "x,y x,y x,y id" replace the puzzle's coordinates for lights 1-3 and the wanted light
args = sys.argv[3:] or ['47,30', '29,59', '56,35', '2026']
o = b.sheet('Orient')
o.append(['light', 'x', 'y', 'grid row', 'grid col', 'x from 1', 'y from 1', 'row from 1', 'col from 1'])
G = f'Grid!A$1:{L(K)}${K}'
for r in range(2, 6):
    xy = [int(v) for v in args[r-2].split(',')] if r < 5 else ['=B2+F5', '=C2+G5']
    o.append([r-1 if r < 5 else int(args[3]), *xy, f'=SUMPRODUCT(({G}=A{r})*ROW({G}))', f'=SUMPRODUCT(({G}=A{r})*COLUMN({G}))',
              f'=B{r}-B$2' if r < 5 else None, f'=C{r}-C$2' if r < 5 else None, f'=D{r}-D$2', f'=E{r}-E$2'])
# lights 2 and 3 fix the linear map from (row, col) to (x, y)
b.arr(o, 'F5:G5', '=MMULT(H5:I5,MMULT(MINVERSE(H3:I4),F3:G4))')
b.answer(2, '=ROUND(Orient!B5,6)&","&ROUND(Orient!C5,6)')
b.save()
