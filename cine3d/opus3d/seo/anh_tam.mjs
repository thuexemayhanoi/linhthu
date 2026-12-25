// Ảnh tạm cho thumbnail khi phim chưa dựng: chụp lớn từng linh thú (tài sản D..) ở 1600×900 kèm mặt nạ tách nền.
//   . cine3d/opus3d/env.sh; node cine3d/opus3d/seo/anh_tam.mjs <thư mục ra> '[{"id":"D01","ten":"D01_a","v":{"az":0.7,"el":0.05,"act":"khoc"}}]'
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const OP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), LIB = process.env.LIB || path.join(process.env.HOME, 'lemo-opuscar');
const [out, ds] = process.argv.slice(2), J = JSON.parse(ds.startsWith('[') ? ds : fs.readFileSync(ds, 'utf8')); fs.mkdirSync(out, { recursive: true });
const { openDemo } = await import(pathToFileURL(path.join(LIB, 'core/render/page.mjs')).href);
const { page, browser } = await openDemo(path.join(OP, 'films/_modelsheet'), { w: 1600, h: 900, q: 'qa=1', warnings: true }); page.setDefaultTimeout(400000);
for (const j of J) { const t0 = Date.now(); try {
  const r = await page.evaluate(async ({ id, v }) => {
    const k = await window.sheet(id, { fast: true, tiles: [{ x: 0, y: 0, w: 960, h: 540, az: .72, el: .05, k: 1.06, ...v }] }), T = await import('three');
    const goc = S.scene.children[S.scene.children.length - 1], cv = document.createElement('canvas'); cv.width = 1600; cv.height = 900; const cx = cv.getContext('2d'), R = S.renderer;
    if (v.cat) { const [x, y, w] = v.cat; S.camera.setViewOffset(1600, 900, x * 1600, y * 900, w * 1600, w * 900); } S.frame(v.t ?? .6); cx.drawImage(R.domElement, 0, 0, 1600, 900); const jpg = cv.toDataURL('image/jpeg', .95);
    // mặt nạ: chỉ còn con thú, tô trắng trên nền đen
    const an = []; for (const c of S.scene.children) if (c !== goc && c.visible) { an.push(c); c.visible = false; } goc.traverse(m => { if (m.visible && m.material && (Array.isArray(m.material) ? m.material[0] : m.material).transparent && !m.userData.fit) { an.push(m); m.visible = false; } });
    const bg = S.scene.background; S.scene.background = new T.Color(0); const tr = new T.MeshBasicMaterial({ color: 0xffffff, side: 2, fog: false, toneMapped: false }), cu = []; goc.traverse(m => { if (!m.material) return; const o = Array.isArray(m.material) ? m.material[0] : m.material; let x = tr; if (o.alphaTest > 0 && (o.map || o.alphaMap)) { x = new T.MeshBasicMaterial({ map: o.map, alphaMap: o.alphaMap, alphaTest: o.alphaTest, side: 2 }); x.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'gl_FragColor = vec4(1.);').replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', ''); }; } if (m.isMesh) { cu.push([m, m.material]); m.material = x; } }); const rt = R.getRenderTarget(); R.setRenderTarget(null); R.setClearColor(0, 1); R.clear(); R.render(S.scene, S.camera);
    cx.drawImage(R.domElement, 0, 0, 1600, 900); const mat = cv.toDataURL('image/png'); S.scene.background = bg; cu.forEach(([m, x]) => m.material = x); R.setRenderTarget(rt); an.forEach(o => o.visible = true); S.camera.clearViewOffset(); return { jpg, mat, anims: k.anims, n: goc.type }; }, { id: j.id, v: j.v || {} });
  fs.writeFileSync(path.join(out, j.ten + '.jpg'), Buffer.from(r.jpg.split(',')[1], 'base64')); fs.writeFileSync(path.join(out, j.ten + '_m.png'), Buffer.from(r.mat.split(',')[1], 'base64')); console.log(j.ten, (Date.now() - t0) + 'ms', r.anims.join(' ')); } catch (e) { console.log(j.ten, 'LỖI', String(e.message).slice(0, 300)); } }
await browser.close(); process.exit(0);
