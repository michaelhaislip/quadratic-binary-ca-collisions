> Historical rc1 audit, retained unchanged below. Its creator/license approval status predates the approved preparation directions; see RELEASE_STATUS.md for current status.

# Blind external-reader simulation — 14 December 2026

## Boundary and actual actions

I approached these two release directories without reading the original research, Board, internal discussions, previous audit reports, or project directives. Research evidence was limited to the two supplied release packages. I read their orientation, results, limitations, citation and verification documentation; inspected machine-readable claim metadata, contribution/license statements, manuscript LaTeX and selected verification implementation. I did not independently retrieve references, inspect the rendered PDFs, execute Lean, rebuild PDFs, prove every manuscript step, or establish historical priority. This is an independent AI reader simulation, not human peer review.

I copied both directories to `blind_review/scratch/` and executed their copied `verify.py` files with host CPython 3.13.15, MSC v.1944 AMD64, Windows (`win32`), assertions enabled. Each wrapper checked manifest hashes and ran its programs in further disposable scratch space. Both returned exit 0, PASS and empty stderr. Full fresh captured outputs are `odd-polygon-axis-run.json`, `quadratic-binary-ca-run.json`, and `execution-summary.json` alongside this report. Original package files were not edited.

An attempted `python -m venv --without-pip` environment could be created, but PowerShell invocation of its `Scripts/python.exe` failed before verification with `Access to the path '\\.\pipe\LOCAL\dotnet_…' is denied`. PowerShell's subsequently printed `$LASTEXITCODE=0` was stale and does not mean those attempts succeeded. Host-interpreter execution subsequently passed. Thus these are fresh-copy host runs, not successful isolated-venv runs. There was no installation or network access, second OS, independent machine, or clean external toolchain bootstrap. Captured files were produced by a second host run after initial successful outputs were observed; no package change intervened.


## Quadratic-binary-ca

### Problem and precise claimed contribution

The question is whether a uniform synchronous, one-step, single-track binary cellular automaton on the integer line whose Boolean ANF has exact degree two can be injective. For a displayed finite interval of length `k>=2`, let `P` be the least power of two at least `k`. The theorem constructs two distinct configurations with period dividing `P²` and equal global images; every ring length divisible by `P²` is noninjective, and so is the full-shift map. `k<=P²<4k²`.

The proof combines a periodic direction selected using the `(z+1)` multiplicity of the leading quadratic polynomial, a forced affine recurrence, and an affine fixed-iterate lemma. The latter is credited as classical. The rule-specific refinement has collision period dividing `pT`, with an allowed ring `max(P,pT)` dividing `P²`. The candidate contribution is the arbitrary finite-neighborhood combination and common bound, not the constituent algebra or all specialized obstructions.

The result excludes affine rules, larger alphabets, multiple tracks, nonuniform/alternating updates, second-order systems and higher dimensions. It does not show collision at every ring length, nonsurjectivity, failure of preinjectivity, optimal period or a cryptographic security break.

### Reproduction and proof assessment

The wrapper and both programs passed. The initial wrapper run took about 3.25 seconds. It regenerated 49 targeted certificates, compared normalized LF content against frozen data, checked the historical CRLF hash, verified direct images and multiplicities, checked 4,164 small affine maps, rejected a corrupted certificate, and passed the refined-period check including seven padded cases. Reported 349,974 site comparisons include repetitions on common rings; these are not 349,974 independently selected rules or proof of universality.

The conventional argument is short enough to inspect structurally: the nonzero polynomial has multiplicity below `P`, so its quotient-ring image contains the all-ones word; this makes the leading recurrence coefficient one. The affine lemma supplies closure even for singular transitions, and repeating a closed state walk handles the seam without assuming invertibility. The strict dimension inequality and exact-degree hypotheses have targeted negative controls. I found no concrete defect in these inspected steps or a counterexample in the supplied data. This is still a bounded reading, not exhaustive independent theorem certification or proof-assistant verification.

### Reuse, missing information and release verdict

Potential reuse: a constructive collision generator and direct independent witness checker; regression controls for exact-degree versus affine rules; ring-size obstructions when investigating proper liftings; teaching examples for Boolean differences and affine dynamics. Cryptographic reuse must respect the uniform-update model and does not follow for position-dependent quadratic permutations.

The public API is discoverable as scripts rather than a documented stable library. Clear input/output examples and a concise certificate-format specification would improve adoption, although the implementation and frozen examples provide a path for technical users. The priority note carefully distinguishes inspected versions, earlier special cases and unresolved attribution; it does not independently establish novelty. Some referenced works are project-supplied versions with hashes and uncertain publication details, so an external reader cannot automatically obtain exactly those texts from this offline package.

The same release blockers apply: no operative license, unresolved accountable creators/contributors and final submission metadata, no persistent release identity or public error-report endpoint. The lack of human peer review is disclosed and is not itself a prohibition on publishing a candidly labeled draft; it must not be advertised as reviewed science. No external novelty verification was performed in this simulation.

Verdict: a coherent private review/reproduction candidate with a passing small exact witness suite. **Not ready as a public openly reusable release in its present state** because the author/rights/license decisions remain expressly unresolved. I found no concrete computational rejection ground for the supplied suite and no demonstrated counterexample to the scoped theorem.

Provisional citation: *Periodic collisions for every quadratic binary cellular automaton*. Independently unreviewed research draft, source revision 2026-11-26, release candidate rc1 (14 December 2026). Prepared using substantive Codex and Claude research assistance. No DOI or assigned human author claimed.



## Packaging response

The report records the initial blind exercise. Missing Lean references were repaired with included download records and an actual fresh compiler receipt. License/creator/public URL decisions remain explicit approval gates. This response does not turn the exercise into human peer review or final release approval.
