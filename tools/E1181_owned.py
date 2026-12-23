"""Invented source-only maximal geometry, analytic unchanged count kernels."""
import json,math
from tools import E1181_io as io
from tools.E1177_owned import make_models
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from src.statistics.productive_q_words import EOS

def models():
    ms=make_models()
    for fs in ms.values():
        for f in fs:
            f['mu']='4/1';f['extended_kernels']={}
            for m in ('FULL_PROFILE','EMISSION_MAIN_EFFECT'):
                f['extended_kernels'][m]={}
                for c in ('A','B'):
                    law=FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]);r=law.row((' ',law.glyphs[0]));stop=float(r[EOS]/(r[EOS]+r[' ']));first=[float(law.first[u]) for u in io.ALPHABET];arrival=[(1-stop)*x for x in first]
                    f['extended_kernels'][m][c]=dict(glyphs=list(io.ALPHABET),max_query_K=64,e0=stop,r0=arrival,end=[stop]*25,B=[arrival[:] for i in range(25)],count_logs=f['kernels']['models'][m][c]['word_count_log_probabilities'])
    return ms

def occurrence(source_index,group,index,word,q=False,y=False,role='BODY'):
    page=group+'r';e=dict(source_index=source_index,locus=f'{page}.OWNED{source_index}',index=index,page=page,group=group,base=list(word),role=role,q=q,y=y,excluded=not bool(word),analysis_role='validation')
    return (json.dumps(e,separators=(',',':'))+'\n').encode('utf8')

def ledger(N,maximum=True):
    for j in range(N):
        g=io.GROUPS[j%17]
        for i in range(1,64 if maximum else 3):yield occurrence(j,g,i,'a'*(66 if i==1 else 65) if maximum else 'ab')

def split():return {g:dict(split='validation',pages=[g+'r',g+'v']) for g in io.GROUPS}
