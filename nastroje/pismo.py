"""Doplní do písem hry česká písmena, složená z písmen a háčků, které už v nich jsou."""
import struct,math
from . import tex
W,H=512,256
CZ1250='ČĎĚŇŘŠŤŮŽčďěňřšťůž'
DROP='ÿÒÙÛÑÈÀËÌÎÏÅÃÕØÆŒœñòùûìîïëãåõøæ¿¡ðÄÇÖÜâêö'
# Obrazovka úkolů mise kreslí jen písmena západních jazyků, která hra zná. Znaky, které by tam zmizely,
# proto leží na kódech, jež propouští a čeština je nepotřebuje.
PRESUN={'ř':0xf1,'š':0xeb,'ť':0xee,'ž':0xfb,'ý':0xf6,'Á':0xc4,'Í':0xdc,'Ó':0xd6,'Ú':0xdb,'Ů':0xe2,'Ý':0xea,'Ě':0xba,'Š':0xc7,'Ř':0xd1,'Ž':0xa1}
POVOLENE='áéíóúýÁÉÍÓÚÝÊÂôÔàäüß®©'
def znak_ok(c): return c in CZ1250 or ' '<=c<='~' or c in POVOLENE
def kod(ch):
    return PRESUN.get(ch) or (ch.encode('cp1250') if ch in CZ1250 else ch.encode('cp1252'))[0]
def zakoduj(s): return bytes(map(kod,s))
def ci(ch):
    """pozice znaku v původním písmu"""
    return (ch.encode('cp1250') if ch in CZ1250 else ch.encode('cp1252'))[0]-32
