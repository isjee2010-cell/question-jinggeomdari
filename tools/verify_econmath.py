"""경제 수학 질문 은행의 수학 값 검산."""
import math
from fractions import Fraction as F

import sympy as sp

ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


x, p, q, h, P, Q = sp.symbols('x p q h P Q', real=True)

# ---------- (1) 수와 경제 ----------
chk('2000->2100 is 5%', (2100 - 2000) / 2000 * 100 == 5)
chk('3.00->2.75: 0.25%p, 8.3%', abs(3.00 - 2.75 - 0.25) < 1e-12 and abs(0.25 / 3.00 * 100 - 8.333) < 1e-3)
chk('CPI 5.1->3.6: 1.5%p, 29.4%', abs(5.1 - 3.6 - 1.5) < 1e-12 and abs(1.5 / 5.1 * 100 - 29.41) < 1e-2)
chk('CPI index 116.61 => +16.61%', abs(116.61 / 100 - 1 - 0.1661) < 1e-12)
chk('unemployment 4->5: 1%p, 25%', (5 - 4) == 1 and (5 - 4) / 4 * 100 == 25 and (5 - 4) / 5 * 100 == 20)
chk('basic 3->4 = 1%p', 4 - 3 == 1)
# 01-02
chk('50*1400, 700000/1400', 50 * 1400 == 70000 and 700000 / 1400 == 500)
chk('spread 1.75%', abs(1400 * 1.0175 - 1424.5) < 1e-9 and abs(1400 * 0.9825 - 1375.5) < 1e-9)
chk('500*1424.5, 100*1375.5', abs(500 * 1424.5 - 712250) < 1e-9 and abs(100 * 1375.5 - 137550) < 1e-9)
chk('round-trip loss 4900 = 3.5%', abs(100 * (1424.5 - 1375.5) - 4900) < 1e-9 and abs(4900 / 140000 * 100 - 3.5) < 1e-9)
chk('50% fee: 1412.25, 1387.75, loss 2450', abs(1400 + 24.5 / 2 - 1412.25) < 1e-9 and abs(1400 - 24.5 / 2 - 1387.75) < 1e-9
    and abs(100 * (1412.25 - 1387.75) - 2450) < 1e-9)
chk('3000 yen at 950/100 = 28500; distractors', 3000 * 950 / 100 == 28500 and 3000 * 950 == 2850000
    and round(3000 / 950 * 100) == 316 and 3000 * 950 / 1000 == 2850)
chk('basic 20*1400=28000', 20 * 1400 == 28000)
# 01-03 VAT and income tax (2025 귀속 기본세율, 만 원)


def tax(t):
    br = [(1400, 0.06), (5000, 0.15), (8800, 0.24), (15000, 0.35)]
    s, lo = 0.0, 0
    for hi, r in br:
        if t > lo:
            s += (min(t, hi) - lo) * r
        lo = hi
    return s


chk('VAT 20000*1.1, 11000/1.1, 5000*1.1', abs(20000 * 1.1 - 22000) < 1e-9 and abs(11000 / 1.1 - 10000) < 1e-9 and abs(5000 * 1.1 - 5500) < 1e-9)
chk('VAT is 1/11 of price', abs(11000 / 11 - 1000) < 1e-9)
chk('tax 3000 = 324', abs(tax(3000) - 324) < 1e-9 and abs(0.15 * 3000 - 126 - 324) < 1e-9)
chk('nugjin 126, 576', abs(1400 * (0.15 - 0.06) - 126) < 1e-9 and abs(126 + 5000 * (0.24 - 0.15) - 576) < 1e-9)
chk('tax 5000=624, 5100=648', abs(tax(5000) - 624) < 1e-9 and abs(tax(5100) - 648) < 1e-9)
chk('tax 6000=864, distractors 1440, 900, 360', abs(tax(6000) - 864) < 1e-9 and abs(0.24 * 6000 - 576 - 864) < 1e-9
    and 0.24 * 6000 == 1440 and 0.15 * 6000 == 900 and abs(0.06 * 6000 - 360) < 1e-9)
