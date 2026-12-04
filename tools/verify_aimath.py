"""인공지능 수학 질문 은행의 수학 값 검산."""
import math
from fractions import Fraction as F
from itertools import product

import sympy as sp

ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


a, x, h = sp.symbols('a x h', real=True)
IN = [(0, 0), (0, 1), (1, 0), (1, 1)]


def perc(w1, w2, b):
    return [1 if w1 * p + w2 * q + b >= 0 else 0 for p, q in IN]


# ---------- (1) 인공지능과 빅데이터 ----------
chk('01-01 A1 2*1+3*0-1=1 -> 1', 2 * 1 + 3 * 0 - 1 == 1 and perc(2, 3, -1)[2] == 1)
chk('01-01 B1 s values', [p + q - 1.5 for p, q in IN] == [-1.5, -0.5, -0.5, 0.5])
chk('01-01 B1 AND, b=-0.5 OR', perc(1, 1, -1.5) == [0, 0, 0, 1] and perc(1, 1, -0.5) == [0, 1, 1, 1])
chk('01-01 B2 w1=3 -> output = x1', perc(3, 1, -1.5) == [p for p, q in IN])
chk('01-01 basic (1,1) s=0.5 -> 1', 1 + 1 - 1.5 == 0.5 and perc(1, 1, -1.5)[3] == 1)
XOR = [p ^ q for p, q in IN]
chk('01-02 AND/OR lines', perc(1, 1, -1.5) == [p & q for p, q in IN] and perc(1, 1, -0.5) == [p | q for p, q in IN])
# XOR: no line w1 x1 + w2 x2 + b >= 0 separates (grid search over many lines)
grid = [i / 4 for i in range(-12, 13)]
chk('01-02 XOR not separable (grid)', all(perc(w1, w2, b) != XOR for w1, w2, b in product(grid, grid, grid)))
chk('01-02 XOR diagonals cross at (0.5,0.5)', (0 + 1) / 2 == (1 + 0) / 2 == 0.5)
ml = [(o & (1 - n)) for o, n in zip(perc(1, 1, -0.5), perc(1, 1, -1.5))]
chk('01-02 B2 multilayer = XOR', ml == XOR)
chk('01-02 B3 x1 alone separable by x1=0.5', perc(1, 0, -0.5) == [p for p, q in IN])
chk('01-02 basic (1,0): AND 0, OR 1', perc(1, 1, -1.5)[2] == 0 and perc(1, 1, -0.5)[2] == 1)

