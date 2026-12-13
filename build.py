"""Rebuild the quiz from v3 plus the bundled OpenDota 7.42 snapshot. No network."""
import json,collections,re,itertools,functools
from pathlib import Path
H,I,A,B,patch,base=[json.loads(Path('source',n+'.json').read_text()) for n in 'heroes items abilities hero_abilities patch base'.split()]
Q,D=base
norm=lambda v:re.sub('[^a-zа-я0-9]','',v.lower().replace('ё','е'))
name=lambda k:D[k][0]
def alias(k,*words):
 D[k][1]=' '.join(dict.fromkeys(D[k][1].split()+[norm(w) for w in words if norm(w)]))
def put(k,label,words=''):
 D.setdefault(k,[label,'']);alias(k,*words.split());return k
labels={'hero':'Герои','theme':'Роли и механики','stat':'Характеристики','name':'Имена','spell':'Способности','shop':'Предметы','build':'Сборки','world':'Мир Dota','pro':'Киберспорт','arsenal':'Арсенал'}
ver='OpenDota · 7.42'
for j in (55,56,57): Q[j]['g']='pro'
for x in Q:x['domain']='hero' if x['a'][0].isdigit() else 'item' if x['g'] in ('shop','build') else 'spell' if x['g']=='spell' else 'team' if x==Q[55] else 'player' if x['g']=='pro' else 'world'
def ask(g,t,keys,s=ver,domain='hero',minimum=6):
 keys=list(dict.fromkeys(keys)); assert all(k in D for k in keys)
 if len(keys)<minimum or any(x['t']==t or set(keys)==set(x['a']) for x in Q):return
 Q.append(dict(g=g,k=labels[g],t=t,a=keys,s=s,domain=domain))
# Prefer established Russian nicknames and do not assign shared abbreviations to a new hero.
used=collections.Counter(norm(w) for v in H.values() for w in v['aliases']);taken={norm(w) for k in H for w in [name(k),*D[k][1].split()]}
for k,v in H.items():alias(k,*(w for w in v['aliases'] if used[norm(w)]==1 and norm(w) not in taken))
for line in '''1 anti антимагус magina
2 аксе топор mogul aks
5 кристалка цмочка рилайка кристалмейдэн crystal
6 тракс дроурага дрова дрейнджер ranger
7 шейкерок ерсшейкер эйршейкер эш раигор
8 джаг юрнеро юрнеру jugernaut
9 мирана потм лунапринцесса
11 сфка шф шфчик шэдоуфинд неверморе
12 ланс phantomlanc lancer
13 пук пакыч
14 пуджечка пуджан пуджара паджик pudge pudzh pudj butcher
16 сандкинг сэнд сандыч
17 сторм штормыч стормспирит
20 венга венгафулспирит
21 винда вэрочка виндрэнджер windra
22 zeus zuus зюс зевсушка
27 шш шадовшаман растик
29 тайдик таидхантер
30 вичдоктор док витч вдшка witch
32 рикимару рикимару rikimaru
35 снайпуха sniper снайпик
39 куопа квопка queen
41 фейслес фейслесс faceless
42 вкшка скелет врайскинг леорик leoric
44 морта мортред мортра мортик фантомочка фантомас mort
46 темпларша templar
49 драгон давион
51 клоквёрк клоквер
53 фурион фуриончик профет nature natures
54 наикс найксик гулечка лайфстиллер
57 омнич омникнайт
61 паук паучок брудка
68 древнийаппарат эншентапаришн аппарат ancient
71 баратрум барашка баратрумка
74 инва инжокер инвокир invok kael каель
75 сайленсэр сайленцер силенс силенцер нортром silenser silencer silencerka sailenser
76 аутворлд аутворлддевоурер outworld
78 брюмастер пивовар
79 шэдоудемон шдшка
81 хаоскнайт chaos
83 трентпротектор дерево трентушка
84 огрмаг огрмажик огры
86 рубен рубикос rubik
89 нага сиренка
90 котёл котлэ котельник
94 медузка горгона
96 центавр кентуха
99 бристлбэк ежик бристлбек
101 скайрат скайрасмаг скайврасмаг скаймагус
104 легионша легионерша легионкомандир
105 минёр текиз течка техис течис tech
107 земеля земляной эрсспирит
108 питлорд абиссаландерлорд
109 террор террорблэйд terror
112 виверн винтер winter
114 мартышка санвуконг
119 дарквилов миреска
123 белочка худвинк худвинка
126 войдспирит инай
128 бабуля снэп
131 рингмастер клоун
137 зверюга праймл
138 муэрта мертвая
145 кез птиц
150 бэкс
155 жаба лягух'''.splitlines():
 k,*ws=line.split();alias(k,*(w for w in ws if not (re.search('[a-z]',w) and re.search('[а-я]',w))))
