from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('src/statistics/directional_length_necessities.py');dest=Path('src/statistics/word_power_necessities.py');assert not dest.exists()
t=source.read_text(encoding='utf8').split('\ndef collision_allowed_coverage')[0]
t=t.replace('def match_directional_capacity(target_length_counts,source_length_counts,max_expansion=2,direction="PLAIN_TO_NATIVE"):','def match_word_feature_capacity(target_length_counts,source_length_counts,max_expansion=2,direction="PLAIN_TO_NATIVE"):')
t=t.replace("type(k) is not int or not 1<=k<=256","not valid_feature(k)")
t=t.replace('(ell<=r<=L*ell if direction=="PLAIN_TO_NATIVE" else r<=ell<=L*r)','power_eligible(r,ell,L,direction)')
t=t.replace('[[r,ell,e[3]-e[2]]','[[list(r),list(ell),e[3]-e[2]]')
t=t.replace('target_lengths=subset,source_neighbor_lengths=neighbors','target_features=[list(x) for x in subset],source_neighbor_features=[list(x) for x in neighbors]')
t=t.replace('length_bin_assignment=assignment','feature_bin_assignment=assignment').replace('LENGTH_RELAXATION_','FEATURE_RELAXATION_')
head='''"""Repeated-block necessities under constant nonerasing word encoders."""
def word_power(sequence):
    if not isinstance(sequence,(str,list,tuple)) or not sequence or len(sequence)>256:
        raise ValueError('Nonempty bounded literal unit sequence required')
    seq=list(sequence);n=len(seq)
    for period in range(1,n+1):
        if n%period==0 and all(seq[i]==seq[i%period] for i in range(n)):
            return dict(length=n,maximal_exponent=n//period,primitive_root_length=period,primitive_root=seq[:period])
    raise AssertionError('Whole sequence must be its own root')

def valid_feature(k):
    return isinstance(k,tuple) and len(k)==2 and all(type(v) is int for v in k) and 1<=k[1]<=k[0]<=256 and k[0]%k[1]==0

def power_eligible(target,source,L,direction):
    r,en=target;ell,ep=source
    if direction=='PLAIN_TO_NATIVE':return ell<=r<=L*ell and en%ep==0
    if direction in ('NATIVE_TO_PLAIN_WITH_UD','NATIVE_TO_PLAIN_ALLOW_COLLISIONS'):return r<=ell<=L*r and ep%en==0
    raise ValueError('Declared direction required')

'''
t=head+t
t+='''
def collision_allowed_power_coverage(target,source,L=2):
    if type(L) is not int or L not in (1,2,4):raise ValueError('Qualified bound required')
    for d in [target,source]:
        if not isinstance(d,dict) or len(d)>256 or any(not valid_feature(k) or type(v) is not int or not 1<=v<=100000 for k,v in d.items()) or sum(d.values())>100000:
            raise ValueError('Bounded feature/type histogram required')
    rows=[dict(target_feature=list(r),target_types=target[r],eligible_source_features=[list(ell) for ell in sorted(source) if power_eligible(r,ell,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS')]) for r in sorted(target)]
    unsupported=[r for r in sorted(target) if not any(power_eligible(r,ell,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS') for ell in source)]
    return dict(status='FEATURE_COVERAGE_EXCLUDED' if unsupported else 'FEATURE_COVERAGE_PASSED',direction='NATIVE_TO_PLAIN_ALLOW_COLLISIONS',max_expansion=L,target_types=sum(target.values()),source_types=sum(source.values()),feature_coverage=rows,unsupported_target_features=[list(x) for x in unsupported],unsupported_target_types=sum(target[r] for r in unsupported),source_types_may_be_reused=True,no_shared_code_or_UD_or_language_established=True)
'''
dest.write_text(t,encoding='utf8')
dump(Path('logs/E660_method_derivation.json'),dict(original_path=source.as_posix(),original_sha256=sha(source),derived_path=dest.as_posix(),derived_sha256=sha(dest),original_unchanged=True,changes='Use(length,maximal exponent)bins with direction-specific divisibility;separate collision coverage;old flow structure preserved'))

