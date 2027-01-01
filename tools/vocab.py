"""Outil de travail pour vocab.xlsx (base VocabEN).

Usage en ligne de commande (depuis la racine du dépôt) :
    python3 tools/vocab.py show <entrée> [<entrée>...]   affiche une ou plusieurs fiches
    python3 tools/vocab.py grep <regex>                    lignes dont Mot/Traduction/Synonymes correspondent
    python3 tools/vocab.py check                           contrôles automatiques (bloquants, dont mot à trouver en mot entier)
    python3 tools/vocab.py lint                            avertissements : défauts probables à revoir (LINT_OK pour les cas admis)

Usage en Python :
    import sys; sys.path.insert(0, 'tools'); from vocab import *
    B = Base()                       # charge vocab.xlsx
    r = B.find('to grieve', 'to grieve')          # une ligne (liste modifiable)
    r[T] = 'nouvelle traduction'; B.setex(r, [(ex, mot, trad), ...])
    B.insert_after(r, B.row('to grieve', 'to grieve sb', 'verb', 'peiner qn', ex=[...], zipf_of='grieve'))
    B.save()                         # contrôle puis enregistre (refuse si erreur)
"""
import re
from pathlib import Path
import sys

import openpyxl
from openpyxl.styles import Font

FILE = 'vocab.xlsx'
# Index des colonnes
E, M, NAT, T, SYN, ANT, FA = range(7)
FREQ, ZIPF, TYPE = 22, 23, 24
ADM = 25              # Admis 1-5 (colonnes 25 à 29) : formes admises dans le texte à trous, séparées par « / »
CONF = 30             # Confus : mots proches mais faux dans tous les exemples (distracteurs du QCM de discrimination)
ESS = 31              # Essentiels : nombre d'exemples montrés à l'apprentissage (les premiers) ; vide = tous
MAXEX = 8             # exemples 6 à 8 : colonnes ajoutées en fin de tableau (l'appli lit les colonnes par leur nom)
TOUR = 44             # Tournure 1-8 : phrase (ou fragment) où un synonyme de même sens passe, avec la construction qu'il
                      # demande ; le synonyme est entre astérisques (« an *exciting* match »), plusieurs séparées par « / »
TPS = 52              # Temps 1-8 : mot à trouver à l'autre temps (présent / prétérit), compté juste quand rien dans la phrase
                      # n'impose le temps ; calculé par tools/passe_temps.py
NCOL = 60
HEADER_ADM = [f'Admis {k}' for k in range(1, 6)]
HEADER_EXT = ['Essentiels'] + [f'{n} {k}' for k in range(6, MAXEX + 1) for n in ('Exemple', 'Mot à trouver', 'Traduction')] \
    + [f'Admis {k}' for k in range(6, MAXEX + 1)] + [f'Tournure {k}' for k in range(1, MAXEX + 1)] \
    + [f'Temps {k}' for k in range(1, MAXEX + 1)]


def exc(k):
    """Colonnes (exemple, mot à trouver, traduction) de l'exemple k (0 à MAXEX-1)."""
    b = 7 + 3 * k if k < 5 else 32 + 3 * (k - 5)
    return b, b + 1, b + 2


def admc(k):
    return ADM + k if k < 5 else 41 + (k - 5)


def ness(r):
    """Nombre d'exemples essentiels (tous si la colonne est vide)."""
    n = len(getex(r))
    return min(int(r[ESS]), n) if r[ESS] else n


def zipf(word):
    try:
        from wordfreq import zipf_frequency
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'wordfreq', '--break-system-packages'])
        from wordfreq import zipf_frequency
    return round(zipf_frequency(word, 'en'), 2)


def freq_class(z):
    return 1 if z >= 4.87 else 2 if z >= 4.16 else 3 if z >= 3.5 else 4


def getex(r):
    return [tuple(r[c] for c in exc(k)) for k in range(MAXEX) if r[exc(k)[0]]]


def getadm(r):
    """Formes admises de chaque exemple (liste parallèle à getex), chaînes vides si aucune."""
    return [r[admc(k)] or '' for k in range(MAXEX) if r[exc(k)[0]]]


def gettour(r):
    """Autres tournures de chaque exemple (liste parallèle à getex), chaînes vides si aucune."""
    return [r[TOUR + k] or '' for k in range(MAXEX) if r[exc(k)[0]]]


def settour(r, k, text):
    """text : « an *exciting* match / … » pour l'exemple k (0 à MAXEX-1), None pour effacer."""
    r[TOUR + k] = text or None


def setadm(r, k, forms):
    """forms : liste de formes (ou chaîne « a / b ») admises pour l'exemple k (0 à MAXEX-1)."""
    if isinstance(forms, (list, tuple)):
        forms = ' / '.join(f for f in forms if f)
    r[admc(k)] = forms or None


def setex(r, ex):
    """ex : triplets (exemple, mot à trouver, traduction), ou quadruplets avec les formes admises.
    Sans 4e élément, un exemple inchangé (même phrase, même mot à trouver) garde ses formes admises."""
    assert len(ex) <= MAXEX, f'{MAXEX} exemples au plus'
    old = {(r[exc(k)[0]], r[exc(k)[1]]): r[admc(k)] for k in range(MAXEX) if r[exc(k)[0]]}
    oldp = {(r[exc(k)[0]], r[exc(k)[1]]): r[TPS + k] for k in range(MAXEX) if r[exc(k)[0]]}
    oldt = {r[exc(k)[0]]: r[TOUR + k] for k in range(MAXEX) if r[exc(k)[0]]}   # tournure gardée si la phrase est inchangée
    for k in range(MAXEX):
        i, j, l = exc(k)
        r[i] = r[j] = r[l] = r[admc(k)] = r[TOUR + k] = r[TPS + k] = None
    for k, x in enumerate(ex):
        a, b, c = x[:3]
        i, j, l = exc(k)
        r[i], r[j], r[l] = a, b, c
        v = (' / '.join(x[3]) if isinstance(x[3], (list, tuple)) else x[3]) if len(x) > 3 else old.get((a, b))
        r[admc(k)] = v or None
        r[TOUR + k] = oldt.get(a)
        r[TPS + k] = oldp.get((a, b))


