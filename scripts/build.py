"""Genera episodes.json a partir dels feeds bruts i les dates assignades a mà
(../historia-pendents/internacional). Ús: python3 scripts/build.py"""
import json,re,pathlib,difflib
A=pathlib.Path(__file__).resolve().parents[1]; B=A.parent/'historia-pendents/internacional'
L=lambda f:json.loads((B/f).read_text())
def dates(f):
    for e in (B/f).read_text().replace('\n',';').split(';'):
        p=e.split()
        if not p: continue
        i,_,j=p[0].partition('..')
        if j: yield from ([str(k),*p[1:]] for k in range(int(i),int(j)+1))
        else: yield p
fmt=lambda a,b:str(a) if a==b else f'{a}-{b}'
def https(u): return u.replace('http://','https://').replace('/proto/http/','/proto/https/') if u else u
def net(d):
    d=re.split(r'\n\s*(?:With\b|Producers?:|Presenter:|In Our Time is a BBC)',d)[0]
    return re.sub(r'\s*\n\s*',' ',d).strip()
TITOL=re.compile(r'Professor|Lecturer|Fellow|Reader|Universit|College|Author|Director|Emerit|Chair|Head of|Research|Curator|Senior|Writer|Historian|Museum|School|Institute|Dean|Editor|Producer|Journalist| of | at |Critic|Master|President|Poet|Biographer|Keeper',re.I)
def guests(d):
    m=re.search(r'\n\s*With:?\s*\n(.*?)(?:Producer|In Our Time is|Reading list|$)',d,re.S)
    if not m: return []
    return [l for l in (x.strip(' .,:') for x in m[1].split('\n')) if 2<=len(l.split())<=5 and not TITOL.search(l) and l[0].isupper()][:4]
o=[]
def add(src,fmtt,x,a,b,**k):
    if x.get('seg'): k['durada']=x['seg']
    k={c:v for c,v in k.items() if v}
    o.append(dict(podcast=src,format=fmtt,data_historica=fmt(a,b),**k))
iot=L('iot-brut.json')
for p in dates('iot-dates.txt'):
    x=iot[int(p[0])]
    add('in-our-time','podcast',x,int(p[1]),int(p[-1]),id=x['enllac'].rsplit('/',1)[1],titol=x['titol'],data_emissio=x['data'],descripcio=net(x['descripcio']),ponents=guests(x['descripcio']),enllac=https(x['enllac']),audio=https(x['audio']))
S={'foc':('fall-of-civilizations','documentary','foc-brut.json'),'obj':('100-objects','podcast','obj-brut.json')}
for p in dates('altres-dates.txt'):
    s,f,j=S[p[0]]; i=int(p[1]); x=L(j)[i]
    t=re.sub(r'^\d+\.\s*','',x['titol'])
    add(s,f,x,int(p[2]),int(p[-1]),id=str(i+1),num=i+1 if s=='100-objects' else int(re.match(r'\d+',x['titol'])[0]),titol=t,data_emissio=x['data'],descripcio=net(x['descripcio']),enllac=https(x['enllac']) or 'https://fallofcivilizationspodcast.com/',audio=https(x['audio']))
# Pòdcasts amb un feed cadascun: clau → (font, adreça del programa, per si el capítol no en té de pròpia)
P={'hor':('history-of-rome','https://historyofrome.libsyn.com/'),'rev':('revolutions','https://revolutionspodcast.libsyn.com/'),
   'trih':('rest-is-history','https://therestishistory.com/'),'emp':('empire','https://empirepoduk.com/'),
   'anc':('the-ancients','https://shows.acast.com/the-ancients'),'med':('gone-medieval','https://shows.acast.com/gone-medieval'),
   'toh':('tides-of-history','https://art19.com/shows/tides-of-history'),'ydtm':('youre-dead-to-me','https://www.bbc.co.uk/programmes/p07mdbhg'),
   'ppf':('past-present-future','https://www.ppfideas.com/'),
   'byz':('history-of-byzantium','https://thehistoryofbyzantium.com/'),'egy':('history-of-egypt','https://www.patreon.com/cw/egyptpodcast'),
   'per':('history-of-persia','https://historyofpersiapodcast.com/'),'chp':('china-history','https://teacup.media/chinahistorypodcast'),
   'ohp':('ottoman-history','https://www.ottomanhistorypodcast.com/'),'afr':('africa-past-present','https://afripod.aodl.org/'),
   'his':('historias','https://www.secolas.org/'),'lit':('literature-and-history','https://literatureandhistory.com/'),
   'gre':('gresham-college','https://www.gresham.ac.uk/'),'fob':('the-forum','https://www.bbc.co.uk/programmes/p004kln9'),
   'sym':('stuff-you-missed','https://www.iheart.com/podcast/stuff-you-missed-in-history-cl-21124503/'),'jap':('history-of-japan','https://historyofjapan.libsyn.com/'),
   'htd':('history-that-doesnt-suck','https://www.htdspodcast.com/')}
