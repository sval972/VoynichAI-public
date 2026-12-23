_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E419 — Exact acquisition incomplete: HTTPS handshake timeout

One registered request attempted the exact LR048-selected model URL. The HTTPS handshake timed out after20seconds; zero source bytes were received. The wheel request was never started. No retry, source substitution, file finalization, installation or inference occurred. This is an acquisition failure, not evidence against a model, language or manuscript hypothesis.


Next: a separately frozen network recovery with the same exact sources/digests and explicit timeout/retry limits. Avoid indefinite fetching or claiming model readiness from metadata. No GPU/Azure resource required.

## Plain-language explanation

**Question.** Can we safely obtain an established reader to diagnose our blank-output problem?

**Approach.** Download exact files and check their published fingerprints before running anything.

**Findings.** The connection timed out before delivering data. Nothing was downloaded or installed.

**Limitations.** This tells us nothing about whether the reader works. It also tells us nothing about Voynich's language or meaning.

**Next step.** Try a bounded, documented connection recovery while keeping this failed attempt intact.
