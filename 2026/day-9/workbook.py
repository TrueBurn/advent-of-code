import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
w = b.w
N = n*w
t = b.sheet('Tiles')
b.fill(t, 1, n, 1, w, lambda r, c: f'=MID(Input!$A{r},{c},1)')
TT = f'Tiles!A1:{L(w)}{n}'
# Edge sheets hold n rows of H (edge left of each tile, plus the right border), then n+1 rows of V (edge above
# each tile, plus the bottom border). 1 = trace, 0 = no trace, 10 = unknown.
def matrices(s): return f"_h,{s}!A1:{L(w+1)}{n},_v,{s}!A{n+1}:{L(w)}{2*n+1}"
OUT = f'A1:{L(w+1)}{2*n+1}'
JOIN = f'VSTACK(_h,HSTACK(_v,SEQUENCE({n+1},1,0,0)))'
row, col = f'SEQUENCE(1,{w},0,0)', f'SEQUENCE({n},1,0,0)'
def has(k): return 'IF(' + TT + '=".",10,IF(' + '+'.join(f'({TT}="{x}")' for x in k) + '>0,1,0))'
lo = lambda a, z: f'IF({a}<{z},{a},{z})'
e = b.sheet('Start')
b.arr(e, OUT, f'=LET(_a,HSTACK({has("-FL")},{col}),_b,HSTACK({col},{has("-FL")}),_c,HSTACK({has("-7J")},{col}),'
              f'_d,VSTACK({row},{has("|F7")}),_e,VSTACK({has("|LJ")},{row}),_h,{lo("_b","_c")},_v,{lo("_d","_e")},{JOIN})')
# Local rule: a tile has exactly two edges. Its edge total says what its unknown edges must be:
# 12 or 22 = two in use, so 0; 11 or 20 = two ruled out, so 1; otherwise still unknown.
def local(rounds, h='_h', v='_v'):
    s = ''
    for k in range(rounds):
        T, D, H, V = (f'_{x}_{k}' for x in 'tdhv')
        s += (f',{T},DROP({h},0,-1)+DROP({h},0,1)+DROP({v},-1)+DROP({v},1),{D},10-10*(({T}=12)+({T}=22))-9*(({T}=11)+({T}=20))'
              f',{H},IF({h}<10,{h},{lo(f"HSTACK({col}+10,{D})", f"HSTACK({D},{col}+10)")})'
              f',{V},IF({v}<10,{v},{lo(f"VSTACK({row}+10,{D})", f"VSTACK({D},{row}+10)")})')
        h, v = H, V
    return s, h, v
def join(h, v): return f'VSTACK({h},HSTACK({v},SEQUENCE({n+1},1,0,0)))'
prev = 'Start'
for k in range(1, 5):
    e = b.sheet(f'Local{k}')
    b.arr(e, OUT, f'=LET({matrices(prev)}{(q := local(20))[0]},{join(*q[1:])})')
    prev = f'Local{k}'
def score(s):
    h, v = (lambda r, c: f'{s}!{L(c)}{r}'), (lambda r, c: f'{s}!{L(c)}{n+r}')
    hh = lambda c: f'{s}!{L(c)}1:{L(c+w-1)}{n}'
    vv = lambda r: f'{s}!A{n+r}:{L(w)}{2*n+r-1}'
    c = f'{vv(1)}*8+{vv(2)}*4+{hh(1)}*2+{hh(2)}'
    # a tile with an unknown edge has a total of 10 or more
    return (f'=SUMPRODUCT((({hh(1)}+{hh(2)}+{vv(1)}+{vv(2)})<10)*((({c})=12)*2+(({c})=3)*3+(({c})=5)*5+(({c})=6)*7+(({c})=9)*11+(({c})=10)*13)'
            f'*(ROW({hh(1)})+1000*(COLUMN({hh(1)})-1)))')
unk = lambda s: f'COUNTIF({s}!{OUT},10)'
b.answer(1, f'=IF({unk("Local4")}={unk("Local3")},{score("Local4")[1:]},"needs more rounds")')
# Part 2: an unknown edge between the two ends of one trace segment would close a loop too early, so it is 0.
# Half-edge states (direction*N + tile) are followed to the segment's far end by pointer doubling.
PHASES = 8
def phase():
    go = {'r': '(_i+1)', 'l': f'({N}+_i-1)', 'd': f'({2*N}+_i+{w})', 'u': f'({3*N}+_i-{w})'}
    side = {'r': '_r_', 'l': '_l_', 'd': '_d_', 'u': '_u_'}
    pick = lambda order, end: ''.join(f'IF({side[k]}=1,{go[k]},' for k in order) + end + ')'*len(order)
    s = f',_i,SEQUENCE({n},{w}),_l_,DROP(_h,0,-1),_r_,DROP(_h,0,1),_u_,DROP(_v,-1),_d_,DROP(_v,1)'
    s += f',_n_0,TOCOL(VSTACK({pick("rud","_i")},{pick("lud",f"{N}+_i")},{pick("dlr",f"{2*N}+_i")},{pick("ulr",f"{3*N}+_i")}))'
    k = 0
    while 2**k < N:
        s += f',_n_{k+1},INDEX(_n_{k},_n_{k})'
        k += 1
    s += f',_far,((_l_=1)+(_r_=1)+(_u_=1)+(_d_=1)=1)*(MOD(INDEX(_n_{k},{pick("rldu","1")})-1,{N})+1)'
    s += f',_hh,IF((_h=10)*HSTACK({col},(_far=_i+1)*1),0,_h),_vv,IF((_v=10)*VSTACK({row},(_far=_i+{w})*1),0,_v)'
    rest, h, v = local(12, '_hh', '_vv')
    return s + rest, h, v
prev = 'Local4'
for k in range(1, PHASES+1):
    q = phase()
    b.arr(b.sheet(f'Loop{k}'), OUT, f'=LET({matrices(prev)}{q[0]},{join(*q[1:])})')
    prev = f'Loop{k}'
c = b.sheet('Unknown')
for s in ['Start'] + [f'Local{k}' for k in range(1, 5)] + [f'Loop{k}' for k in range(1, PHASES+1)]: c.append([s, '='+unk(s)])
b.answer(2, f'=IF({unk(prev)}=0,{score(prev)[1:]},"needs more phases")')
b.save()
