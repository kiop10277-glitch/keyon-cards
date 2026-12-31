# 글 파일에서 쓰는 짧은 도우미
KAKAO = 'https://kion-rent.netlify.app'   # 12/18 대표님: 카톡 빼고 랜딩으로만 (이름은 예전 그대로)
def C(badge, t1, t2, sub): return dict(type='cover', badge=badge, t1=t1, t2=t2, sub=sub)
def T(t1, t2, head, rows, note=None, badge='오늘 볼 것'): return dict(type='table', badge=badge, t1=t1, t2=t2, head=head, rows=rows, note=note)
def P(badge, icon, t1, t2, *bullets, red=False): return dict(type='point', badge=badge, icon=icon, t1=t1, t2=t2, bullets=list(bullets), red=red)
def K(t1, t2, b1, b2): return dict(type='point', badge='1분 견적', icon='message-circle', t1=t1, t2=t2, bullets=[b1, b2, 'kion-rent.netlify.app'])
def R(text): return '!' , text   # 빨간 강조 줄
HI = '안녕하세요, KeyOn의 김과장입니다.'
END = '\n👉 1분 견적 확인: ' + KAKAO
MID = '\n1분 견적 확인: ' + KAKAO
def V(badge, title, left, right): return dict(type='vs', badge=badge, title=title, left=left, right=right)   # left/right = (이름, 설명, True/False, 아래1, 아래2)
# 2026-12-31: 글 1개를 짧게 적는 틀 (문단 8개 = 첫말·답·1~5번·맺음, 카드 8장)
def W(cat, keyword, title, tags, cover, table, intro, answer, pts, close, vs=None):
    cards = [C(*cover), T(table[0], table[1], table[2], table[3], note=table[4])]
    paras = [('', HI + '\n' + intro), ('', '답부터 드리면 ' + answer)]
    for i, (card, head, body) in enumerate(pts):
        red = len(card) > 6
        b1 = ('!', card[4]) if red else card[4]
        cards.append(vs if (vs and i == 0) else P(card[0], card[1], card[2], card[3], b1, card[5], red=red))
        paras.append((f'{i+1}. {head}', body + (MID if i == 0 else '')))
    cards.append(K(*close[0])); paras.append((close[1], close[2] + END))
    return dict(cat=cat, keyword=keyword, title=title, tags=tags, cards=cards, paras=paras)
