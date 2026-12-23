# E1530 — bounded exact active-depletion feasibility, no manuscript inputs

5November2026, cycle93block1. Preparation only, enabling the specific actual
TRAIN decision in cycle92 synthesis: can active-form depletion change the fixed
hidden-family repeat/variant trade-off without another coupling/proposal slider?
At most two preparation-only blocks then explicit CONTINUE/PARK. No native
study/source/holdout permission registered here; if ready register E1531 next.

Same productive B_z and stationary Metropolis one-substitution K_z as E1519/20;
same half-fresh/half-active mixture, parent U~B_z, parent retained for a tail.
REPLACE uses H(U,w)=[B(w)+K(U,w)]/2 at every slot. DEPLETION uses actual previously
observed distinct forms S on this line, regardless of which branch emitted them:

    D(U,S)=sum_(v notin S) K(U,v)
    R(w|U,S) = B(w)/2 + 1_(w notin S) K(U,w)/(2D(U,S)), if D>0;
              B(w), if the finite support of K(U,.) is exhausted.

Update S only AFTER scoring/drawing the target. A repeated target still has
positive background probability; it does not add its K mass a second time.
If S empty, R=H, and stationarity gives the same firstword marginal B. Later
marginals need not match REPLACE or PROFILE, explicitly an effect of depletion.
The active kernel's parent/rejected-proposal selfmass remains original K, not
silently deleted or re-estimated. No new edit/length window, fitting parameter,
strength, context position, chosen parent, count or metric. This is an artificial
component law, not faithful Timm reconstruction or linguistic grammar. E024
already describes repetition limits; no novelty claim or source reopening.

For any observed prefix, parents outside the UNION of its incoming K neighborhoods
assign each target only B(w)/2, and cannot be exhausted by S. Thus their prefix
ratio to product B is exactly2^-N. Inside the finite union, every factor2R/B>=1.
Exact integral identity:

    P(prefix)/product B = 2^-N [1 + sum_U B(U)(exp(G_U)-1)],
    G_U = sum_t log(2R(w_t|U,S_t)/B(w_t)).

Producer uses positive finite corrections/incremental unique seen mass. Auditor
uses direct parent prefix products plus the analytic outside-union mass; both
must agree with complete rational enumeration on invented finite laws. Nearzero
unused mass is summed directly over positive unseen outgoing entries, never
silently rounded to exhaustion or rescued by arbitrary clipping. Exhaustion
uses finite support membership, not an epsilon threshold. Direct outgoing K
uses original stay probability plus all single-position replacements; rowmass
tolerance1e-10 records floating arithmetic, not changed scientific probabilities.

Qualify on finite6word/2letter rational models through complete tails length4:
normalization, firstmarginal, repeatedtargets, variablelengths, genuine support
exhaustion, prefix telescope, independent integrals and matched REPLACE formula.
Add highly concentrated 3word/3letter law with residual~1e-14 to distinguish true
unused support from roundoff. Check parent outside correction, before-update
mask negativecontrol, line reset, independent categorical generation replay,
firstword reverse-H parent conditioning, fixed class/page mixture normalization.
All outputs/drawplans survive JSON roundtrip, floats<=1e-8, exactfinite rational
identities and all integer/digest fields exact. Commit code before owned checks;
preserve initial sourcefree failures/drafts rather than overwrite.

One new owned cost pass per producer/auditor, with newfixedseed1530000 fixture,
50tails×8words,25literalEVAletters,1000inventedfittingwordtypes and two profiles.
Cost includes all prefixes for PROFILE/REPLACE/DEPLETION and39complete generation
cohorts for ALLthree rivals, common firstwords/parent posterior, not a scoring-only
forecast. New fixture/code committed first; original E1519costworker not rerun.
Budget120s/1GiB perownedphase,32MiBoutputs. Record inputs, hashes, seeds, prefix
probabilities/cohorthashes and peakmemory. Forecast seconds*2257/50 <=1200 BOTH
to admit a future native cap1800s/phase; preserve projection caveats, not a promise.
No cost rerun, optimization, cohort/cap/fixture/source rescue if rejected.

Generation: draw shared first word W~B then U~H(W,.) by reversibility; U has the
correct posterior given W for both family models. PROFILE shares W but draws
later words independently. REPLACE/DEPLETION share U and branch seeds; all active
draws use finite outgoing row weights (masked only in DEPLETION). Fall back to B
only when all active positive entries are seen. Perfuture native study a single
A/B class will persist across each page in all rivals, based only on E1528 TRAIN,
not E1529protected results. Family U resets perline. No local F table in ANY
rival; known orientation incompleteness remains, even if recurrence improves.

No actual corpus, frame, modelcontainer, annotation, image, protected or sourcebody
read in this preparation. Pure existing implementations/metadata/report proofs
may be reused without old native/verifier/costpass rerun. No external access.
If exact math or cost fails, PARK; no third preparation block. If admitted,
register literal TRAIN study with immutable sourceSHA/newpasses, support/primary
ALL+NOVEL prediction and original3recurrence diagnostics before native inputs.
Report plainlanguage, update state/log/localcommit and execute next justified block.
