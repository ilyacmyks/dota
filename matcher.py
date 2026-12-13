"""Resolve against the whole category BEFORE checking whether an answer scores."""
from collections import defaultdict
from functools import lru_cache
import re,unicodedata

EN="qwertyuiop[]asdfghjkl;'zxcvbnm,."
RU='йцукенгшщзхъфывапролджэячсмитьбю'
LAYOUT=str.maketrans(EN+RU,RU+EN)
LOOKALIKE=str.maketrans('асеорухкмтвн','aceopyxkmtbh')

def norm(s):
    return re.sub('[^a-zа-я0-9]','',unicodedata.normalize('NFKC',s).lower().replace('ё','е'))

def distance(a,b,cap):
    """Banded optimal string alignment: adjacent transpositions cost one."""
    m,n=len(a),len(b)
    if abs(m-n)>cap:return cap+1
    if a==b:return 0
    if cap==1:
        if n<m:a,b,m,n=b,a,n,m
        i=next((j for j in range(m) if a[j]!=b[j]),m)
        if m!=n:return 1 if a[i:]==b[i+1:] else 2
        return 1 if (a[i+1:]==b[i+1:] or (a[i:i+2]==b[i:i+2][::-1] and a[i+2:]==b[i+2:])) else 2
    prev=list(range(n+1));older=None
    for i,ch in enumerate(a,1):
        row=[i]+[cap+1]*n
        for j in range(max(1,i-cap),min(n,i+cap)+1):
            row[j]=min(prev[j]+1,row[j-1]+1,prev[j-1]+(ch!=b[j-1]))
            if i>1 and j>1 and ch==b[j-2] and a[i-2]==b[j-1]:
                row[j]=min(row[j],older[j-2]+1)
        if min(row)>cap:return cap+1
        older,prev=prev,row
    return prev[n]

class Matcher:
    def __init__(self,questions,answers):
        self.index=defaultdict(lambda:defaultdict(set));self.canonical=defaultdict(dict)
        self.words=defaultdict(lambda:defaultdict(list))
        for q in questions:
            domain=q['domain'];q['valid']=frozenset(q['a'])
            for key in q['a']:
                name,aliases=answers[key];word=norm(name)
                self.canonical[domain][word]=key
                for w in [word,*aliases.split()]:
                    if norm(w):self.index[domain][norm(w)].add(key)
        for domain,words in self.index.items():
            for w,keys in words.items():
                if len(w)>=4 and w.isalpha():self.words[domain][len(w)].append((w,keys))

    @lru_cache(maxsize=4096)
    def nearest(self,domain,s):
        n=len(s)
        if n<3 or not s.isalpha():return None
        if s in {'спирит','спириты','дух','сила','банан','герой','карта','мана','предмет','команда','башня','руна','пример','тест','ответ','герои','banana','test','none','lane','hook','rank','mana','hero','item','shadow','spirit','phantom','dark','king','team','light','storm','blade','boots','ward','staff','ring','ball','bolt','spell','fire','gold','skill','carry','support','dota','game','mage','sword','dragon','ancient','damage','range','ranged','melee','blink','shield','water','blood','magic','black','attack','tower','speed','strike','earth','demon','void','blade','power','all','пила','духи','крипы'}:return None
        if n>=5:
            starts={k for size,words in self.words[domain].items() if size>n for word,keys in words if word.startswith(s) for k in keys}
            if len(starts)>1:return None
        if n==3:
            swaps={s[1]+s[0]+s[2],s[0]+s[2]+s[1]}
            found={self.canonical[domain][w] for w in swaps if w in self.canonical[domain]}
            return next(iter(found)) if len(found)==1 else None
        limit=1 if n<7 else 2
        best=10;winners=set()
        for size,entries in self.words[domain].items():
            # Truncations must retain at least half the word, and enough letters to be meaningful.
            partial=n>=5 and n<size<=2*n
            if not partial and abs(n-size)>limit:continue
            for word,ids in entries:
                if ('a'<=s[0]<='z')!=('a'<=word[0]<='z'):continue
                score=10
                if abs(n-size)<=limit:
                    d=distance(s,word,limit)
                    if d<=limit:
                        if n==4 and word not in self.canonical[domain] and (s[0]!=word[0] or len(word)<5 and sorted(s)!=sorted(word)):continue
                        score=2*d
                if partial and word.startswith(s):score=min(score,2)
                elif partial and n>=6 and word[0]==s[0] and sorted(word[:n])==sorted(s) and distance(s,word[:n],1)==1:score=min(score,4)
                if score<best:best=score;winners=set(ids)
                elif score==best and score<10:winners.update(ids)
        return next(iter(winners)) if len(winners)==1 else None

    def __call__(self,q,txt):
        domain=q['domain'];valid=q['valid'];raw=txt.strip().lower();v=norm(raw)
        variants=[v,norm(raw.translate(LAYOUT))]
        if re.search('[a-z]',v) and re.search('[а-я]',v):
            variants.extend((v.translate(LOOKALIKE),v.translate({v:k for k,v in LOOKALIKE.items()})))
        def clean(s):
            if domain=='world' and 'рун' in q['t']:return s.removeprefix('руна').removeprefix('rune').removesuffix('rune').removesuffix('руна')
            if domain=='position':return s.removeprefix('позиция').removesuffix('позиция')
            if domain=='world' and s.startswith('руна'):return s[4:]
            return s
        candidates=list(dict.fromkeys(clean(w) for w in variants if w))
        for word in candidates:
            if word in self.canonical[domain]:
                k=self.canonical[domain][word];return k if k in valid else None
            keys=self.index[domain].get(word)
            if keys:
                possible=keys & valid
                return next(iter(possible)) if len(possible)==1 else None
        if not candidates or domain in ('color','position'):return None
        if q.get('g')=='web' and domain=='fact' and any(ch.isdigit() for ch in candidates[0]):return None
        k=self.nearest(domain,candidates[0]);return k if k in valid else None
