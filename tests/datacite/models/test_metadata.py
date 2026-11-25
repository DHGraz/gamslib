"""Tests for the Metadata model in the gamslib.datacite.models module."""

import datetime

import pytest


from gamslib.datacite.models import (
    DATACITE_NS,
    XML_NS,
    Creator,
    Identifier,
    LocalizedString,
    Metadata,
    PersonOrOrg,
    ResourceType,
    Title,
)


def test_metadata_requires_creator():
    "Test that creating a Metadata instance without a title or creator raises a ValueError."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    identifier = Identifier(identifier="10.1234/abcd", scheme="DOI")
    metadata = Metadata(
        persistent_identifier=identifier,
        title=Title(LocalizedString(value="Example Title", lang="eng")),
        resource_type_id=ResourceType("Dataset"),
        creators=[Creator(person_or_org=person)],
    )
    assert metadata.persistent_identifier == identifier
    assert metadata.title.title.value == "Example Title"
    assert metadata.title.title.lang == "eng"
    assert metadata.publication_date is not None
    assert metadata.creators[0].person_or_org.name == "Doe, John"


def test_metadata_rejects_none_title():
    "Test that creating a Metadata instance with an empty title raises a ValueError."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    identifier = Identifier(identifier="10.1234/abcd", scheme="DOI")

    with pytest.raises(ValueError, match="title must be"):
        Metadata(
            persistent_identifier=identifier,
            resource_type_id=ResourceType("Dataset"),
            title=None,
            creators=[Creator(person_or_org=person)],
        )


def test_metadata_set_languages_accepts_bcp47_and_normalizes_to_iso_639_3():
    "Test that Metadata.set_languages accepts BCP 47 language tags and normalizes them to ISO 639-3 codes."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    identifier = Identifier(identifier="10.1234/abcd", scheme="DOI")
    metadata = Metadata(
        persistent_identifier=identifier,
        resource_type_id=ResourceType("Dataset"),
        title=Title(LocalizedString(value="Example Title", lang="eng")),
        creators=[Creator(person_or_org=person)],
    )

    metadata.set_languages_from_sip_entry("de-DE; en-US")

    assert metadata.languages[0].language_id == "deu"
    assert metadata.languages[1].language_id == "eng"




def test_as_invenio_dict_includes_expected_fields(minimal_metadata):
    "Test that Metadata.as_invenio_dict returns a dictionary with the expected fields."

    invenio_dict = minimal_metadata.as_invenio_dict()

    assert invenio_dict["resource_type"]["id"] == "Dataset"
    assert invenio_dict["title"] == {"eng": "Example Title"}
    assert invenio_dict["creators"][0]["person_or_org"]["name"] == "Doe, John"
    assert (
        invenio_dict["publication_date"]
        == datetime.datetime.fromisoformat("2026-01-01T12:00:00Z").date().isoformat()
    )
    assert invenio_dict["pids"][0]["DOI"] == "10.1234/abcd"

    # optional fields should be None or empty if not provided
    assert (
        invenio_dict["publisher"]
        == "GAMS - Geisteswissenschaftliches Asset Management System"
    )
    assert invenio_dict["description"] == ""
    assert invenio_dict["rights"] == []
    assert invenio_dict["contributors"] == []
    assert invenio_dict["subjects"] == []
    assert invenio_dict["languages"] == []
    # assert invenio_dict["alternative_identifiers"] == []

    assert invenio_dict["fundings"] == []