# ---------- (2) 텍스트 데이터 처리 ----------
docs = ['이 영화 정말 재미있다 정말', '이 영화 지루하다', '이 영화 배우 연기 재미있다']
order = ['영화', '정말', '재미있다', '지루하다', '배우', '연기']
toks = [[w for w in d.split() if w != '이'] for d in docs]
tf = [[t.count(w) for w in order] for t in toks]
chk('02-01 A1 set size 3', len(set('고양이 강아지 고양이 토끼'.split())) == 3)
chk('02-01 B1 TF vectors', tf == [[1, 2, 1, 0, 0, 0], [1, 0, 0, 1, 0, 0], [1, 0, 1, 0, 1, 1]])
chk('02-01 B2 same bag', sorted(['사람', '개', '물었다']) == sorted(['개', '사람', '물었다']))
r = '정말 정말 지루하다 영화'.split()
chk('02-01 B3 (1,2,0,1)', [r.count(w) for w in ['영화', '정말', '재미있다', '지루하다']] == [1, 2, 0, 1])
chk('02-01 basic (2,1,0)', [('사과 배 사과'.split()).count(w) for w in ['사과', '배', '귤']] == [2, 1, 0])
df = [sum(1 for t in toks if w in t) for w in order]
chk('02-02 DF', df == [3, 1, 2, 1, 1, 1])
tfidf = [[F(c, d) for c, d in zip(row, df)] for row in tf]
chk('02-02 TF-IDF doc1', tfidf[0] == [F(1, 3), 2, F(1, 2), 0, 0, 0])
chk('02-02 TF-IDF doc2/3 max', max(tfidf[1]) == 1 and tfidf[1][3] == 1 and tfidf[2][4] == tfidf[2][5] == 1 and max(tfidf[2]) == 1)
chk('02-02 B3 A 2, B 0.4', F(2, 1) == 2 and F(2, 5) == F(4, 10))
chk('02-02 basic DF 3, IDF 1/3', F(1, 3) == 1 / F(3))
A, B, C = sp.Matrix([1, 1, 0]), sp.Matrix([3, 1, 0]), sp.Matrix([1, 0, 1])
chk('02-03 A1 distance 5', sp.sqrt((4 - 1) ** 2 + (6 - 2) ** 2) == 5)
chk('02-03 A2 |A-B|=2, |A-C|=sqrt2', (A - B).norm() == 2 and (A - C).norm() == sp.sqrt(2))
cosAB = (A.dot(B) / (A.norm() * B.norm()))
cosAC = (A.dot(C) / (A.norm() * C.norm()))
chk('02-03 B1 cos 0.894, 0.5', abs(float(cosAB) - 0.894) < 5e-4 and cosAC == sp.Rational(1, 2))
chk('02-03 fig angle 60 deg, C drawn at 105 deg', abs(math.degrees(math.acos(0.5)) - 60) < 1e-9
    and abs(math.sqrt(2) * math.cos(math.radians(105)) + 0.366) < 1e-3 and abs(math.sqrt(2) * math.sin(math.radians(105)) - 1.366) < 1e-3
    and abs(math.degrees(math.atan2(1, 3)) - 18.43) < 0.01 and abs(45 - 18.43 - math.degrees(math.acos(float(cosAB)))) < 0.01)
s1, s2, s3 = set(toks[0]), set(toks[1]), set(toks[2])
chk('02-03 B2 jaccard 1/4, 2/5', F(len(s1 & s2), len(s1 | s2)) == F(1, 4) and F(len(s1 & s3), len(s1 | s3)) == F(2, 5))
JA, JB = {'영화', '배우', '재미'}, {'영화', '재미', '음악', '감독'}
chk('02-03 B3 jaccard 2/5; distractors 2/7, 2/3, 3/5', F(len(JA & JB), len(JA | JB)) == F(2, 5)
    and F(2, len(JA) + len(JB)) == F(2, 7) and F(2, len(JA)) == F(2, 3) and F(len(JA), len(JA | JB)) == F(3, 5))
sc = {'재미있다': 1, '좋다': 1, '지루하다': -1, '별로': -1}
chk('02-03 C1 score -1', sum(sc.get(w, 0) for w in '배우는 좋다 그런데 내용은 지루하다 정말 지루하다'.split()) == -1)
chk('02-03 basic sqrt2', sp.Matrix([1, 0]).dot(sp.Matrix([1, 0])) == 1 and (sp.Matrix([1, 0]) - sp.Matrix([0, 1])).norm() == sp.sqrt(2))

# ---------- (3) 이미지 데이터 처리 ----------
T = sp.Matrix([[1, 1, 1, 1, 1]] + [[0, 0, 1, 0, 0]] * 4)
chk('03-01 B1 T: (1,3)=1, (4,1)=0', T[0, 2] == 1 and T[3, 0] == 0)
chk('03-01 B1 grayscale: black->0, white->255', (sp.ones(5, 5) - T) * 255 == sp.Matrix(5, 5, lambda i, j: 0 if T[i, j] else 255))
R, G, Bm = [[255, 0], [255, 255]], [[0, 0], [255, 255]], [[0, 255], [0, 255]]
cols = {(255, 0, 0): '빨강', (0, 0, 255): '파랑', (255, 255, 0): '노랑', (255, 255, 255): '흰색'}
chk('03-01 B2 colours', [cols[(R[i][j], G[i][j], Bm[i][j])] for i in range(2) for j in range(2)] == ['빨강', '파랑', '노랑', '흰색'])
M = [[0, 128], [255, 64]]
chk('03-01 B3 brightest (2,1); (1,2)=128; (2,2)=64 not 0', max((M[i][j], (i + 1, j + 1)) for i in range(2) for j in range(2))[1] == (2, 1)
    and M[0][1] == 128 and M[1][1] == 64)
