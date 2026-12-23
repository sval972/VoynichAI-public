from tools.narbonne_calibration import independent
from tools.radial_reference_bounds import angular_bounds, index_intervals


def test_interval_audit_on_ambiguous_cells_and_turns():
    for radius in (0,0.1,1.5):
        index=index_intervals([(360*i/17-radius,360*i/17+radius) if i!=7 else None
                               for i in range(17)])
        for j in range(-64,160):
            for grace in (0,1):
                mark=(j*360/68-radius,j*360/68+radius)
                for allowed in ({0},{7},{1,9}):
                    assert angular_bounds(index,allowed,mark,grace)==independent(index,allowed,mark,grace)


def test_fourfold_order_without_pointer_semantics_has_exact_aliases():
    index=index_intervals([(360*i/68,360*i/68) for i in range(68)])
    certain=[]
    for shift in range(68):
        bounds=[]
        for i in (1,3,7,18,27,36,47,62):
            allowed={(i%17+17*j+shift)%68 for j in range(4)}
            bounds.append(angular_bounds(index,allowed,index[i]))
        if all(lo and hi for lo,hi in bounds):
            certain.append(shift)
    assert certain==[0,17,34,51]
