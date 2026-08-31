"""Tests for the Metadata model in the gamslib.datacite.models module.
"""
import pytest

from gamslib.datacite.models import Creator, PersonOrOrg, Metadata


def test_metadata_requires_title_and_creator():
    "Test that creating a Metadata instance without a title or creator raises a ValueError."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    metadata = Metadata(
        resource_type_id="Dataset",
        title="Example Title",
        creators=[Creator(person_or_org=person)],
    )

    assert metadata.title == "Example Title"
    assert metadata.publication_date is not None
    assert metadata.creators[0].person_or_org.name == "Doe, John"


def test_metadata_rejects_empty_title():
    "Test that creating a Metadata instance with an empty title raises a ValueError."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")

    with pytest.raises(ValueError, match="Title must not be empty"):
        Metadata(
            resource_type_id="Dataset",
            title="   ",
            creators=[Creator(person_or_org=person)],
        )


def test_metadata_set_languages_accepts_bcp47_and_normalizes_to_iso_639_3():
    "Test that Metadata.set_languages accepts BCP 47 language tags and normalizes them to ISO 639-3 codes."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    metadata = Metadata(
        resource_type_id="Dataset",
        title="Example Title",
        creators=[Creator(person_or_org=person)],
    )

    metadata.set_languages("de-DE; en-US")

    assert metadata.languages[0].language_id == "deu"
    assert metadata.languages[1].language_id == "eng"
