# KeyOn의 김과장 카드뉴스 그리기 (그램 임시 도구, 2026-12-12)
# 카드 종류: cover / table / point / vs   (1080x1080 JPG)
# 2026-12-14 새 모양: 표지=화이트 정보형(A), 표·본문=남색 비교 그림형(C), 아래 띠=현대캐피탈 + 상담 010-7936-5223
# 옛 모양(남색+Black Han Sans)은 cards_v1_20261214.py
import os, io, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cairocffi as cairo
import cairosvg

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'fonts')
ICON_DIR = os.path.join(HERE, 'icons')
W = H = 1080
NAVY = (10, 30, 74)
YEL = (255, 204, 41)
YEL2 = (245, 176, 0)
SUB = (195, 211, 247)
RED = (229, 57, 53)

def F(name, size):
    p = {'title': 'BlackHanSans.ttf', 'b': 'Pretendard-Bold.otf', 'xb': 'Pretendard-ExtraBold.otf',
         'sb': 'Pretendard-SemiBold.otf'}[name]
    return ImageFont.truetype(os.path.join(FD, p), size)

# ---------- 배경 ----------
_BG = {}
def _trails(ctx, strength, seed):
    rnd = random.Random(seed)
    cols = [(1, 1, 1), (1, 0.86, 0.5), (1, 1, 1), (1, 0.6, 0.65), (0.8, 0.88, 1)]
    for i in range(9):
        c = cols[i % len(cols)]
        a = strength * (0.45 + 0.55 * rnd.random())
        off = i * 10 + rnd.uniform(-2, 2)
        ctx.new_path()
        ctx.move_to(440 + off * 1.8, 1100)
        ctx.curve_to(560 + off * 1.3, 830, 560 + off * 0.7, 700, 770 + off * 0.35, 640 - off * 0.12)
        ctx.curve_to(900 + off * 0.2, 600, 1020, 610 + off * 0.2, 1120, 565 + off * 0.15)
        for wdt, alpha in ((10, 0.05), (4.5, 0.16), (1.6, 0.95)):
            ctx.set_source_rgba(c[0], c[1], c[2], a * alpha)
            ctx.set_line_width(wdt)
            ctx.stroke_preserve()
    ctx.new_path()

def background(kind):
    if kind in _BG:
        return _BG[kind].copy()
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    g = cairo.RadialGradient(620, 360, 40, 540, 540, 900)
    g.add_color_stop_rgb(0, 0.10, 0.25, 0.62)
    g.add_color_stop_rgb(0.55, 0.05, 0.14, 0.42)
    g.add_color_stop_rgb(1, 0.02, 0.06, 0.22)
    ctx.set_source(g); ctx.paint()
    if kind == 'cover':
        # 도로 곡선 (어두운 면)
        ctx.new_path()
        ctx.move_to(380, 1080); ctx.curve_to(520, 820, 520, 700, 760, 620)
        ctx.curve_to(920, 570, 1040, 600, 1080, 560); ctx.line_to(1080, 1080); ctx.close_path()
        ctx.set_source_rgba(0.02, 0.05, 0.16, 0.55); ctx.fill()
        _trails(ctx, 1.0, 7)
    else:
        ctx.save(); ctx.translate(140, 330); _trails(ctx, 0.45, 11); ctx.restore()
    buf = io.BytesIO(); surf.write_to_png(buf)
    im = Image.open(io.BytesIO(buf.getvalue())).convert('RGB')
    _BG[kind] = im
    return im.copy()

# ---------- 도형 ----------
def rrect(img, box, r, fill, shadow=False):
    x0, y0, x1, y1 = [int(v) for v in box]
    s = 3
    w, h = x1 - x0, y1 - y0
    m = Image.new('L', (w * s, h * s), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * s - 1, h * s - 1), r * s, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    if shadow:
        sh = Image.new('L', (w + 60, h + 60), 0)
        sh.paste(m, (30, 38))
        sh = sh.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.45))
        img.paste((0, 0, 0), (x0 - 30, y0 - 30), sh)
    if isinstance(fill, Image.Image):
        img.paste(fill.resize((w, h)), (x0, y0), m)
    else:
        img.paste(fill, (x0, y0), m)

