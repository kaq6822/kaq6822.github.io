"""write-write-read 패턴에서 Nagle 알고리즘의 영향. localhost 루프백 전용.
측정 순서의 영향을 줄이려고 네 조건을 매번 섞어 150번 반복하고, 각 회차 값의 중앙값을 쓴다."""
import random, socket, statistics, threading, time

def server(ls):
    c, _ = ls.accept()
    with c:
        while True:
            need = 8
            while need:
                d = c.recv(need)
                if not d: return
                need -= len(d)
            c.sendall(b"k")

def run(nodelay, split, n=200):
    ls = socket.create_server(("127.0.0.1", 0))
    threading.Thread(target=server, args=(ls,), daemon=True).start()
    s = socket.create_connection(ls.getsockname())
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, nodelay)
    lat = []
    for _ in range(n):
        t = time.perf_counter()
        if split: s.sendall(b"head"); s.sendall(b"body")
        else: s.sendall(b"headbody")
        s.recv(1); lat.append((time.perf_counter() - t) * 1000)
    s.close(); ls.close()
    lat.sort()
    return statistics.median(lat), lat[int(n * .99)]

random.seed(0)
conds = [(nd, sp) for nd in (0, 1) for sp in (True, False)]
res = {c: [] for c in conds}
for _ in range(150):
    for c in random.sample(conds, 4): res[c].append(run(*c))

print("nodelay,write,p50_ms,p99_ms")
for nd, sp in conds:
    p50, p99 = (statistics.median(v) for v in zip(*res[nd, sp]))
    print(f"{nd},{'2회로 나눔' if sp else '1회로 합침'},{p50:.3f},{p99:.3f}")
