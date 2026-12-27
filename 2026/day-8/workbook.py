import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
p = b.sheet('Params')
for r, (k, t) in enumerate([('Seed', 'Seed: '), ('Start', 'Password start: '), ('Length', 'Password length: ')], 1):
    p.append([k, f'=MID(Input!A{r},{len(t)+1},99)'])
p['B2'], p['B3'] = '=VALUE(MID(Input!A2,17,99))', '=VALUE(MID(Input!A3,18,99))'
p.append(['Seed length', '=LEN(B1)'])
p.append(['Part 2 offset', 1e14])
# Trace: letter at P was copied in step N from position 2N-j; walk back until inside the seed
STEPS, W = 60, 100
def back(r, c):
    q = f'{L(c-1)}{r}'
    return (f'=IF({q}<=Params!$B$4,{q},LET(_o,{q}-Params!$B$4,_g,INT((SQRT(8*_o+1)-1)/2),_n,_g+(_g*(_g+1)/2<_o),2*_n-(_o-_n*(_n-1)/2)))')
for part in (1, 2):
    t = b.sheet(f'Trace{part}')
    b.fill(t, 1, W, 1, 1, lambda r, _: f'=IF({r}>Params!$B$3,1,Params!$B$2+{r-1}' + ('+Params!$B$5)' if part == 2 else ')'))
    b.fill(t, 1, W, 2, STEPS, back)
    b.fill(t, 1, W, STEPS+1, STEPS+1, lambda r, _: f'=IF({r}>Params!$B$3,"",MID(Params!$B$1,{L(STEPS)}{r},1))')
    b.answer(part, f'=CONCAT(Trace{part}!{L(STEPS+1)}1:{L(STEPS+1)}{W})')
b.save()
