# Passe exemples essentiels, lot 47 (30 novembre 2026)
import json as _json
N = ' '
_K = _json.load(open('passes/exemples_ess/lots.json'))[46]
_S = [
    # 1 to settle (down) s'installer
    ([1, ("The couple eventually settled down in a village near Bordeaux.", "settled down", "Le couple a fini par s'installer dans un village près de Bordeaux.", ["settled", "established themselves"]), 2], 2),
    # 2 to settle down se ranger (ex 3 ≈ ex 1 : mariage, famille)
    ([1, 2, ("She has no intention of settling down: she loves her nomadic life.", "settling down", f"Elle n'a aucune intention de se poser{N}: elle adore sa vie de nomade.", [])], 1),
    ([1, 2, 3], 2),                     # 3 a settlement colonie
    ([2, 1], 1),                        # 4 a settler
    ([1, 3, 4, 2], 2),                  # 5 to settle (up)
    # 6 a settlement règlement, liquidation (ex 2 « dispute settlement » déplacé vers la ligne « accord, règlement (conflit) »)
    ([("The settlement of all outstanding invoices must be completed before the end of the financial year.", "settlement", "Le règlement de toutes les factures en souffrance doit être effectué avant la fin de l'exercice.", []), 1, 3], 2),
    ([2, 4, 1, 3], 2),                  # 7 to settle régler, résoudre
    ([2, 1, 3], 2),                     # 8 a settlement accord (+ exemple déplacé, script)
    ([1, 3, 2], 1),                     # 9 to settle for
    ([1, 2, 3], 1),                     # 10 unsettling
    ([2, 1, 3], 1),                     # 11 to bill
    ([1, 2, 4, 3], 1),                  # 12 to shake trembler
    ([3, 2, 1], 2),                     # 13 to shake sth secouer
    ([2, 4, 1, 3, 5], 2),               # 14 to shake sb/sth
    ([3, 1, 2], 1),                     # 15 to shake sth se défaire
    ([1, 2, ("The coach shook up the team after a run of poor results.", "shook up", "L'entraîneur a remanié l'équipe après une série de mauvais résultats.", [])], 2),  # 16 to shake up
    ([1, 2], 1),                        # 17 a shake-up
    ([2, 1, 3, 4, 5], 2),               # 18 shaky
    ([2, 1, 3], 1),                     # 19 unshakeable
    ([1, 2], 1),                        # 20 to rattle
    ([2, 1], 1),                        # 21 to rattle sb/sth
    ([2, 3, 1], 2),                     # 22 to shape
    ([1, 3, 2], 2),                     # 23 to shape up
    ([1, 4, 2, 3], 2),                  # 24 to share sth répartir
    ([1, 3, 2], 2),                     # 25 a share (of)
    ([3, 2, 1, 4], 2),                  # 26 to share sth en commun
    ([2, 1, 4, 3], 2),                  # 27 to share sth (with sb)
    # 28 to share one's life with sb (ex 2 ≈ ex 1)
    ([1, ("He chose to share his life with a woman twenty years his junior.", "share his life with", "Il a choisi de partager sa vie avec une femme de vingt ans sa cadette.", []), 3], 1),
    ([2, 1], 1),                        # 29 shares
    # 30 a shareholder (ex 2 = stockholder ex 1)
    ([3, 1, ("Small shareholders lost almost everything when the bank collapsed.", "shareholders", "Les petits actionnaires ont presque tout perdu lors de l'effondrement de la banque.", ["stockholders"])], 1),
    ([2, 1, 3], 1),                     # 31 a stockholder
    ([1, 2, 3], 1),                     # 32 equities
    # 33 to shed lumière (ex 2 ≈ ex 1 : lampes)
    ([1, ("The full moon shed enough light for us to find the path.", "shed", "La pleine lune répandait assez de lumière pour que nous trouvions le chemin.", [])], 1),
    ([1, 3, 2], 1),                     # 34 to shed a tear
    ([2, 1, ("Our dog sheds hair all over the sofa.", "sheds", "Notre chien perd ses poils partout sur le canapé.", [])], 2),  # 35 perdre, muer
    ([2, 1, 3], 2),                     # 36 se défaire de, supprimer
    # 37 a shed (ex 2 ≈ ex 1 : objets rangés dans un abri au fond du jardin)
    ([1, 3, ("Migrant workers were housed in a corrugated-iron shed with no running water.", "shed", "Les travailleurs migrants étaient logés dans une cabane en tôle sans eau courante.", [])], 1),
    ([1, 3, 2], 2),                     # 38 to shift déplacer
    ([3, 2, 1], 2),                     # 39 to shift évoluer
    # 40 a shift (in) (ex 1 ≈ ex 3 : « shift in policy »)
    ([2, 4, 3, ("A shift in wind direction helped firefighters contain the blaze.", "shift in", "Un changement de direction du vent a aidé les pompiers à circonscrire l'incendie.", [])], 2),
    ([1, 2, 3], 2),                     # 41 a shift poste, équipe
    # 42 to work in shifts (ex 3 ≈ ex 1 : soignants)
    ([1, 2, ("Volunteers worked in shifts to keep the soup kitchen open seven days a week.", "worked in shifts", "Les bénévoles travaillaient par roulement pour que la soupe populaire reste ouverte sept jours sur sept.", [])], 1),
    ([1, 3, 2], 2),                     # 43 to shrink
    ([1, 2], 1),                        # 44 to shrink back
    ([2, 1, 3], 2),                     # 45 to shrink from
    ([1, 2], 1),                        # 46 to shrug
    ([1, 2], 1),                        # 47 to shrug off balayer
    ([1, 2], 1),                        # 48 to shrug off surmonter
    ([2, 4, 3, 1], 2),                  # 49 to shun
    ([1, 3, 2], 2),                     # 50 to sideline
    ([1, 2, 3], 1),                     # 51 on the sidelines of
    ([3, 1, 2], 2),                     # 52 single
    ([2, 3, 1], 2),                     # 53 to single out
    ([1, 2, 3], 1),                     # 54 slack lâche
    ([1, 3, 2], 2),                     # 55 to slacken sth
    ([1, 2, 3], 2),                     # 56 slack calme
    ([1, 2, 3], 2),                     # 57 to slacken
    ([1, 3, 2], 1),                     # 58 a slackening
    ([1, 2, 3], 1),                     # 59 the slack season
    ([1, 2], 1),                        # 60 slack (noun)
    ([1, 3, 2], 2),                     # 61 slack négligent
    ([1, 3, 2], 1),                     # 62 to slack off
    ([3, 2, 1], 1),                     # 63 a slowdown
    # 64 to slander (ex 3 ≈ ex 2 : « accused … of slandering »)
    ([2, ("The senator claimed he had been slandered on a late-night talk show.", "slandered", "Le sénateur affirmait avoir été diffamé dans un talk-show de fin de soirée.", ["defamed"]), 1], 1),
    ([2, 1, 3], 1),                     # 65 slander
    ([3, 1, 2], 2),                     # 66 to sue for slander
    ([3, 2, 1], 1),                     # 67 slanderous
    ([1, 2, 3], 1),                     # 68 libel
    ([1, 2], 1),                        # 69 to slash
    ([1, 2, 3, 4], 1),                  # 70 to slash sth
    ([1, 2], 1),                        # 71 to smack
    ([1, 2], 1),                        # 72 to smack of
    ([1, 2], 1),                        # 73 smooth lisse
    ([1, 2], 1),                        # 74 to smooth out lisser
    ([1, 2], 1),                        # 75 smooth sans heurts
    ([1, 2, 3], 2),                     # 76 to smooth out aplanir
    ([2, 1], 1),                        # 77 to smother sb
    ([1, 3, 2], 2),                     # 78 to smother sth feu
    ([2, 1], 1),                        # 79 to smother sth réprimer
    ([2, 1], 1),                        # 80 to smother sth anéantir
    ([2, 1, 3], 1),                     # 81 to smuggle
    ([1, 2, 3], 2),                     # 82 a smuggler
    ([2, 3, 1], 1),                     # 83 contraband
    # 84 to snatch arracher (ex 2 ≈ ex 1 : objet arraché des mains)
    ([1, 4, 3, ("The goalkeeper snatched the ball from the striker's feet.", "snatched", "Le gardien a arraché le ballon des pieds de l'attaquant.", [])], 2),
    # 85 to snatch enlever (ex 2 ≈ ex 1 : enfant enlevé puis retrouvé ; ≈ kidnap ex 3)
    ([4, 3, 1, ("Army recruiters snatch young men off the streets and send them to the front.", "snatch", "Des recruteurs de l'armée enlèvent des jeunes hommes dans la rue et les envoient au front.", ["kidnap", "abduct"])], 1),
    # 86 to kidnap (ex 1 ≈ snatch ex 3 : « Rebels snatched two journalists »)
    ([3, 2, ("The gang kidnapped wealthy tourists and held them for months in the jungle.", "kidnapped", "Le gang enlevait de riches touristes et les séquestrait pendant des mois dans la jungle.", ["abducted", "snatched"])], 1),
    ([1, 2, 3], 1),                     # 87 to abduct
    ([1, 3, 2], 2),                     # 88 to sneak
    ([2, 1, 3], 1),                     # 89 to sneak a look
    ([1, 2, 3], 1),                     # 90 to sneak out
    ([3, 2, 1], 1),                     # 91 sneakers
    ([2, 1, 3], 1),                     # 92 to soar
    # 93 to skyrocket (ex 1 ≈ soar ex 2 : prix dans la capitale)
    ([("The cost of insuring homes in Florida has skyrocketed.", "skyrocketed", "Le coût de l'assurance habitation est monté en flèche en Floride.", ["soared", "exploded"]), 2, 3], 1),
    ([2, 3, 4, 1], 2),                  # 94 to soothe
    ([3, 2, 1, 4, 5], 2),               # 95 to sort (out)
    ([1, 2, 3], 1),                     # 96 to sort out
    ([1, 2, 3], 1),                     # 97 to sow graines
    # 98 to sow le doute (ex 2 ≈ ex 1 : « sowed doubt/confusion among »)
    ([1, 3, ("Foreign trolls use social media to sow division.", "sow", "Des trolls étrangers utilisent les réseaux sociaux pour semer la division.", []), 4], 1),
    ([2, 1, 3], 2),                     # 99 to spare accorder
    ([1, 2, 3], 1),                     # 100 I can't spare the time.
    ([3, 5, 4, 1, 2], 3),               # 101 to spare épargner
    # 102 spare de rechange (ex 3 ≈ ex 2 : « spare parts »)
    ([1, 2, ("Keep a spare key with a neighbour in case you get locked out.", "spare", "Laissez une clé de secours chez un voisin au cas où vous ne pourriez plus rentrer.", [])], 1),
    ([4, 1, 3, 2, 5], 2),               # 103 spare libre
    ([3, 2, 1], 2),                     # 104 to spare en trop
    ([1, 2], 1),                        # 105 spare sobre
    ([1, 2], 1),                        # 106 spare sec
]
assert len(_S) == len(_K)
SPEC = dict(zip(_K, _S))
