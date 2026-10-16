"Tests for the models.Contributor class."

import pytest

from gamslib.datacite.models import DATACITE_NS, Contributor, PersonOrOrg, Affiliation


@pytest.fixture(name="person")
def fixture_person():
    """Fixture for a PersonOrOrg object."""
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    person.add_identifier(
        scheme_uri="https://orcid.org/",
        identifier_value="12345",
        identifier_scheme="ORCID")
    return person

@pytest.fixture(name="affiliation")
def fixture_affiliation():
    """Fixture for an Affiliation object."""
    return Affiliation(
        name="Example University",
        identifier="https://ror.org/123",
        identifier_scheme="ror"
    )

@pytest.fixture(name="contributor")
def fixture_contributor(person, affiliation):
    """Fixture for a Contributor object."""
    return Contributor(
        contributor_type="Researcher",
        person_or_org=person,
        affiliations=[affiliation],
        lang="eng"
    )

def test_init(person, affiliation):
    """Test the initialization of the Contributor class."""

    contributor = Contributor(
        contributor_type="Researcher",
        person_or_org=person,
        affiliations=[affiliation],
        lang="eng"
    )

    assert contributor.person_or_org.entity_type == "Personal"
    assert contributor.person_or_org.name == "Doe, John"
    assert contributor.person_or_org.name_identifiers[0].identifier == "12345"
    assert contributor.person_or_org.name_identifiers[0].identifier_scheme == "ORCID"
    assert contributor.person_or_org.name_identifiers[0].scheme_uri == "https://orcid.org/"
    assert contributor.person_or_org.given_name == "John"
    assert contributor.contributor_type == "Researcher"
    assert contributor.lang == "eng"
    assert contributor.affiliations[0].name == "Example University"
    assert contributor.affiliations[0].identifier == "https://ror.org/123"
    assert contributor.affiliations[0].identifier_scheme == "ROR"



def test_init_with_invalid_contributor_type(person, affiliation):
    """Test the initialization of the Contributor class with an invalid contributor type."""
    with pytest.raises(ValueError, match=r"Invalid contributor_type"):
        Contributor(
            contributor_type="InvalidType",
            person_or_org=person,
            affiliations=[affiliation],
            lang="eng"
        )


def test_as_invenio_dict(contributor):
    """Test the as_invenio_dict method of the Contributor class."""
    result = contributor.as_invenio_dict()
    assert result["role"] == {"id": contributor.contributor_type}

    assert result["person_or_org"]["name"] == contributor.person_or_org.name
    # this seems to be 'personal' and not 'Personal' as in the PersonOrOrg class, so we need to lower() it for the test
    assert result["person_or_org"]["type"] == contributor.person_or_org.entity_type.lower()
    assert result["person_or_org"]["given_name"] == contributor.person_or_org.given_name
    assert result["person_or_org"]["family_name"] == contributor.person_or_org.family_name

    identifier = result["person_or_org"]["identifiers"][0]
    assert identifier["scheme"] == contributor.person_or_org.name_identifiers[0].identifier_scheme
    assert identifier["identifier"] == contributor.person_or_org.name_identifiers[0].identifier

    affiliation = result["affiliations"][0]
    assert affiliation["name"] == contributor.affiliations[0].name
    assert affiliation["id"] == contributor.affiliations[0].identifier


def test_as_dict(contributor):
    """Test the as_dict method of the Contributor class."""
    result = contributor.as_dict()

    assert result["name"] == contributor.person_or_org.name
    assert result["nameType"] == contributor.person_or_org.entity_type
    assert result["givenName"] == contributor.person_or_org.given_name
    assert result["familyName"] == contributor.person_or_org.family_name
    assert result["contributorType"] == contributor.contributor_type
    assert result["lang"] == contributor.lang


    identifier = result["nameIdentifiers"][0]
    assert identifier["nameIdentifierScheme"] == contributor.person_or_org.name_identifiers[0].identifier_scheme
    assert identifier["nameIdentifier"] == contributor.person_or_org.name_identifiers[0].identifier
    assert identifier["schemeURI"] == contributor.person_or_org.name_identifiers[0].scheme_uri

    affiliation = result["affiliation"][0]
    assert affiliation["name"] == contributor.affiliations[0].name
    assert affiliation["affiliationIdentifier"] == contributor.affiliations[0].identifier
    assert affiliation["affiliationIdentifierScheme"] == contributor.affiliations[0].identifier_scheme 
    assert affiliation["schemeURI"] == contributor.affiliations[0].scheme_uri


def test_as_xml(contributor):
    """Test the as_xml method of the Contributor class."""
    contributor_el = contributor.as_xml()
    assert contributor_el.tag == f"{{{DATACITE_NS}}}contributor"
    assert contributor_el.attrib["contributorType"] == contributor.contributor_type
    #assert result.attrib["xml:lang"] == contributor.lang

    contributor_name = contributor_el.find(f"{{{DATACITE_NS}}}contributorName")
    assert contributor_name is not None
    assert contributor_name.attrib["nameType"] == contributor.person_or_org.entity_type
    assert contributor_name.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == contributor.lang
    assert contributor_name.text == contributor.person_or_org.name

    given_name_elem = contributor_el.find(f"{{{DATACITE_NS}}}givenName")
    assert given_name_elem is not None
    assert given_name_elem.text == contributor.person_or_org.given_name
    family_name_elem = contributor_el.find(f"{{{DATACITE_NS}}}familyName")
    assert family_name_elem is not None
    assert family_name_elem.text == contributor.person_or_org.family_name

    identifier_elem = contributor_el.find(f"{{{DATACITE_NS}}}nameIdentifier")
    assert identifier_elem is not None
    assert identifier_elem.attrib["nameIdentifierScheme"] == contributor.person_or_org.name_identifiers[0].identifier_scheme
    assert identifier_elem.attrib["schemeURI"] == contributor.person_or_org.name_identifiers[0].scheme_uri
    assert identifier_elem.text == contributor.person_or_org.name_identifiers[0].identifier

    affiliation_elem = contributor_el.find(f"{{{DATACITE_NS}}}affiliation")
    assert affiliation_elem is not None
    assert affiliation_elem.attrib["affiliationIdentifier"] == contributor.affiliations[0].identifier
    assert affiliation_elem.attrib["affiliationIdentifierScheme"] == contributor.affiliations[0].identifier_scheme
    assert affiliation_elem.attrib["schemeURI"] == contributor.affiliations[0].scheme_uri
    assert affiliation_elem.text == contributor.affiliations[0].name