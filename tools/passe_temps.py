"""Temps interchangeables dans le texte à trous (29 décembre 2026, à la demande de Jennifer).

Répondre au présent quand l'exemple est au prétérit (ou l'inverse) est compté juste si rien dans la phrase
n'impose le temps. Pour chaque exemple dont le mot à trouver est un verbe conjugué, l'outil calcule la forme à
l'autre temps, accordée avec le sujet, et l'écrit dans la colonne Temps k, sauf si la phrase contient un indice :
date ou adverbe de temps, autre verbe conjugué à un temps incompatible.
Analyse : spaCy (en_core_web_sm) et lemminflect.

Usage : python3 tools/passe_temps.py [--apply]     toute la base ; sans --apply, bilan seulement
(à relancer après un ajout ou un remplacement d'exemples : tout est recalculé ; corrections à la main dans FIXE)
"""
import re
import sys

sys.path.insert(0, 'tools')
from vocab import *  # noqa

# (exemple, forme) imposés à la main ; forme vide = temps imposé par la phrase
FIXE = {
    'Profits leapt by 40% last year.': '',
    'Rumours spread that the king had designs on his brother\'s widow.': '',
    'All that glitters is not gold.': '',
    'The minister blundered by announcing the decision before consulting her colleagues.': 'blunders',
    'The convoy halted at the border for inspection.': 'halts',
    'The firm pivoted from selling hardware to offering cloud services.': 'pivots',
    'The dog barked at the postman.': 'barks at',
    'The film blends documentary footage with fiction.': 'blended',
    'The new ambassador called on the foreign minister on his first day.': 'calls on',
    'The photos leaked online within hours of the shoot.': 'leak',
    'The fox made for the woods.': 'makes for',
    'The plant manufactures car parts.': 'manufactured',
    'Trucks haul merchandise all over the world.': 'hauled',
    'Gangs peddle heroin on the street corners of the estate.': 'peddled',
    'The minister refrained from commenting on the case.': 'refrains from',
    'The buyer reneged on the deal at the last minute.': 'reneges on',
    'The firm rewards staff for meeting their sales targets.': 'rewarded',
    'Booking online saves having to queue at the station.': 'saved having to',
    'Persistent inflation undermines confidence in the central bank.': 'undermined',
    'Billy upset his glass of milk.': 'upsets',
    'Tax inspectors randomly select returns for audit.': '',
    'The jacket fitted him perfectly.': 'fits',
    'We snuck in through the back door.': 'sneak',
    'The crowd jeered when he told a joke in poor taste.': '',
}
PASSE = re.compile(
    r"\b(yesterday|ago|last (?:night|week|month|year|summer|winter|spring|autumn|fall|time|minute|century|decade|season|"
    r"quarter|election|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:1[0-9]|20)\d\ds?|previous(?:ly)?|"
    r"at the time|in those days|back then|formerly|once|originally|until then|that (?:day|night|year|evening|morning|summer|winter)|"
    r"the (?:day|night|week|month|year) before|(?:nineteenth|eighteenth|seventeenth|twentieth|19th|18th|17th|20th)[ -]century|"
    r"the next (?:day|morning)|(?:on|late|early) (?:mon|tues|wednes|thurs|fri|satur|sun)day|ancient|before the vaccine|"
    r"the following (?:day|morning|year)|as a (?:child|boy|girl|young man|young woman|teenager|student)|"
    r"in (?:his|her|my) (?:youth|childhood)|used to|overnight|earlier this|this morning|(?:first|second) world war|middle ages)\b", re.I)
PRESENT = re.compile(r"\b(now|nowadays|today|currently|these days|at the moment|at present|tomorrow|tonight|presently|so far|"
                     r"right now|next (?:week|month|year|monday|spring|summer|autumn|winter)|this (?:week|month|year)|20[2-9]\d)\b", re.I)
COLLECTIF = set('police government team staff family committee crowd public army board council company bank couple group '
                'jury crew party press majority minority number navy opposition cabinet union audience band'.split())


FAUX = {'payed', 'hanged', 'costed', 'jeereded', 'binded', 'casted', 'layed', 'shined', 'stringed', 'occured', 'kidnaped', 'blent', 'forewent', 'focussed', 'sprung', 'dwelled'}
IRREG = set('bear beat bend bind bite blow break breed bring build buy cast catch choose cling come cost cut deal dig do draw drive '
            'eat fall feed feel fight find flee fling fly forgo freeze get give go grind grow hang have hear hide hold keep know lay lead leave '
            'lend lie lose make mean meet pay put read ride ring rise run say see seek sell send set shake shoot shrink sink '
            'sit sling speak spend spin spread stand steal stick strike sweep swing take teach tear tell think throw tread '
            'wear win wind withdraw withhold write overcome override overtake undergo undertake uphold withstand'.split())
