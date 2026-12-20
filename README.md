# evolution-core

Parts for evolutionary experiments that a lab calls. It never owns a training loop:
each lab keeps its own (a NEAT library, a tournament runner, a successive-elimination
funnel) and takes only the parts it needs. MIT licence, standard library only.

| Package | What | Required? |
|---|---|---|
| `evaluation` | Blocks matched by id across candidates; the lab supplies the estimator; generic `NormalMeanCI`, `BootstrapMeanCI`, `SignTest` | core |
| `promotion` | Rules over Estimates: `LowerBoundAbove`, `NonInferior`, `Significant`, `NoConditionWorse` (named strata and margins, required), `All` | core |
| `experiments` | Run manifests, immutable dataset registry; held-out roles `search`, `dev`, `dev_heldout`, `final` with evaluator `Grant`s, a write-once `FinalManifest` and a hash-chained `AccessLog`; final-use limit enforced under a file lock. Workflow controls, not a security boundary (see `experiments/heldout.py`) | core |
| `hall_of_fame` | Grow-only Hall of Fame; roles are the lab's own strings | core |
| `populations` | `lab.Lab`: candidate store with lineage, resource-aware job queue, successive-elimination funnel; `nsga2` | optional |
| `resources` | `sysmon` (GPU only if present), `thermal` (budget + CPU temperature guard), `bench` (useful worker count) | optional, never imported by the package |

Status: 0.1.0 draft. Golden equivalence holds for the tested cases; for a single
block the poker CI gave a zero-width interval and the core gives none (fails closed).

```bash
pip install "evolution-core @ git+https://github.com/GeneralKnowledge/evolution-core@v0.1.0"
python3 -m pytest -q          # from a checkout
```

## Rules the tests enforce

- No game, engine or lab names in the package; hardware words only in `resources`.
- No third-party imports; importing the package loads neither `populations` nor `resources`.
- Golden equivalence with the code it came from (`tests/reference/`, verbatim copies at the commits in their names): funnel, NSGA-II, poker CI and promotion, Mario comparison and thermal guard.
- Fit tests for one chess, one poker and one Mario case (`tests/fit/`).

Where the code came from: [PROVENANCE.md](PROVENANCE.md).
