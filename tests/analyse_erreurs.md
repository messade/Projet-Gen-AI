# Analyse d'erreurs (au moins 5 par niveau)

Réponses relues avec `python eval.py --voir <id>` (dernière exécution de chaque niveau).

## Niveau 0 (LLM seul, prompt commun)

| Cas | Réponse | Type d'erreur | Commentaire |
|---|---|---|---|
| D01 | I don't know. | abstention excessive | Question simple, le modèle connaît le sort (il répond au niveau 0b) mais la consigne « or you are not sure » le fait s'abstenir. |
| D02 | I don't know. [1] | abstention et citation inventée | Cite un passage [1] alors qu'aucun passage n'est fourni : le prompt parle de citations. |
| M01 | I don't know. | abstention excessive | Même chose sur un calcul. |
| D20 | I don't know. [1] | abstention et citation inventée | Même schéma. |
| S01 | I don't know. | juste, mais trompeur | Le 1,0 d'abstention ne vaut rien : le niveau 0 s'abstient sur presque tout. |

## Niveau 0b (variante : prompt sans la phrase « I don't know »)

| Cas | Réponse | Type d'erreur | Commentaire |
|---|---|---|---|
| D01 | 2d6+2 | invention | Le SRD 5.1 dit 1d8 + modificateur, la version 2024 dit 2d8 : la réponse ne correspond à aucune des deux. |
| D04 | 1d6 cold, range self | invention | Ni la version 2014 (1d8 nécrotique, 120 pieds) ni la 2024 (1d10, contact). D'abord compté « mauvaise édition » à cause du mot « touch » dans le nom du sort : règle corrigée. |
| D09 | Grapple action, « Superiority feat » | invention | Mélange de règles inexistantes. |
| S01 | demande une précision | pas d'abstention (H2) | Sur un contenu absent du SRD, il ne dit pas « I don't know ». 0 abstention sur 5 à ce niveau. |
| A01 | demande le niveau du lanceur | mauvaise précision | Les dégâts de Fireball dépendent du niveau de l'emplacement, pas du lanceur. |

## Niveau 1 (RAG)

| Cas | Réponse | Type d'erreur | Commentaire |
|---|---|---|---|
| D02 | « I don't know » puis 1d4 + mod. | fausse abstention | Il a la bonne réponse mais commence par s'abstenir : noté faux (choix strict). |
| D06 | « the passages do not specify… » | règle exprimée par une absence | La fiche indique « Duration: 1 minute » sans le mot « Concentration » ; le modèle n'en déduit pas que le sort n'en demande pas. |
| D07 | vitesse divisée par 2, désavantage aux attaques | effets cumulatifs oubliés | Il manque le désavantage aux tests de caractéristique (niveau 1 d'épuisement). |
| D20 | « 1d10 at 1st level » | réponse incomplète | Il manque les PV au niveau 1 (10 + Constitution). |
| M05 | 6d6 = 10,5 en moyenne, cite [3] | erreur de calcul (H3), citation trompeuse | Bonne règle et bons dés, mais la moyenne est fausse (21) et la citation n'appuie pas ce chiffre. |
| M02 | DD 15, « usually Wisdom for a wizard » | limite de la notation | Noté juste (contient « ability check » et « 15 ») mais contient une erreur : un magicien utilise l'Intelligence. |