// D85 · Rồng chưa có sừng: cùng thân với Thanh Long (D23) nhưng đầu trơn, không sao trên lưng; dùng cho lúc rồng chưa mượn sừng của gà
import { con, ss } from './con.js';
export const asset = con('D85', 'Rồng chưa có sừng', { than: 'long', loai: 'rong', L: .5, len: 12, n: 158, r: .25, hs: 1.55, bom: .4, vay: .6, sung: null, rauD: .55, cs: 1.1, seed: 21, gan: [],
  dongtac: ({ ACT }) => ({ nghienghe: t => { const a = ACT.ngoc(t), k = ss(0, .7, t); return { ...a, hd: [(a.hd?.[0] || 0) + .05 * k, (a.hd?.[1] || 0) + .25 * k, .42 * k], f: { squint: .5 * k } }; }, ngudong: t => ACT.ngu(t) }) },
  { anims: [{ act: 'nghienghe', t: 1 }, { act: 'luon', t: .6 }, { act: 'gam', t: 1 }, { act: 'ngudong', t: 1 }], views: [{ act: 'ngoc', az: .75, el: .1 }, { act: 'ngoc', t: .4, az: .05, el: .05 }, { act: 'ngoc', az: 2.6, el: .2 }], inkView: { act: 'ngoc' } });