AUX = set("be is are was were been being am have has had having get got to will would can could may might must should did does do "
          "let shall cannot not 's 've 'd 'll 're 'm n't".split())
# Vrais participes ou infinitifs que la relecture prend pour des verbes conjugués
PAS_CONJUGUE = {
    'Prisoners of war are tortured and harassed into denouncing their comrades.',
    'Get your hair trimmed before the interview.',
    'The plan, trumpeted as a game-changer, has achieved little.',
    "If the war unleashed by America is to count as even a narrow success, it must set back Iran's nuclear ambitions for ever.",
    'Download the updated version of the software.',
}


def relit(nlp, r, a, i, toks, doc):
    """(phrase relue, lemme, texte du verbe) si le premier mot du mot à trouver est le verbe du Mot, conjugué."""
    from lemminflect import getInflection
    m = re.match(r'to ([a-z-]+)', r[M] or '')
    if not m or not toks or toks[0].idx != i or toks[0].i == 0 or a in PAS_CONJUGUE:
        return None
    lemma, txt = m.group(1), re.match(r"[A-Za-z-]+", a[i:]).group(0)
    if lemma == 'be':
        return None
    pasts = set(getInflection(lemma, 'VBD'))
    low = txt.lower()
    if low == lemma:
        sub = 'take'
        if lemma in pasts: return None
    elif low in getInflection(lemma, 'VBZ'):
        sub = 'takes'
    elif low in pasts:
        sub = 'took'
    else:
        return None
    d = nlp(a[:i] + sub + a[i + len(txt):])
    v = next((t for t in d if t.idx == i), None)
    if v is None or v.tag_ != {'take': 'VBP', 'takes': 'VBZ', 'took': 'VBD'}[sub]:
        return None
    if any(t.dep_ in ('aux', 'auxpass') for t in v.children) or v.nbor(-1).text.lower() in AUX:
        return None
    if not any(t.dep_ in ('nsubj', 'nsubjpass', 'expl', 'csubj') for t in v.children) and v.dep_ != 'conj':
        return None
    RELUS.append((a, txt))
    return d, lemma, txt


RELUS = []


