"""JSON 파형 → gzip → base64 → deflate(프레임 압축 흉내) 단계별 크기."""
import base64, gzip, json, math, random, zlib
random.seed(1)
def msg(noise):
    w = [int(2048 + 600 * math.sin(i / 8) + random.gauss(0, noise)) for i in range(250)]
    return json.dumps({"device": "sim-001", "ts": 1766534400000, "lead": "II", "samples": w}, separators=(",", ":")).encode()
def deflate(b):
    c = zlib.compressobj(6, zlib.DEFLATED, -15); return c.compress(b) + c.flush()
print("noise,json,gzip,gzip+base64,(gzip+base64)+deflate,json+deflate")
for n in (0, 5, 50):
    j = msg(n); g = gzip.compress(j, 6); b = base64.b64encode(g)
    print(f"{n},{len(j)},{len(g)},{len(b)},{len(deflate(b))},{len(deflate(j))}")
