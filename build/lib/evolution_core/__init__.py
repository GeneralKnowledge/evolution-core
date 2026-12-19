"""evolution-core: parts for evolutionary experiments that a lab calls.

It never owns a training loop. Subpackages:
  evaluation    matched blocks, lab-supplied estimators, generic reference estimators
  promotion     rules over Estimates (lower bound, non-inferiority, named strata)
  experiments   run manifests, dataset registry, held-out roles/grants/manifests/audit
  hall_of_fame  grow-only Hall of Fame
  populations   optional: candidate store + successive-elimination funnel, NSGA-II
  resources     optional: machine sampling, thermal guard, concurrency benchmark
                (never imported by this package)
"""

__version__ = "0.1.0"
