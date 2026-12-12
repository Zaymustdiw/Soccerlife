import json, os, sys, collections, base64, io, math
from PIL import Image
SRC=sys.argv[1]; OUT=sys.argv[2]
d=json.load(open(os.path.join(SRC,'pack_mundo_completo.json')))
E,P,ST,CAP=d['equipos'],d['plantillas'],d['estadios'],d['asientos']
GRP={'POR':'GK','DFC':'DEF','LTD':'DEF','LTI':'DEF','LD':'DEF','MC':'MID','MCD':'MID','CAM':'MID','MD':'MID','MI':'MID','ED':'FWD','EI':'FWD','DC':'FWD'}
W={'GK':{'reflejos':5,'parado':2,'fisico':1},
   'DEF':{'entrada':4,'cabeza':2,'fisico':2,'velocidad':1,'regate':1},
   'MID':{'regate':3,'rosca':2,'entrada':1,'punteria':1,'fisico':1,'velocidad':1},
   'FWD':{'punteria':4,'pegada':2,'regate':2,'velocidad':2,'aceleracion':1,'cabeza':1}}
EN={'Alemania':'Germany','Arabia Saudí':'Saudi Arabia','Argentina':'Argentina','Austria':'Austria','Brasil':'Brazil','Bélgica':'Belgium','Chequia':'Czechia','Chile':'Chile','Colombia':'Colombia','Corea del Sur':'South Korea','Croacia':'Croatia','Dinamarca':'Denmark','Egipto':'Egypt','Escocia':'Scotland','España':'Spain','Estados Unidos':'USA','Francia':'France','Grecia':'Greece','Inglaterra':'England','Italia':'Italy','Japón':'Japan','México':'Mexico','Noruega':'Norway','Países Bajos':'Netherlands','Portugal':'Portugal','Serbia':'Serbia','Suiza':'Switzerland','Turquía':'Turkey','Ucrania':'Ukraine','Uruguay':'Uruguay','Paraguay':'Paraguay','Ecuador':'Ecuador','Perú':'Peru','Bolivia':'Bolivia','Venezuela':'Venezuela','Marruecos':'Morocco','Túnez':'Tunisia','Nueva Zelanda':'New Zealand','Suecia':'Sweden','Rumanía':'Romania','Irlanda':'Ireland','Gales':'Wales','Polonia':'Poland','Rusia':'Russia','Australia':'Australia','Catar':'Qatar','Irán':'Iran','China':'China','Sudáfrica':'South Africa','Canadá':'Canada','Hungría':'Hungary','Eslovaquia':'Slovakia','Eslovenia':'Slovenia','Finlandia':'Finland','Islandia':'Iceland','Israel':'Israel','Chipre':'Cyprus','Bulgaria':'Bulgaria','Nigeria':'Nigeria','Senegal':'Senegal','Ghana':'Ghana','Camerún':'Cameroon','Argelia':'Algeria','Costa de Marfil':'Ivory Coast','Jordania':'Jordan','Uzbekistán':'Uzbekistan','Emiratos Árabes':'UAE','Bosnia':'Bosnia','India':'India','Indonesia':'Indonesia','Tailandia':'Thailand','Costa Rica':'Costa Rica','Honduras':'Honduras','Panamá':'Panama','Jamaica':'Jamaica','Kazajistán':'Kazakhstan','Georgia':'Georgia','Armenia':'Armenia','Azerbaiyán':'Azerbaijan','Bielorrusia':'Belarus','Luxemburgo':'Luxembourg','Malta':'Malta','Albania':'Albania','Macedonia del Norte':'North Macedonia','Montenegro':'Montenegro','Kosovo':'Kosovo','Letonia':'Latvia','Lituania':'Lithuania','Estonia':'Estonia','Moldavia':'Moldova','Irlanda del Norte':'Northern Ireland','Fiyi':'Fiji','Nueva Caledonia':'New Caledonia','Polinesia Francesa':'Tahiti','Bangladés':'Bangladesh'}
def raw(p,g):
    w=W[g]; return sum(p.get(k,50)*v for k,v in w.items())/sum(w.values())
# collect raw scores
allg={g:[] for g in W}
for t,s in P.items():
    for p in s:
        g=GRP.get(p['pos'])
        if g and p.get('name'): allg[g].append(raw(p,g))
