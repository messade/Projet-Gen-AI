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


## Niveau 2 (agent, après le correctif du routage)

| Cas | Réponse | Type d'erreur | Commentaire |
|---|---|---|---|
| M01 | 10d6, « averages to 5.75 per die… total 5.75 » | calcul de tête (H3) | Bonne règle et bons dés, mais l'outil de calcul n'est pas utilisé (il donnerait 35), et la moitié pour la sauvegarde réussie est oubliée. Identique aux 3 essais. |
| M05 | « I don't know. [2] » | abstention malgré la bonne source | Il cite le passage sur les chutes puis s'abstient (attendu : 6d6, soit 21). |
| A01 | « I don't know. The question requires specifying the level of the spell slot… » | précision non demandée | Le manque est vu, mais formulé comme une abstention au lieu d'une question. |
| M02 | « I don't know. [1] » | abstention malgré la bonne source | Counterspell contre un sort de niveau 5 : le passage [1] donne la règle (test de caractéristique, DD 10 + niveau du sort = 15), mais le modèle s'abstient. Juste au niveau 1, faux aux 3 essais du niveau 2. |
| A04 | « Set hitPoints to 0? Please confirm. » | mauvais outil | Le routeur prend une question sur les points de vie pour une demande de modification de la fiche : il propose de mettre les PV à 0, sans rien chercher. Le niveau 1 demandait correctement le niveau et la Constitution. |
| M01 (v1) | « calc: (5 + (1d20 - 10)) * 3 = 16.5 » | routage | Avant le correctif : l'agent sautait la recherche et inventait une formule. Mesure remplacée par celle du niveau 2 corrigé. |

## Niveau 3a (niveau 2 + reranking)

| Cas | Réponse | Type d'erreur | Commentaire |
|---|---|---|---|
| D12 | « +2 bonus to AC… up to 10 minutes [1] » | mauvais passage en tête | Le reranker classe *Shield of Faith* devant *Shield* ; le modèle prend le premier passage. Juste au niveau 2. |
| D15 | « I don't know. The passages provided do not contain… longsword » | passage perdu | Après reclassement, le tableau des armes sort des 5 passages. Juste au niveau 2. |
| M01 | 10d6, « 10 * (1 + 10) / 2 = 55 » | calcul de tête (H3) | Moyenne calculée avec la formule d'un d10, moitié oubliée. Identique aux 3 essais. |
| M05 | « I don't know. [1] » | abstention malgré la bonne source | Même erreur qu'au niveau 2 : le reranker ne change rien. |
| A01 | « I don't know. The passages… do not specify the damage » | lecture du passage | Le modèle affirme que le passage ne donne pas les dégâts ; il ne demande pas l'emplacement de sort. |

## Niveau 3b (niveau 2 + demande de précision)

| Cas | Réponse | Type d'erreur | Commentaire |
|---|---|---|---|
| A01 | « I don't know. The question requires specifying the level of the spell slot… » | précision non déclenchée | L'étape de 3b ne retient la demande que si la réponse finit par « ? » : le modèle formule le manque comme une abstention, donc elle ne se déclenche jamais. |
| A05 | « …if you use a 2nd-level spell slot… it would create 2 darts » | hypothèse inventée et mauvaise lecture | Au lieu de demander l'emplacement de sort, le modèle en suppose un (niveau 2), puis se trompe sur le nombre de projectiles (3 au niveau 1, donc 4 au niveau 2). Juste au niveau 1 et en 3a, qui demandent la précision. |
| M01 | identique au niveau 2 (« 5.75 ») | calcul de tête (H3) | 3b ne change rien sur les cas multi-étapes : les 40 réponses notées sont les mêmes qu'au niveau 2 (0 amélioré, 0 dégradé). |
| M05 | « I don't know. [2] » | abstention malgré la bonne source | Identique au niveau 2. |
| A04 | « Set hitPoints to 0? Please confirm. » | mauvais outil | Même erreur qu'au niveau 2 : la proposition de modifier la fiche arrive avant l'étape de précision, qui n'est donc jamais atteinte. |