# Africa Past & Present només titula «Episode 12:»: els títols són nostres, fets a partir de la descripció
TIT={'afr':L('afr-titols.json')}
PROMO=re.compile(r"live tour|on tour this|see them live|lrb\.me|LRB Empire|goalhanger|left peg|\d+% off|with code +[A-Z]{4}|sale ends|to download, go to|on the go with your mobile|be the first to know|a production (?:by|for)|production for bbc|it.s called past lives|brand-new history show|i wrote a book|you can pre-?order|^pre-?order|get the verge|real person who lived in the past|christmas presents\?|rating and review|who don.t like history!|^know your power|^the history of egypt podcast:|^music:|https?://|www\.|\.com\b|@\w|#\w|subscri|sign up|patreon|\bad[- ]free|produced by|producers?\b|edited by|editor:|our book|book is now|is now available|tickets?\b|club\b|newsletter|learn more|privacy|advert|sponsor|wherever you get|listen (early|now)|join wondery|history hit|^more$|see omnystudio|follow us|twitter|instagram|theme music|audio (engineer|production)|artlist|epidemic sound|all music|vote for|bonus episode|out now|next time:?$|coming (up|next)|available now|gift (?:card|subscription|voucher)|discount|promo code|free trial|research(ed|er) by|written by|presented by|hosted on acast|brought to you by|listener survey|airwave podcast|script and research|script by|next time on|new podcast|new show|hosted by:|social media|on social|megaphone\.fm|adchoices|youtube:|click for more",re.I)
def sinopsi(d):
    d=re.sub(r'^\s*(?:Episode \d+\s+)?(?:with|featuring)\b.{0,400}?(?:Download the (?:podcast|episode)[^\n]*?Sound[Cc]loud|\|)\s*','',d,count=1,flags=re.S)
    d=re.sub(r'(?i)«\s*click for more\s*»|Visit megaphone\.fm/adchoices|Hosted on Acast\..*','',d)
    d=re.sub(r'\*The Rest Is History LIVE[^\n]*','',d,flags=re.I)
    d=re.split(r'\n?\s*(?:Episode \d+ (?:Quiz|Transcription)|Bonus Content:|The transcript and downloadable versions|Gresham College has (?:been )?(?:giving|offered|offering)|A lecture by\b|This lecture was recorded|Support the show|Support Gresham)',d)[0]
    d=re.split(r'\n\s*(?:[-_*]{3,}|For more|You can listen|MORE\b|Producer|Hosted by|Written by|Research by|Gone Medieval is|The Ancients is|Presented by)',d)[0]
    t=' '.join(f for l in d.split('\n') for f in re.split(r'(?<=[.!?…])\s+(?=[A-Z“"‘])',l.strip()) if f and not PROMO.search(f))
    t=re.sub(r'«?\s*Click for More\s*»?|\[…\]|^(?:iTunes|[\s|]|Google ?Play|Sound[Cc]loud|Feed)+','',t)
    t=re.sub(r'[\s_*-]{3,}',' ',t).strip(' _*-')
    if len(t)>700: t=t[:700].rsplit(' ',1)[0].rstrip(' ,;:–-')+'…'
    return t if len(t)>25 else ''
# Stuff You Missed i History of Japan: fora bibliografia, notes i avisos. Si tot sembla promoció («Tune in to learn more…»), es deixa el text net
def retalla(d):
    return re.split(r'\s*(?:Learn more about your ad-?\s?choices|See omnystudio|Read the show notes|\bResearch:|[Ss]how notes?\s+(?:are |is )?(?:available )?here|Sources, show notes|Show notes and episode transcript|Here.s a link to (?:the|our) show notes|Here are the show notes|You can read the show notes|(?:You can )?[Ll]isten to the episode here)',d)[0].strip()
