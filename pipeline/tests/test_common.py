"""pipeline.common 单元测试（无 PyRosetta 依赖，本仓 .venv 即可跑）。

Run（仓根执行）: .venv/Scripts/python -m pytest pipeline/tests -q
"""
import json

import numpy as np
import pytest

from pipeline import common


def test_cond_probs_norm_and_ordering():
    v = np.array([0.0, 1.0, 2.0, 5.0])
    for kT in common.KT_TIERS:
        p = common.cond_probs(v, kT)
        assert abs(p.sum() - 1.0) < 1e-12
        assert (np.diff(p) < 0).all()          # 能量升 → 概率单调降
    assert common.cond_probs(v, 0.01)[0] > 0.999   # 低温 → argmin 独热


def test_cond_probs_matches_naive_softmax():
    v = np.array([-3.0, -1.0, 2.0, 8.0])
    kT = 0.617
    w = np.exp(-(v - v.min()) / kT)
    np.testing.assert_allclose(common.cond_probs(v, kT), w / w.sum(), rtol=0, atol=1e-15)


def test_shard_roundtrip_bitexact(tmp_path):
    E_self = np.array([0.1, -2.0, 3.3333333333333])
    edges = [(5, np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]))]
    common.save_shard(tmp_path / "000.npz", 0, "N1", E_self, edges)
    back = common.load_shard(tmp_path / "000.npz")
    assert back["i"] == 0 and back["res"] == "N1"
    assert back["E_self"].dtype == np.float64
    np.testing.assert_array_equal(back["E_self"], E_self)      # bit-exact
    j, M = back["edges"][0]
    assert j == 5 and M.dtype == np.float64
    np.testing.assert_array_equal(M, edges[0][1])


def test_manifest_roundtrip(tmp_path):
    payload = {"protein": "t4l", "shards": [{"i": 0, "sha256": "ab" * 32}]}
    common.write_manifest(tmp_path / "manifest.json", payload)
    assert common.load_manifest(tmp_path / "manifest.json") == payload
    assert common.sha256_file(tmp_path / "manifest.json") != ""


def test_v1_golden_samples_pass():
    """硬件 1L2Y 对接跑通的金样例必须过我们的校验（M0.2 的底线）。"""
    assert common.validate_energy_table_json(
        common.REPO / "data" / "energy_table.json",
        library_path=common.REPO / "data" / "library_chis.json") == []
    assert common.validate_library_json(
        common.REPO / "data" / "library_chis.json") == []


def test_validator_catches_breaks(tmp_path):
    T = json.loads((common.REPO / "data" / "energy_table.json").read_text(encoding="utf-8"))
    # ① 砍掉一条 E_int 的行 → 维度不符
    bad = json.loads(json.dumps(T))
    bad["edges"][0]["E_int"] = bad["edges"][0]["E_int"][1:]
    p = tmp_path / "bad1.json"
    p.write_text(json.dumps(bad), encoding="utf-8")
    probs = common.validate_energy_table_json(p)
    assert any("E_int 维度" in s for s in probs)
    # ② 删字段 + 造重复边
    bad2 = json.loads(json.dumps(T))
    del bad2["edges"][3]["type"]
    bad2["edges"].append(dict(bad2["edges"][4]))
    p2 = tmp_path / "bad2.json"
    p2.write_text(json.dumps(bad2), encoding="utf-8")
    probs2 = common.validate_energy_table_json(p2)
    assert any("缺字段 type" in s for s in probs2)
    assert any("重复边" in s for s in probs2)
    # ③ library 向量长度不一
    L = json.loads((common.REPO / "data" / "library_chis.json").read_text(encoding="utf-8"))
    L["residues"][0]["rotamer_chis"][0].append(99.0)
    p3 = tmp_path / "bad3.json"
    p3.write_text(json.dumps(L), encoding="utf-8")
    assert any("长度不一" in s for s in common.validate_library_json(p3))


def test_protein_dir_registry(tmp_path, monkeypatch):
    assert common.protein_dir("t4l").name == "t4l"
    with pytest.raises(KeyError):
        common.protein_dir("gb1")            # Phase 2 注册前应报错而非静默
    monkeypatch.setattr(common, "PROTEINS_DIR", tmp_path)  # 目录不存在 → 报错
    with pytest.raises(FileNotFoundError):
        common.protein_dir("1l2y")


def test_circ_dist_folding():
    assert common.circ_dist(10, 190, fold=False) == 180.0
    assert common.circ_dist(10, 190, fold=True) == 0.0    # +180 二重对称
    assert abs(common.circ_dist(-60, -70, fold=False) - 10.0) < 1e-12
