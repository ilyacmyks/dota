"""Run: python test_quiz.py. Uses an isolated temporary database."""
import tempfile,json,collections,time,sqlite3
from pathlib import Path
import server as game
from server import match,Q,D,pack,run
from matcher import LAYOUT
heroes=json.loads(Path('source/heroes.json').read_text())
assert set(Q[5]['a'])=={k for k,v in heroes.items()if v['attack_type']=='Ranged'}
assert set(Q[4]['a'])==set(heroes)-Q[5]['valid']
assert len({q['t']for q in Q})==len(Q)
assert len({q['valid']for q in Q if q['g']!='web'})==426
for z in Q:
 assert len(z['a'])==len(z['valid'])>=(1 if z['g']=='web' else 4)
 if z['g']=='web':assert z['ref'][1].startswith('https://') and len(z['a'])==1
 for k in z['a']:assert any(match(z,w)==k and game.re.search('[а-я]',w) for w in D[k][1].split()),(k,z['t'])
 for k in z['a']:assert match(z,D[k][0])==k,(z['t'],k)
 if z['domain']=='hero':
  for k in heroes:assert match(z,D[k][0])==(k if k in z['valid'] else None)
for s in ['Silence','Slience','Sliencer','Silen','sIlEnCeR!!','Сайленс','Сайленсер','Сайленсре','Сало','Nortrom','silencer'.translate(LAYOUT),'сайленсер'.translate(LAYOUT)]:
 assert match(Q[5],s)=='75' and not match(Q[4],s),s
for s in ['Лина','Lina','Luna','Lion','Луна','Лион','Shadow Fiend','Shadowfi','CM','цмка','Инвок','morph','Snipre','Drow Ragner','viper','Rubik','QOP','Зевс']:
 assert match(Q[5],s) and not match(Q[4],s),s
for s in ['','  ','а','lololol','пудж','Pudge','Пужд','Axe','Antimage','Wraith King','Spirit','спирит','Shadow','phantom','Lona','сила','hook','banana','тест','Топор','SIL']:
 assert match(Q[5],s)==None,(s,match(Q[5],s))
for j,word in [(54,'руна невидимости'),(54,'Haste rune'),(55,'NaVi'),(56,'яторо'),(60,'сан страйк'),(61,'хук'),(35,'ПТ'),(40,'огр акс'),(31,'даедалус')]:assert match(Q[j],word),(j,word)
seen=set()
for n in range(10000):
 ids=pack('T%08x'%n);seen.update(ids);assert len(set(ids))==7
for n in range(2000):
 ids=pack('TW%08x'%n);seen.update(ids);assert len(set(ids))==7 and all(Q[i]['g']=='web' for i in ids)
assert len(seen)==len(Q)
with tempfile.TemporaryDirectory() as d:
 game.DB=d+'/test.db';game.init()
 def api(action,code='TR12345678',**kw):return run(dict(user='2'*32,code=code,cmd=action,**kw))
 assert api('start')['q']['t']==Q[5]['t']
 result=api('guess',pos=0,text='Slience',boost=True);r=result['hist'][0]
 assert r['validCount']==66 and 'examples' not in r and r['name']=='Silencer' and r['boost']
 assert api('guess',pos=0,text='Drow')['hist']==[r]
 for pos in range(1,7):
  z=Q[pack('TR12345678')[pos]];api('next',pos=pos-1);ans=api('guess',pos=pos,text=D[z['a'][0]][0],boost=True)['hist'][-1];assert ans['tier'] and not ans['boost'] and ans['validCount']==len(z['a'])
 assert len(api('start')['hist'])==7
 with sqlite3.connect(game.DB) as db:assert db.execute('select count(*) from votes').fetchone()[0]==0
 api('start',game.day());key=Q[pack(game.day())[0]]['a'][0];api('guess',game.day(),pos=0,text=D[key][0]);api('guess',game.day(),pos=0,text=D[key][0]);api('next',game.day(),pos=0)
 with sqlite3.connect(game.DB)as db:
  assert db.execute('select sum(n) from votes').fetchone()[0]==1
  db.execute('update games set until=0 where code=?',(game.day(),))
 assert api('start',game.day())['hist'][-1]['why']=='Время вышло'
print('PASS',len(Q),'unique reachable questions;',sum(len(z['a']) for z in Q),'answer links;',len(D),'answers;',len(Q[5]['a']),'ranged')

for label,typed in [('Black Hole','чёрная дыра'),('Global Silence','Глобальное безмолвие'),('Requiem of Souls','Реквием душ'),('Hand of Midas','Рука Мидаса'),('Echo Slam','Эхо слэм'),('Pudge','пудж'),('Bristleback','Бристлбэк'),('Axe','акс'),('Nortrom','нортром'),('Mogul Khan','Могул Хан'),('Rylai','Рилай'),('Drow Ranger','Дровка'),('Silencer','Сало'),('Team Spirit','Тим Спирит'),('Aghanim\'s Scepter','Скипетр Аганима'),('Dust of Appearance','пыль проявления'),('Haste','руна ускорения'),('Double Damage','Руна двойного урона'),('Meat Hook','Мясной крюк'),('Invoker','Инвокер')]:
 rows=[(q,k)for q in Q for k in q['a']if D[k][0]==label];assert rows,label
 assert all(match(q,typed)==k for q,k in rows),(label,typed)
with tempfile.TemporaryDirectory() as d:
 game.DB=d+'/test.db';game.init();code='TW0000000a';ids=pack(code)
 for pos,i in enumerate(ids):
  z=Q[i];k=z['a'][0];text=next(w for w in D[k][1].split()if game.re.search('[а-я]',w) and match(z,w)==k)
  frame=api('next',code,pos=pos-1) if pos else api('start',code)
  assert not set(('ref','a','correct')).intersection(frame['q'])
  row=api('guess',code,pos=pos,text=text,boost=True)['hist'][-1];assert row['ref']==z['ref'] and row['correct']==D[k][0] and row['points']==(100 if not pos else 50)
 assert sum(r['points']for r in api('start',code)['hist'])==400
print('PASS: all questions allow Cyrillic, Russian examples, source links, quiz score')

assert match(Q[36],'БКБ') and match(Q[36],'форс') and not match(Q[36],'блинк')
with tempfile.TemporaryDirectory() as d:
 game.DB=d+'/rounds.db';game.init()
 for prefix,n in [('T',426),('TW',309)]:
  history=[];first=[]
  for i in range(130):
   code=prefix+f'{i:08x}';a=api('start',code)
   assert a['q']==api('start',code)['q']
   with sqlite3.connect(game.DB) as db:ids=json.loads(db.execute('SELECT ids FROM draws WHERE code=?',(code,)).fetchone()[0])
   assert a['q']['t']==Q[ids[0]]['t']
   assert not set(history[-7:]).intersection(ids) and len(set(ids))==7
   history+=ids;first.append(game.category(ids[0]))
   api('guess',code,pos=0,text='');assert api('next',code,pos=0)['q']['t']==Q[ids[1]]['t']
  assert len(set(first))>4
  for j in range(0,len(history),n):assert len(set(history[j:j+n]))==len(history[j:j+n])
  print('PASS:',prefix,n,'unique questions per cycle, 130 rounds,',len(set(first)),'different opening categories')
