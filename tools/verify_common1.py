"""공통수학1 질문 은행의 수학 값 검산 (sympy)."""
import sympy as sp
from math import comb, perm, factorial
x, y, t, a, b, I = sp.symbols('x y t a b'), sp.I if False else None, None, None, None, None
x, y, t, a, b = sp.symbols('x y t a b')
i = sp.I
ok = []
def chk(name, cond):
    ok.append((name, bool(cond)))
E = sp.expand
# 01-01
chk('(x+3)(x+7)', E((x+3)*(x+7)) == x**2+10*x+21)
chk('(x+1)^2 at 10', (10+1)**2 == 121 and 10**2+1 == 101)
q, r = sp.div(2*x**3+x**2-3*x+4, x+2)
chk('division q,r', q == 2*x**2-3*x+3 and r == -2)
chk('(x+3)(x+2)', E((x+3)*(x+2)) == x**2+5*x+6)
# 01-02
f = x**3-2*x+5
chk('f(2)=9', f.subs(x, 2) == 9 and sp.div(f, x-2)[1] == 9)
chk('(x-1)(x+3)', E((x-1)*(x+3)) == x**2+2*x-3)
chk('x^2+3x+1 at 1', (x**2+3*x+1).subs(x, 1) == 5)
fs = [(-2, 1), (-1, 6), (0, 5), (1, 4), (2, 9)]
chk('slider f(a)', all(f.subs(x, u) == v for u, v in fs))
# 01-03
chk('a^3+b^3', E((a+b)*(a**2-a*b+b**2)) == a**3+b**3)
chk('wrong factor leftover', E((a+b)*(a**2+a*b+b**2)) != a**3+b**3)
g = x**3-2*x**2-5*x+6
chk('g factor', sp.factor(g) == (x-3)*(x-1)*(x+2) or E((x-1)*(x-3)*(x+2)) == g)
h = x**3-3*x**2+4*x-4
chk('h(2)=0, h(-2)!=0', h.subs(x, 2) == 0 and h.subs(x, -2) != 0)
chk('x^3+8', E((x+2)*(x**2-2*x+4)) == x**3+8)
# 02-01
chk('(2+3i)(1-i)', E((2+3*i)*(1-i)) == 5+i)
chk('(3+i)/(1+i)', sp.simplify((3+i)/(1+i)) == 2-i)
chk('(3+2i)+(1-5i)', (3+2*i)+(1-5*i) == 4-3*i)
# 02-02
chk('x^2+2x+5 roots', set(sp.solve(x**2+2*x+5, x)) == {-1+2*i, -1-2*i})
for k, kind in [(2, 1), (4, 0), (6, -1)]:
    chk(f'D k={k}', sp.sign(16-4*k) == kind)
