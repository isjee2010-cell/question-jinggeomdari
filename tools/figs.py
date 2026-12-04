"""그래프 설계도(YAML)를 SVG 조각으로 바꾼다. 브라우저는 계산 없이 그리기만 한다."""
import math

import sympy as sp

X, P = sp.symbols("x p")
LOC = {"Abs": sp.Abs, "sqrt": sp.sqrt, "x": X, "p": P}
W, H, PAD = 360, 240, 14


def expr(s):
    return sp.sympify(str(s), locals=LOC)


def num(s, p=None):
    e = expr(s)
    if p is not None:
        e = e.subs(P, p)
    return float(e)


def fmt(v):
    if isinstance(v, str):
        return v
    if abs(v - round(v)) < 1e-9:
        s = str(int(round(v)))
    else:
        s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s.replace("-", "−")


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Panel:
    def __init__(self, view, h=H):
        self.x0, self.x1, self.y0, self.y1 = [float(v) for v in view]
        self.h = h

    def px(self, x):
        return PAD + (x - self.x0) / (self.x1 - self.x0) * (W - 2 * PAD)

    def py(self, y):
        return self.h - PAD - (y - self.y0) / (self.y1 - self.y0) * (self.h - 2 * PAD)

    def pt(self, x, y):
        return f"{self.px(x):.1f},{self.py(y):.1f}"

    def inside_y(self, y):
        span = self.y1 - self.y0
        return self.y0 - 2 * span <= y <= self.y1 + 2 * span


def tick_step(span):
    for s in (0.25, 0.5, 1, 2, 5, 10, 20, 50):
        if span / s <= 8:
            return s
    return 100


def default_ticks(a, b):
    s = tick_step(b - a)
    k = math.ceil(a / s)
    out = []
    while k * s < b:
        v = k * s
        if abs(v) > 1e-9:
            out.append((v, fmt(v)))
        k += 1
    return out


def axes(pn, xt=None, yt=None):
    """xt·yt: [[값, 글자], ...]로 눈금을 직접 정한다(예: π 단위). 없으면 자동 눈금."""
    out = []
    if pn.y0 < 0 < pn.y1:
        y = pn.py(0)
        out.append(f'<line class="ax" x1="{PAD-4}" y1="{y:.1f}" x2="{W-PAD+4}" y2="{y:.1f}"/>')
        out.append(f'<path class="axh" d="M{W-PAD+4},{y:.1f} l-7,-4 v8 z"/>')
        ticks = [(num(v), str(lab)) for v, lab in xt] if xt is not None else default_ticks(pn.x0, pn.x1)
        for v, lab in ticks:
            x = pn.px(v)
            out.append(f'<line class="ax" x1="{x:.1f}" y1="{y-3:.1f}" x2="{x:.1f}" y2="{y+3:.1f}"/>')
            out.append(f'<text class="tk" x="{x:.1f}" y="{y+15:.1f}" text-anchor="middle">{esc(lab)}</text>')
    if pn.x0 < 0 < pn.x1:
        x = pn.px(0)
        out.append(f'<line class="ax" x1="{x:.1f}" y1="{pn.h-PAD+4}" x2="{x:.1f}" y2="{PAD-4}"/>')
        out.append(f'<path class="axh" d="M{x:.1f},{PAD-4} l-4,7 h8 z"/>')
        ticks = [(num(v), str(lab)) for v, lab in yt] if yt is not None else default_ticks(pn.y0, pn.y1)
        for v, lab in ticks:
            y = pn.py(v)
            out.append(f'<line class="ax" x1="{x-3:.1f}" y1="{y:.1f}" x2="{x+3:.1f}" y2="{y:.1f}"/>')
            out.append(f'<text class="tk" x="{x-6:.1f}" y="{y+4:.1f}" text-anchor="end">{esc(lab)}</text>')
    if pn.x0 < 0 < pn.x1 and pn.y0 < 0 < pn.y1:
        out.append(f'<text class="tk" x="{pn.px(0)-6:.1f}" y="{pn.py(0)+15:.1f}" text-anchor="end">O</text>')
    return "".join(out)


def sample(pn, f, a, b, n=160, p=None):
    fe = expr(f)
    if p is not None:
        fe = fe.subs(P, p)
    fn = sp.lambdify(X, fe, "math")
    pts = []
    for i in range(n + 1):
        x = a + (b - a) * i / n
        try:
            y = float(fn(x))
            if math.isnan(y) or math.isinf(y) or not pn.inside_y(y):
                y = None
        except Exception:
            y = None
        pts.append((x, y))
    return pts


def path_from(pn, pts):
    d, pen, prev = [], False, None
    for x, y in pts:
        if y is None:
            pen = False
            continue
        if pen and prev is not None and abs(pn.py(y) - pn.py(prev)) > pn.h * 0.9:
            pen = False  # 점근선을 건너뛰는 세로 줄을 긋지 않는다
        d.append(("L" if pen else "M") + pn.pt(x, y))
        pen, prev = True, y
    return "".join(d)


