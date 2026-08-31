import pytest

from gamslib.datacite.models import Award


def test_award_requires_id_or_title_number():
    with pytest.raises(ValueError, match="At least one of id or title and number"):
        Award(id=None, title=None, number=None)


def test_award_as_dict():
    award = Award(id="grant-1", title="Example Grant", number="ABC-123")

    assert award.as_dict()["id"] == "grant-1"
    assert award.as_dict()["title"] == "Example Grant"
    assert award.as_dict()["number"] == "ABC-123"
