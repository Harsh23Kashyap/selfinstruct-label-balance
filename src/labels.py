"""Shared data loading, slice assignment and binary-label extraction."""
import hashlib
import json
import os
import random

CACHE_REPO = os.environ.get(
    "SELFINSTRUCT_REPO",
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "repos", "self-instruct-0b26cca"),
)
SI_FILE = "data/gpt3_generations/batch_221203/all_instances_82K.jsonl"
SEED_FILE = "data/seed_tasks.jsonl"
SN_FILE = "data/finetuning/superni_50k/superni_training_set_50k.jsonl"

INPUT_SHA256 = {
    SI_FILE: "d9223a1ce9efb36566100a03d569252becab4592e79c12f07d7e1627d174d75a",
    SEED_FILE: "7779004fa198fdf27cf70a159363879d8a26c53329e11b436af17b3941875f48",
}

YES_NO = {"yes": 1, "no": 0}
TRUE_FALSE = {"true": 1, "false": 0}


def path(rel):
    return os.path.join(CACHE_REPO, rel)


def read_jsonl(rel):
    with open(path(rel), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def is_dev(task_key):
    """Development slice: tasks whose key hashes to 0 mod 10. The other 90% are the evaluation cohort."""
    return int(hashlib.sha256(task_key.encode("utf-8")).hexdigest()[:8], 16) % 10 == 0


def normalize(text):
    t = text.strip().lower()
    t = t.removesuffix("<|endoftext|>").strip()
    return t.strip(" \t\n\"'.!")


def binary_label(output, vocab):
    return vocab.get(normalize(output))


def self_instruct_tasks():
    """instruction -> list of outputs."""
    tasks = {}
    for row in read_jsonl(SI_FILE):
        tasks.setdefault(row["instruction"], []).append(row["output"])
    return tasks


def superni_tasks():
    """task definition (prompt text before the first Input block) -> list of completions."""
    tasks = {}
    for row in read_jsonl(SN_FILE):
        key = row["prompt"].split("\n\nInput:", 1)[0]
        tasks.setdefault(key, []).append(row["completion"])
    return tasks


def labelled(tasks, vocab, cohort):
    """Per task, the list of 0/1 labels for outputs in vocab; tasks with none are dropped."""
    out = {}
    for key, outputs in tasks.items():
        if (cohort == "dev") != is_dev(key):
            continue
        labels = [lab for lab in (binary_label(o, vocab) for o in outputs) if lab is not None]
        if labels:
            out[key] = labels
    return out


def pooled_share(task_labels):
    n = sum(len(v) for v in task_labels.values())
    return (sum(sum(v) for v in task_labels.values()) / n) if n else float("nan"), n


def imbalance(task_labels):
    p, _ = pooled_share(task_labels)
    return abs(p - 0.5)


def cluster_bootstrap_diff(a, b, reps, seed):
    """95% percentile interval of imbalance(a) minus imbalance(b), resampling tasks within each source."""
    rng = random.Random(seed)
    ka, kb = list(a.values()), list(b.values())
    stats = []
    for _ in range(reps):
        ra = [ka[rng.randrange(len(ka))] for _ in ka]
        rb = [kb[rng.randrange(len(kb))] for _ in kb]
        stats.append(_imb(ra) - _imb(rb))
    stats.sort()
    return stats[int(0.025 * reps)], stats[int(0.975 * reps) - 1]


def _imb(groups):
    n = sum(len(g) for g in groups)
    return abs(sum(sum(g) for g in groups) / n - 0.5)


def concordance(task_labels):
    """Observed share of multi-label tasks whose labels are all equal, and the share expected if labels were
    independent draws at the pooled rate."""
    p, _ = pooled_share(task_labels)
    multi = [v for v in task_labels.values() if len(v) >= 2]
    if not multi:
        return {"tasks": 0, "observed": None, "expected": None}
    observed = sum(1 for v in multi if len(set(v)) == 1) / len(multi)
    expected = sum(p ** len(v) + (1 - p) ** len(v) for v in multi) / len(multi)
    return {"tasks": len(multi), "observed": observed, "expected": expected}


def decide(lo, hi, margin):
    if lo > 0:
        return "supported"
    if hi < 0:
        return "reversed"
    if -margin < lo and hi < margin:
        return "tie"
    return "inconclusive"
