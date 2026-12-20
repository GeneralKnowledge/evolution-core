# Provenance

Extracted from GeneralKnowledge/1060 (core extraction RFC, Stage 3). Copies, not moves:
the originals stay in their labs until each lab switches over in its own PR.

| Here | Source | Branch | Commit | PR | Changes |
|---|---|---|---|---|---|
| `evaluation`, `promotion`, `experiments/heldout.py`, `experiments/manifest.py`, `hall_of_fame` | `experiments/cores-rfc/` (Stage 2 prototype) | claude/project-thread-9gebyy | 851651f | 1060#61 | `pair(drop_unmatched=)` and `unmatched()` added for Mario's comparison |
| `populations/lab.py` | `experiments/chesslab/pcl/lab.py` | claude/project-thread-r7kwmj | 8846ec7 | 1060#60 | `BUDGETS` optional, `SIZE_KEY`; job `need` checks every named slot (was cpu/ram_mb/gpu only); docstrings; resume of jobs left running (063ef8b) and `FINAL_SEEDS` reserved (2d17f72) ported |
| `populations/nsga2.py` | `experiments/chesslab/nnuec/evolve.py` | r7kwmj | 8846ec7 | 1060#60 | none |
| `resources/sysmon.py`, `resources/bench.py` | `experiments/chesslab/pcl/sysmon.py`, `pcl/bench.py` | r7kwmj | 8846ec7 | 1060#60 | import path, docstrings |
| `resources/thermal.py` | `mario-evolution-lab/mel/evolution/budget.py` | claude/project-thread-0426l2 | b15eac2 | 1060#54 | docstring |
| (behaviour) `NormalMeanCI` + `All(LowerBoundAbove(0), NoConditionWorse(...))` | `poker/evaluation/metrics.py::mean_ci`, `tournaments/hall_of_fame.py::should_promote`, `tournaments/runner.py::paired_diff` | claude/project-thread-jiim6c | 2d98d11 | 1060#59 | reimplemented; golden tests prove equal results (n >= 2 blocks; for n = 1 poker returns a zero-width interval, the core reports none) |
| (behaviour) `SignTest`, `pair(drop_unmatched=True)` | `mario-evolution-lab/mel/evaluation/compare.py` | 0426l2 | b15eac2 | 1060#54 | reimplemented; golden test proves equal results |

Licences: all sources are the project owner's own code; nothing from Stockfish,
python-chess or any GPL source is included.