# Roles, attack types, attribute combinations and unusual builds.
roles=dict(Carry='керри',Support='поддержка',Nuker='быстрый урон',Pusher='пуш',Disabler='контроль',Escape='побег',Durable='стойкость',Initiator='инициация')
attrs=dict(str='Сила',agi='Ловкость',int='Интеллект',all='Универсальный')
Horder=list(dict.fromkeys('14 44 35 74 1 8 2 11 6 22 41 5 86 93 42 75 84 54 26 17 21 25 7 114 99 39 13 48 20 12 71 28 69 30 9 73 46 50 27 53 16 94 31 10 70'.split()+list(H)))
def heroes(f):return [k for k in Horder if f(H[k])]
for r,ru in roles.items():
 ask('hero',f'У кого есть роль {r} ({ru})?',heroes(lambda v:r in v['roles']),'Метки OpenDota · у героя может быть несколько ролей')
for kind,ru in [('Ranged','дальнего'),('Melee','ближнего')]:
 for r in roles:
  ask('theme',f'Назови героя {ru} боя с ролью {r}',heroes(lambda v:v['attack_type']==kind and r in v['roles']),f'{roles[r].capitalize()} · роли OpenDota, базовый тип атаки',minimum=10)
 for att,label in attrs.items():
  ask('hero',f'Назови героя {ru} боя из категории «{label}»',heroes(lambda v:v['attack_type']==kind and v['primary_attr']==att),'Базовая атака и основной атрибут · 7.42')
for r,u in itertools.combinations(roles,2):
 ask('theme',f'У кого одновременно есть роли {r} и {u}?',heroes(lambda v:{r,u}<=set(v['roles'])),f'{roles[r].capitalize()} и {roles[u]} · метки OpenDota',minimum=12)
for att,label in attrs.items():
 for r in ['Carry','Support','Initiator','Escape']:
  ask('theme',f'Кто из категории «{label}» имеет роль {r}?',heroes(lambda v:v['primary_attr']==att and r in v['roles']),f'{roles[r].capitalize()} · метки OpenDota, 7.42',minimum=10)
for att,ru in [('str','силы'),('agi','ловкости'),('int','интеллекта')]:
 ask('stat',f'У кого на старте хотя бы 24 единицы {ru}?',heroes(lambda v:v['base_'+att]>=24),'Без предметов и способностей · 7.42')
 ask('stat',f'У кого прирост {ru} меньше 2 за уровень?',heroes(lambda v:v[att+'_gain']<2))
 ask('stat',f'У кого прирост {ru} выше обоих других приростов?',heroes(lambda v:all(v[att+'_gain']>v[u+'_gain']for u in ['str','agi','int'] if u!=att)))
