from asm import assemble
LO,HI,AGE=0xBD00,0xBE00,0xBF00
S=dict(GB=0xBD00,ROWB=0xBD20,FMT=0xBE00,CLK=0xBF00,SCN=0xBF01,SRCV=0xBF02,DSTV=0xBF04,ENDV=0xBF06,ARG=0xBF08,
 # ARG: id2 buf2 stride bufh rect2 ktile flags
 AID=0xBF08,ABUF=0xBF0A,ASTR=0xBF0C,ABH=0xBF0D,ARECT=0xBF0E,AKT=0xBF10,AFLG=0xBF11,
 RW=0xBF12,RMAX=0xBF13,STEP=0xBF14,MODE=0xBF15,LASTT=0xBF16,FP=0xBF18,MB=0xBF1A,LBK=0xBF1B,CNT=0xBF1D,LINES=0xBF1E,ATTR=0xBF1F,
 ROWP=0xBF21,NEXTP=0xBF23,ENDP=0xBF25,BEST=0xBF27,BESTD=0xBF28,OVF=0xBF29,TMP=0xBF2A,NZ=0xBF2C,WCOL=0xBF2D,WROW=0xBF2E,SVX=0xBF30,ALB=0xBF31,UPT=0xBF32,N2=0xBF33,
 LO=LO,HI=HI,AGE=AGE)
def bank0(sym,pages):
    # sym: 엔진 진입점
    src=f'''
SETB: di ;; ld ($2000),a ;; ld ($C305),a ;; ei ;; ret
; ---- 0367 memcpy
H1: push bc ;; push de ;; push hl ;; call $0351 ;; pop hl
 push de ;; call FILT ;; pop bc ;; jr c,H1x
 ; hl=src, 스택: dst, n / bc=끝 de
 pop de ;; push hl ;; db $F8,2 ;; ld a,(hl) ;; ld (hl),c ;; ld c,a ;; inc hl ;; ld a,(hl) ;; ld (hl),b ;; ld b,a ;; pop hl
 call FARP ;; pop de ;; ret
H1x: ld d,b ;; ld e,c ;; pop bc ;; pop bc ;; ret
; 필터: hl 이 번역 대상 페이지면 NC. hl,bc 유지
FILT: ld a,h ;; cp $80 ;; ccf ;; ret c ;; cp $5C ;; ret c
 ld a,($C305) ;; cp $13 ;; ccf ;; ret c
 push hl ;; add a,FTAB&255 ;; ld l,a ;; ld a,FTAB>>8 ;; adc a,0 ;; ld h,a ;; ld e,(hl) ;; pop hl ;; ld a,h ;; cp e ;; ret
FARP: ld a,($C305) ;; push af ;; ld a,$35 ;; call SETB ;; pop af ;; push af ;; call E_PATCH
FRET: pop af ;; jr SETB
; ---- 03CC strlen (03D4 에서 call, hl=문자열)
H2: call FILT ;; jr c,H2n
 push hl ;; ld a,($C305) ;; push af ;; ld a,$35 ;; call SETB ;; pop af ;; push af ;; call E_LEN ;; ld e,a ;; pop af ;; call SETB ;; pop hl
 ld a,e ;; and a ;; jr z,H2n
 ld d,0 ;; pop hl ;; jp $03E2
H2n: ld de,$0000 ;; ret
; ---- 38B1 set_bkg_tiles  d=x e=y h=w l=h bc=src
H3: push hl ;; push de ;; ld h,b ;; ld l,c ;; call FILT ;; pop de ;; pop hl ;; jp c,$025F
H3r: push hl ;; push de ;; push bc
 ld a,($C306) ;; push af ;; xor a ;; call SETR
 push hl ;; push de ;; push bc
 ld a,h ;; ld h,b ;; ld l,c ;; ld b,0 ;; ld c,a ;; ld de,{S['ROWB']}
 push hl ;; push bc ;; call $0351 ;; pop bc ;; pop hl ;; ld de,{S['ROWB']} ;; call FARP
 pop bc ;; pop de ;; pop hl
 ld l,1 ;; ld bc,{S['ROWB']} ;; call $025F
 pop af ;; call SETR
 pop bc ;; pop de ;; pop hl
 ld a,c ;; add a,h ;; ld c,a ;; ld a,b ;; adc a,0 ;; ld b,a
 inc e ;; dec l ;; jr nz,H3r ;; ret
SETR: di ;; ld ($4000),a ;; ld ($C306),a ;; ei ;; ret
; ---- 3848 타일 업로드  bc=src hl=dst de=len
H4: ld a,($C305) ;; cp $20 ;; jr z,H4f
 push hl ;; push de ;; call $0299 ;; pop de ;; pop hl
 ld a,($C305) ;; push af ;; ld a,$35 ;; call SETB ;; call E_EXT ;; jp FRET
H4f: push hl ;; push de ;; push bc
 ld a,($C305) ;; push af ;; ld a,$35 ;; call SETB ;; call E_FNT ;; ld e,a ;; pop af ;; call SETB
 ld a,e ;; pop bc ;; pop de ;; pop hl
 push de ;; and a ;; jr nz,H4s ;; ld de,$0010 ;; push hl ;; call $0299 ;; pop hl ;; jr H4n
H4s: push hl ;; ld h,b ;; ld l,c ;; ld de,$0010 ;; add hl,de ;; ld b,h ;; ld c,l ;; pop hl
H4n: ld de,$0010 ;; add hl,de ;; pop de ;; ld a,e ;; sub $10 ;; ld e,a ;; ld a,d ;; sbc a,0 ;; ld d,a ;; or e ;; jr nz,H4f ;; ret
; ---- 부팅
H5: ld a,$35 ;; ld ($2000),a ;; call E_INIT ;; ld a,1 ;; ld ($2000),a ;; ret
; ---- 다른 뱅크에서 1바이트  a=뱅크 hl=주소 -> a, hl+1
GETB: di ;; ld ($2000),a ;; ld a,(hl+) ;; push af ;; ld a,$35 ;; ld ($2000),a ;; ei ;; pop af ;; ret
FTAB: db {','.join('$%02X'%p for p in pages)}
'''
    return assemble(src,0x3da0,sym)
