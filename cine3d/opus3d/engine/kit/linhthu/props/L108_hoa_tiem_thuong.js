// L108 · Hỏa Tiêm Thương: thương mũi lửa lượn sóng, ngù, cán đốt đồng, lửa quấn mũi; bám giữa cán.
import { vat } from './_vat.js'; import { hoaTiem } from './_phap.js';
export const asset = vat('L108', 'Hỏa Tiêm Thương', (K, S) => hoaTiem(S), { nghieng: [0, 0, -.35], mood: 'dem', moodO: { hI: .9, kI: 2.2 }, den: [[0, 1.1, .2, 1.2, 2.4]], views: [{ az: .5, el: .1 }, { az: 0, el: .06, nhan: 'mũi thương', loc: [0, 1.12, 0], r: .34 }, { az: .4, el: .2, nhan: 'chỗ cầm', loc: [0, 0, 0], r: .4, tay: 1 }] });