def test_as_invenio_dict_with_full_metadata(full_metadata):
    "Test that Metadata.as_invenio_dict returns a dictionary with the expected fields for full metadata."

    invenio_dict = full_metadata.as_invenio_dict()

    assert invenio_dict["resource_type"]["id"] == "Dataset"
    assert invenio_dict["title"] == {"eng": "Example Title"}
    assert invenio_dict["creators"][0]["person_or_org"]["name"] == "Doe, John"
    assert invenio_dict["publication_date"] == datetime.date(2026, 1, 1).isoformat()
    assert invenio_dict["publisher"] == "Example Publisher"
    assert invenio_dict["description"] == "This is an example description."
    assert invenio_dict["rights"][0]["id"] == "CC-BY-4.0"
    assert (
        invenio_dict["rights"][0]["link"]
        == "https://creativecommons.org/licenses/by/4.0/"
    )
    assert invenio_dict["version"] == "1.0"
    assert invenio_dict["contributors"][0]["person_or_org"]["name"] == "Smith, Jane"
    assert invenio_dict["contributors"][0]["person_or_org"]["name"] == "Smith, Jane"
    assert invenio_dict["contributors"][0]["person_or_org"]["type"] == "personal"
    assert invenio_dict["contributors"][0]["role"] == {"id": "Editor"}
    assert invenio_dict["contributors"][0]["affiliations"][0]["name"] == "Example University"
    assert (invenio_dict["contributors"][0]["affiliations"][0]["id"] == "https://example.com/affiliation")
    assert invenio_dict["contributors"][0]["person_or_org"]["identifiers"][0]["identifier"] == "https://example.com/nameidentifier"
    assert invenio_dict["contributors"][0]["person_or_org"]["identifiers"][0]["scheme"] == "ORCID"

    assert invenio_dict["subjects"][0]["subject"] == "History"
    assert invenio_dict["languages"][0]["id"] == "eng"
    assert invenio_dict["fundings"][0]["funder"]["name"] == "Example Funder"
    assert invenio_dict["fundings"][0]["award"]["title"]["eng"] == "Example Award"
    assert invenio_dict["fundings"][0]["award"]["id"] == "12345"

    assert invenio_dict["alternative_identifiers"][0]["identifier"] == "https://example.com/alt-id"
    assert invenio_dict["alternative_identifiers"][0]["scheme"] == "DOI"

    assert invenio_dict["dates"][0]["date"] == "2023-01-01"
    assert invenio_dict["dates"][0]["type"]["id"] == "created"
    assert invenio_dict["dates"][0]["type"]["title"] == {"en": "created"}
    assert invenio_dict["dates"][0]["description"] == "Some info"


def test_as_dict_includes_expected_fields(minimal_metadata):
    "Test that Metadata.as_dict returns a dictionary with the expected fields."

    dict_repr = minimal_metadata.as_dict()

    assert dict_repr["resourceType"]["resourceType"] == "Dataset"
    assert dict_repr["resourceType"]["resourceTypeGeneral"] == "Dataset"
    assert dict_repr["title"][0] == {"title": "Example Title", "lang": "eng"}
    assert dict_repr["creators"][0]["name"] == "Doe, John"
    assert dict_repr["creators"][0]["nameType"] == "Personal"
    assert dict_repr["publicationYear"] == str(
        datetime.date.fromisoformat("2026-01-01").year
    )
    # optional fields should be None or empty if not provided
    assert (
        dict_repr["publisher"]
        == "GAMS - Geisteswissenschaftliches Asset Management System"
    )
    assert dict_repr["descriptions"] == []
    assert dict_repr["rightsList"] == []
    assert dict_repr["contributors"] == []
    assert dict_repr["subjects"] == []
    assert dict_repr["language"] is None
    assert dict_repr["alternateIdentifier"] == []
    assert dict_repr["fundingReferences"] == []
    assert dict_repr["dates"] == []


