"""Independent nominal-color source-channel and exact key-value replay."""
from pathlib import Path
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.E680_independent_bridge import verify as verify_direct_alias
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze','channel_output_freeze','bridge_output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E682_'+n+'.json')['bindings'])
for tag in ['E682_CAPTION_CHANNEL_QUALIFICATION','E682_SOURCE_CAPTION_CHANNEL','E682_CONDITIONAL_SOURCE_BRIDGE']:check_guard(tag)
def manual(records,label):
    groups=[];parts=[];black=[];white=[];unknown=[];decoded=True
    for rec in records:
        state=rec['paint_state'];strings=[p for p in rec['original_operator']['pieces'] if p['kind']=='STRING'];hasstrings=bool(strings);valid=hasstrings and all(p.get('font_decoded_label') is not None for p in strings);text=''.join(p['font_decoded_label'] for p in strings) if valid or not hasstrings else None;basic=valid and state.get('text_render_mode')==0 and state.get('fill_alpha')==1 and state.get('transparency_qualified') and state.get('blend')=='Normal' and state.get('softmask') in ['None','/None'];fill=state.get('fill');ch='BLACK_FILL_INSTRUCTION' if basic and fill in [['GRAY',[0]],['RGB',[0,0,0]]] else 'WHITE_FILL_INSTRUCTION' if basic and fill in [['GRAY',[1]],['RGB',[1,1,1]]] else 'OTHER_OR_UNQUALIFIED'
        if text is None:decoded=False
        else:parts.append(text)
        if ch=='BLACK_FILL_INSTRUCTION':black.append(text)
        elif ch=='WHITE_FILL_INSTRUCTION':white.append(text)
        else:unknown.append(rec['operation_index'])
        groups.append(dict(operation_index=rec['operation_index'],channel=ch,font_decoded_text=text))
    alltext=''.join(parts).strip() if decoded else None;bt=''.join(black).strip();wt=''.join(white).strip();equal=lambda text:label is not None and text is not None and ''.join(text.split())==''.join(label.split())
    return dict(all_extracted_text=alltext,black_instruction_text=bt,white_instruction_text=wt,unqualified_operation_indices=unknown,classified_operations=groups,expected_frozen_label=label,strict_all_text_matches=equal(alltext),black_caption_matches=not unknown and equal(bt),caption_policy='OPAQUE_NORMAL_GRAY0_OR_RGB000_FILL_ONLY',not_visibility_or_white_invisibility_proof=True)
