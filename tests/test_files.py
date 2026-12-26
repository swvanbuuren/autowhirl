import numpy as np
import pytest

from autowhirl.auto import read_branches

# Shortened AUTO branch file with two branches; the last value of the first
# branch has a three-digit exponent, which Fortran writes without an 'E'.
BRANCH_FILE = """\
   0  -1.7976+308  1.7976+308 -1.7976+308  1.7976+308
   0   NDIM=   2   IPS =   1   IRS =   0   ILP =   1
   0    PT  TY  LAB    PAR(1)             L2-NORM
   1    -1   9    1  0.0000000000E+000  0.0000000000E+000
   1    -2   0    0  3.4095930116E-003  1.9707207665E-002
   1   -68   2    2  8.2393578471E-002  1.3239542243E+000
   1    69   0    0  8.2385139121E-002  1.0000000000+100
   0   NDIM=   2   IPS =   2   IRS =   4   ILP =   0
   0    PT  TY  LAB    PAR(1)             L2-NORM               PERIOD
   2     1   3    3  5.8637140677E-002  5.1262531001E+000  1.0000000000E+000
   2     2   0    0  5.8600000000E-002  5.1200000000E+000  1.1000000000E+000
"""


@pytest.fixture
def branches(tmp_path):
    path = tmp_path / 'fort.7'
    path.write_text(BRANCH_FILE, encoding='utf-8')
    return read_branches(path)


def test_branches_are_split_at_headers(branches):
    assert [b.number for b in branches] == [1, 2]
    assert branches[0].columns == ('PAR(1)', 'L2-NORM')
    assert branches[1].columns == ('PAR(1)', 'L2-NORM', 'PERIOD')
    assert [len(b) for b in branches] == [4, 2]


def test_sign_of_point_number_gives_stability(branches):
    np.testing.assert_array_equal(branches[0].points, [1, 2, 68, 69])
    np.testing.assert_array_equal(branches[0].stable, [True, True, True, False])


def test_exponent_without_e_is_read(branches):
    assert branches[0]['L2-NORM'][-1] == pytest.approx(1e100)


def test_special_points_are_the_labelled_points(branches):
    special = branches[0].special_points()
    assert [(p.type, p.label) for p in special] == [('EP', 1), ('LP', 2)]
    assert special[1].values['PAR(1)'] == pytest.approx(8.2393578471e-2)
