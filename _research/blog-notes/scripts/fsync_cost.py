"""작은 레코드를 쓸 때 '매번 디스크까지 확인'하는 비용. 임시 디렉터리에만 쓴다.
macOS의 fsync()는 드라이브 캐시까지 비우지 않으므로 F_FULLFSYNC를 따로 잰다."""
import fcntl, os, statistics, sys, tempfile, time

REC = b"x" * 512

def run(mode, n, batch=1):
    fd, path = tempfile.mkstemp()
    lat = []
    t0 = time.perf_counter()
    for i in range(n):
        t = time.perf_counter()
        os.write(fd, REC)
        if (i + 1) % batch == 0:
            if mode == "fsync": os.fsync(fd)
            elif mode == "full": fcntl.fcntl(fd, fcntl.F_FULLFSYNC)
        lat.append(time.perf_counter() - t)
    dt = time.perf_counter() - t0
    os.close(fd); os.unlink(path)
    return n / dt, statistics.median(lat) * 1e6

print("mode,batch,records_per_sec,p50_us")
for mode, n, batch in (("none", 50000, 1), ("fsync", 5000, 1), ("full", 1000, 1), ("full", 10000, 10), ("full", 50000, 100)):
    rs = sorted(run(mode, n, batch) for _ in range(5))
    r = rs[2]
    print(f"{mode},{batch},{r[0]:.0f},{r[1]:.1f}")
