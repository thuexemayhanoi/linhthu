// E50 · Người La Sát mũi dài, đứng một mình (tách từ bộ ba E31 để đóng vai có lời thoại)
import { con, canMat, G3 } from './_chung.js'; import { spec } from './E31_dan_la_sat.js';
export const asset = con('E50', 'Người La Sát mũi dài', spec(1), { anims: [{ act: 'chao', t: .6 }, { act: 'cuoi', t: .6 }, canMat(1.75)], still: 'dung', views: G3(.6, 'dung') });
