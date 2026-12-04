"""실용 통계 질문 은행의 수학 값 검산."""
import math
import statistics as stt
from fractions import Fraction as F
from math import comb

import scipy.stats as st

ok = []


def chk(name, cond):
    ok.append((name, bool(cond)))


# ---------- (1) 통계와 통계적 문제 ----------
tfr = {2015: 1.24, 2016: 1.17, 2017: 1.05, 2018: 0.98, 2019: 0.92, 2020: 0.84, 2021: 0.81, 2022: 0.78,
       2023: 0.72, 2024: 0.75, 2025: 0.80}
chk('01-01 lowest 2023, then up two years', min(tfr, key=tfr.get) == 2023 and tfr[2024] > tfr[2023] and tfr[2025] > tfr[2024])
drops = [round(tfr[y - 1] - tfr[y], 2) for y in range(2016, 2024)]
chk('01-01 B3 drops 2016-2023 not all > 0.1', all(d > 0 for d in drops) and not all(d > 0.1 for d in drops) and drops[-1] == 0.06)
chk('01-01 basic min 6 max 8', min([6, 7, 7, 8, 6]) == 6 and max([6, 7, 7, 8, 6]) == 8)
chk('01-03 strata 1/10', [200 // 10, 240 // 10, 160 // 10] == [20, 24, 16] and 200 + 240 + 160 == 600 and 20 + 24 + 16 == 60)
chk('01-03 systematic interval 10', 600 // 60 == 10)

# ---------- (2) 자료의 수집과 정리 ----------
c2f = lambda c: c * 9 / 5 + 32
chk('02-01 B2 10C=50F, 20C=68F, not double', c2f(10) == 50 and c2f(20) == 68 and c2f(20) != 2 * c2f(10))
chk('02-01 A2 mean of 7,10 = 8.5', (7 + 10) / 2 == 8.5)
d = [3, 5, 5, 7, 20]
chk('02-04 A1 mean 8 median 5 mode 5', stt.mean(d) == 8 and stt.median(d) == 5 and stt.mode(d) == 5)
A = [3, 4, 4, 5, 5, 5, 6, 6, 7]
B = [0, 0, 1, 2, 5, 8, 9, 10, 10]
chk('02-04 B1 means 5, sd 1.2 / 4.3', stt.mean(A) == 5 and stt.mean(B) == 5 and abs(stt.stdev(A) - 1.2) < 0.05 and abs(stt.stdev(B) - 4.3) < 0.05)
u = [3, 3, 4, 4, 5, 5, 5, 6, 6, 60]
chk('02-04 B2 mean 10.1 median 5; 9 below mean', sum(u) == 101 and stt.mean(u) == 10.1 and stt.median(u) == 5 and sum(v < 10.1 for v in u) == 9)
q1, _, q3 = stt.quantiles(u, n=4)
chk('02-04 B2 IQR small vs range 57', q3 - q1 < 5 and max(u) - min(u) == 57)
h = [2, 3, 4, 5, 100]
chk('02-04 B3 mean 22.8 range 98 median 4', stt.mean(h) == 22.8 and max(h) - min(h) == 98 and stt.median(h) == 4 and sum(v > 22.8 for v in h) == 1)
chk('02-04 basic mean 4 median 3', stt.mean([1, 2, 3, 4, 10]) == 4 and stt.median([1, 2, 3, 4, 10]) == 3)
chk('02-04 A2 quintile values bracket mean', 1552 < 7427 < 17338)

# ---------- (3) 자료의 분석 ----------
chk('03-01 68-95-99.7', [round(st.norm.cdf(k) - st.norm.cdf(-k), 3) for k in (1, 2, 3)] == [0.683, 0.954, 0.997])
chk('03-01 A2 158-182 is +-2 sd', (158 - 170) / 6 == -2 and (182 - 170) / 6 == 2)
chk('03-01 B2 t crit n=5,10,30; z', [round(st.t.ppf(.975, n - 1), 3) for n in (5, 10, 30)] == [2.776, 2.262, 2.045]
    and round(st.norm.ppf(.975), 2) == 1.96)
chk('03-01 F2 readout table n=2,3', round(st.t.ppf(.975, 1), 3) == 12.706 and round(st.t.ppf(.975, 2), 3) == 4.303)
chk('03-01 F1 peak 1/(0.5 sqrt(2pi)) = 0.7979', round(1 / (0.5 * math.sqrt(2 * math.pi)), 4) == 0.7979)
t24 = st.t.ppf(.975, 24)
lo, hi = 4.2 - t24 * 1.5 / 5, 4.2 + t24 * 1.5 / 5
chk('03-02 B1 CI 3.58-4.82', round(lo, 2) == 3.58 and round(hi, 2) == 4.82)
t99 = st.t.ppf(.975, 99)
chk('03-02 B2 n=100 CI 3.90-4.50', round(4.2 - t99 * 0.15, 2) == 3.90 and round(4.2 + t99 * 0.15, 2) == 4.50)
t24b = st.t.ppf(.995, 24)
chk('03-02 B2 99% CI 3.36-5.04', round(4.2 - t24b * 0.3, 2) == 3.36 and round(4.2 + t24b * 0.3, 2) == 5.04)
chk('03-02 basic length 1.2 mid 4.2', round(4.8 - 3.6, 10) == 1.2 and round((3.6 + 4.8) / 2, 10) == 4.2)
e = 1.96 * math.sqrt(0.54 * 0.46 / 1000)
chk('03-03 B1 CI 0.509-0.571', round(0.54 - e, 3) == 0.509 and round(0.54 + e, 3) == 0.571 and 0.54 - e > 0.5)
chk('03-03 n=1000 margin 3.1%p', round(1.96 * math.sqrt(0.25 / 1000) * 100, 1) == 3.1)
eA, eB = 1.96 * math.sqrt(.41 * .59 / 1000), 1.96 * math.sqrt(.38 * .62 / 1000)
chk('03-03 B2 overlap, A 38-44, B 35-41', 0.41 - eA < 0.38 + eB and round((0.41 - eA) * 100) == 38 and round((0.41 + eA) * 100) == 44
    and round((0.38 - eB) * 100) == 35 and round((0.38 + eB) * 100) == 41)
chk('03-03 fig values', abs(0.41 - eA - 0.3795) < 1e-3 and abs(0.41 + eA - 0.4405) < 1e-3 and abs(0.38 - eB - 0.3499) < 1e-3 and abs(0.38 + eB - 0.4101) < 1e-3)
chk('03-03 B3 halve length -> 4n', math.sqrt(4) == 2)
chk('03-03 basic 0.4', F(200, 500) == F(2, 5))
chk('03-04 A2 coin 16+ of 20 ~ 0.006', round(sum(comb(20, k) for k in range(16, 21)) / 2 ** 20, 3) == 0.006)
tst = (49.2 - 50) / (1.6 / math.sqrt(16))
chk('03-04 B1 t=-2, p~0.032', abs(tst + 2) < 1e-12 and round(st.t.cdf(tst, 15), 3) == 0.032)
chk('03-04 B1 crit -1.753', round(st.t.ppf(0.05, 15), 3) == -1.753)
chk('03-04 B2 p~0.17', round(st.t.cdf((49.6 - 50) / 0.4, 15), 2) == 0.17)
chk('03-04 B3 0.03 < 0.05', 0.03 < 0.05)

# ---------- (4) 통계적 탐구 ----------
e4 = 1.96 * math.sqrt(0.35 * 0.65 / 120)
chk('04-01 B2 42/120=0.35, CI 0.265-0.435 < 0.5', F(42, 120) == F(7, 20) and round(0.35 - e4, 3) == 0.265 and round(0.35 + e4, 3) == 0.435 and 0.35 + e4 < 0.5)
chk('04-01 strata 40 x 3', 40 * 3 == 120)
chk('04-02 B1 18+12=30, diff 3', 18 + 12 == 30 and 78 - 75 == 3)

bad = [nm for nm, v in ok if not v]
print(f'검산 {len(ok)}개 중 통과 {len(ok) - len(bad)}개')
for nm in bad:
    print('FAIL', nm)
