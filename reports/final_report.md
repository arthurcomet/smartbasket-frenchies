# SmartBasket — Final Report

**A Solar-powered shopping assistant built on frequent itemsets, similarity search, stream mining and clustering**

Team Frenchies · Introduction to Big Data · Korea University Sejong · Fall 2026
Victor DUMUR (leader), Alexandre GRIMOND, Arthur COMET, Merin SALLAMI
Repository: https://github.com/arthurcomet/smartbasket-frenchies

---

## 1. Problem

A customer of an online grocery shop describes their basket in plain language ("I'm making tacos, I have ground beef and taco seasoning") and asks what to add. Most shops answer with best-sellers, the same for everyone. We wanted recommendations that fit the basket, with a reason the customer can check, and an assistant whose recommendations and numbers come from the data, not from the model.

The project meets the three conditions of the course:

| Condition | How it is met |
|---|---|
| Big-data methods from the course | Frequent itemsets with A-Priori and PCY (MMDS ch. 6), MinHash and LSH (ch. 3), Count-Min Sketch on a stream (ch. 4), k-means (ch. 7) |
| LLM agent | Upstage Solar calls five Python tools built on these methods and answers only with their results |
| Model | Upstage Solar (`solar-pro4`, through the OpenAI-compatible API) |

## 2. Data

Instacart Market Basket Analysis (Kaggle):

| | Count |
|---|---:|
| Prior orders (used to mine) | 3,214,874 |
| Basket lines | 32,434,489 |
| Pairs of products inside the baskets | 238,428,378 |
| Products / aisles | 49,688 / 134 |
| Possible pairs of products | 1,234,423,828 |
| Customers | 206,209 |
| Test orders (train file, never used to mine, 2+ products) | 124,364 |

The work was developed in Google Colab with NumPy and pandas, and also runs on an ordinary computer from a fresh clone (section 8). The data is never committed: `scripts/get_data.py` downloads it from Kaggle.

## 3. Pipeline

| Stage | Method | Output | Notebook | Agent tool |
|---|---|---|---|---|
| 1 | A-Priori, then PCY at support 0.01 % | 113,618 association rules, 3,679 products to recommend | 01, 02, 03 | `recommend_for_basket` |
| 2 | Evaluation on unseen orders, ranking | confidence × log(lift), substitutes removed | 05, 08 | (its ranking) |
| 3 | MinHash + LSH on product names | 153,262 similar pairs | 06 | `similar_products` |
| 4 | Count-Min Sketch on the order stream | counts of products and pairs, trends per hour | 07 | `trending_now` |
| 5 | k-means on users × aisles | 4 shopper types | 10 | `shopper_type` |
| 6 | Upstage Solar with tool calling | the assistant | 04, 09, 11 | — |
| — | Summary of all results | final tables and figures | 12 | — |

## 4. Methods and results

### 4.1 Frequent itemsets: A-Priori and PCY (MMDS ch. 6)

A basket is an order; an item is a product. We first ran A-Priori on a 50,000-order sample (week 10: 164 rules at support 0.5 %), then on all 3.2 M orders with 10 configurations × 3 repeats (notebook 02). At 0.05 % only 763 products (1.5 % of the catalogue) appear in a rule, so pasta or taco baskets got generic answers.

Lowering the support covers more products, but A-Priori's second pass must count every pair of frequent items. **PCY** hashes all 238 M pairs into buckets during pass 1 and, in pass 2, counts only pairs whose bucket is frequent (notebook 03, 16.8 M buckets):

| Support | Products covered | A-Priori pairs counted | PCY candidate pairs | Frequent pairs |
|---:|---:|---:|---:|---:|
| 0.05 % | 763 | 4,538,892 | 7,504 | 5,706 |
| 0.02 % | 1,997 | 12,833,613 | 40,429 | 22,028 |
| **0.01 %** | **3,679** | **20,568,480** | **134,431** | **56,809** |
| 0.005 % | 6,280 | 27,863,403 | 410,935 | 138,486 |

PCY finds exactly the same frequent pairs as A-Priori at every support while counting 0.2–1.5 % of the pairs (0.7 % at 0.01 %). With only 1 M buckets, 13 % of the buckets are frequent and PCY counts 2.9 M pairs: the trade-off between pass-1 and pass-2 memory of MMDS §6.3. The agent uses the 0.01 % rules (support, confidence and lift for each rule A → B).

### 4.2 Evaluation and ranking

Protocol (notebooks 05, 08, 10): in each of the 124,364 test orders, hide one product at random (seed 42) and check whether it comes back in the top 5 / top 10. We also measure the share of recommendations that are top-100 best-sellers, so a method cannot win by recommending bananas to everyone.

