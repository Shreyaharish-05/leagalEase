"""Module 5: evaluation. Run:  python evaluate.py eval_sample.json
JSON format: [{"document": "...", "reference_summary": "...",
               "qa": [{"q": "...", "a": "..."}]}]"""
import json
import re
import sys

from rouge_score import rouge_scorer

from rag import DocQA
from summarize import readability, simplify_summary


def token_f1(pred: str, gold: str) -> float:
    p, g = re.findall(r"\w+", pred.lower()), re.findall(r"\w+", gold.lower())
    common = {w: min(p.count(w), g.count(w)) for w in set(p)}
    same = sum(common.values())
    if not same:
        return 0.0
    pr, rc = same / len(p), same / len(g)
    return 2 * pr * rc / (pr + rc)


def main(path):
    data = json.load(open(path, encoding="utf-8"))
    sc = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
    rows = []
    for d in data:
        summ, _ = simplify_summary(d["document"])
        r = sc.score(d["reference_summary"], summ)
        qa = DocQA(d["document"])
        f1s = [token_f1(qa.answer(x["q"])[0], x["a"]) for x in d.get("qa", [])]
        rows.append({
            "R1": r["rouge1"].fmeasure, "R2": r["rouge2"].fmeasure, "RL": r["rougeL"].fmeasure,
            "FRE_before": readability(d["document"]), "FRE_after": readability(summ),
            "QA_F1": sum(f1s) / len(f1s) if f1s else float("nan"),
        })
    print(f"{'doc':<4}" + "".join(f"{k:>12}" for k in rows[0]))
    for i, row in enumerate(rows, 1):
        print(f"{i:<4}" + "".join(f"{v:12.3f}" for v in row.values()))
    print("MEAN" + "".join(f"{sum(r[k] for r in rows)/len(rows):12.3f}" for k in rows[0]))


if __name__ == "__main__":
    main(sys.argv[1])
