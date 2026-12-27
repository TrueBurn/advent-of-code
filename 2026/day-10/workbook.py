import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
w = b.w
STEPS, W, SRC, REG, K = 1500, 500, 60, 6, 12  # BFS steps, frontier width, robots, regions, robots per region
g = b.sheet('Grid')
b.fill(g, 1, n, 1, w, lambda r, c: f'=IF({c}>LEN(Input!$A{r}),"#",MID(Input!$A{r},{c},1))')
b.fill(g, 1, n, w+1, w+1, lambda r, _: '=1' if r == 1 else f'={L(w+1)}{r-1}+(LEN(Input!A{r-1})=0)')
G = f'Grid!$A$1:${L(w)}${n}'
GR = f'Grid!${L(w+1)}$1:${L(w+1)}${n}'
# Robots and shelters as row*1000+column, in reading order
p = b.sheet('Pieces')
p.append(['robot', 'region', 'no. in region', 'shelter', 'region', 'no. in region'])
for c, k in ((1, '@'), (4, 'S')):
    b.arr(p, f'{L(c)}2:{L(c)}{SRC+1}', f'=EXPAND(TOCOL(IF({G}="{k}",ROW({G})*1000+COLUMN({G}),NA()),3),{SRC},1,0)')
    b.fill(p, 2, SRC+1, c+1, c+1, lambda r, _: f'=IF({L(c)}{r}=0,0,INDEX({GR},INT({L(c)}{r}/1000)))')
    b.fill(p, 2, SRC+1, c+2, c+2, lambda r, _: f'=IF({L(c)}{r}=0,0,COUNTIF({L(c+1)}$2:{L(c+1)}{r},{L(c+1)}{r}))')
# One breadth-first search for all robots at once: row s+1 lists every (robot, tile) first reached after s steps
q = b.sheet('Search')
b.arr(q, f'A1:{L(W)}1', f'=EXPAND(TOROW(IF(Pieces!A2:A{SRC+1}=0,0,(ROW(Pieces!A2:A{SRC+1})-1)*1E6+Pieces!A2:A{SRC+1})),1,{W},0)')
for r in range(2, STEPS+1):
    F = f'A{r-1}:{L(W)}{r-1}'
    seen = f'*ISNA(MATCH(_m,A{r-2}:{L(W)}{r-2},0))' if r > 2 else ''
    b.arr(q, f'A{r}:{L(W)}{r}', f'=IF(A{r-1}=0,0,LET(_f,FILTER({F},{F}>0),_m,HSTACK(_f-1000,_f+1000,_f-1,_f+1),_o,(INDEX({G},INT(MOD(_m,1E6)/1000),MOD(_m,1000))<>"#"){seen},IF(SUM(_o)=0,0,EXPAND(UNIQUE(FILTER(_m,_o,0),TRUE),1,{W},0))))')
# Moves from robot (row) to shelter (column); 0 means not connected
d = b.sheet('Moves')
b.fill(d, 1, SRC, 1, K, lambda r, c: f'=IF(Pieces!B{r+1}=0,0,LET(_t,SUMPRODUCT((Pieces!E$2:E${SRC+1}=Pieces!B{r+1})*(Pieces!F$2:F${SRC+1}={c})*Pieces!D$2:D${SRC+1}),IF(_t=0,0,SUMPRODUCT((Search!A$1:{L(W)}${STEPS}={r}*1E6+_t)*(ROW(Search!A$1:A${STEPS})-1)))))')
# Cheapest assignment: Best(mask) = fewest moves for the first popcount(mask) robots of a region to fill shelter set mask
a = b.sheet('Best')
a['A1'], a['B1'] = 'shelter set', 'robots'
b.fill(a, 1, 1, 3, REG+2, lambda _, c: f'=IFERROR(MATCH({c-2},Pieces!B2:B{SRC+1},0),0)')  # first robot of each region
b.fill(a, 2, 2**K+1, 1, 1, lambda r, _: f'={r-2}')
b.fill(a, 2, 2**K+1, 2, 2, lambda r, _: f'={bin(r-2).count("1")}')
INF = 1e9
def best(r, c):
    x, m = L(c), r-2
    if m == 0: return '=0'
    row = f'{x}$1+$B{r}-1'
    return f'=IF(OR({x}$1=0,INDEX(Pieces!$C$2:$C${SRC+1},{row})<>$B{r}),{INF:.0f},MIN(' + ','.join(
        f'{x}{(m^(1<<j))+2}+LET(_d,INDEX(Moves!${L(j+1)}$1:${L(j+1)}${SRC},{row}),IF(_d=0,{INF:.0f},_d))' for j in range(K) if m >> j & 1) + '))'
b.fill(a, 2, 2**K+1, 3, REG+2, best)
t = b.sheet('Regions')
t.append(['region', 'robots', 'fewest moves'])
for i in range(1, REG+1):
    t.append([i, f'=COUNTIF(Pieces!B2:B{SRC+1},{i})', f'=IF(B{i+1}=0,1,INDEX(Best!{L(i+2)}2:{L(i+2)}{2**K+1},2^B{i+1}))'])
b.answer(1, f'=IF(SUM(Search!A{STEPS}:{L(W)}{STEPS})>0,"needs more steps",PRODUCT(Regions!C2:C{REG+1}))')
b.save()
