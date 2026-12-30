#!/usr/bin/env python3
"""Fiches des épisodes gagnés dans « À l'oreille » : expressions absentes de VocabEN. Clé : variable OREILLE_CLE, comme oreille.py.
  fiches.py ouvrir SORTIE.json      déchiffre les fiches publiées
  fiches.py publier AJOUT.json      ajoute ou remplace des épisodes, chiffre en fiches-<N+1>.bin et augmente FICHES dans index.html (commit à faire ensuite)
AJOUT.json : {épisode: [{x: expression, l: sens, w: forme entendue, en: phrase entière, fr: traduction, t: secondes, n: remarque facultative}]}, dans l'ordre de l'épisode."""
import sys,os,re,json,glob
from oreille import O,aes
def ouvrir():
    f=glob.glob(O+'/fiches-*.bin')
    if not f:return {'eps':{}}
    b=open(f[0],'rb').read();return json.loads(aes().decrypt(b[:12],b[12:],None))
if __name__=='__main__':
    c,*a=sys.argv[1:] or ['']
    if c=='ouvrir':json.dump(ouvrir(),open(a[0],'w',encoding='utf8'),ensure_ascii=False,indent=1)
    elif c=='publier':
        F=ouvrir()
        for ep,L in json.load(open(a[0],encoding='utf8')).items():
            assert L==sorted(L,key=lambda x:x['t']),ep
            for x in L:assert all(x[k] for k in('x','l','w','en','fr','t')) and x['w'].lower() in x['en'].lower(),x
            F['eps'][ep]=L
        vieux=glob.glob(O+'/fiches-*.bin');p=O+'/index.html';h=open(p,encoding='utf8').read();n=int(re.search(r'const FICHES=(\d+)',h)[1])+bool(vieux);iv=os.urandom(12)
        d=aes().encrypt(iv,json.dumps(F,ensure_ascii=False,separators=(',',':')).encode(),None)
        for f in vieux:os.remove(f)
        open(f'{O}/fiches-{n}.bin','wb').write(iv+d);open(p,'w',encoding='utf8').write(re.sub(r'const FICHES=\d+',f'const FICHES={n}',h));print('fiches',n,{e:len(x) for e,x in F['eps'].items()})
    else:print(__doc__)
