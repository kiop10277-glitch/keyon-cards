# 글 파일에서 쓰는 짧은 도우미
KAKAO = 'https://pf.kakao.com/_LKMFX/chat'
def C(badge, t1, t2, sub): return dict(type='cover', badge=badge, t1=t1, t2=t2, sub=sub)
def T(t1, t2, head, rows, note=None, badge='오늘 볼 것'): return dict(type='table', badge=badge, t1=t1, t2=t2, head=head, rows=rows, note=note)
def P(badge, icon, t1, t2, *bullets, red=False): return dict(type='point', badge=badge, icon=icon, t1=t1, t2=t2, bullets=list(bullets), red=red)
def K(t1, t2, b1, b2): return dict(type='point', badge='카톡 견적', icon='message-circle', t1=t1, t2=t2, bullets=[b1, b2, 'pf.kakao.com/_LKMFX'])
def R(text): return '!' , text   # 빨간 강조 줄
HI = '안녕하세요, KeyOn의 김과장입니다.'
END = '\n👉 카카오톡 견적: ' + KAKAO
MID = '\n카카오톡 견적: ' + KAKAO
def V(badge, title, left, right): return dict(type='vs', badge=badge, title=title, left=left, right=right)   # left/right = (이름, 설명, True/False, 아래1, 아래2)
