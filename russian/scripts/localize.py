import json,re,os,shutil,glob
B=os.getcwd(); FS=B+'/fonts/node_modules/@fontsource'
CYR='U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'
NUM=[('тысяча девятьсот тридцать втором','1932-м'),('Двадцать тысяч','20 000'),('сорок втором','1942-м'),('сорок пять кило','45 кило'),('сорок пять метров.','45 метров.'),('пятьдесят четыре года.','54 года.'),('Пятьдесят четыре года,','54 года,'),('тысяча девятьсот двенадцатом','1912-м'),('тридцатом километре','30-м километре'),('тысяча девятьсот шестьдесят седьмом,','1967-м,'),('семьдесят пять лет,','75 лет,'),('восемь месяцев,','8 месяцев,'),('шесть дней,','6 дней,'),('пять часов,','5 часов,'),('тридцать две минуты','32 минуты'),('двадцать целых три десятых секунды.','20,3 секунды.'),('две тысячи седьмом','2007-м'),('ста семидесяти','170'),('восемьдесят пятом','1985-м'),('тысяча восемьсот семьдесят шестом','1876-м'),('девяносто на','90 на'),('тысяча девятьсот шестом','1906-м'),('четыре тысячи две марки','4002 марки'),('тридцать семь пфеннигов.','37 пфеннигов.'),('тысяча пятьсот десятом.','1510-м.'),('тысяча четыреста сорок первом.','1441-м.'),('шестьдесят девять лет','69 лет'),('две тысячи десятом','2010-м'),('тысяча девятьсот сорок восьмом','1948-м'),('семьдесят шесть бобров','76 бобров'),('семьдесят шесть.','76.'),('семьдесят пять.','75.'),('тысяча девятьсот семидесятом','1970-м'),('восемь тонн,','8 тонн,'),('четырёхстах метрах.','400 метрах.'),('Двести лет','200 лет'),('пятнадцать литров','15 литров'),('Девятнадцать курсантов','19 курсантов'),('Пятьдесят шестой год.','1956 год.'),('пятнадцать минут.','15 минут.'),('сто долларов.','100 долларов.')]
NUM.sort(key=lambda x:-len(x[0]))
def words(n):
    out=[]
    for li,l in enumerate(json.load(open(f'out/{n}.json'))):
        W=l['words']; i=0
        while i<len(W):
            for a,b in NUM:
                k=len(a.split())
                if ' '.join(w['t'] for w in W[i:i+k])==a:
                    c=b.split(); s,e=W[i]['s'],W[i+k-1]['e']
                    # last display word keeps its own spoken time
                    if len(c)==2 and k>1: out+=[dict(text=c[0],start=s,end=W[i+k-2]['e'],line=li),dict(text=c[1],start=W[i+k-1]['s'],end=e,line=li)]
                    else: out.append(dict(text=c[0],start=s,end=e,line=li))
                    i+=k; break
            else:
                t=W[i]['t']
                if t in '—': pass
                else: out.append(dict(text=t.replace('«','').replace('»',''),start=W[i]['s'],end=W[i]['e'],line=li))
                i+=1
    return [dict(w,line=str(w['line'])) for w in out]
os.makedirs('words',exist_ok=True)
N=['emu','wojtek','swiss','marathon','meat','koepenick','tree','beavers','whale','eggnog','plane']
for n in N: json.dump(words(n),open(f'words/{n}.json','w'),ensure_ascii=False,indent=0)
def sub(f,pairs):
    s=open(f).read()
    for a,b in pairs:
        if a not in s: print('MISSING',os.path.basename(f),a); continue
        s=s.replace(a,b)
    open(f,'w').write(s)
# ---------- Remotion project
P=B+'/remotion'; shutil.rmtree(P,ignore_errors=True); os.makedirs(P+'/public/fonts'); shutil.copytree('src/swiss/src',P+'/src'); shutil.copytree('src/marathon/src/absurd',P+'/src/absurd')
for f in ('tsconfig.json','remotion.config.ts','package.json'): shutil.copy('/home/user/vensssl/'+f,P)
os.symlink('/home/user/vensssl/node_modules',P+'/node_modules')
for n,d,src in (('emu','emu','emu'),('wojtek','wojtek','wojtek'),('swiss','swiss','swiss'),('marathon','absurd-01','marathon')):
    os.makedirs(f'{P}/public/{d}'); shutil.copy(f'words/{n}.json',f'{P}/public/{d}/words.json'); shutil.copy(f'mix/{n}.wav',f'{P}/public/{d}/audio.wav'); shutil.copy(f'src/{src}/public/{d}/timing.json',f'{P}/public/{d}/timing.json')