def analyse(nlp, r, a, mat, doc):
    """Renvoie (formes à l'autre temps, motif)."""
    from lemminflect import getInflection
    i = a.lower().find(mat.lower())
    toks = [t for t in doc if t.idx >= i and t.idx < i + len(mat)]
    fin = [t for t in toks if t.tag_ in ('VBD', 'VBP', 'VBZ')]
    vrai = None
    if len(fin) != 1 or not any(t.dep_ in ('nsubj', 'nsubjpass', 'expl', 'csubj') for t in fin[0].children) and fin[0].dep_ == 'ROOT':
        # étiquetage fautif fréquent (« The snow melted », « Oil floats ») : on relit la phrase avec un verbe sans ambiguïté
        vrai = relit(nlp, r, a, i, toks, doc)
        if not vrai:
            return None, 'non conjugué' if len(fin) != 1 else 'sans sujet'
        doc, vrai_lemme, texte = vrai
        toks = [t for t in doc if t.idx == i]
        fin = toks
    v = fin[0]
    if v.text.startswith("'") or "n't" in mat:
        return None, 'contraction'
    # « had / was / have » auxiliaire hors du mot à trouver : participe mal étiqueté
    left = [t for t in doc if t.i < v.i and t.i >= v.i - 4 and t.dep_ in ('aux', 'auxpass') and t.head == v]
    if left:
        return None, 'auxiliaire'
    past = v.tag_ == 'VBD'
    vtxt = texte if vrai else v.text
    lemma = vrai_lemme if vrai else v.lemma_.lower()
    low = vtxt.lower()
    if not vrai and lemma != 'be':
        # le lemme vient des verbes du Mot, plus sûrs que l'analyse (bent, froze, bade)
        for x in re.findall(r"[a-z-]+", (r[M] or '').lower()):
            fv = set(getInflection(x, 'VBD')) | ({'doxxed'} if x == 'dox' else set())
            if low in fv or low == x or low in getInflection(x, 'VBZ'):
                lemma, past = x, low in fv
                break
        else:
            return None, 'verbe hors du Mot'
    # sujet
    head = v
    subj = [t for t in v.children if t.dep_ in ('nsubj', 'nsubjpass', 'expl', 'csubj')]
    while not subj and head.dep_ in ('conj', 'relcl', 'aux', 'auxpass', 'ccomp', 'xcomp') and head.head != head:
        head = head.head
        if head.dep_ == 'relcl':
            break
        subj = [t for t in head.children if t.dep_ in ('nsubj', 'nsubjpass', 'expl', 'csubj')]
    if not subj:
        return None, 'sans sujet'
    s = subj[-1] if subj[-1].dep_ != 'expl' else subj[-1]
    if s.dep_ == 'expl' and s.text.lower() == 'there':
        s = next((t for t in v.children if t.dep_ in ('attr', 'nsubj') and t.i > v.i), s)
    st = s.text.lower()
    if st in ('who', 'which', 'that') and head.dep_ == 'relcl':
        s = head.head
        st = s.text.lower()
    conj = any(t.dep_ == 'conj' for t in s.children) and any(t.dep_ == 'cc' and t.text.lower() == 'and' for t in s.children)
    of = next((g for t in s.children if t.dep_ == 'prep' and t.text == 'of' for g in t.children if g.tag_ in ('NNS', 'NNPS')), None)
    if s.dep_ == 'csubj' or st == 'i':
        num = 'S'
    elif conj or st in ('you', 'we', 'they', 'these', 'those', 'many', 'few', 'several', 'both', 'people', 'all', 'some', 'most') \
            or s.tag_ in ('NNS', 'NNPS') or (s.pos_ == 'NUM' and st != 'one') or 'Plur' in s.morph.get('Number'):
        num = 'P'
    else:
        num = 'S'
    both = num == 'S' and (st in COLLECTIF or (of is not None and st in ('number', 'majority', 'handful', 'group', 'series', 'couple', 'lot', 'range', 'wave', 'half', 'third', 'quarter', 'none')))
    if st == 'police':
        num, both = 'P', False
    # nouvelle forme
    if past:
        if lemma == 'be':
            f = ['am'] if st == 'i' else ['are'] if num == 'P' else ['is']
            if both: f.append('are')
        else:
            z = getInflection(lemma, 'VBZ')
            z = z[0] if z else lemma + 's'
            z = {'dos': 'does', 'gos': 'goes'}.get(z, z)
            f = [lemma] if num == 'P' or st == 'i' else [z]
            if both: f.append(lemma)
    else:
        if lemma == 'be':
            f = ['were'] if num == 'P' or st == 'you' else ['was']
        else:
            f = ['jeered'] if lemma == 'jeer' else ['mimicked'] if lemma == 'mimic' else ['thrived'] if lemma == 'thrive' else [x for x in getInflection(lemma, 'VBD') if x not in FAUX and not (lemma in IRREG and re.fullmatch(re.escape(lemma) + r'e?d|' + re.escape(lemma) + r'\w?ed', x))]
            if not f: return None, 'inconnu'
    f = [x for x in dict.fromkeys(f) if x.lower() != low]
    if not f:
        return None, 'forme identique'
    # indices de temps, hors du mot à trouver
    rest = a[:i] + ' ___ ' + a[i + len(mat):]
    if past and PASSE.search(rest):
        return None, 'indice passé'
    if not past and PRESENT.search(rest):
        return None, 'indice présent'
    for t in doc:
        if t.idx >= i and t.idx < i + (len(texte) if vrai else len(mat)): continue
        if past and (t.tag_ == 'VBD' or t.text.lower() in ('would', 'could', 'might')):
            return None, 'autre verbe au passé'
        if not past and (t.tag_ in ('VBP', 'VBZ') or t.text.lower() in ('will', 'can', 'may', 'shall', "'ll", 'must')):
            return None, 'autre verbe au présent'
    if not past and any(t.text.lower() in ('if', 'since') for t in doc):
        return None, 'subordonnée'
    if past and any(t.text.lower() == 'since' for t in doc):
        return None, 'subordonnée'
    out = []
    for x in f:
        off = v.idx - i
        y = mat[:off] + (x.capitalize() if vtxt[0].isupper() else x) + mat[off + len(vtxt):]
        out.append(y)
    return out, 'ok'


def main():
    import collections
    import spacy
    nlp = spacy.load('en_core_web_sm', disable=['ner'])
    B = Base()
    todo = [(r, k, a, m) for r in B.rows for k, (a, m, _) in enumerate(getex(r))]
    n = collections.Counter()
    log = []
    for (r, k, a, m), doc in zip(todo, nlp.pipe((x[2] for x in todo), batch_size=256)):
        if 'verb' not in r[NAT]:
            f, why = None, 'pas un verbe'
        else:
            f, why = analyse(nlp, r, a, m, doc)
        if a in FIXE:
            f, why = ([FIXE[a]] if FIXE[a] else None), 'fixé'
        n[why] += 1
        r[TPS + k] = ' / '.join(f) if f else None
        log.append((why, r[M], a, m, r[TPS + k]))
    print(dict(n))
    if '--apply' in sys.argv:
        B.save()
    return log


if __name__ == '__main__':
    main()
