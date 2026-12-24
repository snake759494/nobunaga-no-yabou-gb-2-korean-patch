import re,struct,sys,os,hashlib
from eng import bank0,engine,S
from tbl import R
import ui
D=bytearray(open('../Nobunaga no Yabou - Game Boy Ban 2 (Japan) (SGB Enhanced) (GB Compatible).gbc','rb').read()); SRC=bytes(D)
OUT='../Nobunaga no Yabou - Game Boy Ban 2 (Korean).gbc'
def bdf(fn):
    g={};c=None
    for l in open(fn,encoding='utf8'):
        w=l.split()
        if not w: continue
        if w[0]=='ENCODING': c=int(w[1])
        elif w[0]=='BBX': bb=list(map(int,w[1:]))
        elif w[0]=='BITMAP': rows=[]; on=True; g[c]=(bb,rows)
        elif w[0] in('ENDCHAR','STARTCHAR'): on=False
        elif c is not None and len(w)==1 and re.fullmatch('[0-9A-F]+',w[0]) and on: rows.append((int(w[0],16),len(w[0])*4))
    return g
G7=bdf('font/Galmuri7.bdf'); G11=bdf('font/Galmuri11-Condensed.bdf'); G16=bdf('font/Galmuri11.bdf')
def put(g,ch,W,H,base):
    (w,h,x,y),rows=g[ord(ch)]; o=[0]*H
    for i,(v,n) in enumerate(rows):
        r=base-y-h+i
        b=v>>(n-w)
        b=(b<<(W-w-x)) if W-w-x>=0 else b>>(w+x-W)
        assert 0<=r<H and b<1<<W,(ch,r,w,h,x,y); o[r]=b
    return o
# ---------- 작은 글자
SM=['\0']; SI={}
def sm(ch):
    if ch not in SI: SI[ch]=len(SM); SM.append(ch)
    return SI[ch]
def smglyph(ch):
    if ch=='\0': return [0]*8
    if 'A'<=ch<='Z':
        o=0x20*0x4000+(ord(ch)-65)*16; return [SRC[o+i*2]|SRC[o+i*2+1] for i in range(8)]
    return put(G7,ch,8,8,7)
NM=['\0']; NI={}
def nm(ch):
    if ch not in NI: NI[ch]=len(NM); NM.append(ch)
    return NI[ch]
def fin(ch):
    if '가'<=ch<='힣':
        j=(ord(ch)-0xac00)%28; return 0 if j==0 else 2 if j==8 else 1
    return 0
RAW={c:R[c] for c in '0123456789.!?()%→←@'}; RAW[' ']=0xff; RAW['_']=0xff; RAW['·']=R['・']; RAW['-']=R['-']
def tok(s):
    o=bytearray()
    for c in s:
        if c in RAW: o.append(RAW[c])
        else: i=sm(c); o+=bytes([0x10|i>>8,i&255])
    return bytes(o)
def ntok(s):
    o=bytearray()
    for c in s: i=nm(c); o+=bytes([0x40|i>>8,i&255])
    return bytes(o)
PN={'이':('가','이'),'은':('는','은'),'을':('를','을'),'과':('와','과'),'으':('','으'),'라':('','이')}; PK=list(PN)
def msg(s):
    o=bytearray(); i=0
    for m in re.finditer(r'\[인(\d)\]|\[([국성명수])(\d)\]|\[(2[0-9A-F])(\d)\]|\{(.)\}|(/)|([^\[\]{}])',s):
        assert m.start()==i,s; i=m.end()
        if m[1]: n=int(m[1]); o+=bytes([0x22,n,9,0x23,n])
        elif m[2]: o+=bytes([{'국':0x25,'성':0x22,'명':0x23,'수':0x21}[m[2]],int(m[3])])
        elif m[4]: o+=bytes([int(m[4],16),int(m[5])])
        elif m[6]: o.append(PK.index(m[6])+1)
        elif m[7]: o.append(0x0c)
        else: o+=tok(m[8])
    assert i==len(s),s
    return bytes(o)+b'\0'
M={}
for f in('msg0','msg1','fill'):
    for l in open('ko/%s.txt'%f,encoding='utf8'):
        a,b=l.rstrip('\n').split('|',1); M[int(a)]=b
for i in(186,483): M[i]=''
assert sorted(M)==list(range(484))
def pack(items,org,ptr):  # 공유 문자열 풀
    pool={};out=bytearray();p=[]
    for b in items:
        if b not in pool: pool[b]=org+len(out); out+=b
        p.append(pool[b])
    return p,out
ms=[msg(M[i]) for i in range(484)]+[bytes([0x22,1])+ntok('군')+b'\0']
p,o=pack(ms,0x4000+970,0); B36=b''.join(struct.pack('<H',x) for x in p)+o
print('메시지 뱅크',len(B36)); assert len(B36)<=0x4000
# ---------- 뱅크 37: 표, 이름
tabs={}
for l in open('ko/tab.txt',encoding='utf8'):
    w=l.rstrip('\n').split('|'); tabs[int(w[0],16)]=[tok(x)+b'\0' for x in w[1:]]
nam={}
for l in open('ko/names.txt',encoding='utf8'):
    a,b,c=l.rstrip('\n').split('|'); nam[int(a)]=(b,c)
tabs[0x22]=[ntok(nam.get(i,('',''))[0])+b'\0' for i in range(440)]
tabs[0x23]=[ntok(nam.get(i,('',''))[1])+b'\0' for i in range(440)]
tabs[0x25]=[ntok(x.strip())+b'\0' for x in open('ko/kuni.txt',encoding='utf8')]
tabs[0x2c]=[ntok(x)+b'\0' for x in '령금상씨']
B37=bytearray(28); 
for t in sorted(tabs):
    p,o=pack(tabs[t],0x4000+len(B37)+2*len(tabs[t]),0)
    struct.pack_into('<H',B37,(t-0x20)*2,0x4000+len(B37)); B37+=b''.join(struct.pack('<H',x) for x in p)+o
