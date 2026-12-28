"""Ordre des See also parallèle à celui de la liste principale (28 décembre 2026).

Dans une fiche, les See also de même famille (to pare, to pare sth down, to pare sth away) suivent l'ordre
des lignes principales auxquelles ils répondent (to whittle, to whittle sth down, to whittle away) : lien de
synonyme ou d'antonyme d'abord, sinon même particule. Le script signale les écarts, à revoir à la main.

Usage : python3 tools/passe_ordre_see_also.py
"""
import re
import sys

sys.path.insert(0, 'tools')
from vocab import *  # noqa
from vocab import _alts, _items  # noqa

PART = set('up down out off in on over away back around round about through along across by into'.split())


def words(m):
    m = re.sub(r'\([^)]*\)', ' ', m)
    return [w for w in re.split(r'[\s/]+', m.lower()) if w and w not in
            ('to', 'a', 'an', 'the', 'be', 'sb', 'sth', 'one\'s', 'oneself', 'doing', 'do')]


def same(a, b):
    a, b = words(a), words(b)
    if not a or not b:
        return False
    x, y = a[0], b[0]
    n = min(len(x), len(y))
    k = next((i for i in range(n) if x[i] != y[i]), n)
    return k >= max(3, min(n, 5) if n < 5 else 4)


def alts(cell):
    return set().union(*[_alts(x) for x in _items(cell)] or [set()])


def link(a, b):
    """1 si a cite b ou b cite a (synonyme, antonyme)."""
    return bool((alts(a[SYN]) | alts(a[ANT])) & _alts(b[M]) or (alts(b[SYN]) | alts(b[ANT])) & _alts(a[M]))


def rank(r, fam):
    """Rang de la ligne principale à laquelle répond le See also r (None si aucune)."""
    o = [i for i, f in enumerate(fam) if link(r, f) and (r[NAT] == f[NAT])] or [i for i, f in enumerate(fam) if link(r, f)]
    if o:
        return min(o), 'lien'
    p = PART & set(words(r[M])[1:])
    o = [i for i, f in enumerate(fam) if p and p & set(words(f[M])[1:])]
    return (min(o), 'particule') if o else (None, '')


def main():
    B = Base()
    n = 0
    for e in dict.fromkeys(r[E] for r in B.rows):
        f = B.fiche(e)
        fam, sa = [r for r in f if not r[TYPE]], [r for r in f if r[TYPE]]
        if len(sa) < 2 or not fam:
            continue
        rk = [rank(r, fam) for r in sa]
        bad = []
        for i in range(len(sa)):
            for j in range(i + 1, len(sa)):
                a, b = rk[i][0], rk[j][0]
                s = same(sa[i][M], sa[j][M])
                if a is not None and b is not None and a > b:
                    bad.append(('F' if s else 'g', i, j))
        if bad:
            n += 1
            print(f"\n== {e}  {'FAMILLE' if any(x[0] == 'F' for x in bad) else 'groupes'} {bad[:4]}")
            for i, r in enumerate(fam):
                print(f'   {i}. {r[M]} [{r[NAT][:4]}] = {(r[T] or "")[:45]} | {r[SYN] or ""} | A {r[ANT] or ""}')
            for i, r in enumerate(sa):
                print(f'   + s{i} {r[M]} [{r[NAT][:4]}] = {(r[T] or "")[:45]} → {rk[i]} | {r[SYN] or ""}')
    print(f'\n{n} fiche(s) à revoir')


if __name__ == '__main__':
    main()
