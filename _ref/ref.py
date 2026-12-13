import io,json,random,hashlib,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
def words(s):
    b=s.encode('utf-8'); d=hashlib.sha512(b).digest()
    n=int.from_bytes(b+d,'big')
    nb=n.bit_length(); nw=(nb+31)//32
    ws=[(n>>(32*i))&0xffffffff for i in range(nw)]
    return len(b)+64,nw,ws
for s in ['dig6.1/2026-12-14','dotadig.v4.2026-12-13','dotadig.v5.web.TWabc12345','dig6.1/T00112233']:
    nw_total,nb,w=words(s)
    print('SEED',s,'bytes',nw_total,'words',nb)
    print(' WORDS',w)
    r=random.Random(s)
    print(' GB32',[r.getrandbits(32) for _ in range(5)])
    r=random.Random(s)
    print(' RAND',[r.random() for _ in range(5)])
