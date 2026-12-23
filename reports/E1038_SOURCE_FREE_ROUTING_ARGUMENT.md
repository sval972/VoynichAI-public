# E1038 — Conditional byte-isolation argument

**Question.** Can changes in opaque test body lines change selected training
bytes when header routing and training lines stay fixed?

**Approach.** Treat input as a finite sequence of LF-delimited raw lines. Header
recognition is a deterministic byte function. A valid header changes a state
consisting only of its declared role. Comments/blanks emit nothing; a noncomment
header/body line emits its exact raw bytes precisely when its role is trn.
Frame caps are separate prerequisites for a complete supported evaluation.

**Findings — analytic argument.** Fix a valid ordered header sequence and all
training noncomment raw lines. Change, add or remove only complete nonheader
lines in tst regions, preserving the valid line partition/header sequence and
the supported caps. These changes never change the role state: only headers do.
Every changed line is processed while state is tst and emits nothing. The same
training lines are therefore emitted in the same order with the same bytes.
Concatenation gives identical selected training output. Source offsets/hashes,
ignored-line counts and complete routing ledgers may differ. This is a general
state-machine argument, not an extrapolation from finite fixture results.

**Limitations.** Changing a line so it becomes a new valid trn header changes the
header sequence and can change selection. Removing a newline so a following
header is swallowed also violates the fixed valid partition premise. The theorem
does not authenticate labels, physical writers, split construction, coordinates,
contact or source honesty. It says nothing about cap-crossing/unavailable cases.
Header character bytes and test body UTF8 are never needed by this construction.
No actual source is read to make this argument; no language/key is established.

**Next step.** Qualify both byte routers with independent complete ledgers,
small exhaustive owned cases, invalid-UTF8 test bodies/characters, role-crossing
comments, and the new-header counterexample. Finite checks corroborate the
implementations, not the universal theorem. Only a completed qualified frozen
release may perform the separately bounded actual split-header evaluation.