chk('tax 8800 = 1536, 1400 -> 84', abs(tax(8800) - 1536) < 1e-9 and abs(tax(1400) - 84) < 1e-9)
chk('tax continuous at boundaries', all(abs(tax(b + 1e-6) - tax(b)) < 1e-5 for b in (1400, 5000, 8800)))
# 01-04
chk('simple 20y = 160, compound 180.6', 100 * (1 + 0.03 * 20) == 160 and abs(100 * 1.03 ** 20 - 180.61) < 0.01)
chk('PV 100/1.03^10 = 74.4', abs(100 / 1.03 ** 10 - 74.41) < 0.01)
chk('rule of 72 at 3%: 1.03^23, 1.03^24', abs(1.03 ** 23 - 1.9736) < 1e-3 and abs(1.03 ** 24 - 2.0328) < 1e-3 and 72 / 3 == 24)
chk('basic simple 5% 2y = 110', abs(100 * (1 + 0.05 * 2) - 110) < 1e-9)
chk('fig: compound 30y = 242.7, simple 190', abs(100 * 1.03 ** 30 - 242.73) < 0.01 and 100 + 3 * 30 == 190)
# 01-05
chk('PV 105/1.05, 110.25/1.05^2 = 100', abs(105 / 1.05 - 100) < 1e-9 and abs(110.25 / 1.05 ** 2 - 100) < 1e-9)
pv = [100 / 1.05 ** k for k in (1, 2, 3)]
chk('annuity terms 95.2 90.7 86.4 sum 272.3', [round(v, 1) for v in pv] == [95.2, 90.7, 86.4] and abs(sum(pv) - 272.32) < 0.01)
a, r, n = sp.symbols('a r n', positive=True)
k = sp.symbols('k', integer=True, positive=True)
chk('annuity formula', all(abs(sum(1 / (1 + rv) ** j for j in range(1, 21)) - (1 / rv) * (1 - (1 + rv) ** -20)) < 1e-12 for rv in (0.02, 0.05, 0.1)))
chk('perpetuity 40/0.04 = 1000', abs((40 / 1.04) / (1 - 1 / 1.04) - 1000) < 1e-9)
chk('basic 110/1.1 = 100', abs(110 / 1.1 - 100) < 1e-9)
chk('fig PV 20y at 2%: 1635.14', abs(100 / 0.02 * (1 - 1.02 ** -20) - 1635.14) < 0.01)

# ---------- (2) 함수와 경제 ----------
chk('AC 3800 1400 1100', [3000000 / v + 800 for v in (1000, 5000, 10000)] == [3800, 1400, 1100])
chk('demand/supply inverse', sp.solve(sp.Eq(Q, 200 - P / 20), P)[0] == 4000 - 20 * Q and sp.solve(sp.Eq(Q, P / 10 - 100), P)[0] == 10 * Q + 1000)
chk('demand: P=0 ->200, P=4000 ->0, dP=100 -> dQ=-5', 200 - 0 == 200 and 200 - 4000 / 20 == 0 and -100 / 20 == -5)
chk('basic Q=100-2*10=80', 100 - 2 * 10 == 80)
chk('sqrt increments', [round(math.sqrt(v), 2) for v in range(5)] == [0, 1, 1.41, 1.73, 2]
    and [round(math.sqrt(v + 1) - math.sqrt(v), 2) for v in range(4)] == [1, 0.41, 0.32, 0.27])
chk('U=10sqrt x: 0 10 14.1 17.3 20; diffs', [round(10 * math.sqrt(v), 1) for v in range(5)] == [0, 10, 14.1, 17.3, 20]
    and [round(10 * (math.sqrt(v + 1) - math.sqrt(v)), 1) for v in range(4)] == [10, 4.1, 3.2, 2.7])
chk('U(4)=20, U(9)=30; 4x -> 2x', 10 * math.sqrt(4) == 20 and 10 * math.sqrt(9) == 30)
chk('-x^2+10x increasing on [0,5]', all((-(v + 0.5) ** 2 + 10 * (v + 0.5)) > (-v ** 2 + 10 * v) for v in (0, 1, 2, 3, 4)))
# 02-04
chk('equilibrium Q=100 P=2000', sp.solve([sp.Eq(P, 4000 - 20 * Q), sp.Eq(P, 10 * Q + 1000)], [P, Q]) == {P: 2000, Q: 100})
chk('P=3000: Qd=50, Qs=200', (4000 - 3000) / 20 == 50 and (3000 - 1000) / 10 == 200)
chk('P=2500 floor: 75, 150', (4000 - 2500) / 20 == 75 and (2500 - 1000) / 10 == 150)
chk('hinge Q=120-2P, Q=3P-30 -> (30,60)', sp.solve([sp.Eq(Q, 120 - 2 * P), sp.Eq(Q, 3 * P - 30)], [P, Q]) == {P: 30, Q: 60})
chk('distractors 18/84, 24/72', 120 - 30 == 5 * 18 and 120 - 2 * 18 == 84 and 120 == 5 * 24 and 120 - 48 == 72)
chk('basic 100-P=P -> 50', sp.solve(100 - P - P, P) == [50])
# 02-05
chk('tax 300: Q=90 P=2200 producer 1900', sp.solve(4000 - 20 * Q - (10 * Q + 1300), Q) == [90] and 4000 - 20 * 90 == 2200 and 2200 - 300 == 1900)
chk('at P=2300 Qd=85 vs Qs(net 2000)=100', (4000 - 2300) / 20 == 85 and (2000 - 1000) / 10 == 100)
chk('income: Q=230-P/20 -> P=4600-20Q, eq Q=120 P=2200', sp.solve(sp.Eq(Q, 230 - P / 20), P)[0] == 4600 - 20 * Q
    and sp.solve(4600 - 20 * Q - (10 * Q + 1000), Q) == [120] and 4600 - 20 * 120 == 2200)