for text,test in [('Кто начинает с базовой скоростью ровно 300?',lambda v:v['move_speed']==300),('У кого базовый интервал атак меньше 1,7 секунды?',lambda v:v['attack_rate']<1.7),('Кто атакует в ближнем бою с дистанции больше 150?',lambda v:v['attack_type']=='Melee' and v['attack_range']>150),('У кого дальняя атака с базовой дальностью меньше 500?',lambda v:v['attack_type']=='Ranged' and v['attack_range']<500),('У кого скорость снаряда атаки от 1200?',lambda v:v['attack_type']=='Ranged' and v['projectile_speed']>=1200),('Кто получает суммарно хотя бы 8 атрибутов за уровень?',lambda v:sum(round(v[u+'_gain']*10) for u in ['str','agi','int'])>=80),('Кому OpenDota даёт хотя бы пять ролей?',lambda v:len(v['roles'])>=5),('У кого в OpenDota не больше двух ролей?',lambda v:len(v['roles'])<=2),('У кого в данных игры указано больше двух ног?',lambda v:v['legs']>2),('У кого в данных игры указано ноль ног?',lambda v:v['legs']==0)]:ask('stat',text,heroes(test))
for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':ask('name','Назови героя на латинскую букву '+letter,[k for k in Horder if name(k).startswith(letter)],'Первая буква полного английского имени')
for text,test in [('Чьё имя заканчивается на -er?',lambda s:s.endswith('er')),('У кого в имени есть удвоенная буква?',lambda s:re.search(r'([a-z])\1',s)),('Чьё имя заканчивается на букву A?',lambda s:s.endswith('a')),('У какого героя в имени хотя бы 12 букв?',lambda s:len(norm(s))>=12),('Чьё имя начинается с гласной?',lambda s:s[0] in 'aeiou'),('У кого оба слова имени начинаются с одной буквы?',lambda s:len(s.split())==2 and s[0]==s.split()[1][0])]:ask('name',text,[k for k in Horder if test(name(k).lower())],'Полное английское имя · без пробелов и знаков')
# Match the shop catalog to recipe endpoints (exclude old zero-cost entries).
for k,nick in [('shawl','шаль шалка'),('splintmail','сплинтмейл сплинт'),('blight_stone','блайт блайтстоун камень порча blightstone орбофблайт'),('chasm_stone','чазм казм чазмстоун')]:put('i'+k,I[k]['dname'],nick)
for k,ws in {'blink':'блинкдаг дагер blinkdag','ultimate_scepter':'аганимка аганимчик аганимсептер аганимскипетр aghanimsscepter aghanimssceptre ags agh','ward_observer':'обсик обсы обсервард','ward_sentry':'сентряк сентрик сентриков','power_treads':'птшки птеха костыли птехи treads','bfury':'баттлфьюри battlefury бфчик','black_king_bar':'бкбшка блэккингбар бэкабэ','greater_crit':'дедал даедалусы даедалус дед daed','invis_sword':'инвиз лотарка lothar','heart':'тараска тарасочка хот hot','sheepstick':'хексик sheepstick','cyclone':'еуль еулы юлы','tpscroll':'тпскролл тпскрол скролл тпшки tpscroll','tango':'тангусик','branches':'веточки ветвь branch','blade_mail':'блейдмейл бмка блэйдмэйл blademail','force_staff':'форсик форстаф форстафф','monkey_king_bar':'мкбшка','travel_boots':'тревелы травелы','quelling_blade':'топорик рубилка quelling','assault':'кирасса ребрышки','flask':'хилка салв salve','lesser_crit':'кристаллиз кристалис','manta':'мантастайл мантастайла','dust':'пыльца просвет dust','orb_of_venom':'шарик оов','skadi':'глаз окоскади','sange_and_yasha':'сияшка сашаияша санжияша','yasha_and_kaya':'яшакая як каяияша','shivas_guard':'шивка шивасгард','magic_wand':'стики ванды волшебнаяпалочка','magic_stick':'стик палка палочка'}.items():alias('i'+k,*ws.split())
shop={k:I[k[1:]]for k in D if k.startswith('i') and k!='ihood_of_defiance'}
def select(f):return [k for k,v in shop.items() if f(v)]
@functools.cache
def parts(k):
 direct={'i'+j for j in shop[k].get('components') or [] if 'i'+j in shop}
 if k=='ipower_treads':direct.update(['iboots_of_elves','irobe'])
 return direct.union(*(parts(j) for j in direct))
def rebuild(j,answers):
 q=Q[j];q['a']=list(dict.fromkeys([k for k in q['a'] if k in answers]+answers))
rebuild(31,select(lambda v:v['cost']>5000));rebuild(32,select(lambda v:0<v['cost']<200));rebuild(33,select(lambda v:v.get('qual')=='secret_shop'));rebuild(36,select(lambda v:v.get('mc')))
Q[34]['t']='Назови предмет, который можно израсходовать';Q[34]['s']='Магазин · в том числе заряды и поглощаемые улучшения'
for k in ['iultimate_scepter_2']:
 if k not in Q[34]['a']:Q[34]['a'].append(k)
