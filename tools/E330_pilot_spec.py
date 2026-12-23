from fractions import Fraction as F
GROUPS=('f69','f80','f88','f95')
VIEWS=('ZL_strict-v1','IT_strict-v1')
MAPPINGS={'RAW':{},'ABBREV_A':{'f':'te','p':'ke'},'ABBREV_B':{'f':'ke','p':'te'},'ALLOGRAPH_A':{'f':'t','p':'k'},'ALLOGRAPH_B':{'f':'k','p':'t'}}
KINDS=('ADDITIVE','BACKOFF')
ALPHA=F(1,10);STRENGTH=F(20);TOLERANCE=1e-10
MIN_SUPPORTED_GROUPS=3;MIN_TOKENS_PER_GROUP=25;MIN_MARKED_TOKENS=10
