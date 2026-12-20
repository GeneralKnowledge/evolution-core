"""Use the documented public interfaces the way an external lab would (run from
outside the checkout, against the installed package)."""

import os
import random
import sys
import tempfile

import evolution_core
from evolution_core.evaluation import Block, NormalMeanCI, SignTest, evidence, pair
from evolution_core.experiments import AccessLog, Datasets, FinalManifest, Grant, SeedPlan, capture
from evolution_core.hall_of_fame import HallOfFame
from evolution_core.promotion import All, LowerBoundAbove, NoConditionWorse

assert not os.path.exists(os.path.join(os.getcwd(), "evolution_core")), "run from outside the checkout"
d = tempfile.mkdtemp()
rng = random.Random(1)
a = [Block(i, rng.gauss(0, 1), "s1" if i % 2 else "s2") for i in range(200)]
b = [Block(x.id, x.value + 0.5, x.stratum) for x in a]
ev = evidence(pair(a, b), NormalMeanCI())
assert All(LowerBoundAbove(0), NoConditionWorse({"s1": 0, "s2": 0})).decide(ev).ok
assert SignTest()(pair(a, b)).p < 0.05
final = FinalManifest("f", (900, 901))
final.save(os.path.join(d, "final.json"))
plan = SeedPlan(search=range(1, 10), final=final)
log = AccessLog(os.path.join(d, "a.jsonl"))
plan.seeds("final", Grant("e", frozenset({"final"}), "smoke", final.digest), log, candidate="c")
assert log.verify() == []
HallOfFame(os.path.join(d, "hof.json")).add("c", "champion")
open(os.path.join(d, "data.txt"), "w").write("x")
Datasets(os.path.join(d, "ds.json")).register("data", os.path.join(d, "data.txt"), "search")
capture({"k": 1}, {"search": [1]})
from evolution_core.populations import lab, nsga2  # noqa: E402,F401  optional parts import cleanly
print("evolution-core", evolution_core.__version__, "smoke ok", file=sys.stderr)
