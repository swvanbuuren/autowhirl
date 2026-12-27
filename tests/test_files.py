import numpy as np
import pytest

from autowhirl.auto import read_branches, read_spectra

# Shortened AUTO branch file with an equilibrium branch and a branch of
# periodic orbits, whose column names contain spaces. The last value of the
# first branch has a three-digit exponent, which Fortran writes without an 'E'.
BRANCH_FILE = """\
   0  -1.7976+308  1.7976+308 -1.7976+308  1.7976+308
   0   NDIM=   2   IPS =   1   IRS =   0   ILP =   1
   0    PT  TY  LAB    PAR(1)             L2-NORM
   1    -1   9    1  0.0000000000E+000  0.0000000000E+000
   1    -2   0    0  3.4095930116E-003  1.9707207665E-002
   1   -68   2    2  8.2393578471E-002  1.3239542243E+000
   1    69   0    0  8.2385139121E-002  1.0000000000+100
   0   NDIM=   2   IPS =   2   IRS =   4   ILP =   0
   0    PT  TY  LAB    PAR(1)            MAX U(1)            PERIOD
  -2     1   3    3  5.8637140677E-002  6.0000000000E-001  1.0000000000E+000
  -2    -2   0    0  5.8600000000E-002  6.1000000000E-001  1.1000000000E+000
"""


@pytest.fixture
def branches(tmp_path):
    path = tmp_path / 'fort.7'
    path.write_text(BRANCH_FILE, encoding='utf-8')
    return read_branches(path)


def test_branches_are_split_at_headers(branches):
    assert [b.number for b in branches] == [1, 2]
    assert [b.periodic for b in branches] == [False, True]
    assert [len(b) for b in branches] == [4, 2]


def test_column_names_can_contain_spaces(branches):
    assert branches[1].columns == ('PAR(1)', 'MAX U(1)', 'PERIOD')


def test_sign_of_point_number_gives_stability(branches):
    np.testing.assert_array_equal(branches[0].stable, [True, True, True, False])


@pytest.mark.parametrize(
    'constants',
    [
        pytest.param('IPS = 1 ISP = 2 ISW = 2', id='two-parameter curve'),
        pytest.param('IPS = 2 ISP = 0 ISW = 1', id='no multipliers'),
        pytest.param('IPS = 4 ISP = 2 ISW = 1', id='boundary value problem'),
    ],
)
def test_stability_is_unknown_if_auto_does_not_compute_it(tmp_path, constants):
    path = tmp_path / 'fort.7'
    path.write_text(
        f'   0   {constants}\n'
        '   0    PT  TY  LAB    PAR(1)\n'
        '   1     1   9    1  0.0000000000E+000\n',
        encoding='utf-8',
    )
    assert read_branches(path)[0].stable is None


def test_exponent_without_e_is_read(branches):
    assert branches[0]['L2-NORM'][-1] == pytest.approx(1e100)


def test_special_points_are_the_labelled_points(branches):
    special = branches[0].special_points()
    assert [(p.type, p.label) for p in special] == [('EP', 1), ('LP', 2)]
    assert special[1].values['PAR(1)'] == pytest.approx(8.2393578471e-2)


def test_spectra_follow_the_points_of_the_branches(tmp_path):
    def spectrum(branch, point, stable):
        return (
            f'{branch:4}{point:6}         Eigenvalues  :   Stable:{stable:4}\n'
            f'{branch:4}{point:6}         Eigenvalue  1:  -1.0E+00   2.0E+00\n'
        )

    path = tmp_path / 'fort.9'
    path.write_text(
        spectrum(1, 9998, 1)
        + spectrum(1, 9999, 1)
        + spectrum(1, 9999, 0)  # repeated step: replaces the previous one
        + spectrum(1, 1, 0)  # AUTO starts again at 1
        + spectrum(1, 1, 1)  # and repeats this step
        + spectrum(2, 2, 1),  # next branch
        encoding='utf-8',
    )
    first, second = read_spectra(path)
    assert [(s.index, s.stable) for s in first] == [
        (9997, 1),
        (9998, 0),
        (9999, 1),
    ]
    assert [(s.index, s.stable) for s in second] == [(1, 1)]
    assert first[0].values == [-1 + 2j]
