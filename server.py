from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json,re,secrets,sqlite3,random,time,math,os,datetime,collections,contextlib,mimetypes
Q,D=json.load(open('data.json'));DB=os.getenv('GAME_DB','scores.db')
from matcher import Matcher, norm
match=Matcher(Q,D)
for q in Q:
 n=len(q['a']);p=[(j+1)**(-.96) for j in range(n)];q['prior']={k:w/sum(p) for k,w in zip(q['a'],p)}
def day():return datetime.datetime.now(datetime.timezone.utc).date().isoformat()
pools=collections.defaultdict(list)
for j,x in enumerate(Q):pools[x['g']].append(j)
topics=collections.defaultdict(list)
for i in pools['web']:topics[Q[i]['topic']].append(i)
def legacy_pack(seed):
 if seed.startswith('TW'):
  # A different round for each topic, with a random seventh of eight themes.
  rng=random.Random('dotadig.v5.web.'+seed)
  return [rng.choice(topics[k]) for k in rng.sample(list(topics),7)]
 rng=random.Random('dotadig.v4.'+seed)
 # Always start with a broad hero question. At most one narrow spell round.
 first=5 if seed.startswith('TR') else rng.choice(pools['hero'][:6] if rng.random()<0.55 else pools['hero'][6:])
 groups=['shop','theme','build',rng.choice(['stat','name']),rng.choice(['arsenal','spell']),rng.choice(['world','pro'])]
 rng.shuffle(groups); picked=[first]
 for group in groups:
  options=pools[group]
  # Avoid a direct subset of the opening question when another option exists.
  if group in ('theme','stat','name'):
   options=[j for j in options if not Q[j]['valid']<=Q[first]['valid']] or options
  picked.append(rng.choice(options))
 return picked
# The daily set is shared; retain the original sequence for the upgrade day.
# Other modes draw without replacement, per browser, in one DB transaction.
def category(j):return Q[j].get('topic') or Q[j]['g']
banks={False:[i for i,q in enumerate(Q) if q['g']!='web'],True:list(pools['web'])}
def draw(seed,remaining=None,previous=()):
 rng=random.Random('dig6.1/'+seed);bank=banks[seed.startswith('TW')]
 left=list(bank if remaining is None else remaining);rng.shuffle(left)
 out=[];counts=collections.Counter();prev=category(previous[-1]) if previous else None
 for index in range(7):
  if not left:
   left=bank.copy();rng.shuffle(left)
  choices=[i for i in left if i not in out and i not in previous]
  if not choices:choices=[i for i in left if i not in out]
  if index==0 and seed.startswith('TR'):
   # Dedicated demo link only. Don't reset the normal question cycle.
   j=5
  else:
   distinct=[i for i in choices if category(i)!=prev and counts[category(i)]<2]
   j=(distinct or [i for i in choices if category(i)!=prev] or choices)[0]
  if j in left:left.remove(j)
  out.append(j);prev=category(j);counts[prev]+=1
 return out,left

def pack(seed):
 if not seed.startswith('T') and seed<='2026-12-13':return legacy_pack(seed)
 return draw(seed)[0]

def issue(db,uid,code,ts):
 if not code.startswith('T'):return pack(code)
 if code.startswith('TR'):return pack(code)
 mode=int(code.startswith('TW'))
 row=db.execute('SELECT remaining,last_ids FROM decks WHERE who=? AND mode=?',(uid,mode)).fetchone()
 remaining,previous=map(json.loads,row) if row else (None,[])
 ids,remaining=draw(code,remaining,previous)
 db.execute('INSERT OR REPLACE INTO decks VALUES(?,?,?,?,?)',(uid,mode,json.dumps(remaining),json.dumps(ids),ts))
 return ids

def init():
 with contextlib.closing(sqlite3.connect(DB)) as db:
  db.executescript('''PRAGMA journal_mode=WAL;
  CREATE TABLE IF NOT EXISTS decks(who TEXT,mode INTEGER,remaining TEXT,last_ids TEXT,updated REAL,PRIMARY KEY(who,mode));
  CREATE TABLE IF NOT EXISTS draws(who TEXT,code TEXT,ids TEXT,PRIMARY KEY(who,code));
  CREATE TABLE IF NOT EXISTS votes (q INTEGER, choice TEXT, n INTEGER NOT NULL, PRIMARY KEY(q,choice));
  CREATE TABLE IF NOT EXISTS games (who TEXT, code TEXT, pos INTEGER, until REAL, result TEXT, PRIMARY KEY(who,code));''')