ff=[('Anton','oswald','700','400'),('Patrick Hand','pangolin','400','400')]
css=''
for fam,pk,w,as_ in ff:
    shutil.copy(f'{FS}/{pk}/files/{pk}-cyrillic-{w}-normal.woff2',P+'/src/'); css+=f"@font-face{{font-family:'{fam}';font-weight:{as_};src:url('./{pk}-cyrillic-{w}-normal.woff2') format('woff2');unicode-range:{CYR};}}\n"
shutil.copy(f'{FS}/patrick-hand/files/patrick-hand-latin-400-normal.woff2',P+'/src/'); css+="@font-face{font-family:'Patrick Hand';font-weight:400;src:url('./patrick-hand-latin-400-normal.woff2') format('woff2');unicode-range:U+0000-00FF,U+2000-206F,U+25C0;}\n"
open(P+'/src/ru.css','w').write(css)
r=open(P+'/src/Root.tsx').read(); r='import "./ru.css";\nimport { Absurd01, ABSURD_01_FRAMES } from "./absurd/Absurd01";\n'+r.replace('<Composition id="EmuWar"','<Composition id="Absurd01" component={Absurd01} width={1080} height={1920} fps={FPS} durationInFrames={ABSURD_01_FRAMES} />\n  <Composition id="EmuWar"'); open(P+'/src/Root.tsx','w').write(r)
for f in glob.glob(P+'/src/**/*.tsx',recursive=True):
    s=open(f).read(); s0=s
    s=re.sub(r'import "@fontsource/patrick-hand[^"]*";\n','',s)
    s=s.replace('document.fonts.load(f)','document.fonts.load(f, "Aa1 АаЁё")')
    if 'const GROUPS' in s: s=s.replace('if (cur.length >= 3 || /[.,!?…:]$/','if (cur.length >= 3 || (ws[i + 1] && [...cur, ws[i + 1]].map((x) => x.text).join(" ").length > 18) || /[.,!?…:]$/').replace('fontSize: 96,','fontSize: 88,')
    if s!=s0: open(f,'w').write(s)
