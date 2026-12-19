"""Compare the results in out/ with the published ones (scripts/expected_results.json).

Usage: python scripts/verify.py
Every stage is seeded: counts must be identical, hit rates must be within 0.05 point (products with equal scores can be
ordered differently by another pandas version) and the k-means rows within 1 % (0.1 point for hit rates), because its floating point sums depend on the processor.
Timings are never compared. Exit code 0 = everything matches.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"


def load_json(path):
    return json.loads((OUT / path).read_text(encoding="utf-8"))


def load_csv(path):
    with (OUT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def latest_apriori_run():
    """Folder of the latest complete run of notebook 02 (an interrupted run leaves a folder without these files)."""
    runs = [p.parent for p in sorted(OUT.glob("apriori_*/summary.csv"))
            if all((p.parent / f"rules_full_support_{s}.csv").is_file() for s in ("0p05", "0p075"))]
    return runs[-1].name


def collect():
    """The key numbers of every notebook, read from the result files."""
    r = {}
    week10 = load_json("evidence_week10.json")
    for key in ("orders", "basket_lines", "distinct_products_bought", "catalogue_products"):
        r[f"01 data: {key}"] = week10["dataset"][key]
    for key in ("frequent_items", "pair_counters", "frequent_pairs", "rules"):
        r[f"01 A-Priori, 50,000 orders at 0.5 %: {key}"] = week10["apriori_sample"][key]

    run = latest_apriori_run()
    for row in load_csv(f"{run}/summary.csv"):
        if row["stage"] == "full":
            for key in ("frequent_items", "pair_counters", "frequent_pairs", "covered_products"):
                r[f"02 A-Priori, all orders at {float(row['support_pct']):g} %: {key}"] = int(float(row[key] or 0))

    for s in load_json("pcy_week11/evidence_week11_pcy.json")["supports"]:
        pct = s["support_pct"]
        r[f"03 PCY at {pct} %: frequent pairs"] = s["frequent_pairs"]
        r[f"03 PCY at {pct} %: pairs counted by A-Priori"] = s["apriori_counted_pairs"]
        r[f"03 PCY at {pct} %: pairs counted by PCY"] = s["pcy_16777216_candidate_pairs"]
        r[f"03 PCY at {pct} %: same frequent pairs as A-Priori"] = s["pcy_16777216_same_frequent_pairs"]
        r[f"03 PCY at {pct} %: products covered"] = s["covered_products"]

    for row in load_csv("eval_week11/hit_rates.csv"):
        r[f"05 hit@10 %, {row['rules']}, {row['method']}"] = float(row["hit@10_%"])

    lsh = load_json("lsh_week12/evidence_week12_lsh.json")
    for key in ("all_pairs", "candidate_pairs", "similar_pairs", "recall_on_sample_pct", "top_10_by_lift_substitutes_pct"):
        r[f"06 LSH: {key}"] = lsh[key]

    for row in load_csv("streams_week12/cms_error.csv"):
        r[f"07 Count-Min Sketch, products, width {row['width']}: error on top 1,000 (%)"] = float(row["top1000_mean_rel_error_%"])
    for row in load_csv("streams_week12/cms_pairs.csv"):
        r[f"07 Count-Min Sketch, pairs, {row['memory_MB']} MB: error (%)"] = float(row["mean_rel_error_%"])

    for row in load_csv("ranking_week12/ranking_comparison.csv"):
        r[f"08 hit@10 %, {row['method']}"] = float(row["hit@10_%"])

    types = load_json("clusters_week13/evidence_week13_clusters.json")
    r["10 k-means: users"] = types["users"]
    r["10 k-means: shopper types"] = types["k"]
    r["10 k-means: inertia"] = types["inertia"]
    for i, size in enumerate(sorted((c["users_%"] for c in types["clusters"]), reverse=True), 1):
        r[f"10 k-means: share of type {i} (%)"] = size
    for row in load_csv("clusters_week13/personalisation_eval.csv"):
        r[f"10 hit@10 %, {row['method']}"] = float(row["hit@10_%"])

    agent = load_json("agent_final/evidence_final_agent.json")
    r["11 agent: conversations"] = agent["conversations"]
    r["11 agent: answered"] = agent["answered"]
    r["11 agent: errors"] = len(agent["errors"])
    final = load_json("final/evidence_final_summary.json")
    for key in ("pcy_vs_apriori_pairs_counted_pct", "lsh_pairs_compared_pct", "baseline_hit10_pct",
                "agent_ranking_hit10_pct", "agent_ranking_gain_vs_baseline_pct"):
        r[f"12 summary: {key}"] = final[key]
    return r


def same(name, got, expected):
    if name.startswith("10 ") and not isinstance(expected, bool):
        if name.startswith("10 hit@10"):
            return abs(got - expected) <= 0.1                                # points
        return abs(got - expected) <= 0.01 * abs(expected) + 0.15
    if "hit@10" in name or "hit10" in name:
        return abs(got - expected) <= 0.05                                   # points
    if name.startswith("12 summary: agent_ranking_gain"):
        return abs(got - expected) <= 1
    return got == expected


def main():
    got = collect()
    path = ROOT / "scripts" / "expected_results.json"
    if "--write" in sys.argv:                                                # team only: freeze the published results
        path.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("wrote", path)
        return
    expected = json.loads(path.read_text(encoding="utf-8"))
    print(f"results of notebook 02 read from out/{latest_apriori_run()}")
    wrong = 0
    stage = None
    for name, value in expected.items():
        ok = name in got and same(name, got[name], value)
        wrong += not ok
        if name[:2] != stage:
            stage = name[:2]
            print(f"notebook {stage}")
        detail = f"{value}" if ok else f"published {value}, found {got.get(name, 'nothing')}"
        print(f"  {'OK  ' if ok else 'DIFF'} {name[3:]}: {detail}")
    print(f"\n{len(expected) - wrong} / {len(expected)} results match the published ones")
    if wrong:
        sys.exit(1)


if __name__ == "__main__":
    main()
