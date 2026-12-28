import pytest
from pydantic import ValidationError

from autowhirl.auto import Constants


def test_text_matches_auto_constants_format():
    constants = Constants(
        PAR={'1': 0.5},
        NDIM=2,
        ICP=[1, 11],
        EPSL=1e-7,
        DS=1,
        UZR={2: [14.0, 15.0]},
        UZSTOP={1: 0.25},
    )
    assert constants.to_text() == (
        "PAR = {'1': 0.5}\n"
        'NDIM = 2\n'
        'ICP = [1, 11]\n'
        'EPSL = 1e-07\n'
        'DS = 1.0\n'
        'UZR = {2: [14.0, 15.0]}\n'
        'UZSTOP = {1: 0.25}\n'
    )


def test_only_set_constants_are_written():
    assert Constants().to_text() == ''


def test_updated_changes_only_the_copy():
    constants = Constants(DS=0.01)
    changed = constants.updated(DS=-0.01, NMX=10)
    assert constants.values() == {'DS': 0.01}
    assert changed.values() == {'NMX': 10, 'DS': -0.01}


def test_updated_rejects_a_wrong_value():
    with pytest.raises(ValidationError):
        Constants(DS=0.01).updated(NMX='10')


def test_constants_are_immutable():
    with pytest.raises(ValidationError):
        Constants(DS=0.01).DS = 0.02  # ty: ignore[invalid-assignment]


def test_unknown_key_is_rejected():
    with pytest.raises(ValidationError, match='NTSTX'):
        Constants(NTSTX=10)  # ty: ignore[unknown-argument]


@pytest.mark.parametrize(
    'values',
    [
        {'NTST': 1.5},
        {'ITNW': 2},  # AUTO can then repeat a failed step forever
        {'DS': '0.1'},
        {'ICP': 1},
        {'UZSTOP': [1]},
        {'JAC': True},
        {'NCOL': 8},
        {'DSMIN': 0.0},
        {'parnames': ['a']},
    ],
)
def test_wrong_value_is_rejected(values):
    with pytest.raises(ValidationError):
        Constants.model_validate(values)
