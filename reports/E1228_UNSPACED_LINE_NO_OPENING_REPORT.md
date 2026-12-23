# E1228 — The positional spelling gain survives with every break hidden

## Plain language

Earlier comparisons started after the recorded first word. Here both
models got the entire line as a continuous string. They had to consider
every possible place the first word could end and every way the rest of
the line could divide into words. Both used the same rule for the first
word and the same distribution of word counts. One model changed its
later spelling probabilities according to position within a word.

The position-aware model gave the observed strings higher probability
in both transcriptions. Its median probability for the actual first
break was about 61% in ZL and 59% in IT, compared with 58% and 60% for
the pooled model. The line prediction gain therefore does not imply
better identification of the first break in both versions. The test
also did not measure exact full-line recovery. It used related
transcriptions of repeatedly studied training pages and a fixed
alphabet for grouping transcription characters. It gives no reading
or identification of the original written signs.

Next, ask whether the same model can infer how often neighboring words
repeat when it sees only the unspaced lines. That can separate the
model's known failure to produce enough repeats from a failure to
recognize repeats in a line it has already seen.

## Frozen result

Freeze `588fa10818`. `OPENING_HIDDEN_ADVANTAGE`, independent
reverse-construction `AUDIT_PASS`. Equal physical-group means with
2,000 paired group draws and the registered .005-bit practical margin.

| Witness | Lines | Groups | Whole-line units | AGE_SEP gain, bits per unit | Paired 95% range | Negative groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 670 | 42 | 26,208 | .016444 | [.009057, .023444] | 8 |
| IT EVA | 1,467 | 44 | 60,541 | .017118 | [.012702, .021247] | 4 |

The common opening averages the pooled first-word law over all 23
possible previous-final glyphs. The tail laws are fit off-fold and the
shared count distribution uses the original fold parameters. Every
recorded-cut restriction recovered the corresponding E1205 tail
spectrum after dividing out the common opening mass. Forward prefix
and backward suffix constructions agreed on outputs and the recorded
first-cut posteriors. The 23-unit transcription alphabet admits one
parse for every concatenation of its codewords because the only proper
prefix collision is s/sh and no unit starts with h. Both decoders
matched the original grouped sequences on all admitted lines.

The criterion compares the likelihood of the entire unspaced glyph
stream under one common opening assumption. It retains the cohort
originally selected to contain at least three words, so the model
still assumes at least two tail words. The diagnostic first-cut
probabilities condition on all unspaced lines in a leaf. The gain is a
structural constraint on these fitted laws on adaptive TRAIN and does
not meet the intermediate-breakthrough standard.

Seven scientific checks passed. Producer 47.67 s, auditor 63.66 s.
The four output files total under 1 MiB. Four derived TRAIN frame and
twelve phase-specific numeric archive passes are closed. No protected
material, new raw sources, or external retrieval. See
[protocol](../experiments/E1228_UNSPACED_LINE_NO_OPENING_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE32_UNSPACED_REPEAT_DECISION.md).
