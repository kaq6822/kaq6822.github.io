"""반복 시뮬레이션 데이터와 잡음 섞인 데이터의 압축률 비교.
TimescaleDB 자체가 아니라, 같은 계열 알고리즘(Gorilla XOR)과 zlib로 경향만 본다."""
import math, random, struct, zlib

N = 1000          # TimescaleDB 배치 크기와 같은 1,000행
BATCHES = 50
random.seed(42)

def bits(x): return struct.unpack(">Q", struct.pack(">d", x))[0]

def gorilla_bits(vals):
    """Gorilla 논문 방식의 부동소수점 XOR 인코딩 크기(비트)."""
    total, prev = 64, bits(vals[0])
    pl = pt = None
    for v in vals[1:]:
        b = bits(v); x = b ^ prev; prev = b
        if x == 0:
            total += 1; continue
        lead = min(64 - x.bit_length(), 31)
        trail = (x & -x).bit_length() - 1
        if pl is not None and lead >= pl and trail >= pt:
            total += 2 + (64 - pl - pt)
        else:
            total += 2 + 5 + 6 + (64 - lead - trail)
            pl, pt = lead, trail
    return total

CAP = [(60, 1), (30, 2), (20, 3), (15, 4), (12, 5), (10, 6), (8, 7), (7, 8), (6, 10), (5, 12), (4, 15), (3, 20), (2, 30), (1, 60)]

def dod_bytes(vals):
    """정수 delta-of-delta + zigzag + simple8b(+RLE) 크기(바이트) 추정."""
    d = [b - a for a, b in zip([0] + vals, vals)]
    dd = [b - a for a, b in zip([0] + d, d)]
    z = [(x << 1) if x >= 0 else (-x << 1) - 1 for x in dd]
    words, i = 0, 0
    while i < len(z):
        run = 1
        while i + run < len(z) and z[i + run] == z[i]: run += 1
        if run >= 60:
            i += run; words += 1; continue
        for n, w in CAP:
            chunk = z[i:i + n]
            if len(chunk) == n and max(chunk) < (1 << w):
                i += n; break
        else: i += 1
        words += 1
    return words * 8

def int_series(kind):
    out = []
    for i in range(N * BATCHES):
        base = int(2048 + 600 * math.sin(2 * math.pi * (i % 250) / 250))
        if kind == "int_constant": out.append(80)
        elif kind == "int_step": out.append(80 + (i // 200) % 3)
        elif kind == "int_wave": out.append(base)
        elif kind == "int_wave_noise": out.append(int(base + random.gauss(0, 8)))
    return out

def series(kind):
    out, walk = [], 80.0
    for i in range(N * BATCHES):
        base = round(80 + 5 * math.sin(2 * math.pi * (i % 250) / 250), 2)
        if kind == "constant": out.append(80.0)
        elif kind == "repeat": out.append(base)
        elif kind == "noise_2dp": out.append(round(base + random.gauss(0, 0.5), 2))
        elif kind == "noise_full": out.append(base + random.gauss(0, 0.5))
    return out

print("kind,raw_bytes,gorilla_ratio,zlib_ratio")
for k in ("constant", "repeat", "noise_2dp", "noise_full"):
    s = series(k); raw = len(s) * 8
    g = sum(gorilla_bits(s[i:i + N]) for i in range(0, len(s), N)) / 8
    z = sum(len(zlib.compress(struct.pack(f">{N}d", *s[i:i + N]), 6)) for i in range(0, len(s), N))
    print(f"{k},{raw},{raw / g:.1f},{raw / z:.1f}")
print("kind,raw_bytes(int4),dod_simple8b_ratio,zlib_ratio")
for k in ("int_constant", "int_step", "int_wave", "int_wave_noise"):
    s = int_series(k); raw = len(s) * 4
    g = sum(dod_bytes(s[i:i + N]) for i in range(0, len(s), N))
    z = sum(len(zlib.compress(struct.pack(f">{N}i", *s[i:i + N]), 6)) for i in range(0, len(s), N))
    print(f"{k},{raw},{raw / g:.1f},{raw / z:.1f}")
