#!/usr/bin/env python3
"""Đo độ rõ của từng giọng N theo mức hiệu ứng (Whisper nghe từng câu riêng) → voice_bible.json › muc: mức khởi điểm để cả phim một vai giữ một chất giọng.
VTTS=<vendor/vieneu-tts/scripts> python -I do_ro.py [N20 N22 …]   chạy bằng python của vieneu-tts"""
import json, os, re, sys, time, unicodedata, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.environ.get('VTTS') or os.path.join(D, '../../../vendor/vieneu-tts/scripts')]
import dung_giong as dg, vieneu_tts as vt
from faster_whisper import WhisperModel
B = f'{D}/voice_bible.json'; G = json.load(open(B))['giong']; e = vt.Engine(threads=2); asr = WhisperModel(os.path.expanduser('~/.vieneu-tts/models/whisper-small'), device='cpu', compute_type='int8', cpu_threads=2)
CAU = ['Hãy nói tên ngươi, rồi ta sẽ chỉ cho ngươi biết đường về.', 'Đêm qua có người đứng bên bờ sông, gọi mãi mà không ai trả lời.', 'Viên ngọc này không thuộc về ai cả.', 'Trời sắp mưa rồi, mau vào trong nhà đi!']
nk = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower().replace('đ', 'd')).encode('ascii', 'ignore').decode())
def cer(w, t):
    x = np.convolve(w, np.ones(3) / 3, 'same')[::3].astype('f4'); b = nk(' '.join(s.text for s in asr.transcribe(x, language='vi', beam_size=1, temperature=0, condition_on_previous_text=False)[0])); a = nk(t); p = list(range(len(b) + 1))
    for i, u in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (u != y)))
        p = q
    return min(1, p[-1] / len(a))
for n in sys.argv[1:] or [k for k in G if k not in ('N01', 'N25')]:
    v = G[n]; W = [np.asarray(e.synth(e.norm(t), e.resolve(v['nen']), 500 + i, .8, {}), np.float32) for i, t in enumerate(CAU)]; goc = np.mean([cer(w, t) for w, t in zip(W, CAU)]); R = {}
    for k in (1.0, .6, .3, 0.0):
        q = {**dg.nhe(dg.bien(v), k), 'nhip': v.get('toc', 1)}; R[k] = float(np.mean([cer(dg.xuly_cau(w, q)[0], t) for w, t in zip(W, CAU)]))
        if R[k] <= max(.165, goc + .06): break
    muc = max(R, key=lambda k: (R[k] <= max(.165, goc + .06), -round(R[k], 2), k)); print(n, v['ten'], 'gốc', round(float(goc), 2), {k: round(c, 2) for k, c in R.items()}, '→', muc, flush=True)
    J = json.load(open(B)); J['giong'][n]['muc'] = muc; J['giong'][n]['do_ro'] = {'goc': round(float(goc), 2), **{str(k): round(c, 2) for k, c in R.items()}}; json.dump(J, open(B + '.tmp', 'w'), ensure_ascii=False, indent=1); os.replace(B + '.tmp', B)
