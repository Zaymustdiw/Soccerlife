import random,csv,os,sys,json,re,unicodedata,io,base64,math,hashlib,collections
from PIL import Image
SCR='/tmp/claude-0/-home-claude/9fb7469a-c9ab-5eee-84fd-1e23d7fbd976/scratchpad'
base=json.loads(open('build/db.js').read().split('\n')[0].split('=',1)[1].rstrip(';'))
def norm(n):
    n=unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower()
    n=n.replace('utd','united').replace('&','and')
    n=re.sub(r'[^a-z0-9 ]',' ',n);t=[x for x in n.split() if x not in('fc','cf','afc','sc','ac','as','cd','sv','fk','club','de','the','1','ud','sd','rc','ss','us')]
    return ''.join(t)
ALIAS={'monaco':'monaco','nice':'niza','marseille':'marsella','olympiquedemarseille':'marsella','olympiquemarseille':'marsella','bayernmunich':'bayern','bayernmunchen':'bayern','internazionale':'inter','intermilan':'inter','acmilan':'milan','atleticomadrid':'atletico','atleticodemadrid':'atletico','athleticbilbao':'athletic','athleticclub':'athletic','borussiadortmund':'dortmund','borussiamonchengladbach':'mgladbach','rbleipzig':'leipzig','bayerleverkusen':'leverkusen','paris saintgermain':'parissaintgermain','psg':'parissaintgermain','newcastleunited':'newcastle','tottenhamhotspur':'tottenham','westhamunited':'westham','wolverhamptonwanderers':'wolves','brightonandhovealbion':'brighton','leedsunited':'leeds','leicestercity':'leicester','sevillafc':'sevilla','realbetis':'betis','valenciacf':'valencia','villarrealcf':'villarreal','celtavigo':'celta','sportinglisbon':'sporting','sportingcp':'sporting','fcporto':'porto','sslazio':'lazio','asroma':'roma','sscnapoli':'napoli'}
bn={}
BYID={t['id']:t for t in base['teams']}
for t in base['teams']: bn.setdefault(norm(t['n']),t)
def lookup(n):
    k=norm(n);k=ALIAS.get(k,k)
    return bn.get(k)
def rd(p):
    out=[]
    for r in csv.reader(io.open(p,encoding='utf-8-sig',newline='')):
        if len(r)>=2:out.append((r[0].strip(),r[1].strip()))
    return out
LAYOUT=[('GK','GK',3),('DEF','CB',4),('DEF','LB',2),('DEF','RB',2),('MID','CDM',2),('MID','CM',3),('MID','CAM',2),('MID','RM',1),('FWD','LW',2),('FWD','RW',2),('FWD','ST',3)]
def synth(t,names,coaches,rng):
    s=t['s'];sq=[];num=1
    for g,lb,n in LAYOUT:
        for i in range(n):
            o=int(round(s+{'GK':-9,'DEF':0,'MID':-1,'FWD':-3}[g]-i*2.6+rng.uniform(-3.5,3.5)));o=max(38,min(93,o))
            age=rng.randint(18,35);sq.append([rng.choice(names),g,o,age,t['c'] or 'Unknown',num,0,lb]);num+=1
    mg=[rng.choice(coaches),'',{},[]]
    return sq,mg
