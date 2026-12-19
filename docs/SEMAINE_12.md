# Semaine 12 — tâches de chacun (équipe de 4)

> Document de travail de la semaine 12, gardé tel quel. Les résultats à jour sont dans le [README](../README.md) et le [rapport final](../reports/final_report.md).

Cette semaine on ajoute **deux nouvelles méthodes du cours** (MinHash/LSH, chapitre 3, et les flux avec le Count-Min Sketch, chapitre 4), un **meilleur classement** des règles, et un **agent Solar avec 4 outils** qui s'appuie sur les trois méthodes. Tout a déjà tourné sur les vraies données ; chacun pousse sa partie et sait l'expliquer.

| Qui | Notebook | Résultats | Message de commit |
|---|---|---|---|
| Alexandre | `06_lsh.ipynb` | `out/lsh_week12/` | `Week 12: MinHash/LSH on product names` |
| Victor | `07_streams.ipynb` | `out/streams_week12/` | `Week 12: Count-Min Sketch on the order stream` |
| Merin | `08_ranking.ipynb` | `out/ranking_week12/` | `Week 12: new rule rankings vs best-sellers` |
| Arthur | `09_agent_v2.ipynb` + `reports/week12.md` | `out/agent_week12/` | `Week 12: Solar agent with 4 tools, report` |

---

## Alexandre — MinHash/LSH sur les noms de produits

**L'idée** : comparer les 49 688 produits deux à deux ferait 1,2 milliard de paires. On résume chaque nom (l'ensemble de ses mots) par 120 nombres MinHash, on coupe en 30 bandes de 4, et on ne compare que les produits qui tombent dans le même seau pour au moins une bande.

**Chiffres** : 1 168 236 paires candidates (0,09 % des paires), 153 262 paires similaires, 91,2 % retrouvées par rapport au calcul exact. La courbe en S mesurée colle à la théorie. 60 % des 10 meilleures règles par lift sont en fait des substituts (une autre saveur du même produit).

> *"Comparing every pair of products would mean 1.2 billion comparisons. MinHash summarises each product name with 120 numbers, and LSH only compares products that share a bucket in one of 30 bands. We check 0.09 % of the pairs and still find 91 % of the similar ones. It showed that 6 of our 10 best rules by lift were just another flavour of the same product."*

## Victor — Count-Min Sketch sur le flux de commandes

**L'idée** : on rejoue les 32,4 M de lignes comme un flux (jour par jour, heure par heure). Un Count-Min Sketch compte avec une mémoire fixe : 4 lignes de w compteurs. Il ne sous-estime jamais, il peut surestimer quand deux produits partagent une case.

**Chiffres** : avec 256 Ko, les 1 000 produits les plus vendus ont 1,1 % d'erreur, mais les produits rares sont très surestimés. Pour les produits seuls, compter exactement ne coûte que 388 Ko ; le vrai intérêt est pour les **paires** : ~247 Mo en exact, 64 Mo avec le sketch pour 3 % d'erreur. Un sketch par heure trouve les produits « tendance » (matin : lait, half & half ; midi : oignons, ail, persil).

> *"We replayed the 32 million basket lines as a stream. A Count-Min Sketch counts them in fixed memory and never underestimates. For single products exact counting is cheap, but for pairs it would need about 247 MB; the sketch gets within 3 % with 64 MB. One small sketch per hour also tells us which products are trending at that hour."*

## Merin — Nouveaux classements des règles

**L'idée** : la semaine 11, classer par lift perdait contre les best-sellers et classer par confiance recommandait toujours des bananes. On teste des compromis sur les mêmes 124 364 commandes jamais vues.

**Chiffres** : best-sellers 7,38 % (hit@10), confiance 10,89 %, lift 5,41 %, **confiance × log(lift) 10,18 %** avec beaucoup moins de best-sellers dans les recommandations (64,6 % au lieu de 83,7 %). Monter le seuil de lift jusqu'à 4 fait passer sous la baseline. Le notebook choisissait d'abord « lift ≥ 4 » : on a corrigé la règle de choix.

> *"Confidence predicts the missing product best but always recommends bananas; lift is more interesting but loses to best-sellers. Multiplying confidence by the log of the lift keeps 93 % of the accuracy of confidence while recommending far fewer best-sellers. That is the ranking the agent uses now."*

## Arthur — Agent v2 + rapport

**L'idée** : Solar a maintenant 4 outils : chercher un produit, recommander (règles PCY, nouveau classement, substituts retirés), produits similaires (LSH) et tendances de l'heure (sketch). 7 conversations de test, 0 erreur, et les demandes en français marchent.

> *"The agent now uses three methods from the course. Solar decides which tool to call: rules for 'what goes with my basket', LSH for 'I can't find this product', and the stream sketch for 'what do people buy in the morning'. It answers in French too, and says honestly when a product is not in the data."*

**Soumission LMS** : le contenu de `reports/week12.md` + le lien du repo.
