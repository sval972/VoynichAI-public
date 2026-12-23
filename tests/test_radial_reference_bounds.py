from itertools import product
from math import pi, sin

from tools.radial_reference_bounds import angular_bounds, center_error, index_intervals


def test_wrapping_ties_missing_centers_and_open_interiors():
    ring = index_intervals([(1,1),None,(181,181),(271,271)])
    assert ring[1] == (1,181)
    assert angular_bounds(ring,{0},(359,361)) == (False,True)
    circle = index_intervals([(0,0),(90,90),(180,180),(270,270)])
    assert angular_bounds(circle,{0},(359,361)) == (True,True)
    assert angular_bounds(circle,{0},(45,45)) == (False,True)
    assert angular_bounds(circle,{0},(46,46)) == (False,False)
    assert angular_bounds(circle,{0},None) == (False,True)
    assert angular_bounds(circle,{0},(-91,-89),1) == (True,True)
    assert center_error(0,0,0) == 180 and center_error(10,0,0) == 0


def test_disk_envelopes_contain_every_discretized_reference_configuration():
    intervals = [(-3,3),(76,93),(165,181),(271,285),(313,325)]
    ring = index_intervals(intervals)
    for k,grace,x in product(range(5),(0,1),range(-4,361,7)):
        obs = (x-3,x+3)
        sure,maybe = angular_bounds(ring,{k},obs,grace)
        valid = {(k+i)%5 for i in range(-grace,grace+1)}
        for points in product(*intervals):
            for angle in obs:
                d = [abs((v-angle+180)%360-180) for v in points]
                nearest = {i for i,v in enumerate(d) if v==min(d)}
                if sure:
                    assert nearest <= valid
                if nearest & valid:
                    assert maybe


def test_68_station_intake_precision_and_quarter_alias():
    centers = [360*i/68+1.2*sin(2*pi*i/68)+0.45*sin(2*pi*i/17) for i in range(68)]
    markers = [2,39,51,25,3,8,20,25,34,39,54,59]
    for half,shift,expected in (
        (.65,0,[12,12]),(.65,1,[0,12]),(.65,2,[0,0]),(.65,17,[12,12]),
        (1.5,0,[12,12]),(1.5,1,[12,12]),(1.5,2,[0,12]),(1.5,17,[12,12]),
    ):
        ring = index_intervals([(a-half,a+half) for a in centers])
        upper = [0,0]
        for i in markers:
            a = centers[(i+shift)%68]
            for grace in (0,1):
                _,maybe = angular_bounds(ring,set(range(i%17,68,17)),(a-half,a+half),grace)
                upper[grace] += int(maybe)
        assert upper==expected