| Method | hit@5 | hit@10 | Recs that are best-sellers |
|---|---:|---:|---:|
| Best-sellers (baseline) | 5.08 % | 7.38 % | 100 % |
| A-Priori 0.05 %, rules by confidence | 6.12 % | 8.74 % | — |
| PCY 0.01 %, rules by lift | 3.65 % | 5.41 % | 12.1 % |
| PCY 0.01 %, rules by confidence | 7.44 % | 10.89 % | 83.7 % |
| PCY 0.01 %, confidence, lift ≥ 3 | 5.46 % | 7.89 % | 64.3 % |
| **PCY 0.01 %, confidence × log(lift), no substitutes** | **6.79 %** | **10.18 %** | **64.6 %** |
| Best-sellers of the shopper type (k-means) | 5.73 % | 8.53 % | 95.6 % |
| Confidence × log(lift) × shopper-type boost | 6.78 % | 10.28 % | 63.8 % |

- Lowering the support helps every rule-based method (72.9 % of hidden products can be recommended at 0.01 %, against 46.0 % at 0.05 %).
- Lift alone favours rare, specific products and loses to best-sellers; confidence wins on hit-rate but recommends best-sellers 84 % of the time.
- **Confidence × log(lift)** keeps 93 % of the accuracy of confidence (+38 % over best-sellers) with far fewer best-sellers. It is the agent's ranking (figure `out/final/final_accuracy.png`).

### 4.3 Similar products: MinHash and LSH (MMDS ch. 3)

Each product name is a set of words (shingles = words; 4-letter shingles missed flavour variants). 120 MinHash values per product, 30 bands of 4 rows (threshold ≈ 0.43). Notebook 06:

- 1,168,236 candidate pairs out of 1,234,423,828 (0.09 %), 153,262 verified similar pairs (word Jaccard ≥ 0.5).
- Recall 91.2 % on a 3,000-product sample checked by brute force; the measured S-curve follows 1 − (1 − s⁴)³⁰ (35.4 % vs 36.5 % at s = 0.3–0.4).
- 60 % of the top 10 rules by lift, 34 % of the top 100, were **substitutes** (Almond Milk Blueberry Yogurt → Almond Milk Peach Yogurt). Such pairs are removed from the recommendations (with a word Jaccard that also ignores words like "organic"), and the LSH pairs power the `similar_products` tool.

### 4.4 Stream mining: Count-Min Sketch (MMDS ch. 4)

The 32.4 M basket lines are replayed as a stream in the order of a typical week. A Count-Min Sketch of depth 4 and width w never underestimates and overestimates by at most εN with ε = e/w (notebook 07).

| | Memory | Mean overestimate |
|---|---:|---:|
| Products, top 1,000 | 256 KB | 1.1 % |
| Products, all | 256 KB | 572 % (rare products collide) |
| Frequent pairs | 16 MB | 19.0 % |
| Frequent pairs | 64 MB | 3.0 % |
| Pairs, exact counting (20.6 M distinct pairs of frequent products alone) | ≥ 247 MB | 0 % |

Within the ε·N bound for 100 % of products; never under. One sketch per hour (25 sketches, 6.4 MB) finds 98.8 % of the exact top-10 trending list: half & half and milk in the morning, onions and garlic at noon.

### 4.5 Shopper types: k-means (MMDS ch. 7)

Each customer is a vector of 134 aisle shares (square root, so large aisles do not dominate): 206,209 × 134, 110 MB, small enough for plain k-means. Our NumPy implementation (k-means++ start, Lloyd iterations) gives the same inertia as scikit-learn from the same start (21,850.29 on a 40,000-customer sample). The silhouette is best at k = 2 (0.095), but two groups say little about shoppers; from k = 4 to 10 the best is k = 4 (0.029), which we kept (notebook 10):

| Shopper type | Customers | Bought more than average |
|---|---:|---|
| Family weekly shop | 35.6 % | big varied baskets (221 items); kids' smoothies, Eggo waffles, applesauce pouches |
| Fresh cooks | 36.4 % | fresh herbs ×1.9, fresh vegetables ×1.8 |
| Drinks and household | 19.7 % | soft drinks ×4.1, energy drinks ×4.0, cleaning products ×3.3 |
| Packaged-produce snackers | 8.3 % | packaged produce ×20, nuts, dried fruit, jerky |

Best-sellers per type beat global best-sellers (8.53 % vs 7.38 %), but on top of the rules the type adds only +0.1 point, and guessed from a basket alone (52.9 % agreement with the history) it hurts. The agent therefore uses the type to explain and to suggest what similar shoppers buy, not to re-rank.

### 4.6 The agent (Upstage Solar)

Solar receives the user's message, a system prompt and the description of five tools, and decides which to call; each tool is plain Python on the results above. The loop runs until Solar answers. Rules in the prompt: translate product words to English before searching, only use products and numbers returned by the tools, say so when nothing is found. `chat()` keeps the conversation for follow-up questions.

