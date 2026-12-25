#!/usr/bin/env python3
"""Cửa duy nhất để gọi Claude API: chặn theo ngân sách, ghi sổ api_usage.jsonl.
  python3 claude.py                 xem đã tiêu bao nhiêu (mã thoát 0 ổn, 3 tới mức báo, 2 hết hạn mức)
  from claude import goi            goi('kich-ban', 'DT-001', prompt, system=...) → chữ trả lời
Cần: pip install anthropic, biến môi trường CLAUDE_API_KEY."""
import json, os, sys, time
D = os.path.dirname(os.path.abspath(__file__)); SO = f'{D}/api_usage.jsonl'; MODEL = 'claude-opus-5-6'
GIA = {'claude-opus-5-6': (4, 20), 'claude-opus-5-5': (4, 20), 'claude-sonnet-5-6': (2, 10), 'claude-haiku-5-5': (.5, 2.5)}  # USD / 1 triệu token (vào, ra)
CAO = (10, 50)  # model lạ: tính giá cao nhất cho an toàn
def tien(x):
    v, r = GIA.get(x['model'], CAO)
    return (x['input_tokens'] * v + x.get('cache_write', 0) * v * 2 + x.get('cache_read', 0) * v * .1 + x['output_tokens'] * r) / 1e6
def da_tieu():
    n = json.load(open(f'{D}/ngan_sach.json')); s = 0
    if os.path.exists(SO): s = sum(tien(x) for x in map(json.loads, filter(str.strip, open(SO))) if x['t'] >= n['tinh_tu'])
    return s, n
def goi(step, id, prompt, system=None, max_tokens=64000, effort='high'):
    import anthropic
    s, n = da_tieu(); c = anthropic.Anthropic(api_key=os.environ['CLAUDE_API_KEY']); m = [{'role': 'user', 'content': prompt}]; k = {'system': system} if system else {}
    toi_da = (c.messages.count_tokens(model=MODEL, messages=m, **k).input_tokens * GIA[MODEL][0] + max_tokens * GIA[MODEL][1]) / 1e6
    if s + toi_da > n['han_muc_usd']: sys.exit(f"DỪNG: đã tiêu {s:.2f} USD, lần gọi này có thể tới {toi_da:.2f}, vượt hạn mức {n['han_muc_usd']} USD. Hỏi chủ kênh.")
    with c.beta.messages.stream(model=MODEL, max_tokens=max_tokens, messages=m, output_config={'effort': effort}, betas=['server-side-fallback-2026-07-01'], fallbacks='default', **k) as st: r = st.get_final_message()
    u = r.usage; x = {'step': step, 'id': id, 'model': r.model, 'input_tokens': u.input_tokens, 'output_tokens': u.output_tokens, 'cache_write': u.cache_creation_input_tokens or 0, 'cache_read': u.cache_read_input_tokens or 0, 't': time.time()}
    open(SO, 'a').write(json.dumps(x) + '\n'); s += tien(x); print(f"{step} {id}: {tien(x):.3f} USD · tổng {s:.2f}/{n['han_muc_usd']} USD", file=sys.stderr)
    if s >= n['bao_khi_usd']: print(f"BÁO CHỦ KÊNH: đã tiêu {s:.2f}/{n['han_muc_usd']} USD", file=sys.stderr)
    if r.stop_reason != 'end_turn': raise RuntimeError(f'dừng vì {r.stop_reason}')
    return ''.join(b.text for b in r.content if b.type == 'text')
if __name__ == '__main__':
    s, n = da_tieu(); print(f"Đã tiêu {s:.2f} / {n['han_muc_usd']} USD, còn {n['han_muc_usd'] - s:.2f}"); sys.exit(2 if s >= n['han_muc_usd'] else 3 if s >= n['bao_khi_usd'] else 0)
