"""Tests for the Access and AccessEmbargo models in the gamslib.datacite.models module.
"""
import pytest

from gamslib.datacite.models import AccessEmbargo
from gamslib.datacite.models import Access


def test_access_requires_public_or_restricted():
    with pytest.raises(ValueError, match="Invalid record"):
        Access(record="private")


def test_access_as_dict():
    embargo = AccessEmbargo(active=True, until="2025-12-31", reason="review")
    access = Access(record="restricted", files="public", embargo=embargo)

    assert access.as_dict() == {
        "record": "restricted",
        "files": "public",
        "embargo": {
            "active": True,
            "until": "2025-12-31",
            "reason": "review",
        },
    }


def test_access_embargo_rejects_invalid_date():
    with pytest.raises(ValueError, match="Invalid 'until' date format"):
        AccessEmbargo(active=True, until="31-12-2025")
