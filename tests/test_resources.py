"""Optional resources work on a machine without a GPU or a temperature sensor."""

import json
import sys

from evolution_core.resources import bench, sysmon


def test_machine_without_gpu():
    m = sysmon.machine()
    assert m["cpus"] >= 1 and m["mem_mb"] > 0


def test_bench_batch():
    spec = {"cmd": [sys.executable, "-c", "import json;print(json.dumps({{'units': 5, 'sec': 0.01}}))"], "unit": "items"}
    res, makespan, mon = bench.run_batch([("w", spec, 0, 1), ("w", spec, 1, 2)])
    s = bench.summarise(res, makespan, ["w"])["w"]
    assert s["units"] == 10 and s["failed"] == 0
    assert "cpu_busy_pct" in mon
