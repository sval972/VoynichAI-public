_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E280: historical wildcard candidate census

The complete search and independent audit pass, but the registered joint operational budget fails. No historical fitting, held-page decoding or native analysis was performed. [Protocol](../experiments/E280_wildcard_training_resource_protocol.md); [validation](../results/E280/v1/validation.json).

## Question and scope

Can we remove supplied abbreviation expansion spellings while retaining manageable, complete historical candidate sets? The five existing E278 selections supply 500 training occurrences grouped into 400 observed strings. Literal letter identities, known marker surfaces, a closed expanded-word dictionary and language identity remain supplied. Maximum consumption eight is informed by earlier development inspection. This is not unsupervised source discovery.

Every mark can stand for any one to eight original characters. We retain every compatible dictionary word and its exact count-plus-one-half source-prior mass. Resource exhaustion and genuine zero support are separate outcomes. Training source-word frequencies contain aggregate editorial information; occurrence-level original words or expansion paths do not control inverse eligibility.

## Registered results

| Prediction | Outcome |
|---|---|
| All 400 groups complete without resource limits | PASS: 400 complete, zero resource limits |
| Every selected training observation supported | PASS: zero empty sets; a schema check rather than semantic evidence |
| Maximum candidates at most 10,000 and total at most 500,000 | FAIL: maximum 12,675; total 129,788 |

The most permissive observation accepts an entire 12,675-word fold dictionary. There are 129,788 candidate bindings in total; the largest visited inverse search has 58,174 states. Fold dictionaries contain 11,593–12,675 words. The producer took 7.959 seconds, and the independent audit took 72.707 seconds including prior-seal checks. Operational failure is preserved; no candidate restriction or larger post-hoc threshold is adopted.

## Independent verification and limitations

The audit reconstructs all source selections, marker inventories, word counts and exact prior sums. It scans every fold dictionary with a separate literal/wildcard Boolean segmentation recurrence, without the producer trie or channel. All 400 complete candidate sets and 129,788 positive bindings agree across 4,772,314 dictionary membership checks. Independent exhaustive fixtures cover 4,584 word/output cases; the producer's 24 qualified scientific fixtures pass. Unique-prefix counting checks trie sizes; timings are retained as measured values, not deterministic predictions.


No candidate recovery score, expansion spelling, source language or Voynich reading follows. A closed dictionary excludes new words, and a length-only mark cannot distinguish all spellings. Support can increase merely because the model becomes permissive.

## Next architecture

Register a separate qualification of shared-prefix marginalization, which sums original-word/path probabilities on a dictionary graph rather than repeatedly walking each complete word. Partition prefixes by total original length so the remaining-length action normalization stays correct. Preserve literal/marker collisions, compound marks, empty originals, full candidate alternatives and explicit resource exceptions. This changes execution architecture, not candidate eligibility. Only after source-free independent qualification should a new historical fit be registered.

## Plain-language explanation

**Question.** How difficult is it to search for original words when we stop telling the model what each abbreviation means?

**Approach.** I allowed each known mark to replace any short stretch of letters, searched the complete training dictionary, and checked the answers using a separately written search.

**Findings.** The search is fast and correct. However, one short observation can match every word in the dictionary. That is ambiguity, not a discovered reading, and it fails the candidate-size budget we set beforehand.

**Limitations.** We still know ordinary letter values, marks and the source language in this historical control. We do not have those advantages for Voynich. No manuscript text was deciphered here.

**Next step.** Build and independently check a method that can score many shared word prefixes together. Then test whether learning mark lengths actually recovers historical originals and predicts the observed text.