class Base:
    def __init__(self, path=FILE):
        self.path = path
        ws = openpyxl.load_workbook(path)['Vocab']
        self.header = [c.value for c in ws[1]][:NCOL]
        self.header += [None] * (CONF + 1 - len(self.header)) if len(self.header) <= CONF else []
        if len(self.header) <= CONF:
            assert self.header[:ADM] and self.header[TYPE] == 'Type', 'colonnes inattendues'
            self.header = self.header[:ADM] + HEADER_ADM + ['Confus']
        assert self.header[ADM:CONF] == HEADER_ADM, 'colonnes Admis 1-5 attendues après Type'
        assert self.header[CONF] == 'Confus', 'colonne Confus attendue après Admis 5'
        if len(self.header) == CONF + 1 or self.header[ESS] is None:
            self.header = self.header[:CONF + 1] + HEADER_EXT
        if len(self.header) in (TOUR, TPS):   # base d'avant les colonnes Tournure, puis Temps
            self.header = self.header[:ESS] + HEADER_EXT
        assert self.header[ESS:] == HEADER_EXT, 'colonnes Essentiels, Exemple 6-8, Admis 6-8 attendues après Confus'
        self.rows = [list(r)[:NCOL] + [None] * (NCOL - len(r)) for r in ws.iter_rows(min_row=2, values_only=True)]

    setex = staticmethod(setex)
    getex = staticmethod(getex)
    getadm = staticmethod(getadm)
    setadm = staticmethod(setadm)

    def fiche(self, entree):
        return [r for r in self.rows if r[E] == entree]

    def find(self, entree, mot, tr=None):
        """Ligne unique (Entrée, Mot), tr = début de la Traduction pour départager."""
        o = [r for r in self.rows if r[E] == entree and r[M] == mot and (tr is None or (r[T] or '').startswith(tr))]
        assert len(o) == 1, f'{len(o)} ligne(s) pour {entree!r} / {mot!r} / {tr!r}'
        return o[0]

    def row(self, entree, mot, nature, trad, syn=None, ant=None, fa=None, ex=(), zipf_of=None, assoc=False):
        """Nouvelle ligne ; zipf_of = mot distinctif sur lequel calculer la fréquence."""
        r = [None] * NCOL
        r[:7] = [entree, mot, nature, trad, syn, ant, fa]
        setex(r, list(ex))
        if zipf_of:
            r[ZIPF] = zipf(zipf_of)
            r[FREQ] = freq_class(r[ZIPF])
        r[TYPE] = 'association' if assoc else None
        return r

    def insert_after(self, ref, *new):
        i = self.rows.index(ref)
        self.rows[i + 1:i + 1] = list(new)

    def move(self, r, entree, after=None):
        """Déplace une ligne vers une autre fiche (à la fin, ou après la ligne `after`)."""
        self.rows.remove(r)
        r[E] = entree
        if after is None:
            last = max(i for i, x in enumerate(self.rows) if x[E] == entree)
            self.rows.insert(last + 1, r)
        else:
            self.insert_after(after, r)

    def add_entry(self, entree, rows):
        """Nouvelle fiche, insérée à sa place alphabétique."""
        assert not self.fiche(entree), 'la fiche existe déjà'
        names = []
        for r in self.rows:
            if r[E] not in names:
                names.append(r[E])
        nxt = next((n for n in sorted(names + [entree]) if n > entree), None)
        i = len(self.rows) if nxt is None else next(k for k, r in enumerate(self.rows) if r[E] == nxt)
        self.rows[i:i] = rows

    def check(self):
        issues, seen = [], set()
        for r in self.rows:
            for a, m, t in getex(r):
                if not m or m.lower() not in a.lower():
                    issues.append(f'mot à trouver absent : {r[M]} | {a} | {m}')
                if not t:
                    issues.append(f'traduction d\'exemple manquante : {r[M]} | {a}')
                # l'appli remplace la première occurrence (sous-chaîne) : elle doit être un mot entier
                i = a.lower().find(m.lower()) if m else -1
                if i >= 0 and not m.startswith('-') and (
                        (i > 0 and a[i - 1].isalpha()) or (i + len(m) < len(a) and a[i + len(m)].isalpha())):
                    issues.append(f'mot à trouver d\'abord trouvé dans un autre mot : {r[M]} | {a} | {m}')
            if r[T] and ';' in r[T]:
                issues.append(f'« ; » dans Traduction : {r[M]}')
            k = (r[E], r[M], r[T])
            if k in seen:
                issues.append(f'doublon : {k}')
            seen.add(k)
            for k in range(MAXEX):
                if r[admc(k)] and not r[exc(k)[0]]:
                    issues.append(f'formes admises sans exemple : {r[M]} | Admis {k + 1}')
                elif r[admc(k)]:
                    forms = [f.strip() for f in str(r[admc(k)]).split('/')]
                    if any(not f for f in forms) or any(f.lower() == (r[exc(k)[1]] or '').lower() for f in forms):
                        issues.append(f'formes admises vides ou identiques au mot à trouver : {r[M]} | {r[admc(k)]}')
            for k in range(MAXEX):
                t = r[TOUR + k]
                if t and (not r[exc(k)[0]] or any(x.count('*') % 2 or not re.search(r'\*[^*]+\*', x) for x in t.split('/'))):
                    issues.append(f'tournure sans exemple ou sans synonyme entre astérisques : {r[M]} | Tournure {k + 1}')
            present = [bool(r[exc(k)[0]]) for k in range(MAXEX)]
            if any(present[k + 1] and not present[k] for k in range(MAXEX - 1)):
                issues.append(f'exemple manquant avant un exemple suivant : {r[M]}')
            if r[ESS] is not None and (not isinstance(r[ESS], int) or not 1 <= r[ESS] <= len(getex(r))):
                issues.append(f'Essentiels hors limites : {r[M]} | {r[ESS]}')
            ex = [x[0] for x in getex(r)]
            if len(ex) != len(set(ex)):
                issues.append(f'exemple répété : {r[M]}')
        return issues

    def save(self, force=False):
        issues = self.check()
        if issues and not force:
            raise SystemExit('Contrôle en échec :\n' + '\n'.join(issues[:50]))
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Vocab'
        ws.append(self.header)
        for c in ws[1]:
            c.font = Font(name='Calibri', size=11, bold=True)
        for r in self.rows:
            ws.append(r)
        wb.save(self.path)
        print(f'{len(self.rows)} lignes enregistrées, contrôle OK')


