# E046 v1 — Word-termination-aware competing tails

Frozen 2026-09-22 before model fitting/outcomes. Follow E046 design and preserve prior studies. This resolves the externally supplied word-length limitation for comparing r/m, l/m and iin/m. It does not search deeper contexts, assert hidden text or open main holdouts.

## Data and evaluation

Use exactly the E030 strict-v1 witness_matched complete prose loci, separately ZL and IT. Validate unchanged 47/28/26 physical main split; only train records selected. Use existing E005 five physical-folio development folds. Every original token on a selected line is fitted/scored, including first tokens; baseline contexts reset each word, never cross word/line boundaries. Choice modifications apply only nonfirst words with nonempty literal base. Preserve full original strings/indices/role and source hashes. Existing development data and family choices are adaptive; these are not untouched confirmations or independent witnesses. No dropped fold or retrospective split reassignment.

## Common terminating baseline Q

Fixed25-character alphabet abcdefghijklmnopqrstuvxyz, START ^ context sentinel and EOS $ emission, all distinct. Reject unsupported/empty source tokens rather than change alphabet. Train pooled U counts on every emitted character plus one EOS per fitting word; additive0.5 per26 emitted symbols. Fit M1 contexts previous character (or START); fit M2 previous two characters left-padded START. Each conditional row uses (count+20*backoff)/(row_total+20), with M1 backing to U and M2 to M1 of the last context symbol. No position/length feature, vocabulary lookup mixture, optimization, count pruning or probability flooring.

At word start only, exclude EOS and renormalize character probabilities by 1-P(EOS|START,START), so Q covers nonempty strings. After the first character EOS is permitted. Q(word) is the product of character emissions AND its final EOS emission. The finite-state positive-EOS process terminates almost surely: finite alphabet/context states, every EOS probability positive from smoothing, hence a positive minimum bound on the recurrent states. No forced observed length and no truncation. Baseline Q is identical for all three families and both panels within a source/fold. It still conditions on supplied word/line positions through the later choice model and is not a full layout/word-count generator.

## Three separate probability redistributions

Relations fixed: RM=(r,m), LM=(l,m), IIN_M=(iin,m). Each model acts alone; never combine or transitively merge their overlapping m strings. For each nonempty literal base b, class={b+A,b+B}. Endpoint suffixes are mutually exclusive within a family, so these classes are disjoint. Singletons (including one-tail words with empty base) retain Q. First-position words retain Q for all families.

ALL_EVA modifies all such classes. STA_BOUNDARY modifies a class only if BOTH hypothetical spellings have an exact E008 canonical-unit cut at len(base) and identical prefix-unit sequences, using each witness's unchanged mapping. Membership must be symmetric, independent of token observed status, and retain full roundtrip. Incompatible classes remain baseline. No requirement that both endpoints actually occur, no base-specific probability fitting and no E044 readiness exclusion within the three fixed families.

For eligible word w in a class, P(w|role)=[Q(b+A)+Q(b+B)] * pi_side. GLOBAL pi_B=(N_B+0.5)/(N_A+N_B+1), over eligible fitting tokens in that family/panel. LINE pi_B(role)=(N_role,B+20*pi_B,GLOBAL)/(N_role,A+N_role,B+20), for role interior or last. pi_A=1-pi_B. Fit probabilities separately per source/fold/panel; unseen role backs exactly to GLOBAL. Record fitting base sets for diagnostics only. Each class keeps its total Q mass even with unequal word lengths. Compute log-sum-exp in base2 before choosing a side; never average length-normalized scores or compare Q values conditioned on distinct lengths.

Seven models per source/panel: Q, RM_GLOBAL, RM_LINE, LM_GLOBAL, LM_LINE, IIN_M_GLOBAL, IIN_M_LINE. Baseline counts have common capacity. Choice nominal probability rows are1 for GLOBAL,3 for LINE (one global backoff and two role rows); always report zero-count rows rather than prune. No selection of a preferred family for the headline; all remain published.

## Endpoints and predictions

Save all fitting count tables, vocabulary/base hashes, source/fold memberships, original per-token probability vectors including EOS, hypothetical pair strings/log-Q values, choice probabilities and final losses. Aggregate total bits/observed character (EOS cost included in numerator, EOS not counted as observed character), bits/token, equal-weight mean folio bits/character (primary), and every folio/fold result. Scores cannot be directly compared numerically with old length-conditioned studies. First-word/affected/unaffected coverage and fitting-word/base seen/unseen status retained.

For each family report Q-to-GLOBAL, Q-to-LINE and GLOBAL-to-LINE gains; positive means reduced loss. Predeclared family success: ALL_EVA Q-to-LINE and GLOBAL-to-LINE mean-folio gain positive in both sources, and GLOBAL-to-LINE positive in at least4/5 folds for each. Canonical sensitivity reported separately and never replaces failed primary. Prior line-association work motivates expecting a LINE advantage, but no prediction that a particular family wins. Report all three pairwise LINE-family score differences descriptively, without a family truth ranking. No bootstrap/p-value or population significance claim. Preserve negative folios/folds and largest absolute per-folio bit contribution; report unseen-base saved bits without refitting. A better density may reflect frequency/regularization, not correct letter identity or meaning.

## Mathematical and scientific checks

Before native fitting, prove disjoint class mass preservation including unequal lengths, and test exhaustive finite toy distributions with singleton/first/canonical exclusions. A terminating toy must have total emitted-word mass plus remaining prefix survival equal1, including initial EOS exclusion. Include adversarial differing-length examples where averaging per-character costs gives a different answer from the actual sum of word probabilities. Test unsupported symbols, EOS/START isolation, identical scoring/normalization, unseen contexts, zero-count choices, empty-base words, within-family involution, symmetric unit compatibility, long-word log stability and heldout rejection/folio disjointness. Cross-family overlap must never be applied sequentially as if the result were one fixed class partition.

Independent verifier reconstructs every training count from original fitting records, every evaluation probability vector/pair/logsum/choice, all aggregates and gates. Save exact hashes and independent checks. Hash previous artifacts before and after. Failures preserve attempted code/results; changed outputs get new versions, not silent replacement.

## Operations

Local CPU only. Target under3minutes, hard cap10minutes checked after each source/fold with completed-fold checkpoints. Target<80MB artifacts. Notify before native execution; no unattended job, GPU, Azure or new dependency. Results/E046/v1 fresh only. On failure stop dependent calculations, preserve partial artifacts and diagnose. Report plain-language findings and effect sizes. Do not launch a further experiment without enough allowance to verify and preserve this one.
