# The neighboring sign pairs force at least 1,774 previously recorded words

## Plain-language account

We rebuilt the same 2,667 words two ways. One arrangement made as few previously recorded complete words as possible, the other as many as possible. Every arrangement had to preserve **all neighboring sign pairs in their original positions**, the full width of each sign rendering in the three recordings, and the physical leaf group. An attested word had to occur in all three forms at the same word rank on another training fold.

The exact attainable range was **1,774 to 2,044** attested words. The manuscript sample had **1,951**, and random legal recombination averaged **1,911.35**. Both limits are sharp: we constructed arrangements attaining them and independently checked that nothing beyond them can fit the same neighboring pairs.

- At least **90.9% of the observed reuse count** is forced by the supplied constraints. This bounds a count; it does not designate 1,774 particular words as obligatory.
- The interval is still **270 words wide**, or 10.1% of all 2,667 words. Twenty-four physical groups allow the attested-word count to change. Both registered conditions therefore hold.
- The observed count lies 177 above the minimum and 93 below the maximum. A high count by itself offers little evidence for an independent dictionary when the comparison already receives the actual held sign pairs.

All 673 component problems reached matching upper and lower certificates. None reached the path cap. The audit enumerated routes backwards, checked literal arrangements, and validated the integer inequalities without trusting the optimizer's tolerance. [Protocol](../experiments/E2323_LEXICAL_RECOMBINATION_RANGE.md), freeze `00902ecb6e6e91912cb16772e42f07b505738b74`. Results, SHA256 `619e8a41909f127dd78ed1ee605a2b2c29c76a945b811b690d6d1cd7278e3af4`. All eight derived inputs closed.

Next remove the privilege of seeing the target group's pair counts. Give competing generators the same externally learned sign map and the same word-width templates. Compare a sign-slot model, a neighboring-sign model and a complete-word reuse model on actual held word probabilities and their predicted reuse. This changes the question from what the observed margins force to what can be predicted before those margins are known. The recorded constraints still provide no historical word meaning or language identification.
