import sys
R=['b','c','d','e','h','l','(hl)','a']
RP=['bc','de','hl','sp'];RP2=['bc','de','hl','af']
CC=['nz','z','nc','c']
ALU=['add a,','adc a,','sub ','sbc a,','and ','xor ','or ','cp ']
def dis(m,pc,addr):
    o=m[pc];n1=m[pc+1] if pc+1<len(m) else 0;n2=m[pc+2] if pc+2<len(m) else 0
    w=n1|n2<<8;x=o>>6;y=(o>>3)&7;z=o&7;p=y>>1;q=y&1
    rel=lambda:'$%04X'%((addr+2+(n1-256 if n1>127 else n1))&0xffff)
    if o==0xcb:
        x2=n1>>6;y2=(n1>>3)&7;z2=n1&7
        nm=['rlc','rrc','rl','rr','sla','sra','swap','srl'][y2]+' '+R[z2] if x2==0 else ['bit','res','set'][x2-1]+' %d,%s'%(y2,R[z2])
        return nm,2
    if x==1:
        return ('halt',1) if o==0x76 else ('ld %s,%s'%(R[y],R[z]),1)
    if x==2: return ALU[y]+R[z],1
    if x==0:
        if z==0:
            if y==0:return 'nop',1
            if y==1:return 'ld ($%04X),sp'%w,3
            if y==2:return 'stop',2
            if y==3:return 'jr '+rel(),2
            return 'jr %s,%s'%(CC[y-4],rel()),2
        if z==1:return ('ld %s,$%04X'%(RP[p],w),3) if q==0 else ('add hl,'+RP[p],1)
        if z==2:return ['ld (bc),a','ld a,(bc)','ld (de),a','ld a,(de)','ld (hl+),a','ld a,(hl+)','ld (hl-),a','ld a,(hl-)'][y],1
        if z==3:return ('inc ' if q==0 else 'dec ')+RP[p],1
        if z==4:return 'inc '+R[y],1
        if z==5:return 'dec '+R[y],1
        if z==6:return 'ld %s,$%02X'%(R[y],n1),2
        return ['rlca','rrca','rla','rra','daa','cpl','scf','ccf'][y],1
    if z==0:
        if y<4:return 'ret '+CC[y],1
        return ['ldh ($FF%02X),a'%n1,'add sp,%d'%n1,'ldh a,($FF%02X)'%n1,'ld hl,sp+%d'%n1][y-4],2
    if z==1:
        if q==0:return 'pop '+RP2[p],1
        return ['ret','reti','jp hl','ld sp,hl'][p],1
    if z==2:
        if y<4:return 'jp %s,$%04X'%(CC[y],w),3
        return ['ld ($FF00+c),a','ld ($%04X),a'%w,'ld a,($FF00+c)','ld a,($%04X)'%w][y-4],(1 if y in(4,6) else 3)
    if z==3:
        if y==0:return 'jp $%04X'%w,3
        if y==6:return 'di',1
        if y==7:return 'ei',1
        return 'db $%02X'%o,1
    if z==4:return ('call %s,$%04X'%(CC[y],w),3) if y<4 else ('db $%02X'%o,1)
    if z==5:return ('push '+RP2[p],1) if q==0 else (('call $%04X'%w,3) if p==0 else ('db $%02X'%o,1))
    if z==6:return ALU[y]+'$%02X'%n1,2
    return 'rst $%02X'%(y*8),1
if __name__=='__main__':
    m=open(sys.argv[1],'rb').read();off=int(sys.argv[2],16);cnt=int(sys.argv[3]) if len(sys.argv)>3 else 40
    bank=off//0x4000;pc=off
    for _ in range(cnt):
        addr=pc if bank==0 else 0x4000+(pc&0x3fff)
        s,l=dis(m,pc,addr)
        print('%02X:%04X  %-9s %s'%(bank,addr,m[pc:pc+l].hex(),s));pc+=l
