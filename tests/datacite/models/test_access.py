"""Tests for the Access and AccessEmbargo models in the gamslib.datacite.models module.
"""
import pytest

from gamslib.datacite.models import AccessEmbargo
from gamslib.datacite.models import Access


def test_access_requires_public_or_restricted():
    """Test that Access model raises ValueError for invalid record values."""
    with pytest.raises(ValueError, match="Invalid record"):
        Access(record="private")


def test_access_as_invenio_dict():
    """Test that Access model can be converted to a dictionary in Invenio format."""
    embargo = AccessEmbargo(active=True, until="2025-12-31", reason="review")
    access = Access(record="restricted", files="public", embargo=embargo)

    assert access.as_invenio_dict() == {
        "record": "restricted",
        "files": "public",
        "embargo": {
            "active": True,
            "until": "2025-12-31",
            "reason": "review",
        },
    }


def test_access_embargo_rejects_invalid_date():
    """Test that AccessEmbargo model raises ValueError for invalid 'until' date format."""
    with pytest.raises(ValueError, match="Invalid 'until' date format"):
        AccessEmbargo(active=True, until="31-12-2025")

def test_access_as_dict():
    """Test that Access model raises NotImplementedError for as_dict method."""
    with pytest.raises(NotImplementedError):
        Access(record="public").as_dict()

def test_access_as_xml():
    """Test that Access model raises NotImplementedError for as_xml method."""
    with pytest.raises(NotImplementedError):
        Access(record="public").as_xml()