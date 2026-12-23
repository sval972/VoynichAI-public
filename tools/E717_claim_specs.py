"""Frozen retrospective display specifications; source selectors are data, never eval."""
from fractions import Fraction
import csv
from tools.run_positional_inventory import load,sha

def leaf(path,selector,reader='json',cast=None):
    return dict(source=path,selector=selector,reader=reader,cast=cast)
def const(value):return dict(const=value)
def op(name,*args):return dict(op=name,args=list(args))
def rational(arg):return op('rational',arg)
def sources(expr):
    if 'source' in expr:return {expr['source']}
    return set().union(*(sources(x) for x in expr.get('args',[])))
def evaluate(expr):
    if 'const' in expr:return expr['const']
    if 'source' in expr:
        if expr['reader']=='json':value=load(expr['source'])
        elif expr['reader']=='csv':
            with open(expr['source'],encoding='utf8',newline='') as f:value=list(csv.DictReader(f))
        else:raise ValueError(expr['reader'])
        for key in expr['selector']:value=value[key]
        return int(value) if expr['cast']=='int' else float(value) if expr['cast']=='float' else value
    args=[evaluate(a) for a in expr['args']];kind=expr['op']
    if kind=='rational':return Fraction(int(args[0]['numerator']),int(args[0]['denominator']))
    if kind=='div':return Fraction(args[0],args[1]) if all(isinstance(a,(int,Fraction)) for a in args) else args[0]/args[1]
    if kind=='mul':return args[0]*args[1]
    if kind=='sub':return args[0]-args[1]
    if kind=='min':return min(args)
    if kind=='max':return max(args)
    if kind=='len':return len(args[0])
    raise ValueError(kind)

