# SmartBasket — Team Frenchies

Introduction to Big Data · Korea University Sejong · 2026-2 team project

**A shopping assistant built on 3.2 million real grocery orders (Instacart), four big-data methods from the course, and an Upstage Solar agent.**
You describe your basket in plain language; Solar calls our tools and recommends what to add, with the reason (confidence and lift). It can also suggest alternatives, tell what sells more at a given hour, and say what kind of shopper your basket looks like. Its recommendations and numbers come from the tools, not from the model.

| Course condition | How it is met |
|---|---|
| Big-data methods from the course | Frequent itemsets with A-Priori and **PCY** (MMDS ch. 6) · **MinHash/LSH** on product names (ch. 3) · **Count-Min Sketch** on the order stream (ch. 4) · **k-means** shopper types (ch. 7) |
| LLM agent | Solar calls five Python tools: `search_products`, `recommend_for_basket`, `similar_products`, `trending_now`, `shopper_type` |
| Model | Upstage Solar (`solar-pro4`) |

## Key results

| | Result |
|---|---|
| PCY vs A-Priori at support 0.01 % | counts **0.7 %** of the pairs A-Priori counts, finds exactly the same 56,809 frequent pairs; 3,679 products covered (×4.8 vs 0.05 %) |
| Recommendations on 124,364 unseen orders | hit@10 **10.18 %** vs 7.38 % for best-sellers (**+38 %**), with only 65 % best-sellers among the suggestions (plain confidence reaches 10.89 %, but 84 % of its suggestions are best-sellers) |
| MinHash/LSH on 49,688 products | compares **0.09 %** of the 1.2 billion pairs, finds 91 % of the similar ones; 60 % of the top-10 rules by lift were substitutes |
| Count-Min Sketch on 32.4 M lines | frequent pairs overestimated by **3 % on average** with 64 MB, instead of at least 247 MB for exact counters; never underestimates |
| k-means on 206,209 customers | **4 shopper types**, our k-means checked against scikit-learn on 40,000 customers; best-sellers per type beat global best-sellers (8.53 % vs 7.38 %) |

## Start here

