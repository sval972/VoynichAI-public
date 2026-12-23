_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can an initial addition still be detected after dropping repeated pairs?

20 December 2026 · **Yes on this exposed Irish practice material, as an association.** After deleting every repeated pair across TRAIN, 114 variable bases favor the preceding-vowel cue and five favor the opposite direction. Among 74 variable bases with the exact lemma and both spellings independently attested in this selection, the split is 71 to three. A single preceding letter chosen on other bases recovers a weaker signal. A lexical choice can generate the same surface evidence. No independent writing mechanism or historical transfer follows.


## What the surface comparison retained

Only [Irish IDT r2.19 TRAIN](https://github.com/UniversalDependencies/UD_Irish-IDT/tree/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8) under CC BY-SA 3.0. Raw UTF-8 first. All 4,005 sentence texts reconstructed exactly, preserving token order and spacing. No multiword ranges or empty nodes. Fixed multiword expressions expressed as individual words remain as written. No identities with a missing lemma among admitted pairs. No grammatical label, lemma or feature determined which pair repeats.

**No document catalogue.** Only text and sentence IDs are given. The IDs run from 906 to 4910 without gaps. The [README](https://github.com/UniversalDependencies/UD_Irish-IDT/blob/a0f9f5aca253e793be73af2daf566fe3ff4e4aa8/README.txt) separates 2,019 TRAIN sentences in the earlier NCII portion and 1,986 in the public administration expansion. These are broad provenance pools. Neither identifies independent documents. All recurrence calculations therefore use **one whole-training unit**. Two texts can lose their sole occurrences of a pair because it recurs across texts. The page analogue remains unknown.

Of 95,881 tokens, 84,483 were structurally clear alphabetic words after NFC and lowercase. Exclusive barriers in priority order were three unclear metadata records, 1,161 tokens with apostrophes including elisions, 823 with dashes, 1,010 with digits, and 8,401 other nonalphabetic tokens. POS punctuation totals 8,993 separately. Preserve sentence starts and original neighbors. Of 91,876 consecutive opportunities, 9,408 lacked an ordinary space, 5,395 then lacked a usable left word, 2,455 lacked a usable right word and 48,428 had a different opening. No adjacency created across a gap.

For the remaining 26,190 positions, a mark means literal initial h immediately followed by one of a e i o u á é í ó ú. A plain opening starts directly with one of those vowels. Remove one such h from **either** member for the ordered key. Never merge hyphenated forms. The cue is whether the original left word ends in that vowel class. Within a right base with n slots, y cues, m marks and t cue-mark coincidences the centered contribution is t−ym/n. Positive means the marked proportion is higher after the cue when both cue states exist.

| Retained positions | Slots | Cues | Marks | Coincidences | Centered sum |
|---|---:|---:|---:|---:|---:|
| All | 26,190 | 9,205 | 799 | 745 | 265.692 |
| One per key, expectation | 14,148 | 5,346 | 363 | 320.5 | 115.843 |
| Only keys occurring once | 10,992 | 4,196 | 264 | 226 | 67.413 |

| Retention | Bases | ≥2 slots | Both spellings | Variable cells | Slots in variable cells | Width | Size | Power |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All |1,552|744|184|170|7,489|454|.009333|.999956|
| One, expectation |1,552|660|181.67|168.67|3,167.17|209.5|.008187|.981855|
| Unique only |1,456|580|127|119|1,905|127|.007746|.858719|

There is one cell per stripped right base. Both cue states and both spellings must vary for width min(y,n−y,m,n−m)>0. Zero-width cells number 1,382, an expected 1,383.33 and 1,337 respectively. [Fixed power arithmetic](UNIQUE_JUNCTION_POWER.md) uses the largest inclusive upper tail with size ≤.01 under the doubled allocation law and its probability under fourfold odds, conditioning on the retained margins. No historical roles, fitted multiplier, observed significance test or assumption that the Irish source follows either law. Power here measures design opportunity. The three rosters are dependent.

There are 3,156 repeated keys and 104 of those have a marked target. Only ten keys offer both mark states. One independent uniform choice within each key leaves its cue fixed. The first simple computation declined a conservative cost estimate. Reusing constant factors and common prefix products required 291,156 coefficient products within the four-million cap. The average uses 512 relevant margin combinations, checked against 1,024 explicit mixed-key choices, including deterministic cells, without evaluating power at mean margins.

Deleting all repeats loses 15,198 slots, 535 marks, 51 variable cells and 327 width units. The four repeated keys with most marks contribute 60, 49, 41 and 39 marks, all cued and tagged. Only the second and fourth meet the literal-lemma plus plain-attestation check throughout. The largest **centered key** contributions are +27.75, +22.10, +17.14 and +9.75. Their respective frequencies are 49, 39, 60 and 13. Other keys within one base can offset those contributions. No spelling or text excerpt is needed. Removal changes the evidence and its composition. It cannot diagnose copying.

## Annotation audit after selection

[Irish Form documentation](https://universaldependencies.org/ga/feat/Form.html#hpref-h-prefix) describes h-prefixing. The [provider](https://universaldependencies.org/treebanks/ga_idt/index.html) records manual lemmas and automatically generated features with corrections. Neither the original surface nor its environment was withheld during annotation. The precise HPref decision procedure could not be verified. A label inferred from spelling cannot validate that spelling independently.

Across ordinary words including sentence starts, 814 literal marked uses on 307 bases and 28,801 plain uses on 1,618 bases. Of the 814 marks, 598 have an observed plain form with the same lemma, nine have plain attestations with other lemmas only and 207 lack an attested plain lemma. Of 343 matching the stripped spelling as lemma, 316 on 106 bases also have plain attestation with that lemma. All 316 carry HPref. Of 734 HPref labels, none combined with another Form value, 729 match the alphabetic pattern, five fail the dash filter and four of the 729 lack an eligible preceding pair. Three tokens of any kind start with h immediately followed by a dash. The five dash exclusions need not have that exact opening.

Each tuple below is **occurrences / bases / distinct stripped predecessor forms / sentences**. The NCII column counts occurrences in the earlier source pool for all then unique, with the balance from the expansion. Rows overlap. Plain attestations here can come from anywhere in TRAIN. A lemma equal to the h-spelling is evidence for lexical h, subject to annotation quality.

| Target check | All | Unique | NCII all / unique |
|---|---|---|---:|
| Surface h |799 / 299 / 74 / 696|264 / 239 / 67 / 244|329 / 141|
| Plain vowel |25,391 / 1,437 / 6,249 / 3,847|10,728 / 1,344 / 5,854 / 3,282|11,548 / 5,785|
| h with HPref |725 / 256 / 31 / 636|215 / 199 / 28 / 200|289 / 104|
| h without HPref |74 / 43 / 47 / 70|49 / 40 / 42 / 47|40 / 37|
| Lemma equals h-form |71 / 41 / 45 / 67|48 / 39 / 41 / 46|38 / 37|
| Same lemma plain |594 / 182 / 28 / 533|145 / 131 / 25 / 137|227 / 63|
| Plain with other lemma only |8 / 6 / 7 / 8|8 / 6 / 7 / 8|5 / 5|
| Plain unattested |197 / 111 / 50 / 188|111 / 102 / 46 / 110|97 / 80|
| Lemma equals base with plain attestation |313 / 106 / 24 / 296|92 / 84 / 21 / 90|131 / 43|
| Same check, neither spelling has multiple lemmas |310 / 103 / 24 / 293|89 / 81 / 21 / 87|129 / 41|

Of 725 tagged h targets 719 have a vowel predecessor, versus 26/74 without the tag. No tagged case has the full h-form as lemma. Three untagged cases have lemmas different from that full form. A lemma different from the remainder (385 tagged slots) can reflect inflection. Among marked pairs 43 h-form uses on two bases have multiple recorded lemmas for that spelling, and 20 uses on nine bases have multiple lemmas for the plain spelling. Case or normalization affects 260 marked forms including 66 starting with uppercase H. In the file four lemmas and zero UPOS tags are missing, with 26,320 blank feature bundles. No admitted h target has a blank bundle.

**Require both variants inside the selected pair roster.** Holding the lemma fixed as well gives 179 base-lemma combinations on 178 bases with both spellings, 165 variable with signs 163 positive and two negative. Singleton filtering leaves 123 combinations on 122 bases, 115 variable with signs 112 and three. Requiring lemma exactly equal to the remainder leaves 104 matched bases, 97 variable (96 and one) before filtering, 77 matched, 74 variable (71 and three) after. Also requiring a single recorded lemma on each spelling leaves 94 variable (93 and one) and 71 (68 and three). These support a descriptive alternation. Editorial dependence, homographs and inflection prevent a blind grade of productive insertion.

**Spelling quality.** Recorded flags on either member include 174 abbreviation, 221 foreign and 69 X-tag pairs. These tag categories can overlap. Structural uncertainty was excluded up front. A subsequent quality check treated any Typo=Yes flag on either side as a barrier without letting any repeated key become unique. It removed 111 positions overall and 106 singletons, including one tagged marked position. Variable cells / width / benchmark power become 169 / 452 / .999945 and 118 / 126 / .830333. This additional check was made after inspecting flag counts and did not define the tag-blind inventory.

## Can a reader learn the cue on other bases?

For each held right base, rank preceding final characters on **all other bases** by the sum of their individual centered contributions. Choose the largest strictly positive sum, breaking exact ties by Unicode scalar order. No denominator, label or opening of the held base enters this choice. Stripping a held h also when it is a left neighbor preserves its key and its final character. All held types received a choice. On all slots the choice was e in 1,551 folds and a in one. On singletons it was e in every fold. This grants the right-hand opening definition and stripped identities, so it does not discover a vowel inventory from scratch.

The omissions independently remove every use of the roster's most frequent right base or every left use of its most frequent literal predecessor. Removing both versions of that predecessor on the left makes the same deletion here. “Either role” removes every pair containing its stripped base. Keep the initial singleton decisions. Both most frequent right bases have zero marks. Signs include only bases seeing both cue states. Ties include constant openings. The last column is the largest positive held-base contribution.

| Roster and omission | Rule | Slots | Bases | Both cues | Variable | + / − / tie | Held sum | Largest |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Vowels |26190|1552|473|170|166 / 4 / 303|265.692|26.451|
| All | Learned |26190|1552|242|106|83 / 23 / 136|86.199|8.310|
| Omit right | Vowels |22503|1551|472|170|166 / 4 / 302|265.692|26.451|
| Omit right | Learned |22503|1551|241|106|83 / 23 / 135|86.199|8.310|
| Omit left | Vowels |25305|1484|463|167|164 / 3 / 296|254.590|26.451|
| Omit left | Learned |25305|1484|242|106|83 / 23 / 136|84.135|8.304|
| Either role | Vowels |23037|1483|462|167|164 / 3 / 295|254.590|26.451|
| Either role | Learned |23037|1483|241|106|83 / 23 / 135|84.135|8.304|
| Unique | Vowels |10992|1456|412|119|114 / 5 / 293|67.413|1.333|
| Unique | Learned |10992|1456|205|75|59 / 16 / 130|38.919|.929|
| Unique omit right | Vowels |9868|1455|411|119|114 / 5 / 293|67.413|1.333|
| Unique omit right | Learned |9868|1455|204|75|59 / 16 / 129|38.919|.929|
| Unique omit left | Vowels |10854|1390|400|115|111 / 4 / 285|65.231|1.333|
| Unique omit left | Learned |10854|1390|205|75|59 / 16 / 130|38.553|.929|
| Unique either role | Vowels |9764|1389|399|115|111 / 4 / 284|65.231|1.333|
| Unique either role | Learned |9764|1389|204|75|59 / 16 / 129|38.553|.929|

Learning one letter leaves many bases with no cue contrast. No single positive term carries either total. Folds share nearly all training material and slots can overlap. The held-bit invariance applies to the original and singleton rosters. Choosing a deletion by literal predecessor frequency could itself depend on how earlier targets are spelled, so the omission rows are descriptive influence checks only. These figures describe signed contrasts, not independent successes or a forecast of a whole word.

## Falsification and scope

In a two-base invention give each base one marked example after a different vowel and one plain example after a consonant. Either insert h by rule or select separate lexical entries including h unchanged. Identical surface and cue tables give centered sum one for the vowel class and zero for the learned letter. Changing only the underlying lemmas separates the stories if those lemmas are trustworthy and link genuinely related forms. Even common lemmas permit memorized variants. In a second example the held base has two marked uses after e, a plain use after a and another after a consonant. A learner trained on a different base favoring a gives **negative** direction there although the class is positive. A 20-copy key, pure abstention and all 64 toggles in overlapping positions were checked independently.

[Sanskrit E723](E723_DCS_JUNCTION_PAIR_READINESS_REPORT.md), [E724](E724_JUNCTION_LOCAL_SHAPE_REPORT.md) and [E725](E725_END_REWRITE_FORECAST_REPORT.md) separated supplied analyses from surface readings, checked edit localization and found poor transfer for end changes. [E1251](E1251_HISTORICAL_RETENTION_REPORT.md) used editor-identified abbreviations for cross-line agreement. [E1112](E1112_PRODUCTIVE_Q_WORD_REPORT.md) and [E1116](E1116_UNSEEN_BASE_TRANSFER_REPORT.md) evaluated full-word models and novel remainders. [E1449](E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) tested new combinations outside fitting groups. [E1995](E1995_REPEATED_REMAINDER_OPENINGS_REPORT.md) tested shared first signs at fixed remainders. None supplies the external same-lemma evidence here. The [unique-pair design](UNIQUE_JUNCTIONS.md) stays parked.


Reproduce with Python `-I -B -S` and [the checker](../tools/check_irish_train_prefix.py) argument `invented` first, then [surface](../tools/irish_train_prefix.py), checker and [annotation audit](../tools/irish_prefix_evidence.py) each with `train`. Separate cursor alignment, normalized slot and pair comparison, recurrence weights, independent tails and determinant-based contrast checks passed. No corpus excerpts or source files in Git.
