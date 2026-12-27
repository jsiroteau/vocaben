#!/usr/bin/env python3
"""Outils de « À l'oreille ». La clé n'est jamais dans le dépôt : variable d'environnement OREILLE_CLE.
  oreille.py ouvrir SORTIE.json            déchiffre le lot publié
  oreille.py publier ENTREE.json           contrôle, chiffre en scenes-<LOT+1>.bin et augmente LOT dans index.html (commit à faire ensuite)
  oreille.py montrer SUBS.json "Ge5:428"   répliques autour d'un temps (G, B, S = The Good Wife, Big Little Lies, The Split, L = Landman, P = Pride and Prejudice, D = The Diplomat, T = The Big Short, film rangé en Te1 ; e5 = épisode 5)
SUBS.json : {épisode: [{a, z, t}]}, tiré de la base de la Revue. Dans un script : from oreille import scene, unites.
"""
import sys,os,re,json,glob,hashlib
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','oreille')
ab=lambda e:e.replace('G','the-good-wife-s1').replace('B','big-little-lies-s1').replace('S','the-split-s1').replace('L','landman-s1').replace('P','pride-and-prejudice-s1').replace('D','the-diplomat-s1').replace('T','the-big-short-s1')
# Décalages posés par Jennifer dans la Revue, puis E2, E6, E8, E9 et E15 d'après le sondage (points de bascule supposés, à remplacer par l'analyse du son) : (temps du texte, secondes à ajouter)
PTS={'the-good-wife-s1e2':[(950,-.3),(951,-1)],'the-good-wife-s1e8':[(670,-1.4),(671,0),(1410,0),(1411,-1.05)],'the-good-wife-s1e6':[(140,0),(141,-1.4),(1920,-1.4),(1921,0)],'the-good-wife-s1e15':[(1830,-1.0),(1831,1.0)],'the-good-wife-s1e7':[(0,-1.16)],'the-good-wife-s1e9':[(1300,-.65),(1301,-1.38)],'the-good-wife-s1e4':[(391,.3),(2276,1.9)],'the-good-wife-s1e18':[(265,.5),(1260,1.86),(2274,-.99)]}
def decal(ep,t):
    p=PTS.get(ep,[(0,0)])
    if t<=p[0][0]:return p[0][1]
    for (a,x),(b,y) in zip(p,p[1:]):
        if t<=b:return x+(y-x)*(t-a)/(b-a)
    return p[-1][1]
def unites(cues):
    """Regroupe les sous-titres en phrases entières."""
    out=[];c=None
    for x in cues:
        t=re.sub(r'^: ','',x['t'].strip())
        if c and x['a']-c['z']>4:out.append(c);c=None
        if c:c['z']=x['z'];c['t']+=' '+t
        else:c=dict(a=x['a'],z=x['z'],t=t)
        if re.search(r'[.!?♪*]["”\']?$',t) and (not t.endswith('...') or len(c['t'])>90):out.append(c);c=None
    return out+([c] if c else [])
# Bornes, d'après les deux tours de sondage du 27 décembre (176 répliques jugées à l'oreille). Fin de lecture après z : répliques enchaînées (moins de 0,6 s), selon la série ; sinon z.
FIN={'landman':-.2,'the-split':-.2,'the-diplomat':-.2,'pride-and-prejudice':-.1,'the-big-short':-.35,'the-good-wife':0,'big-little-lies':-.35}
DEBUT={'landman':.4,'the-split':.35,'the-diplomat':.1,'big-little-lies':.1}
def fins(D,s):
    """Pose fz et fe (secondes à jouer après z, réplique, et après e, scène) et avance ou retarde a : la page joue à partir de a-0,2 et de s-0,3.
    À appeler une seule fois, sur des temps de sous-titres bruts. Une scène jugée par Jennifer porte j=1 : ne pas la recalculer."""
    if s.get('j'):return s
    c=D.get(s['ep']+'-perso') or D[s['ep']];c=c['cues'] if isinstance(c,dict) else c;g=re.sub(r'-s\d+e\d+$','',s['ep']);n=len(c)
    Z=[x['z']+decal(s['ep'],x['a']) for x in c];A=[x['a']+decal(s['ep'],x['a']) for x in c]
    for k,f,d in(('z','fz',0),('e','fe',.15)):
        i=min(range(n),key=lambda i:abs(Z[i]-s[k]+d));v=A[i+1]-Z[i] if i+1<n else 9
        s[f]=0 if abs(Z[i]-s[k]+d)>.5 else round(Z[i]+(0 if v>=.6 else FIN.get(g,-.2))-s[k],2)
    i=min(range(n),key=lambda i:abs(A[i]-s['a']));v=A[i]-Z[i-1] if i else 9
    s['a']=round(s['a']+.2-(.5 if v>=1 else .3 if v>=.3 else DEBUT.get(g,.2)),2)
    if not s['av']:s['s']=round(s['a']+.1,2)
    return s
