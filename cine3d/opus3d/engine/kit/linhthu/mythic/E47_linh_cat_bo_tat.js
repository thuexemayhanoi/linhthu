// E47 · Linh Cát Bồ Tát đứng một mình: mũ báu, trượng Phi Long, vầng sáng (tách từ bộ E37 để đóng vai có lời thoại)
import { con, canMat, G3 } from './_chung.js'; import { spec } from './E37_bo_bo_tat.js';
export const asset = con('E47', 'Linh Cát Bồ Tát', spec(0), { anims: [{ act: 'thiphap', t: .8 }, { act: 'chao', t: .8 }, canMat(1.74)], still: 'cam', views: G3(.6, 'cam') });
