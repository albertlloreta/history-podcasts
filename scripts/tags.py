"""tags.py: posa temes, regions i lloc a cada capítol, per paraules clau del títol i la descripció.

Vocabularis: llocs.txt, regions.txt i themes.txt. Correccions a mà: tags-fixes.json {"font:id": {camp: valor}}.
Ho crida build.py; tot sol, ensenya una mostra:  python3 scripts/tags.py [n]
"""
import json,re,pathlib,collections
D=pathlib.Path(__file__).parent
def linies(f): return [l for l in (D/f).read_text().splitlines() if l.strip() and not l.startswith('#')]
LL=[]
for l in linies('llocs.txt'):
    n,*x,la,lo,r=l.split('|'); x='|'.join(x) or re.escape(n)
    LL.append((n,re.compile(r'(?<!\w)(?:'+x+r')(?!\w)'),float(la),float(lo),r))
RG={l.split(':',1)[0]:re.compile(r'(?<!\w)(?:'+l.split(':',1)[1].strip()+r')(?!\w)') for l in linies('regions.txt')}
TM={l.split(':',1)[0]:re.compile(r'(?<!\w)(?:'+l.split(':',1)[1].strip()+r')(?!\w)',re.I) for l in linies('themes.txt')}

# Quan el text no diu on passa: regió i tema habituals de la font o del curs
FONT={'history-of-egypt':('NA','pol'),'history-of-byzantium':('PO EUS','pol'),'history-of-persia':('PO','pol'),'history-of-rome':('EUS','pol'),
 'china-history':('AO','pol'),'history-of-japan':('AO','pol'),'history-that-doesnt-suck':('AN','pol'),'stuff-you-missed':('','soc'),'ottoman-history':('PO','soc'),'africa-past-present':('AS','soc'),'historias':('AL','pol'),
 'past-present-future':('','fil pol'),'gone-medieval':('','soc'),'revolutions':('','pol'),'the-ancients':('','arqu'),'tides-of-history':('','soc'),
 'empire':('','pol'),'gresham-college':('','cul'),'the-forum':('','cul'),'literature-and-history':('','lit'),'100-objects':('','art arqu'),
 'rest-is-history':('','pol'),'in-our-time':('','fil'),'youre-dead-to-me':('','soc'),'fall-of-civilizations':('','pol')}
CURS={'The Civil War and Reconstruction':('AN','pol gue'),'The American Revolution':('AN','pol'),'Epidemics in Western Society Since 1600':('EUO AN','med soc'),
 'Introduction to Ancient Greek History':('EUS','pol'),'Early Modern England':('EUO','soc'),'European Civilization (1648-1945)':('EUO EUC','pol'),
 'France Since 1871':('EUO','pol'),'Roman Architecture':('EUS','arq art'),'The Making of Modern Ukraine':('EUE','pol'),'The Early Middle Ages, 284–1000':('EUS EUO','pol')}
# Sèries de Revolutions, per número
REV={'1':'EUO','2':'AN','3':'EUO','4':'AL','5':'AL','6':'EUO','7':'EUC EUO','8':'EUO','9':'AL','10':'EUE'}
# Fonts d'un sol món: la regió habitual hi és sempre
FIX={'history-of-egypt','history-of-byzantium','history-of-persia','history-of-rome','china-history','history-of-japan'}

U=r"(?:University|College|Institute|School|Museum|Library|Centre|Center|Press|Academy|Universit[àéy]\w*)"
AFIL=re.compile(rf"(?:{U} (?:of|at|for) (?:the )?[A-Z][\w'’.-]+(?:[ ,]+(?:(?:and|of|the|at|in) )*[A-Z][\w'’.-]+){{0,4}}|(?:[A-Z][\w'’.&-]+ ){{1,4}}{U}(?:,? [A-Z][\w-]+)?|\((?:[^()]*{U}[^()]*)\)|(?:Professor|Lecturer|Reader|Fellow|Chair|Curator)s?(?: Emeritus| Emerita)? (?:of|in|at) [^.;,]{{3,70}})")
SOROLL=re.compile(r"Melvyn Bragg|Tom Holland|The Rest Is History|History Hit|Gone Medieval|British Academy|William Dalrymple|English Heritage|(?:New York|Sunday|Financial) Times|American Elections? Special|Greg Jenner|BBC \w+( \d)?|Roman Catholic|Greek chorus|French (?:kiss|fries)|American Civil War|Roman numerals|Arabic numerals|John of Salisbury|Jack the Ripper")
SUB={'American Civil War':'Confederacy','Jack the Ripper':'London Victorian'}
def net(t): return AFIL.sub(' ',SOROLL.sub(lambda m:SUB.get(m[0],' '),t or ''))