for v in allg.values(): v.sort()
STAT={g:(v[len(v)//2],v[int(len(v)*0.9995)]) for g,v in allg.items()}
def pct(x):
    import bisect; return bisect.bisect_left(allr,x)/N
def ovr(x,g):  # per position: median->64, top->92
    a,b=STAT[g]; return max(40,min(95,round(64+(x-a)*(28/(b-a)))))
leagues=set(d['ligas'])
LBL={'POR':'GK','DFC':'CB','LTD':'RB','LTI':'LB','LD':'RB','MCD':'CDM','MC':'CM','CAM':'CAM','MD':'RM','MI':'LM','ED':'RW','EI':'LW','DC':'ST'}
def MG(t):
    m=d['tecnicos'].get(t)
    if not m or not m.get('name'):return None
    car=[]
    for c in (m.get('carrera') or [])[:10]:
        cn=E.get(c.get('club'),{}).get('name') if c.get('club') else c.get('nombre')
        if cn:car.append([cn,c.get('desde',0),c.get('hasta',0)])
    return [m['name'],m.get('nation',''),m.get('trofeos') or {},car]
CODE={'BRA':'Brasil','FRA':'Francia','ARG':'Argentina','ESP':'España','ENG':'Inglaterra','GER':'Alemania','ITA':'Italia','POR':'Portugal','NED':'Países Bajos','BEL':'Bélgica','USA':'Estados Unidos','MEX':'México','JPN':'Japón','KOR':'Corea del Sur','KSA':'Arabia Saudí','TUR':'Turquía','SCO':'Escocia','NOR':'Noruega','SWE':'Suecia','DEN':'Dinamarca','SUI':'Suiza','AUT':'Austria','GRE':'Grecia','CRO':'Croacia','SRB':'Serbia','UKR':'Ucrania','CZE':'Chequia','ROU':'Rumanía','COL':'Colombia','URU':'Uruguay','CHI':'Chile','PAR':'Paraguay','ECU':'Ecuador','PER':'Perú','VEN':'Venezuela','BOL':'Bolivia','MAR':'Marruecos','TUN':'Túnez','EGY':'Egipto','NZL':'Nueva Zelanda'}
CODE.update({'RSA':'Sudáfrica','QAT':'Catar','IRN':'Irán','CRC':'Costa Rica','AUS':'Australia','CHN':'China','IND':'India','IDN':'Indonesia','UZB':'Uzbekistán','JOR':'Jordania','ISR':'Israel','POL':'Polonia','RUS':'Rusia','HUN':'Hungría','BUL':'Bulgaria','CYP':'Chipre','IRL':'Irlanda','WAL':'Gales','NIR':'Irlanda del Norte','FIN':'Finlandia','ISL':'Islandia','SVK':'Eslovaquia','SVN':'Eslovenia','UAE':'Emiratos Árabes','CAN':'Canadá','FIJ':'Fiyi','NCL':'Nueva Caledonia','TAH':'Polinesia Francesa','BIH':'Bosnia','ALG':'Argelia','THA':'Tailandia','KAZ':'Kazajistán','AZE':'Azerbaiyán','GEO':'Georgia','ARM':'Armenia','BLR':'Bielorrusia','HON':'Honduras','PAN':'Panamá','JAM':'Jamaica','NGA':'Nigeria','GHA':'Ghana','SEN':'Senegal','CMR':'Camerún','CIV':'Costa de Marfil'})
def nat(x):
    x=x or ''; return CODE.get(x.upper(),x) if len(x)==3 else x
teams=[];squads={}
for t,e in E.items():
    s=[p for p in P.get(t,[]) if p.get('name') and GRP.get(p['pos'])]
    if len(s)<11: continue
    pl=[];sq=[]
    for p in s:
        g=GRP[p['pos']]; o=ovr(raw(p,g),g); nn=EN.get(nat(p.get('nation','')),p.get('nation',''))
        pl.append([p['name'],g,o,p.get('age',25),nn])
        car=[]
        for c in (p.get('carrera') or [])[:8]:
            cn=E.get(c.get('club'),{}).get('name') if c.get('club') else c.get('nombre')
            if cn:car.append([cn,c.get('desde',0),c.get('hasta',0)])
        row=[p['name'],g,o,p.get('age',25),nn,p.get('number',0),p.get('pot',0),LBL.get(p['pos'],'CM')]
        if car:row.append(car)
        sq.append(row)
    pl.sort(key=lambda x:-x[2])
    th={}
    for g,(a,b) in {'GK':(1,2),'DEF':(4,6),'MID':(3,5),'FWD':(2,4)}.items():
        gs=[x[2] for x in pl if x[1]==g]+[45]*8
        th[g]=[gs[a-1],gs[b-1]]
    best11=pl[:11]; strength=sum(x[2] for x in best11)/11
    nats=collections.Counter(nat(p.get('nation')) for p in s)
    cty,cnt=nats.most_common(1)[0]
    if cnt/len(s)<0.22 and not (cnt>=4 and cty in ('Inglaterra','España','Alemania','Italia','Francia')): cty=''
    teams.append({'id':t,'n':e['name'],'ab':e.get('abbrev',e['name'][:3].upper()),'k':e.get('kit','888888'),'k2':e.get('kit2','ffffff'),
        'c':EN.get(cty,cty.upper() if len(cty)==3 else cty),'lg':cty if cty in leagues else None,'st':ST.get(t) if isinstance(ST.get(t),str) else None,'cap':CAP.get(t),'s':round(strength,1),'p':pl[:6],'th':th,'sq':sq,'mg':MG(t)})
teams.sort(key=lambda x:-x['s'])
n=len(teams)
TOP={'England':20,'Spain':20,'Germany':18,'Italy':20,'France':18}
for c,k in TOP.items():
    for t in [x for x in teams if x['c']==c][:k]: t['tf']=c
for i,t in enumerate(teams):
    q=i/n; t['t']=5 if q<0.025 else 4 if q<0.08 else 3 if q<0.25 else 2 if q<0.55 else 1
# crest atlas
C=64; have=[t for t in teams if os.path.exists(os.path.join(SRC,'pack_mundo_completo.escudos',t['id']+'.png'))]
cols=64; rows=math.ceil(len(have)/cols)
atlas=Image.new('RGBA',(cols*C,rows*C),(0,0,0,0))
for i,t in enumerate(have):
    im=Image.open(os.path.join(SRC,'pack_mundo_completo.escudos',t['id']+'.png')).convert('RGBA')
    im.thumbnail((C-2,C-2),Image.LANCZOS)
    x=(i%cols)*C+(C-im.width)//2; y=(i//cols)*C+(C-im.height)//2
    atlas.paste(im,(x,y),im); t['x']=i
buf=io.BytesIO(); atlas.save(buf,'WEBP',quality=82,method=6); atlas_b64=base64.b64encode(buf.getvalue()).decode()
def small(b64,h=72):
    im=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA'); im.thumbnail((h*2,h),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'WEBP',quality=85); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
used=set(t['lg'] for t in teams if t['lg'])
lg={k:{'n':v['name'],'col':v.get('color','#333'),'img':small(v['logo_png'])} for k,v in d['ligas'].items() if k in used and v.get('logo_png')}
comp={k:{'n':d['competiciones'][k]['name'],'img':small(d['competiciones'][k]['logo_png'])} for k in ['champions','libertadores','mundial','copa','europa'] if isinstance(d['competiciones'].get(k),dict) and d['competiciones'][k].get('logo_png')}
nations=sorted(set(EN.get(k,k) for k in d['selecciones']))
db={'teams':teams,'leagues':lg,'comp':comp,'nations':nations,'cols':cols,'C':C}
js='window.DB='+json.dumps(db,ensure_ascii=False,separators=(',',':'))+';\nwindow.ATLAS="data:image/webp;base64,'+atlas_b64+'";\n'
open(OUT,'w').write(js)
print('teams',n,'crests',len(have),'atlas KB',len(buf.getvalue())//1024,'js MB',round(len(js)/1e6,2))
for t in teams:
    if t['n'] in('Hibernian','Servette'): t.pop('tf',None)
    if t['n']=='Liverpool': t['tf']='England';t['c']='England';t['lg']='Inglaterra'
    if t['n'] in('Marsella','Olympique de Marsella','Marseille'): t['tf']='France';t['c']='France';t['lg']='Francia'
for c in TOP: print(c,[t['n'] for t in teams if t.get('tf')==c])
print('tiers',collections.Counter(t['t'] for t in teams))
print('top',[(t['n'],t['s'],t['c'],t['t']) for t in teams[:25:2]]); print('mid',[(t['n'],t['s'],t['c'],t['t']) for t in teams[300:2800:250]])
print('sample players',teams[0]['p'][:4])
print('comp',list(comp),'leagues',len(lg))
