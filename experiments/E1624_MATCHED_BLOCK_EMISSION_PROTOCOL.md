# E1624 — Learn grouped piece contents at matched individual-letter marginals

## Fixed evidence and shared inputs

Use the exact E008 strict derived TRAIN conversion and saved spans
once per phase. The bounded checksum history miss is reconciled
through E008, E1588 and E1613–23. Preserve source identities, spans
and both strict readings. Omit the actual first word. Every retained
word is lowercase ASCII under this conversion. Check this before
scoring. No word filtering, alphabet change, actual piece contents
or canonical identities supplied to query laws.

Give all laws the same complete layout, retained word role, and
ordered literal expansion lengths of the original grouped pieces.
A piece shape consists of that role, the piece's ONLY/FIRST/BODY/LAST
position within the word and its expansion length. The model emits
all letters in each piece and all pieces independently given shapes.
Generated words need not map back to those pieces under E008 priority.
Fits use only other physical folds. No target word inventory, previous
output, protected, raw, image or external source.

## Three exact laws

For each shape collect empirical whole-piece counts. Let N be their
total, Q their normalized joint law and Q_j its letter marginal at
offset j. The broad reference R is the product of half-count letter
tables by expansion length and offset across all fitting shapes.
With weight w=N/(N+8), JOINT emits from Q with probability w and
otherwise from R. LATENT shares exactly the same regime choice,
using the product of Q_j in the empirical branch. INDEPENDENT
emits each offset from its own mixture w Q_j+(1−w)R_j. All three
give exactly the same individual-letter marginals, and every
piece has positive probability through R. At N=0 they coincide.
Whole-word probabilities are products over the supplied shapes.

## Frozen predictive and generative comparison

Require at least 100 words in 15 groups with any expansion length
above one, and 50 such fitting-unfamiliar words in 10 groups,
in both readings. Unfamiliar means the complete literal word is
absent off-fold. On support score all words and the unfamiliar
subset with the same complete probabilities. Compare equal-group
word log2 gains and 2,000 paired group draws at 1624000 plus ten
times view index and zero or one for the cohort. The predictive
flag requires JOINT over both rivals by more than .02 bits and
lower range above 1e-10 in every view and cohort.

Generate 39 complete cohorts per law and full view, preserving the
given layout and piece length sequence. Integer cumulative sampling
uses seeds 1624100 plus 1000 times view index plus 100 times law index
plus zero-based replicate. Save every generated cohort hash and
group histogram. Use E1621's exact group-weighted i and e survival
moments and discrepancy D. The primary i duration flag requires
JOINT medians within .05 of native S2, S3 and D in both readings.
Both matched-marginal alternatives must miss native i D by more
than .05 and place it outside all their reference draws in both
readings. Preserve e as a separately reported diagnostic.

Also check adjacent exact repeats and single substitutions with
all retained junctions in the denominator. Their separate joint
adequacy flag requires native within all four JOINT ranges and
within two per 1,000 of each median. No secondary rescue. The
main learned-dependence result requires both prediction and i
duration flags. An adjacency nonpass limits claims about the
same conditional component. Even a joint pass concerns the
supplied shapes and related adaptive training recordings.

## Verification and resource bounds

Enumerate all 676 two-sign outputs on a dependent known-answer
example, check exact one-offset marginals and masses, reproduce
seeded discrete draws independently, and qualify the whole word,
generation, support refusal, gzip JSON Lines and saved audit
paths. Expected under a minute per phase. Hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Checkpoint each completed
view-law set. Preserve first failures and close unused passes.
No retry, strength or endpoint grid, earlier payload or source expansion.