chk('tax slider formula', all(abs((3000 - t) / 30 - float(sp.solve(4000 - 20 * Q - (10 * Q + 1000 + t), Q)[0])) < 1e-9 for t in (0, 150, 300, 450, 600)))
chk('incidence 200/100 = slopes 20:10', 300 * 20 / 30 == 200 and 300 * 10 / 30 == 100)
# 02-06
chk('budget points', 5 * 1 + 2 * 3 == 11 and 5 * 2 + 2 * 6 == 22 and 5 * 3 + 2 * 3 == 21)
verts = [(0, 0), (6, 0), (4, 4), (0, 6)]
chk('LP vertices feasible', all(2 * a_ + b_ <= 12 and a_ + 2 * b_ <= 12 for a_, b_ in verts))
grid = max(3 * a_ + 4 * b_ for a_ in range(0, 13) for b_ in range(0, 13) if 2 * a_ + b_ <= 12 and a_ + 2 * b_ <= 12)
chk('LP max 28 at (4,4)', max(3 * a_ + 4 * b_ for a_, b_ in verts) == 28 == 3 * 4 + 4 * 4 and grid == 28)
chk('hinge max 2x+y on x+y<=4 = 8', max(2 * a_ + b_ for a_, b_ in [(0, 0), (4, 0), (0, 4)]) == 8 and 2 * 2 + 2 == 6)

# ---------- (3) 행렬과 경제 ----------
A = sp.Matrix([[30, 20], [25, 40]])
B = sp.Matrix([[35, 15], [20, 45]])
Cm = sp.Matrix([2000, 1500])
chk('A+B, B-A, 2A', A + B == sp.Matrix([[65, 35], [45, 85]]) and B - A == sp.Matrix([[5, -5], [-5, 5]]) and 2 * A == sp.Matrix([[60, 40], [50, 80]]))
chk('AC = (90000,110000)', A * Cm == sp.Matrix([90000, 110000]))
M = sp.Matrix([[1, 2], [3, 4]]) * sp.Matrix([[2, 0], [1, 3]])
chk('AB (1,2)=6, (2,1)=10; distractor 7', M[0, 1] == 6 and M[1, 0] == 10 and 1 * 1 + 2 * 3 == 7)
chk('basic sum', sp.Matrix([[1, 2], [3, 4]]) + sp.Matrix([[5, 6], [7, 8]]) == sp.Matrix([[6, 8], [10, 12]]))
A2 = sp.Matrix([[2, 1], [5, 3]])
chk('inverse of [[2,1],[5,3]]', A2.inv() == sp.Matrix([[3, -1], [-5, 2]]) and A2.det() == 1)
recip = sp.Matrix([[sp.Rational(1, 2), 1], [sp.Rational(1, 5), sp.Rational(1, 3)]])
chk('reciprocal matrix fails: (1,1)=6/5', (A2 * recip)[0, 0] == sp.Rational(6, 5))
chk('[[2,4],[1,2]] singular', sp.Matrix([[2, 4], [1, 2]]).det() == 0)
chk('inverse [[4,3],[1,1]]', sp.Matrix([[4, 3], [1, 1]]).inv() == sp.Matrix([[1, -3], [-1, 4]]))
chk('basic det [[2,1],[1,1]] = 1', sp.Matrix([[2, 1], [1, 1]]).det() == 1)
chk('system (3,1) and (4,2)', A2.inv() * sp.Matrix([7, 18]) == sp.Matrix([3, 1]) and A2.inv() * sp.Matrix([10, 26]) == sp.Matrix([4, 2]))
M3 = sp.Matrix([[3, -1], [-1, 2]])
chk('two-market (5,7), inverse 1/5[[2,1],[1,3]]', M3.det() == 5 and M3.inv() == sp.Matrix([[2, 1], [1, 3]]) / 5 and M3.inv() * sp.Matrix([8, 9]) == sp.Matrix([5, 7]))
chk('basic X = (3,2)', sp.Matrix([[1, -1], [0, 1]]) * sp.Matrix([5, 2]) == sp.Matrix([3, 2]))

