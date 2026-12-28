import struct
U=lambda b,o:struct.unpack_from('>I',b,o)[0]
def info(b):
    m,n,te=U(b,8),U(b,16),U(b,24); return m,n,te,31-U(b,te+8),0x1c+m*8
def load(b):
    m,n,te,S,po=info(b); M=(1<<S)-1; out=[]
    for k in range(n):
        r=po+4*k+(U(b,po+4*k)&M); d=U(b,r+8)&M
        if d>>(S-1): d-=1<<S
        s=r+8+d; out.append((U(b,r),b[s:b.index(b'\0',s)]))
    return out
def build(b,strings):
    """b = original bank; strings = one bytes object per index"""
    m,n,te,S,po=info(b); M=(1<<S)-1; old=load(b); assert len(strings)==n
    o=bytearray(b[:po+4*n]); seen={}
    for k,s in enumerate(strings):
        r=len(o); struct.pack_into('>I',o,po+4*k,(U(b,po+4*k)&~M&0xffffffff)|(r-po-4*k))
        if s in seen: o+=struct.pack('>3I',old[k][0],0,(seen[s]-r-8)&0xffffffff if k==n-1 else 12<<S|((seen[s]-r-8)&M))
        else:
            p=s+b'\0'; p+=b'\0'*(-len(p)%4); z=12+len(p); assert z>>(32-S)==0,(z,s)
            o+=struct.pack('>3I',old[k][0],0,0x80000004 if k==n-1 else z<<S|4)+p; seen[s]=r+12
    t=len(o); T=bytearray(b[te:]); struct.pack_into('>I',T,4,t+8); struct.pack_into('>I',o,24,t)
    return bytes(o+T)
