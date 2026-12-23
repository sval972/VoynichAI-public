# E1387 — Currier B favors its own glyph-pairing fit

Cycle 63 block 2. `DISCRIMINATING_SIGNAL`. Independent audit passed.

## Plain-language account

Does the way glyphs meet across a word boundary carry over between Currier A
and B? For each test case we took two word boundaries from different lines in
the same manuscript group. We matched their line roles and word-length bins.
The model had to choose the observed pairing of endings and openings over the
one obtained by swapping the openings. Both alternatives use exactly the same
glyphs. In the primary test both alternatives also agree on the familiar q/y
pattern. The models learned pairing frequencies from other manuscript groups.

For Currier B, the model trained on B beat the model trained on A in both
transcriptions. Currier A had no clear advantage from its own fit. The study
did not establish that the pairing law transfers both ways. B supplied several
times as many fitting boundaries as A, so the next comparison should equalize
the amount of training evidence before interpreting the advantage as a cohort
difference in the rule itself.

## Frozen comparison

All 17,676 original boundaries enter the numeric accounting. The 4,318 admitted
swap choices include 3,181 where q/y cannot distinguish the alternatives.
Each cohort in each view passed the joint support gate before fitting. Scores
are equal-group gains in bits per primary choice with frozen group bootstrap
ranges. OTHER uses the opposite cohort. OWN uses the receiving cohort.

| Witness and receiving cohort | Primary choices / groups | OTHER over equal odds | OWN over OTHER |
| --- | ---: | ---: | ---: |
| ZL A | 202 / 22 | +.027345 [-.131213, .178464] | +.080658 [-.063303, .226879] |
| ZL B | 573 / 15 | -.001850 [-.080635, .067244] | +.187196 [.078299, .290009] |
| IT A | 665 / 25 | +.019774 [-.081391, .125669] | +.037471 [-.058168, .135257] |
| IT B | 1,741 / 16 | +.108386 [.047001, .159918] | +.099580 [.045771, .150515] |

Only the B premium passed the registered rule. The all-pair diagnostic also
favors the B fit, with premiums of +.171455 ZL and +.096820 IT. For all pairs,
A-to-B transfer beats equal odds in both views, while the primary subset
shows that gain clearly only in IT. The all-pair comparison supplies no
separate verdict and cannot attribute the difference to q/y alone.

The receiving margins cancel algebraically within every scored choice.
That removes a difference in those supplied inventories as a direct scoring
advantage. It leaves donor count precision, role and word-composition
differences, and annotation confounding. Donor counts range from 633 to
1,050 for ZL A versus 2,598 to 3,093 for ZL B, and from 1,598 to 2,808 for IT
A versus 6,576 to 8,214 for IT B. The result identifies a cost of using the
fixed A fit on B. Evidence that a different production rule caused that cost
requires a donor-budget comparison and independent evidence. This adaptive
TRAIN result falls short of an intermediate breakthrough.

## Verification and closure

Producer and auditor reconstructed the full choice ledger, independently
built off-fold fits by direct exclusion and subtraction, and checked exact
probabilities under both assignments. They agreed on the support, summaries
and decision. Both transcriptions and all exclusions remain separate. Six
SHA-bound derived TRAIN passes closed under freeze `7e89c7cc8c`.
