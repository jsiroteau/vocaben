#!/usr/bin/env python3
"""Calage par reconnaissance de la parole : situe chaque réplique, mot par mot, dans le son relevé sur le téléphone (voir oreille/son.js).
Modèle : sherpa-onnx-nemo-ctc-en-conformer-medium (GitHub, k2-fsa/sherpa-onnx, asr-models), dossier dans la variable PAROLE.
pip install onnxruntime kaldi-native-fbank soundfile ; ffmpeg pour lire l'Opus."""
import os,re,numpy as np,onnxruntime as ort,kaldi_native_fbank as knf
M=os.environ.get('PAROLE','/home/claude/m/sherpa-onnx-nemo-ctc-en-conformer-medium');PAS=.04;HZ=16000
o=ort.SessionOptions();o.intra_op_num_threads=2
S=ort.InferenceSession(M+'/model.onnx',o);TOK={}
for l in open(M+'/tokens.txt',encoding='utf8'):
    a,b=l.rstrip('\n').rsplit(' ',1);TOK[a]=int(b)
BLK=TOK['<blk>'];ITOK={v:k for k,v in TOK.items()}
def probas(x):
    """x : son mono 16 kHz, flottants. Renvoie les log-probabilités, une ligne toutes les 40 ms."""
    p=knf.FbankOptions();p.frame_opts.dither=0;p.frame_opts.snip_edges=False;p.frame_opts.samp_freq=HZ;p.mel_opts.num_bins=80
    f=knf.OnlineFbank(p);f.accept_waveform(HZ,(x*32768).tolist());f.input_finished()
    F=np.stack([f.get_frame(i) for i in range(f.num_frames_ready)]);F=(F-F.mean(0))/(F.std(0)+1e-5)
    I=S.get_inputs();return S.run(None,{I[0].name:F.T[None].astype(np.float32),I[1].name:np.array([F.shape[0]],np.int64)})[0][0]
def lu(L):
    o='';d=BLK
    for t in L.argmax(1):
        if t!=d and t!=BLK:o+=ITOK[int(t)]
        d=t
    return o.replace('▁',' ').strip()
NB={'0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine','10':'ten','11':'eleven','12':'twelve','15':'fifteen','20':'twenty','30':'thirty','40':'forty','50':'fifty','100':'one hundred'}
def mots(t):
    t=t.lower().replace('’',"'").replace('$',' ').replace('%',' percent').replace('&',' and ').replace('mr.','mister').replace('mrs.','missus').replace('dr.','doctor')
    return [w for x in re.findall(r"[a-z']+|\d+",t) for w in NB.get(x,'' if x.isdigit() else x).strip("'").split()]
def aligne(L,W,joker=-1.2):
    """Place la suite de mots W dans L ; avant et après, tout autre son est admis. Renvoie [(début, fin, note)] par mot, en secondes, et la note moyenne par image utile (0 = parfait)."""
    # états : nœuds (blanc) et arcs (jeton) de toutes les découpes possibles de chaque mot
    noeuds=[0];arcs=[];ent={0:[]};nm={};n=0;cur=0
    for k,w in enumerate(W):
        c='▁'+w;pos={0:cur}
        for i in range(1,len(c)+1):n+=1;pos[i]=n
        for i in range(len(c)):
            for j in range(i+1,len(c)+1):
                t=TOK.get(c[i:j])
                if t is not None:arcs.append((pos[i],pos[j],t,k))
        cur=pos[len(c)]
    fin=cur;N=n+1;A=len(arcs);de=np.array([a[0] for a in arcs]);vers=np.array([a[1] for a in arcs]);tk=np.array([a[2] for a in arcs])
    par=[[] for _ in range(N)]
    for i,a in enumerate(arcs):par[a[1]].append(i)
    T=len(L);best=np.maximum(L.max(1)*0+joker,L[:,BLK]) # hors réplique : parole quelconque, à prix fixe
    V=np.full(N,-1e9);E=np.full(A,-1e9);V[0]=0;bV=np.zeros((T,N),np.int32);bE=np.zeros((T,A),np.int8)
    tkp={i:[q for q in par[arcs[i][0]] if tk[q]!=tk[i]] for i in range(A)}
    PM=max((len(x) for x in par),default=1);Pm=np.full((N,PM),-1)
    for i,x in enumerate(par):Pm[i,:len(x)]=x
    Qm=np.full((A,PM),-1)
    for i,x in tkp.items():Qm[i,:len(x)]=x
    bQ=np.zeros((T,A),np.int32)
    for t in range(T):
        Ex=np.append(E,-1e9);l=L[t]
        # arcs : rester (0), venir du nœud (1), venir directement d'un arc (2)
        q=Ex[Qm];qi=q.argmax(1);qv=q[np.arange(A),qi];C=np.stack([E,V[de],qv]);b=C.argmax(0);nE=C[b,np.arange(A)]+l[tk];bE[t]=b;bQ[t]=Qm[np.arange(A),qi]
        # nœuds : rester (-1), venir d'un arc
        p=Ex[Pm];pi=p.argmax(1);pv=p[np.arange(N),pi];r=pv>V;nV=np.where(r,pv,V);bV[t]=np.where(r,Pm[np.arange(N),pi],-1)
        cst=np.full(N,l[BLK]);cst[0]=best[t];cst[fin]=best[t];V=nV+cst;E=nE
    e=int(np.argmax([V[fin]]+[E[i] for i in par[fin]]));tot=max([V[fin]]+[E[i] for i in par[fin]])
    st=('N',fin) if e==0 else ('A',par[fin][e-1]);tr=[]
    for t in range(T-1,-1,-1):
        k,i=st
        if k=='A':
            tr.append((t,i));b=bE[t,i]
            if b==1:st=('N',int(de[i]))
            elif b==2:st=('A',int(bQ[t,i]))
        else:
            b=bV[t,i]
            if b>=0:st=('A',int(b))
    R=[[None,None,[]] for _ in W]
    for t,i in tr[::-1]:
        k=arcs[i][3];r=R[k];r[0]=t if r[0] is None else r[0];r[1]=t;r[2].append(L[t,tk[i]]-L[t].max())
    if any(r[0] is None for r in R):return None
    return [(r[0]*PAS,(r[1]+1)*PAS,float(np.mean(r[2]))) for r in R],float(np.mean([x for r in R for x in r[2]]))
