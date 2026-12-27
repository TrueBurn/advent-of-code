import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
B = 10  # button slots; an empty slot leaves the display alone
bt = b.sheet('Buttons')
b.fill(bt, 1, B, 1, 1, lambda r, _: f'=SUBSTITUTE(SUBSTITUTE(TRIM(MID(SUBSTITUTE(Input!A$1," ",REPT(" ",99)),{(r-1)*99+1},99)),"[",""),"]","")')
b.fill(bt, 1, B, 2, 2, lambda r, _: f'=IF(A{r}="","",IF(OR(A{r}="oct",A{r}="bksp"),A{r},IF(LEFT(A{r})="*","mul",IF(LEFT(A{r})="/","div",IF(ISNUMBER(FIND("->",A{r})),"rep","app")))))')
b.fill(bt, 1, B, 3, 3, lambda r, _: f'=IF(B{r}="rep",LEFT(A{r},FIND("->",A{r})-1),IF(OR(B{r}="mul",B{r}="div"),VALUE(MID(A{r},2,99)),A{r}))')
b.fill(bt, 1, B, 4, 4, lambda r, _: f'=IF(B{r}="rep",MID(A{r},FIND("->",A{r})+2,99),"")')
s = b.sheet('States')
s.append(['displayed value', 'one row per button sequence; level k+1 lists every child of level k in order'])
s['A2'] = 0
def press(prev, i):
    k, x, y = (f'Buttons!{c}${i}' for c in 'BCD')
    return (f'=IF({k}="",{prev},IF({k}="oct",VALUE(BASE({prev},8)),IF({k}="bksp",INT({prev}/10),IF({k}="mul",{prev}*{x},'
            f'IF({k}="div",INT({prev}/{x}),IF({k}="rep",VALUE(SUBSTITUTE({prev}&"",{x},{y})),VALUE({prev}&{x})))))))')
last = 1 + 1 + B + B**2 + B**3
b.fill(s, 3, last, 1, 1, lambda r, _: press(f'A{(r-3)//B+2}', (r-3)%B+1))
b.answer(1, f'=SUM(UNIQUE(States!A2:A{last}))', True)
# Part 2: Next holds each button's result for every value 0-9999; Reach spreads from 0 one press per column
t, q = b.sheet('Next'), b.sheet('Reach')
M, ROUNDS = 10000, 60
b.fill(t, 1, M, 1, 1, lambda r, _: f'={r-1}')
b.fill(t, 1, M, 2, B+1, lambda r, c: f'=LET(_v,{press(f"$A{r}", c-1)[1:]},IF(_v>9999,$A{r},_v))')
q['A1'] = 1
for r in range(2, M+1): q.cell(r, 1, 0)
for c in range(2, ROUNDS+1):
    pc = L(c-1)
    b.arr(q, f'{L(c)}1:{L(c)}{M}', f'=IF({pc}1:{pc}{M}+FREQUENCY(IF({pc}1:{pc}{M}>0,Next!$B$1:${L(B+1)}${M},-1),Next!$A$1:$A${M})>0,1,0)')
z, y = L(ROUNDS), L(ROUNDS-1)
b.answer(2, f'=IF(SUM(Reach!{z}1:{z}{M})=SUM(Reach!{y}1:{y}{M}),SUMPRODUCT(Reach!{z}1:{z}{M}*Next!A1:A{M}),"needs more rounds")')
b.save()
