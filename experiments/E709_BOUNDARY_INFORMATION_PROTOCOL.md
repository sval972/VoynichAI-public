_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E709 — Source-free boundary information and permutation qualification

Finalize the preserved E709 draft after the user resumed with a roughly1%
remaining-allowance target. No manuscript or external code input is used.
Motivation is LR091's interpretation question, not its native numbers/examples.

P1: For integer-count joint distributions and deterministic coarse maps C=f(X),
D=g(Y), compare independently implemented direct conditional mutual information
and entropy-chain terms. Verify
I(X;Y)=I(C;D)+I(X;D|C)+I(C;Y|D)+I(X;Y|C,D).
No clipping of signed numerical residuals. Absolute tolerance1e-11 fixed now;
each information term/nonnegativity/DPI checked within that tolerance.

P2: Total minus class information is the SUM of the two mixed terms and the
within-fixed-class conditional term, not necessarily the latter alone. Include
fixed mixed-only examples (both orientations), pure-class, pure-within and
independent distributions. For the mixed example X=(A,B),Y=A with independent
fairbits,C=A,Dconstant, residual=1bit and within-fixed-class term=0. Disjoint
symbol supports permit a single common coarse function if required.

Grid: all255nonzero2x2count matrices with entries0..3, all4binary deterministic
row maps×4column maps =>4080questions; plus512seed709matrices dimensions2..5,
entries0..9, labels0..2 (ifallzero set firstcount1). Total4592questions. Freeze
generator/module/independent entropy oracle/tests before results. >=16fixtures
cover zeros, constants, invalidcounts, coarse remapping, transpose and exact
closed forms. Preserve entire inputs/terms and numerical discrepancies.

P3: For32seed709 artificial word lists, length3..7, wordlength1..5 over a
supplied ASCIIalphabet1..4, enumerate all DISTINCT word-order permutations.
Exact word multiset, whole-word strings, symbol inventories, within-word bigram
counts and initial/final counts must remain invariant. Boundary pair counts and
their empirical information need not. Fixed list ax/by/az must demonstrate
order-dependent boundaryMI. Record every permutation, not only witness extrema.
No language/physicalglyph/segmentation interpretation follows.

P4: Distinguish finite plug-in MI from population independence: uniform2x2
populationcounts yield0bit while a possible two-observation diagonal sample
has1bit. This illustrates finite-sample behavior, not a corrected estimator,
new null-calibration method or an empirical Voynich effect.

CPU only, expectedseconds to a fewminutes, <=600sphase/128MiBoutput. Checkpoint
each count/permutation case; retain any unrun/censored cases, no cap/tolerance
rescue. Fixed examples and32lists are not enlarged after outcomes. Independent
saved-output audit uses entropy calculations and separately reconstructed word
signature counts. Report observation/inference distinctions, no externalpaper
error or implementation replication claim. No threshold/generator adoption.

Allfileslocal. No network/images/native/protected/corpusinput/training/GPU/Azure/
publication/contact/reset. PublicLR091nativefacts remainquarantined. Freeze
Plain-language report/state/localcommit. STOPphysicalDisk154/NTFS140.
Ifpassed, separatelyregister a bounded READ-ONLY source-code review, no automatic
repository execution or native reproduction.
