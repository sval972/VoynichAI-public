# Cycle 32 — Does the spelling advantage survive without the first word?

E1226 found that AGE_SEP raised the probability of recorded tail masks
with counts hidden. E1227's exact decoder missed the joint recovery
criterion and still relied on the true first word. E1177 and E1150
removed some boundary or first-word information under different
profile laws. The newer position-specific comparison has yet to
predict the fully unspaced line from its start.

## Selected comparison

Use the same admitted TRAIN lines and exact original codepoint stream
with all spaces removed. The fixed grouped glyph alphabet in E1182
appears uniquely decodable on complete strings. Its only proper
codeword prefix collision is s/sh, and h cannot begin any codeword.
Before making an observation claim, prove the property for the exact
alphabet and qualify round-trip decoding with no supplied word
boundaries. This can remove the annotation dependency of the grouped
input on this admitted alphabet. It does not identify physical signs.

Give both models the same normalized first-word law, using the
unchanged POOLED_FULL word law averaged uniformly over its possible
previous-final glyphs. This is a common opening assumption with no
observed first word and no new first-word fit. At every possible
first cut, the generated word's last glyph provides the initial
context for the rest of the line. The tail uses the same off-fold
AGE_SEP or POOLED_FULL law and original shared Gamma prior on tail
counts. Sum over all first cuts, later cuts and compatible counts.
No observed count, mask, or separately supplied opening enters prediction.

The position-aware law predicts that its unspaced glyph advantage
survives the additional uncertainty about the first word. The rival
explanation is that a known first word supplied enough orientation
for the measured advantage. A miss would constrain only this common
opening law. Report first-cut probabilities and recorded-mask
posteriors separately if they can be accounted for under the same
normalized model. No optimal mask is required for the first question.

Before registration check exact TRAIN source histories, freeze the
normalized opening law and computational bounds, and qualify exact
sum-product calculations against tiny exhaustive examples. Do not
reuse E1225's failed scope or apply any new validation/protected pass.
An alternative read of ambiguous manuscript ink is a separate
physical question. This decision opens no payload.
