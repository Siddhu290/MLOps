# src/pipeline/validate.py
"""
Stage 4: Data Validation.
Schema and statistical checks that must pass before data can
flow downstream to training. Raises on failure to hard-stop the pipeline.
"""
import argparse
import logging
import sys

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("validate")

# 8x8 image = 64 pixel columns: pixel_0_0 ... pixel_7_7 (values 0-16)
RAW_COLS = [f"pixel_{r}_{c}" for r in range(8) for c in range(8)]

TARGET_COL = "digit"
ENGINEERED_COLS = ["total_ink", "active_pixels", "top_bottom_ink_ratio", "ink_bin"]
EXPECTED_COLUMNS = set(RAW_COLS) | {TARGET_COL} | set(ENGINEERED_COLS)

VALID_TARGETS = set(range(10))

# every pixel must be between 0 and 16
RANGE_CHECKS = {f"pixel_{r}_{c}": (0, 16) for r in range(8) for c in range(8)}


class DataValidationError(Exception):
    pass


def validate(input_path: str) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    errors = []

    missing_cols = EXPECTED_COLUMNS - set(df.columns)
    if missing_cols:
        errors.append(f"Missing expected columns: {missing_cols}")

    if df.isnull().any().any():
        null_cols = df.columns[df.isnull().any()].tolist()
        errors.append(f"Unexpected null values in columns: {null_cols}")

    invalid_targets = set(df[TARGET_COL].unique()) - VALID_TARGETS
    if invalid_targets:
        errors.append(f"Unexpected {TARGET_COL} values: {invalid_targets}")

    for col, (low, high) in RANGE_CHECKS.items():
        out_of_range = df[(df[col] < low) | (df[col] > high)]
        if not out_of_range.empty:
            errors.append(f"{len(out_of_range)} rows out of expected range for '{col}' ({low}-{high})")

    if errors:
        for e in errors:
            logger.error(e)
        raise DataValidationError(f"Validation failed with {len(errors)} error(s)")

    logger.info("Validation PASSED: %d rows, %d columns, all checks satisfied", len(df), df.shape[1])
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/processed/digits_features.csv")
    args = parser.parse_args()
    try:
        validate(args.input)
    except DataValidationError as e:
        logger.error("Pipeline halted: %s", e)
        sys.exit(1)
