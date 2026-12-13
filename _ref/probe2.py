import hashlib,random,sys,inspect
sys.stdout.reconfigure(encoding='utf-8')
N=624;M=397
def init_genrand(s):
    mt=[0]*N; mt[0]=s&0xffffffff
    for i in range(1,N):
        mt[i]=(1812433253*(mt[i-1]^(mt[i-1]>>30))+i)&0xffffffff
    return mt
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
    return mt
print('sanity: genrand(5489) first mt words', init_genrand(5489)[:3])
st=random.Random(42).getstate()[1]
print('PY state(42)[:6]', list(st[:6]))
print('genrand(42)[:6] ', init_genrand(42)[:6])
print('byarr[42][:6]   ', init_by_array([42])[:6])
print('byarr[42,0][:6] ', init_by_array([42,0])[:6])
print('byarr[0,42][:6] ', init_by_array([0,42])[:6])
print('byarr[42,42][:6]', init_by_array([42,42])[:6])
# does state(42) match genrand? if not, find which
print()
# str seed state
s='dig6.1/2026-12-14'
b=s.encode()
n=int.from_bytes(b+hashlib.sha512(b).digest(),'big')
nb=n.bit_length(); nw=(nb+31)//32
st2=list(random.Random(s).getstate()[1])
print('PY state(str)[:6]', st2[:6])
cands={}
w_le=[(n>>(32*i))&0xffffffff for i in range(nw)]
cands['le_words']=w_le
cands['be_words']=list(reversed(w_le))
for nm,k in cands.items():
    print(nm,'match?', list(init_by_array(k)[:6])==st2[:6])