for j,w in enumerate(('Blade','Boots','of'),37):rebuild(j,[k for k in shop if w in name(k).split()])
for k in shop:
 for t,ans,s in [(f'Назови компонент {name(k)}',[x for x in shop if x in parts(k)],'Включая части компонентов · без рецептов'),(f'Что можно собрать из {name(k)}?',[x for x in shop if k in parts(x)],'В том числе через промежуточную сборку')]:
  j=next((j for j,z in enumerate(Q)if z['t']==t),None)
  if j is not None:rebuild(j,ans)
  elif k!='iboots':ask('build',t,ans,s,'item',minimum=5)
rebuild(35,[x for x in shop if 'iboots' in parts(x)])
for lo,hi in [(200,500),(501,1000),(1001,2000),(2001,3000),(3001,4000),(4001,5000)]:ask('shop',f'Что стоит от {lo} до {hi} золота?',select(lambda v:lo<=v['cost']<=hi),'Полная цена · без рецептов, Dagon первого уровня','item')
for tag,ru in [('Unit Target','выбираешь цель-юнита'),('No Target','не нужно выбирать цель'),('Point Target','указываешь точку на карте'),('Instant Cast','срабатывает мгновенно')]:ask('shop',f'Назови предмет: {ru}',select(lambda v:tag in str(v.get('behavior'))),f'Тип применения: {tag} · OpenDota','item')
for tag,ru in [('bonus_damage','к урону'),('bonus_attack_speed','к скорости атаки'),('bonus_armor','к броне'),('bonus_health','к запасу здоровья'),('bonus_mana','к запасу маны'),('bonus_strength','к силе'),('bonus_agility','к ловкости'),('bonus_intellect','к интеллекту'),('bonus_mana_regen mana_regen','к восстановлению маны'),('bonus_health_regen health_regen','к восстановлению здоровья'),('bonus_movement_speed bonus_movement','к скорости передвижения'),('bonus_all_stats','ко всем атрибутам'),('spell_amp','к урону от заклинаний')]:
 tags=set(tag.split());attr=tag in ('bonus_strength','bonus_agility','bonus_intellect')
 if attr:tags.add('bonus_all_stats')
 def grants(v):
  fields={x['key'] for x in v.get('attrib',[]) if x.get('display')}
  for equivalent,variants in {'bonus_damage':'damage bonus_damage_base','bonus_movement_speed':'bonus_movement_speed_ranged bonus_movement_speed_melee movement_speed_percent_bonus self_movement_speed movement_speed','bonus_attack_speed':'bonus_speed','bonus_strength':'bonus_str strength','bonus_agility':'agility','bonus_all_stats':'bonus_stats','bonus_armor':'armor','bonus_health':'bonus_hp','bonus_health_regen':'hp_regen bonus_regen'}.items():
   if fields.intersection(variants.split()):fields.add(equivalent)
  return bool(fields & tags) or (attr and v['dname']=='Power Treads') or (tag=='bonus_all_stats' and {'bonus_strength','bonus_agility','bonus_intellect'}<=fields)
 ask('shop',f'Какой предмет даёт бонус {ru}?',select(grants),'Прямой бонус в характеристиках · включая все атрибуты' if attr else 'Прямой бонус в характеристиках · без пересчёта атрибутов','item')
ask('shop','У какого предмета есть аура?',select(lambda v:any(t['key']=='aura_radius' for t in v.get('attrib',[])) or any('aura' in t.get('title','').lower() for t in v.get('abilities',[]))),'Указана аура или её радиус · OpenDota','item')
for w in ['Ring','Staff','Orb','Mask','Guard','Helm','Scepter','and','Shard']:
 ask('shop',f'В каком предмете есть слово {w}?',[k for k in shop if w in name(k).split()],'Английское название · магазин','item',5)
# Consolidate v3 spell aliases with all named abilities in the hero snapshot.
spells={};byhero={};metadata=collections.defaultdict(list)
for k in list(D):
 if k.startswith('a') or (k.startswith('x') and any(k in z['a'] for z in Q[60:66])):
  sid=spells.setdefault(norm(name(k)),k);alias(sid,*D[k][1].split())