def circle(img, cx, cy, r, fill, shadow=True):
    rrect(img, (cx - r, cy - r, cx + r, cy + r), r, fill, shadow)

def vgrad(w, h, c0, c1):
    g = Image.new('RGB', (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)))
    return g.resize((w, h))

def icon(img, name, cx, cy, size, color='#0A1E4A'):
    p = os.path.join(ICON_DIR, name + '.svg')
    if not os.path.exists(p):
        p = os.path.join(ICON_DIR, 'lightbulb.svg')
    svg = open(p, encoding='utf-8').read().replace('currentColor', color).replace('stroke-width="2"', 'stroke-width="2.2"')
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    ic = Image.open(io.BytesIO(png)).convert('RGBA')
    img.paste(ic, (int(cx - size / 2), int(cy - size / 2)), ic)

def text_w(font, t):
    return font.getlength(t)

from fontTools.ttLib import TTFont
_CMAP = set(TTFont(os.path.join(FD, 'BlackHanSans.ttf')).getBestCmap().keys())

def _draw_mixed(draw, xy, text, font, fill):
    x, y = xy
    base = y + font.getmetrics()[0]
    fb = None
    for ch in text:
        f = font
        if ord(ch) not in _CMAP and ch != ' ':
            fb = fb or ImageFont.truetype(os.path.join(FD, 'Pretendard-ExtraBold.otf'), int(font.size * 0.95))
            f = fb
        draw.text((x, base), ch, font=f, fill=fill, anchor='ls')
        x += f.getlength(ch)
    return x

def mixed_len(font, text):
    fb = ImageFont.truetype(os.path.join(FD, 'Pretendard-ExtraBold.otf'), int(font.size * 0.95))
    return sum((font if (ord(ch) in _CMAP or ch == ' ') else fb).getlength(ch) for ch in text)

def title_line(img, xy, text, font, kind):
    # kind: 'white' or 'yellow' — 그림자 + 채우기
    x, y = xy
    bb = font.getbbox(text)
    w, h = int(bb[2]) + 20, int(bb[3]) + 30
    mask = Image.new('L', (w, h), 0)
    w = int(mixed_len(font, text)) + 20
    mask = Image.new('L', (w, h), 0)
    _draw_mixed(ImageDraw.Draw(mask), (0, 0), text, font, 255)
    sh = mask.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.7))
    img.paste((3, 10, 35), (x + 2, y + 9), sh)
    if kind == 'yellow':
        fill = vgrad(w, h, (255, 226, 92), (246, 172, 0))
    else:
        fill = vgrad(w, h, (255, 255, 255), (214, 224, 255))
    img.paste(fill, (x, y), mask)
    return x + mixed_len(font, text)

def badge(img, x, y, text, red=False):
    f = F('xb', 32)
    tw = f.getlength(text)
    bw = int(tw + 44)
    rrect(img, (x, y, x + bw, y + 60), 30, RED if red else YEL)
    ImageDraw.Draw(img).text((x + 22, y + 30), text, font=f, fill=(255, 255, 255) if red else NAVY, anchor='lm')
    return x + bw

def header(img, b, page, total, red=False):
    d = ImageDraw.Draw(img)
    x = badge(img, 70, 62, b, red)
    d.text((x + 18, 92), 'KeyOn의 김과장', font=F('b', 28), fill=(225, 233, 255), anchor='lm')
    if page:
        d.text((1010, 92), f'{page} / {total}', font=F('b', 28), fill=SUB, anchor='rm')

