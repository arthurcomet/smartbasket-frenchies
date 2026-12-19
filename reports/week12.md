# Team Frenchies — Week 12 Progress Report

**Project:** SmartBasket – A Solar-Powered Shopping Assistant Built on Frequent Itemset Mining
**Repository:** https://github.com/arthurcomet/smartbasket-frenchies
**Team (4):** Victor DUMUR (leader), Alexandre GRIMOND, Arthur COMET, Merin SALLAMI

## 1. What we set out to do this week

Week 11 left four problems: the best rules by lift were often substitutes (another flavour of the same product), ranking by lift lost to best-sellers, the agent failed on a French request, and the project used only one method from the course. This week:
- **MinHash/LSH** (MMDS ch. 3) on the 49,688 product names, to detect similar products.
- **Stream mining** (MMDS ch. 4): replay the orders as a stream and count products and pairs with a **Count-Min Sketch**, to find trending products by hour.
- A **new ranking** of the rules, evaluated against best-sellers on unseen orders.
- An **agent with four tools** built on these three methods, and a fix for non-English requests.

## 2. What we have working

**MinHash/LSH on product names** (notebook 06, `out/lsh_week12/`). Each name becomes the set of its words, summarised by 120 MinHash values, cut into 30 bands of 4 rows (theoretical threshold 0.43).

| | Value |
|---|---:|
| Products / possible pairs | 49,688 / 1,234,423,828 |
| LSH candidate pairs | 1,168,236 (0.09 % of all pairs) |
| Verified similar pairs (word Jaccard ≥ 0.5) | 153,262 |
| Recall on a 3,000-product sample checked by brute force | 91.2 % |
| Time | 0.7 s MinHash, 28.9 s banding, 9.7 s verification |

The measured S-curve follows the theory 1 − (1 − s⁴)³⁰: 1.5 % of the pairs with similarity 0.1–0.2 become candidates (theory 1.5 %), 35.4 % at 0.3–0.4 (theory 36.5 %), 98.1 % at 0.5–0.6 (theory 94.4 %), 100 % above 0.6.
**60 % of the top 10 rules by lift, 34 % of the top 100 and 27.6 % of the top 1,000 are substitutes.**

**Count-Min Sketch on the order stream** (notebook 07, `out/streams_week12/`). The 32,434,489 basket lines are replayed in the order of a typical week (day, then hour), with a sketch of 4 rows.

| Width w | Memory | 1,000 most bought products: mean overestimate | All products: mean overestimate | Within the ε·N bound |
|---:|---:|---:|---:|---:|
| 1,024 | 16 KB | 139.7 % | 69,241 % | 100 % |
| 4,096 | 64 KB | 17.0 % | 8,646 % | 100 % |
| 16,384 | 256 KB | 1.1 % | 572 % | 100 % |
| 65,536 | 1 MB | 0.0 % | 0.1 % | 100 % |

The sketch never underestimates (checked on every product). Popular products are almost exact; rare products are heavily overestimated by collisions.

Products alone are only 49,677 keys (exact counting ≈ 388 KB), so the sketch matters most for **pairs**: the stream contains 238,428,378 pair occurrences and 20.6 million distinct pairs of frequent products alone (at least 247 MB to count exactly). Checked on the 56,809 frequent pairs of week 11:

| Width w | Memory | Mean overestimate of frequent pairs |
|---:|---:|---:|
| 262,144 | 4 MB | 101.8 % |
| 1,048,576 | 16 MB | 19.0 % |
| 4,194,304 | 64 MB | 3.0 % |

**Trending products:** one sketch per hour of the day (25 sketches, 6.4 MB). The sketch finds 98.8 % of the exact top-10 trending list, on average over the 24 hours. Morning (8 h): half & half and whole milk (1.2–1.25× more than usual); noon: onions, garlic, parsley; night: spring water.

**New ranking, re-evaluated** (notebook 08, `out/ranking_week12/`). Same protocol as week 11: 124,364 unseen orders, one product hidden per order. New rankings remove substitutes (796 rules, 32 of the top 100 by lift).