questions=read('results/E682/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(questions)==2048
for q in questions:assert manual(q['records'],q['expected_label'])==q['observation']
paint={x['operation_index']:x for x in read('results/E681/v1/SOURCE_V2/all_page7_text_paint_states.jsonl.gz')};oldcells={c['cell_id']:c for c in read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz') if c['pdf_page']==7 and c['column']==0};annotation={x['row']:x['printed'] for x in load('data/metadata/E676_table_cell_annotations.json')['key_value_rows']};cells=read('results/E682/v1/CHANNEL/all_caption_cells.jsonl.gz');assert len(cells)==len(oldcells)==36;channelcounts=collections.Counter();white=[]
for c in cells:
    original=oldcells[c['cell_id']];assert c['original_strict_cell']==original and c['row']==original['row'];records=[paint[z['operation_index']] for z in original['operator_references']];assert records==c['source_paint_records'];obs=manual(records,annotation.get(c['row']));assert obs==c['observation'] and obs['all_extracted_text']==original['printed_text']
    for operation in obs['classified_operations']:
        channelcounts[operation['channel']]+=1
        if operation['channel']=='WHITE_FILL_INSTRUCTION':white.append(dict(cell_id=c['cell_id'],operation=operation))
assert dict(channelcounts)=={'BLACK_FILL_INSTRUCTION':75,'WHITE_FILL_INSTRUCTION':3};assert [c['row'] for c in cells if c['row']>0 and not c['observation']['strict_all_text_matches']]==[2,17,23];assert all(c['observation']['black_caption_matches'] for c in cells if c['row']>0)
oldrows=load('results/E676/v1/ASSOCIATION_V2/source_key_rows.json');rows=load('results/E682/v1/BRIDGE/conditional_key_rows.json');cellby={c['cell_id']:c for c in cells};assert len(rows)==len(oldrows)==35
for old,new in zip(oldrows,rows,strict=True):
    obs=cellby[old['label_cell']]['observation'];assert new['value']==old['value'] and new['glyph_candidates']==old['glyph_candidates'] and new['glyph_cell']==old['glyph_cell'];assert new['label_verified']==obs['black_caption_matches'] and new['observed_label_text']==obs['black_instruction_text'];assert new['strict_all_text_label']==old['observed_label_text'] and new['strict_all_text_label_verified']==old['label_verified'];assert new['classified_source_operations']==obs['classified_operations'] and new['label_evidence_policy']=='CONDITIONAL_BLACK_FILL_INSTRUCTION_CHANNEL_NOT_VISIBILITY_PROOF'
trans=load('results/E676/v1/ASSOCIATION_V2/source_transcription_pairs.json');base=load('results/E682/v1/BRIDGE/same_font_bridge.json');lookup=collections.defaultdict(list);names=collections.defaultdict(set)
def glyphkey(g):return tuple(g['font_object']),g['encoded_hex']
for row in rows:
    if row['label_verified']:
        for glyph in row['glyph_candidates']:
            for value in row['value']['alternatives']:lookup[glyphkey(glyph)].append(dict(kind=row['value']['kind'],value=value,key_row=row['row'],glyph_reference=glyph['source_reference']))
for pair in trans:
    if pair['code_label'] and len(pair['glyph_candidates'])==1:names[pair['code_label']].add(glyphkey(pair['glyph_candidates'][0]))
matched=set()
for pair,entry in zip(trans,base['entries'],strict=True):
    assert pair==entry['source_pair'];gs=pair['glyph_candidates'];code=pair['code_label'];values=[]
    if not code and not gs:status='EMPTY_TABLE_PAIR'
    elif not code or len(gs)!=1 or pair['uncertified_label_or_glyph']:status='INCOMPLETE_OR_UNCERTIFIED_CELL'
    elif len(names[code])>1:status='AMBIGUOUS_CODE_GLYPH'
    elif not lookup[glyphkey(gs[0])]:status='UNMAPPED_PUBLISHED_KEY_GLYPH'
    else:status='RECONSTRUCTED_SUPPLIED_VALUES';values=lookup[glyphkey(gs[0])];matched.add(glyphkey(gs[0]))
    assert entry['status']==status and entry['supplied_values']==values
assert base['unqualified_key_rows']==[];assert base['unmatched_key_glyphs']==[dict(font_object=list(k[0]),encoded_hex=k[1],value_records=v) for k,v in sorted(lookup.items()) if v and k not in matched]
aliases=load('results/E679/v1/COMPARISON_V2/qualified_program_aliases.json');units=read('results/E679/v1/FONTS_V2/all_used_units.jsonl.gz');extended=load('results/E682/v1/BRIDGE/one_alias_supplied_bridge.json');assert verify_direct_alias(base,rows,aliases,units,extended)=='EXTENDED';key={e['source_pair']['code_label']:e['supplied_values'] for e in extended['entries'] if e['status']=='RECONSTRUCTED_SUPPLIED_VALUES'};assert key==load('results/E682/v1/BRIDGE/supplied_code_relation.json') and len(key)==79
oldkey=load('results/E680/v1/BRIDGE/supplied_code_relation.json');diff=[]
sem=lambda values:sorted({(v['kind'],v['value'],v['key_row']) for v in values})
for code in sorted(set(oldkey)|set(key)):
    if sem(key.get(code,[]))!=sem(oldkey.get(code,[])):diff.append(dict(source_code=code,old_semantic_values=sem(oldkey.get(code,[])),new_semantic_values=sem(key.get(code,[]))))
saved_diff=load('results/E682/v1/BRIDGE/source_semantic_differences.json');assert [{**d,'old_semantic_values':[list(x) for x in d['old_semantic_values']],'new_semantic_values':[list(x) for x in d['new_semantic_values']]} for d in diff]==saved_diff;assert [d['source_code'] for d in diff]==['fem','grl','no']
for code,values in oldkey.items():
    for v in values:assert any(all(w[k]==v[k] for k in ['kind','value','key_row','glyph_reference']) for w in key[code])
dump(Path('results/E682/v1/independent_audit.json'),dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),qualification_cases=2048,caption_cells=36,source_operations=78,channel_counts=dict(channelcounts),strict_qualified_value_rows=32,black_qualified_value_rows=35,white_operations_retained=white,conditional_supplied_code_count=79,changed_source_codes=['fem','grl','no'],all_old_values_preserved=True,no_producer_caption_join_extension_imports=True,no_cipherbody_answers_or_visibility_claim=True));print(dict(all_complete=True,cells=36,operations=78,conditional_key_codes=79,strict_rows=32,black_rows=35))