def test_as_dict_with_full_metadata(full_metadata):
    "Test that Metadata.as_dict returns a dictionary with the expected fields for full metadata."

    dict_repr = full_metadata.as_dict()

    assert dict_repr["resourceType"]["resourceTypeGeneral"] == "Dataset"
    assert dict_repr["resourceType"]["resourceType"] == "Person Dataset"
    assert dict_repr["resourceType"]["resourceTypeGeneral"] == "Dataset"
    assert dict_repr["title"][0] == {"title": "Example Title", "lang": "eng"}
    assert dict_repr["version"] == "1.0"
    assert dict_repr["formats"][0] == "application/pdf"
    assert dict_repr["creators"][0]["name"] == "Doe, John"
    assert dict_repr["creators"][0]["nameType"] == "Personal"
    assert dict_repr["publicationYear"] == str(
        datetime.date.fromisoformat("2026-01-01").year
    )
    assert dict_repr["publisher"] == "Example Publisher"
    assert dict_repr["descriptions"][0] == {
        "description": "This is an example description.",
        "descriptionType": "Abstract",
        "lang": "eng",
    }
    assert dict_repr["rightsList"][0]["rightsIdentifier"] == "CC-BY-4.0"
    assert (
        dict_repr["rightsList"][0]["rightsUri"]
        == "https://creativecommons.org/licenses/by/4.0/"
    )
    assert dict_repr["contributors"][0]["name"] == "Smith, Jane"
    assert dict_repr["subjects"][0]["subject"] == "History"
    assert dict_repr["language"] == "eng"

    assert dict_repr["fundingReferences"][0]["funderName"] == "Example Funder"
    assert (
        dict_repr["fundingReferences"][0]["funderIdentifier"]
        == "https://doi.org/10.1234/example-funder"
    )
    assert dict_repr["fundingReferences"][0]["funderIdentifierType"] == "ROR"
    assert dict_repr["fundingReferences"][0]["awardTitle"] == "Example Award"
    assert dict_repr["fundingReferences"][0]["awardNumber"] == "12345"
    assert (
        dict_repr["fundingReferences"][0]["awardUri"]
        == "https://doi.org/10.1234/example-award"
    )
    assert dict_repr["alternateIdentifier"][0]["alternateIdentifier"] == "https://example.com/alt-id"
    assert dict_repr["alternateIdentifier"][0]["alternateIdentifierType"] == "DOI"

    assert dict_repr["dates"][0]["date"] == "2023-01-01"
    assert dict_repr["dates"][0]["dateType"] == "Created"
    assert dict_repr["dates"][0]["dateInformation"] == "Some info"


def test_as_xml_includes_expected_elements(minimal_metadata):
    "Test that Metadata.as_xml returns an XML element with the expected structure."

    xml_element = minimal_metadata.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}resource"
    
    identifier_el = xml_element.find(f"{{{DATACITE_NS}}}identifier")
    assert identifier_el.text == "10.1234/abcd"
    assert identifier_el.attrib["identifierType"] == "DOI"

    resource_type_el = xml_element.find(f"{{{DATACITE_NS}}}resourceType")
    assert resource_type_el.text == "Dataset"
    assert resource_type_el.attrib["resourceTypeGeneral"] == "Dataset"

    titles_el = xml_element.find(f"{{{DATACITE_NS}}}titles")
    assert titles_el is not None

    title_el = titles_el.find(f"{{{DATACITE_NS}}}title")
    assert title_el is not None
    assert title_el.text == "Example Title"
    assert title_el.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == "eng"
    
    creators = xml_element.findall(f".//{{{DATACITE_NS}}}creator")
    assert len(creators) == 1
    creator_el = creators[0]

    creator_name_el = creator_el.find(f"{{{DATACITE_NS}}}creatorName")
    assert creator_name_el is not None
    assert creator_name_el.text == "Doe, John"
    assert creator_name_el.attrib["nameType"] == "Personal"
    assert creator_el.find(f"{{{DATACITE_NS}}}creatorName").text == "Doe, John"

    assert creator_el.find(f"{{{DATACITE_NS}}}givenName").text == "John"
    assert creator_el.find(f"{{{DATACITE_NS}}}familyName").text == "Doe"

