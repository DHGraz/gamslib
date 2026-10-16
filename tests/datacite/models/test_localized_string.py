"""Tests for the LocalizedString class."""

import pytest

from gamslib.datacite.models import LocalizedString


def test_init():
    """Test the initialization of the LocalizedString class."""
    localized_string = LocalizedString(value="Hello", lang="en")
    assert localized_string.value == "Hello"
    assert localized_string.lang == "en"


def test_init_with_none():
    """Test the initialization of the LocalizedString class with None values."""
    with pytest.raises(ValueError, match=r"must not be None."):
        LocalizedString(value=None, lang="en")

    with pytest.raises(ValueError, match=r"must not be None."):
        LocalizedString(value="Hello", lang=None)


def test_init_with_whitespace_value():
    """Test the initialization of the LocalizedString class with whitespace."""
    with pytest.raises(ValueError, match=r"must not be empty."):
        LocalizedString(value="  ", lang="en")

    with pytest.raises(ValueError, match=r"must not be empty."):
        LocalizedString(value="foo", lang="  ")


def test_init_with_invalid_language():
    """Test the initialization of the LocalizedString class with an invalid language."""
    with pytest.raises(ValueError, match=r"Invalid language code"):
        LocalizedString(value="Hello", lang="invalid")


def test_as_invenio_dict():
    """Test the as_invenio_dict method of the LocalizedString class."""
    localized_string = LocalizedString(value="Hello", lang="en")
    expected_dict = {"en": "Hello"}
    assert localized_string.as_invenio_dict() == expected_dict


def test_as_dict():
    """Test the as_dict method of the LocalizedString class."""
    localized_string = LocalizedString(value="Hello", lang="en")
    with pytest.raises(
        NotImplementedError, match=r"as_dict\(\) is not implemented for LocalizedString"
    ):
        localized_string.as_dict()


def test_as_xml():
    """Test the as_xml method of the LocalizedString class."""
    localized_string = LocalizedString(value="Hello", lang="en")
    with pytest.raises(
        NotImplementedError, match=r"as_xml\(\) is not implemented for LocalizedString"
    ):
        localized_string.as_xml()
