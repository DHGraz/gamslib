"""Fixtures for the datacite models."""

import datetime

import pytest
from freezegun import freeze_time

from gamslib.datacite.models import (
    Affiliation,
    Award,
    Contributor,
    Creator,
    Funder,
    Funding,
    Identifier,
    IdentifierScheme,
    Language,
    LocalizedString,
    Metadata,
    NameIdentifier,
    PersonOrOrg,
    ResourceType,
    Rights,
    Subject,
    Title,
)


@pytest.fixture(name="minimal_metadata")
@freeze_time("2026-01-01 12:00:00")
def fixture_minimal_metadata():
    "Fixture for a minimal Metadata object."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    identifier = Identifier(identifier="10.1234/abcd", scheme="DOI")
    return Metadata(
        persistent_identifier=identifier,
        resource_type_id=ResourceType("Dataset"),
        title=Title(LocalizedString(value="Example Title", lang="eng")),
        creators=[Creator(person_or_org=person)],
    )


@pytest.fixture(name="contributor")
def fixture_contributor():
    "Fixture for a Contributor object."
    contributor = Contributor(
        contributor_type="Editor",
        person_or_org=PersonOrOrg(
            entity_type="personal", given_name="Jane", family_name="Smith"
        ),
        affiliations=[
            Affiliation(
                name="Example University",
                identifier="https://example.com/affiliation",
                identifier_scheme="ROR",
            )
        ],
        name_identifiers=[
            NameIdentifier(
                identifier="https://example.com/nameidentifier",
                identifier_scheme="ORCID",
            )
        ],
        lang="eng",
    )
    return contributor


@pytest.fixture(name="full_metadata")
@freeze_time("2026-01-01 12:00:00")
def fixture_full_metadata(contributor):
    "Fixture for a full Metadata object."
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    identifier = Identifier(identifier="10.1234/abcd", scheme="DOI")
    funder = Funder(
        name="Example Funder",
        identifier="https://doi.org/10.1234/example-funder",
        identifier_type="ROR",
    )
    award = Award(
        id="12345",
        title=LocalizedString(value="Example Award", lang="eng"),
        number="12345",
        identifiers=[
            IdentifierScheme(
                scheme="DOI", identifier="https://doi.org/10.1234/example-award"
            )
        ],
    )

    metadata = Metadata(
        persistent_identifier=identifier,
        resource_type_id=ResourceType(
            "Person Dataset", resource_type_general="Dataset"
        ),
        title=Title(LocalizedString(value="Example Title", lang="eng")),
        creators=[Creator(person_or_org=person)],
        publication_date=datetime.date(2026, 1, 1).isoformat(),
        publisher="Example Publisher",
        version="1.0",
        format="application/pdf",
        rights=[
            Rights(
                rights_id="CC-BY-4.0",
                link="https://creativecommons.org/licenses/by/4.0/",
            )
        ],
        contributors=[contributor],
        subjects=[Subject(subject_id="12345", subject="History")],
        languages=[Language(language_id="eng")],
        fundings=[Funding(funder=funder, award=award)],
    )
    metadata.add_description(
        "This is an example description.",
        "eng",
        description_type="Abstract",
    )
    metadata.add_alternative_identifier(
        "https://example.com/alt-id", "DOI"
    )
    metadata.add_alternative_identifier("foo.bar.123", None)
    metadata.add_date("2023-01-01", "Created", date_information="Some info")
    return metadata
