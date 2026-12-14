# 두 번째 블로그(신용 걱정 차 마련) 글 만들기 — build.py와 같은 도우미 모양, 초록 카드, 메타 없음
# 사용: python3 build2.py posts2/posts2_1215.py ...   → out2/YYYY-MM-DD/
#       python3 build2.py --week 2026-12-14 2026-12-20 → out2/week2-MMDD-MMDD/index.html
import sys, os, json, re, html, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cards
# ---- 초록 테마 (첫 블로그 남색과 다르게) ----
cards.NAVY2 = (12, 88, 72)
cards.NAVY = (12, 88, 72)
cards.BG_A = (240, 248, 245)
cards.SUB = (196, 232, 220)
cards.YLT = (255, 236, 160)
import build as B

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out2')
REPO_RAW = B.REPO_RAW
REPO_IO = B.REPO_IO
KAKAO = B.KAKAO
TIMES = ['09:00', '13:00', '17:00', '21:00']
BASE_TAGS = '#신용걱정차마련 #장기렌트심사 #KeyOn'
CATS = ['신용점수 기초 > 신용점수 올리기', '신용점수 기초 > 조회와 연체',
        '심사 준비 > 심사에서 보는 것', '심사 준비 > 서류와 소득 증빙', '심사 준비 > 보증금 선납금',
        '조심하세요 > 무심사 명의대여 사기', '조심하세요 > 계약서 주의점',
        '내 예산에 맞는 차 > 예산별 차 고르기', '내 예산에 맞는 차 > 신차 중고 승계 비교']
BANNED = ['무심사 가능', '100%', '무조건 승인', '무조건 출고', '신용불량 OK', '누구나 승인', '누구나 출고']

CLOSING = ('<div style="text-align:center;"><span style="font-size:28px;">━━━━━━━━━━━━━━━━</span></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;"><b>신용 걱정, 혼자 고민하지 마세요</b></span></a></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;">📞 상담 <b>010-7936-5223</b></span></a></div>\n'
           '<div style="text-align:center;"><span style="font-size:24px;">심사는 렌트·리스사가 하며 결과는 사람마다 달라요</span></div>\n'
           '<div style="text-align:center;"><span style="font-size:28px;">━━━━━━━━━━━━━━━━</span></div>')


def check(m):
    errs = []
    for i, p in enumerate(m.POSTS):
        if p['cat'] not in CATS: errs.append(f"{i+1}번 카테고리 이상: {p['cat']}")
        if len(p['cards']) != len(p['paras']): errs.append(f"{i+1}번 카드 {len(p['cards'])} / 문단 {len(p['paras'])}")
        body = ''.join(h + b for h, b in p['paras'])
        n = len(re.sub(r'<[^>]+>', '', body))
        if not (1200 <= n <= 2300): errs.append(f"{i+1}번 본문 {n}자")
        if not p['title'].startswith(p['keyword']): errs.append(f"{i+1}번 제목이 키워드로 시작 안 함")
        if not (20 <= len(p['title']) <= 38): errs.append(f"{i+1}번 제목 {len(p['title'])}자")
        if body.count(p['keyword']) < 3: errs.append(f"{i+1}번 키워드 {body.count(p['keyword'])}번")
        for w in BANNED:
            if w in body or w in p['title']: errs.append(f"{i+1}번 금지 표현: {w}")
    return errs


