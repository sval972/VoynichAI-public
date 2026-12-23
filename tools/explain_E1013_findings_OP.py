from pathlib import Path
import sys
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,sha
a=read('results/E1013/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass'] is True and a['secondary_prediction_pass'] is True;optima=a['projection']['optima'];identity=F(*optima[0]['score']);competitor=max(F(*e['score']) for e in optima[1:]);assert optima[0]['choices']==[[4,0]]
text='''# E1013 supplementary plain-language interpretation

**Question.** Are the eight recorded digital image/numeric-file pairs more
compatible with a fixed geometric rule than the permitted swaps?

**Approach.** Two exact implementations and a separate ledger audit compare
all16pairings. Each receives the same16orientation/binary-value choices. Raw
numeric rows, including duplicates, are mapped without interpolation. The
registered authored aggregate was received once in full and retained.

**Findings.** Both forecasts passed. The identity pairing is uniquely best
after equal refitting. Its adjusted coverage score is approximately '''+format(float(identity),'.6f')+', versus '+format(float(competitor),'.6f')+''' for the strongest wrong pairing. These decimal versions describe the already
registered exact scores; they are not accuracy estimates, probabilities, new
tests or a statistical significance claim. The unique identity choice is
orientation4/value0: no axis swap, reverse the second abstract axis, and use
binary sample0. Every recorded pair has positive adjusted coverage there.

**Limitations.** Bounding-box normalization can manufacture compatibility and
is an explicit fitted assumption. The controlled swaps reduce one ambiguity
within this pilot; they do not authenticate writing acts, physical units,
writer/character truth, time, pen events or unseen data performance. Sample0
is the chosen numerical value, not independently verified ink. No source image
or raw coordinate document was viewed. H012/native readiness, failed E813and
closed E815, source licenses/uncertainty and all old holdouts remain unchanged.
No language, cipher family, key or decipherment is established.

**Next step.** Seek a concrete independently documented acquisition/format
constraint, beginning with the already pinned repository metadata if it offers
a specific lead. Do not enlarge the geometric search or claim that the observed
axis flip establishes a physical convention. Any source reading needs its own
history review and frozen scope; source code must not be executed.

This is explanatory arithmetic and interpretation after the original aggregate,
not a new scientific forecast or replacement report. Audit SHA256: '''+sha('results/E1013/v1/independent_audit.json')+'\n'
(R/'logs/E1013_plain_language_findings.md').open('x',encoding='utf8',newline='\n').write(text)
print('E1013 explanatory note preserved using already-read optimized aggregate only.')