for k in Horder:
 byhero[k]=[]
 for ident in B[H[k]['name']]['abilities']:
  record=A.get(ident,{});n=record.get('dname')
  if not n or n.lower() in ('invoked spell','stolen spell','cancel','empty','hidden','generic hidden'):continue
  sid=spells.setdefault(norm(n),'a'+n);put(sid,n);byhero[k].append(sid);metadata[sid].append(record)
for j in range(60,72):Q[j]['a']=list(dict.fromkeys(spells[norm(name(k))] for k in Q[j]['a']))
for line in '''Global Silence:глобал глобалка глобалсайленс глобалсало global
Last Word:ласт ворд ластслово ластворд
Glaives of Wisdom:глейвы глефы glaives
Arcane Curse:проклятие курса арканкурс
Mana Break:манабрейк манабёрн манаберн
Mana Void:манавойд манавоид
Blink:блинк
Black Hole:бх блэкхол чернаядыра блекхолл bh
Laguna Blade:лагуна лагунаблейд laguna
Dragon Slave:драгонслейв слейв
Fiery Soul:фаерисоул
Requiem of Souls:реквием реквиемдуш requiem
Shadowraze:койл койлы рейз шадоурейз raze
Ravage:равага равейдж рэведж
Fissure:фиссура фисура борозда
Echo Slam:эхо эхослем эхослэм эхослам echo
Chronosphere:хроно купол хроносфера chrono
Reverse Polarity:рп rp реверсполярити
Duel:дуэль дуел
Shallow Grave:крест грейв могила grave
Shadow Strike:шадоустрайк
Blink Strike:блинкстрайк
Focus Fire:фокусфаер фокусфайр
Shadow Dance:шадоуденс шадоудэнс
Ice Blast:айсбласт бласт
Sacred Arrow:стрела арроу arrow
Moonlight Shadow:мунлайт инвиз
Starstorm:старсторм звездопад
Leap:лип прыжок
Sun Strike:санстрайк санстрайк санстрайк
Cold Snap:колдснеп колдснап
Assassinate:выстрел ассасинейт
Shrapnel:шрапнель шрапнел
Headshot:хедшот хэдшот
Take Aim:тейкэйм прицел
Sonic Wave:соник сониквейв
Scream of Pain:крик скрим
Coup de Grace:крит криты
Stifling Dagger:кинжал дагер даггер стифлингдаггер
Blur:блюр блур
Phantom Strike:фантомстрайк
Spell Steal:стил спеллстил спелстил кража
Telekinesis:телекинез подъем
Dismember:жор поедание укус дисмембр
Meat Hook:крюк хук хучок
Thundergod's Wrath:ультзевса гневбогов
Omnislash:омнислеш омнислэш
Ball Lightning:шарик молния болллайтнинг
Supernova:яйцо супернова
Time Walk:таймволк таймвок
Time Dilation:таймдилейшн
Chain Frost:чейнфрост чайник
Fiend's Grip:грип хватка
Torrent:торрент торент
Ghostship:корабль гостшип
God's Strength:годсстренгт силабога
Storm Hammer:молот стан стормхаммер
Mana Shield:манашилд щит
Reincarnation:реинкарнация рес
Vacuum:вакуум вакум
Sunder:сандер обмен
Doom:дум
Rupture:раптура разрыв
Dream Coil:дримкойл койл
Sun Ray:луч санрей
Blade Fury:крутилка спин
Hookshot:хукшот хукшотт
Burrowstrike:буроустрайк подкоп
Toss:тосс бросок
Avalanche:аваланч лавина
Earth Spike:шипы стан
Spear of Mars:копье spear
Arena of Blood:арена arena
Nether Swap:свап swap
Glimpse:глимпс
Static Storm:статикшторм
Kinetic Field:поле клетка
Finger of Death:палец фингер
Freezing Field:ультацм поле
Frostbite:обморожение фростбайт'''.splitlines():
 label,ws=line.split(':');k=spells.get(norm(label))
 if k:alias(k,*ws.split())