# ── Avertissements (lint) : défauts probables, à revoir à la main ──────────
# Chaque cas revu et jugé correct va dans LINT_OK (catégorie, Mot, cible) pour ne plus être signalé.
LINT_OK = {
    # 29 décembre 2026 : main, mot général (et basique), ne renvoie pas vers foremost
    ('symétrie', 'foremost', 'main'),
    # 28 décembre 2026 : to impose, mot général (infliger, imposer, instaurer) ; to issue, remise plus officielle (délivrer)
    ('symétrie', 'to hand sth out', 'to impose sth'), ('symétrie', 'to issue sth (to sb)', 'to hand sth out'),
    # 23 décembre 2026 : to renounce (acte officiel), cas particulier de to give up ; to grift (US) renvoie au mot général to con
    ('symétrie', 'to renounce sth', 'to give up sth'), ('symétrie', 'to grift', 'to con'),
    # 20 décembre 2026 (relecture des synonymes sans exemple admis) : renvois gardés à sens unique
    ('symétrie', 'a charge', 'a fee'), ('symétrie', 'obnoxious', 'revolting'),
    ('symétrie', 'outspoken', 'frank'), ('symétrie', 'an area', 'a realm'), ('symétrie', 'to stake (on)', 'to bet (on)'),
    ('symétrie', 'to stake (on)', 'to gamble on'), ('symétrie', 'an indictment', 'a charge (against)'),
    ('symétrie', 'to lay sth out', 'to design sth'), ('symétrie', 'a dip', 'a drop'),
    # 16 décembre 2026 : to consume, to sap et a burden, mots plus généraux, ne renvoient pas vers to use up, to drain, a drain (on)
    ('symétrie', 'to consume', 'to use up'), ('symétrie', 'to sap', 'to drain'), ('symétrie', 'a drain (on)', 'a burden'),
    # 15 décembre 2026 (soir) : an outage, mot général (tout service) ; a gumshoe, cas particulier de a sleuth
    ('symétrie', 'a blackout', 'an outage'), ('symétrie', 'a gumshoe', 'a sleuth'),
    # 15 décembre 2026 : meagre, mot général (salaires, épargne, résultats), slender « maigre (preuves, ressources) » y renvoie
    ('réponse', 'a patron of the arts', 'arts'), ('réponse', 'to exert pressure/influence on sb', 'influence'),  # mots français
    ('symétrie', 'slender', 'meagre'),
    # 13 décembre 2026 : a facility, mot général (site, installation) ; to boom, cas particulier de to thrive / to flourish
    ('symétrie', 'a plant', 'a facility'), ('symétrie', 'a factory', 'a facility'),
    ('symétrie', 'to boom', 'to thrive'), ('symétrie', 'to boom', 'to flourish'),
    # 10 décembre 2026 : consigner par écrit et rejeter une accusation, cas particuliers renvoyant au mot général
    ('symétrie', 'to put sth down (in writing)', 'to record sth'), ('symétrie', 'to repudiate sth', 'to deny sth'),
    ('expressions', 'the tide turns / to turn the tide', ''),
    # 5 décembre 2026 : to run into sb (personnes seulement), cas particulier de to come across sb/sth
    ('symétrie', 'to run into sb', 'to come across sb'),
    # 27 novembre 2026 : to prevent, mot général ; les cas particuliers y renvoient à sens unique
    ('symétrie', 'to avert', 'to prevent'), ('symétrie', 'to head sth off', 'to prevent sth'), ('symétrie', 'to preclude', 'to prevent'),
    ('symétrie', 'to forestall', 'to prevent'), ('symétrie', 'to stave sth off', 'to prevent sth'), ('symétrie', 'to ward sth off', 'to prevent sth'),
    ('symétrie', 'to bar sb from (doing) sth', 'to prevent sb from doing sth'),
    # 23 novembre 2026 : éconduire qn, cas particulier renvoyant au mot général (to rebuff vaut aussi pour une offre)
    ('symétrie', 'to brush sb off', 'to rebuff sb'),
    # 21 novembre 2026 (cas tranchés de la passe mots confus) : sane « sensé » plus étroit que sensible
    ('symétrie', 'sane', 'sensible'),
    # 21 novembre 2026 (passe mots confus, revue lot 11) : cas particulier renvoyant au mot général
    ('symétrie', 'deprivation', 'hardship'),
    # 21 novembre 2026 (passe mots confus, revue lot 10) : cas particuliers renvoyant au mot général
    ('symétrie', 'a gulf', 'a gap'), ('symétrie', 'glossy', 'shiny'),
    # 21 novembre 2026 (passe mots confus, revue lot 9) : cas particuliers renvoyant au mot général
    ('symétrie', 'a failing', 'a fault'), ('symétrie', 'a footing', 'a balance'), ('symétrie', 'frailty', 'weakness'),
    # 21 novembre 2026 (passe mots confus, revue lot 8) : cas particulier renvoyant au mot général
    ('symétrie', 're-engineering', 'an overhaul'),
    # 21 novembre 2026 (passe mots confus, revue lot 7) : cas particuliers renvoyant au mot général
    ('symétrie', 'to dim', 'to dwindle'), ('symétrie', 'to dig into sth', 'to draw on/upon sth'),
    # 21 novembre 2026 (passe mots confus, revue lot 6) : cas particuliers renvoyant au mot général
    ('symétrie', 'askew', 'crooked'), ('symétrie', 'a fraudster', 'a crook'),
    # 21 novembre 2026 (passe mots confus, revue lot 5) : cas particulier renvoyant au mot général
    ('symétrie', 'compensation', 'pay'),
    # 21 novembre 2026 (passe mots confus, revue lot 4) : cas particuliers renvoyant au mot général
    ('symétrie', 'canny', 'cautious'), ('symétrie', 'a chore', 'a task'),
    # 21 novembre 2026 (passe mots confus, revue lot 3) : cas particuliers renvoyant au mot général
    ('symétrie', 'a (spending) binge', 'a frenzy'), ('symétrie', 'a faint', 'a blackout'),
    # 21 novembre 2026 (passe mots confus, revue lot 1) : cas particulier renvoyant au mot général
    ('symétrie', 'a buyout', 'an acquisition'),
    # 21 novembre 2026 (passe mots confus, lot 53) : cas particulier renvoyant au mot général
    ('symétrie', 'the dole', 'welfare'),
    # 21 novembre 2026 (passe mots confus, lot 52) : la locution ne remplace yield que dans une construction
    ('symétrie', 'to bear interest', 'to yield'),
    # 21 novembre 2026 (passe mots confus, lot 51) : cas particuliers renvoyant au mot général
    ('symétrie', 'an undertaking', 'a task'), ('symétrie', 'a warrant', 'a basis'),
    # 21 novembre 2026 (passe mots confus, lot 50) : cas particuliers renvoyant au mot général
    ('symétrie', 'to taint', 'to mar'), ('symétrie', 'at full throttle', 'at full blast'),
    ('symétrie', 'to thrust sth (up)on sb', 'to impose sth (on sb/sth)'),
    # 21 novembre 2026 (passe mots confus, lot 49) : cas particuliers renvoyant au mot général
    ('symétrie', 'to subscribe to', 'to share sth'), ('symétrie', 'to swing sb/sth', 'to tip sth'),
    ('symétrie', 'to tamper with', 'to falsify'), ('symétrie', 'to grift', 'to swindle'),
    # 21 novembre 2026 (passe mots confus, lot 47) : cas particuliers renvoyant au mot général
    ('symétrie', 'to stagger', 'to spread'), ('symétrie', 'spare', 'free'),
    # 21 novembre 2026 (passe mots confus, lot 45) : cas particulier renvoyant au mot général
    ('symétrie', 'to retire from sth', 'to withdraw (from)'),
    # 21 novembre 2026 (passe mots confus, lot 44) : cas particuliers renvoyant au mot général
    ('symétrie', 'to bail out sb/sth', 'to rescue'), ('symétrie', 'to relinquish sth', 'to quit sth'),
    # 21 novembre 2026 (passe mots confus, lot 43) : cas particuliers renvoyant au mot général
    ('symétrie', 'produce', 'goods'), ('symétrie', 'to go into effect', 'to kick in'),
    # 21 novembre 2026 (passe mots confus, lot 41) : cas particuliers renvoyant au mot général
    ('symétrie', 'a meltdown', 'a collapse'), ('symétrie', 'to melt away', 'to dwindle'), ('symétrie', 'a notice', 'a warning'),
    ('symétrie', 'to tarnish sth', 'to mar'), ('symétrie', 'to outlast', 'to outlive'),
    # 21 novembre 2026 (passe mots confus, lot 40) : cas particulier renvoyant au mot général
    ('symétrie', 'to make up sth', 'to represent'),
    # 21 novembre 2026 (passe mots confus, lot 36) : cas particulier renvoyant au mot général
    ('symétrie', 'to hand sth down', 'to deliver sth'),
    # 21 novembre 2026 (passe mots confus, lot 35) : cas particulier renvoyant au mot général
    ('symétrie', 'finicky', 'tricky'),
    # 21 novembre 2026 (passe mots confus, lot 34) : cas particuliers renvoyant au mot général
    ('symétrie', 'a foundation', 'a trust'), ('symétrie', 'to forgo (forwent, forgone)', 'to give up sth'),
    # 21 novembre 2026 (passe mots confus, lot 33) : cas particuliers renvoyant au mot général
    ('symétrie', 'to fiddle', 'to falsify'), ('symétrie', 'a failing', 'a weakness'), ('symétrie', 'a failing', 'a flaw'),
    ('symétrie', 'a shortcoming', 'a weakness'), ('symétrie', 'a shortcoming', 'a flaw'),
    # 21 novembre 2026 (passe mots confus, lot 31) : cas particuliers renvoyant au mot général
    ('symétrie', 'to make redundant', 'to dismiss'), ('symétrie', 'to lay sb off', 'to dismiss sb'), ('symétrie', 'a layoff', 'a dismissal'),
    ('symétrie', 'hard-driving', 'demanding'), ('symétrie', 'to ease', 'to loosen sth'), ('symétrie', 'to elicit', 'to draw'),
    # 21 novembre 2026 (passe mots confus, lot 30) : cas particulier renvoyant au mot général
    ('symétrie', 'to cut sth back', 'to prune sth'),
    # 21 novembre 2026 (passe mots confus, lot 29) : cas particuliers renvoyant au mot général
    ('symétrie', 'a contender (for)', 'a candidate'), ('symétrie', 'a cross-section', 'a sample'),
    # 21 novembre 2026 (passe mots confus, lot 28) : cas particuliers renvoyant au mot général
    ('symétrie', 'a challenger', 'a competitor'), ('symétrie', 'a claimant', 'an applicant'),
    # 21 novembre 2026 (passe mots confus, lot 27) : cas particuliers renvoyant au mot général
    ('symétrie', 'to breed sth', 'to give rise to'), ('symétrie', 'to bribe sb', 'to corrupt sb'), ('symétrie', 'bustling', 'lively'),
    # 21 novembre 2026 (passe mots confus, lot 26) : cas particuliers renvoyant au mot général
    ('symétrie', 'a blaze', 'a fit'), ('symétrie', 'to break down', 'to collapse'), ('symétrie', 'a breakdown', 'a collapse'),
    ('symétrie', 'a boost', 'a rise'),
    # 21 novembre 2026 (passe mots confus, lot 25) : to belie (masquer) et to endow sth (doter) cas particuliers de to conceal et to fund
    ('symétrie', 'to belie', 'to conceal'), ('symétrie', 'to endow sth', 'to fund'),
    # 21 novembre 2026 (passe mots confus, lot 20) : to offshore (délocaliser à l'étranger) cas particulier de to relocate
    ('symétrie', 'to offshore', 'to relocate (sth)'),
    # 21 novembre 2026 (passe mots confus, lot 16) : a spouse (conjoint marié ou pacsé) cas particulier de a partner
    ('symétrie', 'a spouse', 'a partner'),
    # 21 novembre 2026 (passe mots confus, lot 15) : cas particuliers renvoyant au mot général
    ('symétrie', 'naked', 'blatant'), ('symétrie', 'to narrow sth down', 'to whittle sth down (to)'),
    ('symétrie', 'guarded', 'cautious'), ('symétrie', 'to notch up sth', 'to record'),
    # 21 novembre 2026 (passe mots confus, lot 13) : a price tag (étiquette de prix) cas particulier de a label
    ('symétrie', 'a price tag', 'a label'),
    # 21 novembre 2026 (passe mots confus, lot 12) : a turnover (chiffre d'affaires d'une entreprise) cas particulier de revenue
    ('symétrie', 'a turnover', 'revenue'),
    # 19 novembre 2026 : verbes sans « to » en tête
    ('nature', 'not to have a clue', 'verb'), ('nature', 'the tide turns / to turn the tide', 'verb'),
    # 18 novembre 2026 : to be anxious to (désir teinté d'inquiétude) cas particulier de to be eager to
    ('symétrie', 'to be anxious to do sth', 'to be eager to do sth'),
    # 1er janvier 2027 : to fall over, mot général, cité à sens unique par to topple (over) et to tip over
    ('symétrie', 'to topple (over)', 'to fall over'), ('symétrie', 'to tip over', 'to fall over'),
    # 17 novembre 2026 : to topple (régime) cas particulier de to collapse
    ('symétrie', 'to topple', 'to collapse'),
    # revus le 6 novembre 2026 : synonyme partiel admis à sens unique
    ('symétrie', 'to assert oneself', 'to stand up for oneself'), ('symétrie', 'bait', 'a lure'),
    ('symétrie', 'to quell sth', 'to crush sth'), ('symétrie', 'to bear witness against sb', 'to testify (against sb)'),
    ('symétrie', 'a longing for sth / a longing to do sth', 'a desire'),
    # renvoi vers une autre nature admis (mot basique ou même famille)
    ('nature', 'a concern (for/about/over)', 'a worry'), ('nature', 'patronage', 'support'), ('nature', 'strain', 'pressure'),
    ('nature', 'a bet', 'a wager'), ('nature', 'a hinge', 'a pivot'), ('nature', 'to match', 'to equal'),
    ('nature', 'a prop', 'a support'), ('nature', '(a) pursuit', 'a search'), ('nature', 'rotten', 'corrupt'),
    ('nature', 'to bill', 'to invoice'), ('nature', 'to stabilize', 'to steady'), ('nature', 'to stabilize sth', 'to steady sth'),
    ('nature', 'to carry on (about)', 'to make a fuss (about/over)'), ('nature', 'to kick up a fuss', 'to make a fuss (about/over)'),
    ('nature', 'to make a fuss (about/over sth) / a fuss', 'to kick up a fuss'),
    ('nature', 'to make a fuss (about/over sth) / a fuss', 'to carry on (about)'),
    ('symétrie', 'a make', 'a brand'), ('symétrie', 'taut', 'tight'),  # cas particuliers (15 novembre 2026)
    ('symétrie', 'an invoice', 'a bill'), ('symétrie', 'a grudge', 'resentment'), ('symétrie', 'a clout', 'a blow'), ('symétrie', 'a patron', 'a backer'),
    ('symétrie', 'a bust', 'a collapse'),  # cas particuliers du mot cible (14 novembre 2026)  # invoice = cas particulier de bill (facture commerciale) : renvoi à sens unique
    ('symétrie', 'a bank clerk', 'a cashier'), ('symétrie', 'a bank teller', 'a cashier'),
    ('symétrie', 'a patron', 'a customer'),  # cas particuliers (passe formes admises, lots 2-3, 14 novembre 2026)
    ('symétrie', 'a proxy', 'a representative (of)'), ('symétrie', 'takings', 'receipts'),  # cas particuliers (passe formes admises, lots 7-8, 14 novembre 2026)
    ('symétrie', 'back pay', 'arrears'),  # cas particulier (passe formes admises, lot 18, 14 novembre 2026)
    ('symétrie', 'to salvage', 'to save'),  # cas particulier (passe formes admises, lot 20, 15 novembre 2026)
    ('symétrie', 'an alien', 'a foreigner'), ('symétrie', 'allegedly', 'supposedly'), ('symétrie', 'auspicious', 'promising'), ('symétrie', 'the lower class', 'the working class'), ('symétrie', 'conveniences', 'amenities'), ('symétrie', 'custom', 'tailor-made'), ('symétrie', 'dim', 'faint'), ('symétrie', 'slippery', 'elusive'), ('symétrie', 'ephemeral', 'fleeting'), ('symétrie', 'flippant', 'glib'), ('symétrie', 'to botch', 'to foul up'), ('symétrie', 'gross', 'crass'), ('symétrie', 'gross', 'coarse'), ('symétrie', 'gross', 'crude'), ('symétrie', 'crass', 'coarse'), ('symétrie', 'a guilty person', 'a culprit'), ('symétrie', 'clutter', 'mess'), ('symétrie', 'latent', 'dormant'), ('symétrie', 'naked', 'bare'), ('symétrie', 'archaic', 'obsolete'), ('symétrie', 'antiquated', 'obsolete'), ('symétrie', 'the onus', 'the burden'), ('symétrie', 'outspoken', 'blunt'), ('symétrie', 'a panel', 'a board'), ('symétrie', 'pivotal', 'critical'), ('symétrie', 'quaint', 'old-fashioned'), ('symétrie', 'spiteful', 'malicious'), ('symétrie', 'stingy', 'meagre'), ('symétrie', 'to target', 'to aim at'), ('symétrie', 'distress', 'dismay'), ('symétrie', 'blessed', 'holy'), ('symétrie', 'a trickster', 'a crook'), ('symétrie', 'a contrivance', 'a device'), ('symétrie', 'involved', 'intricate'), ('symétrie', 'a lead', 'a clue'), ('symétrie', 'to underwrite (underwrote, underwritten)', 'to insure (against)'), ('symétrie', 'to underwrite', 'to fund'), ('symétrie', 'whimsical', 'fanciful'),  # cas particuliers gardés à sens unique (suite formes admises, tranche A, 15 novembre 2026)
    ('symétrie', 'apt (at)', 'skilled at'), ('symétrie', 'to beam', 'to broadcast'), ('symétrie', 'cheap', 'tight-fisted'), ('symétrie', 'dire', 'ominous'), ('symétrie', 'erstwhile', 'previous'), ('symétrie', 'harrowing', 'distressing'), ('symétrie', 'junk', 'shoddy'), ('symétrie', 'an adversary', 'an opponent (of)'), ('symétrie', 'outspoken', 'forthright'), ('symétrie', 'to snare', 'to trap'), ('symétrie', 'to ensnare', 'to trap'), ('symétrie', 'a plight', 'a predicament'), ('symétrie', 'penniless', 'poor'), ('symétrie', 'to rate', 'to assess'), ('symétrie', 'raw', 'unprocessed'), ('symétrie', 'stiff', 'steep'), ('symétrie', 'tantalizing', 'alluring'), ('symétrie', 'the tax collector', 'the taxman'), ('symétrie', 'a bargain', 'a deal'), ('symétrie', 'to be bound up in sth', 'to be engrossed in sth'), ('symétrie', 'distressed (by/about/over)', 'pained'), ('symétrie', 'to blow over', 'to subside'), ('symétrie', 'a splint', 'a brace'), ('symétrie', 'to clinch sth', 'to secure sth'), ('symétrie', 'to come to sth', 'to add up to'), ('symétrie', 'to corner sb', 'to trap sb'), ('symétrie', 'crushing', 'overwhelming'), ('symétrie', 'to endorse', 'to approve of'), ('symétrie', 'to flare (up)', 'to break out'), ('symétrie', 'to grant', 'to award'), ('symétrie', 'to mitigate', 'to alleviate'), ('symétrie', 'a pledge', 'a commitment (to)'), ('symétrie', 'to query', 'to challenge'), ('symétrie', 'to trump', 'to beat'), ('symétrie', 'an undertaking', 'a commitment (to)'), ('symétrie', 'to vindicate sb', 'to clear sb (of sth)'), ('symétrie', 'to withhold', 'to conceal'), ('symétrie', 'the upshot (of)', 'an outcome'), ('symétrie', 'a windfall', 'a godsend'),  # cas particuliers gardés à sens unique (suite formes admises, tranche B, 15 novembre 2026)
    ('symétrie', 'a forerunner', 'a harbinger'), ('symétrie', 'an industrialist', 'a manufacturer (of)'), ('symétrie', 'noxious', 'harmful (to)'), ('symétrie', 'to bait sb (with sth)', 'to lure sb'), ('symétrie', 'to belittle', 'to play down'), ('symétrie', 'to blaze', 'to flare (up)'), ('symétrie', 'a breakdown', 'a failure'), ('symétrie', 'to contrive sth', 'to devise sth'), ('symétrie', 'to crave', 'to long for'), ('symétrie', 'a craving (for)', 'a longing for'), ('symétrie', 'to fuse (with)', 'to merge'), ('symétrie', 'to delude sb/oneself', 'to deceive sb'), ('symétrie', 'the departed', 'the deceased'), ('symétrie', 'to evolve', 'to develop'), ('symétrie', 'a sham', 'a fake'), ('symétrie', 'to falsify', 'to disprove'), ('symétrie', 'to garble', 'to distort'), ('symétrie', 'a gourmand', 'a glutton'), ('symétrie', 'to go off', 'to explode'), ('symétrie', 'to go askew', 'to go awry'), ('symétrie', 'to clutch at', 'to cling to'), ('symétrie', 'to fumble sth', 'to bungle sth'), ('symétrie', 'to hold out', 'to last'), ('symétrie', 'lavish', 'plentiful'), ('symétrie', 'to look up', 'to improve'), ('symétrie', 'to make good sth', 'to make up for sth'), ('symétrie', 'to nag', 'to pester'), ('symétrie', 'to point out', 'to note'), ('symétrie', 'to scrap', 'to discard'), ('symétrie', 'to set sth back (set)', 'to delay sth'), ('symétrie', 'to set sth off', 'to offset sth'), ('symétrie', 'to set sth off', 'to enhance sth'), ('symétrie', 'to spring up', 'to emerge (from)'), ('symétrie', 'to stall sth', 'to delay sth'), ('symétrie', 'to stand for', 'to mean'), ('symétrie', 'to supplant', 'to oust'), ('symétrie', 'to trump sth up', 'to fabricate sth'), ('symétrie', 'to undergo (underwent, undergone)', 'to go through'), ('symétrie', 'to undermine', 'to erode'), ('symétrie', 'the underpinning (of)', 'the foundation(s)'), ('symétrie', 'to waive', 'to give up'), ('symétrie', 'to wear off', 'to fade'), ('symétrie', 'to wear sb out', 'to exhaust sb'), ('symétrie', 'to zero in on sth', 'to focus (on)'),  # cas particuliers gardés à sens unique (suite formes admises, tranche C, 15 novembre 2026)
    ('symétrie', 'to override (overrode, overridden)', 'to prevail (over)'), ('symétrie', 'to yield', 'to produce'), ('symétrie', 'to put sth out', 'to produce sth'), ('symétrie', 'to grade sth', 'to rank sth'), ('symétrie', 'a grade', 'a rank'), ('symétrie', 'a chiding', 'a rebuke (to)'), ('symétrie', 'to relegate', 'to demote'), ('symétrie', 'to fall back on sb', 'to rely on sb'), ('symétrie', 'a renegade', 'a defector'), ('symétrie', 'to refill sth', 'to replenish sth'), ('symétrie', 'to hold off (on) (doing sth)', 'to put off (doing sth)'), ('symétrie', 'a payoff', 'a reward'), ('symétrie', 'to fester', 'to rot'), ('symétrie', 'unruly', 'disorderly'), ('symétrie', 'to dash', 'to rush'), ('symétrie', 'to economize (on)', 'to save'), ('symétrie', 'to square', 'to settle'), ('symétrie', 'to jolt', 'to shake'), ('symétrie', 'equities', 'shares'), ('symétrie', 'to flag', 'to slacken'), ('symétrie', 'to flag', 'to weaken'), ('symétrie', 'to clout', 'to smack'), ('symétrie', 'to prompt', 'to spur'), ('symétrie', 'to ratchet sth up', 'to step sth up'), ('symétrie', 'to incite', 'to stir up'), ('symétrie', 'vivid', 'striking'), ('symétrie', 'failing', 'struggling'), ('symétrie', 'fitting', 'suitable'), ('symétrie', 'trust', 'confidence'), ('symétrie', 'to subvert', 'to undermine'), ('symétrie', 'a venture', 'an undertaking'), ('symétrie', 'thorough', 'utter'), ('symétrie', 'a challenger', 'a rival'), ('symétrie', 'to broaden', 'to widen'), ('symétrie', 'an implement', 'a tool'), ('symétrie', 'a contrivance', 'a trick'), ('symétrie', 'underpinning', 'underlying'), ('symétrie', 'intractable', 'unruly'), ('symétrie', 'a fancy', 'a whim'), ('symétrie', 'willpower', 'a will'), ('symétrie', 'a youth', 'a youngster'), ('symétrie', 'to dull', 'to numb'), ('symétrie', 'numb (with)', 'dazed'),  # cas particuliers gardés à sens unique (suite formes admises, tranche D, 15 novembre 2026)
    ('symétrie', 'to account for sth', 'to represent'), ('symétrie', 'acutely', 'keenly'),  # cas particuliers (passe mots confus, lot 1, 21 novembre 2026)
    ('symétrie', 'complimentary', 'free'),  # cas particulier (passe mots confus, lot 5, 21 novembre 2026)
    ('symétrie', 'largely', 'to a large extent'),  # la cible regroupe plusieurs expressions
    ('GB/US', 'zeal', 'fervour'), ('GB/US', 'to leap (leapt/leaped)', 'to spring'),
    ('symétrie', 'a rise', 'a raise (US)'),  # a raise porte a pay rise (GB)  # marque d'orthographe, pas de variété lexicale
}
# Verbes dont la forme irrégulière est archaïque ou rare (forme régulière usuelle) : formes non exigées
IRREG_OK = {'abide', 'stave', 'blend', 'bless', 'heave', 'disprove', 'lean', 'chide'}
BASIC_ZIPF = 4.5      # verbes irréguliers au-delà : jugés basiques, formes non exigées


