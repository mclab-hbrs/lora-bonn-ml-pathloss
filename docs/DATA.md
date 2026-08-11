# Data provenance & setup

## Origin

All measurements derive from the large-scale LoRa campaign in Bonn, Germany
(~330,000 inhabitants), in which GPS+LoRa end devices mounted on garbage trucks
recorded received signal strength from nine gateways over ~230 days. The campaign
was conducted by the MCLab, Hochschule
Bonn-Rhein-Sieg, in cooperation with Fraunhofer FKIE.

One of those nine gateways lies outside the Bonn city boundary and is removed by
the geographic filtering step (step 2 of the preparation pipeline). The bundled
`lora_gateways_in_bonn.csv` therefore contains the **8** gateways within Bonn, and
the leave-one-gateway-out (LOGO) analysis runs 8 folds accordingly.

The upstream repository, the data license, and the required citation are in
[`../NOTICE.md`](../NOTICE.md).

Path loss (dB) is derived from RSSI and the device/gateway link budget in the
preparation pipeline. It is the target variable (`path_loss`) throughout.

## What is bundled vs. what you must obtain

**Bundled (redistributable, see `../NOTICE.md`):**

| File | Purpose |
|---|---|
| `src/data/preparation/lora_data_dbscan_reduced_x_y_pl.csv` | The ML-ready experiment input (DBSCAN-reduced, feature-engineered) |
| `src/data/preparation/signalserver_hash.csv` | Signal Server propagation-model lookup table (ECC33, Cost-Hata, Ericsson, Egli, ITM, ITWOM) used by the SignalServer pipeline. These predictions were **taken directly from the source repository of the original measurement study** (mclab-hbrs/lora-bonn, see `../NOTICE.md`). They are not recomputed here |
| `src/data/preparation/lora_gateways_in_bonn.csv` | Gateway metadata used by the LOGO analysis |

**Not bundled (obtain / regenerate):**

- **Raw terrain**: ~1.3 GB DTM TIFFs and ~18 GB LiDAR LAZ. Re-download with
  `src/data/terrain/dtm_downloading.py` and `lidar_downloader.py` using the
  file manifests `dtm_tif_files_bonn.txt` / `lidar_laz_files_bonn.txt`.
- **Raw measurement records**: fetch with
  `src/data/measurements/measurement_downloader.py`, which downloads `samples.csv`,
  `gateways.csv`, and `signalserver.csv` (the upstream propagation-model predictions)
  into `src/data/measurements/samples/`.
- **Intermediate preparation CSVs**: not shipped. Regenerate by running the
  preparation pipeline below.

## Preparation pipeline

`src/data/preparation/data_preparation_pipeline.ipynb` runs the sequential pipeline
(steps 1-6) that turns raw terrain + measurements into the merged sample/gateway
table. Open it from the project root (`uv run jupyter lab`) and run the cells top to
bottom:

```
Step 1  merge DTM terrain tiles
Step 2  geographic filtering (Bonn)
Step 3  hash enrichment
Step 4  compute path_loss (dB)
Step 5  antenna-height enrichment
Step 6  merge samples with gateways
```

The feature dataset is then assembled and cleaned by two further notebooks in the
same folder: `data_processing.ipynb` (extracts the Signal Server path-analysis
features, computes the 3D `distance_to_gateway`, and trims raw measurement columns)
and `feature_set_preparation.ipynb` (imputes nulls, drops constant columns, and
reduces the dataset with DBSCAN on the sender coordinates to produce the shipped
`lora_data_dbscan_reduced_x_y_pl.csv`).

The terrain path-profile generation is a separate parallelised step kept as a
standalone script, `lora_signal_server_parallel.py` (see below). Run it by path
with the root on `PYTHONPATH`, e.g.
`PYTHONPATH=$(pwd) uv run python src/data/preparation/lora_signal_server_parallel.py`.

### External dependency: Signal Server (terrain features)

The terrain/link-geometry features (obstruction and Fresnel-zone clearance) come
from an external tool-chain that needs the **Signal Server** binary
(https://github.com/Cloud-RF/Signal-Server) plus **PDAL**, **GDAL**, GNU
**parallel** and **moreutils**, none bundled or in `uv.lock`. The flow is:

1. `src/data/terrain/lidar_downloader.py` downloads the LiDAR `.laz` tiles into
   `src/data/terrain/lidar/`.
2. `bash src/data/preparation/lidar2s.sh dsm` converts them (via `pipeline_dsm.json`)
   into DSM ASC tiles in `src/data/terrain/dsm/`.
3. `lora_signal_server_parallel.py` feeds those DSM tiles (`signalserver -lid`) and
   the step-6 `lora_samples_and_gateways.csv` through Signal Server, writing one
   path-profile file per link into `src/data/preparation/sim/`.
4. `data_processing.ipynb` parses `sim/*.txt` into the feature columns.

These features are already baked into the shipped `lora_data_dbscan_reduced_x_y_pl.csv`,
so this whole sub-chain is optional. You only need it to rebuild the feature set
from raw LiDAR, never to reproduce the paper's figures/tables.

Note that this script does **not** produce the classical propagation-model
predictions in `signalserver_hash.csv`. Those (ECC33, Cost-Hata, Ericsson, Egli,
ITM, ITWOM) were taken directly from the source repository of the original
measurement study (mclab-hbrs/lora-bonn, see `../NOTICE.md`): they arrive already
computed in the raw measurement records and are merely split off into
`signalserver_hash.csv` by step 3 (hash enrichment) of the preparation pipeline.

If you only want to reproduce the paper's figures/tables, you do **not** need
Signal Server. The lookup table is bundled.

## The two paper run directories

Both live under `src/data/results/`. The plotting notebooks hardcode the
sample-size run's `EXPERIMENT_ID`, so reproduction does not depend on the mutable
`last_experiment.txt` tracking file (which `ReproducibleSampler` rewrites on each
new run and is only used as a fallback when `EXPERIMENT_ID` is left empty).

### Sample-size run: `sample_size_run/`

Drives `tab:rmse`, both RMSE-vs-size plots, and the residual heatmap. Key files:

- `sample_size_analysis_results.csv`: per-size aggregated metrics
- `individual_run_results.csv`: per-repetition metrics
- `residuals_<model>_size_{500,4500,48220}_rep_0.csv`: residuals per model/size
  (the `size_{500,48220}_rep_0` set feeds the heatmap)
- `experiment_summary.txt`, `experiment_info.json`: run metadata (seed, config)

The large per-run `train_data_*` / `test_data_*` dumps are intentionally omitted
(no figure needs them).

### LOGO run: `logo_run/`

Drives `tab:logo` and `fig:logo_per_gateway`. Key files:

- `logo_per_fold.csv`: per-gateway held-out fold metrics
- `logo_summary.csv`: random-pooled vs. LOGO summary
- `per_gateway_summary.csv`, `per_gateway_rmse_bar.{pdf,png}`

## Reproducibility model

Randomness is owned by `src/models/common/ReproducibleSampler.py`: on construction it
draws a 128-bit seed, seeds a NumPy generator, and creates a run directory named
for that seed, `src/data/results/<seed>/` (the run timestamp is recorded inside
`experiment_info.json`). Every split, sample, and output goes through it, so a run
is reproducible from its logged seed. Each run directory is a self-contained
experiment artifact.

The two bundled runs (`sample_size_run/`, `logo_run/`) were given readable names
in place of their raw seed directory names. Each one's original 128-bit seed is
still recorded in its `experiment_info.json`.
