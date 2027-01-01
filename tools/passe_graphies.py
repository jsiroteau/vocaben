"""Graphies britannique et américaine d'un même mot (1er janvier 2027, à la demande de Jennifer).

Dans les textes à trous et la dictée, les deux graphies d'un mot sont justes ; l'appli rappelle la paire à la
correction et l'affiche dans « Also works » : monopolised (GB) / monopolized (US). Cet outil relève les mots à trouver,
formes admises et temps qui ont deux graphies, et écrit la liste des paires « gb us » dans index.html (const SPELL).
« gb>us » : la forme américaine existe aussi, dans un autre sens, en anglais britannique (draft, practice) ; elle
n'est rattachée à la forme britannique que si le Mot de la ligne porte celle-ci.

Usage : python3 tools/passe_graphies.py [--apply]   à relancer quand le lint le signale (catégorie « graphies »)
"""
import re
import sys

sys.path.insert(0, 'tools')

# radicaux « gb us » : le reste du mot est commun aux deux graphies
STEMS = [x.split() for x in '''labour labor|favour favor|honour honor|rumour rumor|harbour harbor|clamour clamor|rigour rigor|vigour vigor
humour humor|colour color|flavour flavor|savour savor|endeavour endeavor|parlour parlor|armour armor|odour odor|tumour tumor|valour valor
behaviour behavior|candour candor|demeanour demeanor|misdemeanour misdemeanor|rancour rancor|splendour splendor|succour succor|ardour ardor
fervour fervor|neighbour neighbor|disfavour disfavor|dishonour dishonor|centre center|theatre theater|fibre fiber|calibre caliber|sombre somber
meagre meager|lustre luster|lacklustre lackluster|spectre specter|litre liter|metre meter|manoeuvre maneuver|manoeuvring maneuvering|defence defense|offence offense
pretence pretense|mould mold|smoulder smolder|moult molt|plough plow|sceptic skeptic|grey gray|cosy cozy|phoney phony|artefact artifact
skilful skillful|wilful willful|instalment installment|enrolment enrollment|fulfilment fulfillment|catalogue catalog|ageing aging|pyjama pajama
paediatric pediatric|foetus fetus|encyclopaedia encyclopedia|haemorrhage hemorrhage|tyre tire|kerb curb|cheque check|mollusc mollusk|sulphur sulfur
analyse analyze|analysed analyzed|analysing analyzing|paralys paralyz|catalys catalyz|gruelling grueling|dishevelled disheveled|marvellous marvelous
jewellery jewelry|woollen woolen|counsellor counselor|storey story|programme program|practise practice|practising practicing|licence license
draught draft'''.replace('\n', '|').split('|')]
ONEWAY = {'practise', 'practises', 'licence', 'licences', 'draught', 'draughts', 'storey', 'storeys', 'programme', 'programmes', 'tyre', 'tyres',
          'kerb', 'kerbs', 'cheque', 'cheques'}
LL = ('travel cancel label signal model fuel channel level quarrel rival tunnel marvel counsel dial equal funnel grovel jewel libel pedal spiral '
      'shovel shrivel swivel total unravel bedevil revel panel duel carol chisel imperil unrival initial trial').split()
SINGLE = ['enrol', 'fulfil', 'instil', 'distil']
EXC = re.compile(r'^(?:\w*(?:prais|rais|vis|cis|pris|wis|mis|guis|quis|crois|nois|pois)|ris|aris|advertis|franchis|expertis|merchandis|chastis|despis|demis|premis|'
                 r'promis|pris|bruis|cruis|paradis|treatis|prec?is|surmis|upris|sunris|capsiz|siz|seiz|priz|mais|malais|dis|lous|downsiz|resiz|outsiz|assiz|'
                 r'moonris|improvis|apprais|pleas|franchis|debris|tortois|porpois|turquois|bais|appet|hor|ba)(?:iz)?(?:e|es|ed|er|ers|ing|ings|ation|ations|able)$', re.I)
# familles dont la graphie américaine est aussi un autre mot : jamais ramenées à la britannique d'elles-mêmes
FAUX = {'check', 'curb', 'story', 'program', 'tire', 'license', 'draft'}
SAME = {'literate', 'literacy', 'literary', 'literature', 'molten', 'laboratory', 'laborious', 'laboriously', 'honorary', 'humorous', 'vigorous', 'vigorously', 'rigorous', 'rigorously', 'colorado', 'check'}


def pair(w):
    """(gb, us) du mot en minuscules, ou None s'il n'a qu'une graphie."""
    if w in SAME:
        return None
    for v in LL:
        m = re.fullmatch(v + r'(l?)(ed|ing|er|ers)', w)
        if m:
            return v + 'l' + m.group(2), v + m.group(2)
    for v in SINGLE:
        m = re.fullmatch(v + r'l?(s?)', w)
        if m:
            return v + m.group(1), v + 'l' + m.group(1)
    for gb, us in STEMS:
        if w.startswith(gb):
            return w, us + w[len(gb):]
        if w.startswith(us) and us not in FAUX:
            g = gb + w[len(us):]
            return None if g in ONEWAY else (g, w)
    m = re.fullmatch(r'(\w{2,})i([sz])(e|es|ed|er|ers|ing|ation|ations|able)', w)
    if m and not EXC.match(w):
        return f'{m[1]}is{m[3]}', f'{m[1]}iz{m[3]}'
    return None


def pairs(B):
    from vocab import MAXEX, TPS, M, getadm, getex
    out = {}
    for r in B.rows:
        texts = [m or '' for _, m, _ in getex(r)] + getadm(r) + [r[TPS + k] or '' for k in range(MAXEX)]
        for w in re.findall(r'[a-z]+', ' '.join(texts).lower()):
            p = pair(w)
            if p:
                out[p[0]] = p
        for w in re.findall(r'[a-z]+', str(r[M] or '').lower()):   # « draught » : la paire vient du Mot
            p = pair(w)
            if p and p[0] in ONEWAY:
                out[p[0]] = p
    return ' '.join(g + ('>' if g in ONEWAY else '=') + u for g, u in sorted(out.values()))


def current(html):
    m = re.search(r"const SPELL_PAIRS='([^']*)'", html)
    return m.group(1) if m else None


if __name__ == '__main__':
    from vocab import Base
    s = pairs(Base())
    html = open('index.html', encoding='utf-8').read()
    print(len(s.split()), 'paires ;', 'à jour' if current(html) == s else 'liste de index.html à mettre à jour')
    if '--apply' in sys.argv:
        new = re.sub(r"const SPELL_PAIRS='[^']*'", lambda _: f"const SPELL_PAIRS='{s}'", html)
        assert current(new) == s
        open('index.html', 'w', encoding='utf-8').write(new)
    elif '--list' in sys.argv:
        print(s)
