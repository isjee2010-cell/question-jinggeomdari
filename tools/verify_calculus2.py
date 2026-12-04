"""미적분Ⅱ 질문 은행의 수학 값 검산 (sympy·수치 계산)."""
import math

import sympy as sp

ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


x, t, n, k, h, a, r, S, H = sp.symbols('x t n k h a r S H', positive=True)
xr = sp.symbols('xr', real=True)
lim = sp.limit
oo = sp.oo

# ---------- (1) 수열의 극한 ----------
# 01-01
chk('1/n->0, (n+1)/n->1, 2n/(n+1)->2', lim(1/n, n, oo) == 0 and lim((n + 1)/n, n, oo) == 1 and lim(2*n/(n + 1), n, oo) == 2)
chk('1+(-1)^n/n -> 1 (|a_n-1|=1/n)', all(abs(1 + sp.Rational((-1)**m, m) - 1) == sp.Rational(1, m) for m in range(1, 50)))
chk('0.999...=1', lim(1 - sp.Rational(1, 10)**n, n, oo) == 1)
chk('basic 1, 1/2..1/5', [sp.Rational(1, m) for m in range(1, 6)] == [1, sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(1, 4), sp.Rational(1, 5)])
# 01-02
chk('(2n+1)/(n+3)->2', lim((2*n + 1)/(n + 3), n, oo) == 2)
chk('sqrt(n^2+n)-n -> 1/2', lim(sp.sqrt(n**2 + n) - n, n, oo) == sp.Rational(1, 2))
chk('rationalize identity', sp.simplify((sp.sqrt(n**2 + n) - n) - n/(sp.sqrt(n**2 + n) + n)) == 0)
chk('(3n^2-1)/(n^2+2n) -> 3', lim((3*n**2 - 1)/(n**2 + 2*n), n, oo) == 3)
chk('A1 3, 0; basic 2', lim(3 + 2/n, n, oo) == 3 and lim(5/n**2, n, oo) == 0 and lim(2 - 1/n, n, oo) == 2)
# 01-03
chk('(3^n+2^n)/3^n -> 1', lim((3**n + 2**n)/3**n, n, oo) == 1)
chk('2^(n+1)/(3^n-2^n) -> 0', lim(2**(n + 1)/(3**n - 2**n), n, oo) == 0)
chk('(-4/5)^n -> 0; |-5/4|>1', abs((-0.8)**200) < 1e-15 and abs((-1.25)**50) > 1e4 and 1.5**10 > 57)
chk('r=1.5 15th term 437.89', abs(1.5**15 - 437.8939) < 1e-3)
# 01-04
chk('sum 1/(k(k+1)) = 1-1/(n+1)', sp.simplify(sp.summation(1/(k*(k + 1)), (k, 1, n)) - (1 - 1/(n + 1))) == 0)
chk('series 1/(n(n+1)) = 1', sp.summation(1/(k*(k + 1)), (k, 1, oo)) == 1)
chk('telescoping sqrt: S_n = sqrt(n+1)-1', all(abs(sum(math.sqrt(j + 1) - math.sqrt(j) for j in range(1, m + 1)) - (math.sqrt(m + 1) - 1)) < 1e-9 for m in (1, 5, 50, 9999)))
chk('S_9999 = 99', abs(math.sqrt(10000) - 1 - 99) < 1e-12)
# 01-05
chk('geometric partial sum', all(sp.simplify(sp.summation(a*rv**(k - 1), (k, 1, n)) - a*(1 - rv**n)/(1 - rv)) == 0 for rv in (sp.Rational(1, 3), sp.Rational(-1, 2), 2)))
chk('0.333... = 1/3', sp.Rational(3, 10)/(1 - sp.Rational(1, 10)) == sp.Rational(1, 3))
chk('ball 10 + 2*6/(1-3/5) = 40', 10 + 2*sp.Rational(6)/(1 - sp.Rational(3, 5)) == 40)
chk('ball 6, 3.6, 2.16, 1.296, 0.7776', [round(10*0.6**j, 4) for j in range(1, 6)] == [6.0, 3.6, 2.16, 1.296, 0.7776])
chk('(x/2)^n converges iff -2<x<2', all((abs(v/2) < 1) == (-2 < v < 2) for v in (-3, -2, -1.9, 0, 1.9, 2, 3)))
chk('basic 1/(1-1/2)=2', 1/(1 - sp.Rational(1, 2)) == 2)
chk('r=0.9 S_20 and 1/(1-r)=10', abs((1 - 0.9**20)/0.1 - 8.7842) < 1e-3 and abs(1/(1 - 0.9) - 10) < 1e-9)

