"""Analytic known-answer cases, independent of Kestrel geometry."""

from math import isclose, pi, sqrt
from linkage_reference import crank_intersections


def test_two_intersections_with_offset_and_fixed_length():
    pivot, arm = (3, 5, 7), (3, 5, 9)
    target = (5, 8, 7)
    # A radius-2 circle with center (3,7) intersects the sphere's
    # radius-2 cross section at X=4 and Z=7 +/- sqrt(3).
    result = crank_intersections(pivot, arm, target, sqrt(13))
    assert isclose(result[0], pi / 6)
    assert isclose(result[1], 5 * pi / 6)


def test_disjoint_crank_has_no_solution():
    assert crank_intersections((0, 0, 0), (0, 0, 2), (10, 4, 0), 1) == ()
