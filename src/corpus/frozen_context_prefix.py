"""Frozen bounded prefix selection; refusals never trigger a later fallback."""
from src.corpus.strict_script_correspondence import convert_literal

def select_prefix(parsed,limit=100):
    if type(limit) is not int or limit<1:raise ValueError('Positive content-block limit required')
    blocks=[b for b in parsed['blocks'] if b['status'] not in ['SEPARATOR','DOCUMENTARY_ONLY']][:limit]
    rows=[]
    for b in blocks:
        row=dict(block_ordinal=b['block_ordinal'],source_status=b['status'],source_line_ordinals=b['source_line_ordinals'],status='REFUSED_SOURCE_LAYER',word_checks=[],words=None,text=None)
        if b['status']=='ACCEPTED_STRUCTURAL_FORM' and b['comment_vs_reconstruction']=='EXACT_SOURCE_LAYER_AGREEMENT':
            checks=[convert_literal(t['FORM'],'IAST_TO_DEVA',256) for t in b['surface_tokens']];row['word_checks']=checks
            if checks and all(c['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for c in checks):
                words=[c['output'] for c in checks];row.update(status='ADMITTED_FIXED_PREFIX_CONTEXT',words=words,text=' '.join(words))
            else:row['status']='REFUSED_LITERAL_CORRESPONDENCE'
        rows.append(row)
    return rows
