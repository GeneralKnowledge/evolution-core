"""The core stays domain-neutral, GPL-free, dependency-free and hardware-optional."""

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "evolution_core")
DOMAIN = re.compile(r"\b(chess|stockfish|nnue|poker|pokerkit|deck|bb/100|mario|neat|retro|rom|elo|pcl)\b", re.I)
HARDWARE = re.compile(r"\b(nvidia|nvidia-smi|cuda|gpu)\b", re.I)


def files():
    for root, _, fs in os.walk(PKG):
        for f in fs:
            if f.endswith(".py"):
                yield os.path.join(root, f)


def test_no_domain_words():
    hits = [f"{os.path.relpath(p, ROOT)}:{i}: {l.strip()}" for p in files()
            for i, l in enumerate(open(p), 1) if DOMAIN.search(l)]
    assert not hits, "\n".join(hits)


def test_hardware_only_in_optional_resources():
    hits = [f"{os.path.relpath(p, ROOT)}:{i}" for p in files() if os.sep + "resources" + os.sep not in p
            for i, l in enumerate(open(p), 1) if HARDWARE.search(l)]
    assert not hits, hits


def test_no_third_party_imports():
    allowed = {"evolution_core", "__future__"}
    std = set(sys.stdlib_module_names)
    bad = []
    for p in files():
        for i, l in enumerate(open(p), 1):
            m = re.match(r"\s*(?:from|import)\s+([A-Za-z_][\w]*)", l)
            if m and not l.lstrip().startswith("from .") and m.group(1) not in std | allowed:
                bad.append(f"{os.path.relpath(p, ROOT)}:{i}: {l.strip()}")
    assert not bad, bad


def test_import_loads_no_optional_parts():
    code = ("import sys, evolution_core, evolution_core.evaluation, evolution_core.promotion, "
            "evolution_core.experiments, evolution_core.hall_of_fame; "
            "bad=[m for m in sys.modules if m.startswith(('evolution_core.resources','evolution_core.populations',"
            "'numpy','torch','chess'))]; assert not bad, bad")
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