| Tool | Answers | Built from |
|---|---|---|
| `search_products` | words → exact product names | word Jaccard |
| `recommend_for_basket` | what to add, with confidence and lift | PCY rules, confidence × log(lift), no substitutes |
| `similar_products` | alternatives | LSH pairs |
| `trending_now` | what sells more at an hour | Count-Min Sketch per hour |
| `shopper_type` | which type the basket looks like, what that type buys | k-means boosts |

Final test (`out/agent_final/`): **11/11 conversations answered, 28 tool calls, 0 execution errors**. We read the answers ourselves; there is no automatic score of their quality. Guacamole → cilantro (5.8–6.3× more than average); spaghetti → parmesan, penne, tomato-basil sauce; tacos → avocado, sour cream, chicken; the French request "J'ai des oeufs et du pain" is answered in French; a missing yogurt → five other almond milk yogurts (LSH); "what sells more in the morning" → half & half and milk, with the right numbers but one wrong unit ("lines per 1,000 baskets" instead of lines out of 1,000); soda, sparkling water, chips and paper towels → "packaged-produce snackers, 59 % sure", with the uncertainty stated (a debatable guess: "drinks and household" came second with 41 %); a laptop → "not in our grocery catalog". In a three-turn stir-fry conversation it recommends onion and spinach, then soy sauce alternatives, then the 8 am trends, remembering the context.

## 5. What did not work, and limits

- **Lift alone** recommends unlikely products (5.41 % hit@10, below best-sellers). In week 10 we had chosen lift; the evaluation reversed that choice.
- **The first automatic choice of ranking was wrong** (lift ≥ 4, below the baseline); the selection rule now requires beating the baseline first.
- **Word-based similarity** creates false friends (Organic Pear Nectar ↔ Organic Bartlett Pears).
- **Count-Min Sketch on single products** is unnecessary (exact counting is 388 KB); it pays off on pairs.
- **Hourly trends are weak** (at most 1.25–1.4× more than usual): staples sell at every hour.
- **Customers do not form clear clusters** (silhouette 0.03); shopper types explain more than they predict.
- **The LLM** once turned a 0.5 % share into "50.8 % of orders"; the tool now returns "times more than usual" and "lines out of 1,000".
- **One false sentence of the agent:** asked for a soy sauce alternative, Solar proposed five sauces from the tool, then added that tamari and coconut aminos "aren't in our data" without searching for them. They are in the catalogue. The prompt limits what Solar recommends, but does not prevent a remark of its own.
- **The agent only knows the products that appear in a rule** (3,691 of 49,688): rarer products, such as batteries or saffron, are answered with "not in our data".
- **The ranking was chosen on the test orders** that also give its score: with a dozen rankings and 124,364 orders the bias should be small, but a separate validation set would be cleaner. Plain confidence scores higher (10.89 %); we preferred the ranking with far fewer best-sellers. The test also measures a top 10, while the agent shows 5 products (hit@5: 6.79 % against 5.08 %, +34 %).
- **PCY's saving is in pass 2:** pass 1 needs a 67 MB bucket array, and the megabytes of both algorithms follow the memory model of the textbook.
- **The sketch counts, it does not list:** the frequent pairs we checked come from PCY.
- **The hit-rate** rewards predicting what people buy anyway; a real shop would need an A/B test on added sales. The data is one US service in 2017.

## 6. Conclusion

Four methods of the course turned 3.2 million orders into tools an LLM can use: PCY lightened the second pass of A-Priori (0.7 % of the counting, same pairs), LSH found similar products with 0.09 % of the comparisons, a Count-Min Sketch counted pairs in a quarter of the memory, and k-means gave readable shopper types. On 124,364 unseen orders the agent's ranking finds 38 % more hidden products than best-sellers, and every number the assistant gives comes from a tool result saved in the transcripts.

## 7. Who did what

| Member | Contributions |
|---|---|
| Victor DUMUR | Data loading, PCY vs A-Priori, Count-Min Sketch and trends, user × aisle matrix and k-means |
| Alexandre GRIMOND | A-Priori on the full dataset (10 configurations × 3 repeats, unit tests), MinHash/LSH, choice of k and shopper-type profiles |
| Merin SALLAMI | Evaluation against best-sellers, ranking study, personalisation, weekly reports |
| Arthur COMET | Solar agent and its five tools (notebooks 04, 09, 11), integration, final summary and presentation |

## 8. Reproduce

Follow the README, section *Reproduce from scratch*. In short: `pip install -r requirements.txt`, `python scripts/run_all.py --check` (1 minute, no data, no key), `python scripts/get_data.py` (downloads the data, no account), `python scripts/run_all.py` (the whole project, 01 → 12). The last step compares the new results with the published ones. The agent calls Solar when `UPSTAGE_API_KEY` is set, and shows the saved conversations otherwise.
