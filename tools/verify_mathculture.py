"""수학과 문화 질문 은행의 수학 값 검산."""
import math
from fractions import Fraction as F

ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


def divsum(n):
    return sum(d for d in range(1, n) if n % d == 0)


# ---------- (1) 예술과 수학 ----------
scale, r = {}, F(1)
for name in ['도', '솔', '레', '라', '미', '시']:
    scale[name] = r
    r = r * F(3, 2)
    while r >= 2:
        r /= 2
chk('01-01 B1 Pythagorean ratios', scale == {'도': 1, '솔': F(3, 2), '레': F(9, 8), '라': F(27, 16), '미': F(81, 64), '시': F(243, 128)})
chk('01-01 B1 fa = 4/3 (fa x 3/2 = 2)', F(4, 3) * F(3, 2) == 2)
chk('01-01 fig dots', abs(81 / 64 - 1.265625) < 1e-9 and abs(243 / 128 - 1.898438) < 1e-6)
chk('01-01 B2 comma', abs(1.5 ** 12 - 129.75) < 0.01 and 2 ** 7 == 128 and abs(1.5 ** 12 / 128 - 1.0136) < 1e-3)
chk('01-01 B2 ET semitone/fifth', abs(2 ** (1 / 12) - 1.0595) < 1e-4 and abs(2 ** (7 / 12) - 1.4983) < 1e-4)
chk('01-01 B3 396; 352, 528, 176', 264 * F(3, 2) == 396 and 264 * F(4, 3) == 352 and 264 * 2 == 528 and 264 * F(2, 3) == 176)
interior = lambda n: F(180 * (n - 2), n)
chk('01-02 A1 interiors', [interior(n) for n in (3, 4, 5, 6)] == [60, 90, 108, 120])
tile = [n for n in range(3, 50) if 360 % interior(n) == 0]
chk('01-02 B1 only 3,4,6 tile', tile == [3, 4, 6] and 360 - 3 * 108 == 36)
chk('01-02 B3 8-gon 135, 12-gon 150', interior(8) == 135 and interior(12) == 150 and 360 % 135 != 0 and 360 % 150 != 0)
phi = (1 + 5 ** 0.5) / 2
chk('01-02 B2 golden ratio', abs(phi * phi - phi - 1) < 1e-12 and abs(phi - 1.618) < 1e-3 and abs(phi / 1 - 1 / (phi - 1)) < 1e-12)
chk('01-03 perfect 6, 28', divsum(6) == 6 and divsum(28) == 28)
chk('01-03 amicable 220/284', divsum(220) == 284 and divsum(284) == 220 and 220 + 284 == 504)
chk('01-03 divisor lists', [d for d in range(1, 220) if 220 % d == 0] == [1, 2, 4, 5, 10, 11, 20, 22, 44, 55, 110]
    and [d for d in range(1, 284) if 284 % d == 0] == [1, 2, 4, 71, 142])
fib = [1, 1]
while len(fib) < 6:
    fib.append(fib[-1] + fib[-2])
chk('01-03 B2 Fibonacci 1,1,2,3,5,8', fib == [1, 1, 2, 3, 5, 8])
chk('01-04 frames', 24 * 10 == 240 and 24 * 5 == 120)
chk('01-04 B1 1080, 803, 138', 1920 * 9 / 16 == 1080 and round(1920 / 2.39) == 803 and round((1080 - 1920 / 2.39) / 2) == 138)
chk('01-04 fig band', abs((1080 + 1920 / 2.39) / 2 - 941.7) < 0.1 and abs((1080 - 1920 / 2.39) / 2 - 138.3) < 0.1)
chk('01-04 B2 ~5000 years', abs(1.59e20 / 1e9 / (365.25 * 24 * 3600) - 5038) < 10)
chk('01-04 B3 16:9 etc', F(1920, 1280) == F(3, 2) and F(1920, 1200) == F(16, 10) and F(1920, 1440) == F(4, 3) and F(1920, 1080) == F(16, 9))

# ---------- (2) 생활과 수학 ----------
s = [8.6, 8.8, 8.7, 9.6, 6.9]
trim = lambda v: sum(sorted(v)[1:-1]) / (len(v) - 2)
chk('02-01 B1 8.52 vs 8.7', abs(sum(s) - 42.6) < 1e-9 and abs(sum(s) / 5 - 8.52) < 1e-9 and abs(trim(s) - 8.7) < 1e-9)
h = [9.1, 8.4, 8.8, 7.2, 8.6]
chk('02-01 B3 8.6; 8.42, 8.15, 8.725', abs(trim(h) - 8.6) < 1e-9 and abs(sum(h) / 5 - 8.42) < 1e-9 and abs((9.1 + 7.2) / 2 - 8.15) < 1e-9
    and abs((9.1 + 8.4 + 8.8 + 8.6) / 4 - 8.725) < 1e-9)
