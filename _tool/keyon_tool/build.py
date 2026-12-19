# KeyOn 주간 글 만들기 (그램 임시 도구, 2026-12-12)
# 사용: python3 build.py posts/posts_1214.py [...]   → out/YYYY-MM-DD/ 에 카드·메타 json·한눈에
#       python3 build.py --week 2026-12-14 2026-12-20  → out/week-MMDD-MMDD/index.html (주간 도우미)
import sys, os, json, shutil, importlib.util, html, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cards

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
REPO_RAW = 'https://raw.githubusercontent.com/kiop10277-glitch/keyon-cards/main'
REPO_IO = 'https://kiop10277-glitch.github.io/keyon-cards'
KAKAO = 'https://kion-rent.netlify.app'   # 12/18 카톡 → 랜딩
TIMES = ['08:00', '12:00', '16:00', '20:00']
BASE_TAGS = '#자동차리스 #장기렌트 #실시간견적 #빠른출고 #KeyOn #KeyOn의김과장'
CATS = [l.strip() for l in open(os.path.join(HERE, '카테고리.txt'), encoding='utf-8') if '>' in l]

def load(path):
    spec = importlib.util.spec_from_file_location('p', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def check(m):
    errs = []
    if len(m.POSTS) != 4: errs.append('글이 4개가 아님')
    for i, p in enumerate(m.POSTS):
        if p['cat'] not in CATS: errs.append(f"{i+1}번 카테고리 이상: {p['cat']}")
        if len(p['cards']) != len(p['paras']): errs.append(f"{i+1}번 카드 {len(p['cards'])}장 / 문단 {len(p['paras'])}개")
        body = ''.join(h + b for h, b in p['paras'])
        n = len(re.sub(r'<[^>]+>', '', body))
        if not (1400 <= n <= 2300): errs.append(f"{i+1}번 본문 {n}자")
        k = p['keyword']
        if not p['title'].startswith(k): errs.append(f"{i+1}번 제목이 키워드로 시작 안 함")
        if not (22 <= len(p['title']) <= 38): errs.append(f"{i+1}번 제목 {len(p['title'])}자")
        cnt = body.count(k)
        if cnt < 3: errs.append(f"{i+1}번 키워드 {cnt}번")
    th = m.SNS['threads']
    if len(th) != 2: errs.append('스레드 2개 아님 (12/18 대표님: 하루 2개, 08:30·20:30)')
    for j, t in enumerate(th):
        L = len(t['text'])
        if L > 500: errs.append(f'스레드{j+1} {L}자')
        if j == 0 and t['text'].count('\n') + 1 > 5: errs.append('스레드1 5줄 넘음')
        if j > 0 and not (180 <= L <= 420): errs.append(f'스레드{j+1} {L}자')
        if t['text'].count('#') != 1: errs.append(f'스레드{j+1} 태그 {t["text"].count("#")}개')
        if 'http' in t['text'] or 'pf.kakao' in t['text']: errs.append(f'스레드{j+1} 본문에 링크')
        if 'http' in t.get('reply', '') or 'netlify' in t.get('reply', ''): errs.append(f'스레드{j+1} 답글에 링크(올릴 때 랜딩 줄을 붙임)')
        if j == 0:
            pl = t.get('poll') or []
            if not (3 <= len(pl) <= 4) or any(len(x) > 25 for x in pl): errs.append('스레드1 설문 항목 3~4개·25자 이하 아님')
    fb = m.SNS['facebook']
    if 'http' in fb or not fb.rstrip().endswith('상담전화 1533-8419'): errs.append('페북 글: 링크 없이 끝줄 "상담전화 1533-8419"')
    import json as _j
    _all = _j.dumps(m.SNS, ensure_ascii=False)
    if '카톡' in _all or 'kakao' in _all or '카카오톡' in _all: errs.append('메타 글에 카톡 (12/18부터 카톡 빼고 랜딩만)')
    return errs

def para_html(head, body):
    b = body.replace('\n', '<br>')
    h = f'<b>{head}</b><br>' if head else ''
    return f'<p style="text-align:left;"><span style="font-size:19px;">{h}{b}</span></p>'

def img_html(url):
    return f'<div style="text-align:center;"><img src="{url}" width="500" height="500"></div>'

CLOSING = ('<div style="text-align:center;"><span style="font-size:28px;">━━━━━━━━━━━━━━━━</span></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;"><b>발품은 김과장이, 혜택은 고객님께</b></span></a></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;">📞 상담전화 <b>1533-8419</b></span></a></div>\n'
           f'<div style="text-align:center;"><a href="{KAKAO}"><span style="font-size:28px;">🚗 <b>1분 견적 확인하기</b></span></a></div>\n'
           '<div style="text-align:center;"><span style="font-size:28px;">━━━━━━━━━━━━━━━━</span></div>')

def build_day(path):
    m = load(path)
    errs = check(m)
    D = m.DATE
    od = os.path.join(OUT, D)
    os.makedirs(od, exist_ok=True)
    allpaths = []
    blog = []
    for i, p in enumerate(m.POSTS, 1):
        paths = cards.render(p['cards'], os.path.join(od, 'blog', f'p{i}'))
        allpaths += paths
        urls = [f'{REPO_RAW}/{D}/blog/p{i}/{k:02d}.jpg' for k in range(1, len(paths) + 1)]
        full = ''.join(img_html(u) + para_html(h, b) for u, (h, b) in zip(urls, p['paras'])) + CLOSING
        text_only = ''.join(para_html(h, b) for h, b in p['paras']) + CLOSING
        tags = BASE_TAGS + ' ' + ' '.join('#' + t for t in p['tags'])
        blog.append(dict(n=i, time=TIMES[i - 1], cat=p['cat'], title=p['title'], keyword=p['keyword'], tags=tags,
                         full=full, text=text_only, prev=[f'{REPO_IO}/{D}/blog/p{i}/{k:02d}.jpg' for k in range(1, len(paths) + 1)],
                         chars=len(re.sub(r'<[^>]+>', '', ''.join(h + b for h, b in p['paras'])))))
    # 메타 카드 = 지정한 글(기본 12시)의 카드
    mi = m.SNS.get('from', 2)
    src = os.path.join(od, 'blog', f'p{mi}')
    photos = []
    for f in sorted(os.listdir(src)):
        shutil.copy(os.path.join(src, f), os.path.join(od, f))
        photos.append(f'{REPO_IO}/{D}/{f}')
    meta = dict(date=D, insta=m.SNS.get('insta', ''), facebook=m.SNS['facebook'], threads=m.SNS['threads'], photo_urls=photos)
    json.dump(meta, open(os.path.join(od, '메타_올릴글.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(date=D, date_ko=m.DATE_KO, posts=blog), open(os.path.join(od, 'blog_data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cards.sheet(allpaths, os.path.join(od, f'{D}_한눈에.jpg'), cols=8, s=240)
    return D, errs, [(b['time'], b['chars'], b['title']) for b in blog]

CSS = open(os.path.join(HERE, 'helper.css'), encoding='utf-8').read()
JS = open(os.path.join(HERE, 'helper.js'), encoding='utf-8').read()

def e(s): return html.escape(s)

def week(start, end):
    import datetime as dt
    d0 = dt.date.fromisoformat(start); d1 = dt.date.fromisoformat(end)
    days = []
    d = d0
    while d <= d1:
        p = os.path.join(OUT, d.isoformat(), 'blog_data.json')
        if os.path.exists(p):
            days.append((d, json.load(open(p, encoding='utf-8')), json.load(open(os.path.join(OUT, d.isoformat(), '메타_올릴글.json'), encoding='utf-8'))))
        d += dt.timedelta(days=1)
    wd = '월화수목금토일'
    n = sum(len(x[1]['posts']) for x in days)
    title = f'KeyOn 블로그 {d0.month}월 {d0.day}일({wd[d0.weekday()]}) ~ {d1.month}월 {d1.day}일({wd[d1.weekday()]}) ({n}개)'
    nav = ''.join(f'<button class="db" data-d="d{d.strftime("%m%d")}_day">{wd[d.weekday()]} {d.month}/{d.day}<span class="cnt"></span></button>' for d, _, _ in days)
    body = []
    for d, bd, meta in days:
        k = d.strftime('%m%d'); dk = f'{d.month}월 {d.day}일({wd[d.weekday()]})'
        tabs = ''.join(f'<button class="tb" data-t="d{k}_post{p["n"]}"><b>{p["time"]}<i class="dn">✔</i></b><small>{e(p["cat"].split(" > ")[1])}</small></button>' for p in bd['posts'])
        tabs += f'<button class="tb" data-t="d{k}_meta"><b>메타</b><small>페북·스레드</small></button>'
        secs = []
        for p in bd['posts']:
            i = p['n']; pid = f'd{k}_{i}'
            pv = ''.join(f'<img class="pv" src="{u}" loading="lazy">' for u in p['prev'][:3])
            secs.append(f'''<section class="post tabp" id="d{k}_post{i}" hidden>
  <div class="ph"><span class="tm">{p["time"]}</span><h2>{e(p["title"])}</h2></div>
  <div class="meta">예약 시간 <b>{dk} {p["time"]}</b><br>카테고리 <b class="cat">{e(p["cat"])}</b></div>
  <div class="lbl">① 본문</div>
  <div class="one"><b>제일 쉬운 방법</b> — 아래 버튼 하나로 <b>사진 {len(p["prev"])}장 + 본문</b>이 순서대로 복사돼요. 네이버 본문에 <b>Ctrl+V</b> 한 번이면 끝. <button onclick="cp('full{pid}',this)">본문+사진 한 번에 복사</button><div class="hide" id="full{pid}">{p["full"]}</div></div>
  <div class="pvs">{pv}</div><div class="tip">카드뉴스 미리보기(앞 3장)</div>
  <div class="lbl">② 제목</div>
  <div class="para"><div class="box" id="t{pid}">{e(p["title"])}</div><button onclick="cp('t{pid}',this)">제목 복사</button></div>
  <div class="lbl">③ 발행</div>
  <div class="para"><div class="box">태그: <span id="g{pid}">{e(p["tags"])}</span></div><button onclick="cp('g{pid}',this)">태그 복사</button></div>
  <ol class="pub"><li>오른쪽 위 <b>발행</b> → 카테고리 <b>{e(p["cat"])}</b></li><li>태그 칸에 붙여넣기</li><li>발행 시간 <b>예약</b> → 날짜 <b>{dk}</b>, 시간 <b>{p["time"]}</b></li><li>공지사항 등록은 <b>체크하지 않기</b> → 아래 <b>발행</b></li></ol>
  <button class="done" data-k="{d.isoformat()}_{i}" data-t="d{k}_post{i}">예약 다 했어요 ✔</button>
  <details class="more"><summary>사진·글 하나씩 넣기 (한 번에 복사가 안 될 때 눌러서 펼치기)</summary>
  <div class="easy">사진을 하나씩 [사진 복사] → 네이버에 Ctrl+V 하고, 그 아래에 본문 전체를 붙여넣기. <button onclick="cp('all{pid}',this)">본문 전체 복사</button><div class="hide" id="all{pid}">{p["text"]}</div></div>
  {''.join(f'<figure><img class="pv" src="{u}" crossorigin="anonymous" loading="lazy"><button onclick="cpimg(this)">사진 복사</button></figure>' for u in p["prev"])}
  </details>
</section>''')
        th = ''.join(f'<div class="lbl">스레드 {j+1} · {t["time"]}</div><div class="para"><div class="box" id="d{k}_th{j+1}">{e(t["text"]).replace(chr(10), "<br>")}</div><button onclick="cp(\'d{k}_th{j+1}\',this)">복사</button></div><div class="para"><div class="box">첫 답글: {e(t["reply"])}</div></div>' + (f'<div class="para"><div class="box">설문: {e(" / ".join(t["poll"]))}</div></div>' if t.get("poll") else '') for j, t in enumerate(meta['threads']))
        secs.append(f'''<section class="post tabp" id="d{k}_meta" hidden>
  <div class="ph"><span class="tm">메타</span><h2>페이스북 · 스레드</h2></div>
  <div class="meta">사진: 블로그 12:00 글 카드뉴스 · 그램과 연결된 프로젝트 대화가 정해진 시간(스레드 08:30·20:30, 페북 18:50)에 올립니다. 인스타는 사연툰만 올려서 여기엔 없어요(12/18 대표님). 스레드 첫 답글 맨 위에 1분 견적 링크 줄을 붙여 올려요.</div>
  <div class="lbl">페이스북 (카드뉴스 + 짧은 글, 링크 없이)</div>
  <div class="para"><div class="box" id="d{k}_fb">{e(meta["facebook"]).replace(chr(10), "<br>")}</div><button onclick="cp('d{k}_fb',this)">복사</button></div>
  {th}
</section>''')
        body.append(f'<div class="daypanel" id="d{k}_day" hidden><nav class="tabs">{tabs}</nav>\n' + '\n'.join(secs) + '</div>')
    page = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><style>{CSS}</style></head><body>'
            f'<header><h1>{e(title)}</h1><p>요일 → 시간 순서로 눌러 예약하세요. 한 글 끝나면 <b>[예약 다 했어요 ✔]</b>를 눌러 두면 요일 옆에 몇 개 했는지 보여요.</p><nav class="days">{nav}</nav></header><main>'
            + '\n'.join(body) + f'</main><script>{JS}</script></body></html>')
    wdn = os.path.join(OUT, f'week-{d0.strftime("%m%d")}-{d1.strftime("%m%d")}')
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
