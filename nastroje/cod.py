"""KAPF (.cod) repacker: replaces section payloads, relocates blocks, keeps everything else byte-identical"""
import struct
from . import lzo
class Cod:
    def __init__(s,path):
        b=s.b=open(path,'rb').read(); s.hdr=None; s.desc=[]
        n,=struct.unpack_from('<H',b,0x3c); so,=struct.unpack_from('<I',b,0x40)
        s.main=[so+32*k for k in range(n)]; s.desc+=s.main
        s.str=None
        for l in range(struct.unpack_from('<I',b,12)[0]-1):
            o=0x48+l*24; nm=b[o:o+12].split(b'\0')[0]; c,=struct.unpack_from('<H',b,o+12); d,i=struct.unpack_from('<2I',b,o+16); 
            assert nm.isalnum() and c==1,(path,nm,c); s.desc.append(d)
            if nm==b'STRING': s.str=(d,i)
        bl=lambda d: struct.unpack_from('<H',b,d+2)[0]
        s.st={d:bl(d) for d in s.desc}; starts=sorted(set(s.st.values())); s.hdr=starts[0]
        assert len(starts)==len(s.desc)
        end=len(b)>>16; s.data={d:b[s.st[d]<<16:([x for x in starts if x>s.st[d]]+[end])[0]<<16] for d in s.desc}
        s.new={}
    def raw(s,k):
        d=s.main[k]; us,=struct.unpack_from('<I',s.b,d+4); r=s.data[d]
        if r[:4]!=b'NCH\0': return bytearray(r[:us])
        o=bytearray(); p=0
        while len(o)<us: z,=struct.unpack_from('>I',r,p+4); o+=lzo.dec(r[p+32:p+32+z])[0]; p+=0x80000
        assert len(o)==us; return o
    def set(s,k,data): s.new[s.main[k]]=bytes(data)
    def setstr(s,data): s.new[s.str[0]]=bytes(data)
    def getstr(s): us,=struct.unpack_from('<I',s.b,s.str[0]+4); return s.data[s.str[0]][:us]
    def save(s,path):
        h=bytearray(s.b[:s.hdr<<16]); body=[]; blk=s.hdr
        for d in sorted(s.desc,key=lambda d:s.st[d]):
            x=s.data[d]
            if d in s.new:
                x=s.new[d]; us,cap=struct.unpack_from('<2I',h,d+4)
                if cap==us or d==s.str[0]: struct.pack_into('<I',h,d+8,len(x))
                struct.pack_into('<I',h,d+4,len(x)); struct.pack_into('<I',h,d+16,0)  # 0 = stored uncompressed
                if d==s.str[0]: struct.pack_into('<I',h,s.str[1]+8,len(x))
                x+=bytes(-len(x)%65536)
            struct.pack_into('<H',h,d+2,blk); assert len(x)%65536==0; blk+=len(x)>>16; body.append(x)
        assert blk<65536
        out=bytes(h)+b''.join(body); open(path,'wb').write(out); return out