NFIN=0x4000+len(B37); B37+=bytes(fin(c) for c in NM)
NFONT=0x4000+len(B37)
for c in NM: B37+=bytes([0]*16 if c=='\0' else put(G11,c,8,16,14))
print('이름 글리프',len(NM),'뱅크37',len(B37)); assert len(B37)<=0x4000
# ---------- UI
U=ui.load(SRC); pages=[0xff]*19; region={3:0x7c,10:0x6a,11:0x7a,13:0x5c,6:0x7c}
L={}
CAP='노부나가의 야망 게임보이판 2'; CAPA=0x7bb0; U=list(U)+[(1,CAPA,len(CAP),CAP)]
for b,a,n,k in U: L.setdefault(b,[]).append((a,n,k)); pages[b]=min(pages[b],a>>8)
for b,v in region.items(): pages[b]=min(pages[b],v)
kd=[(b,a,n,tok(k),len(k)) for b in sorted(L) for a,n,k in L[b]]
print('작은 글리프',len(SM))
# ---------- 엔진 결합
main=[t for t in range(0xa2,0xfe) if not(0xd0<=t<=0xdb or 0xec<=t<=0xf7)]+list(range(0x77,0x80)); risk=list(range(0xd0,0xdc))+list(range(0xec,0xf8))
def asm_all():
    z=dict(FONT=0x5000,FINS=0x5000,SLOTS=0x5000,NSM=len(main),NSR=len(risk),LISTS=0x5000,PT=0x5000,PTRO=0x5000,DFIN=0x5000,NFIN=NFIN,NFONT=NFONT,SETB=0x3e00,SETR=0x3e00,GETB=0x3e00)
    e,l=engine(z,None); end=l['EEND']
    b0,l0=bank0({**S,'E_PATCH':0x4100,'E_LEN':0x4100,'E_EXT':0x4100,'E_FNT':0x4100,'E_INIT':0x4100,'FTAB':0x3f00},pages)
    d=bytearray()
    def add(n,x): z[n]=end+len(d); d.extend(x)
    add('SLOTS',main+risk); add('DFIN',[1,2,0,1,0,0,1,2,2,0])
    pt=b''.join((tok(a) if a else b'\0\0')+(tok(b) if b else b'\0\0') for a,b in PN.values()); add('PT',pt); z['PTRO']=z['PT']+4*PK.index('으')
    ks=end+len(d)+38; kp,ko=pack([x[3] for x in kd],0,0)
    # 목록
    lists=bytearray(); lp=[0]*19; base=ks+0
    body=bytearray(b'\xff\xff'); 
    for b in range(19):
        if b in L:
            lp[b]=len(body)
            for (bb,a,n,kk,kl),q in zip(kd,kp):
                if bb==b: body+=struct.pack('<HBBH',a,n,kl,q)
            body+=b'\xff\xff'
    strs=ks+len(body)
    # 포인터 보정
    i=2
    for b in range(19):
        if b in L:
            for _ in L[b]:
                q=struct.unpack_from('<H',body,i+4)[0]; struct.pack_into('<H',body,i+4,q+strs); i+=6
            i+=2
    add('LISTS',b''.join(struct.pack('<H',ks+x) for x in lp)); assert end+len(d)==ks
    d.extend(body); d.extend(ko)
    add('FINS',bytes(fin(c) for c in SM)); add('FONT',b''.join(bytes(smglyph(c)) for c in SM))
    z.update({k:l0[k] for k in('SETB','SETR','GETB')})
    e,l=engine(z,None); assert l['EEND']==end
    b0,l0=bank0({**S,**{k:l[k] for k in('E_PATCH','E_LEN','E_EXT','E_FNT','E_INIT')},'FTAB':l0['FTAB']},pages)
    return bytes(e+d),bytes(b0),l,l0
E35,B0,LE,L0=asm_all()
print('엔진',LE['EEND']-0x4000,'뱅크35',len(E35),'뱅크0',len(B0)); assert len(E35)<=0x4000 and len(B0)<=0x260
def w(off,b,old=None):
    if old is not None: assert SRC[off:off+len(old)]==old,(hex(off),SRC[off:off+len(old)].hex())
    D[off:off+len(b)]=b
def call(a): return bytes([0xcd,a&255,a>>8])
w(0x35*0x4000,E35,b'\0'*16); w(0x36*0x4000,B36,b'\0'*16); w(0x37*0x4000,B37,b'\0'*16); w(0x3da0,B0,b'\0'*len(B0))
w(0x377,call(L0['H1']),call(0x351)); w(0x3d4,call(L0['H2']),bytes([0x11,0,0])); w(0x38c0,call(L0['H3']),call(0x25f)); w(0x3869,call(L0['H4']),call(0x299))
w(0x1dc,call(L0['H5']),call(0))
w(0x33ab,bytes([0x11,LE['E_MSG']&255,LE['E_MSG']>>8,0xd5,0x3e,0x35]),bytes([0x11,2,0x48,0xd5,0x3e,2]))
if os.path.exists('extra.py'): import extra; extra.apply(D,SRC,w,put,G16,G7,globals())
D[0x14d]=(-sum(x+1 for x in D[0x134:0x14d]))&255
s=sum(D)-D[0x14e]-D[0x14f]; D[0x14e]=s>>8&255; D[0x14f]=s&255
open(OUT,'wb').write(D); print('완료',hashlib.sha1(D).hexdigest())
