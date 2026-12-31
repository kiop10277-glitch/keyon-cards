from pk import *
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _reuse import take
DATE = '2027-01-05'
POSTS = take('1230', [
 (4, "올해는 하이브리드 개별소비세 감면이 12월 31일 출고분까지라서, 1월 이후 출고되는 하이브리드는", "하이브리드 개별소비세 감면이 지난해 12월 31일 출고분으로 끝나서, 올해 출고되는 하이브리드는"),
 (4, "전기차 세제 혜택도 줄어든다는 보도가 있어요.", "전기차 개별소비세 감면 한도도 올해부터 줄었어요."),
])
