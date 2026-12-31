# 12/28~12/31에 예약 못 한 글을 1/4~1/7로 옮기면서 날짜가 지난 말만 고친다
import os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H)
from build_biz import load
def sub(o, a, b, hit):
    if isinstance(o, str):
        if a in o: hit.append(1)
        return o.replace(a, b)
    if isinstance(o, (list, tuple)): return type(o)(sub(x, a, b, hit) for x in o)
    if isinstance(o, dict): return {k: sub(v, a, b, hit) for k, v in o.items()}
    return o
def take(md, fixes):
    a = load(f'{H}/posts/posts_{md}.py').POSTS; b = load(f'{H}/posts_biz/biz_{md}.py').POSTS
    P = {1: a[0], 2: a[1], 3: a[2], 4: a[3], 5: b[0], 6: b[1]}
    for n, x, y in fixes:
        hit = []; P[n] = sub(P[n], x, y, hit); assert hit, (md, n, x)
    return P
