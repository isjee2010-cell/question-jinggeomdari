"""확률과 통계 질문 은행의 수학 값 검산 (sympy·itertools)."""
import itertools as it
import math
from fractions import Fraction as F
from math import comb, perm, factorial

import sympy as sp

ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


# 01-01 중복순열, 같은 것이 있는 순열
chk('4P3=24, 4^3=64', perm(4, 3) == 24 and 4**3 == 64 and len(list(it.product('1234', repeat=3))) == 64)
chk('PIN 10^4', len(list(it.product(range(10), repeat=4))) == 10000)
chk('BANANA 60', len(set(it.permutations('BANANA'))) == 60 == factorial(6) // (factorial(3) * factorial(2)))
chk('grid 35', len(set(it.permutations('RRRRUUU'))) == 35 == comb(7, 3))
chk('letters to boxes 64', len(list(it.product(range(4), repeat=3))) == 64 and 3**4 == 81 and perm(4, 3) == 24 and comb(4, 3) == 4)
chk('36^8', abs(36**8 / 2.8e12 - 1) < 0.01)
chk('basic 8, AAB 3', 2**3 == 8 and len(set(it.permutations('AAB'))) == 3)
# 01-02 중복조합
chk('5C2=10', comb(5, 2) == 10)
chk('3H2=6', len(list(it.combinations_with_replacement('abc', 2))) == 6 == comb(4, 2) and 3**2 == 9)
chk('3H5=21', len(list(it.combinations_with_replacement('xyz', 5))) == 21 == comb(7, 2))
chk('x+y+z=5 nonneg 21', sum(1 for x in range(6) for y in range(6) for z in range(6) if x + y + z == 5) == 21)
chk('x+y+z=5 positive 6', sum(1 for x in range(1, 6) for y in range(1, 6) for z in range(1, 6) if x + y + z == 5) == 6)
chk('candy 3H4=15', sum(1 for x in range(5) for y in range(5) for z in range(5) if x + y + z == 4) == 15 == comb(6, 4)
    and comb(6, 3) == 20 and comb(7, 4) == 35)
# 01-03 이항정리
a, b, x = sp.symbols('a b x')
chk('(a+b)^5 a^3b^2 = 10', sp.Poly(sp.expand((a + b)**5), a, b).coeff_monomial(a**3 * b**2) == 10)
chk('pascal rule', all(comb(n, r) == comb(n - 1, r - 1) + comb(n - 1, r) for n in range(2, 10) for r in range(1, n)))
chk('(x+2)^4 x^2 = 24', sp.Poly(sp.expand((x + 2)**4), x).coeff_monomial(x**2) == 24)
chk('sum C = 2^n', all(sum(comb(n, r) for r in range(n + 1)) == 2**n for n in range(10)))
chk('1.01^10', abs(1 + 10 * 0.01 + 45 * 0.0001 - 1.1045) < 1e-12 and abs(1.01**10 - 1.104622) < 1e-6)
chk('row 4', [comb(4, r) for r in range(5)] == [1, 4, 6, 4, 1] and [comb(5, r) for r in range(6)] == [1, 5, 10, 10, 5, 1])
# 02-01
chk('dice even 1/2, mult3 1/3', F(3, 6) == F(1, 2) and F(2, 6) == F(1, 3))
# 02-02
A = {n for n in range(1, 21) if n % 2 == 0}
B = {n for n in range(1, 21) if n % 3 == 0}
chk('n(A),n(B),n(AB),n(AuB)', (len(A), len(B), len(A & B), len(A | B)) == (10, 6, 3, 13))
chk('<=2 or >=5 = 2/3', F(4, 6) == F(2, 3))
chk('hinge P(AB)=0.2', abs(0.5 + 0.3 - 0.6 - 0.2) < 1e-12 and abs(0.5 * 0.3 - 0.15) < 1e-12)
chk('basic 1 or even 2/3', F(1, 6) + F(3, 6) == F(2, 3))
# 02-03
chk('4 coins 15/16, 3 coins 7/8', 1 - F(1, 16) == F(15, 16) and 1 - F(1, 8) == F(7, 8))
chk('two dice at least one 6 = 11/36', sum(1 for d in it.product(range(1, 7), repeat=2) if 6 in d) == 11)
pb = 1 - math.prod(range(343, 366)) / 365**23
chk('birthday 23 ~0.507', abs(pb - 0.507) < 0.001 and comb(23, 2) == 253)
# 02-04
chk('class table', F(12, 30) == F(2, 5) and F(8, 16) == F(1, 2) and F(8, 12) == F(2, 3))
sick, healthy = 100, 9900
tp, fp = int(0.9 * sick), int(0.05 * healthy)
chk('test 90/585', (tp, fp) == (90, 495) and abs(F(90, 585) - F(2, 13)) == 0 and abs(90 / 585 - 0.154) < 0.001)
chk('basic even and >=4 = 2/3', F(2, 3) == F(len({4, 6}), len({2, 4, 6})))
# 02-05
S = range(1, 7)
EA, EB, EC = {2, 4, 6}, {1, 2, 3}, {1, 2, 3, 4}
chk('P(B|A)=1/3 vs 1/2', F(len(EA & EB), 3) == F(1, 3) and F(len(EB), 6) == F(1, 2))
chk('P(C|A)=2/3 = P(C)', F(len(EA & EC), 3) == F(2, 3) == F(len(EC), 6))
chk('P(AC)=P(A)P(C)', F(len(EA & EC), 6) == F(1, 2) * F(2, 3))
chk('coin and dice 1/4', F(1, 2) * F(1, 2) == F(1, 4))
chk('urn 3/5, 2/4', F(3, 5) == F(3, 5) and F(2, 4) == F(1, 2))
# 02-06
p_eul = F(2, 5) * F(1, 4) + F(3, 5) * F(2, 4)
chk('lottery 2/5', p_eul == F(2, 5) and F(2, 5) * F(1, 4) == F(1, 10) and F(3, 5) * F(2, 4) == F(3, 10))
chk('free throw', abs(0.8 * 0.8 * 0.2 - 0.128) < 1e-12 and abs(comb(3, 2) * 0.8**2 * 0.2 - 0.384) < 1e-12)
chk('urn no replacement 3/10', F(3, 5) * F(2, 4) == F(3, 10) and F(3, 5)**2 == F(9, 25) and F(3, 5) * F(3, 4) == F(9, 20))
chk('basic 1/3', F(2, 3) * F(1, 2) == F(1, 3))
# 03-01
counts = {k: sum(1 for c in it.product('HT', repeat=3) if c.count('H') == k) for k in range(4)}
chk('3 coins dist', counts == {0: 1, 1: 3, 2: 3, 3: 1})
chk('uniform 3/10', F(3, 10) == (5 - 2) * F(1, 10))
chk('hinge a=1/4', F(1, 4) + 3 * F(1, 4) == 1 and F(1, 4) + F(3, 4) + 2 * F(3, 4) != 1)
chk('2 coins basic', [sum(1 for c in it.product('HT', repeat=2) if c.count('H') == k) for k in range(3)] == [1, 2, 1])
# 03-02
chk('data 2,4,4,6 mean 4 var 2', sum([2, 4, 4, 6]) / 4 == 4 and sum((v - 4)**2 for v in [2, 4, 4, 6]) / 4 == 2)
chk('lottery EV 200', 10000 / 100 + 1000 / 10 == 200)
chk('E(dice)=3.5', sum(range(1, 7)) / 6 == 3.5)
chk('game B sd 500', math.sqrt(0.5 * 500**2 + 0.5 * 500**2) == 500)
chk('E(2X+1)=8', 2 * 3.5 + 1 == 8)
EX = 0 * 0.25 + 2 * 0.5 + 4 * 0.25
EX2 = 0 * 0.25 + 4 * 0.5 + 16 * 0.25
chk('hinge V=2', EX == 2 and EX2 == 6 and EX2 - EX**2 == 2 and EX2 - EX == 4)
chk('basic E=2 V=1', 0.5 * 1 + 0.5 * 3 == 2 and 0.5 * 1 + 0.5 * 1 == 1)
# 03-03
chk('2 of 4 = 96/625', comb(4, 2) * F(1, 5)**2 * F(4, 5)**2 == F(96, 625))
chk('B(100,1/5) mean 20 sd 4', 100 * F(1, 5) == 20 and 100 * F(1, 5) * F(4, 5) == 16)
chk('B(10,0.3) E=3 V=2.1', abs(10 * 0.3 - 3) < 1e-12 and abs(10 * 0.3 * 0.7 - 2.1) < 1e-12)
chk('P(X>=8) B(10,.5)', F(comb(10, 8) + comb(10, 9) + comb(10, 10), 1024) == F(56, 1024) and abs(56 / 1024 - 0.0547) < 1e-4)
chk('B(20,1/2) mean 10 var 5', 20 * F(1, 2) == 10 and 20 * F(1, 4) == 5)
p_ = sp.symbols('p_')
n_ = 7
chk('binomial sum 1', sp.simplify(sum(sp.binomial(n_, r) * p_**r * (1 - p_)**(n_ - r) for r in range(n_ + 1))) == 1)
# 03-04
chk('z math 1.5 eng 2', (75 - 60) / 10 == 1.5 and (80 - 70) / 5 == 2)
chk('P(0<Z<1.5)=0.4332', abs(phi(1.5) - 0.5 - 0.4332) < 1e-4 and abs(0.5 - 0.4332 - 0.0668) < 1e-12)
chk('68, 95', abs(phi(1) - 0.5 - 0.3413) < 1e-4 and abs(phi(2) - 0.5 - 0.4772) < 1e-4 and abs(2 * 0.3413 - 0.6826) < 1e-12)
chk('N(50,4^2) P(X<=46)', (46 - 50) / 4 == -1 and abs(phi(-1) - 0.1587) < 1e-4)
chk('basic z=2', (110 - 100) / 5 == 2)
# 이항분포와 정규분포 곡선이 가까워짐 (n=30, 최대 오차)
n = 30
err = max(abs(comb(n, k) / 2**n - math.exp(-(k - n / 2)**2 / (n / 2)) / math.sqrt(math.pi * n / 2)) for k in range(n + 1))
chk('B(30,1/2) close to normal', err < 0.003)
# 03-06
means = [(i + j) / 2 for i in (1, 2, 3) for j in (1, 2, 3)]
chk('sample means', means == [1, 1.5, 2, 1.5, 2, 2.5, 2, 2.5, 3] and sum(means) == 18)
EXb = sum(means) / 9
VXb = sum((m - 2)**2 for m in means) / 9
chk('E=2 V=1/3 = (2/3)/2', EXb == 2 and abs(VXb - 1 / 3) < 1e-12 and abs((2 / 3) / 2 - VXb) < 1e-12)
chk('sd 10 and 4', 40 / math.sqrt(16) == 10 and 40 / math.sqrt(100) == 4)
chk('phat sd 0.049', abs(math.sqrt(0.6 * 0.4 / 100) - 0.049) < 0.0005)
chk('hinge 8/2=4', 8 / math.sqrt(4) == 4 and 64 / 4 == 16)
chk('basic 30, 2', 6 / math.sqrt(9) == 2)
# 03-07
chk('1.96 -> 0.95', abs(phi(1.96) - phi(-1.96) - 0.95) < 1e-3)
chk('CI 6.304..6.696', abs(6.5 - 1.96 * 0.1 - 6.304) < 1e-12 and abs(6.5 + 1.96 * 0.1 - 6.696) < 1e-12)
moe = 1.96 * math.sqrt(0.25 / 1000)
chk('poll MOE 3.1', abs(moe - 0.031) < 0.0005 and abs(0.5 - moe - 0.469) < 0.001)
chk('48 vs 46 within MOE', abs(0.48 - 0.46) < 0.031)
chk('basic 46.08..53.92', abs(50 - 3.92 - 46.08) < 1e-12 and abs(50 + 3.92 - 53.92) < 1e-12)
xs = [6.629, 6.645, 6.507, 6.424, 6.391, 6.503, 6.398, 6.356, 6.52, 6.513, 6.555, 6.409, 6.501, 6.494, 6.349, 6.554, 6.532, 6.739, 6.52, 6.486]
chk('CI sim exactly 1 miss', sum(1 for v in xs if abs(v - 6.5) > 0.196) == 1)
# 1936 리터러리 다이제스트: 약 1000만 명 발송, 약 240만 명 응답 → 응답하지 않은 사람 약 760만 명, 4명에 1명꼴
chk('Digest response ~1/4', abs(2.4 / 10 - 0.24) < 1e-12 and abs(10 - 2.4 - 7.6) < 1e-9)

bad = [m for m, v in ok if not v]
print(f"검산 {len(ok)}개 중 통과 {len(ok)-len(bad)}개")
for m in bad:
    print('FAIL', m)