chk('03-01 A1 2x3, (2,3)=6', sp.Matrix([[1, 2, 3], [4, 5, 6]]).shape == (2, 3) and sp.Matrix([[1, 2, 3], [4, 5, 6]])[1, 2] == 6)
clip = lambda m: m.applyfunc(lambda v: min(255, max(0, v)))
Am = sp.Matrix([[100, 50], [200, 0]])
chk('03-02 A1 +30, *2', Am + 30 * sp.ones(2, 2) == sp.Matrix([[130, 80], [230, 30]]) and 2 * Am == sp.Matrix([[200, 100], [400, 0]]))
chk('03-02 A2 clip 400->255', clip(2 * Am) == sp.Matrix([[200, 100], [255, 0]]))
chk('03-02 B1 +50, 255-A, 1.5A', Am + 50 * sp.ones(2, 2) == sp.Matrix([[150, 100], [250, 50]])
    and 255 * sp.ones(2, 2) - Am == sp.Matrix([[155, 205], [55, 255]])
    and sp.Rational(3, 2) * Am == sp.Matrix([[150, 75], [300, 0]]) and clip(sp.Rational(3, 2) * Am)[1, 0] == 255)
Lm = sp.Matrix(5, 5, lambda i, j: 1 if (j == 0 or i == 4) else 0)
Gm = sp.Matrix(5, 5, lambda i, j: 1 if (i == 0 or j == 4) else 0)
chk('03-02 B2 L^T = ㄱ, diagonal kept', Lm.T == Gm and all(Lm[i, i] == Gm[i, i] for i in range(5)))
lhi = {(i, j) for i in range(5) for j in range(5) if Lm[i, j]}
chk('03-02 fig cells', lhi == {(1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (4, 3)} | {(0, 0), (4, 4)}
    and {(j, i) for i, j in lhi} == {(0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (2, 4), (3, 4)} | {(0, 0), (4, 4)})
chk('03-02 B3 transpose', sp.Matrix([[1, 2, 3], [4, 5, 6]]).T == sp.Matrix([[1, 4], [2, 5], [3, 6]]))
chk('03-02 basic negative', 255 * sp.ones(2, 2) - sp.Matrix([[0, 100], [200, 255]]) == sp.Matrix([[255, 155], [55, 0]]))


def ham(P, Q):
    return sum(1 for u, v in zip(sum(P, []), sum(Q, [])) if u != v)


one = [[0, 1, 0]] * 3
seven = [[1, 1, 1], [0, 0, 1], [0, 0, 1]]
X = [[0, 1, 1], [0, 1, 0], [0, 1, 0]]
S = [[1, 0, 0]] * 3
chk('03-03 A1 1011 vs 1001 -> 1', sum(u != v for u, v in zip('1011', '1001')) == 1)
chk('03-03 B1 d(X,1)=1, d(X,7)=5', ham(X, one) == 1 and ham(X, seven) == 5)
chk('03-03 B2 shifted 6, 6', ham(S, one) == 6 and ham(S, seven) == 6)
P1, P2 = [[1, 0, 1], [0, 1, 1]], [[1, 1, 1], [0, 1, 0]]
chk('03-03 B3 2; same 4; total 6', ham(P1, P2) == 2 and 6 - ham(P1, P2) == 4)
chk('03-03 basic 0110 vs 0011 -> 2', sum(u != v for u, v in zip('0110', '0011')) == 2)

# ---------- (4) 예측과 최적화 ----------
chk('04-01 A1 98/600', abs(98 / 600 - 0.163) < 5e-4 and abs(1 / 6 - 0.167) < 5e-4)
chk('04-01 B1 0.8, 0.133; miss 0.2', F(200, 250) == F(4, 5) and abs(100 / 750 - 0.133) < 5e-4 and F(200, 1000) == F(1, 5))
chk('04-01 table totals', 200 + 50 == 250 and 100 + 650 == 750 and 200 + 100 == 300 and 50 + 650 == 700 and 250 + 750 == 1000 and 300 + 700 == 1000)
chk('04-01 B3 0.7; distractors', F(35, 50) == F(7, 10) and F(35, 1000) == F(35, 1000) and F(15, 50) == F(3, 10) and F(50, 1000) == F(1, 20))
chk('04-01 basic 0.52', 52 / 100 == 0.52)
data = [(2, 55), (4, 62), (5, 70), (7, 74), (8, 82), (10, 88)]
err = lambda m, c: [yy - (m * xx + c) for xx, yy in data]
chk('04-02 A1 68', 4 * 5 + 48 == 68)
e1, e2 = err(4, 48), err(5, 40)
chk('04-02 B1 errors', e1 == [-1, -2, 2, -2, 2, 0] and e2 == [5, 2, 5, -1, 2, -2])
chk('04-02 B1 |e| 9/17, e^2 17/63', sum(map(abs, e1)) == 9 and sum(v * v for v in e1) == 17 and sum(map(abs, e2)) == 17 and sum(v * v for v in e2) == 63)
e72 = [yy - 72 for xx, yy in data]
chk('04-02 B2 y=72 errors, both sums -1', e72 == [-17, -10, -2, 2, 10, 16] and sum(e72) == -1 and sum(e1) == -1)
n = len(data)
mx, my = F(sum(d[0] for d in data), n), F(sum(d[1] for d in data), n)
sxy = sum((d[0] - mx) * (d[1] - my) for d in data)
sxx = sum((d[0] - mx) ** 2 for d in data)
m_ls = sxy / sxx
c_ls = my - m_ls * mx
chk('04-02 B2 LS line 4.19x+46.7, pred(6)~72', abs(float(m_ls) - 4.19) < 5e-3 and abs(float(c_ls) - 46.7) < 5e-2 and round(float(m_ls * 6 + c_ls)) == 72)
chk('04-02 LS SSE < 17', sum((d[1] - m_ls * d[0] - c_ls) ** 2 for d in data) < 17)
chk('04-02 B3 error 2', 70 - (4 * 5 + 48) == 2)
chk('04-02 C2 x=30 -> ~172', abs(4.19 * 30 + 46.7 - 172) < 1 and abs(float(m_ls * 30 + c_ls) - 172) < 1)
chk('04-02 basic 20', 2 * 5 + 10 == 20)
L = (3 - a) ** 2 + (4 - 2 * a) ** 2 + (8 - 3 * a) ** 2
chk('04-03 A1 min 5 at 3', sp.solve(sp.diff(2 * (x - 3) ** 2 + 5, x), x) == [3])
chk('04-03 A2 L(2)=L(3)=5; errors', L.subs(a, 2) == 5 and L.subs(a, 3) == 5 and [3 - 2, 4 - 4, 8 - 6] == [1, 0, 2] and [3 - 3, 4 - 6, 8 - 9] == [0, -2, -1])
chk('04-03 B1 expand, square form', sp.expand(L) == 14 * a ** 2 - 70 * a + 89 and sp.expand(14 * (a - sp.Rational(5, 2)) ** 2 + sp.Rational(3, 2) - L) == 0)
chk('04-03 B1 min 1.5 at 2.5', sp.solve(sp.diff(L, a), a) == [sp.Rational(5, 2)] and L.subs(a, sp.Rational(5, 2)) == sp.Rational(3, 2))
chk('04-03 ladder l2', sp.expand((3 - a) ** 2) == a ** 2 - 6 * a + 9 and sp.expand((4 - 2 * a) ** 2) == 4 * a ** 2 - 16 * a + 16)
chk('04-03 B2 sums 0, squares 18 / 0.02', 3 - 3 == 0 and abs(0.1 - 0.1) < 1e-12 and 9 + 9 == 18 and abs(0.01 + 0.01 - 0.02) < 1e-12)
chk('04-03 B3 y=3x', sp.solve(sp.diff(2 * (a - 3) ** 2 + 5, a), a) == [3])
chk('04-03 basic 2', (3 - 2) ** 2 + (3 - 4) ** 2 == 2)
dL = sp.diff(L, a)
chk("04-04 L'(a)=28a-70", sp.expand(dL) == 28 * a - 70)
chk('04-04 A1 (1+h)^2-1)/h -> 2', sp.simplify(((1 + h) ** 2 - 1) / h) == h + 2 and sp.limit(((1 + h) ** 2 - 1) / h, h, 0) == 2)


def gd(eta, steps, a0=F(0)):
    out = [a0]
    for _ in range(steps):
        out.append(out[-1] - eta * (28 * out[-1] - 70))
    return out


g = gd(F(2, 100), 3)
chk('04-04 B1 a1=1.4, a2=2.016, a3=2.28704', g[1] == F(7, 5) and g[2] == F(2016, 1000) and g[3] == F(228704, 100000))
chk("04-04 B1 L'(1.4)=-30.8, L'(2.016)=-13.552", 28 * F(7, 5) - 70 == F(-308, 10) and 28 * F(2016, 1000) - 70 == F(-13552, 1000))
chk('04-04 closed form 2.5-2.5*0.44^n', all(gd(F(2, 100), k)[-1] == F(5, 2) - F(5, 2) * F(44, 100) ** k for k in range(7)))
g6, g8 = gd(F(6, 100), 6), gd(F(8, 100), 3)
chk('04-04 B2 eta .06: 4.2, 1.344; .08: 5.6, -1.344', g6[1] == F(21, 5) and g6[2] == F(1344, 1000) and g8[1] == F(28, 5) and g8[2] == F(-1344, 1000))
chk('04-04 B2 factors -0.68, -1.24', 1 - 28 * F(6, 100) == F(-68, 100) and 1 - 28 * F(8, 100) == F(-124, 100))
Lf = lambda v: 14 * (v - 2.5) ** 2 + 1.5
fig6 = [(0, 89), (4.2, 41.96), (1.344, 20.21), (3.286, 10.15), (1.965, 5.5), (2.863, 3.35), (2.253, 2.36)]
fig8 = [(0, 89), (5.6, 136.04), (-1.344, 208.37), (7.267, 319.58)]
chk('04-04 F2 points', all(abs(float(g6[i]) - p) < 1e-3 and abs(Lf(float(g6[i])) - q) < 1e-2 for i, (p, q) in enumerate(fig6))
    and all(abs(float(g8[i]) - p) < 1e-3 and abs(Lf(float(g8[i])) - q) < 1e-2 for i, (p, q) in enumerate(fig8)))
fig1 = [(0, 89), (1.4, 18.44), (2.016, 4.78), (2.287, 2.135)]
chk('04-04 F1 points', all(abs(float(g[i]) - p) < 1e-3 and abs(Lf(float(g[i])) - q) < 1e-2 for i, (p, q) in enumerate(fig1)))
chk('04-04 B3 3.8; distractors 6.2, 4.9, 2', 5 - 0.1 * (4 * 5 - 8) == 3.8 and 5 + 0.1 * 12 == 6.2 and abs(5 - 0.1 - 4.9) < 1e-12 and sp.solve(4 * a - 8, a) == [2])
chk("04-04 basic L'(5)=4>0", 2 * 5 - 6 == 4)

# ---------- (5) 인공지능과 수학 탐구 ----------
chk('05-01 basic 15/20=0.75', 15 / 20 == 0.75)
chk('05-01 B2 dates 13 Aug -> 17 Aug 2020 (Monday)', __import__('datetime').date(2020, 8, 17).weekday() == 0
    and __import__('datetime').date(2020, 8, 13).weekday() == 3)

bad = [nm for nm, v in ok if not v]
print(f'검산 {len(ok)}개 중 통과 {len(ok) - len(bad)}개')
for nm in bad:
    print('FAIL', nm)
