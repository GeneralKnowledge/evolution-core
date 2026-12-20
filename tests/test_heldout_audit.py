"""Final-use limit under concurrency, and tamper evidence in the access log."""

import json
import multiprocessing as mp

from evolution_core.experiments import AccessLog, FinalManifest, Grant, HeldoutAccessError, SeedPlan

MANIFEST = FinalManifest("final-v1", seeds=tuple(range(900, 905)), max_uses_per_candidate=1)


def _try(args):
    log_path, i = args
    plan = SeedPlan(search=range(1, 100), final=MANIFEST)
    g = Grant(f"worker{i}", frozenset({"final"}), "confirm", MANIFEST.digest)
    try:
        plan.seeds("final", g, AccessLog(log_path), candidate="champ")
        return True
    except HeldoutAccessError:
        return False


def test_final_use_is_exclusive_across_processes(tmp_path):
    log = str(tmp_path / "access.jsonl")
    with mp.get_context("fork").Pool(8) as p:
        got = p.map(_try, [(log, i) for i in range(32)])
    assert sum(got) == 1
    recs = AccessLog(log).records()
    assert len(recs) == 1 and recs[0]["candidate"] == "champ"
    assert AccessLog(log).verify() == []


def test_log_edits_are_detected(tmp_path):
    p = str(tmp_path / "access.jsonl")
    log = AccessLog(p)
    for i in range(4):
        log.append({"evaluator": "e", "role": "dev_heldout", "candidate": i, "manifest": None})
    assert log.verify() == []
    lines = open(p).read().splitlines()

    edited = [json.loads(x) for x in lines]
    edited[1]["candidate"] = 99
    open(p, "w").write("\n".join(json.dumps(r, sort_keys=True) for r in edited) + "\n")
    assert any("edited" in x for x in log.verify())

    open(p, "w").write("\n".join(lines[:1] + lines[2:]) + "\n")      # a record deleted
    assert any("chain broken" in x for x in log.verify())