def build(folder,pid,name,desc,era,legends):
    D=os.path.join(SCR,'packs',folder)
    clubs=rd(D+'/clubs.csv');stad=dict(rd(D+'/stadiums.csv'))
    logos=set(f[:-5] for f in os.listdir(D+'/club_logos'))
    clubs=[(i,n) for i,n in clubs if n]
    names=[n for _,n in rd(D+'/players.csv') if n];coaches=[n for _,n in rd(D+'/coaches.csv') if n]
    clubs.sort(key=lambda x:int(x[0]) if x[0].isdigit() else 10**9)
    T=[];matched=0
    cand=collections.defaultdict(list)
    for idx,(i,n) in enumerate(clubs):
        b=lookup(n)
        if b:cand[b['id']].append(idx)
    single={}
    for bid,ix in cand.items():
        if len(ix)==1:single[ix[0]]=BYID[bid]
    winner={}
    for bid,ix in cand.items():
        if len(ix)==1:winner[bid]=ix[0];continue
        best=None;bs=-1
        for j in ix:
            sc=0
            for k in range(max(0,j-8),min(len(clubs),j+9)):
                if k in single and single[k]['c']==BYID[bid]['c']:sc+=1
            if sc>bs:bs=sc;best=j
        winner[bid]=best
    okidx=set(winner.values())
    for idx,(i,n) in enumerate(clubs):
        b=lookup(n)
        if b and idx not in okidx:b=None
        t={'id':'c'+i,'n':n,'ab':re.sub(r'[^A-Za-z]','',n)[:3].upper() or 'FC','k':'6a5cff','k2':'ffffff','c':'','lg':None,'st':stad.get(i),'cap':None,'_m':b is not None}
        if b:
            matched+=1;t.update({'c':b['c'],'lg':b['lg'],'s':b['s'],'k':b['k'],'k2':b['k2']});
            if b.get('tf') and b['n'] not in('Hibernian','Servette'):t['tf']=b['tf']
            if not era:t['p']=b['p'];t['th']=b['th'];t['sq']=b['sq'];t['mg']=b['mg']
        T.append(t)
    # infer country for unmatched from neighbours in id order
    known=[(idx,t) for idx,t in enumerate(T) if t['_m'] and t['c']]
    for idx,t in enumerate(T):
        if t['_m']:continue
        prev=next(((j,x) for j,x in reversed(known) if j<idx),None);nxt=next(((j,x) for j,x in known if j>idx),None)
        if prev and nxt and prev[1]['c']==nxt[1]['c'] and (nxt[0]-prev[0])<60:
            t['c']=prev[1]['c'];t['lg']=prev[1]['lg']
    for t in T:
        if 's' not in t:
            h=int(hashlib.md5(t['id'].encode()).hexdigest()[:6],16)/0xffffff
            t['s']=round(52+h*18,1)
        if 'th' not in t:
            s=t['s'];c=lambda a,b:[max(35,min(95,round(s+a))),max(30,min(95,round(s+b)))]
            t['th']={'GK':c(-10,-20),'DEF':c(1,-2),'MID':c(-2,-9),'FWD':c(-5,-9)}
        t.setdefault('p',[])
        if 'sq' not in t:
            t['sq'],t['mg']=synth(t,names,coaches,random.Random(t['id']+pid));t['syn']=1
    T.sort(key=lambda x:-x['s']);n=len(T)
    for i,t in enumerate(T):
        q=i/n;t['t']=5 if q<.025 else 4 if q<.08 else 3 if q<.25 else 2 if q<.55 else 1
    # atlas
    C=64;have=[t for t in T if t['id'][1:] in logos];cols=64;rows=math.ceil(len(have)/cols)
    atlas=Image.new('RGBA',(cols*C,rows*C),(0,0,0,0))
    for i,t in enumerate(have):
        try:
            im=Image.open(f"{D}/club_logos/{t['id'][1:]}.webp").convert('RGBA');im.thumbnail((C-2,C-2),Image.LANCZOS)
            atlas.paste(im,((i%cols)*C+(C-im.width)//2,(i//cols)*C+(C-im.height)//2),im);t['x']=i
        except Exception as e:pass
    buf=io.BytesIO();atlas.save(buf,'WEBP',quality=80,method=6)
    for t in T:t.pop('_m',None)
    db={'teams':T,'leagues':base['leagues'],'comp':base['comp'],'nations':base['nations'],'cols':cols,'C':C,'legends':legends,'era':era}
    js='window.DB='+json.dumps(db,ensure_ascii=False,separators=(',',':'))+';\nwindow.ATLAS="data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()+'";\n'
    open(f'packs/{pid}.js','w').write(js)
    tf=collections.Counter(t.get('tf') for t in T if t.get('tf'));cc=sum(1 for t in T if t['c'])
    print(pid,'clubs',n,'logos',len(have),'matched',matched,'withCountry',cc,'tf',dict(tf),'MB',round(len(js)/1e6,1))
    return {'id':pid,'name':name,'desc':desc,'file':pid+'.js','clubs':n,'logos':len(have)}
os.makedirs('packs',exist_ok=True)
L98=["Zinedine Zidane","Ronaldo","Rivaldo","Luis Figo","Michael Owen","Andriy Shevchenko","Pavel Nedved","Thierry Henry","Raul","Alessandro Del Piero","Davor Suker","Gabriel Batistuta"]
L06=["Fabio Cannavaro","Zinedine Zidane","Ronaldinho","Kaka","Cristiano Ronaldo","Thierry Henry","Lionel Messi","Wayne Rooney","Andriy Shevchenko","Didier Drogba"]
M=[]
mod=json.loads(json.dumps(base));
mod['legends']=None;mod['era']=False
open('packs/modern.js','w').write(open('build/db.js').read())
M.append({'id':'modern','name':'Modern Complete (v63)','desc':'Real squads, ratings and crests for 2,748 clubs. The default pack.','file':'modern.js','clubs':len(base['teams']),'logos':sum(1 for t in base['teams'] if t.get('x') is not None)})
M.append(build('pro_datapack_v88','pro','Pro Datapack (v88)','The biggest club catalogue with logos. Modern top-flight squads, estimated ratings for the rest.',False,None))
M.append(build('GoldenEra-2006_v88','golden2006','Golden Era 2006 (v88)','2006-era clubs and logos. Ratings estimated from club prestige.',True,L06))
M.append(build('RetroLegends-1998_v88','retro1998','Retro Legends 1998 (v88)','1998-era clubs and logos. Ratings estimated from club prestige.',True,L98))
open('packs/manifest.js','w').write('window.PACKS='+json.dumps(M)+';\n')
