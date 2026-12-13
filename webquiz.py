"""Adapted fact pairs, linked to individual quiz entries. No web requests at runtime."""
from pathlib import Path
import re,json
sources={
'K':['Квизит · Основы','https://kvizit.ru/q/125-dota-2-geroi-predmety-i-the-international'],
'M':['Квизит · Знатоки','https://kvizit.ru/q/127-dota-2-sredniy-uroven-geroi-mehanika-pro-scena'],
'B':['BrainPickle','https://www.brainpickle.app/quiz/a/dota-2'],
'A':['AnyGuesser','https://anyguesser.com/dota-2-trivia'],
'J':['JetPunk · RPSQuiz','https://www.jetpunk.com/user-quizzes/59516/dota-2-trivia'],
'U':['JetPunk · Rubick4lyfe','https://www.jetpunk.com/user-quizzes/54129/dota-2-heroesabilties'],
'L':['JetPunk · CaptainKlutz','https://www.jetpunk.com/user-quizzes/148379/dota-2-alternative-hero-names'],
'T':['JetPunk · Ahimtar','https://www.jetpunk.com/user-quizzes/1497879/dota-top-3-ti-organizations-2025'],
'P':['JetPunk · Baalhammon','https://www.jetpunk.com/user-quizzes/161275/dota-2-the-international-winners'],
'R':['r/DotA2 · архив','https://github.com/swam92/datasetsProject/blob/master/data/DotA2.csv']}

