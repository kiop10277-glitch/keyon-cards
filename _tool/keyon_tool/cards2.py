# KeyOn의 김과장 · '저장각 체크리스트' 카드 (추가 메타 글용, 2026-12-14)
# 기존 카드(cards.py: 화이트 표지 + 남색 본문)와 다르게: 노란 표지 · 흰 바탕 번호 카드 · 남색 한 장 요약 · 팔로우 카드
# 아래 띠(현대캐피탈 · 010-7936-5223)는 cards.py와 같은 것을 쓴다.
import os
from PIL import Image, ImageDraw
import cards as K
from cards import F, rrect, fitw, band, paste_emoji, W, H, NAVY2, YEL, WHITE, INK, GRAY, BLUE, RED

CREAM = (255, 250, 235)
LINE = (232, 236, 244)


def _ribbon(img, text, x=70, y=64, dark=False):
    d = ImageDraw.Draw(img)
    f = F('xb', 30)
    tw = f.getlength(text)
    rrect(img, (x, y, x + tw + 96, y + 56), 28, NAVY2 if not dark else YEL)
    paste_emoji(img, '🔖', x + 34, y + 28, 34)
    d.text((x + 62, y + 28), text, font=f, fill=WHITE if not dark else NAVY2, anchor='lm')


def cover(c, n):
    img = Image.new('RGB', (W, H), YEL)
    d = ImageDraw.Draw(img)
    _ribbon(img, '저장해 두세요')
    d.text((1010, 92), f'체크리스트 {n}가지', font=F('xb', 32), fill=NAVY2, anchor='rm')
    f = K._same_fit('xb', 128, [c['t1'], c['t2']], 940, 70)
    y = 250
    d.text((70, y), c['t1'], font=f, fill=NAVY2)
    y2 = y + int(f.size * 1.22)
    w2 = f.getlength(c['t2'])
    d.rectangle((62, y2 + int(f.size * 0.18), 70 + w2 + 10, y2 + int(f.size * 1.08)), fill=NAVY2)
    d.text((70, y2), c['t2'], font=f, fill=YEL)
    if c.get('sub'):
        d.text((70, y2 + int(f.size * 1.5)), c['sub'], font=fitw('b', 44, c['sub'], 940), fill=NAVY2)
    # 오른쪽 아래 큰 그림
    rrect(img, (760, 640, 1010, 890), 60, WHITE, shadow=True)
    paste_emoji(img, c.get('icon', '📋'), 885, 765, 150)
    d.text((70, 880), '옆으로 넘겨 보세요  →', font=F('xb', 40), fill=NAVY2, anchor='lm')
    band(img)
    return img


def item(c, i, n, page, total):
    img = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((70, 92), 'KeyOn의 김과장 체크리스트', font=F('b', 30), fill=GRAY, anchor='lm')
    d.text((1010, 92), f'{page}/{total}', font=F('b', 30), fill=GRAY, anchor='rm')
    # 진행 막대
    for k in range(n):
        x0 = 70 + k * (940 / n)
        rrect(img, (x0, 136, x0 + 940 / n - 10, 146), 5, NAVY2 if k <= i else LINE)
    # 큰 번호
    d.text((70, 190), f'{i + 1:02d}', font=F('title', 190), fill=YEL)
    rrect(img, (790, 200, 1010, 420), 50, CREAM)
    paste_emoji(img, c['icon'], 900, 310, 140)
    ft = K._same_fit('xb', 86, [c['t1'], c.get('t2', '')], 940, 56)
    y = 450
    d.text((70, y), c['t1'], font=ft, fill=NAVY2)
    if c.get('t2'):
        d.text((70, y + int(ft.size * 1.2)), c['t2'], font=ft, fill=NAVY2)
        y += int(ft.size * 1.2)
    y += int(ft.size * 1.45)
    # 설명 상자
    rrect(img, (70, y, 1010, 925), 28, (246, 248, 252))
    lines = c['lines']
    step = (925 - y) / (len(lines) + 0.4)
    for k, t in enumerate(lines):
        emph = isinstance(t, (list, tuple))
        t = t[1] if emph else t
        yy = y + step * (k + 0.7)
        paste_emoji(img, '⚠' if emph else '✅', 118, yy, 42)
        d.text((160, yy), t, font=fitw('xb' if emph else 'b', 50, t, 820), fill=RED if emph else INK, anchor='lm')
    band(img, dark=True)
    return img


