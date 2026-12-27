// L128 · Đôi sừng gà cho rồng mượn (Thìn): hai cành sừng nhẵn bóng, mỗi cành ba nhánh, chân sừng có vành; đặt trên không rồi gọi M30@L128 để bay và phát sáng
import { vat, V } from './_vat.js';
const PI = Math.PI;
export const asset = vat('L128', 'Đôi sừng mượn', (K, S) => { for (const x of [1, -1]) { const P = (a, b, c) => [x * a, b, c];
  K.ong('su', .82, [P(.07, 0, 0), P(.13, .13, -.02), P(.24, .3, -.05), P(.27, .5, -.1), P(.2, .68, -.12)], u => .034 * (1 - .82 * u) + .004, 12);
  K.ong('su', .86, [P(.165, .19, -.03), P(.13, .3, .06), P(.15, .42, .1)], u => .02 * (1 - .85 * u) + .003, 9);
  K.ong('su', .86, [P(.255, .36, -.065), P(.36, .45, -.02), P(.42, .58, 0)], u => .018 * (1 - .85 * u) + .003, 9);
  K.ong('su', .9, [P(.268, .52, -.105), P(.33, .62, -.1), P(.34, .72, -.1)], u => .013 * (1 - .85 * u) + .002, 8);
  for (let i = 0; i < 3; i++) K.ong('su', .6, Array.from({ length: 13 }, (_, j) => { const a = j / 12 * 2 * PI, r = .04 - .003 * i; return P(.07 + .014 * i + Math.cos(a) * r, .012 + .03 * i + Math.cos(a) * -.012, Math.sin(a) * r); }), .0045, 6); } }, { bam: [0, .3, 0] });