chk('x^2+4x+1 D', 16-4 == 12)
# 02-03
chk('sum/prod 2,3 2,5', (2+3, 2*3, 2+5, 2*5) == (5, 6, 7, 10))
r1, r2 = -1+2*i, -1-2*i
chk('complex sum prod', E(r1+r2) == -2 and E(r1*r2) == 5)
chk('2x^2-6x+3', sp.Rational(6, 2) == 3)
al = sp.solve(x**2-3*x-2, x)
chk('alpha^2+beta^2=13', sp.simplify(al[0]**2+al[1]**2) == 13)
chk('roots 2±√3', E((x-(2+sp.sqrt(3)))*(x-(2-sp.sqrt(3)))) == x**2-4*x+1)
# 02-04
chk('x^2-4x+3 roots', set(sp.solve(x**2-4*x+3)) == {1, 3})
chk('x^2-4x+5 D', 16-20 == -4)
chk('-x^2+2x+3 roots', set(sp.solve(-x**2+2*x+3)) == {-1, 3})
chk('x^2+2x+k tangent k=1', sp.solve(4-4*sp.Symbol('k'))[0] == 1)
chk('x^2-2x-3 roots', set(sp.solve(x**2-2*x-3)) == {-1, 3})
# 02-05
k = sp.Symbol('k')
chk('tangent k=-1', sp.solve(4+4*k, k) == [-1] and sp.solve(x**2-2*x+1) == [1])
chk('no meet |m|<2', sp.solve(x**2-x+1) and all(not s.is_real for s in sp.solve(x**2-x+1)))
chk('ball roof', set(sp.solve(-x**2+4*x-(x+2))) == {1, 2})
chk('x^2=x+2', set(sp.solve(x**2-x-2)) == {-1, 2})
# 02-06
F = (x-2)**2+1
chk('[0,3] max5 min1', max(F.subs(x, 0), F.subs(x, 3)) == 5 and F.subs(x, 2) == 1)
chk('[3,5] max10 min2', F.subs(x, 5) == 10 and F.subs(x, 3) == 2)
G = -(x-1)**2+4
chk('hinge -(x-1)^2+4', G.subs(x, 2) == 3 and G.subs(x, 4) == -5 and G.subs(x, 3) == 0)
A = x*(10-x)
chk('garden', E(A) == E(-(x-5)**2+25) and A.subs(x, 4) == 24)
H = (x-1)**2+2
chk('basic 02-06', (H.subs(x, 0), H.subs(x, 1), H.subs(x, 3)) == (3, 2, 6))
# 02-07
chk('(x-1)(x^2+x-6)', set(sp.solve((x-1)*(x**2+x-6))) == {1, -3, 2})
chk('x^3=1 roots', len(sp.solve(x**3-1)) == 3)
chk('x^4-5x^2+4', set(sp.solve(x**4-5*x**2+4)) == {-2, -1, 1, 2})
c = x**3+x**2-2
chk('x^3+x^2-2', c.subs(x, 1) == 0 and c.subs(x, -2) == -6 and len(sp.real_roots(c)) == 1)
chk('basic 02-07', set(sp.solve((x+2)*(x**2-9))) == {-2, 3, -3})
# 02-08
chk('x+y=5,x-y=1', sp.solve([x+y-5, x-y-1], [x, y]) == {x: 3, y: 2})
chk('x+y=5,x^2+y^2=13', set(map(tuple, sp.solve([x+y-5, x**2+y**2-13], [x, y]))) == {(2, 3), (3, 2)})
sol = {tuple(sp.simplify(v) for v in s) for s in sp.solve([x**2-3*x*y+2*y**2, x**2+y**2-20], [x, y])}
chk('homog system', sol == {(4, 2), (-4, -2), (sp.sqrt(10), sp.sqrt(10)), (-sp.sqrt(10), -sp.sqrt(10))})
chk('y=x+1,y=x^2-1', set(map(tuple, sp.solve([y-x-1, y-x**2+1], [x, y]))) == {(2, 3), (-1, 0)})
chk('rectangle 3 4', set(map(tuple, sp.solve([x+y-7, x**2+y**2-25], [x, y]))) == {(3, 4), (4, 3)})
chk('basic 02-08', set(map(tuple, sp.solve([y-2*x, x**2+y**2-5], [x, y]))) == {(1, 2), (-1, -2)})
# 02-09 (부등식 해는 sympy solve_univariate_inequality)
R = sp.S.Reals
def sol_set(e):
    return sp.solveset(e, x, R)
