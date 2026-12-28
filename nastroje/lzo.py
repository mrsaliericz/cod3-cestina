def dec(s,i=0,end=None):
    o=bytearray(); n=end or len(s); st=0
    t=s[i]
    if t>17:
        i+=1; l=t-17; o+=s[i:i+l]; i+=l; st=l if l<4 else 4
    while True:
        t=s[i]; i+=1
        if t<16:
            if st==0:
                l=t
                if l==0:
                    while s[i]==0: l+=255; i+=1
                    l+=15+s[i]; i+=1
                l+=3; o+=s[i:i+l]; i+=l; st=4; continue
            e=t&3
            if st==4: d=2049+(t>>2)+(s[i]<<2); l=3
            else: d=1+(t>>2)+(s[i]<<2); l=2
            i+=1
        elif t<32:
            l=t&7
            if l==0:
                while s[i]==0: l+=255; i+=1
                l+=7+s[i]; i+=1
            l+=2; v=s[i]|s[i+1]<<8; i+=2; e=v&3
            d=16384+((t&8)<<11)+(v>>2)
            if d==16384: return bytes(o),i
        elif t<64:
            l=t&31
            if l==0:
                while s[i]==0: l+=255; i+=1
                l+=31+s[i]; i+=1
            l+=2; v=s[i]|s[i+1]<<8; i+=2; d=1+(v>>2); e=v&3
        else:
            l=(t>>5)+1; d=1+((t>>2)&7)+(s[i]<<3); i+=1; e=t&3
        p=len(o)-d
        if p<0: raise ValueError('bad dist')
        if d>=l: o+=o[p:p+l]
        else: o+=(bytes(o[p:])*(l//d+1))[:l]
        if e: o+=s[i:i+e]; i+=e
        st=e