A1, A2, B1, B2 = F(10, 40), F(90, 300), F(70, 260), F(25, 80)
chk('02-01 B2 Simpson', B1 > A1 and B2 > A2 and F(100, 340) > F(95, 340) and round(float(F(100, 340)), 3) == 0.294
    and round(float(F(95, 340)), 3) == 0.279 and round(float(B1), 3) == 0.269 and float(B2) == 0.3125)
chk('02-01 C2 heart rate', 220 - 17 == 203 and round(203 * 0.6) == 122 and round(203 * 0.8) == 162)


def losing_positions(n=31, k=3):
    # 부르면 이기는 수(그 수를 부르고 나면 상대가 결국 n을 부르게 되는 수)
    win = {n - 1}
    for v in range(n - 2, 0, -1):
        if all(v + j in win or v + j >= n for j in range(1, k + 1)) is False:
            pass
    return sorted(range(n - 1, 0, -(k + 1)))


keys = losing_positions()
chk('02-02 B1 keys 2,6,...,30', keys == [2, 6, 10, 14, 18, 22, 26, 30] and all(x % 4 == 2 for x in keys))


def first_player_wins(n=31, k=3):
    # 동적 계획: pos = 마지막으로 부른 수, 차례인 사람이 이기면 True
    win = {}
    for pos in range(n - 1, -1, -1):
        moves = [pos + j for j in range(1, k + 1) if pos + j <= n]
        win[pos] = any((m != n) and not win.get(m, False) for m in moves)
    return win


