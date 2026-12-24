import re
from gbdis import dis
T={}
def key(s): return re.sub(r'\s+',' ',s.strip().lower().replace(', ',','))
for o in range(256):
    if o in(0xcb,0x10): continue
    s,l=dis([o,0x34,0x12],0,0)
    if s.startswith('db'): continue
    s=key(s).replace('$1234','#W').replace('$ff34','#H').replace('$34','#B')
    if s.startswith('jr'): s=re.sub(r'\$[0-9a-f]{4}$','#R',s)
    T.setdefault(s,([o],))
for o in range(256):
    s,l=dis([0xcb,o,0],0,0); T[key(s)]=([0xcb,o],)
def assemble(src,org,sym={}):
    """two passes; returns bytes, labels"""
    L=dict(sym)
    for ps in (0,1):
        out=bytearray()
        for ln in src.replace(';;','\n').split('\n'):
            ln=ln.split(';')[0].strip()
            while True:
                m=re.match(r'^([A-Za-z_]\w*):\s*',ln)
                if not m: break
                L[m[1]]=org+len(out); ln=ln[m.end():]
            if not ln: continue
            if ln.startswith('db '):
                for x in ln[3:].split(','): out.append(eval(x.replace('$','0x'),{},L)&255 if ps else 0)
                continue
            k=key(ln)
            if k in T: out+=bytes(T[k][0]); continue
            ok=False
            # find operand expression
            mn=ln.split(None,1); ops=mn[1] if len(mn)>1 else ''
            parts=[p.strip() for p in ops.split(',')]
            for i,p in enumerate(parts):
                par=p.startswith('(') and p.endswith(')'); e=p[1:-1] if par else p
                for h in '#B','#W','#R','#H':
                    q=list(parts); q[i]=('(%s)'%h if par else h)
                    kk=key(mn[0]+' '+','.join(q))
                    if kk.replace('#b','#B').replace('#w','#W').replace('#r','#R').replace('#h','#H') in T:
                        kk=kk.replace('#b','#B').replace('#w','#W').replace('#r','#R').replace('#h','#H')
                        try: v=eval(e.replace('$','0x'),{'hi':lambda x:x>>8,'lo':lambda x:x&255},L)
                        except NameError:
                            if ps: raise
                            v=org
                        out+=bytes(T[kk][0])
                        if h=='#R':
                            r=v-(org+len(out)+1)
                            if ps: assert -128<=r<=127,(ln,r)
                            out.append(r&255)
                        elif h in('#B','#H'): out.append(v&255)
                        else: out+=bytes([v&255,v>>8&255])
                        ok=True; break
                if ok: break
            assert ok,ln
    return bytes(out),L
if __name__=='__main__':
    b,l=assemble('a: ld a,($DC8B)\n jr nz,a\n ld hl,$C0A0\n ldh a,($FF40)\n and $0F\n call a\n ld (hl),$00\n bit 7,a\n ld ($0000),a\n add a,b\n cp $10',0x4000); print(b.hex(' '))
