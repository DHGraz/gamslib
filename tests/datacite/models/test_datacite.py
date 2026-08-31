from gamslib.datacite.models import Access, Files, Metadata, DataCite


def test_datacite_from_sip_builds_record():
    """Test that DataCite.from_sip() method."""
    sip_json = {
        "title": "Example Title",
        "description": "Example description",
        "creator": "Doe, John; Jane Doe (ORCID: 0000-0001-2345-6789); University of Example",
        "rights": "CC-BY-4.0",
        "languages": "de-DE; en-US",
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

    record = DataCite.from_sip(sip_json)

    assert isinstance(record.access, Access)
    assert isinstance(record.metadata, Metadata)
    assert record.metadata.title == "Example Title"
    assert len(record.metadata.creators) == 3    # noqa: PLR2004
    assert record.metadata.creators[0].person_or_org.name == "Doe, John"
    assert record.metadata.creators[0].person_or_org.given_name == "John"
    assert record.metadata.creators[0].person_or_org.family_name == "Doe"
    assert record.metadata.creators[1].person_or_org.name == "Jane Doe"
    assert record.metadata.creators[1].person_or_org.identifiers == [
        ("ORCID", "0000-0001-2345-6789")
    ]
    assert record.metadata.creators[1].person_or_org.given_name == "Jane"
    assert record.metadata.creators[1].person_or_org.family_name == "Doe"
    assert record.metadata.creators[2].person_or_org.name == "University of Example"
    assert len(record.metadata.languages) == 2  # noqa: PLR2004
    assert record.metadata.languages[0].language_id == "deu"
    assert record.metadata.languages[1].language_id == "eng"
    assert isinstance(record.files, Files)
    assert record.files.enabled is True