def build_day(path):
    spec = importlib.util.spec_from_file_location('p', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    errs = check(m)
    D = m.DATE
    od = os.path.join(OUT, D)
    os.makedirs(od, exist_ok=True)
    blog, allpaths = [], []
    for i, p in enumerate(m.POSTS, 1):
        paths = cards.render(p['cards'], os.path.join(od, f'p{i}'))
        allpaths += paths
        urls = [f'{REPO_RAW}/b2/{D}/p{i}/{k:02d}.jpg' for k in range(1, len(paths) + 1)]
        full = ''.join(B.img_html(u) + B.para_html(h, b) for u, (h, b) in zip(urls, p['paras'])) + CLOSING
        text_only = ''.join(B.para_html(h, b) for h, b in p['paras']) + CLOSING
        tags = BASE_TAGS + ' ' + ' '.join('#' + t for t in p['tags'])
        blog.append(dict(n=i, time=p.get('time', TIMES[i - 1]), cat=p['cat'], title=p['title'], keyword=p['keyword'], tags=tags,
                         full=full, text=text_only, prev=[f'{REPO_IO}/b2/{D}/p{i}/{k:02d}.jpg' for k in range(1, len(paths) + 1)],
                         chars=len(re.sub(r'<[^>]+>', '', ''.join(h + b for h, b in p['paras'])))))
    json.dump(dict(date=D, date_ko=m.DATE_KO, posts=blog), open(os.path.join(od, 'blog_data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cards.sheet(allpaths, os.path.join(od, f'{D}_한눈에.jpg'), cols=7, s=240)
    return D, errs, [(b['time'], b['chars'], b['title']) for b in blog]


def e(s): return html.escape(s)


def week(start, end):
    import datetime as dt
    d0 = dt.date.fromisoformat(start); d1 = dt.date.fromisoformat(end)
    days, d = [], d0
    while d <= d1:
        p = os.path.join(OUT, d.isoformat(), 'blog_data.json')
        if os.path.exists(p): days.append((d, json.load(open(p, encoding='utf-8'))))
        d += dt.timedelta(days=1)
    wd = '월화수목금토일'
    n = sum(len(x[1]['posts']) for x in days)
    title = f'신용 걱정 차 마련 블로그 {d0.month}월 {d0.day}일 ~ {d1.month}월 {d1.day}일 ({n}개)'
    nav = ''.join(f'<button class="db" data-d="d{d.strftime("%m%d")}_day">{wd[d.weekday()]} {d.month}/{d.day}<span class="cnt"></span></button>' for d, _ in days)
    body = []
    for d, bd in days:
        k = d.strftime('%m%d'); dk = f'{d.month}월 {d.day}일({wd[d.weekday()]})'
        tabs = ''.join(f'<button class="tb" data-t="d{k}_post{p["n"]}"><b>{p["time"]}<i class="dn">✔</i></b><small>{e(p["cat"].split(" > ")[1])}</small></button>' for p in bd['posts'])
        secs = []
        for p in bd['posts']:
            i = p['n']; pid = f'd{k}_{i}'
            pv = ''.join(f'<img class="pv" src="{u}" loading="lazy">' for u in p['prev'][:3])
            secs.append(f'''<section class="post tabp" id="d{k}_post{i}" hidden>
  <div class="ph"><span class="tm">{p["time"]}</span><h2>{e(p["title"])}</h2></div>
  <div class="meta">예약 시간 <b>{dk} {p["time"]}</b><br>카테고리 <b class="cat">{e(p["cat"])}</b></div>
  <div class="lbl">① 본문</div>
  <div class="one"><b>제일 쉬운 방법</b> — 아래 버튼 하나로 <b>사진 {len(p["prev"])}장 + 본문</b>이 순서대로 복사돼요. <button onclick="cp('full{pid}',this)">본문+사진 한 번에 복사</button><div class="hide" id="full{pid}">{p["full"]}</div></div>
  <div class="pvs">{pv}</div><div class="tip">카드뉴스 미리보기(앞 3장)</div>
  <div class="lbl">② 제목</div>
  <div class="para"><div class="box" id="t{pid}">{e(p["title"])}</div><button onclick="cp('t{pid}',this)">제목 복사</button></div>
  <div class="lbl">③ 발행</div>
  <div class="para"><div class="box">태그: <span id="g{pid}">{e(p["tags"])}</span></div><button onclick="cp('g{pid}',this)">태그 복사</button></div>
  <ol class="pub"><li>발행 → 카테고리 <b>{e(p["cat"])}</b></li><li>태그 붙여넣기</li><li>예약 <b>{dk} {p["time"]}</b></li></ol>
  <button class="done" data-k="b2_{d.isoformat()}_{i}" data-t="d{k}_post{i}">예약 다 했어요 ✔</button>
</section>''')
        body.append(f'<div class="daypanel" id="d{k}_day" hidden><nav class="tabs">{tabs}</nav>\n' + '\n'.join(secs) + '</div>')
    css = B.CSS + ' header{background:#0C5848!important} .tm{background:#0C5848!important}'
    page = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><style>{css}</style></head><body>'
            f'<header><h1>{e(title)}</h1><p>두 번째 블로그용 도우미예요. 바탕화면 [KeyOn 블로그 예약] 4·5번이 이 페이지를 읽어 예약해요.</p><nav class="days">{nav}</nav></header><main>'
            + '\n'.join(body) + f'</main><script>{B.JS}</script></body></html>')
    wdn = os.path.join(OUT, f'week2-{d0.strftime("%m%d")}-{d1.strftime("%m%d")}')
    os.makedirs(wdn, exist_ok=True)
    open(os.path.join(wdn, 'index.html'), 'w', encoding='utf-8').write(page)
    return wdn, n


if __name__ == '__main__':
    if sys.argv[1] == '--week':
        print(week(sys.argv[2], sys.argv[3]))
    else:
        for a in sys.argv[1:]:
            D, errs, info = build_day(a)
            print(D, info)
            print('  확인:', errs or '이상 없음')