# ---------- (2) 미분법 ----------
# 02-01
chk('(2^h-1)/h at 0.01 ~ 0.696', abs((2**0.01 - 1)/0.01 - 0.6956) < 5e-4)
chk('(3^h-1)/h at 0.01 ~ 1.105', abs((3**0.01 - 1)/0.01 - 1.1047) < 5e-4)
chk('(1+x)^(1/x): 2.594 2.705 2.717', [round((1 + v)**(1/v), 3) for v in (0.1, 0.01, 0.001)] == [2.594, 2.705, 2.717])
chk('ln(1+x)/x->1, (e^h-1)/h->1', lim(sp.log(1 + x)/x, x, 0) == 1 and lim((sp.exp(h) - 1)/h, h, 0) == 1)
chk('ln2 = 0.693', abs(math.log(2) - 0.6931) < 1e-4)
chk('(3^x)\' = 3^x ln3, (log_a x)\'', sp.simplify(sp.diff(3**x, x) - 3**x*sp.log(3)) == 0
    and sp.simplify(sp.diff(sp.log(x)/sp.log(a), x) - 1/(x*sp.log(a))) == 0)
chk('(x^2)\' by definition', lim(((x + h)**2 - x**2)/h, h, 0) == 2*x)
# 02-02
chk('sin45+sin30 = 1.207', abs(math.sin(math.pi/4) + 0.5 - 1.2071) < 1e-4)
al, be = sp.symbols('alpha beta', real=True)
P = (sp.cos(al), sp.sin(al))
Q = (sp.cos(be), sp.sin(be))
PQ2 = sp.expand((P[0] - Q[0])**2 + (P[1] - Q[1])**2)
chk('PQ^2 = 2-2(cos cos + sin sin)', sp.simplify(PQ2 - (2 - 2*(sp.cos(al)*sp.cos(be) + sp.sin(al)*sp.sin(be)))) == 0)
chk('cos(a-b) identity', sp.simplify(sp.expand_trig(sp.cos(al - be)) - (sp.cos(al)*sp.cos(be) + sp.sin(al)*sp.sin(be))) == 0)
chk('sin75 = (sqrt6+sqrt2)/4 = 0.9659', sp.simplify(sp.sin(5*sp.pi/12) - (sp.sqrt(6) + sp.sqrt(2))/4) == 0 and abs(math.sin(5*math.pi/12) - 0.9659) < 1e-4)
chk('cos15 = cos45cos30+sin45sin30', abs(math.cos(math.pi/12) - (math.cos(math.pi/4)*math.cos(math.pi/6) + math.sin(math.pi/4)*math.sin(math.pi/6))) < 1e-12)
chk('angle between y=2x, y=x/3 is pi/4', abs(math.atan(2) - math.atan(1/3) - math.pi/4) < 1e-12)
chk('sec(pi/3)=2, basic sin90', abs(1/math.cos(math.pi/3) - 2) < 1e-12 and abs(math.sqrt(3)/2*math.sqrt(3)/2 + 0.25 - 1) < 1e-12)
chk('figure P,Q coords', abs(math.cos(math.radians(110)) + 0.34202) < 1e-5 and abs(math.sin(math.radians(110)) - 0.93969) < 1e-5)
# 02-03
chk('sin x/x: 0.99833 0.99998 0.9999998', abs(math.sin(0.1)/0.1 - 0.99833) < 1e-5 and abs(math.sin(0.01)/0.01 - 0.99998) < 1e-5
    and abs(math.sin(0.001)/0.001 - 0.9999998) < 1e-7)