def summary(items, title, page, total):
    img = Image.new('RGB', (W, H), NAVY2)
    d = ImageDraw.Draw(img)
    _ribbon(img, '캡처해 두세요', dark=True)
    d.text((1010, 92), f'{page}/{total}', font=F('b', 30), fill=(200, 212, 240), anchor='rm')
    d.text((70, 170), '한 장 요약', font=F('xb', 44), fill=YEL)
    d.text((70, 230), title, font=fitw('xb', 70, title, 940, 44), fill=WHITE)
    n = len(items)
    y0, y1 = 350, 930
    gap = 14
    rh = min(130, (y1 - y0 - gap * (n - 1)) / n)
    for k, c in enumerate(items):
        y = y0 + k * (rh + gap)
        cy = y + rh / 2
        rrect(img, (70, y, 1010, y + rh), 24, WHITE)
        rrect(img, (96, cy - 30, 156, cy + 30), 12, YEL)
        d.text((126, cy), '✓', font=F('xb', 40), fill=NAVY2, anchor='mm')
        t = c['t1'] + (' ' + c['t2'] if c.get('t2') else '')
        d.text((186, cy), t, font=fitw('xb', 46, t, 790), fill=NAVY2, anchor='lm')
    band(img, dark=True)
    return img


def follow(c, page, total):
    img = Image.new('RGB', (W, H), YEL)
    d = ImageDraw.Draw(img)
    d.text((1010, 92), f'{page}/{total}', font=F('b', 30), fill=NAVY2, anchor='rm')
    paste_emoji(img, '🙋', 540, 250, 170)
    d.text((540, 420), c.get('f1', '이런 체크리스트,'), font=F('xb', 76), fill=NAVY2, anchor='mm')
    d.text((540, 515), c.get('f2', '매주 올려요'), font=F('xb', 76), fill=NAVY2, anchor='mm')
    rrect(img, (150, 600, 930, 700), 50, NAVY2)
    d.text((540, 650), '팔로우하고 먼저 받아 보세요', font=F('xb', 46), fill=YEL, anchor='mm')
    rrect(img, (150, 730, 930, 900), 30, WHITE)
    paste_emoji(img, '💬', 230, 815, 70)
    d.text((290, 785), c.get('k1', '1분 견적 확인'), font=fitw('b', 40, c.get('k1', '1분 견적 확인'), 610), fill=GRAY, anchor='lm')
    d.text((290, 845), c.get('k2', 'kion-rent.netlify.app'), font=fitw('xb', 46, c.get('k2', 'kion-rent.netlify.app'), 610), fill=NAVY2, anchor='lm')
    band(img)
    return img


def render(set_, outdir):
    """set_ = dict(t1, t2, sub, icon, items=[dict(icon,t1,t2,lines)], sum_title, f1, f2, k1, k2)"""
    os.makedirs(outdir, exist_ok=True)
    items = set_['items']
    total = len(items) + 3
    ims = [cover(set_, len(items))]
    for i, c in enumerate(items):
        ims.append(item(c, i, len(items), i + 2, total))
    ims.append(summary(items, set_.get('sum_title', set_['t1'] + ' ' + set_['t2']), total - 1, total))
    ims.append(follow(set_, total, total))
    paths = []
    for k, im in enumerate(ims, 1):
        p = os.path.join(outdir, f'{k:02d}.jpg')
        im.save(p, quality=90)
        paths.append(p)
    return paths
