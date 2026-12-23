# E1509 — fine-boundary conditional ordering beyond complete q/y layout

Cycle89, prospective TRAIN study. Candidate/prior review in accompanying packet.
No old E713/E1485 native/verifier/grid scope reopened or retrospectively repaired.

## New exact inputs and reconstruction

One producer and auditor read each of exact E1165 ZL/IT TRAIN frames, original
hashes in registration. One corresponding owned E1485 result-container read per
phase, hashes86bd5b83f5c6830a3061e4a1f06636913efcd7ac515e96e9c87252e7732f244a
andf521ec24d7c5d4f9fd747ca9fefc68aab953b35945b12de9d35a9da2e297cfbc.
Whole container parsed, old score/generation/seed fields not used. Project fits'
full fine tables/initial marginals/prior/group lists/count digests and original
row identities/worddigests. History lookup UNKNOWN; manual reconciliation to
E1484failure/E1485latefreeze/E1500 and E1165/E1487 known TRAIN reuse.

Validate all frame rows as original TRAIN against split/folds; all2257lines/
17676tailwords remain. Actual first MSword removed exactly as before. Join
every row identity/worddigest with saved table source. For each fold reconstruct
common wordcounts from all otherfold tails and class counts from frozen fit
group lists. Require exact original common/class count digests, original class
support>=5groups/3folds/100words and prior=(nA+1)/(nA+nB+2). No query labels,
annotation reread or table refit. Rebuild same B_z word laws from these counts,
check initial marginals against frozen source. Original numerical tables carry
their previous accuracy/latefreeze limitations; no generator rehabilitation.

## Exact small conditional tasks

Given entire literal line wordbag, full word-length/qy vectors and BOTH scored
endpoint words, form body-position cells(length, qstart+2*yend). Within each
cell's ascending positions pair0/1,2/3,etc. Pair list invariant under each swap,
no word position reused. Each pair's task additionally gives all OTHER word
identities in actual order plus that pair's unordered wordbag. Identical words
have1distinct observable arrangement (all laws probability1), otherwise2.
This is not prediction with those outside words hidden.

Any per-style word-product times arbitrary q/y-sequence factor has equal
densities for both arrangements, including classmixtures. COARSE control thus
probability1/2 (or1degenerate) independent of unknown coupling strength. All
q/yflags at all positions, lengths, wordbag, both endpoints and C are invariant.

Let F_z(a,b)=frozenFullTable_z(last(a),first(b))/initial_z(first(b)).
FINE_D uses F_z; FINE_R uses .5*(F_z(a,b)+F_z(b,a)), the stationary word-law
reversibilization. Both share B_z and original otherfold group prior. For each
arrangement log density=logsum_z[logprior_z+sum_words logB_z(w)+sum_edges logF_z].
For R use its symmetrized factor. Normalize over EXACT distinct arrangements,
integrating classes BEFORE normalization, not averaging classwise probabilities
with unconditional priors. No new smoothing/prior/table/style/word/count fit.

Producer reuses original edge sums and updates union of affected junctions;
auditor independently recalculates full products for each arrangement. Adjacent
swap junctions must not doublecount. Preserve logs, slot pairs, worddigests,
line aggregate, population and givens checks. No random swaps/reference draws.

## Frozen score and decisions

Sum individual proper binary conditional logscore contrasts within groups:
D-C,R-C,D-R. These overlapping-context tasks form a COMPOSITE, not fulljoint
likelihood; group bootstrap preserves their dependence. Denominator ORIGINAL
tailwords of ALL lines, including unpaired/identical/fine-indistinguishable
words; equal physicalgroups. 2000fixed-fit paired group resamples seeds1509000/
1519000. Require>=100selectedpairs across>=20groups BOTH views before scoring;
keep all cases and report original/selected/nondegenerate/fine-variable support.
Failed support UNASSESSABLE_SUPPORT, no lowered gate or chosen cell/subset.

Primary FINE_BOUNDARY_CONDITIONAL_GAIN iff BOTH D-C and R-C means>.01composite
bits/originaltailword with positive lower95% in BOTH views. OtherwiseUNRESOLVED.
DIRECTION secondary only: D-R mean>.01/positive lower both =>DIRECTED_FINE;
opposite <-.01/negative upper both=>REVERSIBLE_FINE; elseDIRECTION_UNRESOLVED.
Direction label concerns model conditional scores, not historical reading order.
No NOVELword/translation/freegenerator result. No postoutcome selection of one
fine law to rescue failed joint primary, endpoint subset or threshold/menu.

## Scientific checks, execution and closure

Owned finite examples test direct vs changed-edge products for adjacent and
nonadjacent swaps, proper two-style normalizer vs exhaustive enumeration, exact
coarse/qy current invariance, pair-selection invariance, duplicate1state orbit,
reversible score under complete reversal, independence limit, count/identity/
protected-role corruption refusal. Native table/initial certificate differences
inherited from E1485 are not expected bit-identical; freeze absolute comparison
of all NEW result floating values<=1e-8, negligible to.01decision margin, all
identities/hashes/integer counts EXACT. Diagnostic sign band1e-8 only, raw scores
retained; no old comparator/tolerance changed. No old endpoint mass/calibration
helper or native/verifier runs required.

Commit qualification/registration/code before inputs, exactHEAD/committed bytes,
exclusive started/journals, <=120s/phase, ownedinput8MiB/frame4MiB, result32MiB+
progress16MiB. Hard failure preserve original/partials and retire passes, no retry,
subset or numerical rescue. Sixnewinputpasses; one auditor producer-result read
for comparison. No metadata/source/protected/raw/image/external access. Verify/
interpret/close/report/update/localcommit, then continue next justified action.
