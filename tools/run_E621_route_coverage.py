from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,itertools,functools,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E621_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E621/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
def paths(text,rules,cap):
    if any(not value for code,value in rules):raise ValueError('Empty spelling outside finite acyclic inverse scope')
    @functools.lru_cache(None)
    def visit(at):
        if at==len(text):return [()]
        rows=[]
        for code,value in rules:
            if text.startswith(value,at):
                rows.extend((code,)+tail for tail in visit(at+len(value)))
                if len(rows)>cap:raise OverflowError('PATH_CAP')
        return rows
    try:return dict(status='COMPLETE',paths=[list(r) for r in visit(0)])
    except OverflowError:return dict(status='CENSORED',paths=None)
fixtures=0
for values in itertools.product(['a','b','aa'],repeat=2):
    rules=list(zip(['A','B'],values))
    for n in [1,2,3]:
        for letters in itertools.product('ab',repeat=n):
            text=''.join(letters);expected={seq for length in range(1,n+1) for seq in itertools.product(['A','B'],repeat=length) if ''.join(dict(rules)[c] for c in seq)==text};r=paths(text,rules,1000);assert r['status']=='COMPLETE' and set(map(tuple,r['paths']))==expected;fixtures+=1
assert fixtures==126 and paths('aaa',[('A','a'),('B','a')],2)['status']=='CENSORED';refused=False
try:paths('a',[('A','')],100)
except ValueError:refused=True
assert refused;dump(out/'fixtures.json',dict(status='pass',sourcefree_oracle_cases=fixtures,alias_paths_preserved=True,cap_not_completeness=True,empty_spelling_refused=True))
labels=p['initial_word_types']+load('results/E609/v1/selection.json')['selected_words'];relations=load('results/E413/v1/source_relations.json');extra={(r['source'],r['word']):r for r in load('results/E609/v1/source_option_routes.json')};alphas=load('results/E590/v1/alphabets.json');allpaths={};matrix={};receipts=[]
for source in relations:
    name=source['source'];lines=Path(name).read_text(encoding='utf-8-sig').splitlines();rules=[line.split() for line in lines[4:] if line.strip()];assert all(len(r)==2 for r in rules) and len(dict(rules))==len(rules);actual=[dict(code=row[0],spelling=row[1],source_line=i+5) for i,line in enumerate(lines[4:]) if line.strip() for row in [line.split()]];assert actual==source['all_rules'];a=alphas[name];assert a['formal_labels']==sorted(dict(rules)) and a['atom_alphabet']==[chr(0xe000+i) for i in range(len(rules))] and a['label_to_atom']==dict(zip(a['formal_labels'],a['atom_alphabet']));frozen=[];allpaths[name]={}
    for i,word in enumerate(labels):
        r=paths(word,rules,p['max_paths']);assert r['status']=='COMPLETE' and r['paths'];allpaths[name][word]=r['paths'];old=next(g for g in source['graphs'] if g['word']==word)['result'] if i<6 else extra[name,word]['result'];assert old['paths_complete'] and set(map(tuple,old['code_sequences']))==set(map(tuple,r['paths']))
        if i<6:frozen.append(old['code_sequences'])
    matrix[name]=list(itertools.product(*frozen));assert len(matrix[name])==16;receipts.append(dict(source=name,raw_sha256=sha(name),atoms=len(rules),full_L2_domain=len(rules)+len(rules)**2,path_counts={w:len(allpaths[name][w]) for w in labels},initial_cartesian_routes=16))
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};cells=[c for c in load('results/E590/v1/native_cells.json') if c['max_codeword_length']==2];celllookup={};modelrows=[]
for cell in cells:
    c=cell['source_cell'];source=c['source'];direction=c['direction'];route=matrix[source][c['route_index']];a=alphas[source];expected=[[''.join(a['label_to_atom'][code] for code in (path[::-1] if direction=='REVERSED_UNITS' else path))] for path in route]
    for word in labels[6:]:expected.append([''.join(a['label_to_atom'][code] for code in (path[::-1] if direction=='REVERSED_UNITS' else path)) for path in extra[source,word]['result']['code_sequences']])
    mid=cell['model_id'];assert models[mid+'_18']['observed_option_groups']==expected and models[mid+'_18']['atom_alphabet']==a['atom_alphabet'] and models[mid+'_18']['max_codeword_length']==2;celllookup[source,direction,c['view'],c['route_index']]=mid;modelrows.append(dict(model_id=mid+'_18',source=source,direction=direction,view=c['view'],route_index=c['route_index'],all_eighteen_source_groups_verified=True))
assert len(cells)==len(celllookup)==256
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
def eq(qs):return tuple(sorted({(tuple(w),raw) for w,raw in qs}))
oldlookup={(q['model_id'],eq(q['positive_queries'])):q['question_id'] for q in read('results/E605/v1/questions.jsonl.gz')};newlookup={q['origin_E605_question_id']:q for q in read('results/E610/v1/questions.jsonl.gz')};best=load('results/E619/v1/best_native_answers_AUDIT_DERIVED.json');targets=[]
for proposal in load('results/E602/v1/proposals.json'):
    identity=proposal['identity'];view=identity['view'];direction=identity['direction']
    for source in matrix:
        for ri in range(16):
            mid=celllookup[source,direction,view,ri];s=models[mid+'_18'];queries=[[identity['word_assignment'][word],s['observed_option_groups'][i][0]] for i,word in enumerate(labels[:6])];oldqid=oldlookup[mid,eq(queries)];q=newlookup[oldqid];assert q['model_id']==mid+'_18' and eq(q['positive_queries'])==eq(queries) and best[q['question_id']]['status']=='IMPOSSIBLE' and any(r.get('proposal_id')==proposal['proposal_id'] for r in q['origin_refs']);targets.append(dict(proposal_id=proposal['proposal_id'],question_id=q['question_id'],model_id=mid+'_18',source=source,registered_direction=direction,view=view,route_index=ri,all_source_permitted_initial_routes_covered=True,eighteen_group_status='IMPOSSIBLE'))
assert len(targets)==len({r['question_id'] for r in targets})==224 and time.monotonic()-start<p['max_seconds'];dump(out/'literal_source_paths.json',allpaths);dump(out/'source_receipts.json',receipts);dump(out/'native_model_coverage.json',modelrows);dump(out/'fixed_proposal_coverage.json',targets);dump(out/'summary.json',dict(status='COMPLETE_SOURCE_SCOPE_RECONSTRUCTION',sources=2,initial_routes_per_source=16,native_models=256,fixed_native_targets=224,proposals=7,all_eighteen_or_groups_complete=True,proposal_counts=dict(collections.Counter(r['proposal_id'] for r in targets)),each_proposal_only_its_registered_direction=True,no_new_cipher_decisions=True,seconds=time.monotonic()-start));print(load(out/'summary.json'))
