"""
NetraIntelliX — Stratified Dataset Splitter

Creates and saves a reproducible 80/20 stratified train/validation split
from data/train.csv based on the 'diagnosis' column using pure pandas/numpy.

Outputs:
    - data/train_split.csv (80% stratified, 2,929 samples)
    - data/val_split.csv   (20% stratified, 733 samples)
"""

import os
import numpy as np
import pandas as pd


def create_fixed_split(
    csv_path: str = "data/train.csv",
    output_dir: str = "data",
    seed: int = 42,
    val_ratio: float = 0.2
):
    df = pd.read_csv(csv_path)

    train_dfs = []
    val_dfs = []

    # Stratify by grouping by diagnosis
    for diagnosis_val, group in df.groupby("diagnosis"):
        shuffled = group.sample(frac=1.0, random_state=seed).reset_index(drop=True)
        val_count = int(np.round(len(shuffled) * val_ratio))
        
        val_part = shuffled.iloc[:val_count]
        train_part = shuffled.iloc[val_count:]

        val_dfs.append(val_part)
        train_dfs.append(train_part)

    train_df = pd.concat(train_dfs, axis=0).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    val_df = pd.concat(val_dfs, axis=0).sample(frac=1.0, random_state=seed).reset_index(drop=True)

    train_split_path = os.path.join(output_dir, "train_split.csv")
    val_split_path = os.path.join(output_dir, "val_split.csv")

    train_df.to_csv(train_split_path, index=False)
    val_df.to_csv(val_split_path, index=False)

    print(f"Stratified split successfully generated with seed={seed}:")
    print(f"  - Train set: {len(train_df)} samples -> {train_split_path}")
    print(f"  - Val set:   {len(val_df)} samples -> {val_split_path}")

    print("\nTrain Class Distribution:")
    print(train_df["diagnosis"].value_counts().sort_index())

    print("\nValidation Class Distribution:")
    print(val_df["diagnosis"].value_counts().sort_index())


if __name__ == "__main__":
    create_fixed_split()