for k,keys in byhero.items():
 if k in ('14','8','5','2','26','74'):
  if k!='74':
   j={'14':61,'8':62,'5':63,'2':64,'26':65}[k];Q[j]['t']=f'Назови способность героя {name(k)}';Q[j]['s']='Включая врождённые и дополнительные умения';rebuild(j,keys+Q[j]['a'])
  continue
 ask('arsenal',f'Назови способность героя {name(k)}',keys,'Включая врождённые и дополнительные умения · 7.42','spell',4)
for w in 'Shadow Fire Strike Ice Spirit Blade Blood Soul Light Death Wave Storm Dark Magic Mana Shield Earth Blast Bolt Aura Call Frost Shot Wall Arrow Poison Rage Summon Trap Time Curse Slash Form Drain Power'.split():
 ans=[k for k in metadata if w.lower() in name(k).lower().split()]
 if w in ('Shadow','Fire','Strike','Ice','Spirit','Blade'):rebuild(66+['Shadow','Fire','Strike','Ice','Spirit','Blade'].index(w),ans)
 else:ask('spell','Назови способность со словом '+w,ans,'Английское название · отдельное слово','spell',5)
for r,ru in attrs.items():
 ask('spell',f'Назови способность героя из категории «{ru}»',[sid for k in Horder if H[k]['primary_attr']==r for sid in byhero[k]],'Напиши название умения, а не имя героя · 7.42','spell')
for f,tag,title in [('dmg_type','Pure','чистым уроном'),('dmg_type','Physical','физическим уроном'),('behavior','Channeled','поддерживаемым применением'),('behavior','Autocast','автоприменением'),('behavior','Toggle','переключением'),('bkbpierce','Yes','пробитием невосприимчивости к эффектам')]:
 tagged=[sid for sid,rows in metadata.items() if any(tag in str(v.get(f,'')) for v in rows)]
 ask('spell',f'Назови умение с {title}',tagged,'Метка OpenDota: '+tag+' · название способности','spell')
 ask('theme',f'У кого есть умение с {title}?',[k for k in Horder if set(byhero[k]).intersection(tagged)],'Метка OpenDota: '+tag+' · имя героя')
# Map, ranks and historical tournaments. Cutoffs are part of each question.
def facts(g,title,rows,subtitle,domain='world'):
 keys=[]
 for info in rows.split('|'):
  label,_,ws=info.partition(':');keys.append(put('x'+label,label,ws))
 ask(g,title,keys,subtitle,domain,4);return keys
facts('world','Назови одно из восьми званий рейтинга','Herald:рекрут геральд|Guardian:страж гарда гардиан|Crusader:рыцарь крусейдер крузейдер|Archon:герой архонт архон|Legend:легенда лега ледженд|Ancient:властелин эншент властик|Divine:божество дивайн диван|Immortal:титан иммортал имортал','Ранг без звёзд · по-русски или по-английски','rank')
facts('world','Назови цвет игрока на стороне Света','Blue:синий голубой|Teal:бирюзовый морскаяволна циан cyan|Purple:фиолетовый фиол фиолет violet|Yellow:желтый голд|Orange:оранжевый оранж','Стандартные цвета пяти слотов Radiant','color')
facts('world','Назови цвет игрока на стороне Тьмы','Pink:розовый|Olive:оливковый желтозеленый салатовый|Light Blue:голубой светлосиний небесный skyblue|Dark Green:темнозеленый зеленый green|Brown:коричневый','Стандартные цвета пяти слотов Dire','color')
facts('world','Какую позицию может занимать игрок?','Carry:керри кери 1 pos1 первая единица единичка|Mid:мид мидер 2 pos2 вторая двойка midlaner|Offlane:оффлейн офлейн оффлейнер офлейнер хард хардлейнер 3 pos3 тройка третья offlaner|Soft Support:четверка роумер семисаппорт софтсаппорт 4 pos4 четвертая roamer support|Hard Support:пятерка фуллсаппорт хардсаппорт 5 pos5 пятая полнаяподдержка','Дай номер от 1 до 5 или название позиции','position')
facts('world','К какой категории по атрибуту может относиться герой?','Strength:сила силовик str|Agility:ловкость ловкач agi|Intelligence:интеллект инта int|Universal:универсал универсальный универсалы all','Четыре категории, включая универсальных героев','basic')
for k in ('xHaste','xInvisibility','xRegeneration','xArcane','xShield','xDouble Damage','xIllusion'):
 alias(k,*{'xHaste':['ускорения'],'xInvisibility':['невидимости'],'xRegeneration':['регенерации'],'xArcane':['волшебства','магии'],'xShield':['защиты'],'xDouble Damage':['двойногоурона','удвоенногоурона','усиленияурона'],'xIllusion':['иллюзии']}[k])