| You are looking for… | Go to |
|---|---|
| How to run the project | [Reproduce from scratch](#reproduce-from-scratch) |
| The whole project on one page | [`notebooks/12_final_summary.ipynb`](notebooks/12_final_summary.ipynb) and [`out/final/`](out/final/) |
| The final report | [`reports/final_report.md`](reports/final_report.md) |
| A live demo of the assistant | [`notebooks/11_agent_final.ipynb`](notebooks/11_agent_final.ipynb), last cell: `chat("…")` |
| What we did each week | [week 10](reports/week10.md), [week 11](reports/week11.md), [week 12](reports/week12.md), [week 13](reports/week13.md), [week 14](reports/week14.md) |
| Team guide, presentation plan (French) | [`docs/`](docs/) |

## Reproduce from scratch

You need Git, Python 3.10 or newer, 8 GB of RAM and 3 GB of free disk. **No Kaggle account and no Upstage key are needed.** Run every command from the repository root.

**1. Clone and install**

```bash
git clone https://github.com/arthurcomet/smartbasket-frenchies.git
cd smartbasket-frenchies
python3 -m venv .venv
source .venv/bin/activate                  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

**2. Quick check, without the data (about 1 minute)**

```bash
python scripts/run_all.py --check
```

It runs the unit tests, the three agent notebooks (04, 09, 11), the final summary (12), then compares the results in `out/` with the published ones. This step checks that the code and the saved results are consistent; step 4 is the one that recomputes everything from the raw data. It must end with `96 / 96 results match the published ones` and `ALL DONE`.

**3. Download the data (about 200 MB to download, 715 MB on disk)**

```bash
python scripts/get_data.py
```

It downloads the public [Kaggle dataset](https://www.kaggle.com/datasets/psparks/instacart-market-basket-analysis) into `data/`, unpacks the six CSV files and checks the exact size of each one. It must end with `DATA READY`. If the download fails three times, download the dataset by hand from its Kaggle page, then run `python scripts/get_data.py --from path/to/the/downloaded.zip` (a folder with the CSV files also works).

**4. Run the whole project (12 notebooks, 30 minutes to 1 hour)**

```bash
python scripts/run_all.py
```

The notebooks run in order, 01 → 12, and rebuild everything in `out/` from the raw data. The run stops at the first error. At the end, `scripts/verify.py` compares the new results with the published ones and the run must finish with `ALL DONE`.

- Our last run from a fresh clone took 34 minutes on a 2-core, 8 GB machine, with 96 / 96 results identical. Half of it is notebook 02, which repeats each A-Priori run three times to measure its speed. `SB_REPEATS=1 python scripts/run_all.py` gives the same results with one repeat (Windows PowerShell: `$env:SB_REPEATS="1"`, then the command).
- The notebooks are executed in place, so `git status` shows modified notebooks and figures after a run. Timings change; counts and hit rates do not.
- To run only some notebooks, or to continue a run that was interrupted: `python scripts/run_all.py 03 05 12` (give the numbers that are left, in any order).
- In a tool that limits the duration of a command (Claude Code for example), start it in the background: `nohup python scripts/run_all.py > run.log 2>&1 &`, then read `run.log`.

**5. The agent with Solar (optional)**

Without a key, the agent notebooks run in **offline mode**: the five tools really run on our results, and the conversations shown are the ones saved by our last run with Solar (`out/agent_final/transcripts.json`). To talk to Solar yourself, with a key from [console.upstage.ai](https://console.upstage.ai):

```bash
export UPSTAGE_API_KEY=your_key            # Windows PowerShell: $env:UPSTAGE_API_KEY="your_key"
python scripts/run_all.py 11
```

Solar writes its own sentences, so its wording can change between two runs; the products and numbers come from the tools.

**What each notebook needs**

| Notebook | Needs | Writes |
|---|---|---|
| 01 | data | `out/*.png`, `out/evidence_week10.json` |
| 02 | data | a new folder `out/apriori_<date>/` (notebook 05 uses the most recent one) |
| 03, 05, 06, 07, 08, 10 | data, and the rules of notebook 03 | `out/pcy_week11`, `eval_week11`, `lsh_week12`, `streams_week12`, `ranking_week12`, `clusters_week13` |
| 04, 09, 11 | results in `out/`; `UPSTAGE_API_KEY` only to call Solar | `out/agent_*` (only with a key) |
| 12 | results in `out/` | `out/final` |

**In Google Colab**, every notebook also runs alone: put the CSV files in a Google Drive folder `MyDrive/instacart`, and the key in the Secrets panel (`UPSTAGE_API_KEY`, with *Notebook access* on). Never commit a key: this repository is public.

The data is "The Instacart Online Grocery Shopping Dataset 2017", released by Instacart for non-commercial use. It is not redistributed in this repository.

## Notebooks

Run them with the steps above, or open them in Google Colab: *File → Open notebook → GitHub* → `arthurcomet/smartbasket-frenchies`.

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
notebooks/   one notebook per stage (01 → 12)
scripts/     get_data.py (download the data), run_all.py (run the notebooks), verify.py (compare with the
             published results), apriori_experiments.py (reference code of notebook 02)
tests/       unit tests of the A-Priori experiments (python -m unittest discover -s tests)
out/         results of each run: evidence JSON, summaries, rules CSV, figures, agent transcripts
reports/     weekly progress reports and the final report
docs/        team guide and presentation plan (French)
```

## Team

| Member | Role |
|---|---|
| Victor DUMUR (leader) | Data loading, PCY, stream mining, k-means |
| Alexandre GRIMOND | A-Priori on the full dataset, MinHash/LSH, shopper-type profiles |
| Merin SALLAMI | Evaluation, rankings, personalisation, reports |
| Arthur COMET | Solar agent and its tools, integration, final summary |
