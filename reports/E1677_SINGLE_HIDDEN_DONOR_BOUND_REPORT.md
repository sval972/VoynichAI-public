# E1677 — One free unrecorded donor cannot rescue the ZL copying budget

## In plain language

The previous test gave the copier every donor spelling allowed by
recorded ZL word cuts. It still needed at least 57 starts for the
agreed words. We now gave it one additional unrecorded word of any
length and spelling over the typed alphabet, for free.

For each sealed set of target words, we granted the model every
recorded word outside that set. Even under this generous assumption,
one unrecorded word can help first reach at most two sealed sets.
At least 55 observed starts are therefore still necessary. That
exceeds the comparison budget of 45. We will next test continuity
from the full TRAIN donor stock to the already reused validation
roster, keeping those results separate from TRAIN design.

## Frozen evidence

ONE_HIDDEN_DONOR_INSUFFICIENT, exact AUDIT_PASS, freeze
ec8954a59b9b41dc6164593b1d6cd49e1d025e8d. The exact literal
cut-augmented stock contains 3,277 types and 8,911 edit edges.
All 1,114 agreed types and 3,063 positions stay stable.
The same 57 disjoint sealed sets reproduce.

The finite one-edit candidate set has 30,608 unobserved
spellings. Splice constraints are present across seven word
lengths. The maximum exact combined edit and splice coverage
among explicit candidates is two sets. The conservative
prefix/suffix compatibility maximum is also two. This includes
all hidden spellings with no edit route. The lower bound is
57 minus 2, or 55 observed starts, plus the free hidden word.
The bound assumes every other emitted form belongs to the
declared finite stock. It does not estimate historical starts
or test arbitrary hidden vocabularies.

Complete artifacts byte-identical, SHA256
d37929eb33b6e7affd35d0013b6500896d20135a1147026f640129e82f5c55cb.
Producer 3.49 s, auditor 6.13 s, under 111 MB. Two exact
derived E008 TRAIN passes consumed and closed with the declared
in-memory projections. No raw, protected, images, outside
input, earlier result payload or retry.