| Ranking | hit@5 | hit@10 | Recommendations that are top-100 best-sellers |
|---|---:|---:|---:|
| Best-sellers (baseline) | 5.08 % | 7.38 % | 100 % |
| Confidence (week 11) | 7.44 % | 10.89 % | 83.7 % |
| Lift (week 11) | 3.65 % | 5.41 % | 12.1 % |
| Confidence, lift ≥ 1.5 | 7.07 % | 10.35 % | 84.4 % |
| Confidence, lift ≥ 2 | 6.78 % | 9.77 % | 80.6 % |
| Confidence, lift ≥ 3 | 5.46 % | 7.89 % | 64.3 % |
| Confidence, lift ≥ 4 | 4.94 % | 6.85 % | 44.8 % |
| **Confidence × log(lift)** | **6.79 %** | **10.18 %** | **64.6 %** |

Raising the minimum lift makes the recommendations more specific but less likely to be the missing product; at lift ≥ 4 we fall below the baseline. **Confidence × log(lift)** keeps 93 % of the accuracy of confidence (10.18 % vs 10.89 %) while recommending far fewer best-sellers (64.6 % vs 83.7 %), and at the same popularity it is much more accurate than lift ≥ 3 (10.18 % vs 7.89 %). The agent now uses it.

**Agent v2** (notebook 09, `out/agent_week12/`), model `solar-pro4`, four tools: `search_products` (word similarity), `recommend_for_basket` (PCY 0.01 % rules, confidence × log(lift), substitutes removed), `similar_products` (LSH pairs), `trending_now` (sketch per hour). **7/7 test conversations answered, 16 tool calls, 0 errors**, and Solar picked the right tool each time.

| User asks | Tools called | Answer |
|---|---|---|
| Guacamole (avocados, limes) | search ×2 → recommend | Cilantro (lift 5.8–6.3), lemon |
| Spaghetti and marinara | search ×2 → recommend | Grated parmesan, penne, tomato-basil sauce (week 11: milk, lemon) |
| Tacos (ground beef, seasoning) | search ×2 → recommend | Chicken, avocado, ground turkey (week 11: milk, bananas) |
| « J'ai des oeufs et du pain » | search "eggs", "bread" → recommend | Answers in French (week 11: found nothing) |
| No more Almond Milk Strawberry Yogurt | similar_products | Other almond milk yogurts (LSH) |
| What is bought more in the morning? | trending_now(8) | Half & half, whole milk, raspberries |
| Phone charger and laptop | search ×2 → nothing | Says these are not in the grocery data |

## 3. What broke or is blocking us

- **The automatic choice of ranking was wrong.** Notebook 08 first picked "confidence, lift ≥ 4" (the most specific ranking), which loses to best-sellers. We changed the rule: a ranking must beat the baseline first. It now picks confidence × log(lift).
- **Character shingles missed substitutes.** With 4-letter shingles, "Almond Milk Blueberry Yogurt" and "Almond Milk Peach Yogurt" had a Jaccard of 0.39 and were not found; with words as shingles they reach 0.60.
- **Some similar pairs are false friends:** "Organic Pear Nectar" ↔ "Organic Bartlett Pears" share words without being substitutes. Word similarity does not know what a product is.
- **The Count-Min Sketch is useless for rare products** (572 % mean overestimate at 256 KB) and, for single products, exact counting is cheap (388 KB). Its real value is for pairs.
- **Trends are weak:** at most 1.25–1.4× more than usual, because we only keep products in at least 0.2 % of the lines of an hour, and staples are bought at every hour.
- **Solar misread numbers:** it said "50.8 % of morning orders" for a share of 0.5 % of the lines. We changed the tool output to "times more than usual" and "lines out of 1,000"; this fix was applied after the test run. In French it also translated "Organic Raspberries" as "fraises" and listed one product twice.
- **Bananas still appear** in some recommendations (lift ≈ 1.8): the price of the ranking that wins on hit-rate.

## 4. What we will do next week

- Re-run the agent conversations with the fixed trends tool, and filter out recommendations with a low lift in the agent only.
- Clustering (MMDS ch. 7): group the orders or users by their baskets, to recommend per customer type.
- Lower the trend threshold to find more specific products per hour (for example at night).
- Prepare the final presentation and a live demo of the agent.

## 5. Who did what

| Member | This week |
|---|---|
| Alexandre GRIMOND | MinHash/LSH on the 49,688 product names, S-curve against theory, substitute detection (notebook 06) |
| Victor DUMUR | Order stream and Count-Min Sketch on products and pairs, trending products by hour (notebook 07) |
| Merin SALLAMI | New rankings and lift-threshold sweep, re-evaluation on 124,364 unseen orders (notebook 08) |
| Arthur COMET | Agent v2 with four tools on three methods, French fix, test conversations (notebook 09), this report |
