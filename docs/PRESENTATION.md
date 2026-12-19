# Présentation finale — qui dit quoi

Environ 6 minutes, 12 slides, 3 par personne, puis questions. Le texte exact à dire (en anglais simple) est dans les notes de chaque slide.

| Slides | Qui | Contenu |
|---|---|---|
| 1–3 | **Arthur** | Titre, le problème (guacamole → coriandre), les données et le fonctionnement |
| 4–6 | **Victor** | PCY : 0,7 % des paires, mêmes résultats · Count-Min Sketch : 3 % d'erreur moyenne en 64 Mo · k-means : 4 types d'acheteurs |
| 7–9 | **Alexandre** | MinHash/LSH : 0,09 % des paires, 91 % trouvées · ce que chaque méthode économise · évaluation : 10,2 % contre 7,4 % (+38 %) |
| 10–12 | **Merin** | L'agent Solar, les vraies réponses du test final, conclusion et limites |

## La démo (slide 11)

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
Si le réseau ou Solar ne répond pas : rester sur la slide 11, ce sont de vraies réponses de notre test.

## Questions probables

| Question | Réponse courte |
|---|---|
| Why PCY and not A-Priori? | To lower the support and cover 4.8× more products without counting 20 million pairs: PCY counts 0.7 % of them and finds the same frequent pairs. |
| Why not rank by lift? | Lift alone loses to best-sellers (5.4 % vs 7.4 %). Confidence × log(lift) keeps the accuracy of confidence with fewer best-sellers. |
| How do you know the agent does not invent? | The prompt tells it to use only the tool results, and every tool call is saved in `transcripts.json`, so each recommendation can be checked. It can still add a remark of its own (one was false, see the final report). |
| Why k = 4? | Best silhouette between 4 and 10, and readable groups. The silhouette is low (0.03), so we use the types to explain, not to rank. |
| Why a Count-Min Sketch if exact counting fits? | For single products it is not needed (388 KB). For pairs, exact counting needs at least 247 MB (20.6 million pairs of frequent products alone); the sketch gets a 3 % mean error in 64 MB, in one pass over the stream. |
| What would you do next? | An A/B test in a real shop, product similarity from baskets (not only names), and per-customer rules. |
