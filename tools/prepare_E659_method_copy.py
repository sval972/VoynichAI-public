from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import sha,dump
src=Path('src/statistics/length_capacity_matching.py')
dest=Path('src/statistics/directional_length_necessities.py');assert not dest.exists()
t=src.read_text(encoding='utf8').replace('def match_length_capacity(target_length_counts,source_length_counts,max_expansion=2):','def match_directional_capacity(target_length_counts,source_length_counts,max_expansion=2,direction="PLAIN_TO_NATIVE"):\n    if direction not in ("PLAIN_TO_NATIVE","NATIVE_TO_PLAIN_WITH_UD"):raise ValueError("Matching requires explicit word-injective necessity")')
t=t.replace('if ell<=r<=L*ell:references','if (ell<=r<=L*ell if direction=="PLAIN_TO_NATIVE" else r<=ell<=L*r):references')
t=t.replace('any(ell<=r<=L*ell for r in subset)','any((ell<=r<=L*ell if direction=="PLAIN_TO_NATIVE" else r<=ell<=L*r) for r in subset)')
t=t.replace("return dict(status='LENGTH_RELAXATION_FEASIBLE'","return dict(direction=direction,status='LENGTH_RELAXATION_FEASIBLE'")
t+='''
def collision_allowed_coverage(target_length_counts,source_length_counts,max_expansion=2):
    L=max_expansion
    if type(L) is not int or L not in (1,2,4):raise ValueError('Bound1/2/4required')
    for d in [target_length_counts,source_length_counts]:
        if not isinstance(d,dict) or len(d)>256 or any(type(k) is not int or not 1<=k<=256 or type(v) is not int or not 1<=v<=100000 for k,v in d.items()) or sum(d.values())>100000:
            raise ValueError('Bounded positive type-length counts')
    target=target_length_counts;source=source_length_counts
    coverage=[dict(target_length=r,target_types=target[r],eligible_source_lengths=sorted(ell for ell in source if r<=ell<=L*r)) for r in sorted(target)]
    unsupported=[d['target_length'] for d in coverage if not d['eligible_source_lengths']]
    return dict(status='LENGTH_COVERAGE_EXCLUDED' if unsupported else 'LENGTH_COVERAGE_PASSED',direction='NATIVE_TO_PLAIN_ALLOW_COLLISIONS',max_expansion=L,target_types=sum(target.values()),source_types=sum(source.values()),length_coverage=coverage,unsupported_target_lengths=unsupported,unsupported_target_types=sum(target[r] for r in unsupported),source_types_may_be_reused=True,no_shared_code_or_UD_or_language_established=True)
'''
dest.write_text(t,encoding='utf8')
dump(Path('logs/E659_method_derivation.json'),dict(original_path=src.as_posix(),original_sha256=sha(src),derived_path=dest.as_posix(),derived_sha256=sha(dest),old_source_unchanged=True,changes='Explicit reverse eligibility plus separate collision-allowed coverage; no source reuse capacity imposed on non-UDdecoder'))

