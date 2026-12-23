"""Ideal calendar geometry from the Julian rule. Reads no text or image."""
from collections import Counter
from itertools import product
from math import comb, prod


def first_sunday(year):
    # Monday is day zero for the Julian day number at noon.
    y = year+4799
    jan_first = 1+(153*10+2)//5+365*y+y//4-32083
    return (6-jan_first%7)%7   # January 1 is A.


def shifts(first_year):
    dates = list(range(first_year,first_year+28))
    first = [first_sunday(y) for y in dates]
    leap = [i for i,y in enumerate(dates) if y%4==0]
    # For a leap year the second Sunday letter precedes the first by one.
    second = {i:(first[i]-1)%7 for i in leap}
    return [[sum((first[(direction*i+k)%28]-1)%7 == second[i] for i in leap)
             for k in range(28)] for direction in (1,-1)]


def concurrent(year):
    effective = (first_sunday(year)-(year%4==0))%7
    # The weekday on March 24, numbered from Sunday=1.
    return (5-effective)%7+1


def concurrent_shifts(first_year):
    c = [concurrent(y) for y in range(first_year,first_year+28)]
    return [[sum(c[i]==c[(direction*i+k)%28] for i in range(28))
             for k in range(28)] for direction in (1,-1)]


def nearest_wrong_rotation(size):
    """Exact Hamming distance distribution over unordered calendar subsamples."""
    c = [concurrent(y) for y in range(1350,1378)]
    errors = [tuple(int(v!=c[(i+s)%28]) for s in range(1,28)) for i,v in enumerate(c)]
    if not all(v==errors[i%4] for i,v in enumerate(errors)):
        raise ValueError("The expected four-year alias pattern failed")
    distances = Counter()
    for counts in product(range(8), repeat=4):
        if sum(counts)!=size:
            continue
        nearest = min(sum(n*e for n,e in zip(counts,shift)) for shift in zip(*errors[:4]))
        distances[nearest] += prod(comb(7,n) for n in counts)
    if sum(distances.values())!=comb(28,size):
        raise ArithmeticError("Incomplete calendar subsample space")
    return distances


if __name__=="__main__":
    for year in (1350,1458,1477,1501,1534):
        forward,backward = shifts(year)
        print(year,chr(65+first_sunday(year)),
              "all-seven forward shifts",[i for i,s in enumerate(forward) if s==7],
              "other forward scores",sorted(set(forward)-{7}),
              "reverse scores",sorted(set(backward)))
    f,r = concurrent_shifts(1350)
    print("1350-1377 all-year key",sorted(enumerate(f),key=lambda v:-v[1])[:7],
          "reversal scores",sorted(set(r)))
    for size in (8,12,17):
        print(size,"eligible positions, minimum Hamming distances",dict(sorted(nearest_wrong_rotation(size).items())))