ask('world','Назови руну усиления, появлявшуюся на реке',[k for k in Q[54]['a'] if k not in ('xWater','xWisdom','xBounty')],'Power Runes · патч 7.36, без водной руны','world')
for k,w in {'xTeam Spirit':'тимспириты спиритс','xTeam Liquid':'тимликвид','xNatus Vincere':'натусвинсере навигейминг','xInvictus Gaming':'инвиктусгейминг','xEvil Geniuses':'ивилджениусес','xTundra Esports':'тундраеспортс','xOG':'оуджи огэ оджи ог'}.items():alias(k,*w.split())
teams=Q[55]['a']+ [put('x'+w,w,u)for w,u in [('EHOME','ехоум ихоум'),('TongFu','тонгфу'),('Vici Gaming','вичи вичигейминг vg'),('CDEC Gaming','cdec сдек сидек'),('Digital Chaos','dc дс диджиталхаос'),('Newbee','ньюби'),('PSG.LGD','лгд псжлгд lgd псж lgdgaming'),('Team Secret','секрет сикрет сикреты тимсикрет secret'),('Gaimin Gladiators','gg гг гладиаторы геймингладиаторс гаймингладиаторс gaimin gladiators')]]
lookupteam={name(k):k for k in teams}
finals=[('Natus Vincere','EHOME'),('Invictus Gaming','Natus Vincere'),('Alliance','Natus Vincere'),('Newbee','Vici Gaming'),('Evil Geniuses','CDEC Gaming'),('Wings Gaming','Digital Chaos'),('Team Liquid','Newbee'),('OG','PSG.LGD'),('OG','Team Liquid'),('Team Spirit','PSG.LGD'),('Tundra Esports','Team Secret'),('Team Spirit','Gaimin Gladiators'),('Team Liquid','Gaimin Gladiators')]
for prompt,start,end,cols in [('Какая команда играла в гранд-финале TI?',1,13,[0,1]),('Кто занимал второе место на TI?',1,13,[1]),('Кто играл в гранд-финале одного из первых пяти TI?',1,5,[0,1]),('Кто играл в гранд-финале TI с 2021 по 2024 год?',10,13,[0,1]),('Кто выиграл The International до первого титула OG?',1,7,[0]),('Кто играл в финале TI в годы побед OG или Team Spirit?',8,12,[0,1])]:
 ask('pro',prompt,[lookupteam[pair[col]]for n,pair in enumerate(finals,1)if start<=n<=end and ('годы' not in prompt or n!=11) for col in cols],f'Название команды · TI{start}–TI{end}','team',4)
