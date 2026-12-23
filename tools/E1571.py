"""Intact-line reading bounds for the new jointly length-conditioned reference."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import copy,json,re,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1515 as bound,E1566 as lifecycle,E1569 as parent
from tools.E1519_cost import working_set
base,archive,encode,core=parent.base,parent.archive,parent.encode,parent.core
OUT='results/E1571';REG='data/metadata/E1571_registration.json';PROTOCOL='experiments/E1571_JOINT_READING_FLOOR_PROTOCOL.md'
SOURCES={'producer':{'results/E1569/producer.json.gz':'9c9cad56fc1a8ee015c38775a7f3ad4ac5e00eb91a9ff650830178ac6b2e41ec'},'auditor':{'results/E1569/auditor.json.gz':'402c0003b277d2fc3efc192ee8c357568cdd71ec80b13a43bf7e4fcca2be44c0'}}


def pair(x):
    assert isinstance(x,(list,tuple)) and len(x)==2 and all(type(v) is int and v>0 for v in x) and x[1]<=x[0]
    return tuple(x)


def project(view,cert,v,split,folds,audit,budget):
    rows=view['rows'];features=view['features'];expected=view['expected_rows'];assert len(rows)==len(expected)==len(cert['rows']);lengths=[pair(f['length']) for f in features];flags=[f['flags'] for f in features]
    assert all(type(f) is int and 0<=f<4 for f in flags) and all(re.fullmatch('[0-9a-f]{64}',f['word_digest']) for f in features)
    assert len({f['word_digest'] for f in features})==len(features)
    assert cert['all_word_ids_and_qy_flags_unchanged'] and cert['actual_MSword1_unused_for_scored_features']
    certificates={r['locus']:r for r in cert['rows']};assert len(certificates)==len(rows);out={};seen=set()
    for original,e in zip(rows,expected,strict=True):
        budget();row=original|dict(lengths=[pair(x) for x in original['lengths']]);locus=row['locus'];assert locus not in out and row['source_index'] not in seen;seen.add(row['source_index'])
        assert split[row['group']]['split']=='train' and row['page'] in split[row['group']]['pages'] and row['fold']==folds[row['group']]
        assert 2<=len(row['states'])<=63 and all(type(i) is int and 0<=i<len(features) for i in row['states']) and row['lengths']==[lengths[i] for i in row['states']]
        c=certificates[locus];assert all(c[k]==row[k] for k in ('source_index','locus','page','group','fold','tail_digest'))
        ci=c['conversion_identity'];assert ci['split']=='train' and ci['locus_id']==locus and ci['folio_group']==row['group'] and ci['fold']==row['fold'] and ci['source']==v.split('_')[0] and ci['view']==v.split('_')[0]+'|strict-v1'
        assert c['unit_counts']==[x[1] for x in row['lengths']] and all(cert['word_unit_counts'][features[i]['word_digest']]==lengths[i][1] for i in row['states'])
        exact=list(map(F,e));assert len(exact)==3 and list(core.expected(row,flags,audit))==exact
        actual=core.parts(row['states'],flags,audit);delta=F(actual[2])-exact[2];assert delta==F(actual[0])-exact[0] and exact[1]==actual[1]
        out[locus]={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')}|dict(witness=v,parent_frame_sha256=bound.FRAME[v],tail_words=len(row['states']),junctions=len(row['states'])-1,observed_adjacent=actual[0],observed_chord=actual[1],observed_closed=actual[2],expected_exact=list(map(str,exact)),delta_exact=str(delta),joint_length_vector=row['lengths'],canonical_conversion_identity=ci,canonical_units_sha256=c['canonical_units_sha256'],canonical_spans_sha256=c['canonical_spans_sha256'])
    return out


def evaluate(saved,split,folds,audit,budget,checkpoint,check_shape=True):
    assert saved['outcome']=='JOINT_LENGTH_BODY_ORDER_EXCESS' and saved['STA_ONLY_secondary_never_primary'] and saved['observed_currents_and_all_word_bags_identical']
    primary=saved['conditions']['JOINT'];assert primary['outcome']=='CONDITIONAL_BODY_ORDER_EXCESS' and set(primary['views'])==set(base.VIEWS)
    indexes={v:project(primary['views'][v],saved['source_matching'][v],v,split,folds,audit,budget) for v in base.VIEWS}
    if check_shape:
        assert {v:(len(xs),sum(r['tail_words'] for r in xs.values()),len({r['group'] for r in xs.values()})) for v,xs in indexes.items()}=={'ZL_EVA':(682,5000,43),'IT_EVA':(1575,12676,45)}
    data=bound.align(indexes);checkpoint(dict(stage='ALL_ORIGINAL_ROWS_AND_ALIGNMENT',support=data['support']))
    if not data['support']['passes']:return data|dict(outcome='UNASSESSABLE_ALIGNMENT_SUPPORT'),[]
    return analyze(data,audit,budget,checkpoint)


def analyze(data,audit,budget,checkpoint):
    r,work=bound.analyze(data,audit,budget,checkpoint);old=r['outcome'];r['outcome']={'WITNESS_CHOICE_ROBUST_BODY_FLOOR':'JOINT_READING_ROBUST_BODY_FLOOR','WITNESS_CHOICE_CAN_ERASE_BODY_RESIDUAL':'JOINT_READING_CAN_ERASE_BODY_RESIDUAL','UNRESOLVED_WITNESS_CHOICE_MARGIN':'UNRESOLVED_JOINT_READING_MARGIN'}[old]
    r.update(primary_reference='JOINT_EVA_CODEPOINT_LENGTH_AND_CANONICAL_GROUP_COUNT',all_wholeline_options_preserved=True,no_synthetic_text=True,not_unknown_reading_bound=True,no_new_reference_rank_test=True)
    return r,work


def toy():
    originals,records=parent.toy_inputs();split={'f8':dict(split='train',pages=['f8r'])};folds={'f8':0};converted=b''.join((json.dumps(r)+'\n').encode() for r in records);d=parent.projection.build(originals,converted,split,folds,False,lambda:None,False);views={}
    for v,f in d['ready']['JOINT'].items():views[v]=dict(rows=f['rows'],features=f['features'],expected_rows=[list(map(str,core.expected(r,f['flags'],False))) for r in f['rows']])
    return dict(outcome='JOINT_LENGTH_BODY_ORDER_EXCESS',STA_ONLY_secondary_never_primary=True,observed_currents_and_all_word_bags_identical=True,conditions={'JOINT':dict(outcome='CONDITIONAL_BODY_ORDER_EXCESS',views=views)},source_matching=d['certificates']),split,folds


def qualify(path):
    checks=bound.core.selfcheck(False);saved,split,folds=toy();outputs=[]
    for audit in (False,True):
        small,work=evaluate(saved,split,folds,audit,lambda:None,lambda r:None,False);assert small['outcome']=='UNASSESSABLE_ALIGNMENT_SUPPORT' and not work
        outputs.append(analyze({k:v for k,v in small.items() if k!='outcome'},audit,lambda:None,lambda r:None)[0])
        for kind in ('pair','count','expectation','role','duplicate','missing','identity'):
            bad=copy.deepcopy(saved);bs=copy.deepcopy(split);v=base.VIEWS[0];z=bad['conditions']['JOINT']['views'][v];cert=bad['source_matching'][v]
            if kind=='pair':z['features'][0]['length']=[True,1]
            elif kind=='count':cert['rows'][0]['unit_counts'][0]+=1
            elif kind=='expectation':z['expected_rows'][0][2]='999'
            elif kind=='role':bs['f8']['split']='validation'
            elif kind=='duplicate':z['rows']*=2;z['expected_rows']*=2;cert['rows']*=2
            elif kind=='missing':cert['rows']=[]
            else:cert['rows'][0]['conversion_identity']['source']='WRONG'
            try:evaluate(bad,bs,folds,audit,lambda:None,lambda r:None,False)
            except (AssertionError,KeyError):pass
            else:raise AssertionError('invalid joint reading input accepted '+kind)
    maximum=lifecycle.comparelib.strict_compare(*outputs);out=path+'/finalizer_control';lifecycle.finalize(outputs[0],False,'0'*40,out,[],0.,0);assert lifecycle.finalize(outputs[1],True,'0'*40,out,[],0.,0)['status']=='AUDIT_PASS'
    return checks|dict(status='PASS',source_payload_reads=0,tuple_restoration_and_pair_type_guard=True,canonical_counts_and_source_identity=True,exact_reference_fractions_recomputed=True,role_duplicate_missing_identity_guards=True,support_before_effects=True,actual_finalizer_paths=True,maximum_owned_delta=maximum)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(code_sha256=base.sha('tools/E1571.py'),source_payload_reads=0))
        try:t=time.monotonic();r=qualify(path)|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS';assert base.load('data/metadata/E1569_closure.json')['audit']=='PASS'
    audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1571.py','tools/E1515.py','tools/E1515_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    allowed=SOURCES[ph];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed,analysis_role='OWNED_TRAIN_ONLY'));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<60,'TIME_CAP';peak=max(peak,working_set());assert peak<256*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            p,h=next(iter(allowed.items()));budget();consumed.append(p);journal.write(json.dumps(dict(path=p,sha256=h,role='OWNED_AUDITED_TRAIN'))+'\n');journal.flush();saved=json.loads(archive.read_once(p,h,cap=16*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];r,work=evaluate(saved,split,folds,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();base.write(OUT+f'/{ph}_optimizer_work.json',work);print(json.dumps(lifecycle.finalize(r,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True,no_native_retry=True));raise


if __name__=='__main__':main()
