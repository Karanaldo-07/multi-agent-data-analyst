"""Evaluate against hand-calculated answers, including model-routed phrases."""

import json
import logging
from pathlib import Path

from agents import analyze
from source import DEMO, parse

CASES = [
    ("Total sales by region", {"West": 620, "South": 540, "East": 960}),
    ("What is the average sales?", {"All": 212}),
    ("count rows by product", {"Desk": 3, "Paper": 4, "Chair": 3}),
    ("median units", {"All": 2}),
    ("sum of sales by product", {"Desk": 900, "Paper": 450, "Chair": 770}),
    ("highest sales", {"All": 420}),
    ("minimum units", {"All": 1}),
    ("sum sales", {"All": 2120}),
    ("total sales by regoin", {"West": 620, "South": 540, "East": 960}),
    ("mean units by region", {"West": 7 / 3, "South": 7 / 3, "East": 13 / 4}),
    ("add up all sales", {"All": 2120}),
    ("middle value of sales", {"All": 195}),
    ("biggest value of sales", {"All": 420}),
    ("combined units", {"All": 27}),
]


def evaluate():
    df = parse(DEMO, "fixture.csv")
    rows = []
    for i, (q, gold) in enumerate(CASES):
        logging.info("Query %d", i + 1)
        try:
            r = analyze(df, q, i >= 10)
            observed = {x["label"]: x["value"] for x in r["rows"]}
            ok = observed.keys() == gold.keys() and all(
                abs(v - gold[k]) < 1e-7 for k, v in observed.items()
            )
            detail = r["interpretation"]
        except ValueError as exc:
            ok = False
            detail = str(exc)
        rows.append(dict(question=q, expected=gold, passed=ok, detail=detail))
    return dict(
        cases=rows,
        passed=sum(x["passed"] for x in rows),
        semantic=sum(x["passed"] for x in rows[10:]),
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    out = evaluate()
    Path("report.json").write_text(json.dumps(out, indent=2))
    print(out)
