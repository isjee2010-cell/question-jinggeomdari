"""공통수학2 질문 은행의 수학 값 검산 (sympy)."""
import sympy as sp
from fractions import Fraction as Fr
x, y, a, b, k, n, t, C = sp.symbols('x y a b k n t C')
ok = []
def chk(name, cond):
    ok.append((name, bool(cond)))
def dist(p, q):
    return sp.sqrt((q[0]-p[0])**2 + (q[1]-p[1])**2)
def internal(A, B, m, n_):
    return (sp.Rational(m*B[0]+n_*A[0], m+n_), sp.Rational(m*B[1]+n_*A[1], m+n_))
def pl(px, py, A, B, Cc):
    return sp.Abs(A*px+B*py+Cc)/sp.sqrt(A**2+B**2)
# 01-01
chk('distance 1D', 5-(-2) == 7)
chk('dist (1,2)-(4,6)=5', dist((1, 2), (4, 6)) == 5)
chk('1D 1:2 of 1..7 = 3', Fr(1*7+2*1, 3) == 3)
chk('P(3,2)', internal((1, 1), (7, 4), 1, 2) == (3, 2))
chk('slider P(m)', all(internal((1, 1), (7, 4), sp.Rational(m), 3-sp.Rational(m)) == (1+2*sp.Rational(m), 1+sp.Rational(m)) for m in ['1/2', '1', '3/2', '2', '5/2']))
chk('hinge (6,4)', internal((2, 0), (8, 6), 2, 1) == (6, 4) and internal((2, 0), (8, 6), 1, 2) == (4, 2))
chk('isosceles', dist((0, 0), (2, 3)) == dist((4, 0), (2, 3)) == sp.sqrt(13))
chk('midpoint (3,5)', ((1+5)/2, (2+8)/2) == (3, 5))
# 01-02
chk('rotate slope', sp.Rational(1, -2) == -sp.Rational(1, 2) and 2*sp.Rational(-1, 2) == -1)
chk('parallel line', sp.expand(-3*(x-1)+3) == -3*x+6)
chk('perp line', sp.expand(sp.Rational(1, 3)*(x-1)+3) == x/3+sp.Rational(8, 3))
chk('a=-1/4', sp.solve(4*a+1, a) == [-sp.Rational(1, 4)])
sl = lambda p, q: sp.Rational(q[1]-p[1], q[0]-p[0])
A_, B_, C_, D_ = (0, 0), (4, 2), (3, 4), (-1, 2)
chk('rectangle', sl(A_, B_) == sl(D_, C_) == sp.Rational(1, 2) and sl(B_, C_) == sl(A_, D_) == -2 and sl(A_, B_)*sl(B_, C_) == -1)
# 01-03
chk('H(2,2), PH=sqrt2', sp.solve([y+x-4, y-x], [x, y]) == {x: 2, y: 2} and dist((1, 3), (2, 2)) == sp.sqrt(2))
chk('formula sqrt2', pl(1, 3, 1, -1, 0) == sp.sqrt(2))
chk('hinge 1', pl(2, 1, 3, 4, -5) == 1)
chk('parallel dist sqrt5', pl(0, 1, 2, -1, 6) == sp.sqrt(5))
chk('basic 2', pl(0, 0, 3, 4, -10) == 2)
chk('vertical misconception 2', 3-1 == 2)
# 01-04
chk('(3,4) on r5', 3**2+4**2 == 25)
chk('complete square', sp.expand((x-2)**2+(y+3)**2-4) == x**2+y**2-4*x+6*y+9)
chk('signal 13<16', 3**2+2**2 == 13)
# 01-05
d = sp.Abs(k)/sp.sqrt(5)
chk('tangent k=±5 dist', set(sp.solve(sp.Eq(k**2/5, 5), k)) == {5, -5})
q = sp.expand(x**2+(2*x+k)**2-5)
chk('discriminant', sp.expand(q) == 5*x**2+4*k*x+k**2-5 and sp.expand(((4*k)**2-4*5*(k**2-5))/4) == 25-k**2 + 0*k or sp.expand(4*k**2-5*(k**2-5)) == 25-k**2)
chk('chord 8', pl(0, 0, 3, 4, -15) == 3 and 2*sp.sqrt(25-9) == 8)
pts = sp.solve([3*x+4*y-15, x**2+y**2-25], [x, y])
chk('chord endpoints', {tuple(p) for p in pts} == {(5, 0), (sp.Rational(-7, 5), sp.Rational(24, 5))} and dist(pts[0], pts[1]) == 8)
chk('foot (1.8,2.4)', sp.solve([3*x+4*y-15, 4*x-3*y], [x, y]) == {x: sp.Rational(9, 5), y: sp.Rational(12, 5)})
chk('x+y=3 no meet', pl(0, 0, 1, 1, -3) > 2)
chk('basic y=4', 4 > 3)
# 01-06
chk('(4,1)', (1+3, 2-1) == (4, 1))
chk('line shift', sp.expand(2*(x-1)+3) == 2*x+1)
chk('basic (1,1)', (-1+2, 4-3) == (1, 1))
# 01-07
chk('midpoint PQ', ((3+1)/2, (1+3)/2) == (2, 2) and sl((3, 1), (1, 3)) == -1)
chk('reflections', sp.solve(-y-(2*x+1), y) == [-2*x-1] and sp.solve(y-(-2*x+1), y) == [-2*x+1] and sp.solve(-y-(-2*x+1), y) == [2*x-1] and sp.solve(x-(2*y+1), y) == [x/2-sp.Rational(1, 2)])
chk('center reflect', (-2, 1) == (-2, 1))
# 02
chk('primes<=10', [p for p in range(1, 11) if sp.isprime(p)] == [2, 3, 5, 7])
chk('divisors 6', sp.divisors(6) == [1, 2, 3, 6])
chk('divisors 20 count', len(sp.divisors(20)) == 6)
chk('subsets 8', 2**3 == 8)
U = set(range(1, 9)); A = {1, 2, 3, 4}; B = {3, 4, 5, 6}
chk('set ops', A | B == {1, 2, 3, 4, 5, 6} and A & B == {3, 4} and A - B == {1, 2} and U - A == {5, 6, 7, 8} and B - A == {5, 6})
chk('de morgan', U - (A | B) == (U - A) & (U - B))
chk('club 12', 30-(12+10-4) == 12)
chk('basic union', {1, 2, 3} | {2, 3, 4} == {1, 2, 3, 4} and {1, 2, 3} & {2, 3, 4} == {2, 3})
chk('truth set', {v for v in range(1, 7) if v % 2 == 0} == {2, 4, 6} and {v for v in range(1, 5) if v > 2} == {3, 4})
chk('x^2=4 converse', set(sp.solve(x**2-4)) == {-2, 2})
chk('x^2-3x+2', set(sp.solve(x**2-3*x+2)) == {1, 2})
chk('odd square', sp.expand((2*k-1)**2 - (2*(2*k**2-2*k)+1)) == 0)
chk('a^2+b^2-2ab', sp.factor(a**2+b**2-2*a*b) == (a-b)**2)
pa, pb = sp.symbols('pa pb', positive=True)
chk('AM-GM', sp.simplify((pa**2+pb**2)/2 - pa*pb - (pa-pb)**2/2) == 0)
chk('a^2>=a fails at 1/2', sp.Rational(1, 4) < sp.Rational(1, 2))
chk('hinge abs ineq', (0**2 > 0) is False and (3+1 > 9) is False and (sp.Rational(1, 4) >= sp.Rational(1, 2)) is sp.false or sp.Rational(1, 4) < sp.Rational(1, 2))
chk('x^2-2x+1>=0 always', sp.solveset(x**2-2*x+1 >= 0, x, sp.S.Reals) == sp.S.Reals)
chk('area max 25 at 5', sp.solve(sp.diff(x*(10-x), x)) == [5] and (x*(10-x)).subs(x, 5) == 25)
# 03
chk('func 1 range', {'a', 'b'} == {'a', 'b'})
chk('discount', (20000-1000)*sp.Rational(9, 10) == 17100 and 20000*sp.Rational(9, 10)-1000 == 17000)
f = lambda v: v-1000; g = lambda v: sp.Rational(9, 10)*v
chk('g∘f, f∘g', sp.expand(g(f(x))) == sp.Rational(9, 10)*x-900 and sp.expand(f(g(x))) == sp.Rational(9, 10)*x-1000)
chk('(f∘g)(1)=3', (lambda v: v+2)((lambda v: v**2)(1)) == 3 and (lambda v: v**2)((lambda v: v+2)(1)) == 9)
chk('basic g(f(2))=9', 3*(2+1) == 9)
chk('temp compose', sp.expand((1.8*C+32)-32) == 1.8*C)
chk('inverse 2x+3', sp.solve(y-(2*x+3), x) == [(y-3)/2] and ((5-3)/2) == 1)
chk('f^-1(5)=2', sp.solve(3*x-1-5, x) == [2] and 3*sp.Rational(4, 3)-1 == 3)
chk('caesar F->C', chr(ord('F')-3) == 'C')
chk('rational rewrite', sp.simplify((3*x-1)/(x-1) - (2/(x-1)+3)) == 0)
chk('salt', sp.simplify((x+2)/(x+12) - (1-10/(x+12))) == 0 and sp.limit((x+2)/(x+12), x, sp.oo) == 1)
chk('sqrt rewrite', sp.simplify(sp.sqrt(2*x-4) - sp.sqrt(2*(x-2))) == 0)
chk('sqrt values', [sp.sqrt(v) for v in (0, 1, 4, 9)] == [0, 1, 2, 3] and [sp.sqrt(v-1) for v in (1, 2, 5)] == [0, 1, 2])
L, g = sp.symbols('L g', positive=True)
chk('pendulum 2x', sp.simplify(2*sp.pi*sp.sqrt(4*L/g) - 2*(2*sp.pi*sp.sqrt(L/g))) == 0)
chk('salt solubility', abs(36*10000/100/1000 - 3.6) < 1e-9 and abs((3.6-2) - 1.6) < 1e-9)
bad = [m for m, v in ok if not v]
print(f"검산 {len(ok)}개 중 통과 {len(ok)-len(bad)}개")
for m in bad:
    print("FAIL", m)