w = first_player_wins()
chk('02-02 key numbers are losing for the mover after', all(not w[x] for x in keys) and w[0])
chk('02-02 B2 1-0.99^100, ^300', round(1 - 0.99 ** 100, 3) == 0.634 and round(1 - 0.99 ** 300, 3) == 0.951)
d = [8, 8, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
ws = sum(x * (1 if i % 2 == 0 else 3) for i, x in enumerate(d))
chk('02-03 B1 EAN sum 127, check 3', ws == 127 and (10 - ws % 10) % 10 == 3 and sum(d[0::2]) == 28 and sum(d[1::2]) * 3 == 99)
d2 = d.copy(); d2[4] = 7
chk('02-03 B1 error detected', (sum(x * (1 if i % 2 == 0 else 3) for i, x in enumerate(d2)) + 3) % 10 != 0)
chk('02-03 A1 clock', (10 + 5) % 12 == 3)
dec = lambda t, k: ''.join(chr((ord(c) - 65 - k) % 26 + 65) for c in t)
enc = lambda t, k: ''.join(chr((ord(c) - 65 + k) % 26 + 65) for c in t)
chk('02-03 B3 FDW -> CAT; distractors', dec('FDW', 3) == 'CAT' and enc('FDW', 3) == 'IGZ' and dec('FDW', 2) == 'DBU' and enc('CAT', 3) == 'FDW')
chk('02-03 B2 17x23=391', 17 * 23 == 391)
prof = [(6, 'ABC'), (5, 'CBA'), (4, 'BCA')]
first = {c: sum(n for n, p in prof if p[0] == c) for c in 'ABC'}
borda = {c: sum(n * (2 - p.index(c)) for n, p in prof) for c in 'ABC'}
pair = lambda x, y: sum(n for n, p in prof if p.index(x) < p.index(y))
runoff = {c: sum(n for n, p in prof if min(('A', 'C'), key=p.index) == c) for c in 'AC'}
chk('02-04 plurality A', first == {'A': 6, 'B': 4, 'C': 5})
chk('02-04 runoff C 9:6', runoff == {'A': 6, 'C': 9})
chk('02-04 Borda A12 B19 C14', borda == {'A': 12, 'B': 19, 'C': 14})
chk('02-04 Condorcet B', pair('B', 'A') == 9 and pair('B', 'C') == 10)

# ---------- (3) 사회와 수학 ----------
chk('03-01 lcm 60, 12, 18980', math.lcm(10, 12) == 60 and math.lcm(4, 6) == 12 and math.lcm(260, 365) == 18980 and 18980 // 365 == 52)
gan, ji = '갑을병정무기경신임계', '자축인묘진사오미신유술해'
name = lambda y: gan[(y - 4) % 10] + ji[(y - 4) % 12]
chk('03-01 2026 병오, next 2086', name(2026) == '병오' and name(2086) == '병오' and all(name(y) != '병오' for y in range(2027, 2086)))
pairs = {(i % 10, i % 12) for i in range(120)}
chk('03-01 only 60 pairs, same parity', len(pairs) == 60 and all(a % 2 == b % 2 for a, b in pairs))
chk('03-01 B3 distractors', name(2038)[1] == '오' and name(2036)[0] == '병' and name(2038) != '병오' and name(2036) != '병오')
chk('03-02 A1 1011b', int('1011', 2) == 11)
chk('03-02 B1 63, 15, 255', 2 ** 6 - 1 == 63 and 2 ** 4 - 1 == 15 and 2 ** 8 - 1 == 255 and 2 ** 8 == 256)
chk('03-02 B2 dots 1,2,4 -> 11', 2 ** 0 + 2 ** 1 + 2 ** 3 == 11)
chk('03-03 A1 counts', '축제 재미 공연 재미 음식 재미 공연'.split().count('재미') == 3 and '축제 재미 공연 재미 음식 재미 공연'.split().count('공연') == 2)
sc = {'A': [5, 2, 1, 4], 'B': [3, 4, 4, 3], 'C': [2, 5, 5, 3]}
w1, w2 = [0.3, 0.2, 0.3, 0.2], [0.5, 0.1, 0.1, 0.3]
tot = lambda w: {k: round(sum(a * b for a, b in zip(v, w)), 6) for k, v in sc.items()}
chk('03-04 B1 (가) 3.0 3.5 3.7', tot(w1) == {'A': 3.0, 'B': 3.5, 'C': 3.7})
chk('03-04 B1 (나) 4.0 3.2 2.9', tot(w2) == {'A': 4.0, 'B': 3.2, 'C': 2.9})
chk('03-04 A1 86', 80 * 0.4 + 90 * 0.6 == 86)
chk('03-04 B2 shoes', 36 // 6 * 30000 == 180000 and 36 // 18 * 60000 == 120000 and 180000 / 36 == 5000 and round(120000 / 36) == 3333)
chk('03-04 B3 4.2; 3.8', abs(0.4 * 3 + 0.6 * 5 - 4.2) < 1e-12 and abs(0.6 * 3 + 0.4 * 5 - 3.8) < 1e-12 and (3 + 5) / 2 == 4)

# ---------- (4) 환경과 수학 ----------
chk('04-01 A1 1.568', 3136 / 2000 == 1.568)
chk('04-01 B1 -34.5%, salt ~8g', round((4789 - 3136) / 4789, 3) == 0.345 and round(3136 * 2.54) == 7965)
chk('04-01 B2 90%, 45%', 1800 / 2000 == 0.9 and 900 / 2000 == 0.45)
chk('04-01 B3 30%', 600 / 2000 == 0.3 and round(2000 / 600 * 100) == 333)
chk('04-02 B1 1.75 ppm/yr', round((432.3 - 313) / 68, 2) == 1.75)
chk('04-02 B2 380, 95, 2850', 5 * 2 * 190 == 1900 and abs(1900 * 0.2 - 380) < 1e-9 and abs(1900 * 0.05 - 95) < 1e-9 and abs(10 * (380 - 95) - 2850) < 1e-9)
n = math.ceil((450 - 432.3) / 2.5)
chk('04-02 B3 2034; 2030 at 5ppm', n == 8 and 2026 + n == 2034 and 432.3 + 2.5 * 7 < 450 and 2026 + math.ceil((450 - 432.3) / 5) == 2030)
chk('04-03 units', 100 * 100 == 10000 and 1000 * 1000 // 10000 == 100)
chk('04-03 B1 109000 km2, -38%', 10900000 // 100 == 109000 and round((1760 - 1090) / 1760, 2) == 0.38)
chk('04-03 B2 410', 1090 - 680 == 410)
chk('04-04 A1 60', F(3, 5) * 100 == 60)
chk('04-04 B1 250', 50 * 60 / 12 == 250)
chk('04-04 B2 28.2%', round(48646 / 172620, 3) == 0.282)
chk('04-04 B3 200', 40 * 50 / 10 == 200)
chk('04-04 basic 1/4', F(5, 20) == F(1, 4))

bad = [nm for nm, v in ok if not v]
print(f'검산 {len(ok)}개 중 통과 {len(ok) - len(bad)}개')
for nm in bad:
    print('FAIL', nm)
