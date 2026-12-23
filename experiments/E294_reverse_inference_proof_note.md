# Prospective proof note: exact open-source evidence for suffix-dependent writing

Planning only, developed while E294 fits run. No results, new source selection or native reading is claimed. This note refines the existing design brief; E294 remains the active registered comparison. Its audited results determine the next measured experiment. No novelty claim is made.

## Declared mathematical model

The canonical source alphabet is a finite nonempty set A. A stopped order-two source assigns positive probabilities to each character and EOS in every context. BOS is a sentinel outside A; EOS is a stop outcome. Source probability is the product of forward transitions including the final EOS. A uniform positive lower bound delta for EOS implies termination probability one: the probability of producing more than N characters is at most (1-delta)^(N+1). Source smoothing and source identity are supplied assumptions.

For a fixed original w, a writing action at position i consumes between1 and B characters and emits a nonempty observation string. Literal copy consumes one character with weightone. Each of M declared marker units permits a wildcard action for every allowed consumption length, weightepsilon>0. Each spelling rule (s,u) has positive weightlambda and is available if w begins with s at i; its consumption is len(s), bounded by B. Duplicate rules, empty units, empty spellings, or a spelling longer than B must be rejected explicitly in the proposed implementation.

If r=len(w)-i, the denominator is

`D(r,mask) = 1 + M*min(B,r)*epsilon + sum(lambda_R for R in available_mask)`.

It includes every available alternative, including nonmatching emissions and alternative consumption lengths. Literal, rule and wildcard actions remain separate when their strings coincide. Consequently q(y|w) sums labelled action paths, not unique segmentations alone. For w='', the channel emits only y='' with probabilityone. Nonempty w always emits a nonempty y because no action deletes text. Full conditional output mass isone for every original.

## Reverse automaton sufficient state

Use a deterministic Aho-Corasick pattern automaton built over reversed rule spellings. Processing reverse(w[i:]) left to right leaves a state whose output set identifies exactly every reversed spelling that ends there. Equivalently, these are every rule spelling beginning at i in w. Failure-link output unions are necessary: retaining only the longest match would miss available shorter rules and give a wrong denominator.

The ordinary automaton state is the longest suffix of the processed reversed string that is a prefix of a reversed pattern. For every subsequent character, deterministic transition and output depend only on that state. Thus two built canonical suffixes with the same state have identical rule-availability behavior under every further left extension, even if the suffixes themselves differ.

For the forward order-two source, retain the first up to two characters h of the canonical suffix and its length r. These determine the next resolved forward probability factor when a character c is prepended:

- r=0: factorone; new head(c).
- r=1, head(h1): factorP(EOS|c,h1); new head(c,h1).
- r>=2, head(h1,h2): factorP(h2|c,h1); new head(c,h1).

At final acceptance add the source boundary factor:

- r=0: P(EOS|BOS,BOS).
- r=1, head(c): P(c|BOS,BOS)*P(EOS|BOS,c).
- r>=2, head(c1,c2): P(c1|BOS,BOS)*P(c2|BOS,c1).

For an original c1...cn, n>=2, the reverse extensions multiply the one final EOS factor and all forward interior transitions P(ct|c(t-2),c(t-1)) for t=3...n exactly once. The acceptance factor adds the first two transitions. The complete product is the original forward source probability. The extension factors themselves are potentials and need not sum toone; normalizing them separately would silently change the source.

## Action-level dynamic program

Let j count observation characters already consumed from the right. A cell key is (r,j,automaton_state,head). It sums joint weights of all partial original-suffix/action paths with those features. Start with massone at(0,0,root,empty_head).

From a cell with j<m, grow k canonical characters to the left, 1<=k<=B. Each character updates the source potential, automaton state and head. At the resulting state r'=r+k, compute D from its full output mask. Emit the next writing action from right to left:

- wildcard for any declared unit u matching the end of the remaining observation prefix: numerator epsilon, consumptionk;
- rule R in the output mask with len(spelling_R)=k and matching unit emission: numeratorlambda_R;
- literal when k=1 and the newly prepended character equals the next observed literal: numeratorone.

