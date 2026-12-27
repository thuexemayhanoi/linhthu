// node films/_lib/catalog.mjs [D E L …] → films/_lib/linhthu_catalog.json: danh mục máy đọc được của mọi tài sản (mã, tên, động tác, cỡ mét, ghi chú).
// compile.py dùng file này để bắt mã lạ, động tác lạ. Chạy lại khi thêm hoặc sửa tài sản. Cần: . env.sh (LIB, LEMO_ANGLE).
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), OP = path.resolve(HERE, '../..'), OUT = path.join(HERE, 'linhthu_catalog.json'), CH = path.resolve(OP, '../../channels/linh-thu-thuy-mac');
const IX = JSON.parse(fs.readFileSync(path.join(OP, 'engine/kit/linhthu/index.json'))), chi = process.argv.slice(2), cu = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT)) : {};
const TEN = {}; for (const m of fs.readFileSync(path.join(CH, 'DANH_MUC_TAI_SAN_A_Z.md'), 'utf8').matchAll(/^- ([A-P]\d+)(?!–) (.+)$/gm)) TEN[m[1]] = m[2].trim();
const NUOC = 'D49 E05 D14'.split(' '), TRONGNUOC = /thủy binh|cá/i;
// động tác chung → động tác có thật của từng con (rồng không có 'dung' thì đứng bằng 'ngoc'); không có trong danh sách thì compile.py báo lỗi
const THAY = { dung: 'dung ngoc dau boi xuong quy cuon mot noi', di: 'di buoc bo truon boi motbay bay', chay: 'chay lao phi bay di bo boi', ngoi: 'ngoi cuon dau dung boi quy', nam: 'nam cuon ngu thut ngoi dau', ngu: 'ngu cuonngu cuon thut nam dau', gam: 'gam gao gaothet keu hamieng ngang goi mamoi', rinh: 'rinh khom cui bo cuon', bay: 'bay baycao motbay', boi: 'boi luon bay', cui: 'cui khom', an: 'an cui' };
const ds = x => x.split(' ').map(n => 'L' + n), CAY = ds('37 38 40 41 42 43 44 58 60 61 108 117'), CAM = ds('03 07 08 09 10 11 14 15 16 21 22 23 24 29 30 33 34 35 36 39 46 48 49 51 52 53 54 56 57 64 68 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 94 96 97 98 100 101 102 105 106 107 108 110 111 113 114 115 116 117 118 119');
const CANH = { I01: ['snow'], I05: ['has water'], I06: ['has water'], I07: ['has water', 'waterfall'], I08: ['ice', 'night'], I09: ['has water', 'night'], I10: ['desert'], I11: ['lava'], I13: ['underwater'], I14: ['clouds'], I15: ['moon', 'night'], J06: ['underwater'], J10: ['has water'], J11: ['has water'], K09: ['cave', 'has water'], K11: ['open sky', 'night'], K15: ['boat cabin'], I16: ['has water'], I17: ['night'], I18: ['has water', 'night'], I19: ['night'], I20: ['has water', 'night'], I21: ['clouds', 'night'], J13: ['clouds'], J15: ['has water', 'night'], J18: ['has water'], J19: ['clouds'], K17: ['cave'], K19: ['cave'] };
const { openDemo, closeServer } = await import(pathToFileURL(process.env.LIB + '/core/render/page.mjs'));
const { page, browser } = await openDemo(path.join(OP, 'films/_modelsheet'), { w: 320, h: 180, q: 'qa=1', warnings: false }); page.setDefaultTimeout(600000);
const C = { ...cu }, ids = Object.keys(IX).filter(k => /^[D-M]/.test(k) && (!chi.length || chi.some(c => k.startsWith(c)))); let loi = 0;
for (const id of ids) {
  const r = await page.evaluate(async ([id, p]) => {
    const THREE = await import('three'), m = await import('./_kit/engine/kit/linhthu/' + p), L = Array.isArray(m.asset) ? m.asset : [m.asset], as = L.find(x => x.id === id) || L[0], S = window.S, g = id[0], v = new THREE.Vector3();
    const hop = o => { const b = new THREE.Box3(), M = new THREE.Matrix4(), bb = new THREE.Box3(); o.updateMatrixWorld(true); o.traverseVisible(q => { if (!q.isMesh || q.userData.nofit || q.material?.transparent && !q.userData.fit) return; const G = q.geometry, P = G.attributes.position; if (q.isInstancedMesh) { G.computeBoundingBox(); for (let i = 0; i < q.count; i += Math.max(1, q.count >> 6)) { q.getMatrixAt(i, M); b.union(bb.copy(G.boundingBox).applyMatrix4(M.premultiply(q.matrixWorld))); } return; } const st = Math.max(1, P.count / 400 | 0); for (let i = 0; i < P.count; i += st) { v.fromBufferAttribute(P, i); if (q.isSkinnedMesh) q.applyBoneTransform(i, v); b.expandByPoint(v.applyMatrix4(q.matrixWorld)); } }); return b; };
    const co = b => ({ cao: +(b.max.y).toFixed(2), rong: +(b.max.x - b.min.x).toFixed(2), dai: +(b.max.z - b.min.z).toFixed(2) });
    if (g === 'D' || g === 'E') { const h = await as.tao(S), acts = Object.keys(h.ACT), goc = ['dung', 'dau', 'boi', 'bo'].find(a => acts.includes(a)) || acts[0], bay = acts.find(a => a === 'bay'); h.pose(goc, .6); const c = co(hop(h.root)); let cb = null; if (bay) { h.pose(bay, .6); cb = co(hop(h.root)); } const kt = {}; for (const a of acts) { h.pose(a, 1.1); const q = co(hop(h.root)); kt[a] = [q.cao, q.rong, q.dai]; } const co4 = Object.assign({}, c); return { ten: as.ten, act: acts, rieng: h.actions.slice(-Math.max(4, Math.min(7, h.actions.length))), goc, co: co4, kt, ...(cb ? { bay: cb } : {}), nguoi: !!(h.J && h.folk), noi: !!(h.head || h.J || h.F) }; }
    if (g === 'F') { const h = await as.tao(S); h.pose('dung', .6); const s = as.sp || {}; return { ten: as.ten, co: co(hop(h.root)), nu: !!s.fem, be: !!s.kid, mu: !!s.mu, toc: s.toc || null }; }
    if (g === 'G' || g === 'H') { const s = as.sp || {}; return { ten: as.ten, nu: s.fem === undefined ? null : !!s.fem, mu: !!s.mu }; }
    if (g === 'L') { const a = await as.build(S, {}), b = hop(a.root), c = b.getSize(new THREE.Vector3()); return { ten: as.ten, co: { cao: +c.y.toFixed(2), rong: +c.x.toFixed(2), dai: +c.z.toFixed(2) }, bam: a.bam?.tay }; }
    return { ten: as.ten };
  }, [id, IX[id]]).catch(e => { loi++; return { loi: e.message.split('\n')[0] }; });
  const o = { id, ten: TEN[id] || r.ten, ...r, ten: r.ten || TEN[id] }, g = id[0], G = [];
  if (g === 'D' || g === 'E') { if (NUOC.includes(id)) G.push('needs water'); if (r.bay) G.push('flies'); if (r.co?.cao > 3.2 || r.co?.dai > 5) G.push('large'); if (r.co && Math.max(r.co.cao, r.co.dai) < .9) G.push('small'); if (r.nguoi) G.push('human-shaped'); }
  if (g === 'F') { if (r.nu) G.push('female'); if (r.be) G.push('child'); if (r.mu) G.push('has hat'); }
  if (g === 'I' || g === 'J') G.push('outdoor'); if (g === 'K') G.push('indoor'); G.push(...(CANH[id] || []));
  if (r.act) { o.thay = {}; for (const [k, v] of Object.entries(THAY)) { const a = v.split(' ').find(x => r.act.includes(x)); if (a && a !== k) o.thay[k] = a; } o.goc = o.thay.dung || 'dung'; o.co = { ...r.co }; if (r.kt[o.goc]) [o.co.cao, o.co.rong, o.co.dai] = r.kt[o.goc]; }
  if (g === 'L') G.push(...(CAY.includes(id) ? ['can hold', 'pole'] : CAM.includes(id) ? ['can hold'] : ['set down']));
  o.ghi = G; if (r.loi) console.log('LỖI', id, r.loi); C[id] = o;
}
for (let i = 1; i <= 38; i++) { const k = 'N' + String(i).padStart(2, '0'); if (TEN[k]) C[k] = { id: k, ten: TEN[k], ghi: k === 'N01' ? ['narrator only'] : [] }; }
await browser.close(); closeServer();
// nhạc, tiếng động: lấy từ file thật để không khai mã không có tiếng
for (const x of JSON.parse(fs.readFileSync(path.join(CH, 'music/cues.json')))) if (/^O\d\d$/.test(x.name)) C[x.name] = { id: x.name, ten: x.title, nhom: x.mood, ghi: [] };
for (const x of JSON.parse(fs.readFileSync(path.join(CH, 'sfx/recipes.json'))).tieng) C[x.id] = { id: x.id, ten: x.ten, giay: x.d, ghi: [] };
const kk = Object.keys(C).sort(); fs.writeFileSync(OUT, '{\n' + kk.map(k => JSON.stringify(k) + ': ' + JSON.stringify(C[k])).join(',\n') + '\n}\n'); const n = {}; for (const k of kk) n[k[0]] = (n[k[0]] || 0) + 1; console.log(OUT, kk.length, JSON.stringify(n), loi ? loi + ' lỗi' : 'không lỗi');