def _split0(s, sep):
    """Découpe au niveau 0 des parenthèses (comme splitDepth0 de l'appli)."""
    out, depth, cur, i = [], 0, '', 0
    while i < len(s):
        c = s[i]
        depth += (c == '(') - (c == ')')
        if depth == 0 and s.startswith(sep, i):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += c; i += 1
    return [x.strip() for x in out + [cur] if x.strip()]


def _norm(s):
    s = re.sub(r"\b(sb's|sb|sth|oneself|one's)\b", ' ', s.lower()).replace('/', ' ')
    s = re.sub(r'^to\s+', '', ' '.join(s.split()))
    s = re.sub(r'^(a|an|the)\s+', '', s)
    return ' '.join(re.sub(r"[.,!?;:'\"()]", '', s).split())


def _alts(s):
    """Clés de lien d'un Mot ou d'un synonyme (reprend linkKeys de l'appli)."""
    out = set()
    for alt in [y for x in _split0(s or '', ',') for y in _split0(x, ' / ')]:
        bare = alt
        while re.search(r'\([^()]*\)', bare):
            bare = re.sub(r'\([^()]*\)', '', bare)
        for v in (re.sub(r'[()]', '', alt), bare):
            vs = [v]
            for _ in range(6):
                nv = []
                for x in vs:
                    m = re.search(r'[^\s()/]+(?:/[^\s()/]+)+', x)
                    nv += [x[:m.start()] + p + x[m.end():] for p in m.group(0).split('/')] if m else [x]
                vs = nv
            out |= {_norm(x) for x in vs}
    out.discard('')
    return out


