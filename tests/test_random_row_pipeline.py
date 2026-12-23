import unittest,copy,tempfile,json,gzip,hashlib,contextlib,io as streams
from pathlib import Path
from unittest.mock import patch
from src.statistics import random_row_evaluation as e
from src.statistics import unconditioned_rows as u
from tools import E1174_io as stage
from tools import E1171 as io
from tools import source_fit_E1174 as fit_worker
from tools import qualify_E1174 as cost_worker
from tests.test_unconditioned_rows import owned_source

def tiny():
    rows=[]
    for fold in range(5):
        for group in range(2):
            for i,line in enumerate(('a b','a','b a')):
                rows.append(dict(source_index=len(rows),locus=f'OWNED.{len(rows)}',page='OWNED',group=f'OWNED{fold}_{group}',fold=fold,line=line,glyphs=len(line.replace(' ','')),K=len(line.split(' '))))
    models={}
    for f in range(5):models[str(f)]=dict(snapshot=u.Base([r['line'] for r in rows if r['fold']!=f],alphabet=('a','b'),cap=2).snapshot(),fit_groups=sorted({r['group'] for r in rows if r['fold']!=f}),query_groups=sorted({r['group'] for r in rows if r['fold']==f}))
    return rows,models

class PipelineTests(unittest.TestCase):
    def test_complete_joint_score_resampling_and_independent_counter(self):
        rows,models=tiny();a=e.score_view(rows,models,1174,reps=20);b=e.score_view(rows,models,1174,audit=True,reps=20);e.near(a,b)
        self.assertEqual(len(a['bootstrap']['donors']),20);self.assertEqual(a['total_glyphs'],50)
        self.assertEqual({f['fold'] for f in a['folds']},set(range(5)))
    def test_independent_generation_templates_and_immutable_parameters(self):
        rows,models=tiny();templates=[{k:r[k] for k in e.CORE} for r in rows];before=copy.deepcopy(models)
        for mode in ('GLOBAL','GROUP'):
            a=e.generate(templates,models,0,0,mode);b=e.generate(templates,models,0,0,mode,True);e.near(a,b)
            self.assertEqual(len(a['records']),len(rows));self.assertEqual(len(a['states']),5)
        self.assertEqual(models,before)
        bad=[dict(templates[0],K=7)]
        with self.assertRaises(AssertionError):e.generate(bad,models,0,0,'GROUP')
    def test_checkpoints_do_not_change_seeded_scientific_outputs(self):
        rows,models=tiny();templates=[{k:r[k] for k in e.CORE} for r in rows];folds=[];checks=[]
        a=e.generate(templates,models,0,3,'GROUP',checkpoint=folds.append)
        self.assertEqual(a,e.generate(templates,models,0,3,'GROUP'));self.assertEqual(len(folds),5)
        self.assertEqual(sorted([r for f in folds for r in f['records']],key=lambda r:r['source_index']),a['records'])
        a=e.score_view(rows,models,1174,reps=100,checkpoint=lambda k,p:checks.append((k,p)))
        self.assertEqual(a,e.score_view(rows,models,1174,reps=100));self.assertEqual([k for k,p in checks],['fold']*5+['bootstrap'])
        self.assertEqual(checks[-1][1]['donors'],a['bootstrap']['donors'])
    def test_owned_entire_actual_parameter_synthetic_qualification(self):
        actual_root=stage.R;rows,models=tiny();compiled={}
        for f,m in models.items():
            base=u.Base([r['line'] for r in rows if r['fold']!=int(f)],alphabet=('a','b'),cap=u.CAP)
            compiled[f]=dict(m,**stage.compile_base(base))
        with tempfile.TemporaryDirectory(dir=actual_root/'tmp') as folder:
            root=Path(folder);self.assertTrue(root.resolve().is_relative_to(actual_root.resolve()))
            with patch.object(stage,'R',root),patch.object(io,'R',root),patch.object(cost_worker,'R',root):
                io.write(cost_worker.MODEL,dict(parameter_only=True,views={v:compiled for v in ('ZL_EVA','IT_EVA')}),True)
                io.write(cost_worker.TEMPLATE,dict(query_K_glyphs_firstword_or_strings_present=False,views={v:[{k:r[k] for k in e.CORE} for r in rows] for v in ('ZL_EVA','IT_EVA')}))
                sources={p:io.sha(p) for p in (cost_worker.MODEL,cost_worker.TEMPLATE)}
                io.write(cost_worker.REG,dict(stage='ACTUAL_PARAMETERS_SYNTHETIC_COST',sources=sources,passes_per_file=dict(producer=1,auditor=1),bindings={}))
                with contextlib.redirect_stdout(streams.StringIO()):cost_worker.main();cost_worker.main(audit=True)
                self.assertEqual(io.load(cost_worker.OUT+'/qualification.json')['independent_replay'],'PASS')
                with self.assertRaises(FileExistsError):cost_worker.main()
    def test_joint_features_coverage_and_tail_conjunction(self):
        records=[]
        for g in range(20):
            for i in range(10):records.append(dict(group='OWNED'+str(g),line='y q a y q a',K=6,glyphs=6))
        a=e.stats(records);b=e.stats(records,True);self.assertEqual(a,b);self.assertTrue(a['coverage']['ready'])
        c=e.compare(a,[a]*39);self.assertTrue(c['forced_tail_passes']);self.assertTrue(all(f['flag']=='NOT_FLAGGED' for f in c['features'].values()))
        pred=dict(comparisons={m:dict(passes=True) for m in ('GLOBAL','LINE','COHORT')})
        self.assertEqual(e.decision(dict(a=pred,b=pred),dict(a=c,b=c),True),'COMPLETE_RANDOM_ROW_CRITERION_MET')
        bad=copy.deepcopy(c);bad['features']['D']['flag']='UNDER';self.assertEqual(e.decision(dict(a=pred,b=pred),dict(a=c,b=bad),True),'CRITERION_NOT_MET')
        self.assertEqual(e.decision(dict(a=pred,b=pred),dict(a=c,b=c),False),'UNASSESSABLE_JOINT_COVERAGE')
        bad=copy.deepcopy(c);bad['forced_tail_passes']=False;self.assertEqual(e.decision(dict(a=pred,b=pred),dict(a=c,b=bad),True),'CRITERION_NOT_MET')
    def test_owned_real_original_passes_and_entire_fit_audit(self):
        actual_root=stage.R;raw,old,split,folds=owned_source()
        with tempfile.TemporaryDirectory(dir=actual_root/'tmp') as folder:
            root=Path(folder);self.assertTrue(root.resolve().is_relative_to(actual_root.resolve()))
            originals=dict(stage.SOURCES);paths=list(originals);contents={paths[0]:b''.join(json.dumps(r).encode()+b'\n' for r in raw),paths[1]:json.dumps(old['ZL_EVA']).encode(),paths[2]:json.dumps(old['IT_EVA']).encode()};known={}
            for p,body in contents.items():
                dest=root/p;dest.parent.mkdir(parents=True,exist_ok=True);encoded=gzip.compress(body,mtime=0);dest.write_bytes(encoded);known[p]=hashlib.sha256(encoded).hexdigest()
            with patch.object(stage,'R',root),patch.object(io,'R',root),patch.object(fit_worker,'R',root),patch.object(stage,'SOURCES',known):
                io.write('owned_binding.json',dict(owned=True));io.write('data/metadata/folio_split.json',split);io.write('data/metadata/E005_development_folds.json',dict(folds=folds));io.write(stage.REG1,dict(stage='SOURCE_FIT_ONLY',sources=known,passes_per_file=dict(producer=1,auditor=1),bindings={'owned_binding.json':io.sha('owned_binding.json')}))
                with contextlib.redirect_stdout(streams.StringIO()):fit_worker.main();fit_worker.main(audit=True)
                self.assertEqual(io.load(stage.OUT1+'/source_fit_audit.json')['audit'],'PASS')
                templates=io.load(stage.OUT1+'/generator_templates.json')['views'];self.assertTrue(all(set(r)==set(e.CORE) for rr in templates.values() for r in rr))
                with self.assertRaises(FileExistsError):stage.OriginalReader('producer',dict(sources=known))
                reader=stage.OriginalReader('auditor_guard_fixture',dict(sources=known)) if False else None
                with self.assertRaises(PermissionError):stage.code_check({paths[0]:known[paths[0]]})
                with self.assertRaises(PermissionError):stage.code_check({'data/raw/forbidden':'0'*64})

if __name__=='__main__':unittest.main()
