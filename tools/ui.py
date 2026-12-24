def load(d=None):
    """ko/ui.txt: 뱅크|주소|원본 길이|한국어"""
    out=[]
    for l in open('ko/ui.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        b,a,n,k=l.split('|',3); out.append((int(b),int(a,16),int(n),k))
    return sorted(out)