def _items(cell):
    return [x for x in _split0(cell or '', ',') if x != '-']


def _marker(r):
    """Marque de variété de la ligne ; aucune pour une ligne à variantes d'orthographe « x (GB) / y (US) »."""
    if '(GB)' in (r[M] or '') and '(US)' in (r[M] or ''):
        return None
    m = re.search(r'\((GB|US)\)', f'{r[M]} {r[T]}')
    return m.group(1) if m else None


def _alts_both(m):
    return '(GB)' in m and '(US)' in m


_DEF = set("the this that these those my your his her its our their no any some every each another whose which what".split())
_STOP = set("of in on at by for from with to into onto over under about between against through during without within after "
            "before as and or but than is are was were be been being has have had".split())


def _confus_ok(mot, x, ex, mat):
    """Nom confus x présentable dans l'exemple ? (même règle que discContext / discFits dans index.html)"""
    def den(m):
        return bool(re.match(r'\(?an?\)?\s', m, re.I))
    avant = re.split(r'[.,;:!?—–()“”"]', ex[:ex.lower().index(mat.lower())])[-1].split()
    det = 'none'
    for k in reversed(avant[-5:]):
        k = k.lower()
        if k in ('a', 'an'):
            det = 'indef'
        elif k in _DEF or re.search(r"[’']s$|s[’']$", k):
            det = 'def'
        elif k not in _STOP:
            continue
        break
    tete = re.sub(r'\([^)]*\)', ' ', re.sub(r'^\((an?)\)', r'\1', mot)).split()
    pluriel = den(mot) and mat.split()[0].endswith('s') and not (tete[1:2] or ['s'])[0].endswith('s')
    if not den(x):
        return det != 'indef' and not pluriel
    return den(mot) or det != 'none'


