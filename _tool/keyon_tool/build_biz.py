# 사업자 신용 추가 블로그 글(하루 2개, 10:30·14:00) 만들기 + 주간 도우미에 끼워 넣기 (2026-12-14 밤)
# 사용: python3 build_biz.py posts_biz/biz_1215.py [...]      → 저장소 YYYY-MM-DD/blog/p5·p6 카드 + 도우미 주입
#       python3 build_biz.py --check posts_biz/biz_1215.py   → 점검만
import sys, os, re, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cards
from build import para_html, img_html, e, CATS, REPO_RAW, REPO_IO, BASE_TAGS, KAKAO

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
def week_path(D):
    # 그 날짜가 들어 있는 주(월~일)의 도우미 (12/19: 주마다 바꾸지 않게)
    import datetime as dt
    d = dt.date.fromisoformat(D); a = d - dt.timedelta(days=d.weekday()); z = a + dt.timedelta(days=6)
    p = os.path.join(REPO, f'week-{a:%m%d}-{z:%m%d}', 'index.html')
    if not os.path.exists(p) and a.isoformat() == '2026-12-14': p = os.path.join(REPO, 'week-1214-1220', 'index.html')
    return p
LANDING = 'https://kion-rent.netlify.app'
LAND_DIV = f'<div style="text-align:center;"><a href="{LANDING}"><span style="font-size:28px;">🚗 <b>1분 견적 확인하기</b></span></a></div>'
PHONE_DIV_END = '📞 상담전화 <b>1533-8419</b></span></a></div>'
CLOSING = ('<div style="text-align:center;"><span style="font-size:28px;">━━━━━━━━━━━━━━━━</span></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;"><b>발품은 김과장이, 혜택은 고객님께</b></span></a></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;">📞 상담전화 <b>1533-8419</b></span></a></div>\n'
           + LAND_DIV + '\n'
           '<div style="text-align:center;"><span style="font-size:28px;">━━━━━━━━━━━━━━━━</span></div>')
SLOTS = {5: '10:30', 6: '14:00'}
AFTER = {5: 1, 6: 2}   # p5는 08:00 글 뒤, p6은 12:00 글 뒤
BANNED = ['무심사', '100% 승인', '무조건 출고', '무조건 승인', '신용불량 OK', '누구나 승인', '누구나 가능', '100%']
WD = '월화수목금토일'


