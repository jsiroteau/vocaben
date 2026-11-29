"""Passe « exemples essentiels » (29 novembre 2026) : ordre des exemples, colonne Essentiels, exemples en plus.
Consignes : passes/exemples_ess/consignes.md.

    python3 tools/passe_essentiels.py init                 lots d'environ 100 lignes (fiches entières), pilote exclu
    python3 tools/passe_essentiels.py next                 réserve le lot suivant et publie la réservation
    python3 tools/passe_essentiels.py lot <n> [début nb]   affiche les fiches du lot (lignes du lot marquées ►)
    python3 tools/passe_essentiels.py review <spec.py>     contrôle avant application (fiche entière, quasi-doublons)
    python3 tools/passe_essentiels.py apply <spec.py>      applique (refuse un nouvel exemple trop proche d'un existant)
    python3 tools/passe_essentiels.py done <n>

spec.py définit SPEC = {clé de ligne: ([ordre], N)} ; clé = « Entrée|Mot|40 premiers caractères de la Traduction »,
ordre = n° d'exemple d'origine (1-based, garde ses formes admises) ou nouvel exemple
(phrase, mot à trouver, traduction, [formes admises]) ; N = nombre d'exemples essentiels.
Pilote (ancien format, n° de ligne dans une liste) : passe_essentiels.py pilote <liste.json> <spec.py>."""
import json
import re
import runpy
import sys
sys.path.insert(0, 'tools')
from vocab import *

D = 'passes/exemples_ess/'
SIM_MAX = 0.7      # au-delà : nouvel exemple refusé (copie ou quasi-doublon d'un exemple de la base)


def key(r):
    return f'{r[E]}|{r[M]}|{(r[T] or "")[:40]}'


def resolve(rows, k):
    o = [r for r in rows if key(r) == k]
    assert len(o) == 1, f'{len(o)} ligne(s) pour la clé {k!r}'
    return o[0]


def toks(s):
    return set(re.findall(r"[a-z']+", s.lower()))


def sim(a, b):
    ta, tb = toks(a), toks(b)
    return len(ta & tb) / len(ta | tb) if ta | tb else 0


def _apply_one(r, order, ess):
    old = [x + (a,) for x, a in zip(getex(r), getadm(r))]
    assert sorted(x for x in order if isinstance(x, int)) == sorted(set(x for x in order if isinstance(x, int))), \
        f'exemple répété dans l\'ordre : {r[M]}'
    new = [old[x - 1] if isinstance(x, int) else tuple(x) for x in order]
    assert 1 <= ess < len(new) or len(new) == 1, f'Essentiels hors limites (au moins un exemple en plus) : {r[M]} {ess}/{len(new)}'
    B_setex(r, new)
    r[ESS] = ess


def B_setex(r, new):
    setex(r, new)


def check_new(B, spec):
    """Nouveaux exemples trop proches d'un exemple existant (hors la ligne elle-même)."""
    allex = [(x[0], r) for r in B.rows for x in getex(r)]
    bad = []
    for k, (order, ess) in spec.items():
        r0 = resolve(B.rows, k)
        for x in order:
            if isinstance(x, int):
                continue
            for a, r in allex:
                if r is not r0 or a == x[0]:
                    s = sim(x[0], a)
                    if s > SIM_MAX and not (r is r0 and a == x[0]):
                        bad.append(f'{k} : « {x[0]} » ≈ {s:.2f} « {a} » ({r[E]} / {r[M]})')
    return bad


def review(B, spec):
    allex = [(x[0], r) for r in B.rows for x in getex(r)]
    for k, (order, ess) in spec.items():
        news = [x for x in order if not isinstance(x, int)]
        r0 = resolve(B.rows, k)
        if not news:
            continue
        print(f'\n[{r0[E]}] LIGNE : {r0[M]} = {r0[T]}')
        for r in B.fiche(r0[E]):
            if r is not r0:
                print(f'     autre : {r[M]} = {r[T]}{" [SA]" if r[TYPE] else ""}')
        for x in news:
            best = max(((sim(x[0], a), a, r) for a, r in allex), key=lambda t: t[0], default=None)
            print(f'   NOUVEAU : {x[0]}  [{x[1]}] → {x[2]}')
            if best and best[0] > 0.4:
                print(f'      ~{best[0]:.2f} [{best[2][E]} / {best[2][M]}] {best[1]}')


def apply(path, force=False):
    B = Base()
    spec = runpy.run_path(path)['SPEC']
    bad = check_new(B, spec)
    if bad and not force:
        raise SystemExit('Nouveaux exemples trop proches d\'un exemple existant :\n' + '\n'.join(bad))
    for k, (order, ess) in spec.items():
        _apply_one(resolve(B.rows, k), order, ess)
    B.save()
    print(len(spec), 'lignes traitées')


