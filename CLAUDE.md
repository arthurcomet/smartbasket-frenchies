# SmartBasket: how to run and check this repository

The README section "Reproduce from scratch" is the reference. Run everything from the repository root, in this order:

1. `python3 -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt`
2. `python scripts/run_all.py --check` (about 1 minute, no data, no key)
3. `python scripts/get_data.py` (from Kaggle into `data/`, 715 MB on disk, no account)
4. `nohup python scripts/run_all.py > run.log 2>&1 &` (30 minutes to 1 hour: run it in the background and read `run.log`)

Success means that `run.log` ends with `ALL DONE`; `python scripts/verify.py` prints the comparison with the published results again.

- If the run was interrupted, continue with the notebooks that are left, for example `python scripts/run_all.py 07 08 09 10 11 12`.
- Each shell command may start a new shell: activate `.venv` again, or call `.venv/bin/python` directly.
- Without `UPSTAGE_API_KEY` the agent notebooks (04, 09, 11) run in offline mode: the tools run, the Solar conversations shown are saved ones.
- Notebooks are executed in place, so `git status` shows them as modified after a run. Timings and figures change, the counts do not.
- `notebooks/02_apriori_experiments.ipynb` is generated from `scripts/apriori_experiments.py` by `scripts/build_experiment_notebook.py`.
