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
- Vérification obligatoire avant d'appliquer (`review`) : relire toutes les lignes de la fiche, pour que l'exemple relève bien du sens de SA ligne et pas d'une ligne voisine (sens figuré, autre nuance), et écarter toute copie ou quasi-doublon d'un exemple de la base. Leçon du pilote : « a spending binge » mis dans a binge « beuverie, orgie » alors qu'il copiait un exemple de a (spending) binge « frénésie » ; « a low-key affair » (mariage) mis dans low-key « discret, sobre » alors qu'il relevait de low-key « tranquille, sans faste ».

## Appli (cache vocaben-v29)
- Learning et correction d'une erreur : exemples essentiels seulement.
- Fiche : trois niveaux d'affichage, boutons « − » et « + » : exemple 1 / exemples essentiels (toutes les constructions) / tous les exemples, ceux en plus grisés ; un niveau identique au précédent est sauté (cache vocaben-v30).
- Révision du jour (juste après Learning) : texte à trous sur les exemples essentiels qui viennent d'être lus (consolidation) ; tous les autres exercices (second tour, révisions espacées, exercices libres, Right word, dictée) tirent dans tous les exemples, pour s'exercer sur des contextes nouveaux.
- Colonne Essentiels vide : tous les exemples sont essentiels (comportement antérieur).

## Outil et procédure
`tools/passe_essentiels.py` (init, next, lot, review, apply, done ; voir son en-tête). Consignes d'un lot : consignes.md.
55 lots d'environ 100 lignes (fiches entières, pilote exclu) dans lots.json, état dans etat.json, comptes rendus dans
compte_rendu.md, cas à trancher dans a_trancher.md. Tâche planifiée « VocabEN – passe exemples essentiels (lots) »,
qui se relançait elle-même après chaque exécution (désactivée à la fin de la passe).

## État
- Pilote : 100 lignes tirées au hasard (pilote.json, pilote_spec.py). 287 → 325 exemples (41 ajoutés, 3 quasi-doublons retirés) ; 147 essentiels, 178 en plus ; un mot à trouver corrigé (economical with the truth). Dosage sobre validé par Jennifer. Corrections après sa relecture : binge (exemple copié de la ligne « frénésie » retiré), low-key « discret, sobre » (mariage remplacé par un ton de campagne), ailment (quasi-doublon d'un exemple de current remplacé). Passe complète : `review` puis application, lot par lot.
- Passe complète terminée le 30 novembre 2026 : 55 lots, 5 538 lignes (toute la base : 5 638 lignes avec le pilote, toutes avec Essentiels). Base : 16 739 exemples, dont 8 352 essentiels. Bilan dans compte_rendu.md ; 2 cas à trancher par Jennifer dans a_trancher.md (to drop sth, (a) pursuit). Tâche planifiée désactivée.