def tags(e):
    p,t=e['podcast'],net(e['titol'])
    if p=='gresham-college': t=re.sub(r' - (?:Prof\w*|Dr|Sir|Lord)?\.? ?[A-Z][^-]*$','',t)
    c=e.get('curs') or ''; d=net(e.get('descripcio','')[:650])
    d=re.split(r'\bWith[:\s]+(?=[A-Z][\w’\'-]+ [A-Z])',d)[0] if p=='in-our-time' else d
    fr,ft=CURS.get(c) or FONT.get(p,('',''))
    if p=='revolutions': fr=REV.get(str(e.get('num') or '').split('.')[0],'')
    # lloc: al títol o, si no, al principi o repetit a la descripció
    ll=[]
    for n,x,la,lo,r in LL:
        a,b=len(x.findall(t)),list(x.finditer(d))
        if a or b: ll.append((6*a+len(b)+(1.5 if b and b[0].start()<220 else 0),n,la,lo,r))
    ll.sort(key=lambda z:-z[0])
    # regions
    s=collections.Counter()
    for r,x in RG.items():
        a,b=len(x.findall(t)),x.findall(d)
        s[r]+=3*min(a,2)+min(len(b),4)
    for z in ll: s[z[4]]+=min(z[0],3)
    for r in fr.split(): s[r]+=6 if p in FIX or c or p=='revolutions' else 1.5
    glo=s.pop('GLO',0); s=+s
    m=max(s.values(),default=0)
    reg=[r for r,n in s.most_common() if n>=max(1,m*.5)][:3]
    if len([1 for n in s.values() if n>=max(1,m*.5)])>=5 or (not reg and glo): reg=['GLO']
    o={}
    if reg: o['regions']=reg
    z=next((z for z in ll if z[0]>=3.5 and (z[4] in reg or z[0]>=6)),None)
    if z: o['lloc']={'nom':z[1],'lat':z[2],'lon':z[3]}
    # temes
    s=collections.Counter()
    for k,x in TM.items():
        a={w.lower() for w in x.findall(t)}; b={w.lower() for w in x.findall(d)}
        s[k]=3*min(len(a),2)+min(len(b),4)
    for k in ft.split(): s[k]+=2.2 if c else 1.1
    m=max(s.values(),default=0)
    o['tematiques']=[k for k,n in s.most_common() if n>=max(1,m*.5)][:3]
    return o
fx=D/'tags-fixes.json'; FIXOS=json.loads(fx.read_text()) if fx.exists() else {}
def posa(o):
    for e in o:
        x={**tags(e),**FIXOS.get(f"{e['podcast']}:{e['id']}",{})}
        for k in('regions','lloc','tematiques'):
            e.pop(k,None)
            if x.get(k): e[k]=x[k]
if __name__=='__main__':
    import sys,random
    d=json.loads((D.parent/'episodes.json').read_text()); posa(d)
    print(len(d),{k:sum(k in e for e in d) for k in('regions','lloc','tematiques')})
    for k in('regions','tematiques'): print(k,collections.Counter(x for e in d for x in e.get(k,[])).most_common())
    print(collections.Counter(e['lloc']['nom'] for e in d if 'lloc' in e).most_common(60))
    print('sense regió',collections.Counter(e['podcast'] for e in d if 'regions' not in e))
    for e in random.Random(int(sys.argv[2]) if len(sys.argv)>2 else 1).sample(d,int(sys.argv[1]) if len(sys.argv)>1 else 60):
        print(e['podcast'][:9],'|',e['titol'][:70],'|',' '.join(e.get('regions',['—'])),'|',e.get('lloc',{}).get('nom','—'),'|',' '.join(e['tematiques']))
