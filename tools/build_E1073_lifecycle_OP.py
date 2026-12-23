from pathlib import Path
R=Path(__file__).resolve().parents[1]
text=(R/'tools/E1069_lifecycle.py').read_text().replace('E1069','E1073').replace("common=None,complete_common_contracts_identical=None","common=None,text_witnesses=None,container_and_page_contracts_identical=None")
text=text.replace("source_SHA256=b['sha256'],expected_dimensions=io.read(io.SPEC)['expected_dimensions']","source_SHA256=b['sha256']")
text=text.replace("if p.is_file()and p.suffix not in ['.pyc','.pyo']","if p.is_file()and p.suffix not in ['.pyc','.pyo']")
text=text.replace("paths.update(['tools/E896_common.py'","paths.update(['tools/E1056_io.py','tools/E1054_io.py','tools/E1069_io.py','tools/E1064_selector_B.py','tools/E1013_lifecycle.py','tools/E896_common.py'")
text=text.replace("('results/E1073','*'),('logs/storage_resume_2026_10_03'","('results/E1073','*'),('logs/storage_resume_2026_10_03'")
text=text.replace('JPEG GET','PDF GET').replace('transport/two-decoder/input','transport/two-PDF-text/input').replace('two full-decode common contracts','two separate PDF text witnesses').replace('no decode or human pixels','no PDF parse or human source display')
a=text.index('def prepare():');b=text.index('def record():',a)
text=text[:a]+'''def prepare():
 io.verify();io.guard('OP_E1073_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 rendered=io.render(a);source_view=int(rendered is not None and a['text_witnesses']is not None);raw=rendered if rendered is not None else b'E1073 COMBINED TEXT WINDOW OVER CAP / NO SOURCE TEXT DISPLAY.\\n';root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True,source_views=source_view,combined_window_cap_refused=rendered is None));print('E1073 complete combined selected-text view prepared or refused whole; no source text displayed yet.')
'''+text[b:]
text=text.replace("whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')","whole_exact_bytes_received=True,source_views=i['source_views'],combined_window_cap_refused=i['combined_window_cap_refused'],original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')")
# The live freeze excludes itself as before; scoped PDF binary attributes are part of results scan.
with(R/'tools/E1073_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
for method,name in [('freeze','freeze'),('launch','launch'),('source','source'),('actual','final'),('prepare','prepare'),('record','record')]:
    code="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1073_lifecycle import "+method+'\n'+method+'()\n'
    with(R/('tools/run_E1073_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n')as f:f.write(code)
print('E1073 source/context/two-text witness lifecycle created; no request/parse.')
