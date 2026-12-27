// L97 · Bút phán quan: bút lớn cán đen đốt vàng, ngòi trắng thấm mực, tua rủ; kèm giá và nghiên; bám giữa cán.
import { vat, PI, nghien } from './_vat.js'; import { butPhan } from './_phap.js';
export const asset = vat('L97', 'Bút phán quan', (K, S) => { nghien(K.o([.22, -.5, .1], .4, 1.3)); return butPhan(S); }, { ds: .5, nghieng: [0, 0, -.5], views: [{ az: .5, el: .12 }, { az: 0, el: .05, nhan: 'ngòi bút', loc: [0, -.4, 0], r: .16 }, { az: 2.6, el: .1, nhan: 'chỗ cầm', tay: 1 }] });