# ---------- (4) 미분과 경제 ----------
C = x ** 2 + 10 * x + 100
chk('C(11)-C(10)=31, C(21)-C(20)=51', C.subs(x, 11) - C.subs(x, 10) == 31 and C.subs(x, 21) - C.subs(x, 20) == 51 and C.subs(x, 10) == 300)
chk('avg rate 30+h, C\'(10)=30, C\'(20)=50', sp.simplify((C.subs(x, 10 + h) - C.subs(x, 10)) / h - (30 + h)) == 0
    and sp.diff(C, x).subs(x, 10) == 30 and sp.diff(C, x).subs(x, 20) == 50)
chk('AC(20)=35', C.subs(x, 20) / 20 == 35)
chk('C\' of 2x^3+5x+40', sp.diff(2 * x ** 3 + 5 * x + 40, x) == 6 * x ** 2 + 5)
chk('basic (x^2+4x)\' = 2x+4', sp.diff(x ** 2 + 4 * x, x) == 2 * x + 4)
f = -x ** 3 + 15 * x ** 2 - 48 * x - 50
chk('profit f\' = -3(x-2)(x-8)', sp.expand(sp.diff(f, x) + 3 * (x - 2) * (x - 8)) == 0)
chk('f(2)=-94, f(8)=14, f(0)=-50, f(10)=-30', [f.subs(x, v) for v in (2, 8, 0, 10)] == [-94, 14, -50, -30])
chk('x^2-6x decreasing x<3', sp.solve(sp.diff(x ** 2 - 6 * x, x), x) == [3])
chk('basic x^2-4x+1 min -3 at 2', (x ** 2 - 4 * x + 1).subs(x, 2) == -3)
chk('elasticity A1: 10%, -20%; revenue 500000 -> 440000; 1.1*0.8', (1100 - 1000) / 1000 == 0.1 and (400 - 500) / 500 == -0.2
    and 1000 * 500 == 500000 and 1100 * 400 == 440000 and abs(1.1 * 0.8 - 0.88) < 1e-12)
eps = -P / (1000 - 2 * P) * sp.diff(1000 - 2 * P, P)
chk('elasticity 0.25, 1, 4', [eps.subs(P, v) for v in (100, 250, 400)] == [sp.Rational(1, 4), 1, 4])
R = P * (1000 - 2 * P)
chk('R\' = 1000-4P, max at 250', sp.diff(R, P) == 1000 - 4 * P and sp.solve(sp.diff(R, P), P) == [250])
chk('basic 5/10 = 0.5', 5 / 10 == 0.5)
pi = (100 * x - x ** 2) - (20 * x + 300)
chk('profit -x^2+80x-300 max 1300 at 40', sp.expand(pi) == -x ** 2 + 80 * x - 300 and sp.solve(sp.diff(pi, x), x) == [40] and pi.subs(x, 40) == 1300)
chk('MR=MC=20 at 40; R(40)=2400, C(40)=1100', sp.diff(100 * x - x ** 2, x).subs(x, 40) == 20 and (100 * 40 - 1600) == 2400 and 20 * 40 + 300 == 1100)
chk('R(60)=2400 > R(70)=2100; pi(50)=1200', 100 * 60 - 3600 == 2400 and 100 * 70 - 4900 == 2100 and pi.subs(x, 50) == 1200)
Qf = -x ** 2 + 60 * x
prof = 1000 * Qf - 20000 * x
chk('farm: MP = -2x+60, optimum x=20, Q=800', sp.diff(Qf, x) == -2 * x + 60 and sp.solve(sp.diff(prof, x), x) == [20]
    and Qf.subs(x, 20) == 800 and 1000 * sp.diff(Qf, x).subs(x, 20) == 20000 and sp.expand(prof) == -1000 * x ** 2 + 40000 * x)
chk('basic -x^2+20x max at 10', sp.solve(sp.diff(-x ** 2 + 20 * x, x), x) == [10])

bad = [nm for nm, v in ok if not v]
print(f'검산 {len(ok)}개 중 통과 {len(ok) - len(bad)}개')
for nm in bad:
    print('FAIL', nm)
