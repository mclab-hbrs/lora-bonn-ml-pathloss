# Reproducing the paper's figures and tables

This is a uv project. Run `uv sync` once, then prefix commands with `uv run` so
the locked environment is used (no manual activation needed). **Run everything
from the repository root.**

Every reproducible step is a Jupyter notebook. Run them from the repository root
by full path (they live under `src/models/plotting/` or `src/models/experiments/`,
and locate the repo root themselves, so paths resolve regardless of where you
launch):

```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/plotting/<nb>.ipynb
```

The plotting notebooks hardcode `EXPERIMENT_ID = "sample_size_run"`
(the bundled sample-size run) near the top. Set `EXPERIMENT_ID = ""` to fall back
to `src/data/results/last_experiment.txt` instead, i.e. the most recent run you
generated locally (this fallback is a live-experimentation convenience, the file
is not relied upon by the bundled reproduction).

---

## Tables

### `tab:rmse`: RMSE across models and sample sizes
No script needed: the table is a direct formatting of the sample-size run's
`sample_size_analysis_results.csv` (columns `sample_size, model, rmse`). The paper
table selects models RF, k-NN (k=7), k-NN (k=31), LDPL-Bonn, COST-Hata, ITM, and
ITWOM at sizes 100 / 200 / 500 / 4,500 / 15,000 / 48,220. The rendered LaTeX is
bundled next to the CSV as `rmse_table.tex`.

### `tab:logo`: random-pooled vs. leave-one-gateway-out
The numbers come from the LOGO run's `logo_summary.csv` (assembled into LaTeX by
hand in the paper). To regenerate the raw numbers, re-run the LOGO experiment
(see "Raw experiments" below) or inspect the bundled
`src/data/results/logo_run/logo_summary.csv`.

---

## Figures

### `fig:rmse_line_plot` (top: 100-500 with 95% envelopes)
Run the notebook `src/models/plotting/sample_size_scatter_percentile.ipynb`. Headless:
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/plotting/sample_size_scatter_percentile.ipynb
```
Produces `sample_size_analysis_with_95percentile_envelopes_100_500-crop.pdf`.

### `fig:rmse_line_plot` (bottom: 500-48,220)
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/plotting/sample_size_line_plot.ipynb
```
Produces `rmse_500_max-crop.pdf` in the sample-size run directory.

### `fig:residual_distribution_heatmap`
Run `src/models/plotting/residual_heatmap_analysis.ipynb` against the bundled
`residuals_*_size_{500,48220}_rep_0.csv`. Produces
`residual_heatmap_grouped-crop.pdf`.

### `fig:logo_per_gateway`: per-gateway RMSE bar
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/experiments/per_gateway_analysis.ipynb
```
Writes `per_gateway_rmse_bar.pdf` into the LOGO run directory. Compare against
`paper_figures/per_gateway_rmse_bar-crop.pdf`. (The run directory is set by the
`RUN_ID` cell near the top of the notebook.)

### `fig:features_rf`: RF terrain/link-geometry feature illustration
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/plotting/gnuplot_profile_analysis.ipynb
```
Reads `src/data/gnuplot/{profile,reference}.gp` and writes `features_RF.{pdf,svg,png}`
to the repository root (and renders the figure inline in the notebook). The paper
uses the title-cropped version `features_RF_wo_head.pdf`. See `paper_figures/`.

---

## Raw experiments (regenerate run directories from scratch)

These produce **new** run directories under `src/data/results/`.
Their exact numbers differ from the bundled runs because a fresh random seed is
drawn (the seed is logged for reproducibility).

### Full learning-curve sweep (sample-size study)
Run the notebook top to bottom (writes a new run directory named for its seed):
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/experiments/sample_size_analysis.ipynb
```
The `(sample_size, repetitions)` list is defined in the second cell. For a quick
smoke test instead of the long full sweep, edit that cell to a small list such as
`sample_repetition_tuples = [(500, 2)]` before running (or run it interactively
via `uv run jupyter lab`).

### Leave-one-gateway-out
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/experiments/leave_one_gateway_out_analysis.ipynb
```

### KNN hyperparameter support (k = 7 / k = 31)
```bash
uv run jupyter nbconvert --to notebook --execute --inplace src/models/experiments/knn_hyperparameter_optimization.ipynb
```