chk('degree mode -> pi/180 = 0.01745', abs(math.sin(math.radians(0.001))/0.001 - math.pi/180) < 1e-9 and abs(math.pi/180 - 0.01745) < 1e-5)
chk('sin x < x < tan x on (0,pi/2)', all(math.sin(v) < v < math.tan(v) for v in (0.01, 0.3, 0.8, 1.5)))
chk('(cos h -1)/h -> 0, sin3x/x -> 3', lim((sp.cos(h) - 1)/h, h, 0) == 0 and lim(sp.sin(3*x)/x, x, 0) == 3)
chk('sin\'=cos, cos\'=-sin', sp.diff(sp.sin(x), x) == sp.cos(x) and sp.diff(sp.cos(x), x) == -sp.sin(x))
chk('fig sector P=(cos.8, sin.8), T=tan.8', abs(math.cos(0.8) - 0.69671) < 1e-5 and abs(math.sin(0.8) - 0.71736) < 1e-5 and abs(math.tan(0.8) - 1.02964) < 1e-5)
# pendulum: T/T0 = 2K(k)/pi, k = sin(theta0/2), at 30 degrees about 1.017
kk = math.sin(math.radians(15))
K = sp.N(sp.elliptic_k(kk**2))
chk('pendulum 30deg: +1.7%', abs(2*K/math.pi - 1.0174) < 5e-4)
# 02-04
chk('(x^2+1)(x-3)\' = 3x^2-6x+1', sp.expand(sp.diff((x**2 + 1)*(x - 3), x)) == 3*x**2 - 6*x + 1)
chk('(1/x^3)\' = -3/x^4, tan\' = sec^2', sp.simplify(sp.diff(1/x**3, x) + 3/x**4) == 0 and sp.simplify(sp.diff(sp.tan(x), x) - 1/sp.cos(x)**2) == 0)
chk('(x/(x+1))\' = 1/(x+1)^2', sp.simplify(sp.diff(x/(x + 1), x) - 1/(x + 1)**2) == 0)
C = sp.Function('C')
chk('(C/x)\' = (xC\'-C)/x^2', sp.simplify(sp.diff(C(x)/x, x) - (x*sp.diff(C(x), x) - C(x))/x**2) == 0)
chk('tan slope at pi/4 = 2', abs(1/math.cos(math.pi/4)**2 - 2) < 1e-12)
# 02-05
chk('((3x+1)^2)\' = 6(3x+1)', sp.expand(sp.diff((3*x + 1)**2, x) - 6*(3*x + 1)) == 0)
chk('(x^a)\' = a x^(a-1)', sp.simplify(sp.diff(x**a, x) - a*x**(a - 1)) == 0)
chk('sqrt(x^2+1)\', e^2x\'', sp.simplify(sp.diff(sp.sqrt(x**2 + 1), x) - x/sp.sqrt(x**2 + 1)) == 0 and sp.diff(sp.exp(2*x), x) == 2*sp.exp(2*x))
chk('ln(x^2+1)\' = 2x/(x^2+1)', sp.simplify(sp.diff(sp.log(x**2 + 1), x) - 2*x/(x**2 + 1)) == 0)
chk('sin^3 2x\' = 6 sin^2 2x cos 2x', sp.simplify(sp.diff(sp.sin(2*x)**3, x) - 6*sp.sin(2*x)**2*sp.cos(2*x)) == 0)
chk('ln(-x)\' = 1/x', sp.simplify(sp.diff(sp.log(-xr), xr) - 1/xr) == 0)
chk('lapse -6.5*0.5 = -3.25', -6.5*0.5 == -3.25)
chk('basic (2x+1)^3\' = 6(2x+1)^2', sp.expand(sp.diff((2*x + 1)**3, x) - 6*(2*x + 1)**2) == 0)
# 02-06
chk('circle dy/dx = -cot t; -1 at pi/4', sp.simplify(sp.diff(sp.sin(t), t)/sp.diff(sp.cos(t), t) + sp.cot(t)) == 0 and abs(-1/math.tan(math.pi/4) + 1) < 1e-12)
chk('x=t^2,y=t^3 at t=2 -> 3', (sp.diff(t**3, t)/sp.diff(t**2, t)).subs(t, 2) == 3)
chk('x=t+1,y=2t-3 -> y=2x-5', sp.expand((2*t - 3) - (2*(t + 1) - 5)) == 0)
# 02-07
yy = sp.Function('y')
X_ = sp.symbols('X', real=True)
d = sp.solve(sp.diff(X_**2 + yy(X_)**2 - 25, X_), sp.diff(yy(X_), X_))[0]
chk('circle slope -x/y, (3,4) -> -3/4', sp.simplify(d + X_/yy(X_)) == 0 and d.subs(yy(X_), 4).subs(X_, 3) == sp.Rational(-3, 4))
chk('cbrt slope at (8,2) = 1/12, x^3 at 2 = 12', sp.diff(x**sp.Rational(1, 3), x).subs(x, 8) == sp.Rational(1, 12) and sp.diff(x**3, x).subs(x, 2) == 12)
d2 = sp.solve(sp.diff(X_**2 + X_*yy(X_) + yy(X_)**2 - 3, X_), sp.diff(yy(X_), X_))[0]
chk('x^2+xy+y^2=3 at (1,1) -> -1', d2.subs(yy(X_), 1).subs(X_, 1) == -1)
chk('hinge distractors -3/2 -2/3 -5', sp.Rational(-3, 2) == -(2 + 1)/sp.Integer(2) and sp.Rational(-2, 3) == -2/sp.Integer(3) and -5 == -(2 + 1 + 2)/1)
# 02-08
tt = sp.symbols('tt', real=True)
chk('tangent from origin to e^x touches at t=1', sp.solve(sp.Eq(-sp.exp(tt), -tt*sp.exp(tt)), tt) == [1])
chk('param tangent y=3/2x-1/2; circle tangent', sp.Rational(3, 2)*1 - sp.Rational(1, 2) == 1 and sp.Rational(-3, 4)*3 + sp.Rational(25, 4) == 4)
chk('ln x at (e,1): y=x/e passes', abs(math.e/math.e - 1) < 1e-12 and abs((1/math.e)*0) < 1e-12)
# 02-09
f = x**3 - 3*x
chk('x^3-3x max 2 at -1, min -2 at 1', f.subs(x, -1) == 2 and f.subs(x, 1) == -2 and sp.diff(f, x, 2) == 6*x)
chk('x^4 f\'\'=12x^2', sp.diff(x**4, x, 2) == 12*x**2)
g = xr*sp.exp(-xr)
chk('xe^-x: f\'=(1-x)e^-x, f\'\'=(x-2)e^-x', sp.simplify(sp.diff(g, xr) - (1 - xr)*sp.exp(-xr)) == 0 and sp.simplify(sp.diff(g, xr, 2) - (xr - 2)*sp.exp(-xr)) == 0)
chk('max 1/e, inflection 2/e^2', g.subs(xr, 1) == sp.exp(-1) and g.subs(xr, 2) == 2*sp.exp(-2))
# 02-10
hfun = sp.exp(xr) - xr - 2
chk('e^x-x-2 min -1 at 0', hfun.subs(xr, 0) == -1 and sp.solve(sp.diff(hfun, xr), xr) == [0])
roots = sorted([float(sp.nsolve(hfun, xr, s0)) for s0 in (-2, 1.2)])
chk('roots ~ -1.84, 1.15', abs(roots[0] + 1.8414) < 1e-3 and abs(roots[1] - 1.1462) < 1e-3)
chk('e^x >= x+1 min 0', all(math.exp(v) - v - 1 >= 0 for v in [i/10 for i in range(-50, 51)]))
chk('x-1-ln x >= 0', all(v - 1 - math.log(v) >= -1e-15 for v in [i/100 for i in range(1, 500)]))
fl = xr*sp.log(xr)
chk('x ln x min -1/e at 1/e', sp.simplify(fl.subs(xr, sp.exp(-1)) + sp.exp(-1)) == 0 and lim(x*sp.log(x), x, 0, '+') == 0)