def curve(pn, c, p=None):
    a, b = (c.get("span") or [pn.x0, pn.x1])
    a, b = num(a, p), num(b, p)
    d = path_from(pn, sample(pn, c["f"], a, b, p=p))
    return f'<path class="cv {c.get("style", "")}" d="{d}"/>'


def line_seg(pn, x1, y1, x2, y2, style):
    return f'<line class="ln {style}" x1="{pn.px(x1):.1f}" y1="{pn.py(y1):.1f}" x2="{pn.px(x2):.1f}" y2="{pn.py(y2):.1f}"/>'


def infinite_line(pn, px_, py_, m, style):
    xa, xb = pn.x0 - 1, pn.x1 + 1
    return line_seg(pn, xa, py_ + m * (xa - px_), xb, py_ + m * (xb - px_), style)


def tangent(pn, t, p=None):
    fe = expr(t["f"])
    a = num(t["x"], p)
    y = float(fe.subs(X, a))
    m = float(sp.diff(fe, X).subs(X, a))
    return infinite_line(pn, a, y, m, t.get("style", "accent"))


def shade(pn, s, p=None):
    a, b = num(s["span"][0], p), num(s["span"][1], p)
    if b - a < 1e-9:
        return ""
    fx, gx = expr(s["f"]), expr(s.get("g", 0))
    if p is not None:  # 슬라이더 안의 색칠: 식 속 p에 현재 값을 넣는다
        fx, gx = fx.subs(P, exact(p)), gx.subs(P, exact(p))
    fe = sp.lambdify(X, fx, "math")
    ge = sp.lambdify(X, gx, "math") if "g" in s else (lambda x: 0.0)
    n = int(s.get("n", max(8, min(120, int(120 * (b - a) / (pn.x1 - pn.x0))))))  # 계단 함수는 n을 크게
    xs = [a + (b - a) * i / n for i in range(n + 1)]
    pts = [(x, float(fe(x)), float(ge(x))) for x in xs]
    signed = s.get("signed", False)
    style = s.get("style", "")
    out, run = [], [pts[0]]

    def flush(run):
        if len(run) < 2:
            return
        top = [pn.pt(x, f) for x, f, g in run]
        bot = [pn.pt(x, g) for x, f, g in reversed(run)]
        neg = signed and sum(f - g for x, f, g in run) < 0
        cls = "sh " + (style or ("neg" if neg else ""))
        out.append(f'<polygon class="{cls.strip()}" points="{" ".join(top + bot)}"/>')
        if signed:
            area = sum(abs(f - g) for x, f, g in run) * (run[-1][0] - run[0][0]) / max(1, len(run))
            span_px = abs(pn.px(run[-1][0]) - pn.px(run[0][0]))
            if span_px > 18 and area > 0:
                mx = sum(x for x, f, g in run) / len(run)
                my = sum((f + g) / 2 for x, f, g in run) / len(run)
                out.append(f'<text class="sgn" x="{pn.px(mx):.1f}" y="{pn.py(my)+5:.1f}" text-anchor="middle">{"−" if neg else "+"}</text>')

    for i in range(1, len(pts)):
        (x0, f0, g0), (x1, f1, g1) = pts[i - 1], pts[i]
        d0, d1 = f0 - g0, f1 - g1
        if d1 == 0 and d0 != 0 and i < len(pts) - 1:  # 표본점이 정확히 교점이면 거기서 나눈다
            run.append((x1, f1, g1))
            flush(run)
            run = [(x1, f1, g1)]
            continue
        if d0 * d1 < 0:
            t = d0 / (d0 - d1)
            xc = x0 + t * (x1 - x0)
            yc = g0 + t * (g1 - g0)
            run.append((xc, yc, yc))
            flush(run)
            run = [(xc, yc, yc)]
        run.append((x1, f1, g1))
    flush(run)
    return "".join(out)


def dot(pn, d, p=None, extra=""):
    x, y = num(d[0], p), num(d[1], p)
    kind = d[2] if len(d) > 2 else "f"
    cls = "dt o" if kind == "o" else "dt f"
    s = f'<circle class="{cls} {extra}" cx="{pn.px(x):.1f}" cy="{pn.py(y):.1f}" r="4.6"/>'
    if len(d) > 3:
        s += f'<text class="lb" x="{pn.px(x)+7:.1f}" y="{pn.py(y)-7:.1f}">{esc(d[3])}</text>'
    return s


def seq_dots(pn, sq, p=None, dyn=False):
    """수열의 항 (n, a_n)을 점으로 찍는다. f는 x(=n)의 식, n은 [처음, 끝]. 보이는 범위 밖의 항은 생략."""
    fe = expr(sq["f"])
    if p is not None:
        fe = fe.subs(P, exact(p))
    fn = sp.lambdify(X, fe, "math")
    a, b = [int(round(num(v, p))) for v in sq.get("n", [1, 15])]
    style = sq.get("style", "acc" if dyn else "")
    out = []
    for k in range(a, b + 1):
        try:
            y = float(fn(k))
        except Exception:
            continue
        if not math.isfinite(y) or not (pn.y0 <= y <= pn.y1):
            continue
        out.append(f'<circle class="dt f sq {style}" cx="{pn.px(k):.1f}" cy="{pn.py(y):.1f}" r="{sq.get("r", 3.4)}"/>')
    return "".join(out)


