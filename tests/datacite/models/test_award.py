"Tests for the Award model in the DataCite module."

import pytest

from gamslib.datacite.models import Award, LocalizedString


def test_requires_id_or_title_number():
    """Test that an Award object requires at least an id or both a title and a number."""
    with pytest.raises(ValueError, match="At least one of id or title and number"):
        Award(id=None, title=None, number=None)

def test_with_id_only():
    """Test that an Award object can be created with only an id."""
    award = Award(id="grant-1")
    assert award.id == "grant-1"
    assert award.title is None
    assert award.number is None

def test_with_title_and_number_only():
    """Test that an Award object can be created with only a title and a number."""
    award = Award(title=LocalizedString(lang="en", value="Example Grant"), number="ABC-123")
    assert award.id is None
    assert award.title.lang == "en"
    assert award.title.value == "Example Grant"
    assert award.number == "ABC-123"    

def test_as_invenio_dict():
    """Test the as_invenio_dict method of the Award class."""
    award = Award(id="grant-1", title=LocalizedString(lang="en", value="Example Grant"), number="ABC-123")

    assert award.as_invenio_dict()["id"] == "grant-1"
    assert award.as_invenio_dict()["title"] == {"en": "Example Grant"}
    assert award.as_invenio_dict()["number"] == "ABC-123"


def test_as_dict_not_implemented():
    """Test that as_dict() raises NotImplementedError."""
    award = Award(id="grant-1", title=LocalizedString(lang="en", value="Example Grant"), number="ABC-123")
    with pytest.raises(NotImplementedError, match="as_dict\\(\\) is not implemented for Award"):
        award.as_dict()

def test_as_xml_not_implemented():
    """Test that as_xml() raises NotImplementedError."""
    award = Award(id="grant-1", title=LocalizedString(lang="en", value="Example Grant"), number="ABC-123")
    with pytest.raises(NotImplementedError, match="as_xml\\(\\) is not implemented for Award"):
        award.as_xml()
