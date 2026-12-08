"""Released-output replay of Table 1 and Figure 4 (development slice) of Self-Instruct."""
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "toolkit"))
import labels as L  # noqa: E402
from prt.integrity import open_new, sha256_file  # noqa: E402
from rouge_score import rouge_scorer  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results", "baseline", "baseline.json")


def table1(rows):
    nonempty = [len(r["input"].split()) for r in rows if r["input"].strip()]
    instructions = list(dict.fromkeys(r["instruction"] for r in rows))
    return {
        "instances": len(rows),
        "unique_instructions": len(instructions),
        "empty_inputs": sum(1 for r in rows if not r["input"].strip()),
        "mean_instruction_words": statistics.fmean(len(i.split()) for i in instructions),
        "mean_nonempty_input_words": statistics.fmean(nonempty),
        "mean_output_words": statistics.fmean(len(r["output"].split()) for r in rows),
    }


def figure4_dev(instructions, seeds):
    scorer = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=False)
    dev = [i for i in instructions if L.is_dev(i)]
    t0 = time.time()
    best = [max(scorer.score(s, i)["rougeL"].fmeasure for s in seeds) for i in dev]
    secs = time.time() - t0
    bins = [0] * 10
    for b in best:
        bins[min(int(b * 10), 9)] += 1
    return {
        "slice_instructions": len(dev),
        "pairs": len(dev) * len(seeds),
        "seconds": round(secs, 1),
        "bins_0.1": bins,
        "modal_bin_lower": bins.index(max(bins)) / 10,
        "share_above_0.7": sum(1 for b in best if b > 0.7) / len(best),
        "median": statistics.median(best),
        "mean": statistics.fmean(best),
    }


def main():
    rows = L.read_jsonl(L.SI_FILE)
    seeds = [t["instruction"] for t in L.read_jsonl(L.SEED_FILE)]
    record = {
        "label": "released-output replay",
        "inputs": {rel: sha256_file(L.path(rel)) for rel in (L.SI_FILE, L.SEED_FILE)},
        "seed_instructions": len(seeds),
        "table1": table1(rows),
    }
    record["figure4_dev"] = figure4_dev(list(dict.fromkeys(r["instruction"] for r in rows)), seeds)
    with open_new(OUT) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
