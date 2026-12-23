# How much of a match can either recording recover?

21 December · [Scope](../../experiments/E2420_PASSAGE.md) · [Opportunity arithmetic](../../tools/passage_coverage.py) · Per side and gathering · Exact cross-gathering pair coverage

## Coverage before match outcomes

Among 2,979 distinct addresses IT lacks one, with no ambiguous address or disagreement in ordinary record kind among paired addresses. IT retained 2,491 and ZL 1,924. Both retained 1,914. Every line is a possible query and a possible donor to every other gathering. Equal opportunities do not imply identical content.

|Reading|Locator|Interrupted or linked|Annotation|Under three slots|Other quality|Under 15 characters|Retained strict|Spacing waiver|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|IT|36|370|0|28|32|21|2,491|0|
|ZL|36|371|26|29|573|20|1,081|843|

These are first exclusions. The separate nonliteral and flag columns can overlap them. There are 47 and 715 nonliteral rows respectively, including 47 and 119 illegible and 0 and 435 with alternatives. An uncertain cut alone could survive. No gap was bridged.

For each gathering multiply its eligible line count by the eligible count outside it. At book level divide the sum by two. Independent enumeration agrees. Of 3,728,694 raw cross-gathering pairs, 2,466,607 are eligible in IT, 1,451,523 in ZL and 1,434,620 in both. The fraction of the eligible union available twice is exactly 1,434,620/2,483,510 (57.77%). A lower bound requiring identical record kinds and an upper allowing any shared address coincide in all gatherings. They range from 48.56% at 19 to 63.33% at 14. The table supplies separate numerators and denominators. This is an opportunity bound, with no guarantee of comparable legibility.

Even if the text were identical, consider four different gatherings with one line each. Two lines repeat the same 15 characters and the other two are distinct. Keeping both copies and one other gives 2/3 hits. Losing one copy instead gives 0/3. Correlated losses around a repeated form can make readings diverge even at equal sample size.

## Artificial controls

[Generator](../../tools/passage_inventions.py) · Means and sample SD over 20 corpora per case · Raw receipts for independent, template, 1% and 5% cases.

Each draw has 400 lines over eight equal gatherings. Ten control draws per law and recording. The same seeds pair the laws across representations for a given mechanism and draw. Shared word edges and only 32 identities make chance matches plentiful. Each planting uses one donor and one receiver and starts inside the second word at zero-based character 7, ending at exclusive position 22. The noise version adds 2% independent letter changes after moving spaces.

|Process|Lines with hits|Trigram control|Word control|Word control after moving cuts|Other matched pairs|Other pairs touching a designated line|Most lines sharing a span|
|---|---:|---:|---:|---:|---:|---:|---:|
|Independent|190.80|189.80|190.12|193.05|131.95|0|3.05|
|Positional template|389.85|265.06|272.60|314.16|44,922.70|0|294.60|
|4 designated lines|188.65|191.96|190.56|190.40|126.80|2.20|3.10|
|20 designated lines|199.25|190.81|190.37|191.35|127.15|12.75|3.15|

With and without moving spaces every original line-pair set agreed and all 40 and 200 designated pairs matched at the planted starts. With noise 24/40 and 115/200 matched at those starts. Searching the full pair recovered 24/40 and 125/200. Mean other matching pairs under noise were 79.90 and 79.25, with 1.55 and 8.40 incident to a planted line. Recovery does not identify the cause of a match. No planted pair was required to be unmatched before insertion. The template has independent slot choices conditioned on position, with no passage copying, yet dominates both comparisons. Moving cuts alone can change the word benchmark sharply. This is a demonstration of mechanisms on small corpora, with no attempt to estimate full-screen detection rates.
