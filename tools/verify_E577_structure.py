from pathlib import Path
import sys,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E577_preregistration.json','data/metadata/E577_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E577_KNOWN_TRAIN_STRUCTURAL_CENSUS');p=load('data/metadata/E577_preregistration.json');out=Path('results/E577/v1');source=load('results/E498/v1/case_0.json')['input']['actual_plaintext'];stored=load(out/'literal_training_rows.json');assert len(source)==718 and len(stored)==718;rows=[]
for i,w in enumerate(source):
    unit=[]
    for c in w:
        if unicodedata.category(c).startswith('M') and unit and not unicodedata.category(unit[-1][0]).startswith('M'):unit[-1]+=c
        else:unit.append(c)
    rows.append(dict(index=i,literal_word=w,units=unit,letter_leading=all(unicodedata.category(u[0]).startswith('L') for u in unit)))
assert rows==stored;previous_eligible=set();previous_seed=set();candidate=None;counts=[]
for maximum in p['max_unit_lengths']:
    r=load(out/('max_'+str(maximum)+'.json'));eligible=[];seen=set()
    for row in rows:
        if row['literal_word'] not in seen and row['letter_leading'] and 2<=len(row['units'])<=maximum:seen.add(row['literal_word']);eligible.append(row)
    assert eligible==r['eligible_rows'];ids={row['index'] for row in eligible};assert previous_eligible<=ids;previous_eligible=ids
    # Build independent word-to-word breadth-first components using literal unit
    # intersections; this shares neither union-find state nor production traversal.
    todo=set(ids);components=[];by_id={row['index']:row for row in eligible}
    while todo:
        frontier=[min(todo)];component=set();labels=set()
        while frontier:
            index=frontier.pop()
            if index in component:continue
            component.add(index);labels.update(by_id[index]['units']);todo.discard(index)
            frontier.extend(j for j in todo if set(by_id[j]['units'])&set(by_id[index]['units']))
        components.append((tuple(sorted(component)),tuple(sorted(labels))))
    actual={(tuple(sorted(c['word_indices'])),tuple(c['unit_labels'])) for c in r['components']};assert actual==set(components);seedcomp=next(c for c in components if p['seed_index'] in c[0]);assert tuple(sorted(r['seed_component']['word_indices']))==seedcomp[0];assert previous_seed<=set(seedcomp[0]);previous_seed=set(seedcomp[0])
    chosen=[by_id[p['seed_index']]]
    while len(chosen)<4:
        labelset={u for row in chosen for u in row['units']};options=[row for row in eligible if row not in chosen and labelset&set(row['units'])]
        if not options:break
        chosen.append(min(options,key=lambda row:row['index']))
    active=sorted({u for row in chosen for u in row['units']});ready=len(chosen)==4 and len(active)<=8;assert chosen==r['selected_rows'] and active==r['active_units'] and (r['selection_status']=='READY')==ready
    if ready and candidate is None:candidate=dict(max_units=maximum,selected_rows=chosen,active_units=active,source_selection_only_not_inference=True)
    if maximum==2:assert len(eligible)==27 and len(seedcomp[0])==1
    counts.append(dict(max_units=maximum,eligible=len(eligible),seed_component=len(seedcomp[0]),ready=ready))
selected=load(out/'prospective_candidate.json');assert selected['candidate']==candidate and selected['status']==('READY' if candidate is not None else 'NO_CANDIDATE');assert 'Ran 10 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert load(out/'summary.json')['status']=='COMPLETE'
dump(out/'independent_structure_audit.json',dict(status='pass_literal_training_structure_census',P1=True,P2=True,P3=True,P4=True,counts=counts,candidate=selected,all718literal_rows_reconstructed=True,independent_word_graph_BFS=True,no_inference_or_new_text=True));print(dict(status='PASS',counts=counts,candidate_max_units=None if candidate is None else candidate['max_units']))