rosters={1:'XBOCT:хвост хвостик хвостяра|Dendi:денди дэнди|ArtStyle:артстайл артстаил|Puppey:пуппей пупей паппи пуппи|LighTofHeaveN:лох лост lost lofa лайт lof лайтофхевен',3:'Loda:лода|s4:с4 эс4 эсфор|AdmiralBulldog:бульдог адмиралбульдог bulldog|Akke:акке аке|EGM:егм',5:'Fear:фир феар|SumaiL:сумаил сумайл|UNiVeRsE:юниверс универс юниверс|Aui_2000:ауи ауи2000 aui|ppd:ппд',7:'MATUMBAMAN:матумба матумбамен матумбаман matu matumba|Miracle-:миракл мираклмен miracle|MinD_ContRoL:майндконтрол мс mc|GH:гх джиэйч|KuroKy:куроки куро kuro',8:'ana:ана|Topson:топсон|Ceb:себ 7ckngmad|JerAx:джеракс джеракс жеракс|N0tail:нотейл нотейл notail',10:'Yatoro:яторо|TORONTOTOKYO:торонтотокио|Collapse:коллапс|Mira:мира|Miposhka:мипошка',11:'skiter:скитер скиттер|Nine:найн|33:тридцатьтри thirtythree|Saksa:сакса|Sneyking:снейкинг снейк',12:'Yatoro:яторо|Larl:ларл|Collapse:коллапс|Mira:мира|Miposhka:мипошка',13:'miCKe:мике микке мики|Nisha:ниша|33:тридцатьтри|Boxi:бокси|iNSaNiA:инсания инсания'}
lineups={}
for num,raw in rosters.items():lineups[num]=facts('pro',f'Кто победил на TI{num} в составе {finals[num-1][0]}?',raw,'Ник одного из пяти игроков · без тренера','player')
for group,t in [([10,12],'Кто выигрывал TI в составе Team Spirit?'),([7,13],'Кто брал титул TI в составе Team Liquid?'),([10,11,12,13],'Кто выиграл TI хотя бы раз за 2021–2024 годы?'),([8,10,11,12,13],'Кто стал чемпионом TI на турнирах с TI8 по TI13?')]:ask('pro',t,[k for j in group for k in lineups[j]],'Ник игрока · до TI13 включительно','player')
ask('pro','Кто дважды выиграл TI к концу 2024 года?',Q[57]['a']+['x33'],'В качестве игрока · по итогам TI13','player')
# Additional rounds built around recognizable links, not random spelling tests.
for clue,ids in [('Dragon Slave, Dragon Tail, Dual Breath, Splinter Blast, Snapfire Cookie, Illusory Orb','25 49 64 112 128 13'),('Reincarnation, Supernova, False Promise, Shallow Grave, Borrowed Time, Sunder, Time Lapse','42 110 111 50 102 109 63'),('Sanity’s Eclipse, Global Silence, Mana Void, EMP, Chakra Magic, Mana Drain, Mystic Snake','76 75 1 74 90 26 94'),('Ravage, Torrent, Waveform, Slithereen Crush, Song of the Siren, Pounce','29 23 10 28 89 93'),('Duel, Berserker’s Call, Winter’s Curse, Black Hole, Echo Slam, Reverse Polarity, Supernova','104 2 112 33 7 97 110')]:
 ask('theme',f'Кто из героев владеет одним из этих умений? · {clue.split(",")[0]}',ids.split(),clue)
for z in Q:
 if z['t'].startswith('Кто из героев владеет'):z['t']='Кто владеет '+z['s'].split(',')[0]+' или другим умением из списка?';z['s']=z['s'].split(', ',1)[1]
 if z['g']=='arsenal' or z['t'].startswith('Назови способность героя ') and 'из категории' not in z['t']:z['g']='arsenal'
 if z['t'].startswith('Кто из категории'):z['t']=z['t'].replace('Кто из категории','Какой герой категории')
 if 'букв' in z['t'] and z['g']=='name':z['s']='Полное английское имя · без пробелов и знаков'
 if 'гласной' in z['t']:z['s']='Первая буква английского имени: A, E, I, O или U'
 if 'с поддерживаемым применением' in z['t']:z['t']=z['t'].replace('умение с поддерживаемым применением','прерываемое умение (Channeled)')
 if 'пробитием' in z['t']:z['s']=z['s'].replace('Yes','BKB Pierce: Yes')
 if z['t'].startswith('Назови предмет:'):z['t']=z['t'].replace('Назови предмет: выбираешь цель-юнита','Какой предмет применяется на выбранного юнита?').replace('Назови предмет: указываешь точку на карте','Какой предмет применяется в точку на карте?').replace('Назови предмет: не нужно выбирать цель','Какой предмет используется без выбора цели?').replace('Назови предмет: срабатывает мгновенно','Назови предмет с мгновенным применением')
# Only export answer keys in active use (some spelling variants in v3 were duplicated IDs).
active={k for z in Q for k in z['a']};D={k:v for k,v in D.items()if k in active}
from webquiz import augment
sources=augment(Q,D,spells,byhero,norm,alias,put,finals)
if __name__=='__main__':
 print(len(Q),'questions',len(D),'answers',sum(len(z['a'])for z in Q),'matches',collections.Counter(z['g']for z in Q));Path('data.json').write_text(json.dumps([Q,D],ensure_ascii=False,separators=(',',':')))
