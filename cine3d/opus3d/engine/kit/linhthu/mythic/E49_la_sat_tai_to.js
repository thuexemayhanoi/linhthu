// E49 · Người La Sát tai to, ba lỗ mũi, đứng một mình (tách từ bộ ba E31 để đóng vai có lời thoại)
import { con, canMat, G3 } from './_chung.js'; import { spec } from './E31_dan_la_sat.js';
export const asset = con('E49', 'Người La Sát tai to, ba lỗ mũi', spec(0), { anims: [{ act: 'chao', t: .6 }, { act: 'cuoi', t: .6 }, canMat(1.6)], still: 'dung', views: G3(.6, 'dung') });