def augment(Q,D,spells,byhero,norm,alias,put,finals):
 for z in Q:
  if 'aAPPLICATION DAMAGE:' in z['a']:z['a'].remove('aAPPLICATION DAMAGE:')
 D.pop('aAPPLICATION DAMAGE:',None)
 for fn in ['ru','extra']:
  for row in Path(f'source/{fn}.tsv').read_text().splitlines():
   n,words=row.split('\t');k=spells[norm(n)]
   if k in D:alias(k,*words.split())
 for row in '''1 антимаг магина анти магина антимагус
2 могулхан могул акс аксик
5 кристальнаядева ледянаядева кристалмейден рилай цмка
6 тёмнаялучница темнаяохотница ледянаялучница дроуренджер
7 потрясательземли землетряс шейкер
8 джаггернаут джагернаут джаггер юрнеро
9 мирана потма луннаяжрица жрицалуны
11 демонтьмы шадоуфинд шэдоуфинд невeрмор
12 призрачныйкопейщик фантомлансер
14 мясник пуджик пудж падж паджик пуджара
17 духбури штормовойдух
20 мстительныйдух духмести
21 ветрокрылая виндранер врка
23 кунка куннка кунгка адмирал
25 лина убийца
26 лев лион лайон
27 теневойшаман
29 прилив охотникзаприливами тайдхантер
30 знахарь шаманвуду
32 рики рикимару
33 энигма загадка
35 снайпер снайп стрелок
38 повелительзверей хозяинзверей бистмастер
39 королеваболи королева квопа квоп
41 безликий фейслесвойд безликаяпустота
42 корольскелетов скелеткороль призрачныйкороль остарион вк
43 пророчицасмерти
44 фантомнаяубийца призрачнаяубийца фантомка па
46 храмовница
49 рыцарьдракон драконийрыцарь дк
53 пророкприроды фурион
54 пожирательжизни лайфстилер наикс гуля
55 темныйпровидец
60 ночнойохотник ночнойсталкер
62 охотникзаголовами
66 чен
71 разрушительдуха
74 призыватель инвокер карл
75 безмолвный глушитель сайленсер сало саилeнсер
76 пожирательмиров
80 одинокийдруид друид лонедруид медведь
81 рыцарьхаоса
83 защитниклеса
84 огрмаг огрмагич огр магогр
86 рубик рубикк великиймаг
89 сирена нагасирена
90 хранительсвета
91 ио йо висп огонек
98 лесоруб
101 небесныймаг
103 старшийтитан старейшийтитан элдертитан титан
104 командирлегиона
105 минер минеры подрывники течис технарь
106 огненныйдух духогня
107 духземли
108 владыкапреисподней
112 зимняявиверна
114 корольобезьян
126 духпустоты
131 директорцирка
137 первобытныйзверь
iblink кинжалскачка клинокскачка кинжалмгновения кинжалблинка блинкдаггер дагер
iblack_king_bar посохчерногокороля жезлчерногокороля черныйкороль бкбшка
iswift_blink быстрыйблинк зеленыйблинк
ioverwhelming_blink красныйблинк силовойблинк
 iarcane_blink синийблинк магическийблинк
iultimate_scepter скипетраганима скипетраганима посохаганима аганим
 iaghanims_shard осколокаганима осколок шард
 iboots сапогискорости сапог сапожок
 iarcane_boots магическиесапоги манабутсы арканы аркантапки
 ipower_treads силовыесапоги костыль пт
 iphase_boots фазовыесапоги фейзы фазы
 itranquil_boots сапогиспокойствия транквилы
 itravel_boots сапогипутешествия сапогипутешественника сапогипутешествий
 iforce_staff посохсилы посохпринуждения форстаф
 isheepstick косавыса косавайса хекс
 irefresher сфераобновления шаробновления рефреш
 icyclone скипетрэула скипетрэола еул еулс
 isphere сфералинкена линка линкенка
 iblade_mail клинковаякольчуга клинковаяброня обратка бронясшипами
 iheart сердцетараски сердцетарраски сердцетараска
 iassault штурмоваякираса кираса
 ivanguard авангард
 iward_observer наблюдатель наблюдающийвард желтыйвард
 iward_sentry сторожевойвард синийвард сентри
 idust пыльпроявления пыльобнаружения пыльпрозрения
 itpscroll свитоктелепортации свитоктелепорта свиток тп
 ismoke_of_deceit дымобмана дым смок смоки
 ibranches железнаяветка железнаяветвь ветка
 iflask лечебнаямазь лечебныйбальзам мазь фласка
 iclarity ясность зельеманы кларити
 itango танго тангус
 ienchanted_mango зачарованноеманго манго
 irapier божественнаярапира рапира божественнаярапирa
 imonkey_king_bar посохкороляобезьян
 ibutterfly бабочка
 iabyssal_blade клинокбездны бездна
 ibfury боеваяярость яростьбитвы
 iarmlet нарукавник
 isange_and_yasha саяияша сашаияша сангияша
 idesolator опустошитель
 imask_of_madness маскабезумия
 idiffusal_blade рассеивающийклинок
 iethereal_blade эфирныйклинок
 isoul_ring кольцодуш душевноекольцо
 ihand_of_midas рукамидаса ладоньмидаса мидас
 irod_of_atos жезлатоса посохатоса
 iheavens_halberd небеснаяалебарда алебарда
 idragon_lance копьедракона драконьекопье
 imoon_shard лунныйосколок осколоклуны
 iquelling_blade топор топорик секира
 iring_of_health кольцоздоровья
 iring_of_regen кольцорегенерации кольцовосстановления
 iring_of_protection кольцозащиты
 iogre_axe топорогра топорвеликана
 istaff_of_wizardry посохволшебника посохмагии
 iblade_of_alacrity клинокловкости
 iultimate_orb высшаясфера
 ienergy_booster усилительэнергии
 ivitality_booster усилительжизни
 ipoint_booster поинтбустер
 iwraith_band лентапризрака
 imagic_wand волшебнаяпалочка
 imagic_stick магическаяпалка
 igem гемистинногозрения каменьистинногозрения гем
 ioctarine_core октаринкор октариновоеядро ядрооктарина
image_slayer убийцамагов мейджслэер
ivoodoo_mask маскавуду
ivoid_stone каменьпустоты
ibroadsword палаш широкиймеч
iclaymore двуручныймеч клеймор
 iquarterstaff посох шест
 iboots_of_elves эльфийскийпояс поясизэльфийскойкожи
 ioblivion_staff посохзабвения
 isoul_booster усилительдуш
 iblitz_knuckles блицнаклс кастет
 icornucopia рогизобилия
 ibuckler щиток щит
 iskypiercer пронзательнебес скайпирцер
 ibloodslinger кровомет
 icaduceus кадуцеус
 iristuls_devotion преданностьристула
 istarforge звезднаякузня
 iessence_distiller дистилляторэссенции дистилляторсущности
 iconsecrated_wraps освященныеобмотки
 icrellas_crozier посохкреллы
 ispecialists_array наборспециалиста
 ihydras_breath гидра
 iorb_of_frost сферaльда ледянаясфера
 irobe робамага мантиямага одеяниемага
 ihelm_of_iron_will шлемжелезнойволи
 iring_of_tarrasque кольцотарраски
 itiara_of_selemene тиараселемины тиараселемене
 iwizard_hat шляпаволшебника шляпамага
 xAghanim’s Shard осколокаганима осколок
 xAghanim’s Blessing благословениеаганима
 xDendi данилишутин дэндик
 xTeam Spirit командаспирит тимспирит спириты
 xEvil Geniuses злыегении ивилджениусы
 xTeam Liquid тимликвид ликвид
 xNatus Vincere навии наави натусвинцере
 xTeam Secret сикрет секрет
 xAncient трон древний крепость
 xAegis of the Immortal аегисбессмертия эгидабессмертия аегис аега эгида
 xDouble Damage двойнойдамаг двойнойурон двойногоурона даблдемедж даблдамаг дд
 xCheese сыр сырок'''.splitlines():
  parts=row.strip().split();k=parts.pop(0)
  while k not in D:k+=' '+parts.pop(0)
  alias(k,*(s.translate(str.maketrans('ae','ае')) for s in parts))
 def add(source,index,topic,title,domain,key,help=''):
  assert key in D,key
  site,url=sources[source]
  if not help:help={'hero':'Кто этот герой?','spell':'Название умения или его прозвище','team':'Название команды','player':'Ник игрока','item':'Название предмета','world':'Название руны','fact':'Короткий ответ','lore':'Имя героя по лору'}.get(domain,'Короткий ответ')
  Q.append(dict(g='web',k=topic,t=title,a=[key],s=help+' · RU / EN',domain=domain,topic=topic,ref=[site,url,str(index)]))
 # Names are separate targets: entering the title shown in the question must not score.
 for row in '''73 Razzil_Darkbrew РаззилДаркбрю раззил разил razzil
68 Kaldr Калдр кальдр
2 Mogul_Khan МогулХан могул могулкан mogul
3 Atropos Атропос
38 Karroch Каррох карок карох
4 Strygwyr Стригвир стригвыр стригвер
62 Gondar Гондар
78 Mangix Мангикс мангикс
99 Rigwarl Ригварл ригвар
61 Black_Arachnia ЧернаяАрахния арахния блекарахния блекарaхния
96 Bradwarden Брэдварден брадварден
51 Rattletrap Раттлтрап ратлтрап ратлтрэп
5 Rylai Рилай рилай рилая райлай
55 Ish'kafel Ишкафель ишкафел
43 Krobelus Кробелус кроба
69 Lucifer Люцифер люцифeр
49 Davion Дэвион давион дэйвион
6 Traxex Траксекс тракса траксес
107 Kaolin Каолин
7 Raigor Райгор райгорстоунхуф raigorstonehoof
106 Xin Син ксин зин
58 Aiushtha Аюшта айушта аишта
41 Darkterror Дарктеррор дарктерор
72 Aurel Аурел аурель аурелвлайку aurelvlaicu
8 Yurnero Юрнеро юрнэро ярнеро
90 Ezalor Эзалор изалор
104 Tresdin Тресдин трэcдин
31 Ethreain Этреин этрейн итреин
54 N'aix Найкс наикс
80 Sylla Силла силла
77 Banehallow Бейнхаллоу бейнхоллоу бэйнхаллоу
89 Slithice Слитис слитайс слитисс
36 Rotund'jere Ротундджер ротунджер ротундджере
60 Balanar Баланар
76 Harbinger Харбингер харбинджер предвестник
44 Mortred Мортред мортра
12 Azwraith Азврайт азврат азраит азврайс
11 Nevermore Невермор невермор невер неверморе
75 Nortrom Нортром
35 Kardel_Sharpeye КарделШарпай кардел карделшарпай kardel
67 Mercurial Меркуриал меркуриал 
71 Barathrum Баратрум бара
17 Raijin_Thunderkeg РайдзинТандеркег райдзин райджин раиджин raijin
46 Lanaya Ланая ланайя ланаиа
29 Leviathan Левиафан левиатан
98 Rizzrack Риззрак ризрак ризрэк
34 Boush Боуш буш
83 Rooftrellen Руфтреллен руфтрелен
95 Jah'rakal Джаракал джаракал
20 Shendelzare Шендельзар шенделзар шендельзаpе шенделзара
40 Lesale_Deathbringer ЛесалСмертоносец лесал лесале лесалдесбрингер lesale
37 Demnok Демнок демнокланник demnoklannik
63 Skitskurr Скитскур скитскурр скитскар
21 Lyralei Лиралей лиралай лиралея лирали
112 Auroth Аурот ауроф аурос
30 Zharvakko Жарвакко жарвако
42 Ostarion Остарион
84 Aggron_Stonebreak АггронСтоунбрейк агрон аггрон aggron аггронстоунбрейк
57 Purist_Thunderwrath ПуристТандерврас пурист пуристтандерврат purist
110 Icarus Икар икарус
39 Akasha Акаша акаша
16 Crixalis Криксалис крикзалис
27 Rhasta Раста раста
101 Dragonus Драгонус драгонус'''.splitlines():
  h,n,*words=row.split();n=n.replace('_',' ');words=[w.lower().translate(str.maketrans('acpe','асре')) if re.search('[а-яА-Я]',w)else w for w in words if w!='спектра'];alias(h,n,*words)
  key=put('l'+n,n,' '.join(words));add('L',D[h][0],'Лор','Как зовут героя '+D[h][0]+'?', 'lore',key,'Имя по лору, не игровой титул')
 for row in '''7 Echo Slam
18 God's Strength
19 Grow
23 Ghostship
38 Primal Roar
49 Elder Dragon Form
59 Life Break
73 Chemical Rage
78 Primal Split
83 Overgrowth
51 Hookshot
57 Guardian Angel
91 Relocate
96 Stampede
98 Chakram
99 Warpath
100 Walrus PUNCH!
103 Earth Splitter
2 Culling Blade
14 Dismember
16 Epicenter
29 Ravage
42 Reincarnation
54 Infest
69 Doom
71 Nether Strike
77 Shapeshift
81 Phantasm
85 Flesh Golem
97 Reverse Polarity
102 Borrowed Time
1 Mana Void
6 Marksmanship
8 Omnislash
9 Moonlight Shadow
20 Nether Swap
35 Assassinate
46 Psionic Trap
48 Eclipse
62 Track
70 Enrage
72 Call Down
80 True Form
89 Song of the Siren
95 Battle Trance
4 Rupture
11 Requiem of Souls
15 Eye of the Storm
41 Chronosphere
44 Coup de Grace
47 Viper Strike
63 Time Lapse
82 Divided We Stand
88 Vendetta
93 Shadow Dance
94 Stone Gaze
5 Freezing Field
13 Dream Coil
17 Ball Lightning
21 Focus Fire
22 Thundergod's Wrath
25 Laguna Blade
27 Mass Serpent Ward
34 Rearm
53 Wrath of Nature
64 Macropyre
66 Hand of God
75 Global Silence
84 Multicast
86 Spell Steal
87 Static Storm
90 Spirit Form
101 Mystic Flare
3 Fiend's Grip
31 Chain Frost
26 Finger of Death
30 Death Ward
33 Black Hole
36 Reaper's Scythe
37 Chaotic Offering
39 Sonic Wave
43 Exorcism
45 Life Drain
52 Pulse Nova
55 Wall of Replica
65 Flaming Lasso
68 Ice Blast
74 Invoke
76 Sanity's Eclipse
79 Demonic Purge
92 Summon Familiars'''.splitlines():
  h,n=row.split(' ',1);k=spells.get(norm(n))
  if k not in byhero[h] or h=='69':continue
  add('U',D[h][0],'Ульты','Как называется ульт '+D[h][0]+'?', 'spell',k,'Классическая ульта · без талантов и улучшений')
 third=['Scythe Gaming:сайз сайзгейминг scythe коса','LGD Gaming:лгд лгдгейминг lgd','Orange Esports:оранж орандж оранжеспортс orange','Evil Geniuses','LGD Gaming','Evil Geniuses','LGD.Forever Young:лгдфореверанг лфу лфй lfy lgdfy лгдфореверьянг','Evil Geniuses','PSG.LGD','Team Secret','Team Liquid','LGD Gaming','Tundra Esports']
 for n,(first,second) in enumerate(finals):
  year=2011+n+(n>=9);bronze,_,words=third[n].partition(':');put('x'+bronze,bronze,words)
  for rank,team in enumerate([first,second,bronze],1):
   title=['Кто поднял Аегис чемпионов','Какая команда уступила в гранд-финале','Кто занял третье место'][rank-1]
   add('T',str(year)+' · '+str(rank),'Турниры',f'{title} на TI{n+1} ({year})?', 'team','x'+team)
   if year==2013 and rank==1:Q[-1]['archive']=[*sources['R'],'1k6q92']
 for row in '''2011 ArtStyle Иван_Антонов Ivan_Antonov
2011 Dendi Данил_Ишутин Danil_Ishutin дендик даня
2011 XBOCT Александр_Дашкевич Oleksandr_Dashkevych
2011 Puppey Клемент_Иванов Clement_Ivanov
2011 LighTofHeaveN Дмитрий_Куприянов Dmitriy_Kupriyanov
2013 Akke Йоаким_Актерхалл Joakim_Akterhall
2013 EGM Йерри_Лундквист Jerry_Lundkvist
2013 Loda Йонатан_Берг Jonathan_Berg
2013 s4 Густав_Магнуссон Gustav_Magnusson
2013 AdmiralBulldog Хенрик_Анберг Henrik_Ahnberg
2015 Fear Клинтон_Лумис Clinton_Loomis
2015 SumaiL Сумаил_Хассан Sumail_Hassan
2015 UNiVeRsE Саахил_Арора Saahil_Arora
2015 Aui_2000 Куртис_Линг Kurtis_Ling
2015 ppd Питер_Дагер Peter_Dager
2017 MATUMBAMAN Лассе_Урпалайнен Lasse_Urpalainen
2017 Miracle- Амер_аль-Баркави Amer_Al-Barkawi
2017 MinD_ContRoL Иван_Иванов Ivan_Ivanov
2017 GH Марун_Мерей Maroun_Merhej
2017 KuroKy Куро_Тахасоми Kuro_Takhasomi
2018 ana Анатан_Фам Anathan_Pham
2018 Topson Топиас_Таавитсайнен Topias_Taavitsainen
2018 Ceb Себастьян_Дебс Sébastien_Debs
2018 JerAx Йессе_Вайникка Jesse_Vainikka
2018 N0tail Йохан_Сундштайн Johan_Sundstein
2021 Yatoro Илья_Мулярчук Illya_Mulyarchuk
2021 TORONTOTOKYO Александр_Хертек Alexander_Khertek
2021 Collapse Магомед_Халилов Magomed_Khalilov
2021 Mira Мирослав_Колпаков Myroslav_Kolpakov
2021 Miposhka Ярослав_Найденов Yaroslav_Naidenov
2022 skiter Оливер_Лепко Oliver_Lepko
2022 Nine Леон_Кирилин Leon_Kirilin
2022 33 Нета_Шапира Neta_Shapira
2022 Saksa Мартин_Саздов Martin_Sazdov
2022 Sneyking У_Цзинцзюнь Wu_Jingjun
2023 Larl Денис_Сигитов Denis_Sigitov
2024 miCKe Майкл_Ву Michael_Vu
2024 Nisha Михал_Янковский Michał_Jankowski
2024 Boxi Самуэль_Сван Samuel_Svahn
2024 iNSaNiA Айдын_Саркои Aydin_Sarkohi'''.splitlines():
  yr,n,ru,en,*words=row.split()
  add('P',yr+' · '+en.replace('_',' '),'Игроки',f'Под каким ником {ru.replace("_"," ")} выиграл TI в {yr} году?', 'player','x'+n,en.replace('_',' ')+' · напиши ник')
 for row in Path('source/questions.tsv').read_text().splitlines():
  if not row:continue
  src,cat,dom,ans,title,*hint=row.split('|')
  if dom=='fact':
   n,ws=ans.split(':');key=put('f'+n,n,ws)
  elif dom=='spell':key=spells[norm(ans)]
  else:key=ans
  add(src[0],src[1:],cat,title,dom,key,*hint)
  if src=='M25':Q[-1]['archive']=[*sources['R'],'1k2l3c']
 Path('SOURCES.md').write_text('# Dota Dig v5 · Источники\n\nФакты из викторин пересказаны для свободного ввода. Номера указывают на исходные вопросы, имена и годы — на строки таблиц. Адаптированные варианты и русский словарь не являются официальным переводом. Сверка способностей: [OpenDota](https://github.com/odota/dotaconstants), снимок из v4. Исторические турниры до TI13.\n\nВспомогательный материал к вопросу про хук на фонтан: [запись 1k2l3c в архиве r/DotA2](https://github.com/swam92/datasetsProject/blob/master/data/DotA2.csv), [оригинал треда](https://www.reddit.com/r/DotA2/comments/1k2l3c/). Победитель TI3: запись 1k6q92 того же архива. Использован архив, не прямой доступ к Reddit.\n\n'+''.join(f"- {z['t']} → {D[z['a'][0]][0]} — [{z['ref'][0]}, {z['ref'][2]}]({z['ref'][1]})\n" for z in Q if z['g']=='web'))
 return sources
