# SmartBasket — Team Frenchies

Introduction to Big Data · Korea University Sejong · 2026-2 team project

**A shopping assistant built on 3.2 million real grocery orders (Instacart), four big-data methods from the course, and an Upstage Solar agent.**
You describe your basket in plain language; Solar calls our tools and recommends what to add, with the reason (confidence and lift). It can also suggest alternatives, tell what sells more at a given hour, and say what kind of shopper your basket looks like. It only uses products and numbers returned by the tools.

| Course condition | How it is met |
|---|---|
| Big-data methods from the course | Frequent itemsets with A-Priori and **PCY** (MMDS ch. 6) · **MinHash/LSH** on product names (ch. 3) · **Count-Min Sketch** on the order stream (ch. 4) · **k-means** shopper types (ch. 7) |
| LLM agent | Solar calls five Python tools: `search_products`, `recommend_for_basket`, `similar_products`, `trending_now`, `shopper_type` |
| Model | Upstage Solar (`solar-pro4`) |

## Key results

| | Result |
|---|---|
| PCY vs A-Priori at support 0.01 % | counts **0.7 %** of the pairs A-Priori counts, finds exactly the same 56,809 frequent pairs; 3,679 products covered (×4.8 vs 0.05 %) |
| Recommendations on 124,364 unseen orders | hit@10 **10.18 %** vs 7.38 % for best-sellers (**+38 %**), with only 65 % best-sellers among the suggestions |
| MinHash/LSH on 49,688 products | compares **0.09 %** of the 1.2 billion pairs, finds 91 % of the similar ones; 60 % of the top-10 rules by lift were substitutes |
| Count-Min Sketch on 32.4 M lines | frequent pairs within **3 %** with 64 MB instead of ~247 MB; never underestimates |
| k-means on 206,209 customers | **4 shopper types**, same result as scikit-learn; best-sellers per type beat global best-sellers (8.53 % vs 7.38 %) |

## Start here

| You are looking for… | Go to |
|---|---|
| The whole project on one page | [`notebooks/12_final_summary.ipynb`](notebooks/12_final_summary.ipynb) and [`out/final/`](out/final/) |
| The final report | [`reports/final_report.md`](reports/final_report.md) |
| A live demo of the assistant | [`notebooks/11_agent_final.ipynb`](notebooks/11_agent_final.ipynb), last cell: `chat("…")` |
| What we did each week | [week 10](reports/week10.md), [week 11](reports/week11.md), [week 12](reports/week12.md), [week 13](reports/week13.md), [week 14](reports/week14.md) |
| Team guide, presentation plan (French) | [`docs/`](docs/) |

## Notebooks

Run them in Google Colab: *File → Open notebook → GitHub* → `arthurcomet/smartbasket-frenchies`.

| Notebook | Stage | Week |
|---|---|---|
| [`01_data.ipynb`](notebooks/01_data.ipynb) | Load and describe the data, first A-Priori on 50,000 orders | 10 |
| [`02_apriori_experiments.ipynb`](notebooks/02_apriori_experiments.ipynb) | A-Priori on all 3.2 M orders: 10 configurations × 3 repeats, time and memory | 11 |
| [`03_pcy.ipynb`](notebooks/03_pcy.ipynb) | PCY vs A-Priori at lower supports: pass-2 counters and memory, same frequent pairs | 11 |
| [`04_agent.ipynb`](notebooks/04_agent.ipynb) | First Upstage Solar agent with two tools on the rules | 11 |
| [`05_evaluation.ipynb`](notebooks/05_evaluation.ipynb) | Hit-rate of our rules vs a best-sellers baseline on unseen orders | 11 |
| [`06_lsh.ipynb`](notebooks/06_lsh.ipynb) | MinHash/LSH on 49,688 product names: similar products, S-curve, substitutes among the rules | 12 |
| [`07_streams.ipynb`](notebooks/07_streams.ipynb) | Orders replayed as a stream: Count-Min Sketch on products and pairs, trending products by hour | 12 |
| [`08_ranking.ipynb`](notebooks/08_ranking.ipynb) | Rule rankings (lift thresholds, confidence × log(lift)) vs best-sellers | 12 |
| [`09_agent_v2.ipynb`](notebooks/09_agent_v2.ipynb) | Solar agent with four tools built on rules, LSH and the stream sketch | 12 |
| [`10_clustering.ipynb`](notebooks/10_clustering.ipynb) | k-means on 206k users × 134 aisles: shopper types, personalised ranking | 13 |
| [`11_agent_final.ipynb`](notebooks/11_agent_final.ipynb) | **Final agent**: five tools on four methods, conversation memory, live demo | 14 |
| [`12_final_summary.ipynb`](notebooks/12_final_summary.ipynb) | **Final summary**: every method against the naive way, every ranking on the same test (no data or key needed) | 14 |

## Repository

```
notebooks/   one Colab notebook per stage (01 → 12)
scripts/     reference code of the notebook 02 experiments
tests/       unit tests of the A-Priori experiments (python -m unittest discover -s tests)
out/         results of each run: evidence JSON, summaries, rules CSV, figures, agent transcripts
reports/     weekly progress reports and the final report
docs/        team guide and presentation plan (French)
```

## Data and keys

Data: [Instacart Market Basket Analysis](https://www.kaggle.com/datasets/psparks/instacart-market-basket-analysis) (Kaggle). It is never committed. The notebooks read it from a Google Drive folder `instacart`, or download it from Kaggle with a Colab secret `KAGGLE_API_TOKEN`.

The agent needs a Colab secret `UPSTAGE_API_KEY`. **Never commit a key: this repository is public.**

## Team

| Member | Role |
|---|---|
| Victor DUMUR (leader) | Data loading, PCY, stream mining, k-means |
| Alexandre GRIMOND | A-Priori on the full dataset, MinHash/LSH, shopper-type profiles |
| Merin SALLAMI | Evaluation, rankings, personalisation, reports |
| Arthur COMET | Solar agent and its tools, integration, final summary |
