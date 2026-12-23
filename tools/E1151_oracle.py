"""Separate byte-prefix projection, row-product and group-mixture audit."""
import json,math
from collections import defaultdict
from tools.E1135_oracle import prefix,exact_logs
from tools.E1150_oracle import score
from tools.E1142_profile_oracle import integrated
from tools.E1144_oracle import count_log
from src.statistics.noninitial_transport import MODELS

def project(lines,scope,split,alphabet):
    groups={};ids={};loci={};total=0
    def pairs(items):
        names=[k for k,v in items];assert len(names)==len(set(names));return dict(items)
    for j,line in enumerate(lines):
        total+=len(line);assert total<=64*1024**2
        meta=prefix(line);assert meta['group'] in scope['groups'] and meta['page'] in scope['pages'] and split[meta['group']]['split']=='validation' and meta['page'] in split[meta['group']]['pages']
        e=json.loads(line,object_pairs_hook=pairs);assert set(e)==set(('source_index','locus','index','page','group','base','role','q','y','excluded','analysis_role')) and all(e[k]==v for k,v in meta.items());assert e['analysis_role']=='validation' and type(e['q']) is bool and type(e['excluded']) is bool and e['excluded']==(e['base']==[]) and isinstance(e['base'],list) and all(type(u)is str and len(u)==1 for u in e['base'])
        w=('q' if e['q'] else '')+''.join(e['base']);assert w and set(w)<=set(alphabet)
        ident={k:meta[k] for k in ('source_index','locus','page','group')};key=meta['source_index'],meta['locus'];assert ids.setdefault(key[0],key[1])==key[1] and loci.setdefault(key[1],key[0])==key[0];groups.setdefault(key,[]).append((j,meta['index'],ident,w))
    rows=[]
    for key,xs in sorted(groups.items()):
        K=len(xs)+1;assert 3<=K<=64 and [x[1] for x in xs]==list(range(1,K)) and [x[0] for x in xs]==list(range(xs[0][0],xs[-1][0]+1)) and all(x[2]==xs[0][2] for x in xs)
        rows.append(dict(**xs[0][2],K=K,tail=' '.join(x[3] for x in xs),observed_glyphs=sum(len(x[3]) for x in xs),original_derived_start=xs[0][0],original_derived_end_exclusive=xs[-1][0]+1,analysis_role='validation',firstword_or_y_bit_given=False))
    return rows

def evaluate(rows,folds):
    parts=[]
    for f in folds:
        common=count_log([r['K'] for r in rows],f['mu']);style={m:integrated([r['component_log_probabilities'][str(f['fold'])][m] for r in rows],f['prior_A'])['GROUP_STYLE'] for m in MODELS};parts.append(dict(fold=f['fold'],common_count_log_probability=common,conditional_style_log_probabilities=style,full_group_log_probabilities={m:common+s for m,s in style.items()}))
    values={}
    for m in MODELS:
        xs=[p['full_group_log_probabilities'][m] for p in parts];top=max(xs);values[m]=top+math.log(sum(math.exp(x-top) for x in xs)/5)
    return dict(folds=parts,full_observed_record_log_probabilities=values,gain_bits=(values[MODELS[0]]-values[MODELS[1]])/math.log(2))
