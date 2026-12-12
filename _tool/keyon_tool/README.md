# KeyOn 카드뉴스·주간 도우미 도구 (2026-12-12 그램 임시 운영 때 새로 만듦)

- 글: posts/posts_MMDD.py (POSTS 4개: cat·keyword·title·tags·cards·paras, SNS: insta·facebook·threads 3개, from=메타 사진에 쓸 글 번호)
- 만들기: `python3 build.py posts/posts_1214.py` → out/YYYY-MM-DD/ (blog/p1~p4 카드, 01~08 메타 카드, 메타_올릴글.json, 한눈에.jpg) + 점검(글자 수·키워드·스레드 규칙)
- 주간 도우미: `python3 build.py --week 2026-12-14 2026-12-20` → out/week-MMDD-MMDD/index.html
- 올리기: out의 jpg와 week 폴더를 이 저장소 같은 경로에 넣고 push → https://kiop10277-glitch.github.io/keyon-cards/...
- 필요: pip install pillow cairocffi cairosvg fonttools
- 글꼴: Black Han Sans, Pretendard (OFL) / 아이콘: lucide (ISC)
