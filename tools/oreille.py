#!/usr/bin/env python3
"""Outils de « À l'oreille ». La clé n'est jamais dans le dépôt : variable d'environnement OREILLE_CLE.
  oreille.py ouvrir SORTIE.json            déchiffre le lot publié
  oreille.py publier ENTREE.json           contrôle, chiffre en scenes-<LOT+1>.bin et augmente LOT dans index.html (commit à faire ensuite)
  oreille.py montrer SUBS.json "Ge5:428"   répliques autour d'un temps (G, B, S = The Good Wife, Big Little Lies, The Split, L = Landman, P = Pride and Prejudice, D = The Diplomat, T = The Big Short, film rangé en Te1, C = Succession, U = Suits, K = Breaking Bad ; e5 = épisode 5)
SUBS.json : {épisode: [{a, z, t}]}, tiré de la base de la Revue. Dans un script : from oreille import scene, unites.
"""
import sys,os,re,json,glob,hashlib
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','oreille')
ab=lambda e:e.replace('G','the-good-wife-s1').replace('B','big-little-lies-s1').replace('S','the-split-s1').replace('L','landman-s1').replace('P','pride-and-prejudice-s1').replace('D','the-diplomat-s1').replace('T','the-big-short-s1').replace('C','succession-s1').replace('U','suits-s1').replace('K','breaking-bad-s1')
# Décalages des sous-titres de The Good Wife, par blocs : analyse du son faite par le téléphone de Jennifer (27 décembre), ajustée sur 58 répliques jugées à l'oreille : (temps du texte, secondes à ajouter)
# The Good Wife, épisodes 4, 6, 10 à 14, 18, 21 à 23 : recalés le 30 décembre sur les vidéos plus légères installées le 29, dont le minutage diffère des anciennes
PTS={'the-good-wife-s1e1':[(0,0.1),(777,0.1),(783,-1.05),(1257,-1.05),(1263,0.2)],
'the-good-wife-s1e2':[(0,-0.4),(997,-0.4),(1003,-0.75),(1837,-0.75),(1843,-1.2)],
'the-good-wife-s1e3':[(0,0.05),(597,0.05),(603,-0.75),(1177,-0.75),(1183,0.3)],
'the-good-wife-s1e4':[(0,0.3),(143.6,0.3),(145.6,-0.05),(1522.0,-0.05),(1524.0,0.35)],
'the-good-wife-s1e5':[(0,-0.25),(2177,-0.25),(2183,0.65)],
'the-good-wife-s1e6':[(0,0),(137,0),(140.2,-0.64),(142.2,-0.15),(1100.3,-0.15),(1102.3,0.65),(1726.4,0.65),(1728.4,3.05),(1827.0,3.05),(1829.0,4.05),(1908.0,4.05),(1910.0,3.05),(2192.7,3.05),(2194.7,4.45)],
'the-good-wife-s1e7':[(0,-1.35),(557,-1.35),(563,-0.65),(1557,-0.65),(1563,-1.1),(2077,-1.1),(2083,-1.5),(2377,-1.5),(2383,0.1)],
'the-good-wife-s1e8':[(0,-1.35),(652,-1.35),(658,0),(1397,0),(1403,-1.0)],
'the-good-wife-s1e9':[(0,-0.8),(1037,-0.8),(1043,-0.6),(1577,-0.6),(1583,-0.95),(2097,-0.95),(2103,-1.4)],
'the-good-wife-s1e10':[(0,-0.15),(397,-0.15),(403,-0.45),(1526.3,-0.45),(1528.3,-2.35),(2151.3,-2.35),(2153.3,-2.95)],
'the-good-wife-s1e11':[(0,0.7),(618.3,0.7),(620.3,-1.95),(690.5,-1.95),(692.5,-0.15),(946.8,-0.15),(948.8,-1.55),(1569.0,-1.55),(1571.0,-2.45),(2065.4,-2.45),(2067.4,-3.75)],
'the-good-wife-s1e12':[(0,0.3),(457,0.3),(463,-0.95),(977,-0.95),(983,0.25),(1357.8,0.25),(1359.8,-0.75),(1918.3,-0.75),(1920.3,-2.25),(2213.0,-2.25),(2215.0,-4.15)],
'the-good-wife-s1e13':[(0,0.7),(457,0.7),(463,-0.6),(506.5,-0.6),(508.5,-0.15),(1809.4,-0.15),(1811.4,1.05),(2214.0,1.05),(2216.0,0.35)],
'the-good-wife-s1e14':[(0,-0.7),(853.7,-0.7),(855.7,-1.15),(1772.2,-1.15),(1774.2,-1.95),(1988.0,-1.95),(1990.0,-1.15),(2187.0,-1.15),(2189.0,-1.95)],
'the-good-wife-s1e15':[(0,-0.4),(637,-0.4),(643,-0.8),(2197,-0.8),(2203,0.95)],
'the-good-wife-s1e16':[(0,-0.45),(1597,-0.45),(1603,0.3)],
'the-good-wife-s1e17':[(0,-0.9),(577,-0.9),(583,0.35),(1757,0.35),(1763,-0.2)],
'the-good-wife-s1e18':[(0,0.4),(767.2,0.4),(769.2,0.55),(1215.2,0.55),(1217.2,-1.35),(1721.2,-1.35),(1723.2,-3.25),(2033.4,-3.25),(2035.4,-4.85)],
'the-good-wife-s1e19':[(0,0.85),(397,0.85),(403,0.15),(1357,0.15),(1363,-0.55),(2197,-0.55),(2203,-0.1)],
'the-good-wife-s1e20':[(0,-0.3),(557,-0.3),(563,-1.3),(1317,-1.3),(1323,-1.75),(2017,-1.75),(2023,0.1)],
'the-good-wife-s1e21':[(0,-0.2),(1134.4,-0.2),(1136.4,-1.65),(1753.6,-1.65),(1755.6,-2.65),(2123.7,-2.65),(2125.7,-2.05)],
'the-good-wife-s1e22':[(0,0.25),(497,0.25),(503,-0.45),(568.0,-0.45),(570.0,-1.45),(1183.7,-1.45),(1185.7,-3.65),(1486.7,-3.65),(1488.7,-5.35),(1906.6,-5.35),(1908.6,-7.05)],
'the-good-wife-s1e23':[(0,-0.8),(507.0,-0.8),(509.0,-1.25),(986.7,-1.25),(988.7,-2.05),(2126.2,-2.05),(2128.2,-3.35)],
# Breaking Bad : analyse du son du 30 décembre, confirmée à l'oreille ; épisodes 1 et 2 : dérive continue d'environ 2 %
'breaking-bad-s1e3':[(0,2.9),(757,2.9),(763,5.05),(1357,5.05),(1363,6.75),(2437,6.75),(2443,8.65)],
'breaking-bad-s1e4':[(0,-0.15),(1017,-0.15),(1023,0.4),(1597,0.4),(1603,1.6)],
'breaking-bad-s1e5':[(0,-0.25),(1057,-0.25),(1063,0.65)],
'breaking-bad-s1e6':[(0,2.25),(917,2.25),(923,3.2),(1837,3.2),(1843,4.3),(2297,4.3),(2303,5.25)],
'breaking-bad-s1e7':[(0,1.3),(877,1.3),(883,2.35),(1577,2.35),(1583,3.15),(2097,3.15),(2103,4.25)],
'breaking-bad-s1e1':[(0.0,-3.65),(1879.9,33.45),(1880.0,33.4),(3600,58.95)],
'breaking-bad-s1e2':[(0.0,-36.45),(539.9,-12.15),(540.0,-12.6),(839.9,-12.4),(840.0,-11.95),(1099.9,-0.25),(1100.0,-0.7),(1319.9,-0.7),(1320.0,-0.45),(1879.9,13.8),(1880.0,13.55),(2259.9,13.55),(2260.0,15.85),(3600,15.85)],
# Suits : paliers aux coupures publicitaires, calculés le 30 décembre sur le son relevé par le téléphone (fichier suits-son.zip) ; confirmés à l'oreille sur 43 répliques, dont une a déplacé la première marche de l'épisode 11
'suits-s1e1':[(0,-0.3),(1548.9,-0.3),(1550.9,0),(2458.0,0),(2460.0,0.65),(3351.3,0.65),(3353.3,0),(4066.0,0),(4068.0,-0.3)],
'suits-s1e2':[(0,1.25),(275.3,1.25),(277.3,2.45),(854.0,2.45),(856.0,3.85),(1477.8,3.85),(1479.8,4.95),(1841.8,4.95),(1843.8,6.7),(2175.0,6.7),(2177.0,7.6)],
'suits-s1e3':[(0,1.45),(445.1,1.45),(447.1,1.95),(794.8,1.95),(796.8,3.0),(1791.7,3.0),(1793.7,14.8),(2125.2,14.8),(2127.2,15.45)],
'suits-s1e4':[(0,1.05),(287.0,1.05),(289.0,2.65),(881.5,2.65),(883.5,4.15),(1359.4,4.15),(1361.4,5.35),(1861.6,5.35),(1863.6,8.45),(2296.7,8.45),(2298.7,10.55)],
'suits-s1e5':[(0,0.55),(241.4,0.55),(243.4,1.65),(364.0,1.65),(366.0,2.1),(767.8,2.1),(769.8,3.35),(1405.7,3.35),(1407.7,4.85),(1708.8,4.85),(1710.8,6.45),(2126.1,6.45),(2128.1,8.35)],
'suits-s1e6':[(0,1.05),(317.6,1.05),(319.6,2.5),(701.5,2.5),(703.5,3.15),(1371.1,3.15),(1373.1,3.6),(1753.7,3.6),(1755.7,4.95),(2081.3,4.95),(2083.3,6.75)],
'suits-s1e7':[(0,1.45),(286.8,1.45),(288.8,2.15),(608.5,2.15),(610.5,5.05),(1086.6,5.05),(1088.6,8.45),(1514.4,8.45),(1516.4,9.35),(2126.2,9.35),(2128.2,11.25)],
'suits-s1e8':[(0,1.25),(511.4,1.25),(513.4,2.55),(932.0,2.55),(934.0,3.75),(1371.5,3.75),(1373.5,4.85),(1754.3,4.85),(1756.3,5.95),(1963.2,5.95),(1965.2,7.15)],
'suits-s1e9':[(0,1.15),(529.5,1.15),(531.5,3.55),(922.5,3.55),(924.5,4.95),(1219.4,4.95),(1221.4,6.15),(1669.7,6.15),(1671.7,7.45),(2139.4,7.45),(2141.4,9.5)],
'suits-s1e10':[(0,1.0),(120.7,1.0),(122.7,2.1),(328.9,2.1),(330.9,2.85),(919.5,2.85),(921.5,4.35),(1334.5,4.35),(1336.5,5.15),(1625.8,5.15),(1627.8,6.75),(2092.1,6.75),(2094.1,7.45)],
'suits-s1e11':[(0,1.0),(289.5,1.0),(291.5,2.45),(420.0,2.45),(422.0,2.55),(746.6,2.55),(748.6,3.35),(1184.4,3.35),(1186.4,4.85),(1749.0,4.85),(1751.0,6.45),(1994.1,6.45),(1996.1,8.45)],
'suits-s1e12':[(0,0.65),(348.6,0.65),(350.6,1.9),(958.8,1.9),(960.8,2.9),(1299.4,2.9),(1301.4,3.1),(2155.5,3.1),(2157.5,4.55)],
# Landman et The Split : écarts mesurés le 30 décembre sur le son (six-series-son.zip)
'landman-s1e1':[(0,0.35)],
'landman-s1e2':[(0,-0.3)],
'landman-s1e3':[(0,-0.5)],
'landman-s1e8':[(0,0.3)],
'landman-s1e10':[(0,-0.35)],
'the-split-s1e5':[(3300,0),(3345,-0.9)]}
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
    """x (facultatif) : [début, fin] d'un silence que la page saute. Éviter plus de 4 s de silence entre deux répliques : couper le contexte, ou poser x.
    Pose fz et fe (secondes à jouer après z, réplique, et après e, scène) et avance ou retarde a : la page joue à partir de a-0,2 et de s-0,3.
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
            assert s['s']-.11<=s['a']<s['z']<=s['e']+.3,s['id'];assert s['z']+s['fz']>s['a']+(.2 if s.get('j') else .4),s['id'];assert any(s['w'].lower() in e.lower() for e,_ in s['li']),s['id'];assert all(e and f for e,f in s['av']+s['li']+s['ap']),s['id']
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