def footer(img, note=None):
    d = ImageDraw.Draw(img)
    if note:
        d.text((70, 968), note, font=F('sb', 26), fill=(235, 240, 255), anchor='lm')
    d.text((70, 1022), '현대캐피탈 차량 리스렌트 전담법인 KeyOn', font=F('sb', 26), fill=SUB, anchor='lm')
    f = F('xb', 28)
    num = '1533-8419'
    d.text((1010, 1022), num, font=f, fill=YEL, anchor='rm')
    d.text((1010 - f.getlength(num) - 8, 1022), '상담전화', font=F('sb', 26), fill=SUB, anchor='rm')

def fit(font_name, size, text, maxw, minsize=60):
    L = (lambda f: mixed_len(f, text)) if font_name == 'title' else (lambda f: f.getlength(text))
    while size > minsize and L(F(font_name, size)) > maxw:
        size -= 4
    return F(font_name, size)

# ---------- 새 모양 (2026-12-14 대표님 선택) ----------
PHONE = '010-7936-5223'
INK = (30, 36, 48)
GRAY = (98, 108, 126)
BLUE = (37, 99, 235)
GREEN = (22, 150, 90)
YLT = (255, 232, 140)
BG_A = (247, 248, 251)
NAVY2 = (14, 34, 82)
WHITE = (255, 255, 255)


def fitw(name, size, text, maxw, minsize=24):
    while size > minsize and F(name, size).getlength(text) > maxw:
        size -= 2
    return F(name, size)


def top2(img, tag, page=None, total=None, dark=False, red=False):
    d = ImageDraw.Draw(img)
    f = F('xb', 30)
    tw = f.getlength(tag)
    fill = RED if red else (YEL if dark else NAVY2)
    rrect(img, (70, 64, 70 + tw + 44, 118), 27, fill)
    d.text((92, 91), tag, font=f, fill=WHITE if (red or not dark) else NAVY2, anchor='lm')
    sub = (220, 228, 245) if dark else GRAY
    d.text((70 + tw + 62, 91), '현대캐피탈 전담법인 KeyOn', font=F('b', 30), fill=sub, anchor='lm')
    if page:
        d.text((1010, 91), f'{page}/{total}', font=F('b', 30), fill=sub, anchor='rm')


def band(img, dark=False):
    # 모든 카드 아래 현대캐피탈 띠 (밝은 카드=남색 띠, 남색 카드=흰 띠)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 958, W, H), fill=WHITE if dark else NAVY2)
    d.rectangle((0, 958, W, 966), fill=YEL)
    rrect(img, (62, 984, 140, 1062), 39, YEL)
    icon(img, 'shield-check', 101, 1023, 46, '#0E2252')
    d.text((162, 1004), '현대캐피탈', font=F('xb', 48), fill=BLUE if dark else YEL, anchor='lm')
    d.text((162, 1048), '차량 리스렌트 전담법인 · KeyOn의 김과장', font=F('sb', 27),
           fill=(60, 70, 95) if dark else (215, 225, 245), anchor='lm')
    d.text((1012, 994), '상담전화', font=F('sb', 26), fill=(90, 100, 120) if dark else (190, 204, 236), anchor='rm')
    d.text((1012, 1040), PHONE, font=F('xb', 48), fill=NAVY2 if dark else YEL, anchor='rm')


def hl(d, x, y, text, font, fill, mark=YLT):
    w = font.getlength(text)
    a, desc = font.getmetrics()
    d.rectangle((x - 6, y + a * 0.55, x + w + 6, y + a + desc * 0.2), fill=mark)
    d.text((x, y), text, font=font, fill=fill)


def _same_fit(name, size, texts, maxw, minsize=56):
    while size > minsize and max(F(name, size).getlength(t) for t in texts) > maxw:
        size -= 2
    return F(name, size)


