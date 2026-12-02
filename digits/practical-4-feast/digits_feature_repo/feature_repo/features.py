# features.py
"""
Feature definitions for the Handwritten Digit feature repository:
entity, data source, feature views (schema + TTL) and a feature service.
"""
from datetime import timedelta

from feast import Entity, FeatureView, Field, FileSource, FeatureService
from feast.types import Float32, String
from feast.value_type import ValueType

from feature_columns import RAW_COLS

ENGINEERED_NUMERIC = ["total_ink", "active_pixels", "top_bottom_ink_ratio"]

# ============================================================
# ENTITY
# ============================================================
sample = Entity(
    name="sample_id",
    join_keys=["sample_id"],
    value_type=ValueType.INT64,
)

# ============================================================
# DATA SOURCE
# ============================================================
digits_source = FileSource(
    name="digits_features_source",
    path="data/digits_features.parquet",
    timestamp_field="event_timestamp",
    created_timestamp_column="created_timestamp",
)

# ============================================================
# FEATURE VIEW 1 - original measurements
# ============================================================
digits_measurements_fv = FeatureView(
    name="digits_measurements",
    entities=[sample],
    ttl=timedelta(days=365),
    schema=[Field(name=col, dtype=Float32) for col in RAW_COLS],
    source=digits_source,
    online=True,
)

# ============================================================
# FEATURE VIEW 2 - engineered features
# ============================================================
digits_engineered_fv = FeatureView(
    name="digits_engineered_features",
    entities=[sample],
    ttl=timedelta(days=365),
    schema=[Field(name=col, dtype=Float32) for col in ENGINEERED_NUMERIC]
    + [Field(name="ink_bin", dtype=String)],
    source=digits_source,
    online=True,
)

# ============================================================
# FEATURE SERVICE
# ============================================================
digits_feature_service = FeatureService(
    name="digits_feature_service",
    features=[digits_measurements_fv, digits_engineered_fv],
)
