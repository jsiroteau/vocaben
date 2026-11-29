"""Passe exemples essentiels : applique une spécification {n: ([ordre], essentiels)} aux lignes d'une liste
(json [[Entrée, Mot, Traduction], ...]). Ordre : n° d'exemple d'origine (1-based, garde ses formes admises)
ou nouvel exemple (phrase, mot à trouver, traduction, formes admises).
Usage : python3 tools/passe_essentiels.py <liste.json> <spec.py>          applique la spécification
        python3 tools/passe_essentiels.py review <liste.json> <spec.py>   avant d'appliquer : pour chaque nouvel exemple,
            toutes les autres lignes de la fiche (le sens relève-t-il d'une ligne voisine ?) et l'exemple le plus proche
            de la base (copie ou quasi-doublon ?)"""
import re
import json, runpy, sys
sys.path.insert(0, 'tools')
from vocab import *

def apply(B, keys, spec):
    for n, (order, ess) in spec.items():
        e, m, t = keys[n]
        r = B.find(e, m, t)
        old = [x + (a,) for x, a in zip(getex(r), getadm(r))]
        new = [old[x - 1] if isinstance(x, int) else x for x in order]
        assert 1 <= ess <= len(new), (m, ess)
        B.setex(r, new)
        r[ESS] = ess

def review(B, keys, spec):
    allex = [(x[0], r[E], r[M]) for r in B.rows for x in getex(r)]
    toks = lambda s: set(re.findall(r"[a-z']+", s.lower()))
    for n, (order, ess) in spec.items():
        news = [x for x in order if not isinstance(x, int)]
        if not news:
            continue
        e, m, t = keys[n]
        print(f'#{n} [{e}] LIGNE : {m} = {t}')
        for r in B.fiche(e):
            if not (r[M] == m and r[T] == t):
                print(f'     autre : {r[M]} = {r[T]}{" [SA]" if r[TYPE] else ""}')
        for x in news:
            tk = toks(x[0])
            best = max(((len(tk & toks(a)) / len(tk | toks(a)), a, ee, mm) for a, ee, mm in allex), default=None)
            print(f'   NOUVEAU : {x[0]}')
            if best and best[0] > 0.4:
                print(f'      ~{best[0]:.2f} [{best[2]} / {best[3]}] {best[1]}')


if __name__ == '__main__':
    B = Base()
    if sys.argv[1] == 'review':
        review(B, json.load(open(sys.argv[2])), runpy.run_path(sys.argv[3])['SPEC'])
        sys.exit()
    apply(B, json.load(open(sys.argv[1])), runpy.run_path(sys.argv[2])['SPEC'])
    B.save()
