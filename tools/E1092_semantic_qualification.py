import copy
from tools.E1092_semantic import check as semantic_check
def run(a,check):
    ds=[dict(anchor='ALPHA PLUS BETA MAKES ALPHABETA.',components=['ALPHA','BETA'],operation='PLUS',result='ALPHABETA'),dict(anchor='GAMMA PLUS DELTA MAKES GAMMADELTA.',components=['GAMMA','DELTA'],operation='PLUS',result='GAMMADELTA')]
    w=dict(condition='PRESENT',composition_anchor='OWNED COMBINE TWO NAMED UNITS LEFT TO RIGHT.',derivations=ds,explanation='Owned explicit complete examples, literal linkage only.')
    m=dict(primary=True,witnesses={'A':w,'B':copy.deepcopy(w)},compatible=True,explanation='Owned whole records; no independent semantic reviewer.',semantic_observers=1,identity_assessment='UNASSESSED_NOT_RECOVERED',encoder_ready=False,physical_graphics_verified=False)
    check(semantic_check(a,m)['primary'] is True)
    def rejects(z):
        try:semantic_check(a,z);got=True
        except Exception:got=False
        check(not got)
    for key,value in [('primary',1),('semantic_observers',True),('compatible',False),('identity_assessment','VERIFIED'),('encoder_ready',True),('physical_graphics_verified',True),('extra','GUESS')]:
        z=copy.deepcopy(m);z[key]=value;rejects(z)
    for role in ['A','B']:
        for key,value in [('condition','ABSENT'),('composition_anchor','GUESSED'),('composition_anchor',None),('derivations',ds[:1]),('derivations',ds+ds[:1]),('derivations',list(reversed(ds)))]:
            z=copy.deepcopy(m);z['witnesses'][role][key]=value;rejects(z)
        for key,value in [('anchor','GUESSED'),('components',['ALPHA','GUESS']),('components',['ALPHA']),('components','ALPHA'),('operation','GUESS'),('result','GUESS'),('result',True)]:
            z=copy.deepcopy(m);z['witnesses'][role]['derivations'][0][key]=value;rejects(z)
        z=copy.deepcopy(m);z['witnesses'][role]['derivations']=[copy.deepcopy(ds[0]),copy.deepcopy(ds[0])];rejects(z)
    z=copy.deepcopy(m);z['primary']=False;z['compatible']=None
    for w in z['witnesses'].values():w.update(condition='ABSENT',composition_anchor=None,derivations=[])
    check(semantic_check(a,z)['primary'] is False)
    z['primary']=None;rejects(z)
    for role in ['A','B']:
        z=copy.deepcopy(m);z['primary']=None;z['compatible']=None;z['witnesses'][role].update(condition='UNCLEAR',composition_anchor=None,derivations=[])
        check(semantic_check(a,z)['primary'] is None)
    z=copy.deepcopy(m);z['primary']=None;z['compatible']=False;check(semantic_check(a,z)['primary'] is None)
    z=copy.deepcopy(m);z['primary']=None;rejects(z)
