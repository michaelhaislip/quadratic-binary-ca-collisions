# Reproduce and interpret the evidence

Run `python verify.py` with Python>=3.10, assertions enabled. Only standard-library
modules are needed. The wrapper uses a new scratch copy for checks and reads
the release manifest before executing code. Frozen certificate expectations
are included. A failed check returns a nonzero status. Runtime is expected
to be seconds for odd-polygon checks and seconds to a few minutes for CA;
measurements in the fresh report supersede these estimates. No new case search.

Scope: 49 targeted certificates, finite affine controls and invalid-certificate control; no formal proof artifact.
Python reproduction does not invoke Lean or certify the mathematical proof.
The universal proof is the conventional argument in paper/manuscript.tex, not inference from these examples.

Fresh Python runs use an isolated no-pip venv and a fresh extraction when
available. This is a clean dependency environment on the existing host, not
a claim of a second operating-system test, independent hardware or human audit.
Do not use Python -O: historical certificate checkers use assertions.
