# Why the two finite criteria answer the stated codeword question

This note concerns finite strings of abstract symbols. Codewords are distinct and nonempty. It does not assume that manuscript marks are these symbols, and it does not claim a new coding-theory theorem.

## Dangling remainders

Suppose two different codeword sequences concatenate to the same finite string. Remove any common initial codewords. Their first remaining codewords differ; one must be a proper prefix of the other, otherwise the encoded strings already disagree. Cancel that prefix, leaving a nonempty suffix of the longer codeword. This is an initial remainder.

Compare the remainder with the next codeword on the shorter side. A valid equality can continue only when one is a prefix of the other; cancel the shorter and retain the unmatched suffix, switching sides when necessary. If the remainder is a codeword, the two unequal codeword sequences can finish at the same boundary. Conversely, each such comparison preserves a possible equality between partial sequences whose first codewords differ, so reaching a codeword yields an ambiguity. Every remainder stays a suffix of a codeword. Exhausting the finite reachable remainder set without reaching a codeword therefore excludes every finite ambiguity under this definition. A state cap is not exhaustion and must return CENSORED.

## Independent paired prefix paths

A state in the second construction is the literal unfinished prefix of the current codeword, including the empty prefix at a codeword boundary. On one input symbol, a path may continue a proper prefix, finish a codeword and reset to empty, or branch when both options exist. Thus accepting paths ending at empty correspond exactly to codeword segmentations of the consumed string.

Run two paths on the same input symbols and retain whether their boundary decisions have ever differed. With distinct nonempty codewords, identical boundary decisions imply identical codeword sequences. The paired state (empty, empty, different) is therefore reachable exactly when one finite string has two codeword segmentations. Ordinary breadth-first reachability exhausts this finite product. A reached state supplies an explicit two-concatenation witness; an exhausted product without it certifies unique decodability. Hitting a state cap certifies neither.

For binary codewords of length at most three, proper-prefix states are among empty, 0, 1, 00, 01, 10, 11. The product with the boundary-difference flag has at most 98 states. Nonempty proper remainders have length one or two, at most six states. These bounds explain why the registered 256/64 caps cannot truncate the complete E569 matrix if implemented correctly.

## Interpretation limits

Global unique decodability addresses every finite concatenation, independently of a word dictionary. A globally ambiguous code can still have unique readings in a restricted vocabulary, while a known code can leave two vocabulary words compatible with one observation. Recovering a codebook, locating its boundaries and choosing an intended linguistic reading are different questions. The closed word-type image adapter checks only the exact word-type image under its declared assumption; it does not allocate meanings to ordered occurrences or validate an open vocabulary.

## Plain-language explanation

**Question.** Can one string of marks be divided into codewords in two ways?

**Approach.** One checker follows unmatched leftovers; the other follows two possible divisions of the same string.

**Finding to test.** Both finite procedures should agree, and any claimed ambiguity must include two explicit ways to produce the same marks.

**Limitations.** These are abstract codes, not identified Voynich characters or words.

**Next step.** Check both procedures on every registered small binary codebook, then keep encoding-rule recovery separate from reading ambiguity in constructed controls.
