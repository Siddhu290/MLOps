# Feature Store Analysis — mlops-digits-classifier

## Setup
Feast 0.68.0, local provider, SQLite online store, Parquet offline source
(`data/digits_features.parquet`, 1797 rows), entity `sample_id` (INT64).

| Object | Name |
|---|---|
| Entity | `sample_id` |
| Feature view 1 | `digits_measurements` (64 original pixel intensities) |
| Feature view 2 | `digits_engineered_features` ("total_ink", "active_pixels", "top_bottom_ink_ratio", "ink_bin") |
| Feature service | `digits_feature_service` (both views, 68 features) |

`feast apply` created 1 entity, 2 feature views, 1 feature service and 2 SQLite tables;
`feast materialize-incremental` loaded both views into the online store.

## Results from this run
| Script | Result |
|---|---|
| `get_online_features.py` | 68 features for sample_id 0, 1, 2; `Any None values? False` |
| `get_historical_features.py` | 5 rows, shape (5, 70), joined as of each event timestamp |
| `reuse_features_for_clustering.py` | KMeans on all 1797 samples → 10 clusters, sizes 215 / 189 / 121 / 144 / 279 / 215 / 131 / 152 / 158 / 193 |

## Observed benefits
- **No training-serving skew:** the same feature definitions were served online
  (`get_online_features.py`) and offline (`get_historical_features.py`) with identical values
  (e.g. sample 0 `top_bottom_ink_ratio` = 1.145985 in both).
- **Reusability:** `reuse_features_for_clustering.py` trained a KMeans model on the
  same registered features with zero re-implementation.
- **Point-in-time correctness:** historical retrieval joins features "as of" each
  entity's event timestamp, preventing future-data leakage.
- **Centralised governance:** `features.py` is the single source of truth for all
  consuming models.
