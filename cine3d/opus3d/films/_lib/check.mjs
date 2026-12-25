// node check.mjs films/<phim> — kiểm mọi khung hình: chủ thể trong khung, không bị che, không quay vào tường
import fs from 'fs'; import { pathToFileURL } from 'url'; const { openDemo, closeServer } = await import(pathToFileURL(process.env.LIB + '/core/render/page.mjs')); const dir = process.argv[2];
const F = JSON.parse(fs.readFileSync(`${dir}/film.json`)); const bad = [], TA = []; let n = 0;
// phim ngắn mở một trang; phim dài chia khúc 4 cảnh, mỗi khúc một trang, để không dựng cả trăm cảnh cùng lúc
const DAI = F.dur > 240 && F.scenes.length > 4, KH = []; if (!DAI) KH.push(F.shots); else for (let i = 0; i < F.scenes.length; i += 4) { const L = F.shots.filter(s => s.scene >= i && s.scene < i + 4); if (L.length) KH.push(L); }
for (const L of KH) { const q = DAI ? `q=draft&from=${(L[0].t0 + .01).toFixed(3)}&to=${(L.at(-1).t1 - .01).toFixed(3)}` : 'q=draft'; const { browser, page } = await openDemo(dir, { w: 640, h: 360, q, warnings: false });
for (const s of L) { if (s.intro) continue; for (const u of [.12, .5, .88]) { const t = s.t0 + (s.t1 - s.t0) * u; const r = await page.evaluate(t => window.__check(t), t); n++; if (r.tach) TA.push({ idx: s.idx, ...r.tach, subj: s.subj?.[0] }); if (r.bad.length || r.miss.length || r.all && !r.seen && s.type !== 'ins' || r.wall < .9) bad.push({ ...r, u, scene: F.scenes[s.scene].name }); } }
await browser.close(); }
const by = {}; for (const b of bad) (by[b.idx] ||= []).push(b); console.log(`${dir}: ${F.shots.length} khung hình, ${n} điểm kiểm, ${Object.keys(by).length} khung có vấn đề`);
for (const [i, L] of Object.entries(by)) console.log(`#${i} ${L[0].t}s [${L[0].scene}] ${L[0].type} ${L[0].subj} → ${L.map(b => `${b.u}:${[...b.bad, ...b.miss.map(x => x + ':vắng'), b.all && !b.seen ? 'TRỐNG' : '', b.wall < .9 ? 'tường' + b.wall : ''].filter(Boolean).join('+')}`).join(' | ')}`);
if (TA.length) { const T = +(process.env.TACH || .055), lo = TA.filter(x => x.tach < T || x.thap > .62), tb = TA.reduce((a, x) => a + x.tach, 0) / TA.length; console.log(`Tách sáng tối: ${TA.length} điểm, trung bình ${tb.toFixed(3)}, ${lo.length} điểm chìm vào nền (ngưỡng ${T})`); for (const x of lo.slice(0, 20)) console.log(`  #${x.idx} ${x.subj}: tách ${x.tach}, viền chìm ${Math.round(x.thap * 100)}% → đổi bầu sáng, thêm viền sáng hoặc sương sau lưng`); }
closeServer();
