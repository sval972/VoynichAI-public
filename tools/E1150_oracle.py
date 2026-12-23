"""Independent forward first-word integration and suffix likelihood calculation."""
import math
from tools.E1112_word_oracle import END

def kernel(oracle,deadline=None):
    r=oracle.rows;r.absorb(deadline);logs=[None]+[oracle.word_log(k) for k in range(1,65)]
    return dict(glyphs=list(oracle.gs),arrival_mass=r.r0.tolist(),first_word_end_probability=r.t0,word_count_log_probabilities=logs,arrival_is_NOT_normalized=True,maximum_word_count=64)

def score(law,kernel_record,tail,K):
    assert 3<=K<=64 and len(tail.split(' '))==K-1 and all(tail.split(' '));initial=kernel_record['arrival_mass'][kernel_record['glyphs'].index(tail[0])];h=(' ',tail[0]);terms=[math.log(initial)]
    for u in [*tail[1:],END]:terms.append(math.log(float(law.row(h)[u])));h=(h[-1],u)
    numerator=math.fsum(terms);normal=kernel_record['word_count_log_probabilities'][K];return dict(arrival_mass=initial,arrival_log_mass=math.log(initial),tail_numerator_log_probability=numerator,whole_line_count_log_probability=normal,conditional_tail_log_probability=numerator-normal)
