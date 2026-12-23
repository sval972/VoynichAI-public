# The f1r table test failed on texts whose keys were known

**Decision, 26 November 2026.** Close E2366 at calibration. The method identified the true alphabet column in one of four required Latin trials. None of the 83 eligible Voynich word types was scored. No review packet was due. The question of what the later table meant remains open.

The f1r margin places Voynich shapes between two Latin alphabets. Rather than picking out words that looked meaningful, we asked each column to predict a hidden sign between two visible ones. Twelve table entries yielded seven neighbor pairs for which the columns made different predictions and separate known Latin works supplied examples. Each neighbor pair received equal weight. The source model learned from Virgil and scholastic Latin. We then used the real spellings of Pliny and the Vulgate, rendered with known keys. The controls included the other column, near and rotated wrong keys, and guessing the single most common middle sign. [Registration and selection history](../experiments/E2366_F1R_LATIN_TABLE.md)

| Known Latin and generating column | True-column accuracy | Other column | Frequency alone | Frozen decision |
|---|---:|---:|---:|---|
| Pliny, left | 34.2% | 0.0% | 24.9% | Neither; below the 35% floor |
| Pliny, right | 67.4% | 0.0% | 78.0% | Neither; frequency wins |
| Vulgate, left | 40.9% | 0.0% | 20.5% | Left |
| Vulgate, right | 76.4% | 0.0% | 84.3% | Neither; frequency wins |

The rival column's poor performance could make the key look recoverable. The frequency comparison shows why that conclusion fails. On both right-column Latin panels the neighbors made prediction worse. On Italian encoded with the right key the method also reached 74.0%, while frequency alone reached 87.0%. Absolute accuracy offered little evidence of Latin in that setting.

Of eight wrong-key panels, seven had enough cases and gave neither column a pass. The rotated right-key Vulgate gave four usable neighbor pairs against a minimum of five. Both Italian panels rejected a Latin signature. The underlying 14 result panels preserve every middle-sign count, forecast, competitor and single-frame omission. A second implementation reconstructed the sign scanner, all forecasts, case counts, exact scores, omissions and verdicts from the same historical source forms. Eight focused tests passed across E2365 and E2366. The initial reference-only code encountered an empty competitor cell, repaired to use the registered frequency fallback before any control scores were generated. A misencoded ligature literal in the Pliny reader matched zero eligible source characters; the intended ligature also occurs zero times. Its correction was checked by reproducing the full result. [Control results](../results/E2366/calibration.json) · [Independent numerical audit](../tools/f1r_calibration_audit.py)

The test concerns a later owner's proposed table, strict readings and one Latin spelling signal. It yields no native accuracy and changes none of H001–H004 (2/5, 3/5, 3/5, 3/5). Retire the seven forecasts for this question. The next selection shifts to external manuscript evidence: whether paragraph wording can predict the color of a quire-20 marginal star when simple alternation and page conventions disagree. Count eligible exceptions, establish reliable paragraph attachments and check prior work before committing to that study. The documented f49v letter-count alternative also needs an independent counting convention and an achievable positive under its actual count stocks.
