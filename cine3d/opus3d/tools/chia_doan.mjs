#!/usr/bin/env node
// A05 · Dựng phim dài theo đoạn, song song, nối lại không nén lại.
//   node tools/chia_doan.mjs plan   films/<phim> [--doan 20] [--size 1920x1080] [--q draft|final] [--look silver-bw]  → renders/doan.json (cắt đúng ranh khung hình)
//   node tools/chia_doan.mjs work   films/<phim> [--song 4] [--phan 0/8]   (phan i/n: máy thứ i trong n máy; chia cân theo số khung, mọi máy tự tính ra cùng một cách chia)
//        --phut 270: hết giờ thì dừng máy, đoạn đã xong giữ nguyên, thoát mã 3 (chạy lại work để làm tiếp)
//   node tools/chia_doan.mjs kiem   films/<phim> [--phan 0/8]              đủ đoạn, đủ khung thì thoát 0
//   node tools/chia_doan.mjs ghep   films/<phim>  → renders/video.mp4, kiểm đủ số khung
// Đứt giữa chừng: chạy lại work, đoạn đã xong (.ok) được bỏ qua. stdout chỉ có mã đoạn, số khung, thời gian (log công khai đọc được); lỗi chi tiết ra stderr.
import fs from 'fs'; import path from 'path'; import os from 'os'; import { spawn, execFileSync } from 'child_process';
const [cmd, F0, ...a] = process.argv.slice(2);
const opt = (k, d) => { const i = a.indexOf('--' + k); return i < 0 ? d : a[i + 1]; };
if (!F0 || !['plan', 'work', 'kiem', 'ghep'].includes(cmd)) { console.error('chia_doan.mjs plan|work|kiem|ghep <phim>'); process.exit(2); }
const D = path.resolve(F0), R = path.join(D, 'renders'), Q = path.join(R, 'doan.json'), LIB = process.env.LIB || path.join(os.homedir(), 'lemo-opuscar');
fs.mkdirSync(path.join(R, 'doan'), { recursive: true });
const J = () => JSON.parse(fs.readFileSync(Q)), file = j => path.join(R, 'doan', j.id + '.mp4');
const dem = f => +execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f]).toString().replace(/\D/g, '');
const xong = j => fs.existsSync(file(j)) && fs.existsSync(file(j) + '.ok');

function phan(P) {   // đoạn dài xếp trước, mỗi đoạn vào máy đang ít khung nhất
  const [i, n] = opt('phan', '0/1').split('/').map(Number);
  if (!(n >= 1 && i >= 0 && i < n)) { console.error('--phan i/n sai'); process.exit(2); }
  const nang = Array(n).fill(0), cua = Array.from({ length: n }, () => []);
  for (const j of [...P.jobs].sort((x, y) => y.n - x.n || (x.id < y.id ? -1 : 1))) { const k = nang.indexOf(Math.min(...nang)); nang[k] += j.n; cua[k].push(j); }
  return cua[i];
}

if (cmd === 'plan') {
  const f = JSON.parse(fs.readFileSync(path.join(D, 'film.json'))), L = +opt('doan', 20), fps = f.fps || 24, jobs = []; let t0 = 0;
  f.shots.forEach((s, i) => {
    const nx = f.shots[i + 1];
    if (!nx || s.t1 - t0 >= L || (s.last && s.t1 - t0 >= L * .6)) { const n = Math.round((s.t1 - t0) * fps); if (n > 0) jobs.push({ id: 'd' + String(jobs.length).padStart(3, '0'), t0, t1: s.t1, n }); t0 = s.t1; }
  });
  const tong = jobs.reduce((x, j) => x + j.n, 0), can = Math.round(f.dur * fps);
  if (tong !== can) { console.error(`các đoạn cộng lại ${tong} khung, phim ${can} khung`); process.exit(1); }
  fs.writeFileSync(Q, JSON.stringify({ fps, size: opt('size', '1920x1080'), q: opt('q', 'final'), look: opt('look', ''), jobs }));
  console.log(`${jobs.length} đoạn, ${tong} khung`);
}

if (cmd === 'work') {
  const P = J(), cho = phan(P).filter(j => !xong(j)), N = +opt('song', 2), T0 = Date.now(), can = cho.reduce((x, j) => x + j.n, 0), dang = new Set(); let hong = 0, da = 0, het = false;
  const HAN = +opt('phut', 0); if (HAN) setTimeout(() => { het = true; cho.length = 0; for (const p of dang) p.kill(); }, HAN * 60e3).unref();
  const run = j => new Promise(ok => {
    const t = Date.now(), q = `q=${P.q}&from=${j.t0}&to=${j.t1}${P.look ? '&look=' + P.look : ''}`; let e = '';
    const p = spawn('node', [path.join(LIB, 'core/render/video.mjs'), D, '--fps', String(P.fps), '--workers', '1', '--size', P.size, '--q', q, '--out', file(j)], { stdio: ['ignore', 'ignore', 'pipe'], cwd: LIB }); dang.add(p);
    p.stderr.on('data', d => { e = (e + d).slice(-1500); });
    p.on('close', c => {
      dang.delete(p); if (het) { fs.rmSync(file(j), { force: true }); return ok(); }
      const s = (Date.now() - t) / 1000; let n = 0;
      try { if (!c) n = dem(file(j)); } catch { /* n = 0 → hỏng */ }
      if (n !== j.n) { hong++; fs.rmSync(file(j), { force: true }); console.log(`✗ ${j.id} hỏng (mã ${c}, ${n}/${j.n} khung)`); console.error(`✗ ${j.id}: ${e}`); }
      else { fs.writeFileSync(file(j) + '.ok', JSON.stringify({ s, n: j.n })); da += j.n; console.log(`✓ ${j.id} ${j.n} khung ${s.toFixed(0)} s · ${da}/${can} · ${((Date.now() - T0) / 1000 / da).toFixed(3)} s/khung cả máy`); }
      ok();
    });
  });
  await Promise.all(Array.from({ length: N }, async () => { while (cho.length) await run(cho.shift()); }));
  if (het) console.log(`hết ${HAN} phút, xong ${da}/${can} khung`);
  process.exit(het ? 3 : hong ? 1 : 0);
}

if (cmd === 'kiem') { const L = phan(J()), thieu = L.filter(j => !xong(j) || dem(file(j)) !== j.n); console.log(`${L.length - thieu.length}/${L.length} đoạn đủ khung`); process.exit(thieu.length ? 1 : 0); }

if (cmd === 'ghep') {
  const P = J(), thieu = P.jobs.filter(j => !fs.existsSync(file(j))); if (thieu.length) { console.error('thiếu: ' + thieu.map(j => j.id)); process.exit(1); }
  const l = path.join(R, 'noi.txt'), o = path.join(R, 'video.mp4'); fs.writeFileSync(l, P.jobs.map(j => `file '${file(j)}'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', '-movflags', '+faststart', o]);
  const n = dem(o), w = P.jobs.reduce((x, j) => x + j.n, 0); console.log(`${path.basename(o)}: ${n}/${w} khung`); process.exit(n === w ? 0 : 1);
}