def lint(B):
    idx = {}
    for r in B.rows:
        for k in _alts(r[M]):
            idx.setdefault(k, []).append(r)
    warn = []
    for r in B.rows:  # comme l'appli : l'intitulé de la fiche sert aussi de clé
        for k in _alts(r[E]):
            if k not in idx:
                idx[k] = [x for x in B.rows if x[E] == r[E]]

    def w(cat, r, cible, msg):
        if (cat, r[M], cible) not in LINT_OK:
            warn.append((cat, f'{r[E]} | {r[M]} → {cible} : {msg}'))

    # Nature : le QCM tire ses distracteurs parmi les lignes de même nature
    NATS = {'verb', 'noun', 'adjective', 'adverb', 'preposition', 'conjunction', 'interjection', 'phrase'}
    for r in B.rows:
        m = str(r[M] or '')
        if r[NAT] not in NATS:
            w('nature', r, r[NAT], 'nature inconnue')
        elif m.startswith('to ') and r[NAT] not in ('verb', 'adverb', 'adjective'):
            w('nature', r, r[NAT], 'Mot en « to … » : nature verb attendue')
        elif r[NAT] == 'verb' and not m.startswith(('to ', "can't ")):
            w('nature', r, r[NAT], 'verbe sans « to »')
        elif r[NAT] == 'phrase' and not (m[:1].isupper() or m.startswith(('it ', 'no '))):
            w('nature', r, r[NAT], 'phrase réservée aux phrases entières : verb, noun, adjective, adverb ou preposition')

    # Traduction qui donne la réponse (20 décembre 2026) : mot du Mot repris dans une glose, ou préposition anglaise du Mot citée
    for r in B.rows:
        m = re.sub(r'\((?:GB|US)\)', ' ', str(r[M] or '').lower())
        mw = set(re.findall(r'[a-z]+', m))
        tr = re.sub(r'\((?:GB|US)\b', '(', r[T] or '').lower()
        glose = set(re.findall(r'[a-zà-ÿ]+', ' '.join(re.findall(r'\([^()]*\)', tr))))
        prep = {'into', 'onto', 'upon', 'from', 'with', 'of', 'off', 'out', 'up', 'for', 'to', 'by', 'at', 'over', 'oneself', 'sb', 'sth'}
        for x in sorted({x for x in mw & glose if len(x) >= 4} | (mw & prep & set(re.findall(r'[a-zà-ÿ]+', tr)))):
            w('réponse', r, x, 'la Traduction cite un mot du Mot : elle donne la réponse dans les exercices')

    # Mots confus : écrits comme un Mot de la base ; pour un nom, article compatible avec la phrase dans au moins un exemple
    mots = {r[M] for r in B.rows}
    for r in B.rows:
        for x in _split0(r[CONF] or '', ','):
            x = x.strip()
            if x and x not in mots:
                w('confus', r, x, 'mot confus qui ne correspond à aucun Mot')
            elif x and r[NAT] == 'noun' and not any(_confus_ok(r[M], x, e[0], e[1]) for e in getex(r)):
                w('confus', r, x, "l'article du mot confus ne convient dans aucun exemple")

    irr = None
    for r in B.rows:
        for col, lab in ((SYN, 'syn'), (ANT, 'ant')):
            for s in _items(r[col]):
                tg = [t for k in _alts(s) for t in idx.get(k, []) if t is not r]
                if not tg:
                    continue
                same = [t for t in tg if t[NAT] == r[NAT] or 'phrase' in (t[NAT], r[NAT]) or t[E] == r[E]]
                # 1. renvoi vers une ligne d'une autre nature (clear adj. → to clear)
                if not same:
                    w('nature', r, s, f'{lab} : aucune ligne cible de nature {r[NAT]}')
                    continue
                # 2. marque GB/US de la cible non recopiée
                mk = {_marker(t) for t in same}
                if len(mk) == 1 and None not in mk and f'({mk.pop()})' not in s and not _marker(r):
                    w('GB/US', r, s, f'{lab} : la cible porte une marque de variété')
                # 3. symétrie des synonymes
                nat = [t for t in same if t[NAT] == r[NAT] or 'phrase' in (t[NAT], r[NAT])]
                if col == SYN and nat and not any(_alts(r[M]) & {k for x in _items(t[SYN]) for k in _alts(x)} for t in nat):
                    w('symétrie', r, s, 'la cible ne renvoie pas')
        # 4 ter. espaces insécables (Traduction et traductions d'exemples)
        for txt in [r[T]] + [x[2] for x in getex(r)]:
            if txt and re.search(r' [:;?!»]|« |«(?=\S)(?!\u00a0)', txt):
                w('typo', r, '', f'espace insécable manquante : {txt[:60]}')
                break
        # 4 quinquies. variantes GB/US lexicales sur une même ligne (seules les variantes d'orthographe y restent)
        vs = [v for v in _split0(r[M] or '', ' / ') if re.search(r'\((GB|US)\)', v)]
        if len({re.search(r'\((GB|US)\)', v).group(1) for v in vs}) > 1:
            import difflib
            a, b = (re.sub(r'\s*\((GB|US)\)', '', v) for v in vs[:2])
            if difflib.SequenceMatcher(None, a, b).ratio() < 0.7:
                w('GB/US', r, '', 'variantes GB et US sur une même ligne : une ligne par variante')
        # 4 sexies. marque lexicale en fin de Traduction (le Mot ne porte que les variantes d'orthographe « x (GB) / y (US) »)
        if re.search(r'\((GB|US)\)$', r[M] or '') and not _alts_both(r[M]):
            w('GB/US', r, '', 'marque de variété dans le Mot : la placer en fin de Traduction')
        # 4 septies. variante d'orthographe entre parenthèses (behavio(u)r) : écrire « x (GB) / y (US) » ou « x/y »
        for col in (M, SYN, ANT):
            if re.search(r'o\(u\)r|[a-z]\(l\)(?:ing|ment|ed)?\b|enrol\(l\)|fulfil\(l\)', r[col] or ''):
                w('GB/US', r, '', f'variante d\'orthographe entre parenthèses : {r[col]}')
        # 4 quater. ligne marquée (GB)/(US) : la marque termine la traduction de chaque exemple
        # (pas une ligne à variantes d'orthographe, ni une forme irrégulière marquée « (got, got/gotten (US)) » : les deux sont justes)
        mot0 = re.sub(r'\([^()]*(?:\([^()]*\)[^()]*)+\)', '', r[M] or '')
        mks = set(re.findall(r'\((GB|US)\)', f'{mot0} {r[T]}'))
        if len(mks) != 1 and not re.search(r'\b(GB|US)\b', r[T] or '') and any(re.search(r'\((GB|US)\)\s*$', fr or '') for _, _, fr in getex(r)):
            w('GB/US', r, '', 'marque de variété dans une traduction d\'exemple : inutile, les deux graphies sont justes')
        if len(mks) == 1:
            mk = mks.pop()
            if any(not (fr or '').rstrip().endswith(f'({mk})') for _, _, fr in getex(r)):
                w('GB/US', r, '', f'traduction d\'exemple sans la marque ({mk}) finale')
        # 4 bis. mot à trouver à la casse exacte de la phrase
        for j, (en, mot, fr) in enumerate(getex(r), 1):
            if mot and en and mot not in en:
                w('casse', r, f'ex {j}', f'mot à trouver « {mot} » absent à la casse exacte')
        # 4. qn/qch dans la Traduction quand le Mot porte sb/sth
        mot, tr = r[M] or '', r[T] or ''
        mot = re.sub(r'\([^()]*\)', '', mot)
        if ' / ' in mot:
            mot = ''
        if re.search(r'\bsb\b', mot) and 'qn' not in tr and '(' not in tr:
            w('qn/qch', r, '', 'Mot en sb, Traduction sans qn ni complément entre parenthèses')
        if re.search(r'\bsth\b', mot) and 'qch' not in tr and '(' not in tr:
            w('qn/qch', r, '', 'Mot en sth, Traduction sans qch ni complément entre parenthèses')
        # 4 duodecies (10 décembre 2026). deux expressions verbales distinctes sur une ligne (bid sb goodbye / bid farewell)
        if r[NAT] == 'verb' and '(GB)' not in (r[M] or ''):
            vide = set("to a an the sb sth sb/sth do doing that of for with in on at about over from into against as by "
                       "be and oneself one's sb's".split())
            lex = [set(v.split()) - vide for v in re.sub(r'\([^()]*\)', '', r[M] or '').split(' / ')]
            if any(x - y and y - x for x in lex for y in lex):
                w('expressions', r, '', 'expressions distinctes sur une même ligne : une ligne chacune, reliées en synonymes')
        # 4 octies (5 décembre 2026). qn/qch hors parenthèses dans la Traduction, Mot sans complément
        OBJ = r"\b(sb|sth|oneself|one's|doing|to do)\b"
        if re.search(r'\b(qn|qch)\b', re.sub(r'\([^()]*\)', '', r[T] or '')) and not re.search(OBJ, r[M] or ''):
            w('qn/qch', r, '', 'Traduction en qn/qch, Mot sans sb/sth')
        # 4 nonies. « (se) », « (s') » interdits dans une Traduction : scinder intransitif / transitif
        if re.search(r"\((se|s')\)", r[T] or ''):
            w('qn/qch', r, '', 'Traduction en (se) / (s\') : une ligne intransitive, une ligne transitive')
        # 4 decies. préposition facultative du Mot absente de tous les exemples (to come across (as) « passer »)
        for grp in re.findall(r'(?<![a-z])\(((?:as|at|to|for|of|on|in|into|with|from|about|over|against|by|upon|onto)(?:/[a-z]+)*)\)', r[M] or ''):
            if getex(r) and not any(re.search(r'\b(' + grp.replace('/', '|') + r')\b', a[a.lower().find((m or '').lower()):], re.I)
                                    for a, m, _ in getex(r) if m):
                w('construction', r, grp, 'préposition facultative jamais employée dans les exemples')
        # 4 duodecies. tournure identique à la phrase, au mot à trouver près : la construction ne change pas, donc forme admise
        for k, (x, m, _) in enumerate(getex(r)):
            for v in (r[TOUR + k] or '').split('/'):
                st = re.findall(r'\*([^*]+)\*', v)
                i = x.lower().find((m or '').lower())
                plat = lambda s: ' '.join(re.findall(r"[\w'-]+", s.replace('’', "'").lower()))
                if st and m and i >= 0 and plat(v.replace('*', '')) == plat(x[:i] + st[0] + x[i + len(m):]):
                    w('tournure', r, st[0], 'remplace le mot à trouver sans rien changer : à mettre dans Admis')
        # 4 undecies. verbe à particule sans sb/sth alors qu'un exemple intercale le complément (called the strike off)
        pm = re.match(r'to (\w+) (?:\([^)]*\) )?(up|out|off|down|over|back|away|round|around|through|aside|apart)\b', r[M] or '')
        if r[NAT] == 'verb' and pm and not re.search(OBJ + r'|\bsomeone\b|\bsomething\b', r[M]):
            for a, m, _ in getex(r):
                i = a.lower().find((m or '').lower())
                if m and i >= 0 and not re.search(r'\b' + pm.group(2) + r'\b', m, re.I) \
                        and re.search(r'\b' + pm.group(2) + r'\b', a[i + len(m):], re.I):
                    w('qn/qch', r, '', f'complément intercalé (« {a[:50]} ») : noter sb/sth dans le Mot')
                    break
    # 5. formes irrégulières manquantes (verbes non basiques, première ligne du verbe dans la fiche)
    try:
        from lemminflect import getAllInflections
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'lemminflect', '--break-system-packages'])
        from lemminflect import getAllInflections
    seen = set()
    for r in B.rows:
        m = re.match(r'to (\w+)', r[M] or '')
        if r[NAT] != 'verb' or not m or m.group(1) == 'be':
            continue
        v = m.group(1)
        if (r[E], v) in seen:
            continue
        seen.add((r[E], v))
        if v in IRREG_OK or re.search(r'\((?!sth|sb|on\b|up\b|out\b|for\b|with\b|to\b|doing|at\b|against|from|in\b|into|of\b|over\b|about\b)[a-z-]+[/, )]', r[M]):
            continue
        inf = getAllInflections(v, upos='VERB')
        forms = set(inf.get('VBD', ())) | set(inf.get('VBN', ()))
        regular = {v + 'ed', v + 'd', v[:-1] + 'ied', v + v[-1] + 'ed', v + 'ked'}
        if forms - regular and zipf(v) < BASIC_ZIPF:
            w('formes', r, '', f"verbe irrégulier sans formes ({', '.join(sorted(forms - regular))})")
    # graphies GB/US : liste de l'appli à jour (les deux graphies d'un mot à trouver sont comptées justes)
    html = Path(__file__).resolve().parent.parent / 'index.html'
    if html.exists():
        import passe_graphies
        if passe_graphies.current(html.read_text(encoding='utf-8')) != passe_graphies.pairs(B):
            warn.append(('graphies', 'paires GB/US de index.html à mettre à jour : python3 tools/passe_graphies.py --apply'))
    return warn