chk('2x-1>3 & -3x>=-12', sol_set(2*x-1 > 3).intersect(sol_set(-3*x >= -12)) == sp.Interval.Lopen(2, 4))
chk('no solution', sol_set(x+1 > 4).intersect(sol_set(2*x <= 4)) == sp.S.EmptySet)
chk('-1<=2x+1<5', sol_set(2*x+1 >= -1).intersect(sol_set(2*x+1 < 5)) == sp.Interval.Ropen(-1, 2))
chk('tshirt 18..22', [n for n in range(1, 40) if n >= 18 and 9000*n <= 200000] == list(range(18, 23)))
# 02-10
chk('|x-2|<3', sol_set(sp.Abs(x-2) < 3) == sp.Interval.open(-1, 5))
chk('|x-2|>=3', sol_set(sp.Abs(x-2) >= 3) == sp.Union(sp.Interval(-sp.oo, -1), sp.Interval(5, sp.oo)))
chk('|2x-1|<=5', sol_set(sp.Abs(2*x-1) <= 5) == sp.Interval(-2, 3))
chk('|x-50|<=0.2', sol_set(sp.Abs(x-50) <= sp.Rational(1, 5)) == sp.Interval(sp.Rational(249, 5), sp.Rational(251, 5)))
# 02-11
chk('x^2-2x-3>0', sol_set(x**2-2*x-3 > 0) == sp.Union(sp.Interval.open(-sp.oo, -1), sp.Interval.open(3, sp.oo)))
chk('x^2-2x-3<0', sol_set(x**2-2*x-3 < 0) == sp.Interval.open(-1, 3))
chk('(x-1)^2>0', sol_set(x**2-2*x+1 > 0) == sp.Complement(R, sp.FiniteSet(1)) or sol_set(x**2-2*x+1 > 0) == sp.Union(sp.Interval.open(-sp.oo, 1), sp.Interval.open(1, sp.oo)))
chk('(x-1)^2<=0', sol_set(x**2-2*x+1 <= 0) == sp.FiniteSet(1))
chk('x^2-2x+2>0 all', sol_set(x**2-2*x+2 > 0) == R)
chk('system quad', sol_set(x**2-4 <= 0).intersect(sol_set(x**2-x > 0)) == sp.Union(sp.Interval.Ropen(-2, 0), sp.Interval.Lopen(1, 2)))
chk('height (g=9.8)', sp.solveset(sp.Rational(196,10)*t-sp.Rational(49,10)*t**2 >= sp.Rational(147,10), t, R) == sp.Interval(1, 3))
chk('height model', sp.expand(sp.Rational(196,10)*t - sp.Rational(1,2)*sp.Rational(98,10)*t**2) == sp.Rational(196,10)*t-sp.Rational(49,10)*t**2)
chk('temps KMA', [[-1.9, 25.3], [3.6, 24.4]][1][0] == 3.6 and [[-1.9, 3.6], [25.3, 24.4]][1][0] == 25.3)
chk('(x-1)(x-4)<0', sol_set((x-1)*(x-4) < 0) == sp.Interval.open(1, 4))
# 03
chk('7 and 12', 3+4 == 7 and 3*4 == 12)
dice = [(p, q) for p in range(1, 7) for q in range(1, 7)]
chk('dice sum mult of 4 = 9', sum(1 for p, q in dice if (p+q) % 4 == 0) == 9)
chk('route 7', 2*3+1 == 7)
chk('password 2600', 10*10*26 == 2600)
chk('5P3=60, 5!/2!', perm(5, 3) == 60 == factorial(5)//factorial(2))
chk('5P2=20 4P2=12', perm(5, 2) == 20 and perm(4, 2) == 12)
chk('4P3=24, C=4', perm(4, 3) == 24 and comb(4, 3) == 4)
chk('5C3=10=5C2', comb(5, 3) == 10 == comb(5, 2))
chk('6C2 6C3', comb(6, 2) == 15 and comb(6, 3) == 20)
chk('45C6 > 8e6', comb(45, 6) == 8145060)
chk('4C2=6', comb(4, 2) == 6)
# 04
M = sp.Matrix
A_ = M([[30, 20], [25, 28]]); B_ = M([[32, 18], [27, 30]]); P_ = M([[3000], [4000]])
chk('A+B', A_+B_ == M([[62, 38], [52, 58]]))
chk('AP', A_*P_ == M([[170000], [187000]]))
X1 = M([[1, 2], [0, 1]]); X2 = M([[3, 0], [1, 2]])
chk('XY', X1*X2 == M([[5, 4], [1, 2]]) and X2*X1 == M([[3, 6], [1, 4]]))
chk('hinge', M([[2, 1], [3, 0]])*M([[1], [4]]) == M([[6], [3]]))
chk('basic 04-02', M([[1, 3], [2, 0]])+M([[4, 1], [1, 5]]) == M([[5, 4], [3, 5]]) and 2*M([[1, 3], [2, 0]]) == M([[2, 6], [4, 0]]))
bad = [n for n, v in ok if not v]
print(f"검산 {len(ok)}개 중 통과 {len(ok)-len(bad)}개")
for n in bad:
    print("FAIL", n)