def hline(pn, h, p=None):
    y = num(h[0], p)
    return line_seg(pn, pn.x0, y, pn.x1, y, h[1] if len(h) > 1 else "dash")


def vline(pn, v, p=None):
    x = num(v[0], p)
    return line_seg(pn, x, pn.y0, x, pn.y1, v[1] if len(v) > 1 else "dash")


def layer(pn, spec, p=None, dyn=False):
    """곡선·선·넓이는 잘린 영역 안, 점·글자는 위에."""
    clip, top = [], []
    for s in spec.get("shades", []):
        clip.append(shade(pn, s, p))
    for c in spec.get("curves", []):
        clip.append(curve(pn, c, p))
    for h in spec.get("hlines", []):
        clip.append(hline(pn, h, p))
    for v in spec.get("vlines", []):
        clip.append(vline(pn, v, p))
    for t in spec.get("tangents", []):
        clip.append(tangent(pn, t, p))
    for ln in spec.get("lines", []):
        clip.append(infinite_line(pn, num(ln["pt"][0], p), num(ln["pt"][1], p), num(ln["m"], p), ln.get("style", "soft")))
    for l2 in spec.get("lines2", []):
        x1, y1, x2, y2 = [num(v, p) for v in l2[:4]]
        clip.append(infinite_line(pn, x1, y1, (y2 - y1) / (x2 - x1), "accent"))
    for sg in spec.get("segs", []):
        x1, y1, x2, y2 = [num(v, p) for v in sg[:4]]
        clip.append(line_seg(pn, x1, y1, x2, y2, sg[4] if len(sg) > 4 else "dash"))
    for sq in spec.get("seq", []):
        clip.append(seq_dots(pn, sq, p, dyn))
    for c in spec.get("circles", []):
        cx, cy, r = [num(v, p) for v in c[:3]]
        rx = r / (pn.x1 - pn.x0) * (W - 2 * PAD)
        ry = r / (pn.y1 - pn.y0) * (pn.h - 2 * PAD)
        clip.append(f'<ellipse class="cv {c[3] if len(c) > 3 else ""}" cx="{pn.px(cx):.1f}" cy="{pn.py(cy):.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none"/>')
    nroots = None
    if "roots" in spec:
        rs = real_roots(spec["roots"], p)
        nroots = len(rs)
        ye = expr(spec["roots"].get("y", spec["roots"].get("k", 0)))
        for r in rs:
            yv = float(ye.subs({X: r, P: exact(p) if p is not None else 0}))
            top.append(dot(pn, [r, yv, "f"], extra="acc"))
    for d in spec.get("dots", []):
        top.append(dot(pn, d, p, extra="acc" if dyn else ""))
    for t in spec.get("texts", []):
        top.append(f'<text class="lb" x="{pn.px(num(t[0], p)):.1f}" y="{pn.py(num(t[1], p)):.1f}">{esc(t[2])}</text>')
    return "".join(clip), "".join(top), nroots


def exact(v):
    return sp.Rational(str(v)) if isinstance(v, (int, float)) else v


def real_roots(rspec, p=None):
    """f(x) = k 의 서로 다른 실근 (p는 슬라이더 값). 중근은 하나로 센다."""
    fe = expr(rspec["f"]) - expr(rspec.get("k", 0))
    if p is not None:
        fe = fe.subs(P, exact(p))
    try:
        poly = sp.Poly(sp.nsimplify(fe, rational=True), X)
    except sp.PolynomialError:
        return numeric_roots(fe, rspec.get("span", [-10, 10]))
    try:
        return sorted({float(r) for r in sp.real_roots(poly)})
    except Exception:
        return sorted({round(float(sp.re(r)), 6) for r in poly.nroots() if abs(float(sp.im(r))) < 1e-7})


def numeric_roots(fe, span, n=4000):
    """다항식이 아닌 식(지수·로그·삼각)의 실근을 수치로 찾는다. 부호가 바뀌는 곳은 이분법,
    부호는 그대로인데 |f|가 0에 닿는 곳(접하는 근)은 삼분 탐색으로 찾는다."""
    f = sp.lambdify(X, fe, "math")

    def val(x):
        try:
            v = float(f(x))
            return v if math.isfinite(v) else None
        except (ValueError, ZeroDivisionError, OverflowError):
            return None
    a, b = float(span[0]), float(span[1])
    xs = [a + (b - a) * i / n for i in range(n + 1)]
    ys = [val(x) for x in xs]
    roots = []
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]
        if y0 is None or y1 is None:
            continue
        if y0 == 0:
            roots.append(xs[i])
        elif y0 * y1 < 0:
            lo, hi = xs[i], xs[i + 1]
            for _ in range(60):
                mid = (lo + hi) / 2
                vm = val(mid)
                if vm is None:
                    break
                if (vm < 0) == (y0 < 0):
                    lo = mid
                else:
                    hi = mid
            roots.append((lo + hi) / 2)
    for i in range(1, n):
        y0, y1, y2 = ys[i - 1], ys[i], ys[i + 1]
        if None in (y0, y1, y2) or y0 * y2 < 0 or y0 * y1 < 0:
            continue
        if abs(y1) <= abs(y0) and abs(y1) <= abs(y2):
            lo, hi = xs[i - 1], xs[i + 1]
            for _ in range(80):
                m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
                if abs(val(m1)) < abs(val(m2)):
                    hi = m2
                else:
                    lo = m1
            xm = (lo + hi) / 2
            if abs(val(xm)) < 1e-6:
                roots.append(xm)
    out = []
    for r in sorted(roots):
        if not out or abs(r - out[-1]) > 1e-4:
            out.append(r)
    return out


