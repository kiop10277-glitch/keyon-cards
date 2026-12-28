import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; FPS=30; PY=285
FD='/home/claude/keyon-cards/_tool/keyon_tool/fonts/'
import os
src=os.environ['SRC']; TITLE=os.environ['TITLE']; MUS=os.environ.get('MUS','music.wav'); OUT=os.environ['OUT']
dur=[2.6]+[2.7]*8+[3.6]
imgs=[cv2.imread(f'{src}{i:02d}.jpg') for i in range(1,11)]
AD=os.environ.get('AD')  # 12/28: 맨 끝 광고 장면(1080x1350) 3초
if AD:
    dur=dur+[3.0]; imgs.append(cv2.resize(cv2.imread(AD),(1080,1350)))
def bg(im):
    s=cv2.resize(im,(270,338)); s=cv2.GaussianBlur(s,(0,0),12)
    s=cv2.resize(s,(1080,1350)); 
    s=cv2.resize(s[:,:],(int(1080*1920/1350),1920))[:, :]
    x=(s.shape[1]-W)//2; s=s[:,x:x+W]
    return (s*0.45).astype(np.uint8)
bgs=[bg(i) for i in imgs]
# overlay: top title + bottom brand
ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
f1=ImageFont.truetype(FD+'Pretendard-ExtraBold.otf',30); f2=ImageFont.truetype(FD+'BlackHanSans.ttf',58); f3=ImageFont.truetype(FD+'Pretendard-Bold.otf',30)
d.text((W/2,150),TITLE,font=f2,fill=(255,255,255),anchor='mm',stroke_width=4,stroke_fill=(10,10,20))
ova=np.array(ov); oa=ova[:,:,3:4].astype(np.float32)/255; orgb=ova[:,:,:3][:,:,::-1].astype(np.float32)
oa0=oa.copy(); oa0[:PY]=0
def frame(k,t):
    im=imgs[k]; z=1.0+0.05*t/dur[k]
    cw,ch=int(1080/z),int(1350/z); x=(1080-cw)//2; y=int((1350-ch)*0.4)
    p=cv2.resize(im[y:y+ch,x:x+cw],(1080,1350),interpolation=cv2.INTER_LINEAR)
    f=bgs[k].copy(); f[PY:PY+1350]=p
    return f
def comp(f,prog,cover=False):
    A=oa0 if cover else oa
    out=f.astype(np.float32)*(1-A)+orgb*A
    out=out.astype(np.uint8)
    # progress bar
    cv2.rectangle(out,(60,1770),(1020,1778),(80,80,90),-1)
    cv2.rectangle(out,(60,1770),(60+int(960*prog),1778),(41,204,255),-1)
    return out
total=sum(dur); N=int(total*FPS); XF=0.25
starts=np.cumsum([0]+dur[:-1])
if AD:
    aud=['-stream_loop','-1','-i',MUS]; af=['-af',f'afade=t=out:st={total-1.8:.2f}:d=1.8','-t',f'{total:.2f}']
else:
    aud=['-i',MUS]; af=['-shortest']
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+aud+
 ['-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k']+af+['-movflags','+faststart',OUT+'.tmp.mp4'],stdin=subprocess.PIPE)
for n in range(N):
    t=n/FPS; k=int(np.searchsorted(starts,t,side='right')-1); lt=t-starts[k]
    f=frame(k,lt)
    if k+1<len(dur) and lt>dur[k]-XF:
        a=(lt-(dur[k]-XF))/XF; g=frame(k+1,0)
        f=cv2.addWeighted(f,1-a,g,a,0)
    p.stdin.write(comp(f,t/total,cover=(k==0 and lt<dur[0]-XF) or (AD and k==len(dur)-1)).tobytes())
p.stdin.close(); p.wait(); print('rc',p.returncode,total)
if p.returncode==0: os.replace(OUT+'.tmp.mp4',OUT)
