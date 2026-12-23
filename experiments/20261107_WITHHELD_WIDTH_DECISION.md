_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Next TRAIN decision — predict literal words with piece boundaries withheld

1. **Selected.** Give all laws only literal word length and line role.
   Learn the same distribution of width vectors from other folds and
   sum each complete word's probability across every supported vector.
   The laws share single-letter marginals and vector weights. Their
   difference is whether they learn co-occurrence within a piece.
   Compare whole-word prediction and the same duration and adjacency
   generation checks. A gain after integrating widths is stronger
   evidence about the specified law than a gain with widths supplied.
2. Park more artificial width placements. E1627 finds much better
   complete scores with the documented widths and smaller extra
   dependence gains overall. Placement information may supply a
   large part of the forecast.
3. Park a new exact-shape recurrence match. E1626 lacks joint support.

E009 already summed multiple unit preimages at given literal length.
Its fixed independent and contextual unit laws lost to the established
literal predictor. The new comparison uses a common finite width-vector
prior and matched letter marginals across three different within-piece
dependence laws. It does not repeat E009's model comparison. E1624
uses the same emission laws with widths supplied, and its duration
and adjacency criteria fail. E1627 further demonstrates that actual
width placements contain information about spelling. All source
observables, uncertainty and prior failures remain unchanged.

One bounded preparation and one execution on the exact E008 derived
TRAIN conversion and spans. Verify the sum over alternate width
paths and fallback without a true vector. Keep fixed generation
diagnostics and separate cohorts. No protected output, raw, image,
