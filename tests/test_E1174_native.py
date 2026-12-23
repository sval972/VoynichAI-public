"""Owned native orchestration/source gates; no manuscript reads."""
import unittest,tempfile,contextlib,io as streams,time,json,hashlib
from pathlib import Path
from unittest.mock import patch
from tools import E1171 as io,E1174_io as stage,run_E1174 as worker
from src.statistics import unconditioned_rows as u
from src.statistics import random_row_evaluation as e
from tests.test_random_row_pipeline import tiny
from tools.E1174_native_budget import NativeBudget
class NativeTests(unittest.TestCase):
    def test_tighter_individual_line_density_check(self):
        rows,models=tiny();result=worker.check_line_precision(rows,models)
        self.assertEqual(result['lines'],30);self.assertLessEqual(result['max_absolute_nats'],1e-9)
    def test_exact_output_meter_prior_files_exclusive_and_prewrite_limit(self):
        with tempfile.TemporaryDirectory(dir=stage.R/'tmp') as folder:
            root=Path(folder);out='owned';(root/out).mkdir();(root/out/'prior').write_bytes(b'prior')
            meter=NativeBudget(root,out,time.monotonic(),limit=1000);self.assertEqual(meter.used,5)
            meter.write(out+'/one.json',dict(x=5));meter.write(out+'/two.gz',dict(x=[1,2]),True);meter.verify()
            before=meter.used
            with self.assertRaises(FileExistsError):meter.write(out+'/one.json',dict(x=5))
            self.assertEqual(before,meter.used)
            with self.assertRaises(AssertionError):meter.write(out+'/too_large',dict(x='a'*2000))
            self.assertFalse((root/out/'too_large').exists());meter.verify()
            with self.assertRaises(AssertionError):meter.write('elsewhere',{})
    def test_owned_complete_native_audit_and_metadata_first_refusal(self):
        actual_root=stage.R;rows,models=tiny();compiled={};rows=[dict(r,analysis_role='train') for r in rows]
        for f,m in models.items():compiled[f]=dict(m,**stage.compile_base(u.Base([r['line'] for r in rows if r['fold']!=int(f)],alphabet=('a','b'),cap=u.CAP)))
        templates=[{k:r[k] for k in e.CORE} for r in rows];split={r['group']:dict(split='train',pages=['OWNED']) for r in rows};folds={r['group']:r['fold'] for r in rows}
        class Trap(dict):
            def __getitem__(self,k):
                if k=='line':raise RuntimeError('Protected body must stay unaccessed')
                return super().__getitem__(k)
        with self.assertRaises(AssertionError):worker.validate_frame([Trap(rows[0],analysis_role='val')],templates,split,folds,compiled)
        with tempfile.TemporaryDirectory(dir=actual_root/'tmp') as folder:
            root=Path(folder);self.assertTrue(root.resolve().is_relative_to(actual_root.resolve()))
            with patch.object(io,'R',root),patch.object(stage,'R',root),patch.object(worker,'R',root):
                io.write(worker.MODEL,dict(parameter_only=True,views={v:compiled for v in worker.VIEWS}),True)
                io.write(worker.TEMPLATE,dict(query_K_glyphs_firstword_or_strings_present=False,views={v:templates for v in worker.VIEWS}))
                for v in worker.VIEWS:io.write(f'results/E1174_preparation/{v}/frame.json.gz',rows,True)
                io.write('data/metadata/folio_split.json',split);io.write('data/metadata/E005_development_folds.json',dict(folds=folds));io.write('results/E1174_cost/qualification.json',dict(status='READY'))
                io.write(worker.REG,dict(stage='COMPLETE_NATIVE',sources={p:io.sha(p) for p in worker.INPUTS},passes_per_file=dict(producer=1,auditor=1),bindings={}))
                with contextlib.redirect_stdout(streams.StringIO()):worker.main();worker.main(audit=True)
                self.assertEqual(io.load(worker.OUT+'/audit.json')['audit'],'PASS');self.assertEqual(io.load(worker.OUT+'/v1/summary.json')['generated_lines'],78*len(rows)*2)
                expected=json.loads((actual_root/'data/metadata/E1174_owned_before_meter_output_hashes.json').read_text(encoding='utf8'))['bindings']
                produced=root/worker.OUT/'v1';actual={p.relative_to(produced).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in produced.rglob('*') if p.is_file()}
                self.assertEqual(actual,expected,'Exact complete scientific output preserved by output accounting change')
                with self.assertRaises(FileExistsError):worker.main()
if __name__=='__main__':unittest.main()
