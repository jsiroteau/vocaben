# Passe exemples essentiels, lot 49 (30 novembre 2026)
import json as _json
N = ' '
_K = _json.load(open('passes/exemples_ess/lots.json'))[48]
_S = [
    ([1, 2, 3], 2),                     # 1 to state (ex 2 retraduit : affirmer)
    # 2 a statement (ex 1 ≈ ex 3 : déclaration publiée lundi)
    ([2, 3, ("The minister's statement contradicted what her spokesman had said earlier.", "statement", "La déclaration de la ministre contredisait ce que son porte-parole avait dit plus tôt.", [])], 1),
    ([1, 3, 2], 1),                     # 3 an understatement
    ([1, 2], 1),                        # 4 a stem
    ([1, 2], 1),                        # 5 a stem cell
    ([2, 1, 3], 1),                     # 6 to stem from (ex 3 retraduit : provenir de)
    ([1, 2, 3, 4], 2),                  # 7 to stem sth
    ([1, 3, 2], 2),                     # 8 to stem the bleeding (ex 3 retraduit : juguler)
    ([3, 1, 2], 2),                     # 9 to step up intensifier
    ([2, 3, 1], 2),                     # 10 a step up
    ([3, 1, 2], 2),                     # 11 to step up se proposer
    ([2, 3, 1], 1),                     # 12 steps
    ([2, 1], 1),                        # 13 to stifle sb
    # 14 to stifle sth (ex 2 ≈ ex 1 : « … regulation can stifle … »)
    ([1, ("A rigid curriculum stifles pupils' curiosity.", "stifles", "Un programme rigide bride la curiosité des élèves.", ["smothers"]), 3], 1),
    ([2, 1], 1),                        # 15 to stifle sth réprimer
    ([2, 1], 1),                        # 16 to suffocate
    ([1, 2], 1),                        # 17 to suffocate sb
    ([1, 2, 3], 2),                     # 18 to stir (sth)
    ([2, 3, 1], 2),                     # 19 to stir sth
    ([2, 1, 3], 2),                     # 20 to stir up
    ([1, 3, 2], 1),                     # 21 a stir (ex 2 retraduit : effervescence)
    ([1, 2], 1),                        # 22 stirring
    ([1, 3, 2], 1),                     # 23 a commotion
    # 24 to stoke (ex 2 ≈ ex 1 : « The remarks/report stoked fears/anger »)
    ([1, 3, 4, ("Rising food prices stoked unrest across the region.", "stoked", "La hausse des prix alimentaires a attisé les troubles dans toute la région.", ["fuelled / fueled"])], 2),
    ([2, 1, 3, 4], 2),                  # 25 to store
    ([3, 2, 1], 2),                     # 26 storage
    ([1, 3, 2], 2),                     # 27 a store réserve
    ([2, 1, 3], 2),                     # 28 to be in store
    ([1, 2], 1),                        # 29 to set (great) store by
    ([2, 3, 1], 1),                     # 30 a store magasin
    ([1, 2, 4, 3], 1),                  # 31 a warehouse
    ([1, 2], 1),                        # 32 to streamline profiler
    ([2, 1, 3], 2),                     # 33 to streamline rationaliser
    ([2, 3, 1], 2),                     # 34 to stress
    ([1, 2, 3], 2),                     # 35 to be under stress
    ([1, 2, 3], 1),                     # 36 stressful
    ([2, 1], 1),                        # 37 to stretch
    ([1, 2], 1),                        # 38 to stretch sth
    ([2, 1, 3], 2),                     # 39 to stretch mettre à rude épreuve
    ([1, 2, 3], 2),                     # 40 a stretch (of sth)
    ([1, 2, 3], 2),                     # 41 to strike frapper
    ([1, 2, 3], 1),                     # 42 a strike frappe
    ([3, 1, 2], 2),                     # 43 stricken (by)
    ([1, 2], 1),                        # 44 striking
    ([1, 2, ("Negotiators struck a deal in the early hours of the morning.", "struck a deal", "Les négociateurs ont conclu un accord aux petites heures du matin.", ["struck a bargain"])], 2),  # 45 to strike a deal (with)
    ([2, 3, 1], 1),                     # 46 to strike faire grève
    ([2, 4, 1, 3], 1),                  # 47 a strike grève
    ([3, 1, 2], 1),                     # 48 to strive to do sth
    ([1, 2], 1),                        # 49 to strive for sth
    ([1, 2, 3], 2),                     # 50 to struggle (against/for)
    ([2, 5, 1, 3, 4], 3),               # 51 a struggle
    ([3, 1, 2], 2),                     # 52 to struggle (to do sth)
    ([1, 2, 3], 1),                     # 53 struggling
    # 54 stuff « choses » (ex 3 ≈ ex 1 : substance sur une surface ; « choses » non illustré)
    ([("I've got loads of stuff to do this weekend.", "stuff", "J'ai plein de choses à faire ce week-end.", ["things"]), 2, 1], 2),
    ([2, 1, 3], 1),                     # 55 stuff affaires
    ([2, 3, 1], 2),                     # 56 to stuff (into)
    ([1, 3, 2], 2),                     # 57 stuffed with
    ([2, 1, 3], 1),                     # 58 to stuff oneself (with)
    ([2, 1, 3], 2),                     # 59 belongings
    # 60 to stumble (ex 3 ≈ ex 1 : « Walking/Running …, stumbled and (almost) fell »)
    ([1, 2, ("Tired after the long climb, the old mule stumbled several times.", "stumbled", "Fatiguée par la longue montée, la vieille mule a fait plusieurs faux pas.", ["tripped"])], 1),
    ([1, 2, 3], 2),                     # 61 to stumble fléchir
    ([3, 2, 4, 1], 3),                  # 62 to stumble across/on/upon
    ([1, 2, 3], 2),                     # 63 to stumble over
    ([1, 2], 1),                        # 64 a stumbling block
    ([1, 2, 3], 2),                     # 65 to trip (over)
    ([2, 1, 3], 1),                     # 66 to stymie
    ([2, 3, 1], 1),                     # 67 to subscribe to
    ([2, 3, 1], 1),                     # 68 to subsidize
    ([1, 2, 3], 2),                     # 69 a subsidy
    ([1, 3, 2], 2),                     # 70 to subvert
    ([2, ("The garrison finally succumbed after a three-month siege.", "succumbed", "La garnison a fini par succomber après un siège de trois mois.", ["gave in"]), 3, 1], 2),  # 71 to succumb (to)
    ([2, 3, 4, 1], 2),                  # 72 to suit (ex 2 retraduit : arranger)
    ([1, 3, 2], 2),                     # 73 suitable
    ([2, 1, 3], 2),                     # 74 a suit
    # 75 to bring suit against (ex 2 ≈ a suit ex 2 : actionnaires contre le conseil)
    ([1, 3, ("Environmental groups brought suit against the federal government over the pipeline.", "brought suit against", "Des associations écologistes ont intenté un procès contre le gouvernement fédéral au sujet de l'oléoduc.", ["filed suit against", "sued"])], 1),
    ([2, 3, 1], 1),                     # 76 to follow suit
    ([1, 3, 2], 2),                     # 77 a sequel (to)
    ([3, 1, 2], 2),                     # 78 to summon
    ([1, 2], 1),                        # 79 a summons
    ([2, 1, 3], 2),                     # 80 to summon (up)
    ([2, 4, 3, 1], 2),                  # 81 to supersede
    ([1, 3, 2], 2),                     # 82 to supplant
    ([2, 4, 3, 1], 2),                  # 83 to supply
    ([1, 2, 3], 2),                     # 84 supplies
    ([3, 1, 2], 2),                     # 85 a supply (of sth)
    ([1, 2, 3], 1),                     # 86 supply and demand
    ([3, 2, 1], 1),                     # 87 a supplier
    ([1, 2, 3], 1),                     # 88 to support sth
    ([2, 4, 3, 1], 2),                  # 89 to support sb/sth
    # 90 to support sb (trois « support (a/his/her) family »)
    ([1, 2, ("Money sent home by emigrants supports millions of people in rural Mexico.", "supports", "L'argent envoyé par les émigrés fait vivre des millions de personnes dans le Mexique rural.", [])], 1),
    ([2, 3, 1], 2),                     # 91 a supporter (of)
    ([1, 2], 1),                        # 92 a supporter (équipe)
    ([3, 1, 2], 2),                     # 93 supportive (of)
    # 94 a backer (ex 2 ≈ a supporter (of) ex 2 : « Supporters/backers … say it will … »)
    ([1, 3, ("The project collapsed when its Chinese backers pulled out.", "backers", "Le projet s'est effondré lorsque ses bailleurs de fonds chinois se sont retirés.", [])], 2),
    ([3, 1, 2], 1),                     # 95 to surmise
    ([1, 3, 2], 2),                     # 96 to surpass
    ([2, 1, 3], 2),                     # 97 to surrender (to)
    ([2, 1, 3], 2),                     # 98 surrender
    ([1, 3, 2, 4], 2),                  # 99 to surrender sth
    ([2, 1, 3], 2),                     # 100 to sway
    ([4, 3, 1, 5, 2], 2),               # 101 to sway sb/sth
]
assert len(_S) == len(_K)
SPEC = dict(zip(_K, _S))
