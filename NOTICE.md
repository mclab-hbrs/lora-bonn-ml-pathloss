# NOTICE: Data attribution

The **code** in this repository is licensed under the MIT License (see `LICENSE`).

The **data** bundled and derived here is a separate work under a separate license,
described below.

## Source dataset

The prepared dataset shipped in this repository
(`src/data/preparation/lora_data_dbscan_reduced_x_y_pl.csv` and the associated
Signal Server lookup table) is **derived** from the LoRa measurement campaign
conducted in Bonn, Germany by the MCLab at the
Hochschule Bonn-Rhein-Sieg (University of Applied Sciences), in cooperation with
Fraunhofer FKIE.

- **Upstream repository:** https://github.com/mclab-hbrs/lora-bonn
- **Data provider:** Hochschule Bonn-Rhein-Sieg
- **Data license:** Data licence Germany – attribution – version 2.0
  ("dl-de/by-2-0"), https://www.govdata.de/dl-de/by-2-0

Per clause (3) of the dl-de/by-2-0 license, we note that the bundled CSVs are
**not** the original measurement records: they have been filtered, enriched with
terrain/link-geometry features, path-loss-transformed, and DBSCAN-reduced by the
preparation pipeline in `src/data/preparation/`. The raw records remain available in
the upstream repository above and are **not** re-published here.

For full provenance, what is bundled, and how to rebuild the dataset, see
[`docs/DATA.md`](docs/DATA.md).

## Required citation

Users of this data must cite the source measurement study:

> M. Rademacher, H. Linka, T. Horstmann, and M. Henze,
> "Path Loss in Urban LoRa Networks: A Large-Scale Measurement Study,"
> *2021 IEEE 94th Vehicular Technology Conference (VTC2021-Fall)*, 2021, pp. 1-6.
> doi: 10.1109/VTC2021-Fall52928.2021.9625531. arXiv: 2109.07768.

```bibtex
@INPROCEEDINGS{Rademacher2021,
  author    = {Rademacher, Michael and Linka, Hendrik and Horstmann, Thorsten and Henze, Martin},
  booktitle = {2021 IEEE 94th Vehicular Technology Conference (VTC2021-Fall)},
  title     = {Path Loss in Urban LoRa Networks: A Large-Scale Measurement Study},
  year      = {2021},
  pages     = {1--6},
  doi       = {10.1109/VTC2021-Fall52928.2021.9625531}
}
```

## Third-party components

- Qualitative color scales in `src/models/plotting/paul_tol_colors.py` follow Paul Tol's
  color-scheme note (https://sronpersonalpages.nl/~pault/).
