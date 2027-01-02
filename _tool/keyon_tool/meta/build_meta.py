import sys, os, json, shutil, re
HERE = os.path.dirname(os.path.abspath(__file__)); TOOL = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(TOOL))
sys.path.insert(0, TOOL); sys.path.insert(0, HERE)
import threads_card
mod = __import__(sys.argv[1])
BASE = 'https://kiop10277-glitch.github.io/keyon-cards'
BAN = ['카톡', 'kakao', '절대', '무조건', '100%', '당신', 'http', '1533', '010-', '최악', '누구나']
errs = []
for date, d in mod.DAYS.items():
    out = os.path.join(REPO, date); os.makedirs(out, exist_ok=True)
    ths = []
    for i, t in enumerate(d['th']):
        name = ['threads_0830.jpg', 'threads_2030.jpg'][i]
        for b in BAN:
            if b in t['text'] or b in t['reply']: errs.append((date, i, 'ban', b))
        if not t['reply'].endswith(mod.END): errs.append((date, i, 'reply end'))
        n = len(t['text'])
        if i == 1 and not (180 <= n <= 420): errs.append((date, i, 'len', n))
        if i == 0 and n > 420: errs.append((date, i, 'len0', n))
        threads_card.make(t['card'], os.path.join(out, name))
        ths.append(dict(time=['08:30', '20:30'][i], text=t['text'], reply=t['reply'], photo=f'{BASE}/{date}/{name}', hook=t['hook']))
    for b in BAN[:6]:
        if b in d['fb']: errs.append((date, 'fb', b))
    src = os.path.join(out, 'blog', d['fb_src'])
    for k in range(1, 9):
        shutil.copy(os.path.join(src, f'0{k}.jpg'), os.path.join(out, f'0{k}.jpg'))
    meta = dict(date=date, insta='', facebook=d['fb'] + mod.FB_END, threads=ths,
                photo_urls=[f'{BASE}/{date}/0{k}.jpg' for k in range(1, 9)])
    json.dump(meta, open(os.path.join(out, '메타_올릴글.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(date, [len(t['text']) for t in d['th']], len(d['fb']))
print('ERR', errs)
