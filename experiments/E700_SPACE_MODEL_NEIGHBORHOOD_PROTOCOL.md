# E700 — Prospective teacher-neighborhood test of a space-aware model

Purpose: before another expensive keysearch, test a necessary local preference
property on new fixed knownsource. Compare unchanged continuousM2 with a separately
trained space-awareM2 whose missing spaces are marginalized, not a harddictionary.
Teacher defines the neighborhood: this is an ORACLE diagnostic, not keyrecovery,
blind evaluation or translation. No E697/E695 retry/model/cap rescue.

Train WORD_SPACE_M2 on exactly first20000 E653 WORDs: consecutive24-word blocks,
final8, joined with singleASCIIspaces. Same alpha1/10/order2/BOS/EOS/UNK and
36DESIGNletters plusSPACE. Keep BASE_CONTINUOUS_M2 exactly E695 frozenM2.
Freeze training strings/counts/models and new seed700 private codebooks BEFORE
parsing new windows100000/120000, each nested24/240WORDS. Allsourcealready
exposed DEVELOPMENT; rawbytes/cuts retained. No newsource/tokenization claim.
Any unseenletter=>NOT_READY without expansion/replacement.

One opaque literal symbol perletter, injective map, samecodebook perstart.
For each window, teacherobservedkey plus ALL distinct one-move injective
alternatives: swapvalues of any two observedunits, orreplace one observedunit's
value by ANY currentlyunused DESIGNletter. No unobservedcipherpadding. Enumerate
anddeduplicate exactneighbor keys prospectively, max630neighbors+teacher.
Keep allunusedletters, no teacher-neighbor filtering. Shuffle candidateorder
with seed700000+queryordinal; scorer receives only opaquecandidateID/text and
frozenmodels, not key/truth/teacherID/wordcuts/sourcecontext. Freeze requests and
truthroles separately before scoring. No crossquerykey state or answertraining.

Fourwindowconditions, eachcandidate receives BASE exact continuousletter score
and WORD_SPACE missing-space probability interval at FIXED256bits using E699.
Differentmodels have differentalphabets/observationcontracts: never compare raw
likelihood acrossmodels, only teacher-relative ordering within eachmodel.
No candidate selection/order/alpha/precision tuning after outcomes.

Before newsourcepreparation independently qualify a rational coarse-grid bound
oracle on all18432E699frozen bounds. It must exactly match mantissa/exponent
endpoints, using separate Fraction-based transitions/counts and gridrounding;
no producer interval/DP/prior imports. Use it for every actual WORD_SPACEscore.
Recheck allactualBASEscores with independent directprobability products.
Newpreparation/evaluationcode frozen; scientificoracle parity before use.

CPUexpectedfewminutes, phase600s/256MiB; checkpoint eachcompletedwindow,
marker cache/E700_STOP_AFTER_CURRENT_WINDOW. Retain phasecensors/unprocessed,
no automaticbudgetraise. Exactinteger decimalserialization may lift Python's
perprocess decimaldigitlimit for these bounded internal rational records; no
probability/model change. Notify duration/storage/checkpoints before actualrun.
Freezepredictionoutputs before loadingtruth for comparison.

Report perwindow/model neighbors strictlybetter/strictlyworse/equal(BASEonly)/
unresolvedinterval. Anywrongneighborprovedbetter is a PRIOR_MISSELECTS_WITNESS
and establishes teacher isnotglobalmaximum. Allneighborsprovedworse establishes
only a strictlocalmaximum in this fixedneighborhood; no globaloptimum/recovery.
Overlappingintervals areUNRESOLVED, never called equal. Preserveeverybetter/
unresolvedneighbor key/text and allrawscores. Do not predict superiority.

Independentaudit reconstructs trainingmodels/strings and allselectedrawspans
from E651, seededcodebooks/encoding/teacherroundtrip, entire deduplicatedneighbor
set/order/candidateIDs, allindependentprobabilities/bounds and everyevaluation.
No worddivision accuracy claim here; teacherletterstream modeladequacy precedes
anothersearch. Close fixedgrid afterreport, retainnegatives. Plain-language
report/state/localcommit. No native/protected/newdata/image/GPU/Azure/install/
contact/publication/reset. STOP physicalDisk154/NTFS140 immediately.
