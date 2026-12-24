#!/usr/bin/env python3
"""
Check that all lemmas are proven: i.e., that every lemma defined in $THEORY is
proven in some proof "$PROOF_DIR/*.spthy".
"""
import json
import os
import re
import sys
from pathlib import Path

THEORY = os.environ["THEORY"]
PROOF_DIR = os.environ["PROOF_DIR"]

# Each case in a proof is closed with either `qed` or `by <method>`.
CLOSING_STEP = re.compile(r"(?m)^\s*(?:qed|by (\w+))")

# Build a dictionary of all lemmas defined in the theory.  Assume all are unproven.
proved = {lemma: False for lemma in re.findall(r"(?m)^lemma\s+(\w+)", Path(THEORY).read_text())}

# Iterate over the proof files:
for proof in Path(PROOF_DIR).glob("*.spthy"):
    # Iterate over top-level sections:
    for item in re.split(r"(?m)^(?=(?:lemma|rule|restriction|end)\b)", proof.read_text()):
        # Examine each lemma (and ignore everything else):
        if m := re.match(r"lemma\s+(\w+)", item):
            lemma = m[1]
            trace_found = "SOLVED // trace found" in item

            # An "exists-trace" lemma is proven if a trace was found.
            if re.search(r"(?m)^\s*exists-trace\b", item):
                ok = trace_found

            # An "all-traces" lemma is proven if its cases have closing steps,
            # no (counterexample/attack) trace was found, and no case was closed
            # `by sorry`.
            else:
                steps = CLOSING_STEP.findall(item)
                ok = bool(steps) and "sorry" not in steps and not trace_found

            try:
                proved[lemma] |= ok  # once proven, always proven
            except KeyError:
                sys.exit(f"found stale proof for unknown lemma: {lemma}")

print(json.dumps(proved, indent=2, sort_keys=True))
sys.exit(not all(proved.values()))