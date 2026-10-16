"""Tests for the Affiliation model."""

import pytest

from gamslib.datacite.models import DATACITE_NS, Affiliation


def test_affiliation_requires_name():
    """Test that an Affiliation object requires a name."""

    with pytest.raises(ValueError, match="At least one"):
        Affiliation(name=None)  

def test_affiliation_requires_valid_identifier_scheme():
    """Test that an Affiliation object requires a valid affiliation_identifier_scheme if provided."""

    with pytest.raises(
        ValueError, match="identifier_scheme must be one of the allowed schemes."
    ):
        Affiliation(
            name="Example University",
            identifier="https://ror.org/123",
            identifier_scheme="invalid_scheme"
        )


def test_affiliation_sets_missing_values():
    """Test that an Affiliation object sets missing values for identifier_scheme and schema_uri if possible."""

    affiliation = Affiliation(
        name="Example University",
        identifier="https://ror.org/123",
        identifier_scheme="ror"
    )

    assert affiliation.scheme_uri == "https://ror.org/"
    assert affiliation.identifier_scheme == "ROR"

    # Now test the reverse: providing schema_uri but not affiliation_identifier_scheme
    affiliation2 = Affiliation(
        name="Example University",
        identifier="https://ror.org/123",
        scheme_uri="https://ror.org/"
    )

    assert affiliation2.identifier_scheme == "ROR"
    assert affiliation2.scheme_uri == "https://ror.org/"


def test_affiliation_as_invenio_dict():
    """Test the as_invenio_dict method of the Affiliation class."""

    affiliation = Affiliation(
        name="Example University",
        identifier="https://ror.org/123",
        identifier_scheme="ror"
    )

    expected_dict = {
        "id": affiliation.identifier,
        "name": affiliation.name,
    }

    assert affiliation.as_invenio_dict() == expected_dict


def test_affiliation_as_dict():
    """Test that as_dict() raises NotImplementedError."""
    affiliation = Affiliation(
        name="Example University",
        identifier="https://ror.org/123",
        identifier_scheme="ror"
    )

    ass_dict = affiliation.as_dict()
    assert ass_dict["name"] == affiliation.name
    assert ass_dict["affiliationIdentifier"] == affiliation.identifier
    assert ass_dict["affiliationIdentifierScheme"] == "ROR"
    assert ass_dict["schemeURI"] == "https://ror.org/"


def test_affiliation_as_xml():
    """Test that as_xml() raises NotImplementedError."""
    affiliation = Affiliation(
        name="Example University",
        identifier="https://ror.org/123",
        identifier_scheme="ror"
    )

    el = affiliation.as_xml()
    assert el.tag == f"{{{DATACITE_NS}}}affiliation"
    assert el.get("affiliationIdentifier") == "https://ror.org/123"
    assert el.get("affiliationIdentifierScheme") == "ROR"
    assert el.get("schemeURI") == "https://ror.org/"
    assert el.text == "Example University"