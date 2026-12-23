from fractions import Fraction as F
from tools.E269_control_spec import encode
ALPHABET='aefkpt';ALPHA=F(1,10);STRENGTH=F(20);ROLES=('FIRST','OTHER')
TOY=(('fa','FIRST'),('tea','FIRST'),('pa','OTHER'),('kea','OTHER'),('ff','OTHER'),('kte','FIRST'))
MAPPINGS={'RAW':{},'ABBREV_A':{'f':'te','p':'ke'},'ABBREV_B':{'f':'ke','p':'te'},'ALLOGRAPH_A':{'f':'t','p':'k'},'ALLOGRAPH_B':{'f':'k','p':'t'}}
