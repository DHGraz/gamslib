"Test cases for the NameIdentifier class."

import pytest

from gamslib.datacite.models import DATACITE_NS, NameIdentifier


def test_init():
    """Test that a NameIdentifier object can be initialized with an identifier and a scheme."""

    identifier = "https://orcid.org/0000-0002-1825-0097"
    identifier_scheme = "ORCID"
    scheme_uri="https://orcid.org/"

    nid = NameIdentifier(identifier=identifier, identifier_scheme=identifier_scheme, scheme_uri=scheme_uri)

    assert isinstance(nid, NameIdentifier)
    assert nid.identifier == identifier
    assert nid.identifier_scheme == identifier_scheme
    assert nid.scheme_uri == scheme_uri


def test_init_without_scheme_uri():
    """Test that a NameIdentifier object can be initialized without a scheme_uri."""
    identifier = "https://orcid.org/0000-0002-1825-0097"
    identifier_scheme = "ORCID"
    expected_scheme_uri = "https://orcid.org/"
    # check if scheme_uri is optional and set automatically based on identifier_scheme
    nid = NameIdentifier(identifier=identifier, identifier_scheme=identifier_scheme)
    assert isinstance(nid, NameIdentifier)
    assert nid.scheme_uri == expected_scheme_uri

def test_init_invalid_scheme():
    """Test that a NameIdentifier object raises a ValueError for an invalid identifier_scheme."""
    identifier = "https://orcid.org/0000-0002-1825-0097"
    invalid_identifier_scheme = "INVALID_SCHEME"
    with pytest.raises(ValueError) as excinfo:
        NameIdentifier(identifier=identifier, identifier_scheme=invalid_identifier_scheme)


def test_init_invalid_scheme_uri():
    """Test that a NameIdentifier object raises a ValueError for an invalid scheme_uri."""
    identifier = "https://orcid.org/0000-0002-1825-0097"
    identifier_scheme = "ORCID"
    invalid_scheme_uri = "https://invalid.org/"
    with pytest.raises(ValueError) as excinfo:
        NameIdentifier(identifier=identifier, identifier_scheme=identifier_scheme, scheme_uri=invalid_scheme_uri)


def test_as_invenio_dict():
    """Test that the as_invenio_dict() method returns the expected dictionary representation."""
    identifier = "https://orcid.org/0000-0002-1825-0097"
    identifier_scheme = "ORCID"
    scheme_uri="https://orcid.org"

    nid = NameIdentifier(identifier=identifier, identifier_scheme=identifier_scheme, scheme_uri=scheme_uri)
    expected_dict = {
        "identifier": identifier,
        "scheme": identifier_scheme,
    }
    assert nid.as_invenio_dict() == expected_dict 


def test_as_dict():
    """Test that the as_dict() method returns the expected dictionary representation."""
    identifier = "https://orcid.org/0000-0002-1825-0097"
    identifier_scheme = "ORCID"
    scheme_uri="https://orcid.org/"

    nid = NameIdentifier(identifier=identifier, identifier_scheme=identifier_scheme, scheme_uri=scheme_uri)
    expected_dict = {
        "nameIdentifier": identifier,
        "nameIdentifierScheme": identifier_scheme,
        "schemeURI": scheme_uri,
    }
    assert nid.as_dict() == expected_dict


def test_as_xml():
    """Test that the as_xml() method returns the expected XML representation."""
    identifier = "https://orcid.org/0000-0002-1825-0097"
    identifier_scheme = "ORCID"
    scheme_uri="https://orcid.org/"

    nid = NameIdentifier(identifier=identifier, identifier_scheme=identifier_scheme, scheme_uri=scheme_uri)
    xml_element = nid.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}nameIdentifier"
    assert xml_element.text == identifier
    assert xml_element.attrib["nameIdentifierScheme"] == identifier_scheme
    assert xml_element.attrib["schemeURI"] == scheme_uri