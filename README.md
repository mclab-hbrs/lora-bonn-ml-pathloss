# LoRa Bonn ML Pathloss

Companion code and data for a systematic study of how machine-learning models
(KNN, Random Forest) predict LoRa path loss around Bonn, Germany, benchmarked
against classical propagation models and analyzed for how prediction error scales
with training-set size.

Accompanies the paper *"A Systematic Sample Size Analysis of ML-Based Path Loss
Prediction for LPWAN."* This repository lets you reproduce every figure and table
in the paper from the bundled prepared dataset and the two exact experiment run
directories.

The study predicts **LoRa path loss** (dB) around Bonn, Germany, comparing
data-driven models (KNN, Random Forest) against classical propagation models and
Signal Server lookup predictions, and characterizes how prediction error scales
with training-set size. A leave-one-gateway-out (LOGO) check quantifies spatial
generalization.

## What's in here

| Path | Contents |
|---|---|
| `src/models/common/` | Shared infrastructure (`ReproducibleSampler`, `MetricsCalculator`) |
| `src/models/pipelines/` | `multi_pipeline_controller` + the four prediction pipelines (KNN, RF, Signal Server, traditional) |
| `src/models/plotting/` | Plotting helpers (`plot_style`, `paul_tol_colors`, `lines`) and the figure notebooks |
| `src/models/experiments/` | Runnable analyses (sample-size, LOGO, per-gateway, hyperparameter) and their notebooks |
| `src/config/paths.py` | Project-root-relative path resolver used by all I/O |
| `src/data/preparation/` | The data-preparation pipeline (`data_preparation_pipeline.ipynb`, `lidar2s.sh`, signal-server script) plus the prepared, DBSCAN-reduced dataset consumed by experiments |
| `src/data/results/` | The two paper run directories (sample-size study + LOGO) |
| `paper_figures/` | The final figure PDFs referenced by the paper (reference outputs) |
| `docs/` | [`DATA.md`](docs/DATA.md) (provenance), [`REPRODUCE.md`](docs/REPRODUCE.md) (per-artifact commands) |

## Install

This is a [uv](https://docs.astral.sh/uv/) project. With uv installed:

```bash
uv sync
```

This creates a `.venv/` and installs the exact locked dependency versions from
`uv.lock`. Python 3.12 is required (`requires-python = ">=3.12"`). Uv will fetch
a suitable interpreter automatically if needed.

## Invocation contract (important)

The experiments, plotting, and data-preparation steps are all Jupyter notebooks.
Open them from the repository root and run the cells top to bottom:

```bash
uv run jupyter lab
```

To run a notebook non-interactively (e.g. to regenerate an output), execute it
in place:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace <path-to-notebook>.ipynb
```

Every notebook starts with a bootstrap cell that walks up to the repository root
(the directory containing `pyproject.toml`) and puts it on `sys.path`, so the
absolute imports (`from src.models…` / `from src.config…`) resolve regardless of
the working directory. `uv run` uses the locked environment automatically.

All data I/O resolves paths via `src/config/paths.py::get_project_root()`, which
finds the repo root by walking up until it sees `pyproject.toml`. Do not move or
rename `pyproject.toml`.

The data-preparation pipeline (steps 1-6) lives in the notebook
`src/data/preparation/data_preparation_pipeline.ipynb`. Open it from the project root
(`uv run jupyter lab`) and run the cells top to bottom. The separate Signal Server
lookup step stays a standalone script run by path with the root on `PYTHONPATH`:
`PYTHONPATH=$(pwd) uv run python src/data/preparation/lora_signal_server_parallel.py`.

## Reproduce the paper

See `docs/REPRODUCE.md` for exact commands. Summary mapping:

| Paper artifact | Generating code | Data |
|---|---|---|
| `tab:rmse` (RMSE across sizes) | values in the CSV, bundled `rmse_table.tex` | sample-size run `sample_size_analysis_results.csv` |
| `fig:rmse_line_plot` top (100-500, 95% envelopes) | `sample_size_scatter_percentile.ipynb` | sample-size run CSVs |
| `fig:rmse_line_plot` bottom (500-48,220) | `sample_size_line_plot.ipynb` | sample-size run CSVs |
| `fig:residual_distribution_heatmap` | `residual_heatmap_analysis.ipynb` | `residuals_*_size_{500,48220}_rep_0.csv` |
| `fig:logo_per_gateway` | `per_gateway_analysis.ipynb` | LOGO run `logo_per_fold.csv` + prepared CSV |
| `tab:logo` (random vs LOGO) | `leave_one_gateway_out_analysis.ipynb` | LOGO run `logo_summary.csv` |
| `fig:features_rf` (RF terrain features) | `gnuplot_profile_analysis.ipynb` | `src/data/gnuplot/{profile,reference}.gp` |
| `fig:experiment` (pipeline overview) | hand-authored diagram, no code | rendered PDF `paper_figures/methods-crop.pdf` |
| Full learning curves (raw) | `sample_size_analysis.ipynb` | prepared CSV → new run dir |
| LOGO run (raw) | `leave_one_gateway_out_analysis.ipynb` | prepared CSV → new run dir |
| Hyperparameter support (k) | `knn_hyperparameter_optimization.ipynb` | prepared CSV |

The three plotting notebooks hardcode
`EXPERIMENT_ID = "sample_size_run"`,
which matches the bundled sample-size run.

## License & data

See `LICENSE` (code, MIT), [`NOTICE.md`](NOTICE.md) (data license + required citation), and
`docs/DATA.md` (data provenance & setup).
