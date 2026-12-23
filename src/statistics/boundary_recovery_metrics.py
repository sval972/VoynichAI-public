"""Reference cut metrics in observed codepoint coordinates; no language claim."""
from fractions import Fraction
from src.statistics.exact_char_prior import fraction_record

def boundary_scores(tp,fp,fn):
    if any(type(v) is not int or v<0 for v in [tp,fp,fn]):raise ValueError('Nonnegative integer counts required')
    return dict(boundary_true_positives=tp,boundary_false_positives=fp,boundary_false_negatives=fn,boundary_precision=fraction_record(Fraction(tp,tp+fp)) if tp+fp else None,boundary_recall=fraction_record(Fraction(tp,tp+fn)) if tp+fn else None,boundary_F1=fraction_record(Fraction(2*tp,2*tp+fp+fn)) if 2*tp+fp+fn else None)

def validate_cuts(cuts,length):
    if type(length) is not int or length<1 or not isinstance(cuts,(list,tuple)) or not cuts or any(type(c) is not int or not 0<c<=length for c in cuts) or list(cuts)!=sorted(set(cuts)) or cuts[-1]!=length:raise ValueError('Strict positive cut list ending at explicit length required')

def cut_metrics(predicted,reference,length):
    validate_cuts(predicted,length);validate_cuts(reference,length);p=set(predicted[:-1]);r=set(reference[:-1]);ps=set(zip([0]+list(predicted[:-1]),predicted));rs=set(zip([0]+list(reference[:-1]),reference));return dict(**boundary_scores(len(p&r),len(p-r),len(r-p)),matching_token_spans=len(ps&rs),predicted_tokens=len(predicted),reference_tokens=len(reference),exact_cut_list_match=list(predicted)==list(reference))
