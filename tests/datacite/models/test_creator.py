"Test cases for the Creator model."

import pytest

from gamslib.datacite.models import Affiliation, Creator, PersonOrOrg


@pytest.fixture(name="person_creator")
def create_person_creator():
    """Create a Creator object with a personal name and an affiliation."""
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    person.add_identifier(
        identifier_value="0000-0001-2345-6789", identifier_scheme="ORCID"
    )

    creator = Creator(person_or_org=person, role="author")

    affiliation = Affiliation(
        name="Foo University",
        identifier="https://ror.org/123456789",
        identifier_scheme="ROR",
    )
    creator.add_affiliation(affiliation)
    return creator


@pytest.fixture(name="org_creator")
def create_org_creator():
    """Create a Creator object with an organizational name and an affiliation."""
    org = PersonOrOrg(entity_type="organizational", name="Acme Corporation")
    affiliation = Affiliation(
        name="Bar Institute",
        identifier="https://ror.org/987654321",
        identifier_scheme="ROR",
    )
    creator = Creator(person_or_org=org, role="author")
    creator.add_affiliation(affiliation)
    return creator


def test_init():
    """Test that a Creator object can be initialized with a PersonOrOrg object."""
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    creator = Creator(person_or_org=person, role="author")
    assert isinstance(creator, Creator)
    assert creator.person_or_org == person
    assert creator.role == "author"
    assert not creator.affiliations


def test_add_affiliation():
    """Test that an affiliation can be added to a Creator object."""
    affiliation = Affiliation(
        name="Foo University",
        identifier="https://ror.org/123456789",
        identifier_scheme="ROR",
    )
    org = PersonOrOrg(entity_type="organizational", name="Acme Corporation")
    creator = Creator(person_or_org=org, role="author")
    creator.add_affiliation(affiliation)

    assert len(creator.affiliations) == 1
    assert isinstance(creator.affiliations[0], Affiliation)
    assert creator.affiliations[0] == affiliation


def test_as_invenio_dict(person_creator, org_creator):
    """Test that the as_invenio_dict method returns the expected dictionary."""
    person_dict = person_creator.as_invenio_dict()
    assert person_dict["person_or_org"]["type"] == "personal"
    assert person_dict["person_or_org"]["given_name"] == "John"
    assert person_dict["person_or_org"]["family_name"] == "Doe"
    assert person_dict["role"] == "author"
    assert len(person_dict["affiliations"]) == 1
    assert person_dict["affiliations"][0]["name"] == "Foo University"
    assert person_dict["affiliations"][0]["id"] == "https://ror.org/123456789"

    org_dict = org_creator.as_invenio_dict()
    assert org_dict["person_or_org"]["type"] == "organizational"
    assert org_dict["person_or_org"]["name"] == "Acme Corporation"
    assert org_dict["role"] == "author"
    assert len(org_dict["affiliations"]) == 1
    assert org_dict["affiliations"][0]["name"] == "Bar Institute"
    assert org_dict["affiliations"][0]["id"] == "https://ror.org/987654321"


def test_as_dict_from_person(person_creator):
    """Test that the as_dict method returns the expected dictionary."""
    person_dict = person_creator.as_dict()
    assert person_dict["name"] == "Doe, John"
    assert person_dict["nameType"] == "Personal"
    assert person_dict["givenName"] == "John"
    assert person_dict["familyName"] == "Doe"
    assert len(person_dict["affiliation"]) == 1
    assert person_dict["affiliation"][0]["name"] == "Foo University"
    assert (
        person_dict["affiliation"][0]["affiliationIdentifier"]
        == "https://ror.org/123456789"
    )

    assert len(person_dict["nameIdentifiers"]) == 1
    assert person_dict["nameIdentifiers"][0]["nameIdentifier"] == "0000-0001-2345-6789"
    assert person_dict["nameIdentifiers"][0]["nameIdentifierScheme"] == "ORCID"


def test_as_dict_from_org(org_creator):
    """Test that the as_dict method returns the expected dictionary."""
    org_dict = org_creator.as_dict()
    assert org_dict["name"] == "Acme Corporation"
    assert org_dict["nameType"] == "Organizational"
    assert len(org_dict["affiliation"]) == 1
    assert org_dict["affiliation"][0]["name"] == "Bar Institute"
    assert (
        org_dict["affiliation"][0]["affiliationIdentifier"]
        == "https://ror.org/987654321"
    )
