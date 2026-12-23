# E1809 — Width and prefix equivalences leave the edit surplus intact

## In plain language

We treated selected internal one- and two-mark spellings
as equivalent, then removed one leading q. We applied
both rules together, including to the expected spelling
frequencies. Each line could still use either complete
recorded tail with its own word breaks.

The edit surplus survived under both reference fits and
every group deletion. Treating those particular spellings
as equivalent cannot by itself make exact copying fit.
Next test whether the actual pairs of substituted symbols
are predictable across held spelling templates. Compare
separate symbol preferences with pair-specific affinities.

## Frozen evidence

**ROBUST_JOINT_SPELLING_EQUIVALENCE_EDIT_EXCESS**, **AUDIT_PASS**.
Both transformed cohorts retain 679 common strict tails,
238 discordant tails, 41 contributing groups and 71,665
guaranteed cross-line opportunities. Of those, 41,750
touch a discordant tail. The upper count is 78,511.

| Recorded tail | Known slots | Width changes | Leading q removed | Both |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 3,663 | 855 | 782 | 261 |
| IT EVA | 3,744 | 866 | 790 | 256 |

| Fixed law | Lower mean | Group range of lower bound | Deletion range |
| --- | ---: | ---: | ---: |
| ZL EVA | +.034879 | [+.013084,+.064534] | [+.024476,+.037020] |
| IT EVA | +.024037 | [+.001368,+.051588] | [+.013578,+.026239] |

The lower means and every deletion exceed .005. Compared
with the literal E1808 bounds, the ZL lower mean rises
by .000749 and the IT lower mean falls by .000272.
These are outcomes in a declared representation with
fixed original roles and classes. They concern one
specific joint equivalence, adaptive TRAIN and recorded
whole-tail choices. Physical sign identities, historical
mechanism, language and meaning remain unresolved.

Freeze `17cda95769c7482792f8311b1eb7896e84b39b65`.
Two exact E008 derived TRAIN passes closed. Producer
10.29 s, auditor 11.18 s, under 100 MB, maximum audit
delta 1.39e−17.
[Protocol](../experiments/E1809_JOINT_SPELLING_EQUIVALENCE_PROTOCOL.md)
and closure.
