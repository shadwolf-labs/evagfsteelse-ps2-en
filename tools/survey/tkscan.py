import sys,struct,re,collections
iso=sys.argv[1]; base=1841*2048; f=open(iso,'rb'); f.seek(base+4); n=struct.unpack('<I',f.read(4))[0]; t=f.read(8*n)
def lzss(d,size):
    win=bytearray(b'\0'*4096); r=0xFEE; out=bytearray(); i=0
    while len(out)<size and i<len(d):
        fl=d[i]; i+=1
        for b in range(8):
            if len(out)>=size or i>=len(d): break
            if fl&(1<<b):
                c=d[i]; i+=1; out.append(c); win[r]=c; r=(r+1)&0xfff
            else:
                if i+1>=len(d): break
                p=d[i]|((d[i+1]&0xf0)<<4); l=(d[i+1]&0xf)+3; i+=2
                for k in range(l):
                    c=win[(p+k)&0xfff]; out.append(c); win[r]=c; r=(r+1)&0xfff
    return bytes(out)
jp=re.compile(rb'[\x81-\x9f\xe0-\xef][\x40-\xfc]')
kinds=collections.Counter(); textchars=0; textfiles=0; sizes=0; samples=[]
for i in range(n):
    o,s=struct.unpack('<II',t[i*8:i*8+8])
    if s<8: continue
    f.seek(base+o); d=f.read(s)
    if d[:2]==b'\r\n' or d[:1]==b'%' or d[:1]==b';':
        txt=d; kind='plain'
    else:
        usz=struct.unpack('<I',d[:4])[0]
        if 0<usz<20*s and usz<8<<20:
            try: txt=lzss(d[4:],usz); kind='lz'
            except Exception: kind='?'; txt=b''
        else: kind='raw'; txt=b''
    head=txt[:2]
    if txt[:2]==b'BM': kind+='-bmp'
    elif txt and txt.count(b'\n')>5 and len(jp.findall(txt))>20:
        kind+='-text'; textfiles+=1; sizes+=len(txt)
        # dialogue chars: lines not starting ; % 
        for l in txt.split(b'\n'):
            l=l.strip()
            if not l or l[:1] in b';%/': continue
            textchars+=len(jp.findall(l.split(b';')[0]))
        if len(samples)<6: samples.append((i,txt[:0]))
    kinds[kind]+=1
print(kinds.most_common()); print('text files',textfiles,'bytes',sizes,'dialogue-ish jp chars',textchars)
