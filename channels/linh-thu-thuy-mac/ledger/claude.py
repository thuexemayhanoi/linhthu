#!/usr/bin/env python3
"""Cửa duy nhất để gọi Claude API: chặn theo ngân sách, ghi sổ api_usage.jsonl.
  python3 claude.py                 xem đã tiêu bao nhiêu (mã thoát 0 ổn, 3 tới mức báo, 2 hết hạn mức)
  from claude import goi            goi('kich-ban', 'DT-001', prompt, system=...) → chữ trả lời
Cần: pip install anthropic, biến môi trường CLAUDE_API_KEY."""
import contextlib, fcntl, json, os, sys, tempfile, threading, time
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
GIU = os.path.join(tempfile.gettempdir(), 'linhthu_giu_cho.json')   # tiền giữ chỗ cho các lần gọi đang chạy song song (mọi tiến trình trên máy này)
@contextlib.contextmanager
def khoa():
    with open(GIU + '.lock', 'w') as f: fcntl.flock(f, fcntl.LOCK_EX); yield
def dang_giu(sua=None):   # gọi khi đã khoá
    try: g = json.load(open(GIU))
    except (OSError, ValueError): g = {}
    g = {k: v for k, v in g.items() if time.time() - v['t'] < 7200}
    if sua: sua(g)
    json.dump(g, open(GIU, 'w')); return g
def tieu_theo(dau):   # đã tiêu cho các bước có tên bắt đầu bằng `dau`
    n = json.load(open(f'{D}/ngan_sach.json'))
    return sum(tien(x) for x in map(json.loads, filter(str.strip, open(SO))) if x['t'] >= n['tinh_tu'] and x['step'].startswith(dau)) if os.path.exists(SO) else 0
class HetHanMuc(SystemExit): pass
def goi(step, id, prompt, system=None, max_tokens=64000, effort='high', tran=None):
    """system: chữ, hoặc danh sách khối có cache_control (nhớ đệm 1 giờ). tran=('kich-ban', 70): trần riêng của nhóm bước, nằm trong hạn mức chung."""
    import anthropic
    c = anthropic.Anthropic(api_key=os.environ['CLAUDE_API_KEY'], max_retries=4); m = [{'role': 'user', 'content': prompt}]; k = {'system': system} if system else {}; ma = f'{os.getpid()}-{threading.get_ident()}-{time.time()}'
    dem = isinstance(system, list) and any('cache_control' in b for b in system); vao = c.messages.count_tokens(model=MODEL, messages=m, **k).input_tokens
    toi_da = (vao * GIA[MODEL][0] * (2 if dem else 1) + max_tokens * GIA[MODEL][1]) / 1e6
    with khoa():
        s, n = da_tieu(); g = dang_giu(); cho = sum(v['usd'] for v in g.values())
        if s + cho + toi_da > n['han_muc_usd']: raise HetHanMuc(f"DỪNG: đã tiêu {s:.2f} USD, đang giữ chỗ {cho:.2f}, lần gọi này có thể tới {toi_da:.2f}, vượt hạn mức {n['han_muc_usd']} USD. Hỏi chủ kênh.")
        if tran and tieu_theo(tran[0]) + sum(v['usd'] for v in g.values() if v['step'].startswith(tran[0])) + toi_da > tran[1]: raise HetHanMuc(f'DỪNG: nhóm {tran[0]} đã tiêu {tieu_theo(tran[0]):.2f} USD, chạm trần riêng {tran[1]} USD.')
        dang_giu(lambda g: g.update({ma: {'usd': toi_da, 't': time.time(), 'step': step}}))
    def ghi(x):
        with khoa(): open(SO, 'a').write(json.dumps(x) + '\n'); dang_giu(lambda g: g.pop(ma, None))
    st = None
    try:
        with c.beta.messages.stream(model=MODEL, max_tokens=max_tokens, messages=m, output_config={'effort': effort}, betas=['server-side-fallback-2026-07-01'], fallbacks='default', **k) as st: r = st.get_final_message()
    except BaseException as e:   # đứt giữa chừng vẫn có thể bị tính tiền: ghi theo mức cao nhất có thể biết
        try: u = st.current_message_snapshot.usage; ra = max(u.output_tokens or 0, sum(len(getattr(b, 'text', '') or '') for b in st.current_message_snapshot.content) // 2 + 4000)
        except Exception: ra = 0
        if ra: ghi({'step': step, 'id': id, 'model': MODEL, 'input_tokens': vao * (2 if dem else 1), 'output_tokens': ra, 'cache_write': 0, 'cache_read': 0, 't': time.time(), 'loi': type(e).__name__})
        else:
            with khoa(): dang_giu(lambda g: g.pop(ma, None))
        raise
    u = r.usage; x = {'step': step, 'id': id, 'model': r.model, 'input_tokens': u.input_tokens, 'output_tokens': u.output_tokens, 'cache_write': u.cache_creation_input_tokens or 0, 'cache_read': u.cache_read_input_tokens or 0, 't': time.time()}
    ghi(x); s, n = da_tieu(); print(f"{step} {id}: {tien(x):.3f} USD · tổng {s:.2f}/{n['han_muc_usd']} USD", file=sys.stderr)
    if s >= n['bao_khi_usd']: print(f"BÁO CHỦ KÊNH: đã tiêu {s:.2f}/{n['han_muc_usd']} USD", file=sys.stderr)
    if r.stop_reason != 'end_turn': raise RuntimeError(f'dừng vì {r.stop_reason}')
    return ''.join(b.text for b in r.content if b.type == 'text')
if __name__ == '__main__':
    s, n = da_tieu(); print(f"Đã tiêu {s:.2f} / {n['han_muc_usd']} USD, còn {n['han_muc_usd'] - s:.2f}"); sys.exit(2 if s >= n['han_muc_usd'] else 3 if s >= n['bao_khi_usd'] else 0)
