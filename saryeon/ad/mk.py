import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/home/claude/keyon-cards/_tool/keyon_tool/fonts/'
W,H=1080,1350
src,out=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)
# darken top for text
ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(560):
    a=int(150*(1-y/560)); d.line([(0,y),(W,y)],fill=(8,20,48,a))
im=Image.alpha_composite(im.convert('RGBA'),ov)
d=ImageDraw.Draw(im)
f1=ImageFont.truetype(FD+'Pretendard-Bold.otf',46)
f2=ImageFont.truetype(FD+'BlackHanSans.ttf',112)
f3=ImageFont.truetype(FD+'Pretendard-Bold.otf',50)
f4=ImageFont.truetype(FD+'Pretendard-Bold.otf',38)
f5=ImageFont.truetype(FD+'Pretendard-ExtraBold.otf',44)
def ct(y,t,f,fill,sw=0,sf=None):
    d.text((W/2,y),t,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=sf)
ct(150,'목돈 없이 시작하는',f1,(235,240,250))
# headline: "보증금 0원" with 0원 in gold
t1a,t1b='보증금 ','0원'
wa=d.textlength(t1a,font=f2); wb=d.textlength(t1b,font=f2); x0=(W-wa-wb)/2
d.text((x0,275),t1a,font=f2,fill=(255,255,255),anchor='lm',stroke_width=3,stroke_fill=(10,20,45))
d.text((x0+wa,275),t1b,font=f2,fill=(236,190,130),anchor='lm',stroke_width=3,stroke_fill=(10,20,45))
ct(395,'장기렌트',f2,(255,255,255),3,(10,20,45))
ct(500,'내 조건으로 되는지 먼저 확인하세요',f3,(240,232,215),2,(10,20,45))
# bottom button bar
bar=Image.new('RGBA',(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bar)
bd.rectangle([0,H-170,W,H],fill=(158,116,82,255))
im=Image.alpha_composite(im,bar); d=ImageDraw.Draw(im)
d.text((70,H-105),'1분 조건 확인  kion-rent.netlify.app',font=f5,fill=(255,255,255),anchor='lm')
d.text((W-70,H-105),'›',font=ImageFont.truetype(FD+'Pretendard-Bold.otf',80),fill=(255,255,255),anchor='rm')
d.text((70,H-42),'심사 결과는 사람마다 달라요 · KeyOn의 김과장',font=ImageFont.truetype(FD+'Pretendard-Bold.otf',28),fill=(250,236,220),anchor='lm')
im.convert('RGB').save(out,quality=93)
