"""샤드 N개에서 전역 정렬 + 페이지네이션을 할 때 OFFSET과 커서가 읽어 오는 행 수·시간."""
import heapq, random, sqlite3, time
random.seed(7)
SHARDS, ROWS, PAGE = 8, 200_000, 20
dbs = []
for s in range(SHARDS):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE ev(ts INTEGER, id INTEGER, PRIMARY KEY(ts,id)) WITHOUT ROWID")
    db.executemany("INSERT INTO ev VALUES(?,?)", ((random.randrange(10**9), i * SHARDS + s) for i in range(ROWS)))
    dbs.append(db)

def by_offset(off):
    parts = [d.execute("SELECT ts,id FROM ev ORDER BY ts DESC,id DESC LIMIT ?", (off + PAGE,)).fetchall() for d in dbs]
    merged = list(heapq.merge(*parts, reverse=True))
    return merged[off:off + PAGE], sum(map(len, parts))

def by_cursor(cur):
    parts = [d.execute("SELECT ts,id FROM ev WHERE (ts,id)<(?,?) ORDER BY ts DESC,id DESC LIMIT ?", (*cur, PAGE)).fetchall() for d in dbs]
    return list(heapq.merge(*parts, reverse=True))[:PAGE], sum(map(len, parts))

print("offset,offset_rows,offset_ms,cursor_rows,cursor_ms,same")
for off in (0, 1000, 10_000, 100_000):
    t = time.perf_counter(); a, ra = by_offset(off); ta = time.perf_counter() - t
    prev = by_offset(off - 1)[0][0] if off else (10**12, 0)
    t = time.perf_counter(); b, rb = by_cursor(prev); tb = time.perf_counter() - t
    print(f"{off},{ra},{ta*1000:.2f},{rb},{tb*1000:.2f},{a == b}")