def init(size=100):
    B = Base()
    pil = {f'{e}|{m}|{(t or "")[:40]}' for e, m, t in json.load(open(D + 'pilote.json'))}
    lots, cur, last = [], [], None
    for r in B.rows:
        if r[E] != last and len(cur) >= size:
            lots.append(cur); cur = []
        last = r[E]
        if key(r) not in pil and not r[ESS]:
            cur.append(key(r))
    if cur:
        lots.append(cur)
    json.dump(lots, open(D + 'lots.json', 'w'), ensure_ascii=False, indent=0)
    json.dump({str(i + 1): 'à faire' for i in range(len(lots))}, open(D + 'etat.json', 'w'), indent=0)
    print(len(lots), 'lots,', sum(map(len, lots)), 'lignes')


def _git(*a):
    import subprocess
    return subprocess.run(['git', *a], capture_output=True, text=True)


def nxt(tries=3):
    """Réserve le prochain lot et publie aussitôt la réservation (commit + push de etat.json)."""
    _git('pull', '-q', '--rebase', 'origin', 'main')
    reserved = _nxt()
    if not reserved:
        return
    _git('add', D + 'etat.json')
    _git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m',
         f'Passe exemples essentiels : réservation lot {reserved}')
    if _git('push', '-q', 'origin', 'HEAD:main').returncode == 0:
        print(f'réservation du lot {reserved} publiée')
        return
    _git('reset', '-q', '--hard', 'HEAD~1')
    _git('pull', '-q', '--rebase', 'origin', 'main')
    if tries > 1:
        nxt(tries - 1)
    else:
        print('OCCUPÉ : réservation impossible à publier, réessayer plus tard')


def _nxt():
    import datetime as dt
    et = json.load(open(D + 'etat.json'))
    now = dt.datetime.now(dt.timezone.utc)
    for k, v in et.items():
        if v.startswith('en cours'):
            t = dt.datetime.fromisoformat(v.split(' ')[-1])
            if now - t < dt.timedelta(hours=3):
                print(f'OCCUPÉ : lot {k} en cours depuis {t:%H:%M} UTC'); return None
            et[k] = 'à faire'
    todo = [k for k, v in et.items() if v == 'à faire']
    if not todo:
        print('TERMINÉ : tous les lots sont faits'); return None
    et[todo[0]] = f'en cours {now.isoformat()}'
    json.dump(et, open(D + 'etat.json', 'w'), indent=0)
    print(f'LOT {todo[0]} réservé ({len(todo) - 1} restants ensuite)')
    return todo[0]


def done(n):
    et = json.load(open(D + 'etat.json'))
    et[str(n)] = 'fait'
    json.dump(et, open(D + 'etat.json', 'w'), indent=0)
    print(sum(v == 'fait' for v in et.values()), '/', len(et), 'lots faits')


def lot(n, start=0, nb=1000):
    """Fiches entières du lot ; ► = ligne à traiter (avec sa clé), les autres lignes servent de contexte."""
    B = Base()
    keys = json.load(open(D + 'lots.json'))[int(n) - 1][start:start + nb]
    ks = set(keys)
    entries = []
    for k in keys:
        e = k.split('|')[0]
        if e not in entries:
            entries.append(e)
    for e in entries:
        print(f'\n══ {e}')
        for r in B.fiche(e):
            mine = key(r) in ks
            print(f'{"►" if mine else " "} {r[M]} ({r[NAT]}) = {r[T]} | syn: {r[SYN] or "-"} | F{r[FREQ]}'
                  f'{" [SA]" if r[TYPE] else ""}' + (f'\n    clé : {key(r)}' if mine else ''))
            if mine:
                for i, ((a, m, t), adm) in enumerate(zip(getex(r), getadm(r)), 1):
                    print(f'    {i}. {a} [{m}{" | " + adm if adm else ""}] → {t}')


def pilote(listpath, specpath):
    """Ancien format du pilote : SPEC = {n° dans la liste: ([ordre], N)}."""
    B = Base()
    keys = json.load(open(listpath))
    for n, (order, ess) in runpy.run_path(specpath)['SPEC'].items():
        _apply_one(B.find(*keys[n]), order, ess)
    B.save()


if __name__ == '__main__':
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == 'init':
        init()
    elif cmd == 'next':
        nxt()
    elif cmd == 'done':
        done(a[0])
    elif cmd == 'lot':
        lot(a[0], *(int(x) for x in a[1:3]))
    elif cmd == 'review':
        review(Base(), runpy.run_path(a[0])['SPEC'])
    elif cmd == 'apply':
        apply(a[0], force='--force' in a)
    elif cmd == 'pilote':
        pilote(a[0], a[1])
    else:
        print(__doc__)
