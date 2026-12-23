from fractions import Fraction
from src.statistics.exact_char_prior import fraction_record
from src.statistics.boundary_recovery_metrics import validate_cuts

def measure_forecast(positions,expected,reference_cuts):
    if not isinstance(expected,str) or not expected or not isinstance(positions,list) or len(positions)!=len(expected):raise ValueError('Equal nonempty position/target lengths required')
    validate_cuts(reference_cuts,len(expected));counts=dict(correct_emissions=0,wrong_emissions=0,abstentions_unseen=0,abstentions_ambiguous=0);outcomes=[]
    for i,(p,true) in enumerate(zip(positions,expected,strict=True)):
        if type(p.get('position')) is not int or p['position']!=i:raise ValueError('Ordered explicit prediction positions required')
        status=p.get('status');value=p.get('emitted_character')
        if status=='EMIT':
            if not isinstance(value,str) or len(value)!=1:raise ValueError('Emitted value must be one character')
            outcome='CORRECT' if value==true else 'WRONG';counts['correct_emissions' if outcome=='CORRECT' else 'wrong_emissions']+=1
        elif status in ['ABSTAIN_UNSEEN_UNIT','AMBIGUOUS_SAVED_KEYS']:
            if value is not None:raise ValueError('Abstention cannot contain a guessed character')
            outcome=status;counts['abstentions_unseen' if status=='ABSTAIN_UNSEEN_UNIT' else 'abstentions_ambiguous']+=1
        else:raise ValueError('Declared position status required')
        outcomes.append(outcome)
    emitted=counts['correct_emissions']+counts['wrong_emissions'];n=len(expected);start=0;words=0
    for end in reference_cuts:
        words+=int(all(v=='CORRECT' for v in outcomes[start:end]));start=end
    return dict(**counts,total_positions=n,emitted_positions=emitted,coverage_fraction=fraction_record(Fraction(emitted,n)),conditional_emission_accuracy=fraction_record(Fraction(counts['correct_emissions'],emitted)) if emitted else None,all_positions_correct_fraction=fraction_record(Fraction(counts['correct_emissions'],n)),exact_entire_stream=counts['correct_emissions']==n,exact_reference_word_occurrences=words,reference_words=len(reference_cuts),reference_cuts_used_only_as_oracle_evaluation=True,position_outcomes=outcomes)
