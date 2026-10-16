"Tests for the datacite.models.IdentifierScheme class."

import pytest

from gamslib.datacite.models import IdentifierScheme, DATACITE_NS
from lxml import etree as ET

def test_init():
    """Test the initialization of the IdentifierScheme class."""
    scheme = IdentifierScheme(scheme="DOI", identifier="10.1234/abcd")
    assert scheme.scheme == "doi"
    assert scheme.identifier == "10.1234/abcd"

def test_init_invalid_scheme():
    """Test that initializing with an invalid scheme raises a ValueError."""
    with pytest.raises(ValueError, match="Invalid scheme"):
        IdentifierScheme(scheme="INVALID", identifier="10.1234/abcd")

def test_init_default_scheme():
    """Test that the default scheme is 'other'."""
    scheme = IdentifierScheme(identifier="10.1234/abcd")
    assert scheme.scheme == "other"
    assert scheme.identifier == "10.1234/abcd"


def test_as_invenio_dict():
    """Test the as_invenio_dict method."""
    scheme = IdentifierScheme(scheme="DOI", identifier="10.1234/abcd")
    expected_dict = {
        "scheme": "doi",
        "identifier": "10.1234/abcd"
    }
    assert scheme.as_invenio_dict() == expected_dict

def test_as_dict():
    """Test the as_dict method."""
    scheme = IdentifierScheme(scheme="DOI", identifier="10.1234/abcd")
    expected_dict = {
        "doi": "10.1234/abcd",
    }
    assert scheme.as_dict() == expected_dict

def test_as_xml():
    """Test the as_xml method."""
    scheme = IdentifierScheme(scheme="DOI", identifier="10.1234/abcd")
    xml_element = scheme.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}identifier"
    assert xml_element.attrib["identifierType"] == "doi"
    assert xml_element.text == "10.1234/abcd"

def test_as_xml_with_parent():
    """Test the as_xml method with a parent element."""
    scheme = IdentifierScheme(scheme="DOI", identifier="10.1234/abcd")
    parent = ET.Element("parent")
    xml_element = scheme.as_xml(parent=parent)
    assert xml_element.tag == f"{{{DATACITE_NS}}}identifier"
    assert xml_element.attrib["identifierType"] == "doi"
    assert xml_element.text == "10.1234/abcd"
    assert xml_element in parent