def values_of(sl):
    if "values" in sl:
        return [float(v) for v in sl["values"]]
    a, b, s = [float(v) for v in sl["range"]]
    n = int(round((b - a) / s))
    return [round(a + i * s, 6) for i in range(n + 1)]


def readout(sl, p, nroots=None):
    rows = []
    for lab, e in sl.get("readout", []):
        if str(e) == "roots":
            rows.append([str(lab), f"{nroots}개"])
        else:
            rows.append([str(lab), fmt(num(e, p))])
    return rows


def graph_panel(spec, uid):
    view = [float(v) for v in spec["view"]]
    if spec.get("equal"):
        # 가로·세로 눈금 간격을 같게: 원이 원으로, y=x가 45도로 보이도록 y 범위를 맞춘다
        mid = (view[2] + view[3]) / 2
        half = (view[1] - view[0]) * (H - 2 * PAD) / (W - 2 * PAD) / 2
        view[2], view[3] = mid - half, mid + half
    pn = Panel(view)
    cid = f"c{uid}"
    clip, top, _ = layer(pn, spec)
    head = (f'<svg viewBox="0 0 {W} {H}" role="img"><defs><clipPath id="{cid}">'
            f'<rect x="{PAD}" y="{PAD}" width="{W-2*PAD}" height="{H-2*PAD}"/></clipPath></defs>'
            f'{axes(pn, spec.get("xticks"), spec.get("yticks"))}<g clip-path="url(#{cid})">{clip}<g class="dynclip"></g></g>{top}<g class="dyntop"></g></svg>')
    out = {"svg": head, "label": spec.get("label", "")}
    sl = spec.get("slider")
    if sl:
        frames = []
        for v in values_of(sl):
            c2, t2, nr = layer(pn, sl, v, dyn=True)
            frames.append({"clip": c2, "top": t2, "read": readout(sl, v, nr)})
        out["slider"] = {"name": sl["name"], "values": [fmt(v) for v in values_of(sl)], "frames": frames}
    return out


def numberline_panel(spec, uid):
    h = 110
    pn = Panel([spec["view"][0], spec["view"][1], -1, 1], h=h)
    y = 58
    s = tick_step(pn.x1 - pn.x0)
    parts = [f'<line class="ax" x1="{PAD-4}" y1="{y}" x2="{W-PAD+4}" y2="{y}"/>',
             f'<path class="axh" d="M{W-PAD+4},{y} l-7,-4 v8 z"/>']
    k = math.ceil(pn.x0 / s)
    while k * s < pn.x1:
        v = k * s
        x = pn.px(v)
        parts.append(f'<line class="ax" x1="{x:.1f}" y1="{y-4}" x2="{x:.1f}" y2="{y+4}"/>')
        parts.append(f'<text class="tk" x="{x:.1f}" y="{y+18}" text-anchor="middle">{fmt(v)}</text>')
        k += 1
    sl = spec["slider"]
    vals = values_of(sl)
    pos = [num(sl["pos"], v) for v in vals]
    vexpr = sp.diff(expr(sl["pos"]), P)
    frames = []
    for i, v in enumerate(vals):
        ghosts = "".join(f'<circle class="dt ghost" cx="{pn.px(q):.1f}" cy="{y}" r="3"/>' for q in pos[:i])
        x = pn.px(pos[i])
        vel = float(vexpr.subs(P, v))
        arrow = ""
        if abs(vel) > 1e-9:
            dx = 26 if vel > 0 else -26
            arrow = (f'<line class="ln accent" x1="{x:.1f}" y1="{y-16}" x2="{x+dx:.1f}" y2="{y-16}"/>'
                     f'<path class="arr" d="M{x+dx:.1f},{y-16} l{-7 if dx>0 else 7},-4 v8 z"/>')
        top = ghosts + f'<circle class="dt f acc" cx="{x:.1f}" cy="{y}" r="6"/>' + arrow
        frames.append({"clip": "", "top": top, "read": readout(sl, v)})
    svg = f'<svg viewBox="0 0 {W} {h}" role="img">{"".join(parts)}<g class="dynclip"></g><g class="dyntop"></g></svg>'
    return {"svg": svg, "label": spec.get("label", ""),
            "slider": {"name": sl["name"], "values": [fmt(v) for v in vals], "frames": frames}}


