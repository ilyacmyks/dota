import hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
N=624;M=397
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
def gb32(mt,idx):
    v,idx=gen(mt,idx);return v,idx
def seeds_words(s,order):
    b=s.encode('utf-8'); n=int.from_bytes(b+hashlib.sha512(b).digest(),'big')
    nb=n.bit_length(); nw=(nb+31)//32
    w=[(n>>(32*i))&0xffffffff for i in range(nw)]
    return w if order=='le' else list(reversed(w))
for order in ('le','be'):
    mt,idx=init_by_array(seeds_words('dig6.1/2026-12-14',order))
    out=[]
    for _ in range(5):
        v,idx=gb32(mt,idx);out.append(v)
    print(order,out)
print('PY  ',[2619816428, 309108363, 328799506, 1667863482, 2261902309])
