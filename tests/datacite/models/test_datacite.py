"""
Test the DataCite model.
"""

import datetime

import pytest

from gamslib.datacite.models import (
    DATACITE_NS,
    XML_NS,
    Access,
    AccessEmbargo,
    DataCite,
    FileEntry,
    Files,
    Metadata,
    NameIdentifier,
)


@pytest.fixture(name="datacite_record")
def fixture_datacite_record(full_metadata):
    """Fixture for a DataCite record."""
    embargo = AccessEmbargo(active=True, until="2025-12-31", reason="review")
    access = Access(record="restricted", files="public", embargo=embargo)

    file1 = FileEntry(
        bucket_id="file1.xml",
        key="data/content/file1.xml",
        mimetype="text/xml",
        size=1998,
        checksum="md5:1234567890abcdef1234567890abcdef",
        metadata={"title": "File 1", "description": "Description of file 1"},
    )
    file2 = FileEntry(
        bucket_id="file2.xml",
        key="data/content/file2.xml",
        mimetype="text/xml",
        size=1999,
        checksum="md5:abcdef1234567890abcdef1234567890",
        metadata={"title": "File 2", "description": "Description of file 2"},
    )

    files = Files(
        entries={file1.bucket_id: file1, file2.bucket_id: file2},
        default_preview_id=file1.bucket_id,
    )
    return DataCite(
        metadata=full_metadata,
        files=files,
        access=access,
    )


def test_datacite_from_sip_builds_record():
    """Test that DataCite.from_sip() method."""
    sip_json = {
        "title": "Example Title",
        "description": "Example description",
        "creator": "Doe, John; Jane Doe (ORCID: 0000-0001-2345-6789); University of Example",
        "rights": "CC-BY-4.0",
        "lang": "de-DE; en-US",
        "recid": "123",
        "contentFiles": [
            {
                "dsid": "DC.xml",
                "mimetype": "text/xml",
                "title": "Dublin Core Metadata",
                "description": "Dublin Core meta data in XML format for this object.",
                "creator": "Strohmeyer, Arno",
                "rights": (
                    "Creative Commons Public Domain Mark 1.0 ("
                    "http://creativecommons.org/publicdomain/mark/1.0)"
                ),
                "size": 1998,
                "bagpath": "data/content/DC.xml",
                "lang": [],
                "tags": [],
            }
        ],
        "main_resource": "main-resource",
    }

    record = DataCite.from_sip("foo", sip_json)

    assert isinstance(record, DataCite)
    assert isinstance(record.access, Access)
    assert isinstance(record.metadata, Metadata)
    assert isinstance(record.files, Files)

    assert record.metadata.persistent_identifier.identifier == "foo"
    assert record.metadata.title.title.value == "Example Title"
    assert len(record.metadata.creators) == 3  # noqa: PLR2004
    assert record.metadata.creators[0].person_or_org.name == "Doe, John"
    assert record.metadata.creators[0].person_or_org.given_name == "John"
    assert record.metadata.creators[0].person_or_org.family_name == "Doe"
    assert record.metadata.creators[1].person_or_org.name == "Jane Doe"
    assert record.metadata.creators[1].person_or_org.name_identifiers == [
        NameIdentifier(identifier="0000-0001-2345-6789", identifier_scheme="ORCID")
    ]
    assert record.metadata.creators[1].person_or_org.given_name == "Jane"
    assert record.metadata.creators[1].person_or_org.family_name == "Doe"
    assert record.metadata.creators[2].person_or_org.name == "University of Example"
    assert len(record.metadata.languages) == 2  # noqa: PLR2004
    assert record.metadata.languages[0].language_id == "deu"
    assert record.metadata.languages[1].language_id == "eng"
    assert isinstance(record.files, Files)
    assert record.files.enabled is True


def test_datacite_as_invenio_dict(datacite_record):
    """Test that DataCite.as_invenio_dict() method."""

    invenio_dict = datacite_record.as_invenio_dict()

    assert isinstance(invenio_dict, dict)

    assert invenio_dict["access"]["files"] == "public"
    assert invenio_dict["access"]["record"] == "restricted"

    assert invenio_dict["access"]["embargo"]["active"] is True
    assert invenio_dict["access"]["embargo"]["until"] == "2025-12-31"
    assert invenio_dict["access"]["embargo"]["reason"] == "review"

    assert invenio_dict["files"]["enabled"] is True
    assert invenio_dict["files"]["default_preview"] == "file1.xml"

    assert invenio_dict["pids"]["DOI"]["identifier"] == "10.1234/abcd"
    assert invenio_dict["pids"]["DOI"]["provider"] == "external"

    assert invenio_dict["metadata"]["resource_type"]["id"] == "Dataset"
    assert invenio_dict["metadata"]["title"] == {"eng": "Example Title"}
    assert invenio_dict["metadata"]["creators"][0]["person_or_org"]["name"] == "Doe, John"
    assert invenio_dict["metadata"]["publication_date"] == datetime.date(2026, 1, 1).isoformat()
    assert invenio_dict["metadata"]["publisher"] == "Example Publisher"
    assert invenio_dict["metadata"]["description"] == "This is an example description."
    assert invenio_dict["metadata"]["rights"][0]["id"] == "CC-BY-4.0"
    assert (
        invenio_dict["metadata"]["rights"][0]["link"]
        == "https://creativecommons.org/licenses/by/4.0/"
    )

def test_datacite_as_dict(datacite_record):
    """Test that DataCite.as_dict() method."""
    dict_repr = datacite_record.as_dict()
    assert isinstance(dict_repr, dict)
    # I copied this over from the metadata test, as it should be the same (using the same fixture)
    assert dict_repr["resourceType"]["resourceTypeGeneral"] == "Dataset"
    assert dict_repr["resourceType"]["resourceType"] == "Person Dataset"
    assert dict_repr["resourceType"]["resourceTypeGeneral"] == "Dataset"
    assert dict_repr["title"][0] == {"title": "Example Title", "lang": "eng"}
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


def test_datacite_as_xml(datacite_record):
    """Test that DataCite.as_xml() method."""
    xml_element = datacite_record.as_xml()
    # I copied this over from the metadata test, as it should be the same (using the same metadata fixture)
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
    alt_id_el = alt_ids_el.find(f"{{{DATACITE_NS}}}alternateIdentifier")
    assert alt_id_el is not None
    assert alt_id_el.text == "https://example.com/alt-id"
    assert alt_id_el.attrib["alternateIdentifierType"] == "DOI"

    dates_el = xml_element.find(f"{{{DATACITE_NS}}}dates")
    assert dates_el is not None
    date_el = dates_el.find(f"{{{DATACITE_NS}}}date")
    assert date_el is not None
    assert date_el.text == "2023-01-01"    


def test_datacite_as_xml_str(datacite_record):
    """Test that DataCite.as_xml_str() method."""
    xml_str = datacite_record.as_xml_str()
    assert isinstance(xml_str, str)
    assert xml_str.startswith("<?xml version='1.0' encoding='UTF-8'?>")
    assert "<resource xmlns=" in xml_str
    assert "<identifier identifierType=" in xml_str
    assert "<titles>" in xml_str
    assert "<creators>" in xml_str
    assert "<contributors>" in xml_str
    assert "<rightsList>" in xml_str
    assert "<subjects>" in xml_str
    assert "<fundingReferences>" in xml_str
    assert "<alternateIdentifiers>" in xml_str
    assert "<dates>" in xml_str