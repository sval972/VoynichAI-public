"""Independent symbolic construction and exact case/target validation."""
import copy

def construct(case):
    if not isinstance(case,dict) or sorted(case)!=['final','id','initial','mode','vowel']:raise ValueError('schema')
    if case['mode']!='GENERAL_CVC' or case['initial']!='M' or case['final']!='r':raise ValueError('class')
    v=case['vowel']
    if type(v)!=str or v not in ('e','o') or case['id']!='M_%s_r'%v:raise ValueError('domain')
    # Separate ordinal/side/height representation, no producer table import.
    number='aeiou'.index(v)+1
    side='left' if number<=3 else 'right'
    height={1:'lower',2:'middle',3:'upper',4:'upper',5:'middle'}[number]
    first={'id':'initial','symbol':'M','quantity':'great','shape':'open_up_cup'}
    final={'id':'final','symbol':'r','quantity':'small','shape':'horizontal_bar'}
    edge={'source':'final','target':'initial','kind':'affix','side':side,'level':height,'slot':number,'join':'light_touch'}
    return {'mode':'GENERAL_CVC','nodes':[first,final],'attachments':[edge],'explicit_vowel_signs':0}

def check_derivation(record,case):
    try:
        graph=construct(case)
        return type(record) is dict and record['case_id']==case['id'] and record['input']==case and record['graph']==graph and record['exception_applied'] is False and record['canonical_strokes'] is False and record['spelling_parser'] is False and record['steps']==[{'rule':k,'source_PDF_page':p} for k,p in [('W12_INITIAL_SIZE',12),('W14_CVC',14),('W12_SLOT',12),('W15_LIGHT_TOUCH',15),('W16_EXCEPTION_EXCLUSION',16)]] and type(record['graph']['explicit_vowel_signs']) is int and type(record['graph']['attachments'][0]['slot']) is int
    except (KeyError,TypeError,ValueError,IndexError):return False

def matches_annotation(graph,target):
    try:
        edge=graph['attachments'][0]
        return graph['nodes']==[{'id':'initial','symbol':'M','quantity':'great','shape':'open_up_cup'},{'id':'final','symbol':'r','quantity':'small','shape':'horizontal_bar'}] and target['components']==['great_M_open_up_cup','small_r_horizontal_bar'] and edge['side'].upper()==target['attachment']['side'] and edge['level'].upper()==target['attachment']['height'] and edge['slot']==target['attachment']['ordinary_slot'] and target['no_separate_vowel_sign'] is True and graph['explicit_vowel_signs']==0
    except (KeyError,IndexError,TypeError):return False

def positionless(graph):
    g=copy.deepcopy(graph)
    for a in g['attachments']:
        del a['slot'];del a['side'];del a['level']
    return g

def mutations(record):
    out=[]
    for name in ['initial_shape','final_shape','initial_size','final_size','wrong_side','wrong_level','wrong_slot','detached','wrong_join','extra_vowel','missing_final','extra_node','wrong_mode','wrong_steps','exception','stroke_claim','spelling_claim','bool_vowelcount']:
        x=copy.deepcopy(record);g=x['graph'];a=g['attachments'][0]
        if name=='initial_shape':g['nodes'][0]['shape']='closed_circle'
        elif name=='final_shape':g['nodes'][1]['shape']='vertical_line'
        elif name=='initial_size':g['nodes'][0]['quantity']='small'
        elif name=='final_size':g['nodes'][1]['quantity']='great'
        elif name=='wrong_side':a['side']='right' if a['side']=='left' else 'left'
        elif name=='wrong_level':a['level']='lower'
        elif name=='wrong_slot':a['slot']=6
        elif name=='detached':a['kind']='disjunct'
        elif name=='wrong_join':a['join']='full_crossing'
        elif name=='extra_vowel':g['explicit_vowel_signs']=1
        elif name=='missing_final':g['nodes'].pop()
        elif name=='extra_node':g['nodes'].append(dict(id='extra',shape='dot'))
        elif name=='wrong_mode':g['mode']='OPTIONAL_WORD_SIGN'
        elif name=='wrong_steps':x['steps']=[]
        elif name=='exception':x['exception_applied']=True
        elif name=='stroke_claim':x['canonical_strokes']=True
        elif name=='spelling_claim':x['spelling_parser']=True
        elif name=='bool_vowelcount':g['explicit_vowel_signs']=False
        out.append((name,x))
    return out
