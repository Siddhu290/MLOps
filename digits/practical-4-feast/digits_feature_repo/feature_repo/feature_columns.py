# feature_columns.py
"""
Column lists shared by features.py and the retrieval scripts.
Kept separate so that only features.py defines Feast objects.
"""
# 8x8 image = 64 pixel columns: pixel_0_0 ... pixel_7_7 (values 0-16)
RAW_COLS = [f"pixel_{r}_{c}" for r in range(8) for c in range(8)]

ENGINEERED_COLS = ["total_ink", "active_pixels", "top_bottom_ink_ratio", "ink_bin"]
