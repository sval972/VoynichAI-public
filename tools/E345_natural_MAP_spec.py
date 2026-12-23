from fractions import Fraction as F
from tools.E339_natural_causal_spec import ALPHABET,LANGUAGES,GROUPS,ACTION_ALPHA,EMISSION_ALPHA,ENDING_STRENGTH,FITTED_EDIT_WEIGHT,MIN_SUPPORTED_PAIRS
ITERATIONS=16
ESTIMATORS=('HEURISTIC','STANDALONE_MAP','MIXTURE_MAP')
DENSITIES=('RAW','ENDING')+tuple(f'{e}_{d}' for e in ESTIMATORS for d in ('EDIT','LOCAL','POOL'))
PRODUCER_SECONDS=2400;AUDIT_SECONDS=5400;MATH_SECONDS=300
MARGIN=.05;AMBIGUITY_TOLERANCE=1e-8
PREVIOUS=('', 'a','z','az');TARGETS=('', 'a','z','az','za','zz')
PROFILE_ACTIONS={
 'UNIFORM':{'INTERIOR':dict.fromkeys(('COPY','DELETE','SUBSTITUTE','INSERT','STOP'),F(1,5)),'END':{'INSERT':F(1,2),'STOP':F(1,2)}},
 'ASYMMETRIC':{'INTERIOR':{'COPY':F(2,5),'DELETE':F(1,10),'SUBSTITUTE':F(1,5),'INSERT':F(1,10),'STOP':F(1,5)},'END':{'INSERT':F(1,4),'STOP':F(3,4)}},
 'COPY_HEAVY':{'INTERIOR':{'COPY':F(4,5),'DELETE':F(1,20),'SUBSTITUTE':F(1,20),'INSERT':F(1,20),'STOP':F(1,20)},'END':{'INSERT':F(1,5),'STOP':F(4,5)}}}
PROFILES={name:{**rows,'INSERT':{c:F(i+1,351) for i,c in enumerate(ALPHABET)},'SUBSTITUTE':{c:F(26-i,351) for i,c in enumerate(ALPHABET)}} for name,rows in PROFILE_ACTIONS.items()}
DATASETS={
 'EMPTY_DUPLICATE':(('', ''),('', 'z'),('', 'z'),('a','')),
 'COPY_TAIL':(('az','az'),('az','a'),('z','z'),('a','a')),
 'UNSEEN_EMISSIONS':(('a','z'),('z','a'),('az','za'),('','zz'))}
# Proper fixed source-free geometric background, never fitted to outcomes.
def background(x,y):return F(1,2)*F(1,52)**len(y)
