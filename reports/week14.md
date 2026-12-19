# Team Frenchies — Week 14 Progress Report (final week)

**Project:** SmartBasket – A Solar-Powered Shopping Assistant Built on Frequent Itemset Mining
**Repository:** https://github.com/arthurcomet/smartbasket-frenchies
**Final report:** [`reports/final_report.md`](final_report.md)
**Team (4):** Victor DUMUR (leader), Alexandre GRIMOND, Arthur COMET, Merin SALLAMI

## 1. What we set out to do this week

Finish the project and prepare the final presentation:
- **Final agent**: add the shopper types of week 13 as a fifth tool, re-test the trends tool fixed after week 12, and let the user ask follow-up questions.
- **Final summary**: one notebook that puts every method and every ranking side by side, without recomputing anything.
- Final report, final README and presentation.

## 2. What we have working

**Final agent** (notebook 11, `out/agent_final/`), model `solar-pro4`, five tools on four methods of the course:

| Tool | Method (MMDS) | Calls in the test |
|---|---|---:|
| `search_products` | word similarity | 18 |
| `recommend_for_basket` | PCY rules, confidence × log(lift), substitutes removed (ch. 6) | 5 |
| `similar_products` | MinHash + LSH (ch. 3) | 2 |
| `trending_now` | Count-Min Sketch per hour (ch. 4) | 2 |
| `shopper_type` | k-means shopper types (ch. 7) | 1 |

**11/11 test conversations answered, 28 tool calls, 0 errors.** Solar chose the right tool every time:

| User asks | Tools called | Answer |
|---|---|---|
| Guacamole (avocados, limes) | search ×2 → recommend | Organic and bunched cilantro (5.8–6.3× more than average), lemon |
| Spaghetti and marinara | search ×2 → recommend | Grated parmesan (5×), penne (17.5×), tomato-basil sauce |
| Tacos (ground beef, seasoning) | search ×2 → recommend | Avocado, sour cream (8.3×), chicken breasts |
| « J'ai des oeufs et du pain » | search ×2 → recommend | Answers in French: raspberries, avocado, lemon |
| No more Almond Milk Strawberry Yogurt | search → similar_products | Five other almond milk yogurts (LSH) |
| What sells more in the morning? | trending_now(8) | Half & half 1.25×, whole milk 1.2×, raspberries; **numbers read correctly** |
| Phone charger and laptop | search ×2 → nothing | "Not in our grocery catalog", invents nothing |
| Soda, sparkling water, chips, paper towels: what shopper am I? | search ×4 → shopper_type | Packaged-produce snackers, **59 % sure, says it is uncertain** (drinks and household 41 %) |
| Stir fry: broccoli, garlic, soy sauce (3 turns, with memory) | recommend → similar_products → trending_now | Yellow onion (5.7×) and spinach; then 5 soy sauce alternatives; then the 8 am trends, remembering the stir fry |

**Final summary** (notebook 12, `out/final/`): reads the saved results of notebooks 02 to 11 from GitHub and needs no data and no key.

| Method | Naive way | Ours | Quality |
|---|---:|---:|---|
| PCY (support 0.01 %) | 20,568,480 pairs counted | 134,431 (0.65 %) | same 56,809 frequent pairs |
| MinHash + LSH | 1,234,423,828 pairs compared | 1,168,236 (0.09 %) | 91.2 % of similar pairs found |
| Count-Min Sketch | ≥ 247 MB (exact pair counts) | 64 MB (26 %) | 3.0 % mean overestimate, never under |
| k-means | — | 39 s for 3 runs on 206,209 users | same inertia as scikit-learn |

The agent's ranking reaches **10.18 % hit@10 against 7.38 % for best-sellers (+38 %)** on 124,364 unseen orders, with only 65 % of its recommendations among the top-100 best-sellers (`final_accuracy.png`).

**Presentation:** 15 slides with speaker notes, and a plan of who presents what (`docs/PRESENTATION.md`), with a live demo of `chat()` in notebook 11.

## 3. What broke or is blocking us

- **Shopper type from a small basket is uncertain.** For soda, sparkling water, tortilla chips and paper towels the agent chose "packaged-produce snackers" at 59 % rather than "drinks and household" (41 %), because "Sparkling Water" and "Organic Tortilla Chips" are boosted in the snackers type. Solar reported the uncertainty, as the tool asks it to. This matches week 13: shopper types explain, they do not predict well.
- **Small wording error:** Solar wrote "lines per 1,000 baskets" where the tool says "lines out of 1,000"; the numbers themselves are right, unlike week 12.
- **Bananas and strawberries still appear** in some recommendations (lift 1.8–2.5): the price of a ranking that wins on hit-rate.

## 4. What we will do next week

Final presentation (week 15): slides, live demo of the agent, questions.

## 5. Who did what

| Member | This week |
|---|---|
| Victor DUMUR | Presentation: data, pipeline, PCY and Count-Min Sketch slides |
| Alexandre GRIMOND | Presentation: A-Priori, LSH and k-means slides; check of the final numbers |
| Merin SALLAMI | Final summary tables (notebook 12), evaluation and lessons slides |
| Arthur COMET | Final agent with five tools and conversation memory (notebook 11), final report, demo |
