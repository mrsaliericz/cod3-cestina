import struct
def tiled(x,y,w,bpb=16):
    lg=4 if bpb==16 else 3
    aw=(w+31)&~31
    mac=((x>>5)+(y>>5)*(aw>>5))<<(lg+7)
    mic=((x&7)+((y&6)<<2))<<lg
    off=mac+((mic&~15)<<1)+(mic&15)+((y&8)<<(3+lg))+((y&1)<<4)
    return (((off&~511)<<3)+((off&448)<<2)+(off&63)+((y&16)<<7)+(((((y&8)>>2)+(x>>3))&3)<<6))
def sw(b): 
    a=bytearray(b); a[0::2],a[1::2]=b[1::2],b[0::2]; return bytes(a)
def untile(g,bw,bh,pitch=None):
    o=bytearray(bw*bh*16)
    for y in range(bh):
        for x in range(bw):
            t=tiled(x,y,pitch or bw); o[(y*bw+x)*16:(y*bw+x)*16+16]=g[t:t+16]
    return sw(o)
def tile(l,g,bw,bh,pitch=None):
    l=sw(l); g=bytearray(g)
    for y in range(bh):
        for x in range(bw):
            t=tiled(x,y,pitch or bw); g[t:t+16]=l[(y*bw+x)*16:(y*bw+x)*16+16]
    return bytes(g)
def dds(l,w,h):
    return b'DDS '+struct.pack('<7I44x',124,0x81007,h,w,w*h,0,1)+struct.pack('<2I4s5I',32,4,b'DXT5',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+l
import zlib
def png(path,w,h,rgb,ch=3):
    c=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    raw=b''.join(b'\0'+bytes(rgb[y*w*ch:(y+1)*w*ch]) for y in range(h))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>2I5B',w,h,8,{1:0,3:2,4:6}[ch],0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))
def dxt5(l,w,h):
    o=bytearray(w*h*4); e=lambda c:((c>>11)*255//31,(c>>5&63)*255//63,(c&31)*255//31)
    for by in range(h//4):
        for bx in range(w//4):
            p=(by*(w//4)+bx)*16; a0,a1=l[p],l[p+1]; ab=int.from_bytes(l[p+2:p+8],'little')
            A=[a0,a1]+([((7-i)*a0+i*a1)//7 for i in range(1,7)] if a0>a1 else [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255])
            c0,c1,ci=struct.unpack_from('<HHI',l,p+8); x,y=e(c0),e(c1); C=[x,y,tuple((2*i+j)//3 for i,j in zip(x,y)),tuple((i+2*j)//3 for i,j in zip(x,y))]
            for k in range(16):
                q=((by*4+k//4)*w+bx*4+k%4)*4; o[q:q+3]=bytes(C[ci>>2*k&3]); o[q+3]=A[ab>>3*k&7]
    return o
