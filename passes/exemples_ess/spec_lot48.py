# Passe exemples essentiels, lot 48 (30 novembre 2026)
import json as _json
N = ' '
_K = _json.load(open('passes/exemples_ess/lots.json'))[47]
_S = [
    ([2, 1, ("Special forces formed the spearhead of the assault.", "spearhead", "Les forces spéciales formaient le fer de lance de l'assaut.", [])], 2),  # 1 a spearhead
    # 2 to spearhead (ex 2 ≈ ex 1 : « She spearheaded the campaign/project »)
    ([1, ("The United States spearheaded the negotiations that led to the ceasefire.", "spearheaded", "Les États-Unis ont piloté les négociations qui ont abouti au cessez-le-feu.", [])], 1),
    # 3 to spill (ex 2 ≈ ex 1 : boisson renversée)
    ([1, 3, ("The lorry overturned and spilled its load of gravel across the road.", "spilled", "Le camion s'est renversé et a répandu son chargement de gravier sur la chaussée.", [])], 2),
    ([1, 2], 1),                        # 4 an oil spill
    ([2, 3, 1], 1),                     # 5 a spill
    ([2, 1, 3], 2),                     # 6 to spill over (into)
    ([2, 3, 1, 4], 2),                  # 7 a spillover (ex 1 retraduit : propagation)
    # 8 to overflow (ex 1 ≈ to spill over ex 1 : « The river … its banks »)
    ([("The bath overflowed while she was on the phone.", "overflowed", "La baignoire a débordé pendant qu'elle était au téléphone.", []), 2, 3], 1),
    ([1, 2], 1),                        # 9 a splinter
    ([2, 1], 1),                        # 10 to splinter voler en éclats
    # 11 to splinter se fragmenter (ex 1 ≈ to split ex 1 : « The party … into … factions »)
    ([2, ("After the dictator's death, the army splintered along ethnic lines.", "splintered", "Après la mort du dictateur, l'armée s'est fragmentée selon des clivages ethniques.", ["split", "fragmented"]), 3], 1),
    ([1, 2], 1),                        # 12 a splinter group
    ([1, 2], 1),                        # 13 a sliver éclat
    ([1, 2], 1),                        # 14 a sliver infime part
    ([1, 3, 2], 2),                     # 15 to split
    ([1, 2, 3], 2),                     # 16 a split
    ([1, 2], 1),                        # 17 to split sth
    ([2, 3, 1], 2),                     # 18 to splurge (on)
    ([2, ("Her one splurge was a weekend in Venice.", "splurge", "Sa seule folie a été un week-end à Venise.", []), 1], 2),  # 19 a splurge
    ([2, 1, 3], 1),                     # 20 to spoil
    ([2, 1], 1),                        # 21 to spoil sb
    ([1, 2, 3], 2),                     # 22 the spoils
    ([2, 1, 3], 2),                     # 23 to sponsor
    ([2, 3, 1], 2),                     # 24 sponsorship
    ([1, 2], 1),                        # 25 to sponsor (bill)
    ([2, 1, 3], 1),                     # 26 a spot tache
    ([3, 1, 2], 2),                     # 27 a spot endroit
    ([1, 2, 3], 2),                     # 28 on the spot
    ([1, 2], 1),                        # 29 spot
    ([3, 2, 1], 2),                     # 30 to spot
    ([2, 3, 1], 2),                     # 31 a spot-check
    ([1, 2, 3], 2),                     # 32 a stain
    ([1, 2, ("Panic spread through the crowd as the lights went out.", "spread", "La panique s'est répandue dans la foule quand les lumières se sont éteintes.", [])], 1),  # 33 to spread
    ([1, 2], 1),                        # 34 to spread sth
    ([1, 3, 2], 2),                     # 35 to spread étaler
    ([1, 2], 1),                        # 36 to spring
    ([2, 1, 3], 2),                     # 37 to spring up
    ([2, 1, 3], 2),                     # 38 to leap
    ([1, 2], 1),                        # 39 to spur éperonner
    ([1, 2], 1),                        # 40 a spur
    ([1, 2, 3], 2),                     # 41 to spur stimuler
    ([3, 2, 1], 2),                     # 42 a spur (to)
    ([2, 1], 1),                        # 43 on the spur of the moment
    ([2, 3, 1], 2),                     # 44 to spy on
    ([3, 1, 2], 1),                     # 45 a spy
    ([3, 1, 2], 1),                     # 46 spying
    ([2, 3, 1], 2),                     # 47 to spy
    ([4, 3, 1, 2, 5], 2),               # 48 to squander
    # 49 to square with (ex 3 ≈ ex 1 : chiffres ; ≈ to tally with ex 2)
    ([1, 2, ("The minister's actions hardly square with his promises of transparency.", "square with", "Les actes du ministre cadrent mal avec ses promesses de transparence.", ["jibe with", "match"])], 1),
    ([1, 2], 1),                        # 50 to square sth with sth
    ([2, 1, 3], 2),                     # 51 to square régler
    ([2, 3, 1], 1),                     # 52 a square deal
    # 53 to tally with (ex 1 ≈ to square with ex 2 : récit et témoignages)
    ([("The number of ballots in the box did not tally with the number of signatures on the register.", "tally with", "Le nombre de bulletins dans l'urne ne concordait pas avec le nombre d'émargements.", ["square with", "jibe with", "match"]), 2, 3], 1),
    ([2, 1, 3], 1),                     # 54 to squash écraser
    ([2, 3, 1], 2),                     # 55 to squash (up)
    ([1, 2, ("The prime minister squashed a revolt by her own MPs over the budget.", "squashed", "La Première ministre a étouffé une fronde de ses propres députés sur le budget.", [])], 2),  # 56 to squash étouffer
    ([2, 1, ("He slowly squeezed the trigger.", "squeezed", "Il a lentement pressé la détente.", ["pressed"])], 2),  # 57 to squeeze
    ([2, 1], 1),                        # 58 a squeeze
    ([3, 2, 1], 2),                     # 59 to squeeze sth in
    ([2, 3, 1], 2),                     # 60 to squeeze sth out of sb
    ([2, 1, 3], 2),                     # 61 to squeeze étrangler
    ([3, 1, 2], 2),                     # 62 a squeeze (on)
    ([1, 2, 3], 1),                     # 63 to stab
    ([2, 1, 3], 2),                     # 64 to take/have a stab at
    ([1, 2, 3], 1),                     # 65 a stabbing pain
    ([2, 1], 1),                        # 66 to stabilize
    ([1, 2], 1),                        # 67 to stabilize sth
    ([1, 2, 3], 1),                     # 68 to stagnate
    ([1, 2], 1),                        # 69 to stall caler
    ([1, 2, 3], 2),                     # 70 to stall s'enliser
    ([3, 2, 1], 2),                     # 71 to stall sth
    ([1, 2, 3], 1),                     # 72 to stall for time
    # 73 to forestall (ex 1 ≈ ex 2 : « moved early / acted quickly to forestall »)
    ([2, 3, ("Generous pay rises helped forestall a strike.", "forestall", "De généreuses augmentations de salaire ont contribué à prévenir une grève.", ["head off", "prevent"])], 2),
    ([2, 3, 1], 2),                     # 74 to pre-empt
    ([2, 1, 3], 1),                     # 75 to stand by bras croisés
    # 76 to stand by se tenir prêt (ex 3 ≈ ex 2 : secours prêts)
    ([2, 1, ("Two warships are standing by off the coast to evacuate civilians.", "standing by", "Deux navires de guerre se tiennent prêts au large pour évacuer les civils.", [])], 2),
    ([1, 2], 1),                        # 77 a stand(-)by
    ([2, 1, ("She has always stood by her principles, whatever the cost.", "stood by", "Elle est toujours restée fidèle à ses principes, quoi qu'il en coûte.", ["stuck by"])], 2),  # 78 to stand by sb/sth
    ([3, 1, 2], 1),                     # 79 to stand by sth
    ([2, 3, 1], 1),                     # 80 to stand
    # 81 to stand for supporter (ex 1 ≈ ex 2 : « I won't stand for this/that »)
    ([2, 3, ("Voters will not stand for another round of austerity.", "stand for", "Les électeurs ne toléreront pas une nouvelle cure d'austérité.", ["put up with"])], 1),
    # 82 to stand for représenter (ex 3 ≈ ex 1 : sigles ; « symbole » non illustré)
    ([1, ("In the painting, the dove stands for peace.", "stands for", "Dans le tableau, la colombe représente la paix.", ["signifies"]), 2], 2),
    ([2, 1, 3], 1),                     # 83 to stand for défendre
    ([1, 2, 3], 2),                     # 84 to stand for election/Parliament
    ([2, 1, 3], 2),                     # 85 a stand (on sth)
    ([1, 2, 3], 2),                     # 86 to stand in (for)
    ([3, 2, 1], 2),                     # 87 a stand-in
    ([3, 1, 2, 4], 2),                  # 88 to stand out
    ([3, 2, 5, 4, 1], 1),               # 89 outstanding exceptionnel
    ([2, 1, 4, 3], 2),                  # 90 outstanding en suspens
    ([2, 3, 1, 4], 2),                  # 91 outstanding impayé
    # 92 to stand up (to sth) (ex 2 ≈ ex 3 : arguments qui ne résistent pas à la critique)
    ([1, 3, ("The old bridge will not stand up to heavy traffic for much longer.", "stand up to", "Le vieux pont ne résistera plus très longtemps à une circulation intense.", ["hold up to"]), 4], 2),
    ([1, 2], 1),                        # 93 to stand up to sb
    ([3, 2, 1], 2),                     # 94 to stand up for
    ([1, 2], 1),                        # 95 to stand up and be counted
    ([1, 2, 3], 2),                     # 96 to stand sb up
    ([2, 4, 3, 1], 2),                  # 97 to startle
    ([1, 2], 1),                        # 98 startling
    ([2, 3, 1], 2),                     # 99 to starve
    ([1, 2], 1),                        # 100 to starve sb
    ([1, 2], 1),                        # 101 starvation
    ([1, 2, 4, 3], 1),                  # 102 to be starved of
    ([3, 1, 2], 1),                     # 103 love-starved
    ([1, 3, 2], 1),                     # 104 a famine
]
assert len(_S) == len(_K)
SPEC = dict(zip(_K, _S))