def build(tab,texb):
    im=tex.dxt5(tex.untile(texb[:0x20000],128,64),W,H)
    G=[list(struct.unpack_from('>7i',tab,0x38+28*k)) for k in range(224)]
    def grab(k):
        x,y,w,h,xo,yo,ad=G[k]
        px={}
        for j in range(h):
            for i in range(w):
                if 0<=y+j<H and 0<=x+i<W:
                    q=((y+j)*W+x+i)*4; 
                    if im[q+3]: px[(xo+i,yo+j)]=(im[q],im[q+3])
        return px,ad
    def lum(p,t=90): return {k for k,v in p.items() if v[0]*v[1]//255>=t}
    def bbox(s): xs=[a for a,_ in s]; ys=[b for _,b in s]; return min(xs),min(ys),max(xs),max(ys)
    def accent(ch):
        """cut the accent off an accented glyph at the emptiest luminance row"""
        p,_=grab(ci(ch)); L=lum(p); x0,y0,x1,y1=bbox(L)
        cnt={y:sum(p.get((x,y),(0,0))[0]*p.get((x,y),(0,0))[1] for x in range(x0-3,x1+4)) for y in range(y0+2,y0+13)}
        m=min(cnt.values()); gap=[y for y in cnt if cnt[y]<=m*1.05+200]
        cut=gap[len(gap)//2]
        return {k:v for k,v in p.items() if k[1]<=cut},cut
    def topc(p,f=.35):
        L=lum(p); x0,y0,x1,y1=bbox(L); t=[a for a,b in L if b<=y0+(y1-y0)*f]; return (min(t)+max(t))/2,y0
    def comb(a,b):
        o=dict(a)
        for k,(l,al) in b.items():
            if k in o:
                l0,a0=o[k]; pr=max(l0*a0,l*al); na=max(a0,al); o[k]=(min(255,pr//na),na)
            else: o[k]=(l,al)
        return o
    def shift(p,dx,dy): return {(x+dx,y+dy):v for (x,y),v in p.items()}
    def flip(p):
        _,y0,_,y1=bbox(lum(p)); return {(x,y0+y1-y):v for (x,y),v in p.items()}
    base={}
    def G_(ch): 
        if ch not in base: base[ch]=grab(ci(ch))
        return base[ch]
    new={}
    circU,_=accent('Ê'); circL,_=accent('ê'); acU,_=accent('É')
    italic=abs(topc(G_('l')[0])[0]-(lambda L:(bbox(L)[0]+bbox(L)[2])/2)({k for k in lum(G_('l')[0]) if k[1]>bbox(lum(G_('l')[0]))[3]-6}))>1.5
    def put(src,acc,refacc,refbase):
        p,ad=G_(src); d=topc(p)[0]-topc(G_(refbase)[0])[0]
        return comb(p,shift(acc,round(d),0)),ad
    for c in 'CDENRSTZ': new[{'C':'Č','D':'Ď','E':'Ě','N':'Ň','R':'Ř','S':'Š','T':'Ť','Z':'Ž'}[c]]=put(c,flip(circU),None,'E')
    for c in 'cenrsz': new[{'c':'č','e':'ě','n':'ň','r':'ř','s':'š','z':'ž'}[c]]=put(c,flip(circL),None,'e')
    if not any(G[ci('Ý')]): new['Ý']=put('Y',acU,None,'E')
    # ring, drawn with the outline / shadow style measured from the font itself
    soft=any(0<v[0]*v[1]//255<60 and v[1]>60 for v in G_('o')[0].values())
    def ring(cx,cy,R=3.7,r=1.6):
        L={}
        for y in range(int(cy-8),int(cy+9)):
            for x in range(int(cx-8),int(cx+9)):
                n=sum(r<=math.hypot(x+(i+.5)/6-cx-.5,y+(j+.5)/6-cy-.5)<=R for i in range(6) for j in range(6)); 
                if n: L[(x,y)]=255*n//36
        o={}
        for y in range(int(cy-9),int(cy+10)):
            for x in range(int(cx-9),int(cx+10)):
                l=L.get((x,y),0); a=l
                if garamond: a=max(a,L.get((x-1,y-1),0))
                else:
                    for i in range(-2,3):
                        for j in range(-2,3):
                            dd=math.hypot(i,j); a=max(a,int(L.get((x+i,y+j),0)*(1 if dd==0 else .62 if dd<1.1 else .45 if dd<1.5 else .16 if dd<2.1 else 0)))
                if a: o[(x,y)]=(min(255,l*255//a),a)
        return o
    garamond=struct.unpack_from('>I',tab,0x1c)[0]==0x26
    if garamond: new['ý']=put('y',accent('é')[0],None,'e')
    for c,z,ref,rb in(('U','Ů',acU,'E'),('u','ů',circL,'e')):
        p,ad=G_(c); x,y=topc(p); b=bbox(lum(ref)); cy=b[3]-3.0+ (0.5 if c=='u' else .3)
        off=(topc(ref,1)[0]-topc(G_(rb)[0])[0]) if italic else 0
        new[z]=(comb(p,ring(round(x+off),cy)),ad)
    # d' t' : apostrophe after the stem
    ap,_=G_("'"); ab=bbox(lum(ap))
    for c,z in(('d','ď'),('t','ť')):
        p,ad=G_(c); L=lum(p); y0=bbox(L)[1]; yt=y0 if c=='d' else bbox(lum(G_('d')[0]))[1]
        right=max(a for a,b in L if b<=yt+(ab[3]-ab[1])+1) if any(b<=yt+8 for a,b in L) else bbox(L)[2]-2
        if c=='t': right=max([a for a,b in L if b<=yt+(ab[3]-ab[1])+1] or [bbox(L)[2]-4])
        q=shift(ap,right+2-ab[0],yt-ab[1]); new[z]=(comb(p,q),max(ad,bbox(lum(q))[2]+ (2 if garamond else 1) - (0)))
        new[z]=(new[z][0],ad+ (4 if c=='d' else 3))
    for ch in PRESUN:
        if ch not in new: new[ch]=G_(ch)
    # assemble the full set
    cells={}
    dropped={ci(c) for c in DROP+''.join(c for c in PRESUN if c not in CZ1250)}
    for k in range(224):
        if any(G[k]) and k not in dropped: 
            x,y,w,h,xo,yo,ad=G[k]; cells[k]=('old',grab(k)[0],xo,yo,w,h,ad)
    for ch,(p,ad) in new.items():
        x0,y0,x1,y1=bbox(p); cells[kod(ch)-32]=('new',p,x0,y0,x1-x0+1,y1-y0+1,ad)
    # shelf packing
    order=sorted(cells,key=lambda k:(-cells[k][5],-cells[k][4])); out=bytearray(W*H*4); x=y=1; sh=0; pos={}
    for k in order:
        _,p,xo,yo,w,h,ad=cells[k]
        if x+w+1>W: x=1; y+=sh+1; sh=0
        if y+h>H-0: raise SystemExit('atlas overflow at %d of %d'%(order.index(k),len(order)))
        pos[k]=(x,y); sh=max(sh,h)
        for (px,py),(l,a) in p.items():
            i,j=px-xo,py-yo
            if 0<=i<w and 0<=j<h:
                q=((y+j)*W+x+i)*4; out[q]=out[q+1]=out[q+2]=l; out[q+3]=a
        x+=w+1
    t=bytearray(tab)
    for k in range(224):
        if k in cells: _,_,xo,yo,w,h,ad=cells[k]; g=(*pos[k],w,h,xo,yo,ad)
        else: g=(0,)*7
        struct.pack_into('>7i',t,0x38+28*k,*g); struct.pack_into('>4f',t,0x38+6272+16*k,g[0],g[1],g[0]+g[2],g[1]+g[3])
    return bytes(t),out
def enc(px,w,h):
    o=bytearray()
    for by in range(0,h,4):
        for bx in range(0,w,4):
            A=[];L=[]
            for k in range(16):
                q=((by+k//4)*w+bx+k%4)*4; A.append(px[q+3]); L.append(px[q])
            a0,a1=max(A),min(A)
            if a0==a1: ab=0
            else:
                lv=[a0,a1]+[((7-i)*a0+i*a1)//7 for i in range(1,7)]; ab=0
                for k,a in enumerate(A): ab|=min(range(8),key=lambda i:abs(lv[i]-a))<<3*k
            vis=[l for l,a in zip(L,A) if a>8] or [0]; hi,lo=max(vis),min(vis)
            f=lambda v:(v*31+127)//255<<11|(v*63+127)//255<<5|(v*31+127)//255
            c0,c1=f(hi),f(lo); ci_=0
            if c0!=c1:
                lv=[hi,lo,(2*hi+lo)//3,(hi+2*lo)//3]
                for k,l in enumerate(L): ci_|=min(range(4),key=lambda i:abs(lv[i]-l))<<2*k
            o+=bytes((a0,a1))+ab.to_bytes(6,'little')+struct.pack('<HHI',c0,c1,ci_)
    return bytes(o)
def half(px,w,h):
    o=bytearray(w*h)
    for y in range(0,h,2):
        for x in range(0,w,2):
            Q=[((y+j)*w+x+i)*4 for j in(0,1) for i in(0,1)]; a=sum(px[q+3] for q in Q); l=sum(px[q]*px[q+3] for q in Q)//a if a else 0
            q=(y//2*(w//2)+x//2)*4; o[q]=o[q+1]=o[q+2]=min(255,l); o[q+3]=a//4
    return o
def pack(orig,px):
    g=bytearray(orig); w,h=W,H
    for off,pitch in((0,128),(0x20000,64),(0x28000,32),(0x2c000,32)):
        n=min(len(g)-off,0x20000 if off==0 else 0x8000 if off==0x20000 else 0x4000)
        g[off:off+n]=tex.tile(enc(px,w,h),g[off:off+n],w//4,h//4,pitch); px=half(px,w,h); w//=2;h//=2
    return bytes(g)
# soubor hry, sekce a posun tabulky znaků, sekce a posun textury
FONTS=[('sp/global.cod',1,0xf7a78,1,0x18a000),('sp/global.cod',1,0xfa130,1,0x58c000),
 ('mp/global.cod',1,0xd1ad0,1,0x19e000),('mp/global.cod',1,0xd4188,1,0x576000),
 ('sp/frontend.cod',1,0x10990,5,0x2b6000),('mp/fend.cod',1,0x26d8,3,0x206000)]
TAB,TEX=0x26b8,0x34000
def cesky(tab,tx):
    t,px=build(tab,tx); return t,pack(tx,px)