def cover(c):
    img = Image.new('RGB', (W, H), BG_A)
    d = ImageDraw.Draw(img)
    top2(img, c['badge'])
    sub = c.get('sub') or ''
    parts = [p.strip() for p in sub.split('·')] if '·' in sub else []
    chips = 2 <= len(parts) <= 6 and all(len(p) <= 6 for p in parts) and ',' not in sub
    f = _same_fit('xb', 124, [c['t1'], c['t2']], 940, 72)
    lh = int(f.size * 1.25)
    y = 230
    d.text((70, y), c['t1'], font=f, fill=NAVY2)
    hl(d, 70, y + lh, c['t2'], f, NAVY2)
    if chips:
        x, y = 70, 700
        for p in parts:
            fc = F('b', 40)
            tw = fc.getlength(p)
            if x + tw + 56 > 1010:
                x, y = 70, y + 90
            rrect(img, (x, y, x + tw + 56, y + 72), 36, WHITE, shadow=True)
            d.text((x + 28, y + 36), p, font=fc, fill=INK, anchor='lm')
            x += tw + 70
    elif sub:
        rrect(img, (70, 770, 1010, 900), 24, NAVY2)
        d.text((110, 835), '한 줄 요약', font=F('xb', 34), fill=YEL, anchor='lm')
        d.text((330, 835), sub, font=fitw('xb', 42, sub, 650), fill=WHITE, anchor='lm')
    band(img)
    return img


def _title_dark(img, t1, t2, y=160, size=88):
    # 남색 카드 제목: t1 흰색 + t2 노랑, 한 줄에 안 들어가면 두 줄
    d = ImageDraw.Draw(img)
    one = t1 + ' ' + t2
    f = fitw('xb', size, one, 940, 70)
    if f.getlength(one) <= 940:
        d.text((70, y), t1, font=f, fill=WHITE)
        d.text((70 + f.getlength(t1 + ' '), y), t2, font=f, fill=YEL)
        return y + int(f.size * 1.35)
    f = _same_fit('xb', size, [t1, t2], 940, 56)
    d.text((70, y), t1, font=f, fill=WHITE)
    d.text((70, y + int(f.size * 1.2)), t2, font=f, fill=YEL)
    return y + int(f.size * 2.5)


