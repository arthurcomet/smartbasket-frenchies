# Présentation finale — qui dit quoi

Environ 10 minutes, 15 slides, puis questions. Le texte exact à dire (en anglais simple) est dans les **notes de chaque slide** (bouton « Speaker notes » du deck). Ici : l'ordre, qui parle, et la démo.

| Slides | Qui | Contenu | Durée |
|---|---|---|---|
| 1–4 | **Victor** | Titre, le problème (guacamole → coriandre), les données, le pipeline | 2 min |
| 5 | **Alexandre** puis **Victor** | A-Priori → PCY : 0,7 % des paires, mêmes résultats | 1 min 30 |
| 6 | **Merin** | Évaluation : on cache un produit, 10,2 % contre 7,4 % (+38 %) | 1 min |
| 7 | **Alexandre** | MinHash/LSH : 0,09 % des paires, 91 % trouvées, substituts | 1 min |
| 8 | **Victor** | Count-Min Sketch : flux, paires en 64 Mo au lieu de 247, tendances | 1 min |
| 9 | **Victor** + **Alexandre** | k-means : 4 types d'acheteurs (la fonctionnalité ajoutée) | 1 min |
| 10 | **Merin** | Ce que chaque méthode économise (graphique) | 30 s |
| 11–12 | **Arthur** | L'agent Solar, exemples réels, **démo en direct** | 2 min |
| 13 | **Merin** | Ce qui n'a pas marché (honnête) | 45 s |
| 14–15 | **Arthur** | Conclusion, qui a fait quoi, merci, questions | 45 s |

## La démo (Arthur, slide 12)

**Avant la présentation (la veille) :**
1. Ouvrir `notebooks/11_agent_final.ipynb` dans Colab, secret `UPSTAGE_API_KEY` avec « Accès au notebook » activé.
2. **Exécution → Tout exécuter** une fois (3 min) pour vérifier que Solar répond. Garder l'onglet ouvert.

**Pendant la présentation**, dans la dernière cellule, taper puis Maj+Entrée :
```python
reset()
chat("I'm making pancakes, I have eggs and milk. What else should I buy?")
```
puis une question de suivi (l'agent se souvient) :
```python
chat("And what kind of shopper am I?")
```
Si le réseau ou Solar ne répond pas : rester sur la slide 12, ce sont de vraies réponses de notre test.

## Questions probables

| Question | Réponse courte |
|---|---|
| Why PCY and not A-Priori? | To lower the support and cover 4.8× more products without counting 20 million pairs: PCY counts 0.7 % of them and finds the same frequent pairs. |
| Why not rank by lift? | Lift alone loses to best-sellers (5.4 % vs 7.4 %). Confidence × log(lift) keeps the accuracy of confidence with fewer best-sellers. |
| How do you know the agent does not invent? | The prompt forbids it, and every product and number in its answers comes from a tool result, saved in `transcripts.json`. |
| Why k = 4? | Best silhouette between 4 and 10, and readable groups. The silhouette is low (0.03), so we use the types to explain, not to rank. |
| Why a Count-Min Sketch if exact counting fits? | For single products it is not needed (388 KB). For the ~20 million distinct pairs, exact counting needs ~247 MB; the sketch gets 3 % error in 64 MB, in one pass over the stream. |
| What would you do next? | An A/B test in a real shop, product similarity from baskets (not only names), and per-customer rules. |
