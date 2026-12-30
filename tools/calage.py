#!/usr/bin/env python3
"""Paliers de décalage entre sous-titres et son, d'après le fichier enregistré par « À l'oreille » (Réglages, Calage).
  calage.py DOSSIER_DU_ZIP oreille/temps-suits.json [coût d'une marche, 5] [2 : marches dans les deux sens]
Vidéo remplacée ou sous-titres irréguliers (The Good Wife) : coût 16, deux sens. Temps bruts de cette série : oreille/temps-gw.json au commit d3aa10e.
Le zip contient <épisode>.u8 (volume de la voix, un octet par 20 ms). Résultat par épisode : début et fin du palier (temps du texte), décalage à ajouter, points ; et le score comparé à celui d'un son décalé de force (hasard).
Hypothèse : paliers croissants, avec une marche seulement pendant un silence des sous-titres (coupure publicitaire). Le décalage trouvé est environ 0,05 s trop grand."""
import sys,json,glob,os
import numpy as np
P,LO,HI=.1,-5,20
def temps(f):
    o={}
    for e,L in json.load(open(f)).items():
        p=0;o[e]=U=[]
        for i in range(0,len(L),2):p+=L[i];U.append((p/20,(p+L[i+1])/20))
    return o
def traits(E):
    n=len(E)//5;v=E[:5*n].reshape(n,5).max(1).astype(float);o=np.zeros(n);L=300
    for d in range(0,n,L):
        s=np.sort(v[max(0,d-L):d+2*L]);b=s[int(.2*(len(s)-1))];h=max(s[int(.92*(len(s)-1))],b+12);o[d:d+L]=np.clip((v[d:d+L]-b)/(h-b),0,1)
    f=np.convolve(o,np.ones(5)/5,'same');a=np.zeros(n);a[5:-5]=f[8:n-2]-f[2:n-8]
    return (o-o.mean())/o.std(),(a-a.mean())/a.std()
def points(U,V,A):
    N=round((HI-LO)/P)+1;K=np.arange(N);c=np.concatenate([[0],np.cumsum(V)]);M=np.zeros((len(U),N));q=lambda x:np.clip(x,0,len(V))
    for i,(a,z) in enumerate(U):
        i0,i1=q(round((a+LO)/P)+K),q(round((z+LO)/P)+K);M[i]=(c[i1]-c[i0])*P;g=a-(U[i-1][1] if i else a-10)
        if g>.25:M[i]+=A[np.clip(i0,0,len(A)-1)]-(c[i0]-c[q(i0-int(min(g,3)/P))])*P
    return M
def paliers(U,M,cout=5,mini=.3,maxi=3.5,silence=4,deux=False):
    n,N=M.shape;p=M[0].copy();H=[];a,b=round(mini/P),round(maxi/P)
    for i in range(1,n):
        q=p.copy();h=np.arange(N)
        if U[i][0]-U[i-1][1]>=silence:
            for k in range(a,N):
                l=max(0,k-b);j=l+p[l:k-a+1].argmax()
                if p[j]-cout>q[k]:q[k]=p[j]-cout;h[k]=j
            if deux:
                for k in range(N-a):
                    j=k+a+p[k+a:k+b+1].argmax()
                    if p[j]-cout>q[k]:q[k]=p[j]-cout;h[k]=j
        H.append(h);p=q+M[i]
    k=int(p.argmax());t=p[k];c=[k]
    for h in H[::-1]:k=int(h[k]);c.append(k)
    return t,c[::-1]
if __name__=='__main__':
    T=temps(sys.argv[2]);cout=float(sys.argv[3]) if len(sys.argv)>3 else 5;deux=len(sys.argv)>4;LO,HI=(-10,10) if deux else (LO,HI);o=dict(deux=deux,silence=2 if deux else 4)
    for e,U in T.items():
        f=os.path.join(sys.argv[1],e+'.u8')
        if not os.path.exists(f):continue
        E=np.fromfile(f,np.uint8);V,A=traits(E[:np.nonzero(E>1)[0][-1]]);M=points(U,V,A);t,c=paliers(U,M,cout,**o)
        w=max(paliers(U,points(U,np.roll(V,round(s/P)),np.roll(A,round(s/P))),cout,**o)[0] for s in (200,-300,500,-700,900))
        print(f'{e} : {t:.0f} points, hasard {w:.0f}');d=0
        for i in range(1,len(c)+1):
            if i==len(c) or c[i]!=c[d]:print(f'   {U[d][0]:.1f} à {U[i-1][1]:.1f} : {LO+c[d]*P:+.1f} s, {M[d:i,c[d]].sum():.0f} points');d=i