def rect_panel(spec, uid):
    x, y, w, h, dw, dh = 40, 70, 200, 120, 50, 40
    parts = [
        f'<rect class="rc" x="{x}" y="{y}" width="{w}" height="{h}"/>',
        f'<rect class="rc acc" x="{x+w}" y="{y}" width="{dw}" height="{h}"/>',
        f'<rect class="rc acc" x="{x}" y="{y-dh}" width="{w}" height="{dh}"/>',
        f'<rect class="rc corner" x="{x+w}" y="{y-dh}" width="{dw}" height="{dh}"/>',
        f'<text class="lb" x="{x+w/2}" y="{y+h/2+5}" text-anchor="middle">f·g</text>',
        f'<text class="lb" x="{x+w+dw/2}" y="{y+h/2+5}" text-anchor="middle">Δf·g</text>',
        f'<text class="lb" x="{x+w/2}" y="{y-dh/2+5}" text-anchor="middle">f·Δg</text>',
        f'<text class="lb sm" x="{x+w+dw/2}" y="{y-dh/2+5}" text-anchor="middle">Δf·Δg</text>',
        f'<text class="tk" x="{x+w/2}" y="{y+h+18}" text-anchor="middle">f</text>',
        f'<text class="tk" x="{x+w+dw/2}" y="{y+h+18}" text-anchor="middle">Δf</text>',
        f'<text class="tk" x="{x-8}" y="{y+h/2+4}" text-anchor="end">g</text>',
        f'<text class="tk" x="{x-8}" y="{y-dh/2+4}" text-anchor="end">Δg</text>',
    ]
    return {"svg": f'<svg viewBox="0 0 {W} {H}" role="img">{"".join(parts)}</svg>', "label": spec.get("label", "")}


