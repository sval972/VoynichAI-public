from pathlib import Path
import sys,time,json,collections,gc
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_support_code_decision import PartialSupportModel
p=load('data/metadata/E590_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E590_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E590_NATIVE_INVERSE_INPUT_PREPARATION');out=Path('results/E590/v1');(out/'decisions').mkdir(exist_ok=False);lexica=load(out/'lexica.json');alphabets=load(out/'alphabets.json');models=load(out/'models.json');started=time.monotonic();deadline=started+p['max_seconds'];counts=collections.Counter();records=[];halt=None
with (out/'compilations.jsonl').open('w',encoding='utf8',newline='\n') as compiler:
    for row in models:
        if time.monotonic()>=deadline:break
        identity=row['identity'];lex=lexica[identity['view']];a=alphabets[identity['source']];remaining=deadline-time.monotonic();model=PartialSupportModel(lex['plaintext_words'],identity['observed_occurrences'],lex['unit_inventory'],a['atom_alphabet'],max_codeword_length=identity['max_codeword_length'],max_compile_seconds=min(p['max_compile_seconds'],remaining),**p['limits']);compiler.write(json.dumps(dict(model_id=row['model_id'],compilation=model.compilation(),literal_pool=model.pool,base_smt2=model.base_smt2),ensure_ascii=False,separators=(',',':'))+'\n');compiler.flush()
        # Never turn a completed compilation into an unbudgeted search.
        result=model.check() if time.monotonic()<deadline else dict(status='UNKNOWN_CENSORED',reason_unknown='GLOBAL_PHASE_LIMIT_AFTER_COMPILATION',witness=None,compilation=model.compilation())
        record=dict(model_id=row['model_id'],population=row['population'],result=result);counts[result['status']]+=1
        if result['status']=='POSSIBLE':
            key=dict(result['witness']['bindings']);inverse_atoms={v:k for k,v in a['label_to_atom'].items()};ordered_words=sorted(set(map(tuple,lex['plaintext_words'])));certain=result['witness']['certain_lexical_witness_indices'];annotated=dict(hypothetical_only=True,character_to_formal_labels=[[lex['unit_symbols'][u],[inverse_atoms[c] for c in value]] for u,value in sorted(key.items())],fully_bound_witnesses=[dict(raw_formal_labels=[inverse_atoms[c] for c in raw],literal_dictionary_words=[''.join(lex['unit_symbols'][u] for u in ordered_words[i]) for i in indices]) for raw,indices in zip(sorted(set(identity['observed_occurrences'])),certain)],not_exhaustive_reading_domains=True,not_translation=True);record['readable_witness']=annotated
            if row['population']=='NATIVE_TRAIN' and identity['max_codeword_length']==1:
                dump(out/'CORRECTNESS_HALT_MONO_INVERSION.json',dict(model=row,inverted_key=[[inverse_atoms[value],lex['unit_symbols'][u]] for u,value in sorted(key.items())],certificate=record));halt='NATIVE_MONO_POSITIVE_CONTRADICTS_E505'
        elif row['population']=='KNOWN_CONTROL' and result['status']=='IMPOSSIBLE':halt='KNOWN_POSITIVE_CONTROL_FALSE_NEGATIVE'
        path=out/'decisions'/(row['model_id']+'.json');dump(path,record);records.append(path.as_posix());dump(out/'progress.json',dict(completed=len(records),registered=len(models),current_model=row['model_id'],population=row['population'],view=identity['view'],bound=identity['max_codeword_length'],counts=dict(counts),seconds=time.monotonic()-started,halt=halt));print(dict(model=row['model_id'],population=row['population'],view=identity['view'],bound=identity['max_codeword_length'],status=result['status'],seconds=time.monotonic()-started),flush=True);del model;gc.collect()
        if halt:break
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(records)==len(models) else 'TIME_CENSORED',halt=halt,completed_models=len(records),registered_models=len(models),counts=dict(counts),decision_paths=records,seconds=time.monotonic()-started,no_teacher_key_or_prior_status_loaded=True,no_translation=True))
