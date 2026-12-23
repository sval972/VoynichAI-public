"""Exact best projected strings in a literal supplied lattice, with tie retention."""
from fractions import Fraction
from copy import deepcopy
from src.statistics.exact_char_prior import EOS,fraction_record
from src.statistics.answer_count_projection import project_string
def rank_literal_lattice(lattice,prior):
    partial=any(a['output'] is None for l in lattice['layers'] for a in l['arcs'])
    if partial!=lattice['any_reachable_unknown']:raise ValueError('Inconsistent supplied unknown flag')
    if partial:return dict(status='ABSTAIN_PARTIAL',best_score=None,top_projected_strings=[],top_certificates=[],frontiers=[])
    states={(lattice['initial_state'],prior.initial()):dict(score=Fraction(1),witnesses=[dict(text='',path=[])])};frontiers=[]
    for layer in lattice['layers']:
        new={};transitions=0
        for (memory,context),data in sorted(states.items()):
            for ai,arc in enumerate(layer['arcs']):
                if arc['before']!=memory:continue
                output=project_string(arc['output'],'LETTER_LITERAL_FOLD_V1');after,factor=prior.chunk(context,output);destination=(arc['after'],after);score=data['score']*factor;transitions+=1
                if destination not in new or score>new[destination]['score']:new[destination]=dict(score=score,witnesses=[])
                if score==new[destination]['score']:
                    for witness in data['witnesses']:
                        text=witness['text']+output
                        if len(new[destination]['witnesses'])<2 and all(w['text']!=text for w in new[destination]['witnesses']):new[destination]['witnesses'].append(dict(text=text,path=witness['path']+[dict(position=layer['position'],arc_index=ai,projected_output=output,lm_context_before=list(context),lm_context_after=list(after),chunk_factor=fraction_record(factor))]))
        if not new:raise ValueError('Complete literal source lattice has no path')
        states=new;frontiers.append(dict(position=layer['position'],states=len(new),transitions_considered=transitions))
    best=None;certificates=[]
    for (memory,context),data in sorted(states.items()):
        eos=prior.probability(context,EOS);score=data['score']*eos
        if best is None or score>best:best=score;certificates=[]
        if score==best:
            for witness in data['witnesses']:
                if len(certificates)<2 and all(c['projected_string']!=witness['text'] for c in certificates):certificates.append(dict(projected_string=witness['text'],path=witness['path'],final_lm_context=list(context),eos_factor=fraction_record(eos)))
    if best is None or not certificates:raise ValueError('Missing exact prior optimum')
    return dict(status='UNIQUE_PRIOR_TOP' if len(certificates)==1 else 'AMBIGUOUS_PRIOR_TOP',best_score=fraction_record(best),top_projected_strings=[c['projected_string'] for c in certificates],top_certificates=certificates,frontiers=frontiers,exact_no_beam=True,no_key_or_language_recovery_claim=True)

def rank_source_rows(sources,priors,should_stop=None):
    """Yield complete joint-model rows so a caller can journal each checkpoint."""
    for row in sources:
        if should_stop is not None and should_stop():return
        yield dict(row_index=row['row_index'],parent_pair=deepcopy(row['parent_pair']),source_projected_uniqueness=row['source_projected_summary']['projected_uniqueness'],prior_predictions={name:rank_literal_lattice(row['lattice'],prior) for name,prior in priors.items()})