def scan4(start,cnt,name):
    s=f' ld hl,{LO+start} ;; ld e,{cnt}\n{name}L:'
    for i in range(4): s+=f' ld a,(hl+) ;; cp c ;; jr z,{name}h{i} ;;\n{name}r{i}:'
    s+=f' dec e ;; jr nz,{name}L ;; jr {name}E\n'
    for i in range(4): s+=f'{name}h{i}: dec l ;; inc h ;; ld a,(hl) ;; and $7F ;; cp b ;; jp z,GTH ;; dec h ;; inc l ;; jr {name}r{i}\n'
    return s+f'{name}E:\n'
def engine(sym,c):
    # c: FONT FINS SLOTS NSM NSR LISTS PT 등 데이터 레이블은 뒤에서 심볼로 공급
    src=f'''
ORG0: 
E_INIT: xor a ;; ld ($4000),a ;; ld ($C306),a ;; ld hl,LO ;; ld bc,$0003
EI1: ld (hl+),a ;; dec b ;; jr nz,EI1 ;; dec c ;; jr nz,EI1 ;; inc a ;; ld (CLK),a ;; ret

; 시계
TICK: ld a,(CLK) ;; inc a ;; ld (CLK),a ;; cp $F0 ;; ret c
 push hl ;; push bc ;; ld hl,AGE+$60 ;; ld b,$A0
TK1: ld a,(hl) ;; sub $80 ;; jr nc,TK2 ;; xor a
TK2: ld (hl+),a ;; dec b ;; jr nz,TK1 ;; ld a,$70 ;; ld (CLK),a ;; xor a ;; ld (SCN),a ;; pop bc ;; pop hl ;; ret
; a=뱅크 -> hl=목록
GLIST: add a,a ;; add a,LISTS&255 ;; ld l,a ;; ld a,LISTS>>8 ;; adc a,0 ;; ld h,a ;; ld a,(hl+) ;; ld h,(hl) ;; ld l,a ;; ret
; a=뱅크 hl=문자열 -> a=길이(0=없음)
E_LEN: ld d,h ;; ld e,l ;; call GLIST
EL1: ld a,(hl+) ;; ld c,a ;; ld a,(hl+) ;; cp $FF ;; jr z,EL0 ;; cp d ;; jr nz,EL2 ;; ld a,c ;; cp e ;; jr nz,EL2
 inc hl ;; ld a,(hl) ;; jr ELR
EL2: inc hl ;; inc hl ;; inc hl ;; inc hl ;; jr EL1
EL0: xor a
ELR: push bc ;; pop bc ;; ret
; a=뱅크 hl=src de=dst bc=n
E_PATCH: push af ;; ld a,($C306) ;; and a ;; jr z,EP0 ;; pop af ;; ret
EP0: ld a,l ;; ld (SRCV),a ;; ld a,h ;; ld (SRCV+1),a
 ld a,e ;; ld (DSTV),a ;; ld a,d ;; ld (DSTV+1),a
 add hl,bc ;; ld a,l ;; ld (ENDV),a ;; ld a,h ;; ld (ENDV+1),a
 call TICK ;; pop af ;; call GLIST
EP1: ld a,(hl+) ;; ld e,a ;; ld a,(hl+) ;; ld d,a ;; inc a ;; ret z
 ; addr<SRC ?
 ld a,(SRCV) ;; ld c,a ;; ld a,(SRCV+1) ;; ld b,a
 ld a,e ;; sub c ;; ld c,a ;; ld a,d ;; sbc a,b ;; ld b,a ;; jr nc,EP2
EPS: inc hl ;; inc hl ;; inc hl ;; inc hl ;; jr EP1
EP2: ; bc=off ; 남은 길이=END-addr
 ld a,(ENDV) ;; sub e ;; ld e,a ;; ld a,(ENDV+1) ;; sbc a,d ;; ld d,a ;; ret c ;; or e ;; ret z
 ld a,d ;; and a ;; jr z,EP3 ;; ld e,$FF
EP3: ; e=남은(최대255)
 ld a,(hl+) ;; ld d,a ;; ld a,(hl+) ;; cp d ;; jr c,EP4 ;; ld d,a
EP4: ld (CNT),a ;; ld a,d ;; cp e ;; jr nc,EP5 ;; ld e,a
EP5: ; e=폭, CNT=한글길이
 ld a,(hl+) ;; push hl ;; ld h,(hl) ;; ld l,a ;; push hl
 ld a,(DSTV) ;; add a,c ;; ld l,a ;; ld a,(DSTV+1) ;; adc a,b ;; ld h,a ;; pop bc
 ; bc=한글 hl=출력 e=폭
EP6: ld a,(CNT) ;; and a ;; jr z,EP8 ;; dec a ;; ld (CNT),a
 ld a,(bc) ;; inc bc ;; cp $20 ;; jr nc,EP7
 push de ;; and $0F ;; ld d,a ;; ld a,(bc) ;; inc bc ;; ld e,a ;; call GT ;; pop de
EP7: ld (hl+),a ;; dec e ;; jr nz,EP6 ;; jr EP9
EP8: ld a,$FF ;; ld (hl+),a ;; dec e ;; jr nz,EP8
EP9: pop hl ;; inc hl ;; jr EP1
; de=글리프 -> a=타일 (bc,de,hl 유지)
GT: push hl ;; push bc ;; push de ;; ld c,e ;; ld a,d ;; inc a ;; ld b,a
{scan4(0xA2,23,'GA')}{scan4(0x77,3,'GB_')}
 call ALLOC ;; ld l,a ;; pop de ;; push de
 ld h,LO>>8 ;; ld (hl),e ;; inc h ;; ld a,d ;; inc a ;; ld (hl),a ;; inc h ;; ld a,(CLK) ;; ld (hl),a
 push hl ;; ld a,l ;; ld h,d ;; ld l,e ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; ld de,FONT ;; add hl,de ;; ld b,a
 ld de,GB ;; ld c,8
GT1: ld a,(hl+) ;; ld (de),a ;; inc e ;; ld (de),a ;; inc e ;; dec c ;; jr nz,GT1
 ld a,b ;; call UPGB ;; pop hl ;; jr GTR
GTH: inc h ;; ld a,(CLK) ;; ld (hl),a
GTR: ld a,l ;; pop de ;; pop bc ;; pop hl ;; ret
; GB 16바이트를 타일 a 로
UPGB: call TADR ;; ld bc,GB ;; ld de,$0010 ;; jp $0299
TADR: ld l,a ;; ld h,0 ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; cp $80 ;; ld a,h ;; jr nc,TA1 ;; add a,$10
TA1: add a,$80 ;; ld h,a ;; ret
; 빈 타일 찾기 -> a
ALLOC: ld hl,SLOTS ;; ld b,NSM ;; ld d,HI>>8
AL1: ld a,(hl+) ;; ld e,a ;; ld a,(de) ;; and a ;; ld a,e ;; ret z ;; dec b ;; jr nz,AL1
 call VISC
AL2: xor a ;; ld (BESTD),a ;; ld (BEST),a
 ld hl,SLOTS ;; ld b,NSM ;; call ALP ;; ld a,(BESTD) ;; cp 14 ;; jr nc,AL3
 ld hl,SLOTS+NSM ;; ld b,NSR ;; call ALP
AL3: ld a,(BEST) ;; and a ;; ret nz
 ; 모두 화면에 보임: 가장 오래된 것 (보이는 표시 무시)
 ld a,(OVF) ;; inc a ;; ld (OVF),a
 ld hl,SLOTS ;; ld b,NSM+NSR ;; ld d,HI>>8
AL4: ld e,(hl) ;; inc hl ;; ld a,(de) ;; cp $FF ;; jr z,AL5 ;; and $7F ;; ld (de),a
AL5: dec b ;; jr nz,AL4
 ld hl,SLOTS ;; ld b,NSM+NSR ;; call ALP ;; ld a,(BEST) ;; and a ;; ret nz ;; ld a,$FD ;; ret
VISC: ld a,(SCN) ;; ld b,a ;; ld a,(CLK) ;; cp b ;; ret z ;; ld (SCN),a ;; jp SCANV
; c=타일(77~) -> NZ 화면/작성중인 글자가 쓰는 중, Z 덮어도 됨 (a 만 바뀜)
INUSE: push hl ;; ld h,HI>>8 ;; ld l,c ;; ld a,(hl) ;; and a ;; jr z,IU0 ;; inc a ;; jr z,IU0 ;; dec a ;; bit 7,a ;; jr nz,IU1
 inc h ;; ld a,(CLK) ;; sub (hl) ;; cp 14 ;; jr nc,IU0
IU1: ld a,1 ;; and a ;; pop hl ;; ret
IU0: xor a ;; pop hl ;; ret
ALP: ld e,(hl) ;; inc hl ;; ld d,HI>>8 ;; ld a,(de) ;; bit 7,a ;; jr nz,AP1
 inc d ;; ld a,(de) ;; ld c,a ;; ld a,(CLK) ;; sub c ;; ld c,a ;; ld a,(BESTD) ;; cp c ;; jr nc,AP1 ;; ld a,c ;; ld (BESTD),a ;; ld a,e ;; ld (BEST),a
AP1: dec b ;; jr nz,ALP ;; ret
; 화면에 보이는 타일 표시
SCANV: ld hl,HI+$60 ;; ld b,$A0
SV1: ld a,(hl) ;; cp $FF ;; jr z,SV2 ;; and $7F ;; ld (hl),a
SV2: inc hl ;; dec b ;; jr nz,SV1
 ldh a,($FF42) ;; ld b,a ;; ldh a,($FF43) ;; ld c,a
 srl b ;; srl b ;; srl b ;; srl c ;; srl c ;; srl c
 ldh a,($FF40) ;; and $08 ;; ld a,$98 ;; jr z,SV3 ;; ld a,$9C
SV3: ld d,19 ;; ld e,21 ;; call SVM
 ldh a,($FF40) ;; and $20 ;; ret z
 ldh a,($FF4A) ;; cp 144 ;; ret nc ;; ld b,a ;; ld a,151 ;; sub b ;; srl a ;; srl a ;; srl a ;; ld d,a
 ld e,20 ;; ld bc,$0000
 ldh a,($FF40) ;; and $40 ;; ld a,$98 ;; jr z,SVM ;; ld a,$9C
; a=맵 상위 b=행 c=열 d=행수 e=열수
SVM: push de ;; push af ;; ld l,b ;; ld h,0 ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; add a,h ;; ld h,a ;; ld a,l ;; add a,c ;; ld l,a
SM1: di ;; ldh a,($FF41) ;; and $02 ;; jr z,SM2 ;; ei ;; jr SM1
SM2: ld a,(hl) ;; ei
 cp $77 ;; jr c,SM3 ;; push hl ;; ld l,a ;; ld h,HI>>8 ;; ld a,(hl) ;; and a ;; jr z,SM4 ;; set 7,(hl)
SM4: pop hl
SM3: ld a,l ;; inc a ;; xor l ;; and $1F ;; xor l ;; ld l,a ;; dec e ;; jr nz,SM1
 inc b ;; ld a,b ;; and $1F ;; ld b,a ;; pop af ;; pop de ;; dec d ;; jr nz,SVM ;; ret
; 외부 그래픽이 덮은 타일 표시 hl=dst de=len
E_EXT: call TNO
 ld a,($C306) ;; and a ;; ret nz
EX1: ld a,c ;; cp $77 ;; jr c,EX2 ;; ld l,c ;; ld h,HI>>8 ;; ld (hl),$FF
EX2: inc c ;; dec b ;; jr nz,EX1 ;; ret
TNO: ; c=타일 b=개수
 ld a,h ;; and $0F ;; ld c,a ;; ld a,l ;; and $F0 ;; or c ;; swap a ;; ld c,a
 ld a,d ;; and $0F ;; ld b,a ;; ld a,e ;; and $F0 ;; or b ;; swap a ;; ld b,a ;; ret
; 글꼴 재로드: hl=dst -> a=1 이면 그 타일은 한글이 쓰는 중
E_FNT: ld de,$0010 ;; call TNO ;; ld a,c ;; cp $77 ;; jr c,EF0 ;; ld l,c ;; ld h,HI>>8 ;; ld a,(hl) ;; and a ;; ret z ;; cp $FF ;; jr z,EF1 ;; ld a,1 ;; ret
EF1: ld (hl),0
EF0: xor a ;; ret
; ================= 메시지 출력 (원래 02:4802)
E_MSG: push bc ;; ld a,($C306) ;; push af ;; and a ;; jr z,EM0 ;; xor a ;; call SETR
EM0: db $F8,6 ;; ld de,ARG ;; ld b,10
EM1: ld a,(hl+) ;; ld (de),a ;; inc e ;; dec b ;; jr nz,EM1
 call TICK ;; call FORMAT ;; call LAYOUT ;; call RENDER
 pop af ;; and a ;; jr z,EM2 ;; call SETR
EM2: ld a,(AKT) ;; ld e,a ;; pop bc ;; ret
; ---- 서식
PUTF: push hl ;; ld l,a ;; ld a,(FP) ;; ld h,a ;; cp $5E ;; jr nc,PF1 ;; inc a ;; ld (FP),a ;; ld a,l ;; ld l,h ;; ld h,FMT>>8 ;; ld (hl),a
PF1: pop hl ;; ret
GMB: ld a,(MB) ;; jp GETB
FORMAT: xor a ;; ld (FP),a ;; ld (LASTT),a
 ld a,(AID) ;; ld l,a ;; ld a,(AID+1) ;; ld h,a ;; add hl,hl ;; ld bc,$4000 ;; add hl,bc
 ld a,$36 ;; ld (MB),a ;; call GMB ;; ld c,a ;; call GMB ;; ld h,a ;; ld l,c
 call FCOPY ;; xor a ;; jr PUTF
; hl 문자열(뱅크 MB) 을 0 까지 펼침
FCOPY: call GMB ;; and a ;; ret z ;; cp $09 ;; jr c,FPART ;; cp $10 ;; jr c,FRAW ;; cp $20 ;; jr c,FTWO ;; cp $40 ;; jr c,FFMT ;; cp $60 ;; jr c,FTWO
FRAW: call PUTF ;; cp $0D ;; jr c,FCOPY ;; cp $FF ;; jr z,FCOPY ;; ld (LASTT),a ;; jr FCOPY
FTWO: ld (LASTT),a ;; call PUTF ;; call GMB ;; ld (LASTT+1),a ;; call PUTF ;; jr FCOPY
FPART: ; 조사 a=1.. 
 push hl ;; dec a ;; add a,a ;; add a,a ;; ld e,a ;; ld d,0 ;; ld hl,PT ;; add hl,de ;; push hl ;; call FINAL ;; pop hl
 ; a=0 받침없음 1 있음 2 ㄹ
 cp 2 ;; jr nz,FP1 ;; push hl ;; ld bc,PTRO ;; ld a,l ;; cp c ;; pop hl ;; ld a,1 ;; jr nz,FP1 ;; xor a
FP1: and a ;; jr z,FP2 ;; inc hl ;; inc hl
FP2: ld a,(hl+) ;; and a ;; jr z,FP3 ;; call PUTF ;; ld a,(hl) ;; call PUTF
FP3: pop hl ;; jr FCOPY
FFMT: ld b,a ;; call GMB ;; push hl ;; dec a ;; add a,a ;; add a,$34 ;; ld l,a ;; ld h,$CA ;; ld a,(hl+) ;; ld h,(hl) ;; ld l,a
 ld a,(MB) ;; push af
 ld a,b ;; cp $21 ;; jr z,FNUM
 ; 표: 뱅크37 4000+(b-20)*2 -> 포인터표
 sub $20 ;; add a,a ;; ld e,a ;; ld d,$40 ;; push hl ;; ld h,d ;; ld l,e ;; ld a,$37 ;; ld (MB),a ;; call GMB ;; ld e,a ;; call GMB ;; ld d,a ;; pop hl
 add hl,hl ;; add hl,de ;; call GMB ;; ld e,a ;; call GMB ;; ld h,a ;; ld l,e ;; call FCOPY ;; jr FF9
FNUM: xor a ;; ld (NZ),a
 ld de,$D8F0 ;; call FDIG ;; ld de,$FC18 ;; call FDIG ;; ld de,$FF9C ;; call FDIG ;; ld de,$FFF6 ;; call FDIG ;; ld a,l ;; call FDO
FF9: pop af ;; ld (MB),a ;; pop hl ;; jp FCOPY
FDIG: ld b,$FF ;; 
FD1: inc b ;; push hl ;; add hl,de ;; jr nc,FD2 ;; inc sp ;; inc sp ;; jr FD1
FD2: pop hl ;; ld a,(NZ) ;; or b ;; ret z ;; ld (NZ),a ;; ld a,b
FDO: add a,$98 ;; ld (LASTT),a ;; jp PUTF
FINAL: ld a,(LASTT) ;; cp $98 ;; jr c,FN1 ;; cp $A2 ;; jr nc,FN0 ;; sub $98 ;; ld e,a ;; ld d,0 ;; ld hl,DFIN ;; add hl,de ;; ld a,(hl) ;; ret
FN1: cp $20 ;; jr nc,FN2 ;; and $0F ;; ld d,a ;; ld a,(LASTT+1) ;; ld e,a ;; ld hl,FINS ;; add hl,de ;; ld a,(hl) ;; ret
FN2: cp $60 ;; jr nc,FN0 ;; and $1F ;; ld d,a ;; ld a,(LASTT+1) ;; ld e,a ;; ld hl,NFIN ;; add hl,de ;; ld a,$37 ;; jp GETB
FN0: xor a ;; ret
; ---- 줄 나누기
LAYOUT: ld a,(ARECT) ;; ld l,a ;; ld a,(ARECT+1) ;; ld h,a
 ld a,(hl+) ;; ld c,a ;; ld a,(hl+) ;; ld b,a ;; ld a,(hl+) ;; ld (RW),a ;; ld e,(hl)
 ld a,(AFLG) ;; and 1 ;; ld a,1 ;; jr nz,LY1 ;; srl e ;; inc a
LY1: ld (STEP),a ;; ld a,e ;; ld (RMAX),a
 ; ROWP = buf + b*stride + c
 ld a,(ASTR) ;; ld e,a ;; ld d,0 ;; ld h,d ;; ld l,c ;; ld a,b ;; and a ;; jr z,LY3
LY2: add hl,de ;; dec b ;; jr nz,LY2
LY3: ld a,(ABUF) ;; ld c,a ;; ld a,(ABUF+1) ;; ld b,a ;; add hl,bc ;; ld a,l ;; ld (ROWP),a ;; ld a,h ;; ld (ROWP+1),a
 ; ATTR = stride*bufh
 ld hl,$0000 ;; ld a,(ABH) ;; and a ;; jr z,LY5
LY4: add hl,de ;; dec a ;; jr nz,LY4
LY5: ld a,l ;; ld (ATTR),a ;; ld a,h ;; ld (ATTR+1),a
 xor a ;; ld (MODE),a
LY6: ld hl,FMT ;; ld b,0
LY7: ld a,(hl) ;; and a ;; jr z,LY8 ;; inc b ;; push bc ;; call LINE ;; pop bc ;; ld a,(NEXTP) ;; ld l,a ;; ld h,FMT>>8 ;; jr LY7
LY8: ld a,(RMAX) ;; cp b ;; ret nc ;; ld a,(MODE) ;; cp 3 ;; ret z ;; inc a ;; ld (MODE),a ;; jr LY6
; hl=줄 시작 -> ENDP, NEXTP (하위 바이트)
LINE: xor a ;; ld (LBK),a ;; ld (LBK+1),a ;; ld a,(RW) ;; ld c,a
LN1: ld a,(hl) ;; and a ;; jr z,LNE
 cp $0C ;; jr nz,LN2 ;; ld a,(MODE) ;; cp 2 ;; jr c,LNB ;; jr LNS
LN2: cp $FF ;; jr z,LNS ;; cp $09 ;; jr nz,LN3
 ld a,l ;; ld (LBK),a ;; ld a,1 ;; ld (LBK+1),a ;; ld a,(MODE) ;; and a ;; jr nz,LN5 ;; ld a,c ;; and a ;; jr z,LNB ;; dec c
LN5: inc l ;; jr LN1
LNS: ; 공백
 ld a,c ;; and a ;; jr z,LNB ;; ld a,l ;; ld (LBK),a ;; ld a,1 ;; ld (LBK+1),a ;; dec c ;; inc l ;; jr LN1
LN3: ; 글자
 ld b,a ;; cp $40 ;; jr c,LN4 ;; cp $60 ;; jr nc,LN4 ;; ld a,(AFLG) ;; and 1 ;; jr nz,LN6
LN4: ld a,c ;; and a ;; jr z,LNW ;; dec c
LN6: inc l ;; ld a,b ;; cp $60 ;; jr nc,LN1 ;; inc l ;; jr LN1
LNW: ld a,(MODE) ;; cp 3 ;; jr z,LNE ;; ld a,(LBK+1) ;; and a ;; jr z,LNE ;; ld a,(LBK) ;; ld l,a
LNB: ld a,l ;; ld (ENDP),a ;; inc a ;; ld (NEXTP),a ;; ret
LNE: ld a,l ;; ld (ENDP),a ;; ld (NEXTP),a ;; ret
; ---- 그리기
RENDER: ld a,(AFLG) ;; and 1 ;; jr nz,RP9
 ; 이름 글리프가 쓸 타일을 먼저 점유 표시
 call VISC ;; ld hl,FMT ;; ld a,(AKT) ;; ld c,a
RP1: ld a,(hl+) ;; and a ;; jr z,RP9 ;; cp $60 ;; jr nc,RP1 ;; cp $10 ;; jr c,RP1 ;; inc l ;; cp $40 ;; jr c,RP1
 ld d,HI>>8 ;; ld b,2
RP2: ld a,c ;; cp $77 ;; jr c,RP3 ;; call INUSE ;; jr nz,RP3 ;; ld e,c ;; ld a,$FF ;; ld (de),a
RP3: inc c ;; dec b ;; jr nz,RP2 ;; jr RP1
RP9: ld hl,FMT ;; ld a,(RMAX) ;; and a ;; ret z ;; ld b,a
RD1: push bc ;; call FILLR
 ld a,(hl) ;; and a ;; jr z,RD9
 call LINE2 ;; ld a,(ROWP) ;; ld e,a ;; ld a,(ROWP+1) ;; ld d,a
RD2: ld a,(ENDP) ;; cp l ;; jr z,RD8
 ld a,(hl+) ;; cp $0C ;; jr z,RDSP ;; cp $FF ;; jr z,RDSP ;; cp $09 ;; jr nz,RD3 ;; ld a,(MODE) ;; and a ;; jr nz,RD2
RDSP: inc de ;; jr RD2
RD3: cp $60 ;; jr nc,RD5 ;; cp $40 ;; jr nc,RD6
 push de ;; and $0F ;; ld d,a ;; ld a,(hl+) ;; ld e,a ;; call GT ;; pop de
RD5: call PUTLOW ;; inc de ;; jr RD2
RD6: and $1F ;; ld b,a ;; ld a,(hl+) ;; ld c,a ;; ld a,(AFLG) ;; and 1 ;; jr nz,RD2
 push hl ;; push de ;; ld h,b ;; ld l,c ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; add hl,hl ;; ld de,NFONT ;; add hl,de
 call NGLY ;; pop de ;; ld (de),a ;; ld a,(N2) ;; call PUTLOW ;; inc de ;; pop hl ;; jr RD2
RD8: ld a,(NEXTP) ;; ld l,a ;; ld h,FMT>>8
RD9: call NEXTR ;; pop bc ;; dec b ;; jr nz,RD1 ;; ret
LINE2: push hl ;; call LINE ;; pop hl ;; ret
; a 를 아래 칸(2줄 모드) 또는 같은 칸에
PUTLOW: push hl ;; push af ;; ld h,d ;; ld l,e ;; ld a,(STEP) ;; dec a ;; jr z,PL1 ;; ld a,(ASTR) ;; add a,l ;; ld l,a ;; ld a,h ;; adc a,0 ;; ld h,a
PL1: pop af ;; ld (hl),a ;; pop hl ;; ret
NEXTR: ld a,(STEP) ;; ld b,a ;; ld a,(ASTR) ;; ld c,a
NR1: ld a,(ROWP) ;; add a,c ;; ld (ROWP),a ;; ld a,(ROWP+1) ;; adc a,0 ;; ld (ROWP+1),a ;; dec b ;; jr nz,NR1 ;; ret
; 이번 줄(1~2행)을 공백/속성0 으로
FILLR: push hl ;; ld a,(ROWP) ;; ld l,a ;; ld a,(ROWP+1) ;; ld h,a ;; ld a,(STEP) ;; ld b,a
FR1: push hl ;; ld a,(RW) ;; and a ;; jr z,FR4 ;; ld c,a ;; push hl ;; ld a,$FF
FR2: ld (hl+),a ;; dec c ;; jr nz,FR2 ;; pop hl
 ld a,(ATTR) ;; ld e,a ;; ld a,(ATTR+1) ;; ld d,a ;; add hl,de ;; ld a,(RW) ;; ld c,a ;; xor a
FR3: ld (hl+),a ;; dec c ;; jr nz,FR3
FR4: pop hl ;; ld a,(ASTR) ;; ld e,a ;; ld d,0 ;; add hl,de ;; dec b ;; jr nz,FR1 ;; pop hl ;; ret
; hl=이름 글리프(뱅크37,16바이트) -> 타일 2개 업로드, a=첫 타일
NGLY: call NG1 ;; push af ;; call NG1 ;; ld (N2),a ;; pop af ;; ret
NG1: ld de,GB ;; ld c,8
NG2: ld a,$37 ;; call GETB ;; ld (de),a ;; inc e ;; ld (de),a ;; inc e ;; dec c ;; jr nz,NG2
 push hl ;; ld a,(AKT) ;; ld c,a ;; inc a ;; ld (AKT),a ;; ld a,c ;; cp $77 ;; jr c,NG3 ;; call INUSE ;; jr nz,NG4 ;; ld l,c ;; ld h,HI>>8 ;; ld (hl),$FF
NG3: ld a,c ;; push af ;; call UPGB ;; pop af ;; pop hl ;; ret
NG4: call ALLOC ;; ld l,a ;; ld h,LO>>8 ;; ld a,(CLK) ;; ld (hl),a ;; inc h ;; ld (hl),$7E ;; inc h ;; ld (hl),a ;; ld c,l ;; jr NG3
EEND:
'''
    y=dict(S); y.update(sym); return assemble(src,0x4000,y)
