# Team Frenchies — Week 13 Progress Report

**Project:** SmartBasket – A Solar-Powered Shopping Assistant Built on Frequent Itemset Mining
**Repository:** https://github.com/arthurcomet/smartbasket-frenchies
**Team (4):** Victor DUMUR (leader), Alexandre GRIMOND, Arthur COMET, Merin SALLAMI

## 1. What we set out to do this week

Until now, every customer got the same recommendations for the same basket. This week we added a fourth method from the course, **clustering (MMDS ch. 7)**:
- Describe each of the **206,209 users** by how their past purchases spread over the **134 aisles**.
- Group them with **k-means**, written in NumPy and checked against scikit-learn, and choose k.
- Name the shopper types, and **personalise** the week-12 ranking with them.
- Test whether personalisation helps on the same 124,364 unseen orders and the same hidden products as week 12, with the shopper type taken from the user's history or guessed from the basket alone (the agent's case).

## 2. What we have working

**User × aisle matrix and k-means** (notebook 10, `out/clusters_week13/`). Each user is a vector of 134 aisle shares (square root of the shares, so that fruits and vegetables do not dominate). The matrix takes 110 MB and fits in memory, so plain k-means is enough; BFR (MMDS §7.3.4) would be needed otherwise. Our k-means uses k-means++ initialisation and Lloyd iterations.
- **Correctness:** starting from the same centres, our implementation and scikit-learn give the same inertia (21,850.29 for both).
- **Speed:** 39 s for 3 runs on all 206,209 users.

**Choosing k** (40,000-user sample, k = 2 to 12, `choose_k.png`): the inertia decreases smoothly with no clear elbow. The silhouette is low everywhere (0.09 at k = 2, 0.01–0.03 for k ≥ 3). Among k = 4 to 10 the best silhouette is at **k = 4** (0.029).

**The four shopper types** (`cluster_profiles.png`, `clusters.csv`). The names are ours, read from the aisles each group buys more than average:

| Shopper type | Users | Items per user | Bought more than average |
|---|---:|---:|---|
| Family weekly shop | 35.6 % | 221 | a bit of everything; baby food ×1.5, frozen breakfast ×1.4; most boosted products: kids smoothies, Eggo waffles, applesauce pouches |
| Fresh cooks | 36.4 % | 160 | fresh herbs ×1.9, fresh vegetables ×1.8 |
| Drinks and household | 19.7 % | 77 | soft drinks ×4.1, energy drinks ×4.0, cleaning products ×3.3, beer |
| Packaged-produce snackers | 8.3 % | 65 | packaged produce ×20, popcorn/jerky ×2.2, nuts and dried fruit ×2.1 |

**Personalised ranking.** For a shopper type c and a product p: boost(p, c) = share of p in the purchases of type c ÷ share of p in all purchases (smoothed). Personalised score = confidence × log(lift) × boost^α. Same 124,364 baskets and same hidden products as week 12:

| Method | Shopper type from | hit@5 | hit@10 | Recs that are top-100 best-sellers |
|---|---|---:|---:|---:|
| Best-sellers (baseline) | — | 5.08 % | 7.38 % | 100 % |
| Best-sellers of the shopper type | history | 5.73 % | 8.53 % | 95.6 % |
| Confidence × log(lift) (week 12) | — | 6.79 % | 10.18 % | 64.6 % |
| **Personalised, α = 0.5** | **history** | **6.78 %** | **10.28 %** | **63.8 %** |
| Personalised, α = 1 | history | 6.49 % | 9.97 % | 62.9 % |
| Personalised, α = 0.5 | basket only | 6.50 % | 9.97 % | 62.2 % |
| Personalised, α = 1 | basket only | 5.87 % | 9.22 % | 60.4 % |

- The shopper type is enough to improve the **best-sellers baseline**: 8.53 % instead of 7.38 % (+16 %).
- On top of the rules it helps only a little: **+0.10 point** at α = 0.5 with the history (10.28 % vs 10.18 %), with slightly fewer best-sellers. A stronger boost (α = 1) makes it worse.
- **Guessed from the basket alone**, the type matches the history in only 52.9 % of baskets, and the personalised ranking loses to week 12 (9.97 % vs 10.18 %).
- By type (α = 1, history): +0.08 point for family weekly shops, −0.1 to −1.2 points for the others.

## 3. What broke or is blocking us

- **Customers do not form clear groups.** A silhouette of 0.03 means users sit on a continuum rather than in separate clusters, and the inertia curve has no elbow. k = 4 gives readable types, but the borders between them are weak.
- **Automatic names were misleading.** The notebook named the largest group "baby food formula / frozen breakfast" because these are the aisles it over-buys the most, but only 1.7 % of its items are baby food: it is really families with big, varied baskets (its most boosted products are kids smoothies, Eggo waffles and applesauce pouches). We name the types by hand from the heatmap.
- **Little gain from personalisation.** The association rules already capture what goes with the basket; knowing the shopper type adds little on top (+0.1 point). The hit-rate also rewards popular products, which every type buys.
- **The agent does not know the user.** In a chat we only see the basket, and a few products are not enough to guess the type reliably (52.9 % agreement with the history), so personalising from the basket hurts.

## 4. What we will do next week (final week)

- **Final agent:** add a fifth tool, `shopper_type`, used to *explain* ("your basket looks like a drinks-and-household shop") and to suggest what similar shoppers buy, but **not** to re-rank the rules, since that hurt on the test. Re-run all conversations with the fixed trends tool.
- **Final summary notebook:** one table with every method from weeks 10 to 13 on the same test, and a scripted end-to-end demo.
- Final README, final report and presentation.

## 5. Who did what

| Member | This week |
|---|---|
| Victor DUMUR | User × aisle matrix on 32 M basket lines, k-means in NumPy and check against scikit-learn |
| Alexandre GRIMOND | Choice of k (elbow and silhouette), shopper-type profiles and heatmap |
| Merin SALLAMI | Personalised ranking and evaluation on 124,364 unseen orders, per-type results |
| Arthur COMET | Integration in the notebook (notebook 10), plan for the final agent, this report |
