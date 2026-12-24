import struct
def cells(put,G,text,n,adv,W=8,x0=0,base=14):
    """text 를 16x16 칸 n개에 그림 -> 칸별 64바이트"""
    rows=[0]*16; tot=n*16; x=x0
    for ch in text:
        if ch==' ': x+=adv//2; continue
        g=put(G,ch,adv,16,base)
        for y in range(16): rows[y]|=g[y]<<(tot-x-adv)
        x+=adv
    out=[]
    for c in range(n):
        b=bytearray()
        for t in range(4):
            for y in range(8):
                v=rows[(t//2)*8+y]>>(tot-c*16-(t%2)*8-8)&255; b+=bytes([v,v])
        out.append(bytes(b))
    return out
def apply(D,SRC,w,put,G16,G7,env):
    # ---- 시나리오 이름 (16x16 칸, 뱅크 36 뒤쪽 = 글리프 번호 8F0~)
    T=cells(put,G16,'군웅할거',4,12)+cells(put,G16,'노부나가의야망',5,11,x0=1)
    o=0x36*0x4000+0xf0*64; assert o-0x36*0x4000>=len(env['B36'])
    w(o,b''.join(T))
    for i,(a,old) in enumerate(zip((0x671c,0x6755,0x6790,0x67cd,0x6811,0x684a,0x6885,0x68c2,0x68ff),(0x5c,0x179,0x1a0,0x49,0xd2,0x116,1,0x172,0x15f))):
        w(0xb*0x4000+a-0x4000,b'\x11'+struct.pack('<H',0x8f0+i),b'\x11'+struct.pack('<H',old))
    # ---- 가문명+군 -> 메시지 484 (성+군), 그림 글자 제거
    for b,a in((0xd,0x5053),(0x12,0x620a),(0x12,0x629d)): w(b*0x4000+a-0x4000,b'\x11\xe4\x01',b'\x11\xcb\x01')
    for b,a in((0xd,0x507d),(0x12,0x6235),(0x12,0x62ca)): w(b*0x4000+a-0x4000,b'\0\0\0',b'\xcd\x6a\x04')
    # ---- 12:5EDD 전투 정보창: 스택 복사본 대신 롬 문자열을 직접 가리키게 함
    B=0x12*0x4000-0x4000
    for a,sp,s in((0x6028,20,0x7975),(0x6067,17,0x7979),(0x609e,11,0x797c),(0x60db,20,0x7975),(0x6121,17,0x7979),(0x615e,11,0x797c)):
        w(B+a-2,b'\x11'+struct.pack('<H',s)+b'\0',bytes([0xf8,sp,0x54,0x5d]))
    w(B+0x600d,b'\x01\x82\x79\0',bytes([0xf8,5,0x44,0x4d]))
    # ---- 타이틀 아래 작은 자막 (뱅크1 빈 자리에 배치표 + 호출 코드)
    n=len(env['CAP']); a=env['CAPA']; x=(20-n)//2
    rect=a+2*n; w(0x4000+a-0x4000,b'\xff'*n+b'\0'*n+bytes([x,12,n,1]),b'\0'*(2*n+4))
    code=b'\xcd\x7c\x2b\x11'+struct.pack('<H',a)+b'\xd5\x11'+struct.pack('<H',rect)+b'\xd5\xcd\x74\x18\xe8\x04\xc9'
    w(0x4000+0x3b90,code,b'\0'*len(code)); assert 0x7b90+len(code)<=a
    w(0x4000+0x8d5,b'\xcd\x90\x7b',b'\xcd\x7c\x2b')
    # ---- 역사 시뮬레이션 게임 (144x16, 타일 1~24h)
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('1',(144,16)); dr=ImageDraw.Draw(im); dr.fontmode='1'; f=ImageFont.truetype('font/Galmuri14.ttf',15)
    X=2
    for ch in '역사 시뮬레이션 게임':
        if ch==' ': X+=5; continue
        for d in(0,1): dr.text((X+d,0),ch,font=f,fill=1)
        X+=14
    env['REK']=im; px=im.load()
    print('역사 폭',im.getbbox())
    for t in range(36):
        o=0xC88FA+(t+1)*16
        for y in range(8):
            v=0
            for k in range(8): v=v*2+(1 if px[t%18*8+k,t//18*8+y] else 0)
            D[o+y*2]=D[o+y*2+1]=v
    # ---- 혼노지 이벤트 문장 그림 8장 (뱅크34, 18x4칸)
    EV=['여기는 아케치 미쓰히데의','거성, 단바 가메야마성.','아케치 미쓰히데는 어떤','결의를 가슴에 품고','군세의 출진 준비를','갖추어 나가고 있었다.','드디어 출진할 무렵,','아케치 미쓰히데는','자신의 결의를','다음과 같이 읊었다.','때는 지금','비 내리는 오월이로다','모두 듣거라, 곧 출진한다.','우리의 목적지는...','혼노지다!','나의 적은 혼노지에 있다!!!']
    for i,s in enumerate(EV):
        rows=[0]*16; X=0
        for ch in s:
            (gw,gh,gx,gy),_=G16[ord(ch)]
            if ch==' ': X+=4; continue
            adv=gx+gw+1; g=put(G16,ch,16,16,13); assert X+gx+gw<=144,(s,X)
            for y in range(16): rows[y]|=g[y]<<(144-X-16) if 144-X-16>=0 else g[y]>>(X+16-144)
            X+=adv
        b=bytearray()
        for r in range(2):
            for t in range(18):
                for y in range(8): v=rows[r*8+y]>>(136-t*8)&255; b+=bytes([v,v])
        w(0x34*0x4000+i*0x240,b)
    # ---- 엔딩의 끝 (스프라이트 72x64, 원본 글자 범위 x12~59 y11~52, 체커 그림자)
    f=ImageFont.truetype('../SeoulHangangEB.ttf',46); g=Image.new('L',(96,96)); ImageDraw.Draw(g).text((20,10),'끝',font=f,fill=255)
    g=g.crop(g.getbbox()); g=g.point(lambda v:255 if v>110 else 0); print('끝',g.size)
    x0=36-(g.size[0]+4)//2; y0=32-(g.size[1]+3)//2; S=[[3]*72 for _ in range(64)]; q=g.load()
    for y in range(g.size[1]):
        for x in range(g.size[0]):
            if q[x,y] and (x+y)%2: S[y0+y+4][x0+x+5]=2
    for y in range(g.size[1]):
        for x in range(g.size[0]):
            if q[x,y]: S[y0+y][x0+x]=1
    def enc(px): # 8x8 색번호 -> 2bpp
        b=bytearray()
        for r in px: b+=bytes([sum((v&1)<<(7-k) for k,v in enumerate(r)),sum((v>>1)<<(7-k) for k,v in enumerate(r))])
        return bytes(b)
    o=0x33*0x4000+0x25fc
    for j in range(4):
        for i in range(9):
            for h in range(2): w(o+((j*9+i)*2+h)*16,enc([S[j*16+h*8+y][i*8:i*8+8] for y in range(8)]))
    # ---- 패배 엔딩의 시: 그림을 뱅크38로 옮기고 오른쪽 아래 빈 곳에 작은 자막
    o=0xC8000+0x1c77; N=0xe1; T=bytearray(SRC[o:o+N*16]); M=bytearray(SRC[o+N*16:o+N*16+360]); A=bytearray(SRC[o+N*16+360:o+N*16+360+N])
    for row,txt in((14,'인간 오십년'),(15,'하늘에 견주면'),(16,'꿈과 같구나'),(17,'멸하지 않을 자 있으랴')):
        W=sum(3 if c==' ' else 8 for c in txt); X=160-W; px=[[3]*160 for _ in range(8)]
        for ch in txt:
            if ch==' ': X+=3; continue
            for y,v in enumerate(put(G7,ch,8,8,7)):
                for k in range(8):
                    if v>>(7-k)&1: px[y][X+k]=0
            X+=8
        for c in range(20):
            t=enc([r[c*8:c*8+8] for r in px])
            if t!=b'\xff'*16: 
                assert M[row*20+c]==0,(row,c); M[row*20+c]=len(T)//16; T+=t; A.append(1)
    n=len(T)//16; print('시 타일',hex(n)); assert n<=0xff
    w(0x38*0x4000,bytes(T+M+A),b'\0'*(len(T)+len(M)+len(A)))
    w(0x4000+0x9d9,b'\x11'+struct.pack('<H',n),b'\x11\xe1\0'); w(0x4000+0x9dd,b'\x11\0\0',b'\x11\x77\x1c'); w(0x4000+0x9e1,b'\x3e\x38',b'\x3e\x32')
