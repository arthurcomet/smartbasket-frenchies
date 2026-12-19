"""Run the SmartBasket notebooks from the command line, in order, and stop at the first error.

Usage (from the repository root):
    python scripts/run_all.py --check     # about 1 minute, no data, no key: unit tests, agents (offline), summary
    python scripts/run_all.py             # everything, 01 -> 12, on the Instacart data in data/
    python scripts/run_all.py 03 05 12    # only some notebooks

Each notebook is executed in place (its outputs are saved in the .ipynb) with notebooks/ as working directory,
and reads and writes the results in out/ of this repository. At the end, scripts/verify.py compares the results
with the published ones.
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = sorted((ROOT / "notebooks").glob("[0-9][0-9]_*.ipynb"))
NEEDS_DATA = {"01", "02", "03", "05", "06", "07", "08", "10"}
AGENTS = {"04", "09", "11"}
CHECK = ["04", "09", "11", "12"]      # run without data (and, without UPSTAGE_API_KEY, in offline mode)
REQUIRED = ["orders.csv", "order_products__prior.csv", "order_products__train.csv",
            "products.csv", "aisles.csv", "departments.csv"]


def run_notebook(path):
    started = time.time()
    print(f"\n=== {path.name} ...", flush=True)
    command = [sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute", "--inplace", "--log-level=WARN",
               "--ExecutePreprocessor.timeout=-1", "--ExecutePreprocessor.kernel_name=python3", str(path)]
    if subprocess.run(command, cwd=path.parent).returncode:
        sys.exit(f"FAILED: {path.name} (see the error above)")
    print(f"=== {path.name} OK in {time.time() - started:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("only", nargs="*", help="notebook numbers to run, e.g. 03 05 (default: all)")
    parser.add_argument("--check", action="store_true", help="quick check without data: tests, agents, summary")
    args = parser.parse_args()

    known = {p.name[:2] for p in NOTEBOOKS}
    wanted = set(CHECK if args.check else (args.only or known))
    if wanted - known:
        sys.exit(f"Unknown notebook number: {', '.join(sorted(wanted - known))} (use 01 to 12)")
    todo = [p for p in NOTEBOOKS if p.name[:2] in wanted]

    # the kernel must be this Python, whatever Jupyter kernels are installed on the machine
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")
    os.environ["PYTHONUTF8"] = "1"
    os.environ["JUPYTER_PREFER_ENV_PATH"] = "1"

    if wanted & NEEDS_DATA:
        data = Path(os.environ.get("SB_DATA_DIR") or ROOT / "data").resolve()
        missing = [f for f in REQUIRED if not (data / f).is_file()]
        if missing:
            sys.exit(f"Missing data in {data}: {', '.join(missing)}\n"
                     "Run first:  python scripts/get_data.py\n"
                     "(or, without data:  python scripts/run_all.py --check)")
        os.environ["SB_DATA_DIR"] = str(data)

    started = time.time()
    if args.check or not args.only:
        print("=== unit tests", flush=True)
        if subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=ROOT).returncode:
            sys.exit("FAILED: unit tests")
    if wanted & AGENTS and not os.environ.get("UPSTAGE_API_KEY"):
        print("\nNote: no UPSTAGE_API_KEY, the agent notebooks run in OFFLINE mode (the tools run, the conversations "
              "saved by our last run with Solar are shown, nothing is overwritten).")
    for path in todo:
        run_notebook(path)

    print("\n=== compare with the published results (scripts/verify.py)", flush=True)
    if subprocess.run([sys.executable, str(ROOT / "scripts" / "verify.py")]).returncode:
        sys.exit("FAILED: some results differ from the published ones (see above)")
    print(f"\nALL DONE: {len(todo)} notebook(s) in {(time.time() - started) / 60:.1f} min")


if __name__ == "__main__":
    main()
