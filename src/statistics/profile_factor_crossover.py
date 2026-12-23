"""Two normalized crossed factors of a BASE law and a fixed profile mixture."""
from math import log
from src.statistics.conditioned_hurdle_cells import cell_key,draw_cell
from src.statistics.hurdle_edge_cells_fast import fast_hurdle_cell_log_mass
from src.statistics.productive_profile_state import lse

MODES=('PROFILE_INTERIOR','PROFILE_CELL')


def factor_logs(laws,prior,word,audit=False):
    assert len(laws)==3 and len(prior)==2 and all(p>0 for p in prior) and abs(sum(prior)-1)<1e-12
    logs=[law.log_probability(word) for law in laws]
    cells=[fast_hurdle_cell_log_mass(law,word,audit) for law in laws]
    mixture=lse([log(p)+x for p,x in zip(prior,logs[:2])])
    mixed_cell=lse([log(p)+x for p,x in zip(prior,cells[:2])])
    return (cells[2]+mixture-mixed_cell,mixed_cell+logs[2]-cells[2])


def draw_factor(laws,prior,mode,rng,audit=False):
    assert mode in MODES and len(laws)==3 and len(prior)==2
    assert all(p>0 for p in prior) and abs(sum(prior)-1)<1e-12
    assert len({law.kernel.fresh.width for law in laws})==1
    if mode=='PROFILE_INTERIOR':
        prototype=laws[2].draw(rng);cell=cell_key(laws[2],prototype)
        cell_logs=[fast_hurdle_cell_log_mass(law,prototype,audit) for law in laws[:2]]
        weights=[log(p)+x for p,x in zip(prior,cell_logs)];peak=max(weights)
        from math import exp
        z=rng.choices((0,1),weights=[exp(x-peak) for x in weights],k=1)[0]
        return draw_cell(laws[z],cell,rng,audit)
    z=rng.choices((0,1),weights=prior,k=1)[0]
    prototype=laws[z].draw(rng);cell=cell_key(laws[z],prototype)
    return draw_cell(laws[2],cell,rng,audit)
