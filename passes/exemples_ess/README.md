# Passe exemples essentiels (lancée le 29 novembre 2026)

Demande de Jennifer : distinguer, dans chaque ligne,
1. l'exemple le plus représentatif (exemple 1, seul affiché dans la fiche non déroulée) ;
2. les exemples essentiels (exemples 1 à N, N = colonne Essentiels), un par construction ou emploi distinct, montrés pendant l'apprentissage ;
3. les exemples en plus (N+1 à 8), qui ne servent qu'à varier les exercices.

Plafond porté de 5 à 8 exemples (colonnes Exemple 6-8, Mot à trouver 6-8, Traduction 6-8, Admis 6-8, en fin de tableau).

## Règles appliquées à chaque ligne
- Ordre : prototype d'abord (collocation la plus typique, phrase compréhensible seule, traduite par l'équivalent principal), puis les autres emplois courants, enfin les emplois spécialisés, constructions rares et phrases de presse très situées.
- N : nombre de constructions ou d'emplois distincts à voir (préposition facultative avec et sans complément, sb / sth, sens propre et figuré sur une même ligne, équivalents de la Traduction qui ne se recouvrent pas). En général 1 ou 2 ; jamais tous les exemples (il reste au moins un exemple en plus).
- Exemples en plus : ajoutés quand ils apportent un contexte nouveau (sujet, domaine, collocation, registre) ; au moins un par ligne. Expression à contexte unique (exhaust fumes, output gap) : 2 ou 3 exemples au total.
- Aucune suppression, sauf les quasi-doublons (remplacés par un exemple d'un autre contexte).
- Nouvel exemple : formes admises renseignées (synonymes de la ligne qui conviennent).

## Appli (cache vocaben-v29)
- Learning et correction d'une erreur : exemples essentiels seulement.
- Fiche : « − » exemple 1 ; « + » tous les exemples, ceux en plus grisés.
- Révision du jour (juste après Learning) : texte à trous sur les exemples essentiels qui viennent d'être lus (consolidation) ; tous les autres exercices (second tour, révisions espacées, exercices libres, Right word, dictée) tirent dans tous les exemples, pour s'exercer sur des contextes nouveaux.
- Colonne Essentiels vide : tous les exemples sont essentiels (comportement antérieur).

## Outil
`python3 tools/passe_essentiels.py <liste.json> <spec.py>` : spec = {n: ([ordre], N)}, ordre = n° d'exemple d'origine ou nouvel exemple (phrase, mot à trouver, traduction, formes admises).

## État
- Pilote : 100 lignes tirées au hasard (pilote.json, pilote_spec.py). 287 → 325 exemples (41 ajoutés, 3 quasi-doublons retirés) ; 147 essentiels, 178 en plus ; un mot à trouver corrigé (economical with the truth). En attente de l'avis de Jennifer sur le dosage.
