from fractions import Fraction as F
from tools.E295_control_spec import SOURCES,CHANNELS
OBSERVATIONS=('','a','b','x','y','z')
CASES=[dict(index=i,word_counts=wc,channel=c,observation=o) for i,(wc,c,o) in enumerate((wc,c,o) for wc in SOURCES for c in CHANNELS for o in OBSERVATIONS)]
UNICODE_SOURCE={'α':2,'ב':3,'αב':4}
UNICODE_CHANNEL=dict(units=('§','§§'),bound=2,rules=(('α','§'),('αב','§§'),('ב','§')),weights=(F(2),F(3),F(4)),background=F(1,5))
for o in ('','α','§','z'):CASES.append(dict(index=len(CASES),word_counts=UNICODE_SOURCE,channel=UNICODE_CHANNEL,observation=o))
assert len(CASES)==64
