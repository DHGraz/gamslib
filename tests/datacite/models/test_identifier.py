"Tests for the datacite.models.Identifier class."

import pytest

from gamslib.datacite.models import DATACITE_NS, Identifier


@pytest.mark.parametrize(
    "scheme,expected_scheme",
    [
        ("hdl", "hdl"),
        ("handle", "hdl"),
        ("doi", "DOI"),
        ("digital object identifier", "DOI"),
        ("DOI", "DOI"),
        (None, "other"),
    ],
)
def test_init_valid_schemes(scheme, expected_scheme):
    """Test the initialization of the Identifier class."""
    identifier = Identifier(scheme=scheme, identifier="10.1234/abcd")
    assert identifier.scheme == expected_scheme
    assert identifier.identifier == "10.1234/abcd"


def test_init_invalid_scheme():
    """Test that initializing with an invalid scheme raises a ValueError."""
    with pytest.raises(ValueError, match="Invalid identifier scheme"):
        Identifier(scheme="INVALID", identifier="10.1234/abcd")


@pytest.mark.parametrize(
    "identifier,expected_scheme,expected_identifier",
    [
        ("hdl:12345/abcde", "hdl", "12345/abcde"),
        ("doi:10.1234/abcd", "DOI", "10.1234/abcd"),
        ("other:some-identifier", "other", "some-identifier"),
        ("10.1234/abcd", "other", "10.1234/abcd"),
    ],
)
def test_init_detect_scheme_from_identifier(
    identifier, expected_scheme, expected_identifier
):
    """Test that the scheme is detected from the identifier if not provided."""
    identifier = Identifier(identifier=identifier)
    assert identifier.scheme == expected_scheme
    assert identifier.identifier == expected_identifier


def test_as_invenio_dict():
    """Test the as_invenio_dict method."""
    identifier = Identifier(scheme="hdl", identifier="12345/abcde")
    expected_dict = {
        "identifier": "12345/abcde",
        "scheme": "hdl",
    }
    assert identifier.as_invenio_dict() == expected_dict


def test_as_invenio_dict_with_other_scheme():
    """Test the as_invenio_dict method if scheme is 'other'."""
    identifier = Identifier(scheme="other", identifier="some-identifier")
    expected_dict = {
        "identifier": "some-identifier",
        "scheme": "other",
    }
    assert identifier.as_invenio_dict() == expected_dict


def test_as_invenio_dict_with_no_scheme():
    """Test the as_invenio_dict method if scheme is None."""
    identifier = Identifier(scheme=None, identifier="some-identifier")
    expected_dict = {
        "identifier": "some-identifier",
        "scheme": "other",
    }
    assert identifier.as_invenio_dict() == expected_dict


def test_as_dict():
    """Test the as_dict method."""
    identifier = Identifier(scheme="hdl", identifier="12345/abcde")
    expected_dict = {"hdl": "12345/abcde"}
    assert identifier.as_dict() == expected_dict

def test_as_dict_for_alternate_identifier():
    """Test the as_dict method for alternateIdentifier, which is different from the default identifier."""
    identifier = Identifier(scheme="hdl", identifier="12345/abcde")
    expected_dict = {"alternateIdentifierType": "hdl", "alternateIdentifier": "12345/abcde"}
    assert identifier.as_dict('alternateIdentifier') == expected_dict

def test_as_xml_with_scheme():
    """Test the as_xml method when scheme is provided."""
    identifier = Identifier(scheme="hdl", identifier="12345/abcde")
    xml_element = identifier.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}identifier"
    assert xml_element.attrib["identifierType"] == "hdl"
    assert xml_element.text == "12345/abcde"


def test_as_xml_without_scheme():
    """Test the as_xml method when scheme is None, which should result in 'other' as the identifier type."""
    identifier = Identifier(scheme=None, identifier="some-identifier")
    xml_element = identifier.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}identifier"
    assert xml_element.attrib["identifierType"] == "other"
    assert xml_element.text == "some-identifier"

def test_as_xml_with_scheme_and_custom_tag():
    """Test the as_xml method whith a custom tag."""
    identifier = Identifier(scheme="hdl", identifier="12345/abcde")
    xml_element = identifier.as_xml(tagname='alternateIdentifier')
    assert xml_element.tag == f"{{{DATACITE_NS}}}alternateIdentifier"
    assert xml_element.attrib["alternateIdentifierType"] == "hdl"
    assert xml_element.text == "12345/abcde"