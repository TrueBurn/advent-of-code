import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
c = b.sheet('Calc')
c.append(['ID', 'count*1e5+ID, at first occurrence only'])
b.fill(c, 2, n+1, 1, 1, lambda r, _: f'=VALUE(Input!A{r-1})')
b.fill(c, 2, n+1, 2, 2, lambda r, _: f'=IF(COUNTIF(A$2:A{r},A{r})=1,COUNTIF(A$2:A${n+1},A{r})*1E5+A{r},"")')
for part, pick in ((1, 'LARGE'), (2, 'SMALL')):
    b.answer(part, '=' + '*'.join(f'MOD({pick}(Calc!B2:B{n+1},{k}),1E5)' for k in (1, 2, 3)))
b.save()
