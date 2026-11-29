"""Passe exemples essentiels : applique une spécification {n: ([ordre], essentiels)} aux lignes d'une liste
(json [[Entrée, Mot, Traduction], ...]). Ordre : n° d'exemple d'origine (1-based, garde ses formes admises)
ou nouvel exemple (phrase, mot à trouver, traduction, formes admises).
Usage : python3 tools/passe_essentiels.py <liste.json> <spec.py>"""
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

if __name__ == '__main__':
    B = Base()
    apply(B, json.load(open(sys.argv[1])), runpy.run_path(sys.argv[2])['SPEC'])
    B.save()
