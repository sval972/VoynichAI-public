_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E699 — Source-free conservative scaled probability bounds

E698 exact missing-space likelihood is qualified; long-string ranking needs
conservative arithmetic rather than treating floating log values as proofs.
Qualify an additional interval evaluator for the SAME fixed probability model
and admissible renderings. No model/observation/tolerance tuning or actual text.

Represent each nonnegative probability interval as integerlower/integerupper
times a common power2exponent. Initialize exactly1. For multiplying by positive
rationaln/d, round lower product down with integerfloor and upper up with
integerceil. Add branch bounds exactly. Normalize all surviving state intervals
together by powers2 after each observed letter, targetingP mantissa bits;
rightshifts round outward, leftshifts are exact. Allow at mostP+1mantissa bits
from outward carry. ApplyEOS, sum bounds and normalize final result. At mosttwo
contexts, no leading/trailing/repeated spaces. Unsupported/empty text rejected.

Precision is an explicit integer8..4096. Qualification uses fixedP8/16/32/64/
128/256, no adaptive precision. Return exact integer bounds and exponent,
bit/step diagnostics; do not convert tiny probabilities into floating values.
Intervalcomparison aligns binary exponents exactly: LOWER_A>UPPER_B provesGT;
UPPER_A<LOWER_B provesLT; otherwiseUNRESOLVED_OVERLAP, including exactties.
Overlap is not equality and cannot certify uniqueness. No logarithmic comparator.

extreme exponents, overlap/ties, precision/errors, sourcefreeUnicode and no
input changes. Reuse all1024 frozen E698 synthetic cases as finite arithmetic
questions, not fresh evaluation data. For original/reversed/cyclically shifted
letterstrings and each precision, independently enumerate all missing-space
renderings and verify exact probability lies within returned bounds. For each
original-vs-other pair comparecertificates with exact rational ordering;
retain overlaps and ensure zero wrongcertificates. Store all questions/bounds.

Fixed uniform caseslength64/4096 use exact closedform
p^(n+1)*(1+p)^(n−1), not floating formulas, at everyprecision. Record widths/
bitlengths, never claim calibration or benchmark. No automatic precision raise.
Freeze code/output, independently audit saved questions/bounds/comparators and
formula checks without importing producer interval/DP/prior code. Plain report,
state/localcommit. No actual-source/native/protected text, keysearch, newdata,
GPU/Azure/image/contact/publication/reset. STOP Disk154/NTFS140.

Proof obligation: nonnegative linear propagation is monotone; outward rational
rounding contains each exact transition; exact addition contains branch sum;
common power2renormalization preserves containment. Induction from exact1 through
EOS gives finalcontainment. Disjointinterval comparisons then imply strictorder.