def run(p):
 uid=p['user'];assert re.fullmatch('[0-9a-f]{32}',uid)
 code=p['code'];action=p['cmd']; daily=code==day();assert daily or re.fullmatch('T[RW]?[0-9a-f]{8}',code) or (datetime.date.today()-datetime.timedelta(days=1)).isoformat()==code
 ts=time.time()
 with contextlib.closing(sqlite3.connect(DB,timeout=10)) as db,db:
  db.execute('BEGIN IMMEDIATE'); row=db.execute('SELECT pos,until,result FROM games WHERE who=? AND code=?',(uid,code)).fetchone()
  if row is None:
   assert action=='start' and (daily or code.startswith('T'))
   idx,until,hist=0,ts+30,[]
   ids=issue(db,uid,code,ts)
   db.execute('INSERT INTO draws VALUES(?,?,?)',(uid,code,json.dumps(ids)))
   if random.randrange(40)==0:
    db.execute('DELETE FROM games WHERE until<?',(ts-3*86400,))
    db.execute('DELETE FROM draws WHERE NOT EXISTS (SELECT 1 FROM games g WHERE g.who=draws.who AND g.code=draws.code) AND NOT (who=? AND code=?)',(uid,code))
    db.execute('DELETE FROM decks WHERE updated<?',(ts-30*86400,))
  else:
   idx,until,hist=row[0],row[1],json.loads(row[2])
   stored=db.execute('SELECT ids FROM draws WHERE who=? AND code=?',(uid,code)).fetchone()
   ids=json.loads(stored[0]) if stored else legacy_pack(code)
  if action=='next' and idx==p.get('pos') and len(hist)>idx and idx<6:idx+=1;until=ts+30
  qi=ids[idx];q=Q[qi];live=idx==len(hist)
  if live and ((action=='guess' and idx==p.get('pos')) or ts>until+1.2):
   txt=p.get('text','').strip()[:70] if idx==p.get('pos') else ''; expired=ts>until+1.2 or bool(p.get('expired'));boost=bool(p.get('boost')) and not expired and bool(txt) and not any(x['boost'] for x in hist)
   k=match(q,txt) if not expired else None; counts=dict(db.execute('SELECT choice,n FROM votes WHERE q=?',(qi,)));n=sum(counts.values());freq=counts.get(k,0);tier=points=0
   if k:
    prior=max(0,40-n);ratio=(freq+prior*q['prior'][k])/(n+prior)*len(q['a']);tier=1+sum(ratio<t for t in [1.45,.95,.66,.51]);points=tier*10*(2 if boost else 1)
    if q['g']=='web':tier=5;points=50*(2 if boost else 1)
    if not code.startswith('T'):db.execute('INSERT INTO votes VALUES(?,?,1) ON CONFLICT(q,choice) DO UPDATE SET n=n+1',(qi,k))
   hist.append(dict(t=q['t'],text=txt,name=D[k][0] if k else '',points=points,boost=boost,tier=tier,total=n,count=freq,why=('' if k else 'Время вышло' if expired else 'Ответ не засчитан' if txt else 'Пропуск'),validCount=len(q['valid'])))
   if q['g']=='web':hist[-1].update(correct=D[q['a'][0]][0],ref=q['ref'],archive=q.get('archive'))
  db.execute('INSERT OR REPLACE INTO games VALUES(?,?,?,?,?)',(uid,code,idx,until,json.dumps(hist,ensure_ascii=False)))
  return dict(code=code,pos=idx,left=max(0,until-time.time()),hist=hist,q={k:q[k] for k in ['k','t','s']},day=day())
files={'/':'index.html','/forge.webp':'forge.webp','/face.webp':'face.webp','/ancient.webp':'ancient.webp','/rift.webp':'rift.webp','/game.js':'game.js','/style.css':'style.css',**{'/'+x.name:x.name for x in Path('.').glob('*') if x.suffix in ('.woff2','.webp')}}
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,data,kind='application/json; charset=utf-8',status=200,cache=False):
  if type(data)!=bytes:data=json.dumps(data,ensure_ascii=False).encode()
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','private,max-age=86400' if cache else 'no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.end_headers()
  if self.command!='HEAD':self.wfile.write(data)
 def do_GET(self):
  path=urlsplit(self.path).path
  if path=='/day':
   d=day();first=Q[pack(d)[0]];return self.reply(dict(day=d,q={k:first[k] for k in ('t','s','k')}))
  if path not in files:return self.reply({},status=404)
  f=files[path];t=mimetypes.guess_type(f)[0] or 'application/octet-stream';return self.reply(Path(f).read_bytes(),t+(';charset=utf-8' if t.startswith('text/') else ''),cache=f.endswith(('.woff2','.webp')))
 do_HEAD=do_GET
 def do_POST(self):
  try:
   assert self.path=='/play' and self.headers.get_content_type()=='application/json';n=int(self.headers['Content-Length']);assert 0<n<1800;data=run(json.loads(self.rfile.read(n)))
  except (ValueError,TypeError,AssertionError,KeyError,AttributeError):return self.reply({'error':'bad request'},status=400)
  return self.reply(data)
if __name__=='__main__':
 init();ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT',8080))),Handler).serve_forever()