def specifications():
    tables={};narrative=[];p712='results/E712/v1/configurations.json';p713='results/E713/v1/summaries.json'
    configs=load(p712);refs=load(p713)
    refindices={(r['configuration'],r['mode']):i for i,r in enumerate(refs)}
    def row(label,columns):return dict(label=label,columns=columns)
    def col(key,expr,fmt='.6f'):return dict(key=key,expression=expr,format=fmt)
    def label(config):return config.replace('|strict-v1','').replace('|',' / ')
    table=[]
    for i,r in enumerate(configs):
        L=lambda *k:leaf(p712,[i,*k]);den=L('boundaries');mu=lambda name:rational(L(name,'moments','mean'))
        percentage=lambda value:op('mul',op('div',value,den),const(100))
        columns=[col(k,L(k),'d') for k in ('loci','tokens','boundaries')]
        columns+=[col('observed_pct',percentage(L('observed'))),col('free_pct',percentage(mu('free'))),
            col('fixed_pct',percentage(mu('fixed_edge'))),
            col('free_excess_pp',percentage(op('sub',L('observed'),mu('free')))),
            col('fixed_excess_pp',percentage(op('sub',L('observed'),mu('fixed_edge')))),
            col('free_upper',rational(L('free','upper_reference_bound'))),
            col('fixed_upper',rational(L('fixed_edge','upper_reference_bound')))]
        table.append(row(label(r['configuration']),columns))
    tables['T6']=dict(headers=['Configuration','Lines','Tokens','Boundaries','Observed %','FREE %','FIXED %','FREE excess pp','FIXED excess pp','FREE upper bound','FIXED upper bound'],rows=table)
    table=[]
    for i,r in enumerate(refs):
        columns=[col(term+'_'+field,leaf(p713,[i,'terms',term,field])) for term in ('total','within_fixed_classes') for field in ('observed','reference_mean','signed_excess')]
        columns += [col('rank_n',leaf(p713,[i,'terms','total','upper_rank_numerator']),'d'),col('rank_d',leaf(p713,[i,'terms','total','upper_rank_denominator']),'d')]
        table.append(row(label(r['configuration'])+' / '+r['mode'],columns))
    tables['T7']=dict(headers=['Configuration / reference','Total observed','Total mean','Total excess','Within observed','Within mean','Within excess','Upper numerator','Denominator'],rows=table)
    table=[]
    for witness in ('ZL','IT'):
        path='results/E010/v1/'+witness+'_strict-v1/summary.csv'
        for j,rep in enumerate(('EVA','STA')):
            c=witness+'|strict-v1|native|'+rep;fi=refindices[c,'FREE'];xi=refindices[c,'FIXED_EDGE']
            C=lambda field,cast='float':leaf(path,[j,field],'csv',cast)
            F=lambda i,key:leaf(p713,[i,'terms','total',key])
            table.append(row(witness+' / native / '+rep,[col('observed',C('raw_mi_bits')),
                col('column_mean',C('permutation_mean_bits')),col('column_excess',C('corrected_mi_bits')),
                col('word_mean',F(fi,'reference_mean')),col('word_excess',F(fi,'signed_excess')),
                col('fixed_mean',F(xi,'reference_mean')),col('fixed_excess',F(xi,'signed_excess')),
                col('column_draws',C('permutations','int'),'d'),col('word_draws',leaf(p713,[fi,'replicates']),'d')]))
    tables['T8']=dict(headers=['Configuration','Observed MI','Column mean','Column excess','FREE mean','FREE excess','FIXED mean','FIXED excess','Column draws','Word draws'],rows=table)
    terms=['total','coarse','mixed_x_to_D_given_C','mixed_C_to_y_given_D','within_fixed_classes','residual','chain_sum']
    examples=load('results/E709/v1/closed_form_examples.json');table=[]
    for i,name in enumerate(('MIXED_C_TO_Y','MIXED_X_TO_D','PURE_WITHIN')):
        assert examples[i]['name']==name
        table.append(row(name,[col(k,leaf('results/E709/v1/closed_form_examples.json',[i,'result',k])) for k in terms]))
    tables['T9']=dict(headers=['Artificial case',*terms],rows=table)
    p710='results/E710/retention_validation.json'
    table=[]
    for name,n,d in [('Undeclared tokenizer fallback',['cases_with_undeclared_fallback'],['tokenizer_cases']),
        ('Whole gate verdict differs',['gate_whole_verdicts_differ'],['gate_cases']),
        ('MI component differs',['component_differences','MI'],['gate_cases']),
        ('Bilateral component differs',['component_differences','Bilat'],['gate_cases'])]:
        table.append(row(name,[col('numerator',leaf(p710,n),'d'),col('denominator',leaf(p710,d),'d')]))
    tables['T10']=dict(headers=['Synthetic operational question','Numerator','Denominator'],rows=table)
    table=[]
    for r in configs:
        path=r['folder']+'/analysis.json'
        table.append(row(label(r['configuration']),[col(k,leaf(path,['boundary_information','terms',k])) for k in terms]))
    tables['T11']=dict(headers=['Configuration',*terms],rows=table)
    def N(key,expr,fmt='d'):narrative.append(dict(id=key,expression=expr,format=fmt))
    for key,source,selector in [
        ('chain_fixtures','E709',['fixtures']),('chain_questions','E709',['count_questions']),
        ('word_orders','E709',['all_word_permutations']),('isolated_functions','E710',['selected_definitions']),
        ('isolated_fixtures','E710',['fixtures']),('moment_fixtures','E711',['fixtures']),
        ('moment_questions','E711',['total_moment_questions']),('line_checks','E712',['line_records_verified']),
        ('word_projections','E712',['word_projections_verified']),('source_origins','E712',['distinct_source_origins']),
        ('reference_draws','E713',['replicates_replayed']),('boundary_events','E713',['boundary_events_rebuilt'])]:
        N(key,leaf('results/'+source+'/retention_validation.json',selector))
    N('configurations',op('len',leaf(p712,[])));N('reference_cells',op('len',leaf(p713,[])))
    for term,prefix in [('total','total_excess'),('within_fixed_classes','within_excess')]:
        for kind in ('min','max'):N(prefix+'_'+kind,op(kind,*[leaf(p713,[i,'terms',term,'signed_excess']) for i in range(len(refs))]),'.3f')
    for kind in ('min','max'):
        values=[r['columns'][7]['expression'] for r in tables['T6']['rows']]
        N('fixed_scalar_excess_'+kind,op(kind,*values),'.2f')
    return tables,narrative
