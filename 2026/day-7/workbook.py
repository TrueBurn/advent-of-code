import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
p = b.sheet('Places')
p.append(['name', 'description', 'kind', 'ref 1', 'ref 2', 'numbers', 'dx', 'dy', 'row 1', 'row 2', 'x', 'y'])
E = n + 1
cols = [
 lambda r: f'=LEFT(Input!A{r-1},FIND(" is ",Input!A{r-1})-1)',
 lambda r: f'=MID(Input!A{r-1},FIND(" is ",Input!A{r-1})+4,99)',
 lambda r: f'=IF(LEFT(B{r},3)="at ","at",IF(LEFT(B{r},8)="between ","mid","from"))',
 lambda r: f'=IF(C{r}="at","",IF(C{r}="mid",MID(B{r},9,FIND(" and ",B{r})-9),MID(B{r},FIND(" from ",B{r})+6,99)))',
 lambda r: f'=IF(C{r}="mid",MID(B{r},FIND(" and ",B{r})+5,99),D{r})',
 lambda r: f'=IF(C{r}="at",MID(B{r},4,99),IF(C{r}="mid","0,0",LEFT(B{r},FIND(" ",B{r})-1)))',
 lambda r: f'=VALUE(LEFT(F{r},FIND(",",F{r})-1))',
 lambda r: f'=VALUE(MID(F{r},FIND(",",F{r})+1,99))',
 lambda r: f'=IF(D{r}="",0,MATCH(D{r},A$2:A${E},0))',
 lambda r: f'=IF(E{r}="",0,MATCH(E{r},A$2:A${E},0))',
 lambda r: f'=G{r}+IF(I{r}=0,0,(INDEX(K$2:K${E},I{r})+INDEX(K$2:K${E},J{r}))/2)',
 lambda r: f'=H{r}+IF(I{r}=0,0,(INDEX(L$2:L${E},I{r})+INDEX(L$2:L${E},J{r}))/2)']
b.fill(p, 2, E, 1, 12, lambda r, c: cols[c-1](r))
b.answer(1, f'=INDEX(Places!K2:K{E},MATCH("SHOVEL",Places!A2:A{E},0))&","&INDEX(Places!L2:L{E},MATCH("SHOVEL",Places!A2:A{E},0))')
# Part 2: X is only fixed by the instructions taken together, so solve them as linear equations
# (at: Z=a, from: Z-P=d, between: 2Z-P-Q=0). Least squares through M=(A*A'+eps*I)^-1; "fixed" is 1 when the name is determined.
q, m, t = b.sheet('Equations'), b.sheet('Inverse'), b.sheet('Solved')
q.append(['Z', 'P', 'Q', 'coef Z', 'coef P', 'coef Q', 'x', 'y', 'w x', 'w y', 'better w x', 'better w y'])
b.fill(q, 2, E, 1, 8, lambda r, c: [
  f'=Places!A{r}', f'=IF(Places!D{r}="","(none)",Places!D{r})', f'=IF(Places!C{r}="mid",Places!E{r},"(none)")',
  f'=IF(Places!C{r}="mid",2,1)', f'=IF(Places!C{r}="at",0,-1)', f'=IF(Places!C{r}="mid",-1,0)', f'=Places!G{r}', f'=Places!H{r}'][c-1])
R = lambda c: f'Equations!${c}$2:${c}${E}'
gram = '+'.join(f'({R(i)}=TRANSPOSE({R(j)}))*{R(ci)}*TRANSPOSE({R(cj)})' for i, ci in zip('ABC', 'DEF') for j, cj in zip('ABC', 'DEF'))
eps = '1E-9'
b.arr(m, f'A1:{L(n)}{n}', f'=MINVERSE({gram}+MUNIT({n})*{eps})')
MM = f'Inverse!$A$1:${L(n)}${n}'
b.arr(q, f'I2:J{E}', f'=MMULT({MM},G2:H{E})')
b.arr(q, f'K2:L{E}', f'=I2:J{E}+{eps}*MMULT({MM},I2:J{E})')
t.append(['name', 'x', 'y', 'fixed'])
for r, name in enumerate(['SHOVEL', 'X'], 2):
    a = f'(({R("A")}=A{r})*{R("D")}+({R("B")}=A{r})*{R("E")}+({R("C")}=A{r})*{R("F")})'
    t.append([name, f'=SUMPRODUCT({a}*{R("K")})', f'=SUMPRODUCT({a}*{R("L")})'])
    b.arr(t, f'D{r}', f'=SUM(TRANSPOSE({a})*MMULT(TRANSPOSE({a}),{MM}))')
b.answer(2, '=IF(ABS(Solved!D3-1)<0.001,ROUND(Solved!B3,1)&","&ROUND(Solved!C3,1),"X not fixed")')
b.save()
