import pytest

from gamslib.datacite.models import Funder


def test_funder_requires_id_or_name():
    with pytest.raises(ValueError, match="At least one of id or name"):
        Funder()


def test_funder_as_dict():
    funder = Funder(id="https://ror.org/123", name="Example Foundation")

    assert funder.as_dict() == {
        "id": "https://ror.org/123",
        "name": "Example Foundation",
    }
