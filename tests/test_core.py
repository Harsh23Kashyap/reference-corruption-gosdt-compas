import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import core  # noqa: E402
import runner  # noqa: E402


class _Leaf:
    pass


class _Node:
    def __init__(self, left, right):
        self.left_child, self.right_child = left, right


def test_tree_shape_counts_root_only_as_depth_zero():
    assert core.tree_shape(_Leaf()) == (1, 0)
    assert core.tree_shape(_Node(_Node(_Leaf(), _Leaf()), _Leaf())) == (3, 2)


def test_corrupt_flips_only_correct_points_and_the_right_count():
    y = np.array([0, 1] * 50)
    ref = y.copy()
    ref[:10] = 1 - ref[:10]
    out = core.corrupt(ref, y, 0.25, seed=3)
    changed = np.flatnonzero(out != ref)
    assert changed.size == round(0.25 * 90)
    assert np.all(ref[changed] == y[changed])
    assert np.array_equal(core.corrupt(ref, y, 0.0, seed=3), ref)
    small = np.flatnonzero(core.corrupt(ref, y, 0.1, seed=3) != ref)
    assert set(small) <= set(changed)


def test_objective_and_theorem43_bound():
    assert core.objective(10, 100, 3) == pytest.approx(0.1 + 3 * core.LAMBDA)
    y = np.array([0, 0, 1, 1])
    ref = np.array([0, 1, 1, 1])
    pred_t = np.array([1, 0, 1, 1])
    assert core.theorem43_bound(ref, y, pred_t, 2) == pytest.approx(1 / 4 + 1 / 4 + 2 * core.LAMBDA)


def test_dataset_hash_is_checked(tmp_path):
    bad = tmp_path / "data.csv"
    bad.write_text("a,b\n1,0\n")
    with pytest.raises(RuntimeError):
        core.load(str(bad))


def test_evaluate_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        runner.run(runner.EVALUATE, require_seal=True, pkg=str(tmp_path))


def test_runner_refuses_to_overwrite(tmp_path):
    (tmp_path / "results" / "dev").mkdir(parents=True)
    with pytest.raises(SystemExit, match="overwrite"):
        runner.run(runner.DEV, require_seal=False, pkg=str(tmp_path))
