"""Full charged line-start state intervention, existing profile kernels only."""
import math
from collections import defaultdict
import numpy as np
from src.statistics.productive_q_words import START,EOS

def count_table(engine):
    carry={u:[None] for u in engine.gs};reset=[None]
    for k in range(1,65):
        engine.ensure(k);reset.append(engine.word_log(k));ps=engine.jump@engine.hs[k][1]
        for j,u in enumerate(engine.gs):carry[u].append(math.log(float(ps[j]))+engine.scales[k])
    return dict(reset=reset,carry=carry,glyphs=list(engine.gs))

def score(law,table,line,previous=None):
    K=len(line.split(' '))
    if not 3<=K<=64 or any(not w for w in line.split(' ')) or set(line)-set(table['glyphs'])-{' '}:raise ValueError('Complete supported original line')
    if previous is None:first=law.first[line[0]];h=(START,line[0]);normal=table['reset'][K]
    else:
        if previous not in table['glyphs']:raise ValueError('Previously generated last glyph')
        first=law.row((previous,' '))[line[0]];h=(' ',line[0]);normal=table['carry'][previous][K]
    terms=[math.log(float(first))]
    for u in [*line[1:],EOS]:terms.append(math.log(float(law.row(h)[u])));h=h[-1],u
    raw=math.fsum(terms);value=raw-normal
    if value>1e-8:raise ArithmeticError('Full conditional line probability aboveone')
    return dict(raw_log_probability=raw,count_normalizer_log_probability=normal,conditional_line_log_probability=value)

def frame(packet,split):
    by=defaultdict(list)
    for s in packet['slots']:by[s['locus_id']].append(s)
    rows=[]
    for locus,ss in by.items():
        s=ss[0];ss.sort(key=lambda x:x['token_index'])
        if [x['token_index'] for x in ss]!=list(range(len(ss))) or len(ss)<3 or any(any(x[k]!=s[k] for k in ('page','group','fold','source_index')) for x in ss):raise ValueError('Original slot geometry')
        if split[s['group']]['split']!='train' or s['page'] not in split[s['group']]['pages']:raise ValueError('TRAIN only')
        rows.append(dict(locus=locus,page=s['page'],group=s['group'],fold=s['fold'],source_index=s['source_index'],line=' '.join(x['token'] for x in ss),K=len(ss),glyphs=sum(len(x['token']) for x in ss)))
    rows.sort(key=lambda r:r['source_index']);index={r['locus']:r for r in rows};pred={}
    if len(index)!=len(rows) or len({r['source_index'] for r in rows})!=len(rows):raise ValueError('Original identity')
    for e in packet['admitted_edges']:
        a=index[e['locus']];b=index[e['next_locus']];pa,na=a['locus'].rsplit('.',1);pb,nb=b['locus'].rsplit('.',1)
        if not e['eligible'] or e['page']!=a['page'] or e['group']!=a['group'] or b['locus'] in pred or pa!=pb or int(nb)!=int(na)+1 or a['page']!=b['page'] or a['group']!=b['group'] or a['fold']!=b['fold']:raise ValueError('Conservative admitted geometry')
        pred[b['locus']]=a['locus']
    for r in rows:r['predecessor_locus']=pred.get(r['locus'])
    return rows,dict(links=len(pred),linked_groups=len({index[b]['group'] for b in pred}),ready=len(pred)>=100 and len({index[b]['group'] for b in pred})>=10)