S=P+'/src/'
sub(S+'brand/archive.tsx',[('label="FILES"','label="ДЕЛА"'),('>ABSURD ARCHIVE</div>','>АБСУРД АРХИВ</div>'),('>FILE #{file} · TRUE STORY<','>ДЕЛО №{file} · РЕАЛЬНАЯ ИСТОРИЯ<'),('FOLLOW FOR MORE ABSURD FILES','ПОДПИШИСЬ: ДАЛЬШЕ БОЛЬШЕ АБСУРДА'),('paintOrder: "stroke" }}>ABSURD</div>','paintOrder: "stroke" }}>АБСУРД</div>'),('>FILE #{file','>ДЕЛО №{file')][:4]+[('paintOrder: "stroke" }}>ABSURD</div>','paintOrder: "stroke" }}>АБСУРД</div>'),('>FILE #{file','>ДЕЛО №{file')])
s=open(S+'brand/archive.tsx').read(); i=s.index('export const Wordmark') if 'export const Wordmark' in s else 0; j=s.index('BrandEndCard'); k=s[i:j]; k2=re.sub(r'(>\s*)ARCHIVE(\s*<)',r'\1АРХИВ\2',k); print('ARCHIVE in wordmark', k!=k2); open(S+'brand/archive.tsx','w').write(s[:i]+k2+s[j:])
sub(S+'wojtek/scenes.tsx',[('"PROMOTED!"','"ПОВЫШЕН!"'),('"WOJTEK!"','"ВОЙТЕК!"'),('>NO PETS!<','>БЕЗ ЗВЕРЕЙ!<'),('>by order of HQ<','>приказ штаба<'),(">SOLDIER'S<",'>СОЛДАТСКАЯ<'),('>PAY BOOK<','>КНИЖКА<'),('>NAME: <','>ИМЯ: <'),('>WOJTEK<','>ВОЙТЕК<'),('>RANK: <','>ЗВАНИЕ: <'),('>PRIVATE<','>рядовой<'),('>SPECIES: <','>ВИД: <'),('>yes<','>да<'),('text="DRAFTED"','text="ПРИЗВАН"'),('"No. 22 – 0442"','"№ 22 – 0442"'),('>DROPPED: <','>УРОНИЛ: <'),('"CORPORAL"','"КАПРАЛ"'),('"CHAMPION"','"ЧЕМПИОН"')])
sub(S+'wojtek/art.tsx',[('>45 KG<','>45 КГ<')])
sub(S+'swiss/scenes.tsx',[('>AUSTRIA<','>АВСТРИЯ<'),('>FRANCE<','>ФРАНЦИЯ<'),('>ITALY<','>ИТАЛИЯ<'),('>Lake Constance<','>Боденское озеро<'),('>SWITZERLAND<','>ШВЕЙЦАРИЯ<'),('>neutral!<','>нейтральна!<'),('size={34}>LIECHTENSTEIN<','size={34}>ЛИХТЕНШТЕЙН<'),('>(tiny)<','>(крошечный)<'),('size={40}>N<','size={40}>С<'),('>50 km<','>50 км<'),('"INVADED"','"ВТОРЖЕНИЕ"'),('>moo?<','>му?<'),('"OOPS"','"УПС"'),('>SPOKESMAN<','>ПРЕСС-СЕКРЕТАРЬ<'),('label="NEWS"','label="НОВОСТИ"'),('label="TV1"','label="ТВ1"'),('"NO HARM"','"ПУСТЯКИ"'),('◀◀ REWIND','◀◀ НАЗАД'),('>YEAR<','>ГОД<'),('>HISTORY<','>ИСТОРИЯ<'),('"AGAIN?!"','"ОПЯТЬ?!"'),('>BORDER<','>ГРАНИЦА<'),('"OOPS (AGAIN)"','"УПС (ОПЯТЬ)"'),('>LIECHTENSTEIN ARMY<','>АРМИЯ ЛИХТЕНШТЕЙНА<'),('>Gone since<','>Ушла в<'),('>1868<','>1868-м<'),('"0 SOLDIERS"','"0 СОЛДАТ"'),('"VADUZ 3 km"','"ВАДУЦ 3 км"')])
sub(S+'absurd/scenes.tsx',[('>STOCKHOLM<','>СТОКГОЛЬМ<'),('lineHeight: 1 }}>YEARS<','lineHeight: 1 }}>ГОДА<'),('>FOR ONE MARATHON<','>НА ОДИН МАРАФОН<'),('>TEAM JAPAN · BIB 822<','>ЯПОНИЯ · № 822<'),('>OLYMPIC MARATHON · 14 JULY<','>ОЛИМПИЙСКИЙ МАРАФОН · 14 ИЮЛЯ<'),('>HALF DROPPED OUT<','>ПОЛОВИНА СОШЛА<'),('>STADIUM<','>СТАДИОН<'),('{km} KM<','{km} КМ<'),('“COULD I HAVE SOME WATER?”','«МОЖНО ВОДИЧКИ?»'),('☀ THE NEXT MORNING','☀ НА СЛЕДУЮЩЕЕ УТРО'),('>TOO EMBARRASSED<','>СЛИШКОМ СТЫДНО<'),('>TOKYO<','>ТОКИО<'),('>QUIETLY TOOK THE TRAIN HOME<','>ТИХО УЕХАЛ ДОМОЙ<'),('>STOCKHOLM POLICE · 1912<','>ПОЛИЦИЯ СТОКГОЛЬМА · 1912<'),('>SAKNAD<','>ПРОПАЛ<'),('>MISSING PERSON<','>РОЗЫСК<'),('Last seen near the 30 km mark.','Последний раз видели на 30-м км.'),('"STILL MISSING"','"НЕ НАЙДЕН"'),('>MÅL · FINISH<','>ФИНИШ<'),('>AGE<br />75<','>ЕМУ<br />75<'),('>OFFICIAL FINAL TIME<','>ИТОГОВОЕ ВРЕМЯ<'),('"YEARS"]','"ГОДА"]'),('"MONTHS"','"МЕСЯЦЕВ"'),('"DAYS"','"ДНЕЙ"'),('"HOURS"','"ЧАСОВ"'),('"MINUTES"','"МИНУТЫ"'),('"SECONDS"','"СЕКУНДЫ"'),('"WORLD\'S SLOWEST"','"САМЫЙ МЕДЛЕННЫЙ"'),('“IT WAS A LONG TRIP.”','«ПУТЬ БЫЛ ДОЛГИЙ»'),('"WIFE"','"ЖЕНА"'),('"KIDS"','"ДЕТЕЙ"'),('"GRANDKIDS"','"ВНУКОВ"'),('letterSpacing: 6 }}>ABSURD<','letterSpacing: 6 }}>АБСУРД<'),('>REAL HISTORY. NOT MADE UP.<','>ВСЁ БЫЛО НА САМОМ ДЕЛЕ<'),('>Follow for more<','>Подпишись, чтобы не пропустить<')])
sub(S+'absurd/Absurd01.tsx',[('>ABSURD<','>АБСУРД<'),('>HISTORY<','>АРХИВ<')])
# ---------- HyperFrames projects
HF=dict(meat='meat-rain',koepenick='koepenick',tree='christmas-tree')
FACE=''.join(f"@font-face{{font-family:'{n}';src:url('assets/{f}') format('woff2');font-weight:100 900;font-style:{st};unicode-range:{CYR};}}" for n,f,st in (('RuBlack','rubik.woff2','normal'),('RuSerif','playfair.woff2','normal'),('RuSerif','playfair-i.woff2','italic')))
T=dict(meat=[('>IT RAINED<','>ДОЖДЬ<'),('>MEAT<','>ИЗ МЯСА<'),('KENTUCKY &middot;','КЕНТУККИ &middot;'),('#s1-t2 { font-size: 206px','#s1-t2 { font-size: 150px'),('>90 m<','>90 м<'),('>45 m<','>45 м<'),('MUTTON?','БАРАНИНА?'),('VENISON?','ОЛЕНИНА?')],
koepenick=[('>THE FAKE<','>ФАЛЬШИВЫЙ<'),('>CAPTAIN<','>КАПИТАН<'),('K&Ouml;PENICK &middot;','К&#1025;ПЕНИК &middot;'),('>WILHELM VOIGT<','>ВИЛЬГЕЛЬМ ФОЙГТ<'),('>SHOPPING LIST<','>СПИСОК ПОКУПОК<'),('"OFFICER\'S CAP", "CAPTAIN\'S COAT", "SWORD", "WHITE GLOVES"','"ФУРАЖКА", "ШИНЕЛЬ", "САБЛЯ", "БЕЛЫЕ ПЕРЧАТКИ"'),('>SECOND-HAND SHOPS<','>СТАРЬЁВЩИКИ<'),('>+ OLD ARMY STORES<','>+ АРМЕЙСКИЕ ЛАВКИ<'),('>FOLLOW ME!<','>ЗА МНОЙ!<'),('>BERLIN 15 KM<','>БЕРЛИН 15 КМ<'),('>16 OCTOBER 1906<','>16 ОКТЯБРЯ 1906<'),('>MAYOR<','>БУРГОМИСТР<'),('>TREASURER<','>КАЗНАЧЕЙ<'),('>MARKS<','>МАРКИ<'),('>+ 37 PFENNIGS<','>+ 37 ПФЕННИГОВ<'),('"RECEIPT", 84','"РАСПИСКА", 84'),('Received from the town treasury','Получено из городской казны'),('of K\\u00f6penick, for official purposes:','Кёпеника на служебные нужды:'),('4,002 Marks 37 Pf.','4002 марки 37 пф.'),('Signed, 16 October 1906','Подпись, 16 октября 1906'),('von Malzahn, Captain','фон Мальцан, капитан'),('>PAID<','>ОПЛАЧЕНО<'),('>FAKE CAPTAIN<','>ЛЖЕКАПИТАН<'),('>HA HA!<','>ХА-ХА!<'),('>HA!<','>ХА!<'),('>KAISER WILHELM II<','>КАЙЗЕР ВИЛЬГЕЛЬМ II<'),('>PARDONED<','>ПОМИЛОВАН<'),('>by order of His Majesty<','>по указу Его Величества<'),('>the Kaiser<','>кайзера<'),('>FOLK HERO!<','>НАРОДНЫЙ ГЕРОЙ!<'),('font-size: 140px; color: #f2c14e; opacity: 0; }`','font-size: 88px; color: #f2c14e; opacity: 0; }`')],
tree=[('>WHO HAD THE FIRST<','>У КОГО БЫЛА ПЕРВАЯ<'),('>CHRISTMAS TREE?<','>ЁЛКА?<'),('>RIGA<','>РИГА<'),('>TALLINN<','>ТАЛЛИН<'),(' vs <',' или <'),(">WORLD'S FIRST?<",'>ПЕРВАЯ В МИРЕ?<'),('>69 YEARS<','>НА 69 ЛЕТ<'),('>EARLIER!<','>РАНЬШЕ!<'),('>THE BEST PART...<','>САМОЕ ЛУЧШЕЕ...<'),(">TALLINN'S MAYOR<",'>МЭР ТАЛЛИНА<'),(">RIGA'S MAYOR<",'>МЭР РИГИ<'),('>A SHORT TREE<','>МАЛЕНЬКАЯ ЁЛОЧКА<'),('>COME SEE<','>ПОСМОТРИ<'),('>THE HOME OF<','>НА РОДИНУ<'),('>THE TREE<','>ЁЛКИ<'),('>RIGA &#8594;<','>РИГА &#8594;<'),(">LATVIA'S TOURIST OFFICE<",'>ТУРОФИС ЛАТВИИ<'),('>IN TALLINN!<','>В ТАЛЛИНЕ!<'),(">RIGA'S MAYOR, LATER<",'>МЭР РИГИ, ПОЗЖЕ<'),('>FIRST TREE<','>ПЕРВАЯ ЁЛКА<'),('>NOBODY KNOWS<','>НИКТО НЕ ЗНАЕТ<'),('>EST. 1510<','>С 1510 г.<'),(">EUROPE'S OLDEST<",'>СТАРЕЙШАЯ В ЕВРОПЕ<'),('>CHRISTMAS TREE<span','>ЁЛКА<span'),('>*TRUST US<','>*ЧЕСТНОЕ СЛОВО<'),('>HUGE SUCCESS!<','>ОГРОМНЫЙ УСПЕХ!<'),('>TEAM <span','>ТЫ ЗА <span'),('<br/>OR TEAM <span','<br/>ИЛИ ЗА <span'),('font-family: "Playfair','font-family: "Playfair')])
os.makedirs('hf',exist_ok=True)
for n,d in HF.items():
    D=f'{B}/hf/{n}'; shutil.rmtree(D,ignore_errors=True); shutil.copytree(f'src/{n}/{d}',D)
    shutil.copy(f'{FS}/rubik/files/rubik-cyrillic-900-normal.woff2',D+'/assets/rubik.woff2'); shutil.copy(f'{FS}/playfair-display/files/playfair-display-cyrillic-700-normal.woff2',D+'/assets/playfair.woff2'); shutil.copy(f'{FS}/playfair-display/files/playfair-display-cyrillic-700-italic.woff2',D+'/assets/playfair-i.woff2')
    W=json.load(open(f'words/{n}.json')); json.dump([w for w in W if w['line']!='0'],open(D+'/assets/words_ru.json','w'),ensure_ascii=False)
    b=D+'/scripts/build.mjs'; sub(b,[t for t in T[n] if t[0]!=t[1]])
    s=open(b).read(); s,c=re.subn(r'const ws = words\.slice\(\d+\);','const ws = JSON.parse(fs.readFileSync(path.join(OUT, "assets/words_ru.json"), "utf8"));',s); assert c==1
    s=re.sub(r'font-size: 7[24]px; line-height: 1.05','font-size: 64px; line-height: 1.08',s)
    i=s.rindex('</head>'); s=s[:i]+'<style>'+FACE+'</style>\n'+s[i:]
    # the English narration, music and effects are replaced by the finished Russian mix
    open(b,'w').write(s)
    for f in glob.glob(D+'/scripts/*.mjs'):
        s=open(f).read(); s=s.replace('"Archivo Black", sans-serif','"Archivo Black", "RuBlack", sans-serif').replace('Archivo Black, sans-serif','Archivo Black, RuBlack, sans-serif').replace('Playfair Display, serif','Playfair Display, RuSerif, serif').replace('"Playfair Display", serif','"Playfair Display", "RuSerif", serif').replace('font-family="${ff}, serif"','font-family="${ff}, RuBlack, RuSerif, serif"').replace('>RATHAUS<','>РАТУША<').replace('>MARK<','>МАРКА<'); open(f,'w').write(s)
