import json
from pathlib import Path
import sys
import zipfile

import pytest

from gamslib.sip.utils import is_bag
from gamslib.datacite.cli import cli
from gamslib.datacite.models import Creator, PersonOrOrg
from gamslib.datacite.bag_to_datacite import (
    convert_sips_to_datacite,
    create_datacite,
    find_bags,
)


@pytest.fixture(name="valid_sip_dir")
def valid_sip_dir_fixture(tmp_path: Path) -> Path:
    "Create a valid SIP directory for testing."
    bag_dir = tmp_path / "sip-bag"
    meta_dir = bag_dir / "data" / "meta"
    sip_payload = {
        "recid": "123",
        "title": "Example Title",
        "description": "Example description",
        "creator": "Doe, John; Jane Doe (ORCID: 0000-0001-2345-6789); University of Example",
        "rights": "CC-BY-4.0",
        "lang": "de-DE; en-US",
        "contentFiles": [{
            "dsid": "demo.txt",
            "mimetype": "text/plain",
            "size": 42,
            "bagpath": "data/content/demo.txt",
            "title": "Demo file",
            "description": "A demo text file",
            "creator": "Doe, John",
            "rights": "CC-BY-4.0",
             }
            ],
        "mainResource": "main-resource",
    }
    meta_dir.mkdir(parents=True)
    (meta_dir / "sip.json").write_text(json.dumps(sip_payload), encoding="utf-8")
    (bag_dir / "bagit.txt").write_text("Bag-Software: test\n", encoding="utf-8")
    (bag_dir / "bag-info.txt").write_text("Bag-Software: test\n", encoding="utf-8")
    (bag_dir / "manifest-md5.txt").write_text("dummy-md5\n", encoding="utf-8")
    (bag_dir / "manifest-sha512.txt").write_text("dummy-sha512\n", encoding="utf-8")
    return bag_dir


@pytest.fixture(name="valid_sip_zip")
def valid_sip_zip_fixture(valid_sip_dir: Path) -> Path:
    "Create a valid SIP zip file for testing."
    zip_path = valid_sip_dir.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.write(valid_sip_dir / "bag-info.txt", "bag-info.txt")
        zf.write(valid_sip_dir / "data" / "meta" / "sip.json", "data/meta/sip.json")
    return zip_path

def test_create_datacite_builds_record_from_bag(valid_sip_dir):
    "Test that create_datacite builds a DataCite record from a valid SIP bag."
    record = create_datacite(valid_sip_dir)

    assert record["metadata"]["title"] == "Example Title"
    assert record["access"]["record"] == "public"
    assert record["metadata"]["resource_type_id"]["id"] == "Dataset"
    assert record["metadata"]["languages"] == [{"id": "deu"}, {"id": "eng"}]


def test_is_sip_accepts_valid_bag_and_rejects_invalid_path(valid_sip_dir, tmp_path):
    "Test that is_bag correctly identifies valid SIP bags and rejects invalid paths."
    assert is_bag(valid_sip_dir) is True
    assert is_bag(tmp_path / "not-a-bag") is False


def test_find_sips_returns_valid_sip_directories(tmp_path, valid_sip_dir):
    "^Test that find_sips returns valid SIP directories from a collection directory^"
    found = list(find_bags(tmp_path))

    assert len(found) == 1
    assert found[0].name == valid_sip_dir.name


def test_convert_sips_to_datacite_writes_json_file(tmp_path, valid_sip_dir):
    "Test that convert_sips_to_datacite writes a datacite.json file for each SIP bag^"
    output_dir = tmp_path / "datacite"
    created_files = convert_sips_to_datacite(valid_sip_dir, output_dir)

    assert len(created_files) == 1
    assert (output_dir / "123.json").exists()
    payload = json.loads((output_dir / "123.json").read_text(encoding="utf-8"))
    assert payload["metadata"]["title"] == "Example Title"


def test_cli_creates_output_for_collection_directory(tmp_path, monkeypatch, valid_sip_dir):
    "Test that the CLI creates output files for a collection directory."
    output_dir = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        ["sip2datacite", str(valid_sip_dir), "-o", str(output_dir)],
    )

    cli()

    assert (output_dir / "123.json").exists()


def test_creator_add_affiliation_and_as_dict():
    "Test that Creator.add_affiliation adds an affiliation and that as_dict returns the correct structure."
    person = PersonOrOrg(entity_type="personal", given_name="Jane", family_name="Doe")
    creator = Creator(person_or_org=person, role="author")

    creator.add_affiliation(affiliation_id="aff-1", name="Example University")

    assert creator.as_dict() == {
        "person_or_org": {
            "type": "personal",
            "given_name": "Jane",
            "family_name": "Doe",
            "name": "Doe, Jane",
        },
        "role": "author",
        "affiliations": [{"id": "aff-1", "name": "Example University"}],
    }


def test_creator_add_affiliation_requires_value():
    "Test that Creator.add_affiliation requires at least one of affiliation_id or name."
    person = PersonOrOrg(entity_type="personal", given_name="Jane", family_name="Doe")
    creator = Creator(person_or_org=person)

    with pytest.raises(ValueError, match="At least one of affiliation_id or name must be provided"):
        creator.add_affiliation()
