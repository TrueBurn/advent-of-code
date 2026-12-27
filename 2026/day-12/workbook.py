import sys; sys.path.insert(0, "..")
from workbook_lib import *
b = Book(); n = b.n
ROOMS, S = 36, b.w + 1  # room slots; S > the size of one room, so a blank row/column separates stacked rooms
BIG = 10**15
H = ROOMS*S
p = b.sheet('Params')
p.append(['room size', '=LEN(Input!A3)'])
p.append(['middle', '=(B1+1)/2'])
r_ = b.sheet('Rooms')
r_.append(['name', 'first line'])
b.fill(r_, 2, ROOMS+1, 1, 2, lambda r, c: f'=IF(LEFT(INDEX(Input!$A$1:$A${n+999},B{r}),6)="Room """,MID(INDEX(Input!$A$1:$A${n+999},B{r}),7,1),"")' if c == 1 else f'={r-2}*(2*Params!$B$1+5)+1')
# Stacked plans: room k uses rows (k-1)*S+1 .. k*S. Walls = mundane plan, Names = recursive plan as room numbers (0 = none)
m, q = b.sheet('Walls'), b.sheet('Names')
def ch(r, c, skip):
    k, i = (r-1)//S, (r-1) % S + 1
    return f'IF(OR(Rooms!$A${k+2}="",{i}>Params!$B$1),"",MID(INDEX(Input!$A$1:$A${n+999},Rooms!$B${k+2}+{i}+{skip}),{c},1))'
