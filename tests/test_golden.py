"""Golden equivalence: the extracted code against verbatim copies of the originals
(tests/reference/, commits named in their file names), same inputs, same outputs."""

import importlib.util
import json
import math
import os
import random
import types

import pytest

from evolution_core.evaluation import Block, NormalMeanCI, SignTest, evidence, pair, unmatched
from evolution_core.populations import lab as new_lab
from evolution_core.populations import nsga2 as new_nsga2
from evolution_core.promotion import All, LowerBoundAbove, NoConditionWorse
from evolution_core.resources import thermal as new_thermal

REF = os.path.join(os.path.dirname(__file__), "reference")


def ref(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REF, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --- chess pcl funnel -----------------------------------------------------------------

def pipeline():
    p = types.SimpleNamespace(BUDGETS=[10, 20])

    def screen(lab, c, st, seed, wd):
        return {"bytes": c["genome"]["b"], "err": c["genome"]["e"]}

    def match(lab, c, st, seed, wd):
        return {"bytes": c["genome"]["b"], "elo": -c["genome"]["e"] + (seed or 0) % 3}

    p.STAGES = [
        {"name": "screen", "kind": "screen", "metric": "err", "keep": 3, "need": {"cpu": 1}},
        {"name": "prelim", "kind": "match", "metric": "elo", "higher": True, "keep": 2, "per_population": True,
         "need": {"cpu": 1}, "seeds": [1, 2]},
        {"name": "confirm", "kind": "match", "metric": "elo", "higher": True, "keep": 1, "need": {"cpu": 1},
         "seeds": [900, 901], "heldout": True,
         "gate": lambda m: (m["elo"] > -6, "elo too low")},
    ]
    p.HANDLERS = {"screen": screen, "match": match}
    p.pool = lambda lab, st, c, parts: {"elo": sum(x["elo"] for x in parts) / len(parts), "n": len(parts)}
    return p


def run_lab(mod, path):
    L = mod.Lab(path, pipeline())
    rng = random.Random(5)
    for i in range(14):
        L.add_candidate(rng.choice("AB"), {"b": rng.choice([5, 9, 15, 25]), "e": rng.randint(0, 9), "i": i})
    mod.run(L, {"cpu": 1}, poll=0)
    board = [{k: v for k, v in r.items()} for r in L.leaderboard()]
    hof = [(h["cand"], h["budget"]) for h in L.hall_of_fame()]
    # worker threads interleave candidates differently run to run; each candidate's own
    # history must be identical
    events = {}
    for cid, what in L.q("select cand, what from events order by rowid"):
        events.setdefault(cid, []).append(what)
    return board, hof, events


def test_funnel_identical(tmp_path):
    a = run_lab(ref("pcl_lab_8846ec7"), str(tmp_path / "old.db"))
    b = run_lab(new_lab, str(tmp_path / "new.db"))
    assert a == b
    assert a[1], "the scenario should crown at least one champion"


def test_funnel_without_budgets(tmp_path):
    p = pipeline()
    del p.BUDGETS
    L = new_lab.Lab(str(tmp_path / "nb.db"), p)
    for i in range(6):
        L.add_candidate("A", {"b": 99, "e": i})
    new_lab.run(L, {"cpu": 1}, poll=0)
    assert len(L.hall_of_fame()) == 1          # one cohort, no "larger than every budget"


# --- NSGA-II ----------------------------------------------------------------------------

def nsga_case(mod, tmp_path, tag):
    def rg(rng):
        return {"a": rng.randint(0, 20), "b": rng.randint(0, 20)}

    def mut(g, rng):
        g = dict(g)
        g[rng.choice("ab")] = rng.randint(0, 20)
        return g

    def cx(x, y, rng):
        return {"a": x["a"], "b": y["b"]}

    def ev(g):
        return {"size": g["a"] + g["b"], "err": (20 - g["a"]) ** 2 + (10 - g["b"]) ** 2 / 3}

    log = str(tmp_path / f"{tag}.jsonl")
    pop, allr = mod.run(rg, mut, cx, ev, ["size", "err"], pop=10, generations=6, seed=3, log_path=log)
    return pop, allr, open(log).read()


def test_nsga2_identical(tmp_path):
    assert nsga_case(ref("evolve_8846ec7"), tmp_path, "old") == nsga_case(new_nsga2, tmp_path, "new")


# --- poker statistics and promotion ------------------------------------------------------

def poker_mean_ci(values, z=1.96):
    """poker/evaluation/metrics.py::mean_ci at 2d98d11 (verbatim body)."""
    n = len(values)
    if n == 0:
        return 0.0, 0.0, 0.0
    m = sum(values) / n
    if n == 1:
        return m, m, m
    var = sum((v - m) ** 2 for v in values) / (n - 1)
    half = z * math.sqrt(var / n)
    return m, m - half, m + half


def test_poker_ci_identical():
    rng = random.Random(11)
    for n in (2, 3, 50, 1000):
        a = [rng.gauss(0, 50) for _ in range(n)]
        b = [x + rng.gauss(4, 20) for x in a]
        # poker's paired_diff: per-block (x - y) for slot 0 of match a vs match b
        old = poker_mean_ci([x - y for x, y in zip(b, a)])
        e = NormalMeanCI()(pair([Block(i, v) for i, v in enumerate(a)], [Block(i, v) for i, v in enumerate(b)]))
        assert (e.mean, e.lo, e.hi) == pytest.approx(old, rel=0, abs=1e-9)


def test_poker_promotion_identical():
    old = ref("poker_hall_of_fame_2d98d11")
    rng = random.Random(2)
    tables = ["t1", "t2", "t3"]
    rule = All(LowerBoundAbove(0.0), NoConditionWorse({t: 0.0 for t in tables}))
    seen = set()
    for _ in range(500):
        row = {"diff_ci95": sorted([rng.uniform(-3, 6), rng.uniform(-3, 6)]),
               "tables": {t: {"diff_ci95": sorted([rng.uniform(-8, 6), rng.uniform(-4, 8)])} for t in tables}}
        from evolution_core.evaluation import Estimate
        ev = {"overall": Estimate(0, *row["diff_ci95"], 1, "given")}
        ev.update({f"stratum:{t}": Estimate(0, *row["tables"][t]["diff_ci95"], 1, "given") for t in tables})
        a, b = old.should_promote(row), rule.decide(ev).ok
        assert a == b, row
        seen.add(a)
    assert seen == {True, False}


# --- Mario comparison and thermal guard -------------------------------------------------

def test_mario_compare_identical():
    old = ref("mario_compare_b15eac2")
    rng = random.Random(4)

    def result(shift):
        eps = []
        for split, states in (("seen", ["s1", "s2"]), ("unseen", ["u1", "u2"])):
            for st in states:
                for seed in range(15):
                    if rng.random() < 0.05:
                        eps.append({"state": st, "seed": seed, "split": split, "error": "boom"})
                        continue
                    p = rng.choice([300.0, 500.0, 800.0]) + shift
                    eps.append({"state": st, "seed": seed, "split": split,
                                "components": {"progress": p, "completed": p > 900}})
        return {"episodes": eps}

    a, b = result(0), result(60)
    want = old.compare(a, b)

    def blocks(r, split):
        return [Block((e["state"], e["seed"]), e["components"]["progress"], split)
                for e in r["episodes"] if e.get("split") == split and not e.get("error")]

    for split in ("seen", "unseen"):
        ba, bb = blocks(a, split), blocks(b, split)
        ev = evidence(pair(ba, bb, drop_unmatched=True), SignTest(), strata=False)["overall"]
        w = want[split]
        assert ev.n == w["pairs"]
        assert ev.mean == pytest.approx(w["progress_diff_mean"], abs=1e-12)
        assert (ev.extra["wins"], ev.extra["losses"], ev.extra["ties"]) == (w["wins_b"], w["losses_b"], w["ties"])
        assert ev.p == w["sign_test_p"]
        assert unmatched(ba, bb) == w["unmatched"]


def test_thermal_guard_identical():
    old = ref("mario_budget_b15eac2")
    for seq in ([70, 70, 70], [88, 84, 79, 70], [88, 90, 96], [88] * 400):
        out = []
        for mod in (old, new_thermal):
            it = iter(seq + [60] * 10)
            b = mod.Budget({"max_frames": 10 ** 9}, {"pause_c": 85, "stop_c": 95, "max_pause_minutes": 30},
                           read_temp=lambda: next(it), sleep=lambda s: None)
            try:
                b.before_generation()
                out.append(("ok", b.paused_s, b.max_temp))
            except mod.StopTraining as e:
                out.append(("stop", e.reason, b.max_temp))
        assert out[0] == out[1], (seq, out)