# pylint: disable=too-many-locals, too-many-statements
def test_as_xml_with_full_metadata(full_metadata):  # noqa: PLR0915
    "Test that Metadata.as_xml returns the expected XML structure for full metadata."

    xml_element = full_metadata.as_xml()

    assert xml_element.tag == f"{{{DATACITE_NS}}}resource"

    identifier_el = xml_element.find(f"{{{DATACITE_NS}}}identifier")
    assert identifier_el is not None
    assert identifier_el.text == "10.1234/abcd"
    assert identifier_el.attrib["identifierType"] == "DOI"

    resource_type_el = xml_element.find(f"{{{DATACITE_NS}}}resourceType")
    assert resource_type_el is not None
    assert resource_type_el.text == "Person Dataset"
    assert resource_type_el.attrib["resourceTypeGeneral"] == "Dataset"

    titles_el = xml_element.find(f"{{{DATACITE_NS}}}titles")
    assert titles_el is not None
    title_el = titles_el.find(f"{{{DATACITE_NS}}}title")
    assert title_el is not None
    assert title_el.text == "Example Title"
    assert title_el.attrib[f"{{{XML_NS}}}lang"] == "eng"

    version_el = xml_element.find(f"{{{DATACITE_NS}}}version")
    assert version_el is not None
    assert version_el.text == "1.0"

    formats_el = xml_element.find(f"{{{DATACITE_NS}}}formats")
    assert formats_el is not None
    format_el = formats_el.find(f"{{{DATACITE_NS}}}format")
    assert format_el is not None
    assert format_el.text == "application/pdf"

    creators = xml_element.findall(f".//{{{DATACITE_NS}}}creator")
    assert len(creators) == 1
    creator_el = creators[0]
    creator_name_el = creator_el.find(f"{{{DATACITE_NS}}}creatorName")
    assert creator_name_el is not None
    assert creator_name_el.text == "Doe, John"
    assert creator_name_el.attrib["nameType"] == "Personal"
    assert creator_el.find(f"{{{DATACITE_NS}}}givenName").text == "John"
    assert creator_el.find(f"{{{DATACITE_NS}}}familyName").text == "Doe"

    contributors_el = xml_element.find(f"{{{DATACITE_NS}}}contributors")
    assert contributors_el is not None
    contributor_el = contributors_el.find(f"{{{DATACITE_NS}}}contributor")
    assert contributor_el is not None
    contributor_name_el = contributor_el.find(f"{{{DATACITE_NS}}}contributorName")
    assert contributor_name_el is not None
    assert contributor_name_el.text == "Smith, Jane"
    assert contributor_name_el.attrib["nameType"] == "Personal"
    affiliation_el = contributor_el.find(f"{{{DATACITE_NS}}}affiliation")
    assert affiliation_el is not None
    assert affiliation_el.text == "Example University"

    rights_list_el = xml_element.find(f"{{{DATACITE_NS}}}rightsList")
    assert rights_list_el is not None
    rights_el = rights_list_el.find(f"{{{DATACITE_NS}}}rights")
    assert rights_el is not None
    assert rights_el.text == "Creative Commons Attribution 4.0 International License"

    subjects_el = xml_element.find(f"{{{DATACITE_NS}}}subjects")
    assert subjects_el is not None
    subject_el = subjects_el.find(f"{{{DATACITE_NS}}}subject")
    assert subject_el is not None
    assert subject_el.text == "History"

    funding_refs_el = xml_element.find(f"{{{DATACITE_NS}}}fundingReferences")
    assert funding_refs_el is not None
    funding_ref_el = funding_refs_el.find(f"{{{DATACITE_NS}}}fundingReference")
    assert funding_ref_el is not None
    funder_name_el = funding_ref_el.find(f"{{{DATACITE_NS}}}funderName")
    assert funder_name_el is not None
    assert funder_name_el.text == "Example Funder"
    award_title_el = funding_ref_el.find(f"{{{DATACITE_NS}}}awardTitle")
    assert award_title_el is not None
    assert award_title_el.text == "Example Award"

    alt_ids_el = xml_element.find(f"{{{DATACITE_NS}}}alternateIdentifiers")
    assert alt_ids_el is not None
    # get the first identifier which is a doi
    alt_id_el = alt_ids_el.find(f"{{{DATACITE_NS}}}alternateIdentifier")
    assert alt_id_el is not None
    assert alt_id_el.text == "https://example.com/alt-id"
    assert alt_id_el.attrib["alternateIdentifierType"] == "DOI"

    # get the second identifier which has no scheme and should be automatixally assigned a scheme of "GAMS internal object identifier"
    alt_id_el_2 = alt_ids_el.findall(f"{{{DATACITE_NS}}}alternateIdentifier")[1]
    assert alt_id_el_2 is not None
    assert alt_id_el_2.text == "foo.bar.123"
    assert alt_id_el_2.attrib["alternateIdentifierType"] == "other"

    dates_el = xml_element.find(f"{{{DATACITE_NS}}}dates")
    assert dates_el is not None
    date_el = dates_el.find(f"{{{DATACITE_NS}}}date")
    assert date_el is not None
    assert date_el.text == "2023-01-01"
    
