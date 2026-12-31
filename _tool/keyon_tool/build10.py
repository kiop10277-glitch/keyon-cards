# 블로그 10일치 한 번에 (2026-12-31 대표님: "10일씩 올리는걸로")
# 묶음은 2027-01-01부터 10일씩 고정: 0101-0110, 0111-0120, 0121-0130 ... 그램 예약 프로그램(주 단위 주소)은 고치지 않아도 된다: 겹치는 주 주소에 같은 페이지를 넣는다.
# 사용: python3 build10.py 2027-01-01   (시작일)  → 저장소 week-MMDD-MMDD/index.html
#   글: posts10/dMMDD.py 의 POSTS = {1:08:00, 5:10:30, 2:12:00, 6:14:00, 3:16:00, 4:20:00} (pk.W 로 짧게 적음)
import sys, os, re, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cards
from build import para_html, img_html, e, CATS, REPO_RAW, REPO_IO, BASE_TAGS, CLOSING, CSS, JS
from build_biz import load, section, tab, REPO, WD, BANNED
HERE = os.path.dirname(os.path.abspath(__file__))
SLOT = {1: '08:00', 5: '10:30', 2: '12:00', 6: '14:00', 3: '16:00', 4: '20:00'}
def day(d):
    D = d.isoformat(); k = d.strftime('%m%d'); dk = f'{d.month}월 {d.day}일({WD[d.weekday()]})'
    P = load(os.path.join(HERE, 'posts10', f'd{k}.py')).POSTS
    tabs, secs = '', []
    for n, t in SLOT.items():
        p = P[n]; assert p['cat'] in CATS and len(p['cards']) == len(p['paras']), (D, n)
        body = ''.join(h + b for h, b in p['paras'])
        for b in BANNED: assert b not in body, (D, n, b)
        paths = cards.render(p['cards'], os.path.join(REPO, D, 'blog', f'p{n}'))
        N = range(1, len(paths) + 1)
        full = ''.join(img_html(f'{REPO_RAW}/{D}/blog/p{n}/{j:02d}.jpg') + para_html(h, b) for j, (h, b) in zip(N, p['paras'])) + CLOSING
        q = dict(p, time=t, full=full, text=''.join(para_html(h, b) for h, b in p['paras']) + CLOSING,
                 tags=BASE_TAGS + ' ' + ' '.join('#' + x for x in p['tags']), prev=[f'{REPO_IO}/{D}/blog/p{n}/{j:02d}.jpg' for j in N])
        tabs += tab(k, q, n); secs.append(section(D, k, dk, q, n, len(paths)))
        cards.sheet(paths, os.path.join(REPO, D, 'blog', f'p{n}', '한눈에.jpg'), cols=4, s=300)
    return f'<div class="daypanel" id="d{k}_day" hidden><nav class="tabs">{tabs}</nav>\n' + '\n'.join(secs) + '</div>'
def main(start, keep=None):
    d0 = dt.date.fromisoformat(start); days = [d0 + dt.timedelta(i) for i in range(10)]; d1 = days[-1]
    out = [(keep or {}).get(d.strftime('%m%d')) or day(d) for d in days]
    body = '\n'.join(out); n = len(re.findall(r'<section class="post tabp" id="d\d{4}_post\d"', body)); assert n == 60, n
    title = f'KeyOn 블로그 {d0.month}월 {d0.day}일({WD[d0.weekday()]}) ~ {d1.month}월 {d1.day}일({WD[d1.weekday()]}) ({n}개)'
    nav = ''.join(f'<button class="db" data-d="d{d:%m%d}_day">{WD[d.weekday()]} {d.month}/{d.day}<span class="cnt"></span></button>' for d in days)
    page = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><style>{CSS}</style></head><body>'
            f'<header><h1>{e(title)}</h1><p>날짜 → 시간 순서로 눌러 보세요.</p><nav class="days">{nav}</nav></header><main>{body}</main><script>{JS}</script></body></html>')
    w = os.path.join(REPO, f'week-{d0:%m%d}-{d1:%m%d}'); os.makedirs(w, exist_ok=True)
    # 그램 예약 프로그램은 '내일이 든 주(월~일)' 주소를 연다 → 이 10일과 겹치는 모든 주 주소에도 같은 페이지를 넣는다
    ws = {w} | {os.path.join(REPO, f'week-{m:%m%d}-{m + dt.timedelta(6):%m%d}') for m in (d - dt.timedelta(d.weekday()) for d in days)}
    for x in ws:
        os.makedirs(x, exist_ok=True); open(os.path.join(x, 'index.html'), 'w', encoding='utf-8').write(page)
    print(sorted(os.path.basename(x) for x in ws), n)
if __name__ == '__main__':
    keep = None
    if sys.argv[1] == '2027-01-01':   # 1/1~1/3은 이미 만든 주간 도우미에서 그대로
        h = open(os.path.join(REPO, 'week-1228-0103', 'index_7day.html'), encoding='utf-8').read()
        seg = re.split(r'(?=<div class="daypanel" id="d\d{4}_day")', h.split('</main>')[0])
        keep = {}
        for s in seg:
            m = re.match(r'<div class="daypanel" id="d(01\d\d)_day"', s)
            if m:
                s = re.sub(r'<button class="tb" data-t="d\d{4}_meta">.*?</button>', '', s)
                s = re.sub(r'<section class="post tabp" id="d\d{4}_meta".*?</section>', '', s, flags=re.S)
                keep[m[1]] = s.replace('올해 말까지 빌린 차는 기존 800만 원', '2026년 말까지 빌린 차는 기존 800만 원').strip()
    main(sys.argv[1], keep)