def load(path):
    spec = importlib.util.spec_from_file_location('p', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def text_len(p):
    return len(re.sub(r'<[^>]+>', '', ''.join(h + b for h, b in p['paras'])))


def check(m):
    errs = []
    if len(m.POSTS) != 2: errs.append('글이 2개가 아님')
    for i, p in enumerate(m.POSTS):
        n = i + 5
        if p['cat'] not in CATS: errs.append(f"p{n} 카테고리 이상: {p['cat']}")
        if len(p['cards']) != len(p['paras']): errs.append(f"p{n} 카드 {len(p['cards'])} / 문단 {len(p['paras'])}")
        L = text_len(p)
        if not (1500 <= L <= 2200): errs.append(f'p{n} 본문 {L}자')
        k = p['keyword']
        if not p['title'].startswith(k): errs.append(f'p{n} 제목이 키워드로 시작 안 함')
        if not (22 <= len(p['title']) <= 38): errs.append(f"p{n} 제목 {len(p['title'])}자")
        body = ''.join(h + b for h, b in p['paras'])
        c = body.count(k)
        if not (4 <= c <= 7): errs.append(f'p{n} 키워드 {c}번')
        if '렌트·리스사가 하고 결과는 사람마다 달라요' not in body: errs.append(f'p{n} 심사 안내 문장 없음')
        for b in BANNED:
            if b in body or b in p['title']: errs.append(f'p{n} 금지 표현: {b}')
        heads = [h for h, _ in p['paras'] if h]
        if sum(1 for h in heads if any(w in h for w in k.split())) < 2: errs.append(f'p{n} 검색어형 소제목 2곳 미만')
    return errs


def section(D, k, dk, p, n, nimg):
    pid = f'd{k}_{n}'
    pv = ''.join(f'<img class="pv" src="{u}" loading="lazy">' for u in p['prev'][:3])
    return f'''<section class="post tabp" id="d{k}_post{n}" hidden>
  <div class="ph"><span class="tm">{p["time"]}</span><h2>{e(p["title"])}</h2></div>
  <div class="meta">예약 시간 <b>{dk} {p["time"]}</b><br>카테고리 <b class="cat">{e(p["cat"])}</b></div>
  <div class="lbl">① 본문</div>
  <div class="one"><b>제일 쉬운 방법</b> — 아래 버튼 하나로 <b>사진 {nimg}장 + 본문</b>이 순서대로 복사돼요. 네이버 본문에 <b>Ctrl+V</b> 한 번이면 끝. <button onclick="cp('full{pid}',this)">본문+사진 한 번에 복사</button><div class="hide" id="full{pid}">{p["full"]}</div></div>
  <div class="pvs">{pv}</div><div class="tip">카드뉴스 미리보기(앞 3장)</div>
  <div class="lbl">② 제목</div>
  <div class="para"><div class="box" id="t{pid}">{e(p["title"])}</div><button onclick="cp('t{pid}',this)">제목 복사</button></div>
  <div class="lbl">③ 발행</div>
  <div class="para"><div class="box">태그: <span id="g{pid}">{e(p["tags"])}</span></div><button onclick="cp('g{pid}',this)">태그 복사</button></div>
  <ol class="pub"><li>오른쪽 위 <b>발행</b> → 카테고리 <b>{e(p["cat"])}</b></li><li>태그 칸에 붙여넣기</li><li>발행 시간 <b>예약</b> → 날짜 <b>{dk}</b>, 시간 <b>{p["time"]}</b></li><li>공지사항 등록은 <b>체크하지 않기</b> → 아래 <b>발행</b></li></ol>
  <button class="done" data-k="{D}_{n}" data-t="d{k}_post{n}">예약 다 했어요 ✔</button>
  <details class="more"><summary>사진·글 하나씩 넣기 (한 번에 복사가 안 될 때 눌러서 펼치기)</summary>
  <div class="easy">사진을 하나씩 [사진 복사] → 네이버에 Ctrl+V 하고, 그 아래에 본문 전체를 붙여넣기. <button onclick="cp('all{pid}',this)">본문 전체 복사</button><div class="hide" id="all{pid}">{p["text"]}</div></div>
  {''.join(f'<figure><img class="pv" src="{u}" crossorigin="anonymous" loading="lazy"><button onclick="cpimg(this)">사진 복사</button></figure>' for u in p["prev"])}
  </details>
</section>'''


def tab(k, p, n):
    return f'<button class="tb" data-t="d{k}_post{n}"><b>{p["time"]}<i class="dn">✔</i></b><small>{e(p["cat"].split(" > ")[1])}</small></button>'


def build(path, page):
    import datetime as dt
    m = load(path)
    errs = check(m)
    D = m.DATE
    d = dt.date.fromisoformat(D)
    k = d.strftime('%m%d'); dk = f'{d.month}월 {d.day}일({WD[d.weekday()]})'
    out = []
    for i, p in enumerate(m.POSTS):
        n = i + 5
        od = os.path.join(REPO, D, 'blog', f'p{n}')
        paths = cards.render(p['cards'], od)
        urls = [f'{REPO_RAW}/{D}/blog/p{n}/{j:02d}.jpg' for j in range(1, len(paths) + 1)]
        full = ''.join(img_html(u) + para_html(h, b) for u, (h, b) in zip(urls, p['paras'])) + CLOSING
        text = ''.join(para_html(h, b) for h, b in p['paras']) + CLOSING
        q = dict(p, time=SLOTS[n], full=full, text=text, tags=BASE_TAGS + ' ' + ' '.join('#' + t for t in p['tags']),
                 prev=[f'{REPO_IO}/{D}/blog/p{n}/{j:02d}.jpg' for j in range(1, len(paths) + 1)])
        # 같은 글이 이미 있으면 바꿔 끼우기
        sid = f'<section class="post tabp" id="d{k}_post{n}"'
        if sid in page:
            a = page.index(sid); b = page.index('</section>', a) + len('</section>')
            page = page[:a] + section(D, k, dk, q, n, len(paths)) + page[b:]
            ta = page.index(f'<button class="tb" data-t="d{k}_post{n}">'); tb = page.index('</button>', ta) + len('</button>')
            page = page[:ta] + tab(k, q, n) + page[tb:]
        else:
            after = AFTER[n]
            a = page.index(f'<section class="post tabp" id="d{k}_post{after}"'); b = page.index('</section>', a) + len('</section>')
            page = page[:b] + '\n' + section(D, k, dk, q, n, len(paths)) + page[b:]
            ta = page.index(f'<button class="tb" data-t="d{k}_post{after}">'); tb = page.index('</button>', ta) + len('</button>')
            page = page[:tb] + tab(k, q, n) + page[tb:]
        json.dump(dict(date=D, n=n, time=SLOTS[n], cat=p['cat'], title=p['title'], keyword=p['keyword'], tags=q['tags'],
                       chars=text_len(p), cards=len(paths)),
                  open(os.path.join(REPO, D, 'blog', f'p{n}', 'post.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        out.append((n, SLOTS[n], text_len(p), p['title']))
        cards.sheet(paths, os.path.join(REPO, D, 'blog', f'p{n}', '한눈에.jpg'), cols=4, s=300)
    return page, D, errs, out


def finish(page):
    # 12/15 이후 기존 글 맺음말에도 랜딩페이지 줄(아직 예약 안 된 글에 적용됨)
    parts = re.split(r'(<div class="daypanel" id="d\d{4}_day")', page)
    res = parts[0]
    for i in range(1, len(parts), 2):
        head, body = parts[i], parts[i + 1]
        if 'd1214_day' not in head:
            body = re.sub(re.escape(PHONE_DIV_END) + r'(?!\s*' + re.escape(LAND_DIV) + ')', PHONE_DIV_END + LAND_DIV, body)
        res += head + body
    n = res.count('<section class="post tabp" id="d') - res.count('_meta" hidden>')
    res = re.sub(r'\((\d+)개\)</title>', f'({n}개)</title>', res)
    res = re.sub(r'\((\d+)개\)</h1>', f'({n}개)</h1>', res)
    return res, n


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[0] == '--check':
        for a in args[1:]:
            print(a, check(load(a)) or '이상 없음')
        sys.exit()
    WEEK = week_path(load(args[0]).DATE)
    page = open(WEEK, encoding='utf-8').read()
    for a in args:
        page, D, errs, out = build(a, page)
        print(D, out, '\n  확인:', errs or '이상 없음')
    page, n = finish(page)
    open(WEEK, 'w', encoding='utf-8').write(page)
    print('도우미 글 수', n)