def table(c, page, total):
    img = Image.new('RGB', (W, H), NAVY2)
    d = ImageDraw.Draw(img)
    top2(img, c.get('badge', '한눈에'), page, total, dark=True)
    y0 = max(_title_dark(img, c['t1'], c['t2'], 160, 86), 290)
    rows = c['rows']
    ybot = 905 if c.get('note') else 935
    grid = max(len(b) for a, b in rows) <= 9 and max(len(a) for a, b in rows) <= 7
    if grid:
        cells = [(a, b, False) for a, b in rows]
        if len(cells) % 2:
            cells.append(('궁금하면', '1분 견적 확인', True))
        r = (len(cells) + 1) // 2
        gap = 16
        ch = min(196, (ybot - y0 - gap * (r - 1)) / r)
        for k, (a, b, cta) in enumerate(cells):
            x = 70 + (k % 2) * 480
            y = y0 + (k // 2) * (ch + gap)
            rrect(img, (x, y, x + 460, y + ch), 26, YEL if cta else WHITE)
            cy = y + ch / 2
            rrect(img, (x + 28, cy - 46, x + 120, cy + 46), 46, NAVY2 if cta else (232, 238, 252))
            if cta:
                paste_emoji(img, 'message-circle', x + 74, cy, 54)
            else:
                d.text((x + 74, cy), str(k + 1), font=F('xb', 44), fill=NAVY2, anchor='mm')
            d.text((x + 145, cy - 28), a, font=fitw('xb', 46, a, 290), fill=NAVY2, anchor='lm')
            d.text((x + 145, cy + 32), b, font=fitw('sb', 34, b, 290), fill=INK if cta else GRAY, anchor='lm')
    else:
        n = len(rows)
        gap = 14
        rh = min(124, (ybot - y0 - gap * (n - 1)) / n)
        for k, (a, b) in enumerate(rows):
            y = y0 + k * (rh + gap)
            cy = y + rh / 2
            rrect(img, (70, y, 1010, y + rh), 24, WHITE)
            rrect(img, (96, cy - 32, 160, cy + 32), 32, (232, 238, 252))
            d.text((128, cy), str(k + 1), font=F('xb', 36), fill=NAVY2, anchor='mm')
            fa = fitw('xb', 44, a, 300)
            d.text((186, cy), a, font=fa, fill=NAVY2, anchor='lm')
            xb = max(186 + fa.getlength(a) + 36, 470)
            d.text((xb, cy), b, font=fitw('sb', 40, b, 985 - xb), fill=INK, anchor='lm')
    if c.get('note'):
        d.text((70, 933), c['note'], font=fitw('sb', 26, c['note'], 940, 20), fill=(185, 200, 235), anchor='lm')
    band(img, dark=True)
    return img


def point(c, page, total):
    img = Image.new('RGB', (W, H), NAVY2)
    d = ImageDraw.Draw(img)
    red = c.get('red', False)
    kakao = c.get('badge') in ('카톡 견적', '1분 견적')
    top2(img, c['badge'], page, total, dark=True, red=red)
    f = _same_fit('xb', 96, [c['t1'], c['t2']], 940, 60)
    d.text((70, 150), c['t1'], font=f, fill=WHITE)
    d.text((70, 150 + int(f.size * 1.18)), c['t2'], font=f, fill=YEL)
    ytop = 150 + int(f.size * 2.45)
    rrect(img, (70, ytop, 1010, 925), 30, YEL if kakao else WHITE)
    cy = ytop + 118
    soft = (255, 241, 196) if kakao else ((253, 228, 228) if red else (236, 241, 252))
    if kakao:
        soft = (255, 255, 255)
    rrect(img, (540 - 92, cy - 92, 540 + 92, cy + 92), 92, soft)
    paste_emoji(img, 'message-circle' if kakao else c.get('icon', 'lightbulb'), 540, cy, 118)
    bl = c['bullets']
    n = len(bl)
    area0, area1 = cy + 108, 912
    step = (area1 - area0) / n
    for i, b in enumerate(bl):
        emph = isinstance(b, (list, tuple))
        t = b[1] if emph else b
        yy = area0 + step * (i + 0.5)
        if kakao and ('pf.kakao' in t or 'kion-rent' in t):
            t = '1분 견적 ' + t
            d.text((540, yy), t, font=fitw('b', 44, t, 880), fill=BLUE, anchor='mm')
            continue
        size = 74 if n <= 2 else 62
        d.text((540, yy), t, font=fitw('xb', size, t, 880), fill=RED if emph else NAVY2, anchor='mm')
    band(img, dark=True)
    return img


def vs(c, page, total):
    # 비교 카드: c['title'], c['left'] / c['right'] = (이름, 설명, ok(True/False), 아래1, 아래2)
    img = Image.new('RGB', (W, H), NAVY2)
    d = ImageDraw.Draw(img)
    top2(img, c.get('badge', '비교'), page, total, dark=True)
    d.text((70, 170), c['title'], font=fitw('xb', 96, c['title'], 940, 60), fill=WHITE)
    for i, (name, sub, ok, l1, l2) in enumerate([c['left'], c['right']]):
        x0 = 70 + i * 480
        rrect(img, (x0, 330, x0 + 460, 915), 30, WHITE)
        d.text((x0 + 230, 410), name, font=fitw('xb', 70, name, 400), fill=NAVY2, anchor='mm')
        d.text((x0 + 230, 480), sub, font=fitw('sb', 36, sub, 400), fill=GRAY, anchor='mm')
        col = GREEN if ok else RED
        rrect(img, (x0 + 150, 535, x0 + 310, 695), 80, col)
        icon(img, 'check' if ok else 'x', x0 + 230, 615, 100, '#FFFFFF')
        d.text((x0 + 230, 775), l1, font=fitw('b', 42, l1, 400), fill=INK, anchor='mm')
        d.text((x0 + 230, 843), l2, font=fitw('xb', 48, l2, 410), fill=col, anchor='mm')
    band(img, dark=True)
    return img


# ---------- 컬러 그림(이모지) 아이콘 (12/14 대표님: 더 직관적인 것으로) ----------
# 글 파일의 icon 이름(lucide)을 이모지로 바꿔 그린다. 글 파일에 이모지를 바로 적어도 된다(예: P('1번', '🏦', ...)).
EMOJI = {
    'piggy-bank': '🏦', 'hand-coins': '💸', 'wallet': '💰', 'receipt': '🧾', 'calculator': '🧮', 'landmark': '🏛',
    'gauge': '📉', 'route': '🛣', 'car': '🚗', 'car-front': '🚘', 'truck': '🚚', 'fuel': '⛽', 'battery': '🔋', 'zap': '⚡',
    'shield': '🛡', 'shield-check': '🛡', 'circle-alert': '⚠', 'triangle-alert': '⚠', 'file-warning': '⚠',
    'phone': '📞', 'bell': '🔔', 'message-circle': '💬', 'calendar': '🗓', 'calendar-clock': '🗓', 'clock': '⏰',
    'file-check': '📋', 'clipboard-list': '📋', 'file-text': '📄', 'users': '🧑‍🤝‍🧑', 'user-check': '🙋',
    'sparkles': '✨', 'snowflake': '❄', 'sun': '☀', 'thermometer': '🌡', 'droplet': '💧', 'search': '🔍',
    'refresh-cw': '🔄', 'eye': '👀', 'wrench': '🔧', 'settings': '⚙', 'scale': '⚖', 'navigation': '🧭', 'map': '🗺',
    'key': '🔑', 'monitor': '🖥', 'lightbulb': '💡',
}
_EF = None
_ECMAP = None


def emoji_img(name, size):
    global _EF, _ECMAP
    ch = EMOJI.get(name, name if name and not name.isascii() else '💡')
    if _EF is None:
        _EF = ImageFont.truetype(os.path.join(FD, 'NotoColorEmoji.ttf'), 109)
        _ECMAP = set(TTFont(os.path.join(FD, 'NotoColorEmoji.ttf')).getBestCmap().keys())
    if not all(ord(c) in _ECMAP for c in ch.replace('\ufe0f', '')):
        ch = '💡'
    t = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((80, 80), ch.replace('\ufe0f', ''), font=_EF, embedded_color=True, anchor='mm')
    bb = t.getbbox() or (0, 0, 160, 160)
    t = t.crop(bb)
    k = size / max(t.size)
    return t.resize((max(1, int(t.size[0] * k)), max(1, int(t.size[1] * k))), Image.LANCZOS)


def paste_emoji(img, name, cx, cy, size):
    e = emoji_img(name, size)
    img.paste(e, (int(cx - e.size[0] / 2), int(cy - e.size[1] / 2)), e)


def render(cards, outdir):
    os.makedirs(outdir, exist_ok=True)
    n = len(cards)
    paths = []
    for i, c in enumerate(cards, 1):
        t = c.get('type', 'point')
        im = (cover(c) if t == 'cover' else table(c, i, n) if t == 'table'
              else vs(c, i, n) if t == 'vs' else point(c, i, n))
        p = os.path.join(outdir, f'{i:02d}.jpg')
        im.save(p, quality=90)
        paths.append(p)
    return paths


def sheet(paths, out, cols=4, s=360):
    ims = [Image.open(p).resize((s, s)) for p in paths]
    rows = math.ceil(len(ims) / cols)
    S = Image.new('RGB', (s * cols, s * rows), 'white')
    for k, im in enumerate(ims):
        S.paste(im, ((k % cols) * s, (k // cols) * s))
    S.save(out, quality=82)
