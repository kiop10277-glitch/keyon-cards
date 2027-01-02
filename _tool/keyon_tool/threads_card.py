# 스레드 정리표 그림(1080x1350) — 2027-01-02/threads_2030.jpg 모양을 따라 만든 도구
# spec = dict(top='작은 윗줄', t1='제목 1줄', t2='제목 2줄(형광펜)',
#             rows=[(이름, 작은 설명, 회색 앞말, 빨간 값), ...],  # 3~4줄
#             box=('흰 줄 1', '흰 줄 2 — [[노란 글자]] 가능'), foot='맨 아래 작은 글씨')
import os, re
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, 'fonts', n), s)
XB, B, SB = 'Pretendard-ExtraBold.otf', 'Pretendard-Bold.otf', 'Pretendard-SemiBold.otf'
BG, NAVY, GREY, RED, YEL, LINE = (247, 248, 252), (10, 31, 74), (100, 110, 130), (219, 37, 60), (255, 214, 64), (226, 230, 238)
W, H = 1080, 1350


def tw(d, t, f):
    return d.textlength(t, font=f)


def fit(d, t, name, size, maxw, minsize):
    while size > minsize and tw(d, t, F(name, size)) > maxw:
        size -= 2
    return F(name, size)


def rich(d, x, y, text, f, base, hi):
    for i, part in enumerate(re.split(r'\[\[|\]\]', text)):
        d.text((x, y), part, font=f, fill=hi if i % 2 else base)
        x += tw(d, part, f)


def make(spec, out):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((57, 50), spec['top'], font=F(B, 34), fill=GREY)
    ft = fit(d, max(spec['t1'], spec['t2'], key=len), XB, 78, 966, 56)
    d.text((57, 100), spec['t1'], font=ft, fill=NAVY)
    y2 = 192
    w2 = tw(d, spec['t2'], ft)
    d.rectangle([57, y2 + 48, 57 + w2 + 4, y2 + 92], fill=YEL)
    d.text((57, y2), spec['t2'], font=ft, fill=NAVY)
    rows = spec['rows']
    top, bottom, gap = 293, 945, 18
    rh = min(150, int((bottom - top - gap * (len(rows) - 1)) / len(rows)))
    y = top
    for name, sub, note, val in rows:
        d.rounded_rectangle([57, y, 1023, y + rh], radius=28, fill=(255, 255, 255), outline=LINE, width=2)
        fn = fit(d, name, XB, 46, 470, 34)
        d.text((98, y + rh // 2 - 50), name, font=fn, fill=NAVY)
        fs = fit(d, sub, SB, 29, 470, 22)
        d.text((98, y + rh // 2 + 12), sub, font=fs, fill=GREY)
        left_end = 98 + max(tw(d, name, fn), tw(d, sub, fs)) + 36
        room = 983 - left_end
        fv = fit(d, val, XB, 62, room * 0.72 if note else room, 36)
        vw = tw(d, val, fv)
        d.text((983 - vw, y + rh // 2), val, font=fv, fill=RED, anchor='lm')
        if note:
            fnote = fit(d, note, B, 33, room - vw - 14, 22)
            nw = tw(d, note, fnote)
            d.text((983 - vw - 14 - nw, y + rh // 2 + 4), note, font=fnote, fill=GREY, anchor='lm')
        y += rh + gap
    by = y + 2
    d.rounded_rectangle([57, by, 1023, by + 145], radius=28, fill=NAVY)
    fb = F(B, 36)
    l1, l2 = spec['box']
    fb = fit(d, re.sub(r'\[\[|\]\]', '', max(l1, l2, key=len)), B, 36, 900, 28)
    rich(d, 97, by + 26, l1, fb, (255, 255, 255), YEL)
    rich(d, 97, by + 78, l2, fb, (255, 255, 255), YEL)
    ff = fit(d, spec['foot'], SB, 26, 966, 20)
    d.text((57, by + 170), spec['foot'], font=ff, fill=(120, 128, 145))
    d.rectangle([0, 1200, W, H], fill=NAVY)
    d.text((57, 1228), '현대캐피탈', font=F(XB, 46), fill=(255, 255, 255))
    d.text((57, 1292), '차량 리스렌트 전담법인 · KeyOn의 김과장', font=F(SB, 27), fill=(200, 208, 222))
    f1 = F(SB, 28)
    d.text((1023 - tw(d, '상담전화', f1), 1230), '상담전화', font=f1, fill=(200, 208, 222))
    f2 = F(XB, 50)
    d.text((1023 - tw(d, '010-7936-5223', f2), 1270), '010-7936-5223', font=f2, fill=YEL)
    if by + 200 > 1195:
        raise ValueError('표가 너무 깁니다: ' + out)
    im.save(out, quality=92)
    return out
