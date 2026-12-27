// E48 · Lính quỷ cầm đèn, đứng một mình (tách từ bộ ba quỷ sai E29 để đóng vai có lời thoại)
import { con, canMat, G3 } from './_chung.js'; import { spec } from './E29_quy_sai.js';
export const asset = con('E48', 'Lính quỷ cầm đèn', spec(['thieunien', .5, .95, 'den'], 2), { anims: [{ act: 'gac', t: .8 }, { act: 'sohai', t: .5 }, canMat(1.5)], still: 'gac', views: G3(.6, 'gac') });
