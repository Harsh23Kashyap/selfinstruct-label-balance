import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import labels as L  # noqa: E402
import run_extension as R  # noqa: E402


def test_normalize_and_label():
    assert L.binary_label(" Yes.", L.YES_NO) == 1
    assert L.binary_label("NO<|endoftext|>", L.YES_NO) == 0
    assert L.binary_label("No, because it rains.", L.YES_NO) is None
    assert L.binary_label("False", L.TRUE_FALSE) == 0


def test_dev_slice_is_deterministic_and_about_ten_percent():
    keys = [f"task {i}" for i in range(5000)]
    share = sum(L.is_dev(k) for k in keys) / len(keys)
    assert 0.08 < share < 0.12
    assert [L.is_dev(k) for k in keys[:50]] == [L.is_dev(k) for k in keys[:50]]


def test_concordance_all_mixed_tasks():
    c = L.concordance({"a": [1, 0], "b": [0, 1]})
    assert c["observed"] == 0.0 and c["expected"] == pytest.approx(0.5)


def test_classify_outcomes():
    assert R.classify([0.49, 0.52], 0.05) == "balanced within margin"
    assert R.classify([0.60, 0.70], 0.05) == "imbalanced beyond margin"
    assert R.classify([0.44, 0.52], 0.05) == "inconclusive"


def test_within_task_imbalance_fair_expectation():
    w = R.within_task_imbalance({"a": [1, 1, 1]})
    assert w["observed"] == 1.0 and w["expected_if_fair"] == pytest.approx(0.5)


def test_cohort_is_first_keys_in_hash_order():
    tl = {f"k{i}": [1] for i in range(20)}
    picked = R.evaluation_cohort(tl, 5)
    assert list(picked) == sorted(tl, key=R.key_order)[:5]


def test_runner_refuses_without_valid_seal(tmp_path):
    os.makedirs(tmp_path / "results")
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        R.run(str(tmp_path), str(tmp_path / "results" / "extension"))


def test_runner_refuses_to_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "check_seal", lambda pkg: [])
    out = tmp_path / "out"
    out.mkdir()
    (out / "extension.json").write_text("{}")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        R.run(str(tmp_path), str(out))