def scene(D,ep,i0,t0,t1,i1,w,fr,ex,son,id):
    """Scène des unités i0 à i1, réplique t0 à t1, fr : une traduction par unité."""
    ep=ab(ep);u=unites(D.get(ep+'-perso') or D[ep])[i0:i1+1];assert len(u)==len(fr),(ep,i0,len(u),len(fr));o=decal(ep,u[0]['a'])
    L=[[re.sub(r'^— ','',x['t']) if x['t'].count('— ')==1 else x['t'],f] for x,f in zip(u,fr)];a,b=t0-i0,t1-i0
    return fins(D,dict(id=id,ep=ep,s=round(u[0]['a']-.05+o,2),e=round(u[-1]['z']+.15+o,2),a=round(u[a]['a']+o,2),z=round(u[b]['z']+o,2),w=w,av=L[:a],li=L[a:b+1],ap=L[b+1:],ex=ex,son=son))
def aes():
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    return AESGCM(hashlib.sha256(('oreille:'+re.sub('[^a-z0-9]','',os.environ['OREILLE_CLE'].lower())).encode()).digest())
def ouvrir():
    b=open(glob.glob(O+'/scenes-*.bin')[0],'rb').read();return json.loads(aes().decrypt(b[:12],b[12:],None))
def publier(S):
    old={s['id'] for m in ouvrir()['mots'] for s in m['sc']};ids=[s['id'] for m in S['mots'] for s in m['sc']]
    assert len(ids)==len(set(ids)),'identifiants en double'
    if old-set(ids):print('ATTENTION, scènes disparues :',sorted(old-set(ids)))
    for m in S['mots']:
        assert m['m'] and m['k'] and m['l'] and m['sc'],m
        for s in m['sc']:
            assert s['s']-.11<=s['a']<s['z']<=s['e']+.3,s['id'];assert s['z']+s['fz']>s['a']+.4,s['id'];assert any(s['w'].lower() in e.lower() for e,_ in s['li']),s['id'];assert all(e and f for e,f in s['av']+s['li']+s['ap']),s['id']
            if s['e']-s['s']>27:print('longue',s['id'],round(s['e']-s['s']))
    p=O+'/index.html';h=open(p,encoding='utf8').read();n=int(re.search(r'const LOT=(\d+)',h)[1])+1;S['version']=n;iv=os.urandom(12)
    d=aes().encrypt(iv,json.dumps(S,ensure_ascii=False,separators=(',',':')).encode(),None)
    for f in glob.glob(O+'/scenes-*.bin'):os.remove(f)
    open(f'{O}/scenes-{n}.bin','wb').write(iv+d);open(p,'w',encoding='utf8').write(re.sub(r'const LOT=\d+',f'const LOT={n}',h));print('lot',n,len(S['mots']),'mots',len(ids),'scènes')
if __name__=='__main__':
    c,*a=sys.argv[1:] or ['']
    if c=='ouvrir':json.dump(ouvrir(),open(a[0],'w',encoding='utf8'),ensure_ascii=False,indent=1)
    elif c=='publier':publier(json.load(open(a[0],encoding='utf8')))
    elif c=='montrer':
        D=json.load(open(a[0],encoding='utf8'))
        for x in a[1].split():
            e,t=x.split(':');t=float(t);u=unites(D.get(ab(e)+'-perso') or D[ab(e)]);k=min(range(len(u)),key=lambda i:0 if u[i]['a']-.6<=t<=u[i]['z'] else 1+min(abs(u[i]['a']-t),abs(u[i]['z']-t)));print('#',x)
            for i in range(max(0,k-2),min(len(u),k+3)):print(' >' if i==k else '  ',i,round(u[i]['z']-u[i]['a'],1),u[i]['t'][:230])
    else:print(__doc__)
