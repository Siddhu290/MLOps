# src/pipeline/features.py
"""
Stage 3: Feature Engineering.
Derives new, model-useful features from the raw measurements.
"""
import argparse
import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("features")


def engineer_features(input_path: str, output_path: str) -> pd.DataFrame:
    df = pd.read_csv(input_path)

    # original features: 64 pixel intensities of an 8x8 image
    pixel_cols = [c for c in df.columns if c.startswith("pixel_")]
    top_cols = [c for c in pixel_cols if int(c.split("_")[1]) < 4]      # rows 0-3
    bottom_cols = [c for c in pixel_cols if int(c.split("_")[1]) >= 4]  # rows 4-7

    # creating new features
    df["total_ink"] = df[pixel_cols].sum(axis=1).astype(float)
    df["active_pixels"] = (df[pixel_cols] > 0).sum(axis=1).astype(float)
    df["top_bottom_ink_ratio"] = (
        df[top_cols].sum(axis=1) / df[bottom_cols].sum(axis=1).replace(0, pd.NA)
    )
    df["ink_bin"] = pd.cut(
        df["total_ink"],
        bins=[0, 295, 330, 1100],
        labels=["light", "medium", "heavy"],
    )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Engineered %d features -> %s", df.shape[1], output_path)
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/processed/digits_preprocessed.csv")
    parser.add_argument("--output", default="data/processed/digits_features.csv")
    args = parser.parse_args()
    engineer_features(args.input, args.output)