def count_roots(kv):
    fn = lambda v: v*math.log(v) - kv
    xs = [0.0005 + (3 - 0.0005)*i/20000 for i in range(20001)]
    c = sum(1 for i in range(20000) if fn(xs[i])*fn(xs[i + 1]) < 0)
    return c


chk('x ln x = k roots: -0.6:0, -0.2:2, 0:1, 0.5:1', count_roots(-0.6) == 0 and count_roots(-0.2) == 2 and count_roots(0.5) == 1 and count_roots(1e-9) == 1)
chk('basic e^x-x min 1', (sp.exp(xr) - xr).subs(xr, 0) == 1)
# 02-11
chk('x=t^3-6t^2 at 1: v=-9, a=-6', sp.diff(t**3 - 6*t**2, t).subs(t, 1) == -9 and sp.diff(t**3 - 6*t**2, t, 2).subs(t, 1) == -6)
chk('projectile v(2)=(14,-19.6), speed 24.08', abs(math.hypot(14, 19.6) - 24.0866) < 1e-3 and abs(-9.8*2 + 19.6) < 1e-12)
chk('path y=-x^2/40', all(abs(-4.9*tv**2 - (-(14*tv)**2/40)) < 1e-9 for tv in (0.5, 1, 2, 2.7)))
chk('circle accel toward center', sp.simplify(sp.diff(sp.cos(t), t, 2) + sp.cos(t)) == 0 and sp.simplify(sp.diff(sp.sin(t), t)**2 + sp.diff(sp.cos(t), t)**2) == 1)
chk('(t^2,2t) speed at 1 = 2sqrt2', sp.sqrt(sp.diff(t**2, t)**2 + sp.diff(2*t, t)**2).subs(t, 1) == 2*sp.sqrt(2))
chk('fig velocity arrow half (7,-9.8)', abs(35 - 28 - 7) < 1e-12 and abs(-29.4 + 19.6 + 9.8) < 1e-9)
chk('fig circle P(pi/6), v end, a end', abs(math.cos(math.pi/6) - 0.86603) < 1e-5 and abs(0.86603 - 0.7*0.5 - 0.51603) < 1e-5 and abs(0.5 + 0.7*0.86603 - 1.10622) < 1e-5
    and abs(0.86603*0.3 - 0.25981) < 1e-4)

