"Tests for the Funding model in gamslib.datacite.models."

import pytest

from gamslib.datacite.models import (
    Award,
    Funder,
    Funding,
    IdentifierScheme,
    LocalizedString,
    DATACITE_NS,
)

@pytest.fixture(name="funding")
def fixture_funding():
    """Fixture for a Funding object."""
    funder = Funder(
        identifier="https://ror.org/123",
        name="Example Foundation",
        identifier_type="ROR",
    )
    award = Award(
        id="grant-1",
        title=LocalizedString("en", "Example Grant"),
        number="ABC-123",
        identifiers=[
            IdentifierScheme(identifier="https://example.com/award-uri", scheme="doi")
        ],
    )
    return Funding(funder=funder, award=award)

def test_funding_as_invenio_dict(funding):
    """Test the as_invenio_dict method of the Funding class."""

    assert funding.as_invenio_dict()["funder"]["id"] == "https://ror.org/123"
    assert funding.as_invenio_dict()["funder"]["name"] == "Example Foundation"
    assert funding.as_invenio_dict()["award"]["id"] == "grant-1"
    assert funding.as_invenio_dict()["award"]["title"] == {"en": "Example Grant"}
    assert funding.as_invenio_dict()["award"]["number"] == "ABC-123"
    assert funding.as_invenio_dict()["award"]["identifiers"][0]["scheme"] == "doi"
    assert funding.as_invenio_dict()["award"]["identifiers"][0]["identifier"] == "https://example.com/award-uri"


def test_funding_as_dict(funding):
    """Test the as_dict method of the Funding class."""

    funding_dict = funding.as_dict()
    assert funding_dict["awardUri"] == "https://example.com/award-uri"
    assert funding_dict["awardTitle"] == "Example Grant"
    assert funding_dict["awardNumber"] == "ABC-123"
    assert funding_dict["funderName"] == "Example Foundation"
    assert funding_dict["funderIdentifier"] == "https://ror.org/123"
    assert funding_dict["funderIdentifierType"] == "ROR"


def test_funding_as_xml(funding):
    """Test the as_xml method of the Funding class."""
    funding_el = funding.as_xml()
    assert funding_el.tag == f"{{{DATACITE_NS}}}fundingReference"
    funder_name_el = funding_el.find(f"{{{DATACITE_NS}}}funderName")
    assert funder_name_el.text == "Example Foundation"
    
    funder_identifier_el = funding_el.find(f"{{{DATACITE_NS}}}funderIdentifier")
    assert funder_identifier_el.text == "https://ror.org/123"
    assert funder_identifier_el.attrib["funderIdentifierType"] == "ROR"
    
    award_number_el = funding_el.find(f"{{{DATACITE_NS}}}awardNumber")
    assert award_number_el.attrib["awardURI"] == "https://example.com/award-uri"
    assert award_number_el.text == "ABC-123"
    
    award_title_el = funding_el.find(f"{{{DATACITE_NS}}}awardTitle")
    assert award_title_el.text == "Example Grant"
