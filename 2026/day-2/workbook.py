import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
c = b.sheet('Calc')
c.append(['colour index', 'distance'])
c['A2'] = 0
b.fill(c, 3, b.w+2, 1, 1, lambda r, _: f'=FIND(MID(Input!A$1,{r-2},1),"roygbv")-1')
b.fill(c, 3, b.w+2, 2, 2, lambda r, _: f'=MOD(A{r}-A{r-1}-1,6)+1')
b.answer(1, f'=SUM(Calc!B3:B{b.w+2})')
# Farthest-first uses up a colour completely, then steps back to the previous colour still available
g = b.sheet('Farthest')
g.append(['colour', 'count', 'steps back from red', 'last colour used', 'distance'])
for r, k in enumerate('rvbgyo', 2):
    g.append([k, f'=LEN(Input!A1)-LEN(SUBSTITUTE(Input!A1,A{r},""))', r-2,
              0 if r == 2 else f'=IF(B{r-1}>0,C{r-1},D{r-1})', f'=IF(B{r}=0,0,6*B{r}-(C{r}-D{r}))'])
b.answer(2, '=SUM(Farthest!E2:E7)')
b.save()