b.fill(m, 1, H, 1, S, lambda r, c: f'=IF({ch(r, c, "2+Params!$B$1")}=".",1,0)')
b.fill(q, 1, H, 1, S, lambda r, c: f'=LET(_x,{ch(r, c, 1)},IF(_x="",0,SUMPRODUCT(EXACT(_x,Rooms!$A$2:$A${ROOMS+1})*ROW($1:${ROOMS}))))')
# Steps0: breadth-first distances inside every mundane room, from its N, W and E doors (three blocks side by side)
s0 = b.sheet('Start0')
b.fill(s0, 1, H, 1, 3*S, lambda r, c: (lambda i, j, d: f'=IF(AND({i}={("1","Params!$B$2","Params!$B$2")[d]},{j}={("Params!$B$2","1","Params!$B$1")[d]}),0,{BIG})')((r-1) % S + 1, (c-1) % S + 1, (c-1)//S))
OUT = f'A1:{L(3*S)}{H}'
WALL = f'Walls!$A$1:${L(S)}${H}'
prev = 'Start0'
for k in range(1, 11):
    a, f_ = '_a_0', f'=LET(_a_0,{prev}!{OUT},_w,HSTACK({WALL},{WALL},{WALL}),_x,SEQUENCE({H},1,{BIG},0),_y,SEQUENCE(1,{3*S},{BIG},0)'
    for i in range(1, 11):
        f_ += (f',_b_{i},VSTACK(_y,DROP({a},-1)),_c_{i},VSTACK(DROP({a},1),_y),_d_{i},HSTACK(_x,DROP({a},0,-1)),_e_{i},HSTACK(DROP({a},0,1),_x)'
               f',_f_{i},_b_{i}-(_b_{i}-_c_{i})*(_b_{i}>_c_{i}),_g_{i},_d_{i}-(_d_{i}-_e_{i})*(_d_{i}>_e_{i}),_h_{i},_f_{i}-(_f_{i}-_g_{i})*(_f_{i}>_g_{i})+1,_a_{i},{a}-({a}-_h_{i})*_w*({a}>_h_{i})')
        a = f'_a_{i}'
    b.arr(b.sheet(f'Steps0_{k}'), OUT, f_ + f',{a})')
    prev = f'Steps0_{k}'
d = b.sheet('Doors0')
PAIRS = ['NW', 'NE', 'NS', 'WE', 'WS', 'ES']
for c, t in enumerate(PAIRS, 1): d.cell(1, c, BIG)  # row 1 stands for 'no room'
def door(k, src, dst):
    block = 'NWE'.index(src)
    i, j = {'N': ('1', 'M'), 'S': ('Z', 'M'), 'W': ('M', '1'), 'E': ('M', 'Z')}[dst]
    x = lambda t: t.replace('M', 'Params!$B$2').replace('Z', 'Params!$B$1')
    return f'=IF(Rooms!$A{k+1}="",{BIG},MIN({BIG},INDEX({prev}!$A$1:${L(3*S)}${H},{(k-1)*S}+{x(i)},{block*S}+{x(j)})))'
b.fill(d, 2, ROOMS+1, 1, 6, lambda r, c: door(r-1, *PAIRS[c-1]))
# Level k: every room name now stands for a level k-1 room, which matters only through the distances between its
# four middle doors (all other doors turn out to be dead ends). State: fewest steps to each tile's W, E, N, S door
# (four blocks of R3 rows), each block holding three sources (from the N, W and E door) and each of those all rooms.
LEVELS, CHUNKS, ROUNDS = 9, 4, 20
R3 = 3*H
SO = f'A1:{L(S)}{4*R3}'
b.arr(b.sheet('Sources'), SO, f'=LET(_p,SEQUENCE({4*R3},1,0),_b,INT(_p/{R3}),_d,INT(MOD(_p,{R3})/{H}),_i,MOD(_p,{S})+1,_c,SEQUENCE(1,{S}),_m,Params!$B$2,'
      f'IF((_b=2)*(_d=0)*(_i=1)*(_c=_m)+(_b=0)*(_d=1)*(_i=_m)*(_c=1)+(_b=1)*(_d=2)*(_i=_m)*(_c=Params!$B$1)>0,0,{BIG}))')
# elementwise minimum in plain arithmetic: IF over whole matrices is many times slower in LibreOffice
less = lambda a, z: f'(({a})-(({a})-({z}))*(({a})>({z})))'
blk = lambda a, i: f'TAKE(DROP({a},{i*R3}),{R3})' if 0 < i < 3 else f'TAKE({a},{R3})' if i == 0 else f'DROP({a},{3*R3})'
turn = lambda a: f'VSTACK(DROP({a},{2*R3}),TAKE({a},{2*R3}))'
def rounds():
    s, a = '', '_a'
    for i in range(ROUNDS):
        q, m, t, u, g, z = (f'_{x}_{i}' for x in 'qmtugz')
        s += (f',{q},VSTACK({blk(a,1)},{blk(a,0)},{blk(a,3)},{blk(a,2)}),{m},{less(turn(a)+"+_wa", turn(q)+"+_wb")},{t},{less(m, q+"+_wc")},{u},{less(a, t)}'  # through the tile
              f',{g},1+VSTACK(HSTACK(_x,DROP({blk(u,1)},0,-1)),HSTACK(DROP({blk(u,0)},0,1),_x),VSTACK(_y,DROP({blk(u,3)},-1)),VSTACK(DROP({blk(u,2)},1),_y)),{z},{less(u, g)}')  # to the next tile
        last, a = a, z
    return s, a, last
c = b.sheet('Levels')
c.append(['level', 'room T, west to east', 'still changing'])
for k in range(1, LEVELS+1):
    prev = 'Sources'
    w = b.sheet(f'Weights{k}')  # door distances of the level below for every tile, one block per door pair
    for j in range(6):
        b.arr(w, f'{L(j*S+1)}1:{L(j*S+S)}{H}', f'=INDEX(Doors{k-1}!$A$1:$F${ROOMS+1},Names!$A$1:${L(S)}${H}+1,{j+1})')
    at = {x: f'Weights{k}!{L(j*S+1)}1:{L(j*S+S)}{H}' for j, x in enumerate(PAIRS)}
    # the three kinds of turn, for the target blocks W, E, N, S
    W = ['VSTACK(' + ','.join(at[x] for x in order for _ in range(3)) + ')' for order in (('NW', 'ES', 'NW', 'ES'), ('WS', 'NE', 'NE', 'WS'), ('WE', 'WE', 'NS', 'NS'))]
    for j in range(1, CHUNKS+1):
        s_, a, last = rounds()
        head = f'=LET(_a,{prev}!{SO},_wa,{W[0]},_wb,{W[1]},_wc,{W[2]},_x,SEQUENCE({R3},1,{BIG},0),_y,SEQUENCE(1,{S},{BIG},0){s_},'
        if j < CHUNKS:
            sh = f'Level{k}_{j}'
            b.arr(b.sheet(sh), SO, head + a + ')')
            prev = sh
        else:
            def col(pair):
                d, e = 'NWE'.index(pair[0]), 'WENS'.index(pair[1])
                i, y = {'W': ('B$2', '1'), 'E': ('B$2', 'Params!$B$1'), 'S': ('B$1', 'Params!$B$2')}[pair[1]]
                return f'INDEX({a},SEQUENCE({ROOMS},1,{e*R3+d*H},{S})+Params!${i},{y})'
            b.arr(b.sheet(f'Doors{k}'), f'A1:G{ROOMS+1}', head + f'HSTACK(VSTACK(SEQUENCE(1,6,{BIG},0),HSTACK({",".join(map(col, PAIRS))})),SEQUENCE({ROOMS+1},1,SUM(({a}<>{last})*1),0)))')
    c.append([k, f'=SUMPRODUCT(EXACT(Rooms!A2:A{ROOMS+1},"T")*Doors{k}!D2:D{ROOMS+1})', f'=Doors{k}!G1'])
b.answer(1, f'=IF(SUM(Levels!C2:C{LEVELS+1})>0,"needs more rounds",Levels!B{LEVELS+1})')
b.wb['Answer']['A2'] = None
b.save()
