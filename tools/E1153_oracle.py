import math
from collections import defaultdict
from tools.E1112_word_oracle import S,END

def count_table(engine):
    r=engine.rows;reset=[None];carry={u:[None] for u in engine.gs}
    for k in range(1,65):
        engine.ensure(k);reset.append(engine.word_log(k))
        for j,u in enumerate(engine.gs):carry[u].append(math.log(math.fsum(float(r.post[j,b])*float(engine.hs[k][1,b]) for b in range(engine.g)))+engine.scales[k])
    return dict(reset=reset,carry=carry,glyphs=list(engine.gs))
def score(law,table,line,previous=None):
    k=len(line.split(' '));assert 3<=k<=64 and all(line.split(' ')) and set(line)<=set(table['glyphs'])|{' '}
    if previous is None:initial=law.first[line[0]];context=S,line[0];normal=table['reset'][k]
    else:initial=law.row((previous,' '))[line[0]];context=' ',line[0];normal=table['carry'][previous][k]
    terms=[math.log(float(initial))]
    for u in [*line[1:],END]:terms.append(math.log(float(law.row(context)[u])));context=context[-1],u
    raw=math.fsum(terms);return dict(raw_log_probability=raw,count_normalizer_log_probability=normal,conditional_line_log_probability=raw-normal)
def frame(packet,split):
    by={}
    for x in packet['slots']:
        key=x['locus_id'];by.setdefault(key,[]).append(x)
    rows=[]
    for locus,slots in by.items():
        slots=sorted(slots,key=lambda x:x['token_index']);s=slots[0];assert len(slots)>=3 and [s['token_index'] for s in slots]==list(range(len(slots))) and all(all(x[k]==s[k] for k in ('page','group','fold','source_index')) for x in slots);assert split[s['group']]['split']=='train' and s['page'] in split[s['group']]['pages'];rows.append(dict(locus=locus,page=s['page'],group=s['group'],fold=s['fold'],source_index=s['source_index'],line=' '.join(x['token'] for x in slots),K=len(slots),glyphs=sum(len(x['token']) for x in slots)))
    by={r['locus']:r for r in rows};assert len(by)==len(rows)==len({r['source_index'] for r in rows});previous={}
    for e in packet['admitted_edges']:
        a=by[e['locus']];b=by[e['next_locus']];assert e['eligible'] and b['locus'] not in previous and e['page']==a['page']==b['page'] and e['group']==a['group']==b['group'] and a['fold']==b['fold'];assert a['locus'].rsplit('.',1)[0]==b['locus'].rsplit('.',1)[0] and int(a['locus'].rsplit('.',1)[1])+1==int(b['locus'].rsplit('.',1)[1]);previous[b['locus']]=a['locus']
    for r in rows:r['predecessor_locus']=previous.get(r['locus'])
    rows.sort(key=lambda x:x['source_index']);groups={by[b]['group'] for b in previous};return rows,dict(links=len(previous),linked_groups=len(groups),ready=len(previous)>=100 and len(groups)>=10)