def area_panel(spec, uid):
    """넓이 모형: 가로 cols, 세로 rows, 칸 글자 cells. hi는 강조 칸, corner는 붉은 칸."""
    cols, rows, cells = spec["cols"], spec["rows"], spec.get("cells", [])
    tw = sum(float(c[1]) for c in cols)
    th = sum(float(r[1]) for r in rows)
    L, T = 42, 30
    sc = min((W - L - 18) / tw, (H - T - 14) / th)
    x0 = L + ((W - L - 18) - tw * sc) / 2
    y0 = T
    hi = {tuple(h) for h in spec.get("hi", [])}
    cor = {tuple(h) for h in spec.get("corner", [])}
    parts = []
    y = y0
    for i, r in enumerate(rows):
        hgt = float(r[1]) * sc
        x = x0
        for j, c in enumerate(cols):
            wid = float(c[1]) * sc
            cls = "rc" + (" acc" if (i, j) in hi else "") + (" corner" if (i, j) in cor else "")
            parts.append(f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{wid:.1f}" height="{hgt:.1f}"/>')
            if i < len(cells) and j < len(cells[i]) and str(cells[i][j]):
                fs = " sm" if min(wid, hgt) < 34 else ""
                parts.append(f'<text class="lb{fs}" x="{x+wid/2:.1f}" y="{y+hgt/2+5:.1f}" text-anchor="middle">{esc(cells[i][j])}</text>')
            if i == 0:
                parts.append(f'<text class="tk" x="{x+wid/2:.1f}" y="{y0-9:.1f}" text-anchor="middle">{esc(c[0])}</text>')
            x += wid
        parts.append(f'<text class="tk" x="{x0-8:.1f}" y="{y+hgt/2+4:.1f}" text-anchor="end">{esc(r[0])}</text>')
        y += hgt
    h = int(y + 12)
    return {"svg": f'<svg viewBox="0 0 {W} {h}" role="img">{"".join(parts)}</svg>', "label": spec.get("label", "")}


def ineq_panel(spec, uid):
    """수직선 위 구간 막대. 행마다 seg/segs: [a, b, 끝a, 끝b] (a·b에 inf, -inf 가능, 끝은 o 열림 / c 닫힘)."""
    rows = spec.get("rows", [])
    gap, top0 = 34, 30
    yax = top0 + gap * len(rows) + 6
    h = yax + 30
    pn = Panel([spec["view"][0], spec["view"][1], -1, 1], h=h)
    parts = [f'<line class="ax" x1="{PAD-4}" y1="{yax}" x2="{W-PAD+4}" y2="{yax}"/>',
             f'<path class="axh" d="M{W-PAD+4},{yax} l-7,-4 v8 z"/>']
    s = float(spec.get("step", tick_step(pn.x1 - pn.x0)))
    k = math.ceil(pn.x0 / s)
    while k * s < pn.x1:
        v = k * s
        x = pn.px(v)
        parts.append(f'<line class="ax" x1="{x:.1f}" y1="{yax-4}" x2="{x:.1f}" y2="{yax+4}"/>')
        parts.append(f'<text class="tk" x="{x:.1f}" y="{yax+18}" text-anchor="middle">{fmt(v)}</text>')
        k += 1
    guides = set()
    for i, r in enumerate(rows):
        y = top0 + gap * i
        st = r.get("style", "acc" if r.get("acc") else "soft")
        parts.append(f'<text class="lb sm" x="{PAD}" y="{y-9}">{esc(r.get("label", ""))}</text>')
        for sg in r.get("segs", [r["seg"]] if "seg" in r else []):
            a, b = sg[0], sg[1]
            ea, eb = (sg[2] if len(sg) > 2 else "c"), (sg[3] if len(sg) > 3 else "c")
            xa = PAD - 2 if str(a) == "-inf" else pn.px(num(a))
            xb = W - PAD + 2 if str(b) == "inf" else pn.px(num(b))
            parts.append(f'<line class="ln bar {st}" x1="{xa:.1f}" y1="{y}" x2="{xb:.1f}" y2="{y}"/>')
            if str(a) == "-inf":
                parts.append(f'<path class="arr {st}" d="M{xa-4:.1f},{y} l8,-5 v10 z"/>')
            else:
                guides.add(round(xa, 1))
                parts.append(f'<circle class="dt {"o" if ea == "o" else "f"} {st}" cx="{xa:.1f}" cy="{y}" r="5"/>')
            if str(b) == "inf":
                parts.append(f'<path class="arr {st}" d="M{xb+4:.1f},{y} l-8,-5 v10 z"/>')
            else:
                guides.add(round(xb, 1))
                parts.append(f'<circle class="dt {"o" if eb == "o" else "f"} {st}" cx="{xb:.1f}" cy="{y}" r="5"/>')
        for pt in r.get("pts", []):
            x = pn.px(num(pt[0]))
            parts.append(f'<circle class="dt f {st}" cx="{x:.1f}" cy="{y}" r="5"/>')
            guides.add(round(x, 1))
    g = "".join(f'<line class="ln dash" x1="{x}" y1="{top0-6}" x2="{x}" y2="{yax}"/>' for x in sorted(guides))
    for m in spec.get("marks", []):
        x = pn.px(num(m[0]))
        parts.append(f'<text class="lb sm" x="{x:.1f}" y="{yax-8}" text-anchor="middle">{esc(m[1])}</text>')
    return {"svg": f'<svg viewBox="0 0 {W} {h}" role="img">{g}{"".join(parts)}</svg>', "label": spec.get("label", "")}


def tree_paths(spec):
    if "levels" in spec:
        paths = [[]]
        for lv in spec["levels"]:
            paths = [pth + [str(v)] for pth in paths for v in lv]
        return paths
    items, depth, rep = [str(v) for v in spec["items"]], int(spec["depth"]), spec.get("repeat", False)
    paths = [[]]
    for _ in range(depth):
        paths = [pth + [v] for pth in paths for v in items if rep or v not in pth]
    return paths


def tree_panel(spec, uid):
    """수형도: levels(곱의 법칙) 또는 items·depth(순열). combo: true면 순서만 바뀐 경우를 흐리게."""
    paths = tree_paths(spec)
    depth = len(paths[0])
    n = len(paths)
    rowh = 20 if n <= 12 else 15
    foot = spec.get("count")
    h = max(120, n * rowh + 24) + (20 if foot else 0)
    xs = [22 + (k + 1) * (W - 120) / depth for k in range(depth)]
    leafx = W - 64
    ys = [14 + rowh * (i + 0.5) for i in range(n)]  # 맨 아래 20px는 개수 글자 자리
    parts, seen, cnt = [], set(), 0
    combo = spec.get("combo", False)
    sep = spec.get("sep", "")
    # 각 단계의 마디: 같은 접두사를 가진 잎들의 가운데에 둔다
    nodes = {}
    for i, pth in enumerate(paths):
        for k in range(depth):
            key = tuple(pth[:k + 1])
            nodes.setdefault(key, []).append(ys[i])
    rooty = (ys[0] + ys[-1]) / 2
    parts.append(f'<circle class="dt f" cx="14" cy="{rooty:.1f}" r="3"/>')
    for key, yl in nodes.items():
        k = len(key) - 1
        y = (yl[0] + yl[-1]) / 2
        px_ = 14 if k == 0 else xs[k - 1] + 10
        py_ = rooty if k == 0 else (nodes[key[:-1]][0] + nodes[key[:-1]][-1]) / 2
        parts.append(f'<line class="ln tr" x1="{px_:.1f}" y1="{py_:.1f}" x2="{xs[k]-10:.1f}" y2="{y:.1f}"/>')
        parts.append(f'<text class="lb sm" x="{xs[k]:.1f}" y="{y+4:.1f}" text-anchor="middle">{esc(key[-1])}</text>')
    for i, pth in enumerate(paths):
        sig = tuple(sorted(pth)) if combo else tuple(pth)
        dup = combo and sig in seen
        seen.add(sig)
        if not dup:
            cnt += 1
        cls = "lb sm" + (" dup" if dup else (" accf" if combo else ""))
        parts.append(f'<text class="{cls}" x="{leafx:.1f}" y="{ys[i]+4:.1f}">{esc(sep.join(pth))}</text>')
    if foot:
        parts.append(f'<text class="tk" x="{W-8}" y="{h-6}" text-anchor="end">{esc(foot.replace("{n}", str(n)).replace("{c}", str(cnt)))}</text>')
    return {"svg": f'<svg viewBox="0 0 {W} {h}" role="img">{"".join(parts)}</svg>', "label": spec.get("label", "")}


def ptree_panel(spec, uid):
    """확률의 수형도(두 단계): first [[이름, 확률], ...], second 첫 가지마다 [[이름, 확률], ...], leaf 잎 글자, hi 강조할 잎 번호."""
    first, second = spec["first"], spec["second"]
    leaves = [(i, j) for i in range(len(first)) for j in range(len(second[i]))]
    n = len(leaves)
    rowh = 30
    h = n * rowh + 20
    x0, x1, x2, xl = 16, 118, 220, 248
    ys = [10 + rowh * (k + 0.5) for k in range(n)]
    hi = set(spec.get("hi", []))
    leaf = [str(v) for v in spec.get("leaf", [])]
    parts = []
    y_mid = {}
    k = 0
    for i in range(len(first)):
        cnt = len(second[i])
        y_mid[i] = (ys[k] + ys[k + cnt - 1]) / 2
        k += cnt
    rooty = (ys[0] + ys[-1]) / 2
    parts.append(f'<circle class="dt f" cx="{x0}" cy="{rooty:.1f}" r="3"/>')
    for i, (name, pr) in enumerate(first):
        y = y_mid[i]
        parts.append(f'<line class="ln tr" x1="{x0+3}" y1="{rooty:.1f}" x2="{x1-14}" y2="{y:.1f}"/>')
        parts.append(f'<text class="lb sm" x="{(x0+x1)/2-4:.1f}" y="{(rooty+y)/2-5:.1f}" text-anchor="middle">{esc(pr)}</text>')
        parts.append(f'<text class="lb" x="{x1}" y="{y+5:.1f}" text-anchor="middle">{esc(name)}</text>')
    k = 0
    for i in range(len(first)):
        for j, (name, pr) in enumerate(second[i]):
            y = ys[k]
            on = k in hi
            parts.append(f'<line class="ln {"mp acc" if on else "tr"}" x1="{x1+14}" y1="{y_mid[i]:.1f}" x2="{x2-14}" y2="{y:.1f}"/>')
            parts.append(f'<text class="lb sm" x="{(x1+x2)/2+2:.1f}" y="{(y_mid[i]+y)/2-5:.1f}" text-anchor="middle">{esc(pr)}</text>')
            parts.append(f'<text class="lb{" accf" if on else ""}" x="{x2}" y="{y+5:.1f}" text-anchor="middle">{esc(name)}</text>')
            if k < len(leaf):
                parts.append(f'<text class="lb sm{" accf" if on else ""}" x="{xl}" y="{y+4:.1f}">{esc(leaf[k])}</text>')
            k += 1
    if spec.get("count"):
        parts.append(f'<text class="tk" x="{W-8}" y="{h-4}" text-anchor="end">{esc(spec["count"])}</text>')
    return {"svg": f'<svg viewBox="0 0 {W} {h}" role="img">{"".join(parts)}</svg>', "label": spec.get("label", "")}


VENN_REG = {"a": (1, 0), "b": (0, 1), "ab": (1, 1), "u": (0, 0), "p": (1, 1), "q": (0, 1)}


def venn_panel(spec, uid):
    """벤 다이어그램: sets [A, B], shade 영역 목록(a, b, ab, u), items 영역별 원소. nested: true면 A⊂B."""
    h = 200
    nested = spec.get("nested", False)
    single = spec.get("single", False)
    if single:
        A = B = (180, 102, 66)
        pos = {"p": (180, 102), "u": (40, h - 30)}
    elif nested:
        A, B = (168, 112, 44), (186, 100, 82)
        pos = {"p": (168, 112), "q": (236, 92), "u": (40, h - 30)}
    else:
        A, B = (138, 100, 64), (222, 100, 64)
        pos = {"a": (110, 100), "ab": (180, 100), "b": (250, 100), "u": (40, h - 30)}
    names = spec.get("sets", ["A", "B"])
    ca = f'<circle cx="{A[0]}" cy="{A[1]}" r="{A[2]}"'
    cb = f'<circle cx="{B[0]}" cy="{B[1]}" r="{B[2]}"'
    defs = [f'<clipPath id="vb{uid}">{cb}/></clipPath>']
    body = []
    for k, reg in enumerate(spec.get("shade", [])):
        ia, ib = VENN_REG[reg]
        mid = f"vm{uid}_{k}"
        if (ia, ib) == (1, 1):
            m = f'<g clip-path="url(#vb{uid})">{ca} fill="#fff"/></g>'
        elif (ia, ib) == (1, 0):
            m = f'{ca} fill="#fff"/>{cb} fill="#000"/>'
        elif (ia, ib) == (0, 1):
            m = f'{cb} fill="#fff"/>{ca} fill="#000"/>'
        else:
            m = f'<rect x="14" y="14" width="{W-28}" height="{h-28}" fill="#fff"/>{ca} fill="#000"/>{cb} fill="#000"/>'
        defs.append(f'<mask id="{mid}">{m}</mask>')
        body.append(f'<rect class="vsh" x="14" y="14" width="{W-28}" height="{h-28}" mask="url(#{mid})"/>')
    body.append(f'<rect class="vu" x="14" y="14" width="{W-28}" height="{h-28}" rx="6"/>')
    body.append(f'{ca} class="vc"/>' + ("" if single else f'{cb} class="vc"/>'))
    body.append(f'<text class="lb" x="24" y="32">{esc(spec.get("universe", "U"))}</text>')
    if single:
        body.append(f'<text class="lb" x="{A[0]-A[2]+4}" y="{A[1]-A[2]+12}">{esc(names[0])}</text>')
    elif nested:
        body.append(f'<text class="lb" x="{A[0]-8}" y="{A[1]-A[2]+16}">{esc(names[0])}</text>')
        body.append(f'<text class="lb" x="{B[0]-8}" y="{B[1]-B[2]+16}">{esc(names[1])}</text>')
    else:
        body.append(f'<text class="lb" x="{A[0]-A[2]+6}" y="{A[1]-A[2]+10}">{esc(names[0])}</text>')
        body.append(f'<text class="lb" x="{B[0]+B[2]-16}" y="{B[1]-B[2]+10}">{esc(names[1])}</text>')
    for reg, items in (spec.get("items") or {}).items():
        x0, y0 = pos[reg]
        items = [str(v) for v in items]
        for j, it in enumerate(items):
            y = y0 + (j - (len(items) - 1) / 2) * 17 + 5
            body.append(f'<text class="lb sm" x="{x0}" y="{y:.1f}" text-anchor="middle">{esc(it)}</text>')
    return {"svg": f'<svg viewBox="0 0 {W} {h}" role="img"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>',
            "label": spec.get("label", "")}


def map_panel(spec, uid):
    """대응 그림: sets 열(2~3개), maps 이웃한 열 사이의 화살표 [[원소, 원소], ...]. hi는 강조할 화살표."""
    cols = [[str(v) for v in c] for c in spec["sets"]]
    names = spec.get("names", ["X", "Y", "Z"])
    xs = [100, 260] if len(cols) == 2 else [62, 180, 298]
    gap = 26
    ry = max(46, max(len(c) for c in cols) * gap / 2 + 18)
    h = int(ry * 2 + 44)
    cy = 30 + ry
    pos = []
    parts = [f'<defs><marker id="ar{uid}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L8,4 L0,8 z" class="arh"/></marker>'
             f'<marker id="aa{uid}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L8,4 L0,8 z" class="arh acc"/></marker></defs>']
    for k, c in enumerate(cols):
        parts.append(f'<ellipse class="vc" cx="{xs[k]}" cy="{cy:.1f}" rx="34" ry="{ry:.1f}"/>')
        parts.append(f'<text class="lb" x="{xs[k]}" y="18" text-anchor="middle">{esc(names[k])}</text>')
        ys = {v: cy + (j - (len(c) - 1) / 2) * gap for j, v in enumerate(c)}
        pos.append(ys)
        for v, y in ys.items():
            parts.append(f'<text class="lb sm" x="{xs[k]}" y="{y+4:.1f}" text-anchor="middle">{esc(v)}</text>')
    hi = {tuple(str(v) for v in a) for a in spec.get("hi", [])}
    for k, arrows in enumerate(spec.get("maps", [])):
        for a in arrows:
            fa, ta = str(a[0]), str(a[1])
            y1, y2 = pos[k][fa], pos[k + 1][ta]
            acc = (fa, ta) in hi
            parts.append(f'<line class="ln mp{" acc" if acc else ""}" x1="{xs[k]+14}" y1="{y1:.1f}" x2="{xs[k+1]-16}" y2="{y2:.1f}" marker-end="url(#{"aa" if acc else "ar"}{uid})"/>')
    if spec.get("note"):
        parts.append(f'<text class="tk" x="{W-8}" y="{h-6}" text-anchor="end">{esc(spec["note"])}</text>')
    return {"svg": f'<svg viewBox="0 0 {W} {h}" role="img">{"".join(parts)}</svg>', "label": spec.get("label", "")}


def build_figure(fig, uid):
    panels = []
    for i, ps in enumerate(fig["panels"]):
        kind = ps.get("kind", "graph")
        fn = {"graph": graph_panel, "numberline": numberline_panel, "rect": rect_panel,
              "area": area_panel, "ineq": ineq_panel, "tree": tree_panel,
              "venn": venn_panel, "map": map_panel, "ptree": ptree_panel}[kind]
        panels.append(fn(ps, f"{uid}{i}"))
    return {"id": fig["id"], "caption": fig.get("caption", ""), "panels": panels}
