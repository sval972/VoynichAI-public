# E1184 Exact minimum within Izumo's compartment system

3 November 2026. Cycle 23 block 4 complete. Independent audit passed.
Native freeze `642a8f900b`.

## Plain-language account

I asked how much of the published stock is needed to reproduce the shelf's
predictions exactly. I followed every legal draw from the allowed starts and
compared thresholds at every word length the shelf can reach. The independent
calculation recovered the necessary weights directly from exact probabilities.

Both calculations reproduce the paper's 584 reachable main tablets and eight
START tablets. Seventeen reachable threshold rows can be merged because their
thresholds always give the same decision at reachable lengths. The resulting
397 rows still require 584 tablets. A smaller integer stock would change at
least one probability under the fixed compartment system.

This result describes the externally fitted apparatus. Its original fit
includes local VAL f7, and the study uses it as a documentary model. The
minimum applies to the given compartments, starts, and sampling mechanism.
The next test will ask whether two different word ages in the same compartment
can produce observably different continuations, and how many predictive states
the exact law requires when states may be combined across compartments.

## Exact results and verification

The fixed revision and manifest identify the main and START inventory files.
The producer and auditor agree on 127 occupied compartments, 430 main rows and
600 main tablets. The reachable subset has 113 compartments, 414 rows, 584
tablets and 289 compartment/age states. There are zero reachable empty states.
The START probabilities are 3/4 for k and 1/8 each for f and p.

In each compartment, take differences between the joint ending probabilities
of each glyph at consecutive reachable ages. Include the residual mass after
the final age. These differences determine every positive threshold class mass.
The least common multiple of their denominators is the smallest integer total
compatible with all probabilities. It agrees with the reduced integer counts
in all 113 compartments. The resulting stock has the identical reachable state
set and identical exact glyph/stop kernels at all 289 states. The primitive
minimum is 584 main plus 8 START. Reduction beyond the already unreachable
tablets is false. The row reduction is 414 to 397.

Three source-free controls passed, with the hand-counted expectation corrected
before source access. Both phases took about 0.025 s. Four exact inventory passes
are closed. No manuscript scoring or meaning was tested. The exact result
and audit are preserved under `results/E1184/`. The source revision and scope
are in `data/metadata/C23_Izumo_stock_acquisition_closure.json`.
