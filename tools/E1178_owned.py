"""New owned packets; old E1177invented inputs and code remain unchanged."""
from tools.E1177_owned import full_data as earlier_data
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from src.statistics.productive_q_words import START,EOS

def full_data():
    data=earlier_data()
    for folds in data['models'].values():
        for f in folds:
            for m in ('FULL_PROFILE','EMISSION_MAIN_EFFECT'):
                for c in ('A','B'):
                    law=FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]);r=law.row((START,law.glyphs[0]));end=r[EOS]/(r[' ']+r[EOS]);k=f['kernels']['models'][m][c];k['first_word_end_probability']=float(end);k['arrival_mass']=[float((1-end)*law.first[u]) for u in law.glyphs]
    data['analytic_firstword_arrivals']=True
    return data
