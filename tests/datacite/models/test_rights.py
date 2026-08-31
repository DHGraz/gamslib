import pytest

from gamslib.datacite.models import Rights


def test_rights_from_sip_entry_accepts_title_and_link():
    rights = Rights.from_sip_entry("CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)")

    assert rights.title == "CC-BY-4.0"
    assert rights.link == "https://creativecommons.org/licenses/by/4.0/"


def test_rights_requires_at_least_one_value():
    with pytest.raises(ValueError, match="At least one of rights_id, title, description, or link"):
        Rights()
