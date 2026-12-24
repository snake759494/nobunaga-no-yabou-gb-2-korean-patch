T={}
def _s(a,t):
    for i,c in enumerate(t): T[a+i]=c
_s(0x8d,'!?-+ー・。、.()0123456789'); _s(0xa2,'あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほ')
_s(0xc0,'まみむめもやゆよらりるれろわをんがぎぐげござじずぜぞだづでどばびぶべぼぱぷぽゃゅょっセプロドコンピュタゲムボマレベルウェイト▶')
_s(0x63,'ナリオABCDEFGHIJKLMNOPQRSTUVWXYZ'); _s(0x80,'←→%/@'); T[0xff]=' '
def dec(b): return ''.join(T.get(c,'<%02X>'%c) for c in b)
R={v:k for k,v in T.items()}; R['デ']=0x61; R['シ']=0x62
def enc(s): return bytes(R[c] for c in s)
