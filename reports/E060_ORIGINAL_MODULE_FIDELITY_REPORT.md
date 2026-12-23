# E060 - Original Hauer-Kondrak probability-module fidelity

## Plain-language explanation

We successfully ran the original published probability code on small examples whose answers we can check by hand. Its outputs agree with an independent reconstruction. This checks what the software does; it does not reproduce the2016 experiment, because its original input files are unavailable.

The key point is that the published repeated-letter statistic also includes word length. Two texts can look close partly because their words have similar lengths, even when we have not established a specifically Hebrew pattern. We verified an exact formula that separates these two ingredients of the score. That gives us a useful next diagnostic on our known-language controls, without guessing Voynich's language.

The checks also found preprocessing details that matter: leading whitespace can create an empty word, vowel marks remain characters unless removed beforehand, and Hebrew final letters are not automatically folded by these functions. The original command-line program selects the first candidate when distances tie; that is an implementation choice, not evidence that one language is better. We preserved a Windows argument-expansion failure and its corrected two-candidate check.

## Original source and bounded execution

[Protocol](../experiments/E060_original_module_fidelity_protocol_v1.md), fixtures, module results. Original authors: Bradley Hauer and Grzegorz Kondrak,2016, *Decoding Anagrammed Texts Written in Unknown Language and Script*, TACL4:75-86. Pinned repository commit e86ef47f79fef9a68438260436050a37e29d4c45. The original module, CLI and CC BY-SA4.0 license were copied byte-for-byte with attribution into the project-local runtime directory. The observation wrapper does not edit original functions.

Git's locally available Perl v5.42.3 and its JSON::PP core module executed13 UTF8 fixtures. No download, new package, real-language corpus, native text or2016 benchmark data was used. Original run1.69seconds;12 subprocesses including the argument correction stayed within30seconds each and180seconds total. Raw outputs, stderr, arguments, hashes and runtime identity remain saved.

## Verified semantics and edge cases

- With an empty removal regex, case and literal punctuation remain. With a nonempty removal regex, the original functions lowercase before applying it. An explicitly empty removal policy must not be described as default preprocessing.
- Hebrew final/medial characters, Hebrew/Arabic combining marks, Arabic wasla/tatweel and Latin ligatures remain distinct literal characters unless upstream processing changes them. These synthetic checks do not resolve normalization of the unpublished original datasets.
- The leading-whitespace fixture produces an empty-pattern/length-zero record. Blank lines alone do not. Our later clean one-space serialization must explicitly avoid that artifact, not patch the source invisibly.
- `wordpattern` excludes words longer than50 characters; `wordlength` and `unigram` do not. Count thresholds operate on their own bins and renormalize what remains: a threshold can empty the pattern histogram while a length bin survives.
- Empty files produce empty distributions. Hash distributions with disjoint support yield the explicit string `inf`. Sorted-frequency vectors discard symbol names; two singleton vectors can therefore have zero array distance while their labeled hash distance is infinite.

These are scoped function observations, not universal claims about every script path or language. Exact results.

## Length and repetition identity

For joint word-pattern probabilities P and Q, a partition determines its length L. Write their length masses as p_L and q_L and the conditional pattern distributions as P(.|L),Q(.|L). Their Bhattacharyya coefficient is exactly:

BC(P,Q) = sum_L sqrt(p_L q_L) BC(P(.|L),Q(.|L)).

The original distance is -log(BC). Zero-mass strata contribute zero. Conditional distributions must be derived from the same retained joint-pattern population: substituting the separate `wordlength` output can be wrong after the long-word exclusion or bin thresholds.

Four frozen synthetic cases agree with the identity and original module within1e-12. When conditional patterns match perfectly but length masses change from(.8,.2) to(.2,.8), BC=.8 and distance=.2231435513. Thus the joint distance can change entirely through length composition. Other fixtures change conditional patterns alone, both ingredients, or eliminate overlap. Decomposition ledger. This is a mathematical property, not an estimate of the source of the published Hebrew ranking.

## CLI failure, correction and ties

The initial wildcard argument was expanded by the local runtime into two separate arguments before the script's option parser; only the first became the `-p` value. Raw argv probes establish that behavior. The original test therefore did not compare two candidates and is preserved as failed coverage, despite exit status0.

A separate versioned helper passes one explicit two-file-list argument. Both identical candidates now reach the unchanged script, and both have distance0. In two repeats of both pattern and unigram modes, the first candidate is selected because the update uses a strict smaller-than comparison. Rounded output also reports0.0000; neither reporting choice turns a tie into scientific evidence. Correction record, tie checks. No original source was patched.

## Verification and next step

Fourteen scientific tests pass; independent verification checks109 numerical outputs,13 synthetic files,4 decomposition cases,4 corrected tie runs,12 subprocess records and3 original Git blobs. All1,894 prior hashes remain intact. [Validation](../results/E060/v1/validation.json). No GPU/Azure or active job.

[E061 design](../experiments/E061_design_brief.md) uses the verified original functions on both already frozen known-language query batches, explicitly as a replacement-corpus diagnostic. It will separate length and within-length pattern contributions and preserve all failures. No native rank, claim to reproduce85.5%/97.1%, or renewed normalization search is authorized by this result.
