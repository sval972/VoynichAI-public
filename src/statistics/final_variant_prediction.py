"""E032: conservative, normalized r/m probability redistribution."""
from collections import Counter, defaultdict
import math
from src.statistics.joint_models import JointModels, joint_context
from src.statistics.final_variant_support import transform

MODELS=('M2P','GLOBAL','BASE','LINE','MARKER')
PANELS=('ALL_EVA','STA_STANDALONE')
COHORTS=('ZL|strict-v1|witness_matched','IT|strict-v1|witness_matched',
         'ZL|uncertain-split-v1|spacing_matched','ZL|uncertain-join-v1|spacing_matched')

def make_events(records,mapping,folds):
    events=[];compat={}
    for row in records:
        if row['split']!='train':raise ValueError('Training only')
        for i,word in enumerate(row['tokens']):
            if not word:raise ValueError('Empty word')
            base=word[:-1]
            if base not in compat:compat[base]=transform(base,mapping)['standalone_compatible']
            role='first' if i==0 else 'last' if i==len(row['tokens'])-1 else 'interior'
            reasons=[]
            if not base:reasons.append('empty_base')
            if role not in ('interior','last'):reasons.append('first_or_only_position')
            events.append(dict(id=f"{row['view']}|{row['locus_id']}|{i}",locus_id=row['locus_id'],token_index=i,
                folio_group=row['folio_group'],fold=folds[row['folio_group']],token=word,base=base,
                ending=word[-1],line_role=role,paragraph_role='marked_end' if row['paragraph_end'] else 'unmarked_unknown',
                standalone_compatible=compat[base],exclusions={'ALL_EVA':list(reasons),
                'STA_STANDALONE':reasons+([] if compat[base] else ['incompatible_units'])}))
    return events

class VariantChoices:
    def __init__(self,events,panel):
        if panel not in PANELS:raise ValueError(panel)
        self.panel=panel;self.global_counts=Counter();self.base_counts=defaultdict(Counter)
        self.line_counts=defaultdict(Counter);self.marker_counts=defaultdict(Counter)
        for e in events:
            if e['exclusions'][panel] or e['ending'] not in ('r','m'):continue
            b,c=e['base'],e['ending'];self.global_counts[c]+=1;self.base_counts[b][c]+=1
            self.line_counts[b,e['line_role']][c]+=1;self.marker_counts[b,e['paragraph_role']][c]+=1
    def qs(self,base,role,marker):
        g=(self.global_counts['m']+.5)/(sum(self.global_counts.values())+1)
        bc=self.base_counts.get(base,{});b=(bc.get('m',0)+20*g)/(sum(bc.values())+20)
        def shrink(table,key):
            cell=table.get(key,{});return (cell.get('m',0)+20*b)/(sum(cell.values())+20)
        return {'GLOBAL':g,'BASE':b,'LINE':shrink(self.line_counts,(base,role)),
                'MARKER':shrink(self.marker_counts,(base,marker))}
    def snapshot(self):
        return dict(panel=self.panel,global_counts=dict(self.global_counts),
            base_counts=dict(sorted(self.base_counts.items())),
            line_counts=[dict(base=b,value=v,counts=dict(c)) for (b,v),c in sorted(self.line_counts.items())],
            marker_counts=[dict(base=b,value=v,counts=dict(c)) for (b,v),c in sorted(self.marker_counts.items())],
            choice_rows={'M2P':0,'GLOBAL':1,'BASE':1+len(self.base_counts),
                'LINE':1+len(self.base_counts)+len(self.line_counts),
                'MARKER':1+len(self.base_counts)+len(self.marker_counts)},
            binary_conditional_row_bound=1+3*len(self.base_counts))

def redistribute(probabilities,alphabet,q):
    if not 0<q<1:raise ValueError('Choice must be strictly between zero and one')
    ps=list(probabilities);ir,im=alphabet.index('r'),alphabet.index('m');s=ps[ir]+ps[im]
    ps[ir]=s*(1-q);ps[im]=s*q
    return ps

def score_event(model,choices,event):
    word=event['token'];nll,cp=model.character_score(word,'M2P')
    final=list(model.probabilities('M2P',joint_context(word[:-1],len(word))))
    qs=choices.qs(event['base'],event['line_role'],event['paragraph_role'])
    eligible=not event['exclusions'][choices.panel]
    losses={'M2P':nll};actual={'M2P':cp[-1]}
    for kind,q in qs.items():
        p=redistribute(final,model.alphabet,q)[model.alphabet.index(word[-1])] if eligible else cp[-1]
        actual[kind]=p;losses[kind]=nll+math.log2(cp[-1]/p) if p!=cp[-1] else nll
    return dict(**event,panel=choices.panel,eligible=eligible,affected=eligible and word[-1] in ('r','m'),
        seen_base=event['base'] in choices.base_counts,baseline_character_probabilities=cp,
        baseline_final_distribution=final,choice_q=qs,actual_final_probabilities=actual,losses=losses)

def aggregate(rows):
    folios=[]
    for group in sorted({r['folio_group'] for r in rows}):
        rr=[r for r in rows if r['folio_group']==group];chars=sum(len(r['token']) for r in rr)
        folios.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=chars,
            bits={k:math.fsum(r['losses'][k] for r in rr) for k in MODELS},
            bpc={k:math.fsum(r['losses'][k] for r in rr)/chars for k in MODELS}))
    af=[r for r in rows if r['affected']];characters=sum(f['characters'] for f in folios)
    def summary_subset(ss):
        return dict(occurrences=len(ss),line_ending_cells=dict(Counter(r['line_role']+'_'+r['ending'] for r in ss)),
            paragraph_ending_cells=dict(Counter(r['paragraph_role']+'_'+r['ending'] for r in ss)),
            bits_saved_vs_line={k:math.fsum(r['losses'][k]-r['losses']['LINE'] for r in ss) for k in MODELS})
    means={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) for k in MODELS}
    folded={str(i):{k:math.fsum(f['bpc'][k] for f in folios if f['fold']==i)/sum(f['fold']==i for f in folios) for k in MODELS} for i in range(5)}
    return dict(tokens=len(rows),characters=characters,loci=len({r['locus_id'] for r in rows}),folio_count=len(folios),
        eligible_tokens=sum(r['eligible'] for r in rows),excluded_tokens=sum(not r['eligible'] for r in rows),
        exclusion_reasons=dict(Counter(x for r in rows for x in r['exclusions'][r['panel']])),
        folios=folios,fold_mean_bpc=folded,mean_folio_bpc=means,
        weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/characters for k in MODELS},
        affected=summary_subset(af),seen_base=summary_subset([r for r in af if r['seen_base']]),
        unseen_base=summary_subset([r for r in af if not r['seen_base']]),
        gain_vs_line={k:means[k]-means['LINE'] for k in MODELS},
        positive_line_vs_base_folds=sum(f['BASE']>f['LINE'] for f in folded.values()),
        negative_line_vs_base_folds=[int(i) for i,f in folded.items() if f['BASE']<f['LINE']])