def ouvre(zips):
    """Fichiers oreille-voix-*.zip -> {épisode: (infos, [(début, son)])}."""
    import zipfile,json,av
    D={}
    for z in zips:
        z=zipfile.ZipFile(z);I=json.loads(z.read('infos.json'))
        for ep,i in I['ep'].items():
            U=z.read(ep+'.opus');q=0;R=[]
            for t,L in i['w']:
                c=av.CodecContext.create('libopus','r');c.sample_rate=48000;c.layout='mono';X=[]
                r=av.AudioResampler('fltp','mono',HZ)
                for n in L:
                    for f in c.decode(av.Packet(U[q:q+n])):
                        for g in r.resample(f):X.append(g.to_ndarray()[0])
                    q+=n
                R.append((t,np.concatenate(X)))
            D[ep]=(i,R)
    return D
def scene(P,s,marge=5):
    """Situe la scène s (réplique et contexte) dans les passages P d'un épisode. Renvoie les bornes proposées et leurs notes, ou None."""
    for t0,x in P:
        if t0<=s['s']+.05 and s['e']<=t0+len(x)/HZ+.1:break
    else:return None
    u=max(0,int((s['s']-marge-t0)*HZ));b=t0+u/HZ;L=probas(x[u:int((s['e']+marge-t0)*HZ)])
    A=sum([mots(l[0]) for l in s['av']],[]);W=mots(' '.join(l[0] for l in s['li']));B=sum([mots(l[0]) for l in s['ap']],[])
    r=aligne(L,A+W+B)
    if not r:return None
    R=[(p+b,q+b,c) for p,q,c in r[0]];g=L.argmax(1);em=[b+i*PAS for i in range(len(g)) if g[i]!=BLK] # instants où une syllabe est reconnue
    # mot étiré (une syllabe placée loin des autres) : ramené du côté de ses voisins
    for i,(p,q,c) in enumerate(R):
        if q-p>1.3:R[i]=(q-.5,q,c) if i<len(R)-1 and R[i+1][0]-q<.6 else (p,p+.5,c)
    # mots mal reconnus au bord : jamais plus loin que ne le permet un débit lent
    def bord(R):
        R=list(R);n=len(R);b=[i for i in range(n) if R[i][2]>-3.5]
        if not b:return R
        k=b[0]
        if k:R[0]=(max(R[0][0],R[k][0]-.35*k-.5),)+R[0][1:]
        k=n-1-b[-1]
        if k:R[-1]=(R[-1][0],min(R[-1][1],R[b[-1]][1]+.35*k+.5),R[-1][2])
        return R
    li=bord(R[len(A):len(A)+len(W)]);R=bord(R)
    def deb(a):
        v=[t for t in em if t<a-.03];return max(a-.3,min(a-.08,(v[-1] if v else -9)+.16))
    def fin(z):
        v=[t for t in em if t>z+.03];return min(z+.2,max(z-.12,(v[0] if v else 1e9)-.2))
    G=[(R[i+1][0]-R[i][1],R[i][1],R[i+1][0]) for i in range(len(R)-1) if not any(R[i][1]+.3<t<R[i+1][0]-.3 for t in em)] # vrais silences
    return dict(A=li[0][0],Z=li[-1][1],a=deb(li[0][0])+.2,fin=fin(li[-1][1]),s=deb(R[0][0])+.3,e=fin(R[-1][1]),q=float(np.mean([x[2] for x in li])),qt=float(np.mean([x[2] for x in R])),n=len(li),mots=list(zip(W,[round(x[2],1) for x in li],[round(x[0],2) for x in li])),lu=lu(L),trou=max(G,default=(0,0,0)),
        avant=b)

def recale(s,o):
    """Applique à la scène s les bornes o trouvées par scene(). Les scènes réglées à l'oreille (j) et celles que la reconnaissance n'a pas trouvées gardent les leurs."""
    if not o or s.get('j') or o['q']<-6:return False
    r=lambda x:round(x,2)
    s['a']=r(o['a']);s['z']=r(max(o['Z'],o['a']+.3));s['fz']=r(o['fin']-s['z']);s['s']=r(min(o['s'],o['a']+.1));s['e']=r(max(o['Z'],o['e']-.2)) if s['ap'] else r(s['z']);s['fe']=r(max(o['e'],o['fin'])-s['e']);s.pop('x',None);s['p']=1
    g,a,b=o['trou']
    if g>=4:s['x']=[r(a+.7),r(b-.9)]
    return True
