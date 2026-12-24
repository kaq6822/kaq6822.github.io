// 연결 단위 라운드로빈 TCP 프록시 실험: 연결 수는 고른데 메시지 양은 쏠리는지,
// 백엔드 재시작 뒤 연결이 돌아오는지 본다. localhost만 사용.
// 메시지를 100배 보내는 클라이언트 3개는 시드 고정 난수로 고른다.
const net = require('net');
let seed = 7; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
const heavy = new Set(); while (heavy.size < 3) heavy.add(Math.floor(rnd() * 30));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const counts = [0, 0, 0], conns = [new Set(), new Set(), new Set()], up = [true, true, true];
const backends = [0, 1, 2].map(i => net.createServer(s => {
  conns[i].add(s); s.on('data', d => { counts[i] += d.toString().split('\n').length - 1; });
  s.on('close', () => conns[i].delete(s)); s.on('error', () => {});
}));
let next = 0;
const pick = () => { do { next = (next + 1) % 3; } while (!up[next]); return next; };
(async () => {
  const ports = [];
  for (const b of backends) { await new Promise(r => b.listen(0, '127.0.0.1', r)); ports.push(b.address().port); }
  const lb = net.createServer(c => {
    const u = net.connect(ports[pick()], '127.0.0.1');
    c.pipe(u); u.pipe(c); const k = () => { c.destroy(); u.destroy(); };
    c.on('error', k); u.on('error', k); u.on('close', k); c.on('close', k);
  });
  await new Promise(r => lb.listen(0, '127.0.0.1', r));
  const clients = [];
  const open = id => { const s = net.connect(lb.address().port, '127.0.0.1');
    s.id = id; s.on('error', () => {}); s.on('close', () => { if (!s.done) setTimeout(() => open(id), 20); }); clients[id] = s; };
  for (let i = 0; i < 30; i++) { open(i); await sleep(5); }
  await sleep(200);
  const snap = () => conns.map(c => c.size);
  console.log('1) 연결 30개 분배        :', snap());
  for (let t = 0; t < 50; t++) { clients.forEach((s, i) => { s.write('m\n'.repeat(heavy.has(i) ? 100 : 1)); }); await sleep(5); }
  await sleep(200);
  console.log('2) 메시지 수(10%가 100배):', counts.slice());
  up[0] = false; conns[0].forEach(s => s.destroy()); await sleep(500);
  console.log('3) 0번 서버 중단 후      :', snap());
  up[0] = true; await sleep(1000);
  console.log('4) 0번 서버 복귀 1초 후  :', snap());
  process.exit(0);
})();
