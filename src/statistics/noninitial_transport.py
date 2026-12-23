"""Frozen observed-tail transport; no fit or first-word/y-bit feature."""
import json,math
from collections import defaultdict
from src.statistics.shared_count_transport import metadata_prefix,logmean
from src.statistics.profile_joint_generation import count_log
from src.statistics.persistent_profiles import mixtures

MODELS=('FULL_PROFILE','EMISSION_MAIN_EFFECT')
PROJECTION='all-noninitial-base-plus-q-firstword-integrated-v1'

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('Duplicate JSON field')
        d[k]=v
    return d

def admit(e,scope,split):
    if e['group'] not in scope['groups'] or e['page'] not in scope['pages'] or split[e['group']]['split']!='validation' or e['page'] not in split[e['group']]['pages']:raise ValueError('Outside exact derived-VAL scope')

def project(lines,scope,split,alphabet):
    histories={};source_loci={};locus_sources={};total=0
    for number,raw in enumerate(lines):
        total+=len(raw)
        if total>64*1024**2:raise ValueError('Decompressed source cap')
        meta=metadata_prefix(raw);admit(meta,scope,split) # BEFORE spelling JSON decode
        e=json.loads(raw,object_pairs_hook=unique)
        if set(e)!={'source_index','locus','index','page','group','base','role','q','y','excluded','analysis_role'} or any(e[k]!=v for k,v in meta.items()):raise ValueError('Original schema/identity mismatch')
        if e['analysis_role']!='validation' or type(e['q']) is not bool or type(e['excluded']) is not bool or not isinstance(e['base'],list) or any(type(u)!=str or len(u)!=1 for u in e['base']) or e['excluded']!=(not e['base']):raise ValueError('Original occurrence schema')
        # y and role are decoded, NEVER used for a prediction or inclusion decision.
        word=('q' if e['q'] else '')+''.join(e['base'])
        if not word or set(word)-set(alphabet):raise ValueError('Unrepresented target; no drop/alphabet repair')
        key=(meta['source_index'],meta['locus']);identity={k:meta[k] for k in ('source_index','locus','page','group')}
        if source_loci.setdefault(key[0],key[1])!=key[1] or locus_sources.setdefault(key[1],key[0])!=key[0]:raise ValueError('Repeated identity')
        histories.setdefault(key,[]).append((number,meta['index'],identity,word))
    result=[]
    for key,items in histories.items():
        positions=[i[0] for i in items];indices=[i[1] for i in items];K=len(items)+1
        if positions!=list(range(min(positions),max(positions)+1)) or indices!=list(range(1,K)) or not 3<=K<=64 or any(x[2]!=items[0][2] for x in items):raise ValueError('Noncontiguous or unsupported original line')
        ws=[x[3] for x in items]
        result.append(dict(**items[0][2],K=K,tail=' '.join(ws),observed_glyphs=sum(map(len,ws)),original_derived_start=min(positions),original_derived_end_exclusive=max(positions)+1,analysis_role='validation',firstword_or_y_bit_given=False))
    return sorted(result,key=lambda r:(r['source_index'],r['locus']))

def evaluate(rows,folds):
    if len(folds)!=5 or [x['fold'] for x in folds]!=list(range(5)):raise ValueError('Five fixed group-level model choices')
    parts=[]
    for f in folds:
        common=count_log([r['K'] for r in rows],f['mu'])
        style={m:mixtures([r['component_log_probabilities'][str(f['fold'])][m] for r in rows],f['prior_A'])['GROUP_STYLE'] for m in MODELS}
        parts.append(dict(fold=f['fold'],common_count_log_probability=common,conditional_style_log_probabilities=style,full_group_log_probabilities={m:common+v for m,v in style.items()}))
    integrated={m:logmean([p['full_group_log_probabilities'][m] for p in parts]) for m in MODELS}
    return dict(folds=parts,full_observed_record_log_probabilities=integrated,gain_bits=(integrated[MODELS[0]]-integrated[MODELS[1]])/math.log(2))

def require_scope(prep,code_sha,model_sha,approval):
    if not isinstance(approval,dict) or approval.get('status')!='APPROVED_BY_HUMAN':raise PermissionError('New protected spelling projection needs scope-bound human authorization')
    expected=dict(protocol_sha256=prep['protocol_sha256'],code_freeze_sha256=code_sha,model_freeze_sha256=model_sha,groups=prep['groups'],pages=prep['pages'],sources=prep['sources'],projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1)
    if any(approval.get(k)!=v for k,v in expected.items()) or not approval.get('human_instruction','').strip():raise PermissionError('Authorization does not match exact frozen scope')
    return True
