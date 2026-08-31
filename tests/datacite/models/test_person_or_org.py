import pytest

from gamslib.datacite.models import PersonOrOrg


def test_personal_record_validates_and_sets_full_name():
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")

    assert person.entity_type == "personal"
    assert person.given_name == "John"
    assert person.family_name == "Doe"
    assert person.name == "Doe, John"
    assert person.identifiers == []


def test_organizational_record_requires_name():
    with pytest.raises(ValueError, match="Organizational type must have name"):
        PersonOrOrg(entity_type="organizational", given_name="John")


def test_organizational_record_rejects_person_fields():
    with pytest.raises(ValueError, match="Organizational type must not have given_name or family_name"):
        PersonOrOrg(
            entity_type="organizational",
            name="Example University",
            given_name="Jane",
            family_name="Doe",
        )


def test_add_identifier_accepts_valid_types_for_personal_records():
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")

    person.add_identifier("ORCID", "0000-0001-2345-6789")

    assert person.identifiers == [("ORCID", "0000-0001-2345-6789")]


def test_add_identifier_rejects_invalid_type_for_personal_records():
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")

    with pytest.raises(ValueError, match="Invalid identifier type for personal"):
        person.add_identifier("URL", "https://example.org")


def test_from_name_parses_person_with_identifiers():
    person = PersonOrOrg.from_name("Doe, John (ORCID: 0000-0001-2345-6789; GND: 123456789)")

    assert person.entity_type == "personal"
    assert person.given_name == "John"
    assert person.family_name == "Doe"
    assert person.name == "Doe, John"
    assert ("ORCID", "0000-0001-2345-6789") in person.identifiers
    assert ("GND", "123456789") in person.identifiers


def test_from_name_parses_organization_name():
    org = PersonOrOrg.from_name("Example University")

    assert org.entity_type == "organizational"
    assert org.name == "Example University"
    assert org.given_name is None
    assert org.family_name is None


def test_split_person_name_handles_family_comma_given_format():
    given_name, family_name = PersonOrOrg.split_person_name("Doe, John")

    assert given_name == "John"
    assert family_name == "Doe"


def test_split_person_name_handles_common_formats():
    assert PersonOrOrg.split_person_name("Doe, John") == ("John", "Doe")
    assert PersonOrOrg.split_person_name("John Doe") == ("John", "Doe")


def test_looks_like_a_person_name_detects_comma_separated_names():
    assert PersonOrOrg.looks_like_a_person_name("Doe, John") is True
    assert PersonOrOrg.looks_like_a_person_name("Example University") is False


def test_as_dict_serializes_person_and_org_identifiers():
    person = PersonOrOrg(entity_type="personal", given_name="John", family_name="Doe")
    person.add_identifier("ORCID", "0000-0001-2345-6789")

    assert person.as_dict() == {
        "type": "personal",
        "given_name": "John",
        "family_name": "Doe",
        "name": "Doe, John",
        "identifiers": [{"scheme": "ORCID", "value": "0000-0001-2345-6789"}],
    }

    org = PersonOrOrg(entity_type="organizational", name="Example University")
    org.add_identifier("ROR", "https://ror.org/0123abcd")

    assert org.as_dict() == {
        "type": "organizational",
        "given_name": None,
        "family_name": None,
        "name": "Example University",
        "identifiers": [{"scheme": "ROR", "value": "https://ror.org/0123abcd"}],
    }
