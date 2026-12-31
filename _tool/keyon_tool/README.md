# KeyOn 카드뉴스·주간 도우미 도구 (2026-12-12 그램 임시 운영 때 새로 만듦)

- 글: posts/posts_MMDD.py (POSTS 4개: cat·keyword·title·tags·cards·paras, SNS: insta·facebook·threads 3개, from=메타 사진에 쓸 글 번호)
- 만들기: `python3 build.py posts/posts_1214.py` → out/YYYY-MM-DD/ (blog/p1~p4 카드, 01~08 메타 카드, 메타_올릴글.json, 한눈에.jpg) + 점검(글자 수·키워드·스레드 규칙)
- 주간 도우미: `python3 build.py --week 2026-12-14 2026-12-20` → out/week-MMDD-MMDD/index.html
- 올리기: out의 jpg와 week 폴더를 이 저장소 같은 경로에 넣고 push → https://kiop10277-glitch.github.io/keyon-cards/...
- 필요: pip install pillow cairocffi cairosvg fonttools
- 글꼴: Black Han Sans, Pretendard (OFL) / 아이콘: lucide (ISC)

## 카드 모양 (2026-12-14 대표님 선택)
- 표지(cover) = 화이트 정보형: 밝은 바탕, 남색 큰 제목 + 둘째 줄 형광펜, sub에 '·'로 나눈 짧은 단어면 동그란 칩, 아니면 남색 '한 줄 요약' 상자
- 표(table) = 남색 바탕 비교 그림형: 짧은 줄이면 2칸 격자(번호 동그라미, 홀수면 노란 '궁금하면 카톡으로 질문' 칸), 긴 줄이면 흰 줄 목록
- 본문(point) = 남색 바탕 + 흰 큰 카드(가운데 큰 동그라미 아이콘, 가운데 큰 글씨 2줄), 카톡 견적 카드는 노란 카드
- 새 종류 vs: V('뱃지', '보증금 vs 선납금', ('보증금','맡겨 두는 돈',True,'끝나면','돌려받아요'), ('선납금','미리 낸 월 금액',False,'끝나도','못 돌려받아요')) — 두 가지를 O·X로 비교할 때
- 모든 카드 아래 띠: 현대캐피탈(크게) · 차량 리스렌트 전담법인 · KeyOn의 김과장 · 상담전화 010-7936-5223 (cards.PHONE)
- 현대캐피탈 공식 로고 파일을 받으면 띠의 방패 아이콘 자리에 넣는다(로고를 흉내 내 그리지 않음)
- 옛 모양: cards_v1_20261214.py
- (12/14 추가) 본문 카드 아이콘은 컬러 그림(Noto Color Emoji, fonts/NotoColorEmoji.ttf)으로 그린다. 글 파일의 icon 이름은 cards.EMOJI 표로 바뀌고, 이모지를 바로 적어도 된다(예: '🛞'). 글 내용에 딱 맞는 그림을 고른다(예: 잔존가치 📉, 약정거리 🛣, 보증금 🏦, 선납금 💸, 카톡 💬). 본문 카드 아래 글씨 74(3줄이면 62).

## 10일치 만들기 (2026-12-31 대표님 "10일씩 올리는걸로")
- 묶음은 1/1부터 10일씩 고정: 0101-0110 → 0111-0120 → 0121-0130 … build10.py가 겹치는 주(월~일) 주소에도 같은 페이지를 넣어서, 그램 예약 프로그램은 그대로 2번만 누르면 된다. 앞 묶음 예약이 다 끝난 뒤(묶음 시작 하루 전)에 다음 묶음을 push한다. `build.py --week`는 이 주소를 덮어쓰므로 쓰지 않는다.
- 글: `posts10/dMMDD.py` (하루 6개, POSTS 번호 1=08:00 5=10:30 2=12:00 6=14:00 3=16:00 4=20:00, `pk.W`로 짧게) → `python3 build10.py 2027-01-11` → push.
- 블로그만 만든다. 메타(스레드·페북) JSON은 build.py 방식 그대로 따로.