# ---------- (3) 적분법 ----------
chk('int x^(1/2) = 2/3 x^(3/2)', sp.simplify(sp.integrate(sp.sqrt(x), x) - sp.Rational(2, 3)*x**sp.Rational(3, 2)) == 0)
chk('int 2^x = 2^x/ln2, int sec^2 = tan', sp.simplify(sp.diff(2**x/sp.log(2), x) - 2**x) == 0 and sp.simplify(sp.diff(sp.tan(x), x) - sp.sec(x)**2) == 0)
chk('int_0^pi sin = 2, int_1^e 1/x = 1', sp.integrate(sp.sin(x), (x, 0, sp.pi)) == 2 and sp.integrate(1/x, (x, 1, sp.E)) == 1)
chk('basic e^x+sin x', sp.diff(sp.exp(x) + sp.sin(x), x) == sp.exp(x) + sp.cos(x))
# 03-02
chk('int 2x(x^2+1)^4 = (x^2+1)^5/5', sp.simplify(sp.diff((x**2 + 1)**5/5, x) - 2*x*(x**2 + 1)**4) == 0)
chk('int_0^1 = 31/5', sp.integrate(2*x*(x**2 + 1)**4, (x, 0, 1)) == sp.Rational(31, 5) == sp.integrate(t**4, (t, 1, 2)))
chk('int tan = -ln|cos|', sp.simplify(sp.diff(-sp.log(sp.cos(x)), x) - sp.tan(x)) == 0)
chk('int_0^2 x e^{x^2} = 1/2 int_0^4 e^t', sp.simplify(sp.integrate(x*sp.exp(x**2), (x, 0, 2)) - sp.integrate(sp.exp(t), (t, 0, 4))/2) == 0)
chk('basic (2x+1)^4/8', sp.expand(sp.diff((2*x + 1)**4/8, x) - (2*x + 1)**3) == 0)
# 03-03
chk('int x e^x = xe^x - e^x', sp.simplify(sp.diff(x*sp.exp(x) - sp.exp(x), x) - x*sp.exp(x)) == 0)
chk('int ln x = x ln x - x', sp.simplify(sp.diff(x*sp.log(x) - x, x) - sp.log(x)) == 0)
chk('int x cos x = x sin x + cos x', sp.simplify(sp.diff(x*sp.sin(x) + sp.cos(x), x) - x*sp.cos(x)) == 0)
# 03-04
Sn = (n + 1)*(2*n + 1)/(6*n**2)
chk('S_n -> 1/3; 4,8,16,32', lim(Sn, n, oo) == sp.Rational(1, 3)
    and [round(float(Sn.subs(n, m)), 3) for m in (4, 8, 16, 32)] == [0.469, 0.398, 0.365, 0.349])
chk('right sum n=4 = 15/32', sum(sp.Rational(j, 4)**2 for j in range(1, 5))/4 == sp.Rational(15, 32))
chk('staircase matches formula', all(abs(sum((j/m)**2 for j in range(1, m + 1))/m - float(Sn.subs(n, m))) < 1e-12 for m in (4, 8, 16, 32)))
chk('sum sqrt(k/n)/n -> 2/3', sp.integrate(sp.sqrt(x), (x, 0, 1)) == sp.Rational(2, 3)
    and abs(sum(math.sqrt(j/4000) for j in range(1, 4001))/4000 - 2/3) < 1e-3)
