def apply(POSTS, ADD):
    for i, add in ADD.items():
        for j, s in add.items():
            h, b = POSTS[i]['paras'][j]
            if 'http' in b:
                k = b.rfind('\n'); b = b[:k] + '\n' + s + b[k:]
            else:
                b = b + '\n' + s
            POSTS[i]['paras'][j] = (h, b)
