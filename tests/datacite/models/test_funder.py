"Tests for the Funder model."

import pytest

from gamslib.datacite.models import Funder


def test_funder_requires_id_or_name():
    """Test that a Funder object requires at least an id or a name."""
    with pytest.raises(ValueError, match="At least one of id or name"):
        Funder()


def test_funder_requires_identifier_type_if_id_provided():
    """Test that a Funder object requires an identifier_type if an identifier is provided."""
    with pytest.raises(
        ValueError, match="identifier_type must be provided if identifier is provided."
    ):
        Funder(identifier="https://ror.org/123")


def test_funder_invalid_identifier_type():
    """Test that a Funder object requires a valid identifier_type if an identifier is provided."""
    with pytest.raises(
        ValueError, match="Invalid identifier_type: invalid. Must be one of"
    ):
        Funder(identifier="https://ror.org/123", identifier_type="invalid")


def test_funder_valid_identifier_type():
    """Test that a Funder object accepts a valid identifier_type if an identifier is provided."""
    funder = Funder(identifier="https://ror.org/123", identifier_type="ror")
    assert funder.identifier == "https://ror.org/123"
    assert funder.identifier_type == "ROR"


def test_normalize_identifier_type():
    """Test that the _normalize_identifier_type method normalizes identifier types correctly."""
    assert Funder.normalize_identifier_type("ror") == "ROR"
    assert Funder.normalize_identifier_type("ROR") == "ROR"
    assert Funder.normalize_identifier_type("RoR") == "ROR"
    assert Funder.normalize_identifier_type("crossref") == "Crossref Funder ID"
    assert Funder.normalize_identifier_type("grid") == "GRID"
    assert Funder.normalize_identifier_type("isni") == "ISNI"
    assert Funder.normalize_identifier_type("other") == "other"


def test_funder_as_invenio_dict():
    """Test the as_invenio_dict method."""
    funder = Funder(
        identifier="https://ror.org/123",
        name="Example Foundation",
        identifier_type="ROR",
    )

    assert funder.as_invenio_dict() == {
        "id": "https://ror.org/123",
        "name": "Example Foundation",
    }


def test_as_dict():
    """Test the as_dict method."""
    with pytest.raises(NotImplementedError, match="instead"):
        funder = Funder(name="Example Foundation")
        funder.as_dict()

def test_as_dict_without_identifier():
    """Test the as_dict method when no identifier is provided."""
    with pytest.raises(NotImplementedError, match="instead"):
        funder = Funder(name="Example Foundation")
        funder.as_dict()


def test_as_xml():
    """Test that the as_xml method raises NotImplementedError."""
    with pytest.raises(NotImplementedError, match="not implemented for Funder"):
        funder = Funder(
            identifier="https://ror.org/123",
            name="Example Foundation",
            identifier_type="ROR",
        )
        funder.as_xml()