def titol(k,t):
    t=re.sub(r'\s+',' ',t).strip()
    if k=='jap':
        m=re.match(r'Episol?de (\d+)\s*[-–]?\s*',t)
        if m: return m[1],t[m.end():].strip()
    if k in('trih','emp','hor','rev'):
        m=re.match({'trih':r'(\d+)\s?[.:]\s*','emp':r'(\d+)\.\s*','hor':r'(\d{3}[a-e]?)[-:]\s*','rev':r'(\d+\.\d+[a-z]?)\s?-?\s*'}[k],t)
        if m: return m[1].lstrip('0') if k=='hor' else m[1],t[m.end():].strip()
    if k=='htd':
        m=re.match(r'(\d+):\s*',t)
        if m: return m[1],t[m.end():].strip()
    m=k in('byz','per','lit','his','egy','afr') and re.match(r'(?:(?:Byzantine Stories,? |Backer Rewards )?(?:Episode|Historias) )?(\d+(?:\.\d+)?[a-f]?)\s?[-–:.]\s*',t)
    if m and not t.startswith(('Byzantine Stories','Backer Rewards')): return m[1].lstrip('0'),t[m.end():].strip()
    if k=='byz': t=re.sub(r'^(?:Byzantine Stories|Backer Rewards),? Episode \d+\s*[-–]\s*','',t)
    if k=='his': t=re.sub(r'^Historias \d+\s*[-–]?\s*','',t)
    return None,t
for k,(font,web) in P.items():
    b=L(k+'-brut.json')
    for p in dates(k+'-dates.txt'):
        x=b[int(p[0])]; num,t=titol(k,x['titol'])
        if k in TIT: num,t=re.sub(r'\D','',x['titol']),TIT[k][p[0]]
        u=x['audio']
        if not u: continue
        link=x['enllac'] or web
        de=x['descripcio']
        if k in('sym','jap'): de=retalla(de)
        if k=='htd': de=re.split(r'\s*_{3,}|\s*Connect with us on',de)[0]
        sin=sinopsi(de) or (re.sub(r'\s+',' ',de)[:700] if k in('sym','jap') and len(de)>25 else '')
        pid=re.sub(r'\W+','-',x['guid']).strip('-')[-40:] or p[0]
        add(font,'lecture' if k=='gre' else 'podcast',x,int(p[1]),int(p[-1]),id=pid,num=num,titol=t,data_emissio=x['data'],descripcio=sin,enllac=https(link),audio=https(u.split('?')[0]))
y=L('yale-brut.json'); CURS={}
for p in dates('yale-dates.txt'):
    x=y[int(p[0])]
    c,_,prof=x['curs'].partition(' with ')
    if not prof: prof,_,c=x['curs'].partition(': ')
    t=re.sub(r'^Timothy Snyder: (The )?Making of Modern Ukraine\.\s*Class\s*\d+[.:]\s*|^\d+\.\s*|^The Early Middle Ages, 284--1000: ','',x['titol']); t=re.sub(r'^The Early Middle Ages, 284--1000: ','',t)
    c=c.replace('--','–').replace('Civiliization','Civilization')
    add('yale','lecture',x,int(p[1]),int(p[-1]),id=x['id'],titol=f'{c}: {t}' if re.match(r'(Course |General )?Introduction',t) else t,curs=c,ponents=[prof],enllac='https://www.youtube.com/watch?v='+x['id'],youtube=x['id'])
# Redifusions: mateixa font, mateix títol i número i descripció semblant; es queda la més recent
vist={}
for e in sorted(o,key=lambda e:e.get('data_emissio') or ''):
    vist.setdefault((e['podcast'],e['titol'].lower()),[]).append(e)
fora=[a for l in vist.values() for a,b in zip(l,l[1:]) if a['podcast']!='yale' and a.get('num')==b.get('num')
      and difflib.SequenceMatcher(None,a.get('descripcio','')[:300],b.get('descripcio','')[:300]).ratio()>.6]
print('redifusions tretes:',[e['titol'] for e in fora]); treu={id(e) for e in fora}; o=[e for e in o if id(e) not in treu]
# Dins de cada font, en l'ordre d'emissió o de numeració: desempata els capítols que comencen el mateix any
def ordre(e):
    m=re.match(r'(\d+)(?:\.(\d+))?([a-z]?)',str(e.get('num') or ''))
    return (int(m[1]),int(m[2] or 0),m[3]) if m else (0,0,'')
o.sort(key=ordre)
ids=[(e['podcast'],e['id']) for e in o]; assert len(ids)==len(set(ids))
import sys; sys.path.insert(0,str(pathlib.Path(__file__).parent)); import tags; tags.posa(o)
(A/'episodes.json').write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')))
# Per al web: primer la llista (list.json) i, en segon pla, el detall que pesa (details.json), en el mateix ordre
import hashlib
js=lambda x: json.dumps(x,ensure_ascii=False,separators=(',',':'))
det=js([[e.get('descripcio',''),e['enllac']] for e in o]); v=hashlib.sha1(det.encode()).hexdigest()[:10]
(A/'details.json').write_text(det)
(A/'list.json').write_text(js({'v':v,'e':[{k:x for k,x in e.items() if k not in('descripcio','enllac')} for e in o]}))
import collections; print(len(o),collections.Counter(e['podcast'] for e in o),'sense descripció:',sum('descripcio' not in e for e in o),'amb ponents:',sum('ponents' in e for e in o))
