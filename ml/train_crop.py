"""Train the crop recommendation model from data/crop_recommendation.csv.

Run from the project root:  python -m ml.train_crop
"""
from __future__ import annotations

import argparse
from pathlib import Path

from ml.crop_model import DATA_CSV, MODEL_PATH, train


def main() -> None:
    parser = argparse.ArgumentParser(description="Train crop recommendation model")
    parser.add_argument("--csv", type=Path, default=DATA_CSV)
    parser.add_argument("--out", type=Path, default=MODEL_PATH)
    args = parser.parse_args()

    result = train(args.csv, args.out)
    print("Cross-validation accuracy per candidate model:")
    for name, score in sorted(result.scores.items(), key=lambda item: item[1], reverse=True):
        print(f"  {name:<15} {score:.4f}")
    print(f"\nSelected model : {result.best_model}")
    print(f"Holdout accuracy: {result.holdout_accuracy:.4f}")
    print(f"Model saved to  : {args.out}\n")
    print(result.report)


if __name__ == "__main__":
    main()
