"""Repeat the struggling case with alternative stress penalties."""
import csv
from datetime import timedelta
from demo import CASES, config
from decision import evaluate


def experiment():
    cfg = config(*CASES[0][1:])
    for weight in (24, 32, 35, 48):
        _, _, rows = evaluate(cfg["concepts"], cfg["stress"], timedelta(days=1),
                              stress_penalty=weight)
        best = max(rows, key=lambda row: row["utility"])
        for row in rows:
            yield dict(weight=weight, **row, selected=row == best)


if __name__ == "__main__":
    rows = list(experiment())
    with open("results/sensitivity.csv", "w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        if row["selected"]:
            print(f"Stress penalty {row['weight']:2}: {row['action']} ({row['utility']:.3f})")
