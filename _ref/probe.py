import hashlib,random,sys
sys.stdout.reconfigure(encoding='utf-8')
N=624;M=397
def init_genrand(s):
    mt=[0]*N; mt[0]=s&0xffffffff
    for i in range(1,N):
        mt[i]=(1812433253*(mt[i-1]^(mt[i-1]>>30))+i)&0xffffffff
    return mt,0
def init_by_array(key):
    mt=[0]*N; mt[0]=0x80000000
    for i in range(1,N):
        mt[i]=(1812433253*(mt[i-1]^(mt[i-1]>>30))+i)&0xffffffff
    i=1;j=0;k=max(N,len(key))
    for _ in range(k):
        mt[i]=((mt[i]^((mt[i-1]^(mt[i-1]>>30))*1664525))+key[j]+j)&0xffffffff
        i+=1;j+=1
        if i>=N: mt[0]=mt[N-1];i=1
        if j>=len(key): j=0
    for _ in range(N-1):
        mt[i]=((mt[i]^((mt[i-1]^(mt[i-1]>>30))*1566083941))-i)&0xffffffff
        i+=1
        if i>=N: mt[0]=mt[N-1];i=1
    mt[0]=0x80000000
    return mt,0
def gen(mt,idx):
    if idx>=N:
        for kk in range(N-M):
            y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff)
            mt[kk]=mt[kk+M]^(y>>1)^(0x9908b0df if y&1 else 0)
        for kk in range(N-M,N-1):
            y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff)
            mt[kk]=mt[kk+(M-N)]^(y>>1)^(0x9908b0df if y&1 else 0)
        y=(mt[N-1]&0x80000000)|(mt[0]&0x7fffffff)
        mt[N-1]=mt[M-1]^(y>>1)^(0x9908b0df if y&1 else 0)
        idx=0
    y=mt[idx];idx+=1
    y^=y>>11;y^=(y<<7)&0x9d2c5680;y^=(y<<15)&0xefc60000;y^=y>>18
    return y&0xffffffff,idx
def first5(mt,idx):
    o=[]
    for _ in range(5):
        v,idx=gen(mt,idx);o.append(v)
    return o
# 1) small int seed
print('PY Random(42)      ',[random.Random(42).getrandbits(32) for _ in range(1)], random.Random(42).getrandbits(32))
r=random.Random(42); print('PY 42 g32',[r.getrandbits(32) for _ in range(5)])
mt,idx=init_genrand(42); print('GENRAND 42',first5(mt,idx))
mt,idx=init_by_array([42]); print('BYARR [42]',first5(mt,idx))
# 2) str seed candidates
s='dig6.1/2026-12-14'
b=s.encode()
n=int.from_bytes(b+hashlib.sha512(b).digest(),'big')
nb=n.bit_length()
cands={}
w_le=[(n>>(32*i))&0xffffffff for i in range((nb+31)//32)]
cands['le_words']=w_le
cands['be_words']=list(reversed(w_le))
# byte-aligned little endian bytes -> words
raw=n.to_bytes((nb+7)//8,'little')
cands['le_bytes']=[int.from_bytes(raw[i:i+4],'little') for i in range(0,len(raw),4)]
raw2=n.to_bytes((nb+7)//8,'big')
cands['be_bytes']=[int.from_bytes(raw2[i:i+4],'big') for i in range(0,len(raw2),4)]
r=random.Random(s); print('PY str  ',[r.getrandbits(32) for _ in range(5)])
for name,key in cands.items():
    mt,idx=init_by_array(key); print(name,first5(mt,idx))
# 3) also try: seed = sha512 digest only
d=hashlib.sha512(b).digest()
mt,idx=init_by_array([int.from_bytes(d[i:i+4],'big') for i in range(0,64,4)]); print('sha512only',first5(mt,idx))
