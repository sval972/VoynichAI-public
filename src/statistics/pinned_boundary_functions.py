"""Hash-pinned, isolated definitions for E710's synthetic-input qualification.

This harness is deliberately narrow; it is not a general code sandbox.
"""
from pathlib import Path
from collections import Counter
from types import SimpleNamespace
from io import StringIO
import ast,builtins,hashlib,json,math,re
import numpy as np

SELECTION={'signatures_v27.py':['make_greedy_tokenizer','parse_manuscript','end_start_pct_fast','bilateral_extremity_fast','_boundary_mi','zipfian_boundary_test_fast','joint_profile_match','load_or_calibrate'],'verifier.py':['compute_adaptive_checks','load_or_calibrate']}

def selected_definitions(root):
    records=[];nodes={}
    for filename,names in SELECTION.items():
        path=Path(root)/filename/'body.bin';body=path.read_bytes();text=body.decode('utf8');tree=ast.parse(text);byname={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)};nodes[filename]=[]
        for name in names:
            n=byname[name]
            for x in ast.walk(n):
                if isinstance(x,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.ClassDef)):raise ValueError('Unapproved source construct')
                if isinstance(x,ast.Attribute) and x.attr.startswith('__'):raise ValueError('Dunder access')
                if isinstance(x,ast.Name) and x.id in {'eval','exec','compile','__import__','globals','locals','getattr','setattr','vars'}:raise ValueError('Dynamic capability')
            assert not n.decorator_list;nodes[filename].append(n);records.append(dict(file=filename,function=name,start_line=n.lineno,end_line=n.end_lineno,source_sha256=hashlib.sha256(body).hexdigest(),definition_sha256=hashlib.sha256(ast.get_source_segment(text,n).encode('utf8')).hexdigest()))
    return records,nodes

class PinnedBoundaryHarness:
    def __init__(self,root,expected_definitions):
        records,nodes=selected_definitions(root)
        if records!=expected_definitions:raise ValueError('Frozen extraction changed')
        self.records=records;self.memory={};self.opens=[];self.exists=[];self.messages=[]
        safe={n:getattr(builtins,n) for n in ['len','sorted','sum','min','max','set','dict','list','tuple','range','enumerate','zip','float','int','str','bool']}
        def memory_open(path,mode='r',*args,**kwargs):
            key=str(path);self.opens.append(dict(path=key,mode=mode))
            if mode not in ('r','rt') or key not in self.memory:raise PermissionError('Actual I/O disabled for extracted function')
            return StringIO(self.memory[key])
        def memory_exists(path):self.exists.append(str(path));return str(path) in self.memory
        def no_calibration(*args,**kwargs):raise PermissionError('Calibration forbidden in synthetic qualification')
        common=dict(__builtins__=safe,Counter=Counter,math=math,np=np,re=re,json=json,os=SimpleNamespace(path=SimpleNamespace(exists=memory_exists)),open=memory_open,print=lambda *a,**kw:self.messages.append(' '.join(map(str,a))),CALIBRATION_FILE='synthetic_cache.json',run_calibration=no_calibration)
        self.env={}
        for filename,defs in nodes.items():
            env=dict(common);exec(compile(ast.Module(body=defs,type_ignores=[]),'E710_isolated::'+filename,'exec'),env);self.env[filename]=env
        self.analysis=self.env['signatures_v27.py'];self.verifier=self.env['verifier.py']
    def tokenizer(self,inventory):
        if any(not isinstance(g,str) or not g for g in inventory):raise ValueError('Nonempty source-token precondition')
        return self.analysis['make_greedy_tokenizer'](inventory)