Divide by D and advance j by the full emission length. Literal identity can later be replaced by a supplied fixed mapping only in a separately declared model. Do not permit overlap with already consumed observation characters.

At j=m accept each cell using its source boundary factor. Because every emission is nonempty, j strictly increases between actions. Every original compatible with y has length at most B*m, so r never exceeds that observation-derived bound. No true original length, dictionary membership, beam or score truncation enters the inference.

Each complete original and labelled forward writing path has exactly one reverse sequence of action blocks. Conversely every accepted reverse path constructs one valid original and labelled writing path. Each block uses the same denominator because all original characters to its right are already fixed and additional characters to its left cannot change availability or remaining suffix length. Source factors multiply to the same source mass. This gives a path-weight-preserving bijection; summing merged states gives exact evidence Z(y)=sum_w pi(w)q(y|w), subject to the declared arithmetic/resource implementation.

## Aggregating wildcard extensions and moments

Within one k-character growth, merge contributions only by the complete resulting automaton/head state (r is determined by k and the input cell). Source potentials and future actions depend on these features. This can avoid A^k individual spelling enumeration, but practical state counts must be measured; no speed claim follows from the proof.

For source-free qualification, exact rational arithmetic can carry a first-moment semiring alongside mass. On choosing a rule add its path mass to that rule's chosen-count numerator. At every chosen writing action add its mass to the context numerator indexed by (min(B,r'),available_rule_mask). Add wildcard counts indexed by(unit,k), and literal counts separately. Existing prefix moment numerators are multiplied by the new local weight and merged by addition. Conditional moments are divided by total evidence only when evidence is positive.

The rule log-weight score must satisfy

`d log Z / d theta_R = E[chosen_R | y] - sum_context E[context_count | y] * lambda_R / D_context`,

where the sum includes only contexts whose mask contains R. This follows by differentiating each finite compatible path product. Verify this identity independently with finite differences before using moments in a likelihood optimizer. The finite difference is a check, not an exact rational equality. Source-context sufficient counts are a different quantity and require a separate qualification if source parameters will be fitted.

## Important distinctions and failure conditions

Exact evidence does not yield the most probable original by replacing sums with maxima: that finds a most probable labelled path, while one original may collect many paths. Do not call it an exact word decoder. A declared finite dictionary can receive exact word-level posteriors using separately qualified conditional q; residual outside-dictionary posterior mass is (Z-Z_dictionary)/Z. Clamping a materially negative residual would hide an error; exact rational controls must verify nonnegativity and partition identity.

Possible failure conditions include omitted failure-link outputs, incorrect short-word EOS factors, source-state merging without both head characters, denominator calculation using the current action length instead of full remaining suffix length, excluding nonmatching alternatives, merging literal/rule/background collisions, underflow treated as zero, and resource caps reported as complete evidence. Tests must include each case explicitly.

The implementation must return a distinct resource-limit result or raise a qualified resource exception. Rational arithmetic on tiny controls is exact; a future floating implementation needs separately registered numerical tolerances and underflow checks. No GPU requirement has been established. This method still supplies language/alphabet/unit identities and does not solve the manuscript's unknown semantics or glyph mapping.

## Plain-language explanation

**Question.** Can we consider words beyond a fixed dictionary without listing every possible word?

**Approach.** Build possible originals backwards. Keep just the information needed to calculate the next letter and abbreviation choice, and combine possibilities when that information is identical.

**Findings.** This is a mathematical plan with a path-by-path argument, not an experimental finding. It identifies what information the calculation must preserve and several ways a seemingly reasonable shortcut would give the wrong answer.

**Limitations.** The language model and letter identities would still be supplied. Adding possibilities does not establish which word was written or what Voynich means. The computation may still be expensive.

**Next step.** After E294 is complete and audited, decide whether to register an exhaustive small-example check followed by a resource pilot.
