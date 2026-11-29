# Passe complète « exemples essentiels » — consignes d'un lot

Demande de Jennifer (29 novembre 2026). Règle : docs/VocabEN_conventions.md, section « Exemples » (lire en entier
« Trois niveaux d'exemples », « Formes admises », « Mot à trouver », et dans « Traduction » les règles sur les
équivalents illustrés et les calques). Pilote validé : passes/exemples_ess/pilote_spec.py (dosage à reproduire).

## Pour chaque ligne marquée ► du lot
1. **Ordre** : exemple 1 = le prototype (collocation la plus typique du sens de la ligne, phrase compréhensible seule,
   traduite par l'équivalent principal) ; puis les autres emplois courants ; en dernier les emplois spécialisés, les
   constructions rares, les phrases de presse très situées. Les phrases de presse de Jennifer ne sont jamais retirées.
2. **N (Essentiels)** : un exemple par construction ou emploi distinct que l'apprenant doit voir (préposition facultative
   avec et sans complément, sb / sth, doing / to do, propre et figuré réunis sur la ligne, équivalents de la Traduction
   qui ne se recouvrent pas, variantes GB / US d'orthographe). En général 1 ou 2. Toujours au moins un exemple en plus
   (N < nombre d'exemples) ; une ligne à 2 exemples a N = 1.
3. **Exemples ajoutés — dosage sobre** (pilote : 41 ajouts pour 100 lignes) : n'ajouter que si la ligne manque d'un
   contexte vraiment différent (sujet, domaine, collocation, registre), ou si elle n'aurait plus d'exemple en plus.
   Rien à ajouter pour une expression à contexte unique (exhaust fumes, output gap) ni pour un mot basique.
   Jamais au-delà de 8 exemples ; en pratique 5 au plus.
4. **Quasi-doublons** dans la ligne : remplacer l'un des deux par un exemple d'un autre contexte (c'est la seule
   suppression permise).

## Méticulosité des ajouts (leçons du pilote, impératives)
- Lire TOUTES les lignes de la fiche (la commande `lot` les affiche) : l'exemple doit relever du sens de SA ligne, pas
  d'une ligne voisine. Pilote : « a spending binge » mis dans a binge « beuverie, orgie » alors qu'il existe
  a (spending) binge « frénésie » ; « a low-key affair » (mariage) mis dans low-key « discret, sobre » alors qu'il
  relève de low-key « tranquille, sans faste ». Un adjectif ou un nom à plusieurs lignes : vérifier chacune.
- Ni copie ni quasi-doublon d'un exemple de la base : `review` montre l'exemple le plus proche ; `apply` refuse au-delà
  de 0,7 de similarité. Ne pas reprendre la formule d'un exemple voisin en changeant un mot.
- Anglais naturel, niveau The Economist ; traduction exacte, sans calque ni ajout, qui reprend un équivalent de la
  Traduction ; espaces insécables du français (avant ? ! : ; %, dans les nombres) ; marque (GB)/(US) en fin de traduction
  si la ligne est marquée ; mot à trouver selon les conventions (présent tel quel, mot entier, sans article, verbe seul
  si un complément s'intercale).
- Formes admises de chaque nouvel exemple : les synonymes de la ligne qui conviennent dans CETTE phrase (dans le doute,
  ne pas admettre), fléchis comme le mot à trouver.
- Un défaut repéré ailleurs dans la ligne (exemple hors sens, contresens, mot à trouver) : le corriger d'office avec
  tools/vocab.py et le noter au compte rendu ; scission, création ou retrait de ligne : passes/exemples_ess/a_trancher.md.

## Déroulement d'une exécution
1. `python3 tools/passe_essentiels.py next` : réserve le lot. « OCCUPÉ » ou « TERMINÉ » → voir le prompt de la tâche.
2. `python3 tools/passe_essentiels.py lot <n> 0 50`, puis `lot <n> 50 60` : fiches du lot, lignes à traiter marquées ►.
3. Écrire passes/exemples_ess/spec_lotNN.py : `SPEC = {"clé": ([ordre], N), ...}` pour TOUTES les lignes ► (clé affichée),
   ordre = n° d'exemple d'origine ou nouvel exemple `("phrase", "mot à trouver", "traduction", ["forme admise", ...])`.
4. `python3 tools/passe_essentiels.py review passes/exemples_ess/spec_lotNN.py` ; puis un agent vérificateur
   indépendant relit tous les nouveaux exemples du lot avec cette sortie (sens de la ligne face aux lignes voisines,
   anglais, traduction, mot à trouver, formes admises, quasi-doublons) et rend la liste des exemples à corriger ;
   trancher soi-même, corriger la spec.
5. `python3 tools/passe_essentiels.py apply passes/exemples_ess/spec_lotNN.py`, `python3 tools/vocab.py lint`
   (0 avertissement), `python3 tools/passe_essentiels.py done <n>`, compte rendu du lot ajouté à
   passes/exemples_ess/compte_rendu.md (3 à 6 lignes : lignes traitées, exemples ajoutés et remplacés, essentiels,
   corrections d'office, cas soumis), commit « Passe exemples essentiels : lot NN » sur main, push.