def show(rows):
    for r in rows:
        flags = ' [See also]' if r[TYPE] else ''
        print(f'{r[E]} | {r[M]} ({r[NAT]}) = {r[T]} | syn: {r[SYN] or "-"} | ant: {r[ANT] or "-"}'
              f' | FA: {r[FA] or "-"} | F{r[FREQ]} Z{r[ZIPF]}{flags}')
        n = ness(r) if r[ESS] else None
        for k, ((a, m, t), adm, tour) in enumerate(zip(getex(r), getadm(r), gettour(r))):
            mark = '' if n is None else ('* ' if k < n else '+ ')
            print(f'    {mark}{a} [{m}{" | admis : " + adm if adm else ""}{" | tournure : " + tour if tour else ""}] → {t}')


if __name__ == '__main__':
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ('', [])
    B = Base()
    if cmd == 'show':
        for e in args:
            show(B.fiche(e))
    elif cmd == 'grep':
        rx = re.compile(args[0], re.I)
        show([r for r in B.rows if any(rx.search(str(r[c] or '')) for c in (M, T, SYN))])
    elif cmd == 'check':
        iss = B.check()
        print('\n'.join(iss) if iss else f'{len(B.rows)} lignes, contrôle OK')
    elif cmd == 'lint':
        ws = lint(B)
        cats = {}
        for c, msg in ws:
            cats.setdefault(c, []).append(msg)
        for c, l in cats.items():
            print(f'## {c} ({len(l)})')
            print('\n'.join('  ' + x for x in l))
        print(f'{len(ws)} avertissement(s)')
    else:
        print(__doc__)