chk('sum 2/n(1+2k/n)^2 -> int_1^3 x^2 = 26/3', abs(sum(2/4000*(1 + 2*j/4000)**2 for j in range(1, 4001)) - 26/3) < 1e-2
    and sp.integrate(x**2, (x, 1, 3)) == sp.Rational(26, 3) and sp.integrate((1 + 2*x)**2, (x, 0, 1)) == sp.Rational(13, 3))
chk('basic sum k/n^2 -> 1/2', lim(n*(n + 1)/(2*n**2), n, oo) == sp.Rational(1, 2))
# 03-05
chk('int_0^2pi sin = 0, area 4', sp.integrate(sp.sin(x), (x, 0, 2*sp.pi)) == 0 and sp.integrate(sp.Abs(sp.sin(xr)), (xr, 0, 2*sp.pi)) == 4)
chk('int_0^{pi/4} cos-sin = sqrt2-1', sp.simplify(sp.integrate(sp.cos(x) - sp.sin(x), (x, 0, sp.pi/4)) - (sp.sqrt(2) - 1)) == 0)
chk('ln region = e-1 both ways', sp.integrate(sp.exp(t), (t, 0, 1)) == sp.E - 1
    and sp.simplify(1 + sp.integrate(1 - sp.log(x), (x, 1, sp.E)) - (sp.E - 1)) == 0)
chk('x^2 vs x area 1/6', sp.integrate(x - x**2, (x, 0, 1)) == sp.Rational(1, 6))
chk('fig strip at 0.4; e^0.5', abs(math.sin(0.4) - 0.38942) < 1e-5 and abs(math.cos(0.4) - 0.92106) < 1e-5 and abs(math.exp(0.5) - 1.6487) < 1e-4)
chk('basic int_0^1 e^x = e-1', sp.integrate(sp.exp(x), (x, 0, 1)) == sp.E - 1)
# 03-06
chk('pyramid Sh/3', sp.integrate(S*x**2/H**2, (x, 0, H)) == S*H/3)
chk('sphere 4/3 pi r^3', sp.simplify(sp.integrate(sp.pi*(r**2 - xr**2), (xr, -r, r)) - sp.Rational(4, 3)*sp.pi*r**3) == 0)
chk('semicircle section', sp.integrate(sp.pi*x**2/2, (x, 0, 2)) == sp.Rational(4, 3)*sp.pi)
chk('square section sqrt x -> 8', sp.integrate(x, (x, 0, 4)) == 8)
chk('fig sphere chord sqrt(4-1.44)=1.6', abs(math.sqrt(4 - 1.44) - 1.6) < 1e-12)
chk('basic int_0^3 2x = 9', sp.integrate(2*x, (x, 0, 3)) == 9)
# 03-07
chk('v=t-2: displacement 0, distance 4', sp.integrate(t - 2, (t, 0, 4)) == 0 and sp.integrate(sp.Abs(xr - 2), (xr, 0, 4)) == 4)
chk('ball: 0 and 39.2', abs(float(sp.integrate(19.6 - 9.8*t, (t, 0, 4)))) < 1e-9
    and abs(float(sp.integrate(sp.Abs(19.6 - 9.8*xr), (xr, 0, 4))) - 39.2) < 1e-9 and abs(19.6*4 - 78.4) < 1e-9 and abs(4.9*16 - 78.4) < 1e-9)
chk('circle distance 2pi', sp.integrate(sp.sqrt(sp.sin(t)**2 + sp.cos(t)**2), (t, 0, 2*sp.pi)) == 2*sp.pi)
chk('v=t^2-1 distance 2, displacement 2/3', sp.integrate(1 - t**2, (t, 0, 1)) + sp.integrate(t**2 - 1, (t, 1, 2)) == 2 and sp.integrate(t**2 - 1, (t, 0, 2)) == sp.Rational(2, 3))
chk('basic int_0^3 2t = 9', sp.integrate(2*t, (t, 0, 3)) == 9)

bad = [nm for nm, v in ok if not v]
print(f'{len(ok) - len(bad)}/{len(ok)} OK')
for nm in bad:
    print('FAIL', nm)
