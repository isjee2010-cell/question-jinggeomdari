"""대수 질문 은행의 수학 값 검산 (sympy)."""
import math
import sympy as sp

x, k, n, a, b, c, r, t, A = sp.symbols('x k n a b c r t A', real=True)
ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


def nroots(poly_expr):
    return len(set(sp.real_roots(sp.Poly(poly_expr, x))))


S = sp.simplify
# 01-01 거듭제곱근
chk('(-2)^3, (-2)^4', (-2)**3 == -8 and (-2)**4 == 16 and 2**4 == 16)
chk('cube roots count', all(nroots(x**3 - v) == 1 for v in range(-3, 4)))
chk('4th roots count', [nroots(x**4 - v) for v in (-3, -1, 0, 1, 3)] == [0, 0, 1, 2, 2])
chk('cbrt2*cbrt4=2', S(sp.root(2, 3) * sp.root(4, 3)) == 2)
chk('cbrt(sqrt64)=2=6th root 64', S(sp.root(sp.sqrt(64), 3)) == 2 and S(sp.root(64, 6)) == 2)
chk('-27 cube root', (-3)**3 == -27)
chk('AU ~1.5e8 km', abs(149_597_870.7 / 1e8 - 1.5) < 0.01)
# 01-02 지수의 확장
chk('2^0, 2^-1', sp.Integer(2)**0 == 1 and sp.Integer(2)**-1 == sp.Rational(1, 2))
chk('8^(2/3)=4', sp.Integer(8)**sp.Rational(2, 3) == 4 and sp.root(64, 3) == 4)
chk('6th root 64 = 2', sp.root(64, 6) == 2)
chk('9^(1/2)=3', sp.Integer(9)**sp.Rational(1, 2) == 3)
chk('2^1.4.. approx', abs(2**1.4 - 2.639) < 5e-4 and abs(2**1.41 - 2.657) < 5e-4 and abs(2**1.414 - 2.665) < 5e-4)
chk('2^sqrt2', abs(2**math.sqrt(2) - 2.6651) < 1e-3)
pa = sp.symbols('pa', positive=True)
chk('hinge exps', S(pa**sp.Rational(2, 3) - sp.root(pa**2, 3)) == 0 and S(pa**sp.Rational(3, 2) - sp.root(pa**2, 3)) != 0)
# 01-03 지수법칙
chk('sqrt a * cbrt a^2 / 6th a = a', S(sp.sqrt(pa) * sp.root(pa**2, 3) / sp.root(pa, 6)) == pa)
chk('2^(2/3)*2^(4/6)=2^(4/3)', S(sp.Integer(2)**sp.Rational(2, 3) * sp.Integer(2)**sp.Rational(4, 6) - sp.Integer(2)**sp.Rational(4, 3)) == 0)
chk('6th root 16 = cbrt 4', S(sp.root(16, 6) - sp.root(4, 3)) == 0)
chk('(a^sqrt2)^sqrt2', S((pa**sp.sqrt(2))**sp.sqrt(2)) == pa**2)
chk('2^sqrt3*2^(2-sqrt3)', S(2**sp.sqrt(3) * 2**(2 - sp.sqrt(3))) == 4)
chk('(a^(1/2))^4=a^2', S((pa**sp.Rational(1, 2))**4) == pa**2)
chk('earth/moon ~80', 70 < 6e24 / 7.3e22 < 90 and 75 < 5.972e24 / 7.342e22 < 85)
# 01-04 로그
chk('A1 logs', sp.log(8, 2) == 3 and sp.log(sp.Rational(1, 9), 3) == -2 and sp.log(1, 5) == 0)
chk('log2 5 in (2,3)', 2 < math.log2(5) < 3)
chk('log2 12 - log2 3 = 2', S(sp.log(12, 2) - sp.log(3, 2)) == 2)
chk('log3 sqrt27 = 3/2', S(sp.log(sp.sqrt(27), 3)) == sp.Rational(3, 2))
chk('log4 8 = 3/2', S(sp.log(8, 4)) == sp.Rational(3, 2))
chk('log2 24 = 3 + log2 3', abs(math.log2(24) - 3 - math.log2(3)) < 1e-12)
chk('hinge wrong opts', abs(math.log2(6) - math.log2(3)) > 0.5 and abs(3 / 2 - 1) > 0.1 and abs(math.log2(8) - math.log2(15)) > 0.5)
chk('basic logs', sp.log(8, 2) == 3 and sp.log(1, 3) == 0 and sp.log(100, 10) == 2)
# 01-05 상용로그
L2, L3 = 0.3010, 0.4771
chk('log2000, log0.002', abs(3 + L2 - 3.3010) < 1e-9 and abs(-3 + L2 - (-2.6990)) < 1e-9)
chk('2^50 digits 16', len(str(2**50)) == 16 and abs(50 * L2 - 15.05) < 1e-9)
chk('2^50 leading digit 1', str(2**50)[0] == '1' and 0 < 0.05 < L2)
chk('log30', abs(1 + L3 - 1.4771) < 1e-9 and abs(math.log10(30) - 1.4771) < 1e-4)
chk('log0.3 wrong', abs(math.log10(0.3) - (-0.5229)) < 1e-4)
chk('3^10 5 digits', len(str(3**10)) == 5 and abs(10 * L3 - 4.771) < 1e-9)
chk('log20', abs(1 + L2 - 1.3010) < 1e-9)
chk('quake 0.4 -> ~4x', abs(10**(1.5 * 0.4) - 3.98) < 0.01 and abs(10**1.5 - 31.6) < 0.1)
# 01-06, 01-07
chk('2^x table', [2**v for v in range(4)] == [1, 2, 4, 8])
chk('log graph points', [math.log2(v) for v in (1, 2, 4)] == [0, 1, 2])
chk('(1/2)^x = 2^-x', S(sp.Rational(1, 2)**x - 2**(-x)) == 0)
chk('2^(x-1)+3 through (1,4)', 2**(1 - 1) + 3 == 4)
chk('log_(1/3): 3 -> -1, 9 -> -2', S(sp.log(3, sp.Rational(1, 3))) == -1 and S(sp.log(9, sp.Rational(1, 3))) == -2)
# 01-08 활용
tsol = 5730 * math.log10(3) / math.log10(2)
chk('C14 1/3 ~9082', abs(tsol - 9082) < 2 and abs(5730 * L3 / L2 - 9082) < 3)
chk('closer to 11460', abs(tsol - 11460) < abs(tsol - 5730))
chk('half-lives', 5730 * 2 == 11460 and 5730 * 3 == 17190)
chk('bacteria 7h', 100 * 2**6 < 10000 <= 100 * 2**7 and abs(2 / L2 - 6.64) < 0.01)
chk('basic 2^x=16, log3 x=2', 2**4 == 16 and 3**2 == 9)
# 02-01 일반각, 호도법
chk('390, -330 coterminal 30', (390 - 30) % 360 == 0 and (-330 - 30) % 360 == 0)
chk('1 rad ~57.3', abs(180 / math.pi - 57.3) < 0.01)
chk('-pi/2 and 3pi/2', S(sp.Rational(3, 2) * sp.pi - (-sp.pi / 2) - 2 * sp.pi) == 0)
chk('1 rad > 45deg', 180 / math.pi > 45)
chk('540 = 1.5 turns', 360 * 1.5 == 540)
# 02-02 삼각함수
th = 5 * sp.pi / 6
chk('5pi/6 values', sp.sin(th) == sp.Rational(1, 2) and sp.cos(th) == -sp.sqrt(3) / 2 and S(sp.tan(th) + sp.sqrt(3) / 3) == 0)
chk('30 deg ratios', sp.sin(sp.pi / 6) == sp.Rational(1, 2) and sp.cos(sp.pi / 6) == sp.sqrt(3) / 2 and S(sp.tan(sp.pi / 6) - sp.sqrt(3) / 3) == 0)
chk('periods', S(sp.sin(x + 2 * sp.pi) - sp.sin(x)) == 0 and S(sp.tan(x + sp.pi) - sp.tan(x)) == 0)
chk('cos = sin shifted', S(sp.cos(x) - sp.sin(x + sp.pi / 2)) == 0)
chk('sin2x period pi', S(sp.sin(2 * (x + sp.pi)) - sp.sin(2 * x)) == 0)
chk('hinge B4', sp.sin(-sp.pi / 6) == -sp.Rational(1, 2) and sp.cos(2 * sp.pi / 3) < 0 and sp.tan(sp.pi / 3) > 1)
chk('sin x = 1/2 on [0,2pi)', set(sp.solveset(sp.sin(x) - sp.Rational(1, 2), x, sp.Interval.Ropen(0, 2 * sp.pi))) == {sp.pi / 6, 5 * sp.pi / 6})
chk('basic sin, cos pi/2', sp.sin(sp.pi / 2) == 1 and sp.cos(sp.pi / 2) == 0)
# 02-03 사인법칙, 코사인법칙
lawc = S((b * sp.cos(A) - c)**2 + (b * sp.sin(A))**2 - (b**2 + c**2 - 2 * b * c * sp.cos(A)))
chk('law of cosines derivation', lawc == 0)
AC = 100 * sp.sin(sp.pi / 4) / sp.sin(sp.pi / 3)
chk('river AC', S(AC - 100 * sp.sqrt(6) / 3) == 0 and abs(float(AC) - 81.6) < 0.05)
chk('hinge a=7', S(9 + 25 - 2 * 3 * 5 * sp.cos(2 * sp.pi / 3)) == 49 and 9 + 25 - 15 == 19)
chk('area 12', S(sp.Rational(1, 2) * 6 * 8 * sp.sin(sp.pi / 6)) == 12 and S(8 * sp.sin(sp.pi / 6)) == 4)
chk('basic a^2=7', S(4 + 9 - 2 * 2 * 3 * sp.cos(sp.pi / 3)) == 7)
# 그림 F2 (강) 좌표 확인: AB=6, A=75, B=45
Ax, Ay, Bx = 0.8, 0.9, 6.8
ACf = 6 * math.sin(math.radians(45)) / math.sin(math.radians(60))
Cx, Cy = Ax + ACf * math.cos(math.radians(75)), Ay + ACf * math.sin(math.radians(75))
chk('river fig C', abs(Cx - 2.068) < 2e-3 and abs(Cy - 5.632) < 2e-3 and abs(math.degrees(math.atan2(Cy - Ay, Bx - Cx)) - 45) < 0.05)
# 03-01 수열
chk('2n+1', [2 * v + 1 for v in range(1, 5)] == [3, 5, 7, 9])
chk('n^2-n', [v * v - v for v in range(1, 5)] == [0, 2, 6, 12])
chk('a_2n != 2a_n', S((2 * n)**2 - 2 * n - 2 * (n**2 - n)) != 0)
chk('3n-1 basic', [3 * v - 1 for v in (1, 2, 10)] == [2, 5, 29])
chk('circle regions 1,2,4,8,16,31', [sp.binomial(m, 4) + sp.binomial(m, 2) + 1 for m in range(1, 7)] == [1, 2, 4, 8, 16, 31])
chk('alt rule 1,2,4,7', [1, 2, 4, 7] == [1, 1 + 1, 1 + 1 + 2, 1 + 1 + 2 + 3])
# 03-02 등차수열
chk('5+3*9=32', 5 + 3 * 9 == 32 and 5 + 3 == 8)
chk('gauss 5050', sum(range(1, 101)) == 5050)
an = a + (n - 1) * k
chk('S_n formula', S(sp.summation(a + (t - 1) * k, (t, 1, n)) - n * (2 * a + (n - 1) * k) / 2) == 0)
chk('3,11 mean 7', (3 + 11) / 2 == 7)
chk('hinge 155', sum(2 + 3 * i for i in range(10)) == 155 and 2 + 3 * 9 == 29 and 10 * (2 + 32) // 2 == 170)
chk('seats 510', sum(20 + 2 * i for i in range(15)) == 510)
chk('basic 11, 35', 3 + 2 * 4 == 11 and sum(3 + 2 * i for i in range(5)) == 35)
chk('staircase 1..5 twice = 5x6', 2 * sum(range(1, 6)) == 5 * 6)
# 03-03 등비수열
chk('paper 30 folds ~107 km', abs(0.1 * 2**30 / 1e6 - 107.37) < 0.01)
chk('geometric sum', S(sp.summation(a * r**(t - 1), (t, 1, n)) - sp.Piecewise((n * a, sp.Eq(r, 1)), (a * (r**n - 1) / (r - 1), True))) == 0 or
    S(sp.summation(a * 3**(t - 1), (t, 1, n)) - a * (3**n - 1) / 2) == 0)
chk('2,18 mean ±6', 6**2 == 2 * 18)
chk('hinge 3*2^(n-1)', 3 * 2**4 == 48 and sum(3 * 2**i for i in range(5)) == 93 and 3 * 2**5 == 96)
chk('10n vs 2^n cross at 6', all(10 * m > 2**m for m in range(1, 6)) and 10 * 6 < 2**6)
chk('compound 180.6 vs simple 160', abs(100 * 1.03**20 - 180.61) < 0.01 and 100 + 100 * 0.03 * 20 == 160)
chk('basic 54, 80', 2 * 3**3 == 54 and sum(2 * 3**i for i in range(4)) == 80)
# 03-04 ∑
chk('sum(2k+1) k=1..4 = 24', sum(2 * v + 1 for v in range(1, 5)) == 24)
chk('14 vs 36', sum(v * v for v in (1, 2, 3)) == 14 and sum((1, 2, 3))**2 == 36)
a1, a2, b1, b2 = sp.symbols('a1 a2 b1 b2')
chk('product diff', sp.expand((a1 + a2) * (b1 + b2) - (a1 * b1 + a2 * b2)) == a1 * b2 + a2 * b1)
chk('3*15-20=25', 3 * 15 - 2 * 10 == 25)
chk('hinge sum quotient counterexample', 1 / 1 + 1 / 2 != 2 / 3)
chk('basic 10, 12', sum(range(1, 5)) == 10 and sum(2 * v for v in range(1, 4)) == 12)
# 03-05 여러 가지 수열의 합
chk('telescoping 11-1', sum((v + 1) - v for v in range(1, 11)) == 10)
chk('cube identity', sp.expand((k + 1)**3 - k**3) == 3 * k**2 + 3 * k + 1)
lhs = (n + 1)**3 - 1
chk('sum k^2 derived', S(sp.solve(sp.Eq(lhs, 3 * sp.Symbol('Q') + 3 * n * (n + 1) / 2 + n), sp.Symbol('Q'))[0] - n * (n + 1) * (2 * n + 1) / 6) == 0)
chk('sum k^2 formula', S(sp.summation(k**2, (k, 1, n)) - n * (n + 1) * (2 * n + 1) / 6) == 0)
chk('sum k^3 formula', S(sp.summation(k**3, (k, 1, n)) - (n * (n + 1) / 2)**2) == 0)
chk('k^3 small n', [sum(v**3 for v in range(1, m + 1)) for m in (1, 2, 3)] == [1, 9, 36])
chk('sum(k^2+k) 10 = 440', sum(v * v + v for v in range(1, 11)) == 440 and sum(v * v for v in range(1, 11)) == 385)
chk('telescoping fraction', S(1 / k - 1 / (k + 1) - 1 / (k * (k + 1))) == 0 and sum(sp.Rational(1, v * (v + 1)) for v in range(1, 10)) == sp.Rational(9, 10))
chk('hinge 55', sum(v * v for v in range(1, 6)) == 55 and 5 * 6 * 11 // 6 == 55 and (15)**2 == 225 and 5 * 6 * 11 // 2 == 165)
chk('hinge rebut checks', (2 * 3 // 2)**2 == 9 and 1 + 4 == 5 and 1 * 2 * 3 // 2 == 3)
chk('basic 210, 14', sum(range(1, 21)) == 210 and 1 + 4 + 9 == 14)
# 03-06 귀납적 정의
seq = [1]
for i in range(1, 5):
    seq.append(seq[-1] + i)
chk('a_{n+1}=a_n+n', seq == [1, 2, 4, 7, 11])
seq = [2]
for i in range(4):
    seq.append(2 * seq[-1] - 1)
chk('a_{n+1}=2a_n-1', seq == [2, 3, 5, 9, 17])
a_2 = 2 * 1 + 1
a_3 = 2 * a_2 + 2
chk('hinge a3=8', a_3 == 8 and 2 * (2 * 1 + 2) + 3 == 11 and 2 * 3 + 3 == 9 and 2 * (2 * 1 + 1) + 1 == 7)
chk('basic 3,5,7', [1 + 2 * i for i in (1, 2, 3)] == [3, 5, 7])
# 03-07 수학적 귀납법
chk('odd sum small n', all(sum(2 * i - 1 for i in range(1, m + 1)) == m * m for m in range(1, 5)))
chk('induction step', sp.expand(k**2 + 2 * (k + 1) - 1 - (k + 1)**2) == 0)
chk('euler poly primes 1..10', all(sp.isprime(m * m + m + 41) for m in range(1, 11)) and all(sp.isprime(m * m + m + 41) for m in range(0, 40)))
chk('euler poly n=40', 40**2 + 40 + 41 == 41**2 and not sp.isprime(41**2))
chk('basic n=1', 1 == 1 * 2 // 2)

bad = [m for m, v in ok if not v]
print(f"검산 {len(ok)}개 중 통과 {len(ok)-len(bad)}개")
for m in bad:
    print('FAIL', m)
