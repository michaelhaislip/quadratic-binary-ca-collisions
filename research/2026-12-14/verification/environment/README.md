# Environment

Verification runtime: CPython>=3.10, standard library only, assertions enabled.
Tested exact interpreter: CPython3.13.15 Windows AMD64. No pip packages required.
Fresh desktop runs used a no-pip venv. The independent reader's venv launcher
was blocked by host named-pipe permissions, and its successful copied-package
run used host Python instead. Neither is claimed as a Linux test.

Formal dependencies, where applicable, are independently pinned in
proofs/formal/. No external classification computations are included or rerun.
