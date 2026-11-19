"""Tests for the SIP to DataCite conversion functions."""

import json
import shutil
import zipfile
from pathlib import Path

import pytest

from gamslib.datacite.bag_to_datacite import (
    create_datacite_json,
    create_datacite_xml,
    create_invenio_datacite_json,
    find_bags,
)
from gamslib.sip.commons import is_bag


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
        "contentFiles": [
            {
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
    (bag_dir / "manifest-sha256.txt").write_text("dummy-sha256\n", encoding="utf-8")
    (bag_dir / "manifest-sha512.txt").write_text("dummy-sha512\n", encoding="utf-8")
    return bag_dir


@pytest.fixture(name="valid_sip_zip")
def valid_sip_zip_fixture(valid_sip_dir: Path, tmp_path: Path) -> Path:
    "Create a valid SIP zip file for testing."
    zip_path = tmp_path / "sip-bag.zip"
    for file in valid_sip_dir.rglob("*"):
        if file.is_file():
            zip_file_path = file.relative_to(valid_sip_dir)
            with zipfile.ZipFile(zip_path, "a") as zf:
                zf.write(file, zip_file_path)
    return zip_path


def test_is_bag_with_valid_bags(valid_sip_dir, valid_sip_zip):
    "Test that is_bag correctly identifies valid SIP bags and rejects invalid paths."
    assert is_bag(valid_sip_dir) is True
    assert is_bag(valid_sip_zip) is True


def test_is_bag_with_invalid_bag(tmp_path):
    "Test that is_bag correctly identifies an invalid bag."
    invalid_bag_dir = tmp_path / "not-a-bag"
    invalid_bag_dir.mkdir()
    (invalid_bag_dir / "bagit.txt").write_text("Bag-Software: test\n", encoding="utf-8")
    assert is_bag(invalid_bag_dir) is False

    (invalid_bag_dir / "manifest-sha256.txt").write_text("dummy-sha256\n", encoding="utf-8")
    assert is_bag(invalid_bag_dir) is False

    (invalid_bag_dir / "manifest-sha512.txt").write_text(
        "dummy-sha512\n", encoding="utf-8"
    )
    assert is_bag(invalid_bag_dir) is False

    # If the last expected file is present, is_bag should return True
    (invalid_bag_dir / "data" / "meta").mkdir(parents=True)
    (invalid_bag_dir / "data" / "meta" / "sip.json").write_text(
        json.dumps({"recid": "123"}), encoding="utf-8"
    )
    assert is_bag(invalid_bag_dir) is True


def test_find_sips_with_sip_dir(tmp_path, valid_sip_dir):
    "Is SIP found, if the argument of find_bags is the SIP bag?"
    root_dir = tmp_path / "collection"
    root_dir.mkdir()
    target = root_dir / valid_sip_dir.name
    shutil.copytree(valid_sip_dir, target)
    found = list(find_bags(target))
    assert len(found) == 1
    assert found[0].name == valid_sip_dir.name


def test_find_sips_with_sip_zip(tmp_path, valid_sip_zip):
    "Is SIP found, if the argument of find_bags is the SIP zip file?"
    root_dir = tmp_path / "collection"
    root_dir.mkdir()
    target = root_dir / valid_sip_zip.name
    shutil.copy(valid_sip_zip, target)
    found = list(find_bags(target))

    assert len(found) == 1
    assert found[0].name == valid_sip_zip.name


def test_find_sips_from_parent_directory(tmp_path, valid_sip_dir):
    "Is SIP found, if the argument of find_bags is the parent directory of the SIP bag?"
    root_dir = tmp_path / "collection"
    root_dir.mkdir()
    target1 = root_dir / valid_sip_dir.name
    shutil.copytree(valid_sip_dir, target1)
    target2 = root_dir / "another_sip_dir"
    shutil.copytree(valid_sip_dir, target2)
    found = list(find_bags(root_dir))
    assert len(found) == len(("another_sip_dir", valid_sip_dir.name))
    names = [file.name for file in found]
    assert valid_sip_dir.name in names
    assert "another_sip_dir" in names


def test_find_sips_from_parent_directory_with_zip_files(tmp_path, valid_sip_zip):
    "Is SIP found, if the argument of find_bags is the parent directory of the SIP zip file?"
    root_dir = tmp_path / "collection"
    root_dir.mkdir()
    target1 = root_dir / valid_sip_zip.name
    shutil.copy(valid_sip_zip, target1)
    target2 = root_dir / "another_sip.zip"
    shutil.copy(valid_sip_zip, target2)
    found = list(find_bags(root_dir))
    assert len(found) == len(("another_sip.zip", valid_sip_zip.name))
    names = [file.name for file in found]
    assert valid_sip_zip.name in names
    assert "another_sip.zip" in names


def test_find_sips_from_empty_directory(tmp_path):
    "Test that find_bags returns an empty list when the directory contains no SIP bags."
    root_dir = tmp_path / "empty_collection"
    root_dir.mkdir()
    found = list(find_bags(root_dir))
    assert len(found) == 0


def test_create_invenio_datacite_json(valid_sip_dir):
    "Test that create_invenio_datacite builds a DataCite record from a valid SIP bag."
    json_str = create_invenio_datacite_json("hdl:12345/67890", valid_sip_dir)

    record = json.loads(json_str)

    assert record["metadata"]["title"]["eng"] == "Example Title"
    assert record["access"]["record"] == "public"
    assert record["metadata"]["resource_type"]["id"] == "Dataset"
    assert record["metadata"]["languages"] == [{"id": "deu"}, {"id": "eng"}]


def test_create_invenio_datacite_json_with_invalid_bag(tmp_path):
    "Test that get_invenio_datacite_json raises ValueError for an invalid bag."
    invalid_bag_dir = tmp_path / "not-a-bag"
    invalid_bag_dir.mkdir()
    (invalid_bag_dir / "bagit.txt").write_text("Bag-Software: test\n", encoding="utf-8")
    with pytest.raises(ValueError):
        create_invenio_datacite_json("hdl:12345/67890", invalid_bag_dir)


def test_create_datacite_json(valid_sip_dir):
    "Test the get_datacite_json function."
    json_str = create_datacite_json("hdl:12345/67890", valid_sip_dir)

    record = json.loads(json_str)
    assert record["identifier"]["hdl"] == "12345/67890"


def test_create_datacite_xml(valid_sip_dir):
    "Test the get_datacite_xml function."
    xml_str = create_datacite_xml("hdl:12345/67890", valid_sip_dir)
    assert '<identifier identifierType="hdl">12345/67890</identifier>' in xml_str
    assert '<title xml:lang="eng">Example Title</title>' in xml_str
