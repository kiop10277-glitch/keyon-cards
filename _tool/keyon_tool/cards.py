# KeyOn의 김과장 카드뉴스 그리기 (그램 임시 도구, 2026-12-12)
# 카드 종류: cover / table / point   (1080x1080 JPG)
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

# ---------- 카드 ----------
def cover(c):
    img = background('cover')
    d = ImageDraw.Draw(img)
    badge(img, 70, 80, c['badge'])
    d.text((70 + 44 + F('xb', 32).getlength(c['badge']) + 18, 110), 'KeyOn의 김과장', font=F('b', 30), fill=(225, 233, 255), anchor='lm')
    f1 = fit('title', 150, c['t1'], 940)
    f2 = fit('title', 150, c['t2'], 940)
    title_line(img, (70, 190), c['t1'], f1, 'white')
    title_line(img, (70, 350), c['t2'], f2, 'yellow')
    if c.get('sub'):
        d.text((76, 585), c['sub'], font=fit('b', 42, c['sub'], 900, 30), fill=(255, 255, 255), anchor='lm')
    circle(img, 115, 952, 38, YEL, shadow=False)
    icon(img, 'phone', 115, 952, 40)
    d.text((172, 916), '상담전화', font=F('sb', 24), fill=(235, 240, 255), anchor='lm')
    title_line(img, (170, 925), '1533-8419', F('title', 82), 'yellow')
    return img

def table(c, page, total):
    img = background('inner')
    d = ImageDraw.Draw(img)
    header(img, c.get('badge', '오늘 볼 것'), page, total)
    f = fit('title', 96, max(c['t1'], c['t2'], key=len), 940, 60)
    title_line(img, (70, 128), c['t1'], f, 'white')
    title_line(img, (70, 228), c['t2'], f, 'yellow')
    rows = c['rows']
    x0, x1, xm = 60, 1020, 720
    y0 = 352
    hh = 80
    rh = min(80, int((470) / max(1, len(rows))))
    yb = y0 + hh + rh * len(rows)
    # 전체 틀
    rrect(img, (x0, y0, x1, yb), 22, (255, 255, 255), shadow=True)
    # 머리
    hdr = Image.new('RGB', (x1 - x0, yb - y0), (255, 255, 255))
    hd = ImageDraw.Draw(hdr)
    hd.rectangle((0, 0, xm - x0, hh), fill=(30, 79, 184))
    hd.rectangle((xm - x0, 0, x1 - x0, hh), fill=YEL)
    hd.rectangle((xm - x0, hh, x1 - x0, yb - y0), fill=(255, 246, 214))
    for i in range(1, len(rows)):
        hd.line((0, hh + rh * i, x1 - x0, hh + rh * i), fill=(232, 236, 244), width=2)
    m = Image.new('L', (x1 - x0, yb - y0), 0)
    s = 3
    mm = Image.new('L', ((x1 - x0) * s, (yb - y0) * s), 0)
    ImageDraw.Draw(mm).rounded_rectangle((0, 0, (x1 - x0) * s - 1, (yb - y0) * s - 1), 22 * s, fill=255)
    m = mm.resize((x1 - x0, yb - y0), Image.LANCZOS)
    img.paste(hdr, (x0, y0), m)
    fh = F('title', 36)
    d.text(((x0 + xm) / 2, y0 + hh / 2), c['head'][0], font=fh, fill=(255, 255, 255), anchor='mm')
    d.text(((xm + x1) / 2, y0 + hh / 2), c['head'][1], font=fh, fill=NAVY, anchor='mm')
    for i, (a, b) in enumerate(rows):
        cy = y0 + hh + rh * i + rh / 2
        d.text((x0 + 36, cy), a, font=fit('b', 38, a, xm - x0 - 60, 26), fill=(27, 36, 51), anchor='lm')
        d.text(((xm + x1) / 2, cy), b, font=fit('b', 38, b, x1 - xm - 30, 24), fill=(27, 36, 51), anchor='mm')
    footer(img, c.get('note'))
    return img

def point(c, page, total):
    img = background('inner')
    d = ImageDraw.Draw(img)
    red = c.get('red', False)
    header(img, c['badge'], page, total, red)
    circle(img, 136, 236, 66, RED if red else YEL)
    icon(img, c.get('icon', 'lightbulb'), 136, 236, 64, '#FFFFFF' if red else '#0A1E4A')
    f = fit('title', 112, max(c['t1'], c['t2'], key=len), 940, 64)
    title_line(img, (66, 330), c['t1'], f, 'white')
    title_line(img, (66, 438), c['t2'], f, 'yellow')
    bl = c['bullets']
    n = len(bl)
    bh = 70 + 68 * n
    yb = 970
    rrect(img, (60, yb - bh, 1020, yb), 24, (255, 255, 255), shadow=True)
    fb = F('xb', 44)
    for i, b in enumerate(bl):
        emph = isinstance(b, (list, tuple))
        t = b[1] if emph else b
        cy = yb - bh + 35 + 34 + 68 * i
        col = RED if emph else (255, 196, 30)
        d.ellipse((92, cy - 7, 106, cy + 7), fill=col)
        d.text((124, cy), t, font=fit('xb', 44, t, 860, 28), fill=RED if emph else NAVY, anchor='lm')
    footer(img)
    return img

def render(cards, outdir):
    os.makedirs(outdir, exist_ok=True)
    n = len(cards)
    paths = []
    for i, c in enumerate(cards, 1):
        t = c.get('type', 'point')
        im = cover(c) if t == 'cover' else table(c, i, n) if t == 'table' else point(c, i, n)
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
