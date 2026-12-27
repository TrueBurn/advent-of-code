import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
p = b.sheet('Program')
p.append(['instruction', 'adds?', 'X', 'condition', 'Y', 'acc'])
p['F1'] = 2026
cols = [
 lambda r: f'=IFERROR(LEFT(Input!A{r-1},FIND(" if ",Input!A{r-1})-1),Input!A{r-1})',
 lambda r: f'=LEFT(A{r},11)="acc = acc +"',
 lambda r: f'=VALUE(IF(B{r},MID(A{r},13,99),MID(A{r},7,LEN(A{r})-12)))',
 lambda r: f'=IFERROR(MID(Input!A{r-1},FIND(" if ",Input!A{r-1})+8,1),"")',
 lambda r: f'=IF(D{r}="",0,VALUE(MID(Input!A{r-1},FIND(" if ",Input!A{r-1})+10,99)))',
 lambda r: f'=IF(OR(D{r}="",AND(D{r}="<",F{r-1}<E{r}),AND(D{r}=">",F{r-1}>E{r})),IF(B{r},F{r-1}+C{r},C{r}-F{r-1}),F{r-1})']
b.fill(p, 2, n+1, 1, 6, lambda r, c: cols[c-1](r))
b.answer(1, f'=Program!F{n+1}')
# Part 2: push the function "how many start values are now at v" (1 everywhere) through the program.
# It is a step function kept as events: at position Pos the count changes by Step. A condition cuts it
# at one boundary, which adds two events; every other event is either left alone or moved.
c, q, d = b.sheet('Cut'), b.sheet('Pos'), b.sheet('Step')
c.append(['boundary', 'count just below boundary', 'low side moves', 'high side moves'])
q['A1'], q['B1'], d['A1'], d['B1'] = -4e15, 4e15, 1, -1
b.fill(c, 2, n+1, 1, 4, lambda r, k: [
  f'=IF(Program!D{r}=">",Program!E{r}+1,Program!E{r})',
  f'=IF(Program!D{r}="",0,SUMPRODUCT((Pos!A{r-1}:{L(2*r-2)}{r-1}<A{r})*Step!A{r-1}:{L(2*r-2)}{r-1}))',
  f'=Program!D{r}<>">"', f'=Program!D{r}<>"<"'][k-1])
def pos(r, k):
    if k <= 2*r-2: p, mv = f'{L(k)}{r-1}', f'IF({L(k)}{r-1}<Cut!$A{r},Cut!$C{r},Cut!$D{r})'
    else: p, mv = f'Cut!$A{r}', f'Cut!${"CD"[k%2==0]}{r}'
    return f'=IF({mv},IF(Program!$B{r},{p}+Program!$C{r},Program!$C{r}-{p}+1),{p})'
def step(r, k):
    if k <= 2*r-2: p, mv = f'{L(k)}{r-1}', f'IF(Pos!{L(k)}{r-1}<Cut!$A{r},Cut!$C{r},Cut!$D{r})'
    else: p, mv = f'{"-+"[k%2==0]}Cut!$B{r}', f'Cut!${"CD"[k%2==0]}{r}'
    return f'=IF(AND({mv},NOT(Program!$B{r})),-({p}),{p})'
for r in range(2, n+2):
    b.fill(q, r, r, 1, 2*r, pos)
    b.fill(d, r, r, 1, 2*r, step)
z = f'{L(2*n+2)}{n+1}'
b.answer(2, f'=SUMPRODUCT((Pos!A{n+1}:{z}<=2026)*Step!A{n+1}:{z})')
b.save()
