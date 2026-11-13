"""Unit tests for the gamspackaging.commons module."""

import json
from pathlib import Path
import shutil
from unittest.mock import MagicMock, patch
import zipfile

import pytest
import requests

from gamslib.sip import BagValidationError, commons
from gamslib.sip import CURRENT_SIP_JSON_SCHEMA_URL

from gamslib.sip.commons import (
    count_bytes,
    count_files,
    fetch_json_schema,
    is_bag,
    md5hash,
    read_from_bag,
    read_sip_schema_from_package,
    sha512hash,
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
        "languages": "de-DE; en-US",
        "contentFiles": [{"dsid": "demo.txt"}],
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


@pytest.fixture(name="bag_dir")
def fixture_bag_dir(tmp_path) -> Path:
    """Fixture that creates a minimal temporary bag directory."""
    bag_dir = tmp_path / "test_bag"
    bag_dir.mkdir()
    (bag_dir / "bagit.txt").touch()
    (bag_dir / "manifest-md5.txt").touch()
    (bag_dir / "manifest-sha512.txt").touch()
    (bag_dir / "data").mkdir()
    (bag_dir / "data" / "meta").mkdir()
    (bag_dir / "data" / "meta" / "sip.json").write_text(json.dumps({"version": "1.0"}))
    (bag_dir / "data" / "content").mkdir()
    (bag_dir / "data" / "content" / "DC.xml").touch()
    return bag_dir


@pytest.fixture(name="zipped_bag")
def fixture_zipped_bag(tmp_path, bag_dir):
    """Fixture that creates a minimal zipped bag."""
    zip_path = shutil.make_archive(str(tmp_path / "test_bag"), "zip", bag_dir)
    return Path(zip_path)


@pytest.fixture(
    name="incomplete_zipped_bag",
    params=[
        "bagit.txt",
        "manifest-md5.txt",
        "manifest-sha512.txt",
        "data/meta/sip.jsondata/content/DC.xml",
    ],
)
def incomplete_zipped_bag_fixture(request, tmp_path, bag_dir):
    """Return path to a zipped bag, based on bag_dir,
    where each time one required file is missing."""
    (bag_dir / request.param).unlink()
    zip_path = shutil.make_archive(str(tmp_path / "test_bag"), "zip", bag_dir)
    return Path(zip_path)


def test_md5hash(tmp_path):
    "Test the md5hash function."
    testfile = tmp_path / "foo.txt"
    testfile.write_text("foo", newline="")
    assert md5hash(testfile) == "acbd18db4cc2f85cedef654fccc4a4d8"

    testfile.write_text("foo\n", newline="")
    assert md5hash(testfile) == "d3b07384d113edec49eaa6238ad5ff00"

    testfile.write_bytes(b"foo")
    assert md5hash(testfile) == "acbd18db4cc2f85cedef654fccc4a4d8"


def test_sha512hash(tmp_path):
    "Test the sha512hash function."
    testfile = tmp_path / "foo.txt"
    testfile.write_text("foo", newline="")
    assert sha512hash(testfile) == (
        "f7fbba6e0636f890e56fbbf3283e524c6fa3204ae298382d624741d"
        "0dc6638326e282c41be5e4254d8820772c5518a2c5a8c0c7f7eda19"
        "594a7eb539453e1ed7"
    )
    testfile.write_text("foo\n", newline="")
    assert sha512hash(testfile) == (
        "0cf9180a764aba863a67b6d72f0918bc131c6772642cb2dce5a34f0a"
        "702f9470ddc2bf125c12198b1995c233c34b4afd346c54a2334c350a"
        "948a51b6e8b4e6b6"
    )
    testfile.write_bytes(b"foo")
    assert sha512hash(testfile) == (
        "f7fbba6e0636f890e56fbbf3283e524c6fa3204ae298382d624741d0"
        "dc6638326e282c41be5e4254d8820772c5518a2c5a8c0c7f7eda1959"
        "4a7eb539453e1ed7"
    )


def fix_linebreaks(root_path):
    """Fix linebreaks in textual content files.

    Checking out textual test content files with git under windows can
    modify the linebreaks in the files. This can
    lead to issues when comparing file sizes in the tests, as the linebreaks
    are different.

    As a hacky workaround, we normalize the linebreaks to before comparing sizes.
    """
    for path in root_path.rglob("*"):
        if path.is_file() and path.suffix in {".xml", ".txt"}:
            with open(path, "r", encoding="utf-8", newline="") as f:
                content = path.read_text()
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(content)


def test_count_bytes(datadir):
    "Test the count_bytes function."
    fix_linebreaks(datadir / "folder1")
    fix_linebreaks(datadir / "folder2")
    fix_linebreaks(datadir / "folder3")
    assert count_bytes(datadir / "folder1") == 3  # noqa: PLR2004
    assert count_bytes(datadir / "folder2") == 15  # noqa: PLR2004
    assert count_bytes(datadir / "folder3") == 48  # noqa: PLR2004


def test_count_files(datadir):
    "Test the count_files function."
    assert count_files(datadir / "folder1") == 1
    assert count_files(datadir / "folder2") == len(["DC.xml", "foo.txt"])
    assert count_files(datadir / "folder3") == len(["DC.xml", "foo.txt", "folder_a"])


def test_is_bag_with_valid_directory(bag_dir):
    """Test that is_bag returns True for a directory with bagit.txt."""
    assert is_bag(bag_dir)


def test_is_bag_with_incomplete_directory(bag_dir: Path):
    """Test that is_bag returns False for a directory without bagit.txt."""
    (bag_dir / "bagit.txt").unlink()
    assert is_bag(bag_dir) is False


def test_is_bag_with_valid_zip(zipped_bag: Path):
    """Test that is_bag returns True for a zip file containing bagit.txt."""
    # Create a temporary directory with bagit.txt
    assert is_bag(zipped_bag)


@pytest.mark.parametrize(
    "incomplete_zipped_bag", ["bagit.txt", "manifest-md5.txt"], indirect=True
)
def test_is_bag_with_incomplete_zip(incomplete_zipped_bag):
    """Test that is_bag returns False if one of the required files is missing."""
    assert is_bag(incomplete_zipped_bag) is False


def test_is_bag_with_non_zip_file(tmp_path):
    """Test that is_bag returns False for a non-zip file."""
    txt_file = tmp_path / "file.txt"
    txt_file.touch()

    assert is_bag(txt_file) is False


def test_is_bag_with_nonexistent_path(tmp_path):
    """Test that is_bag returns False for a nonexistent path."""
    nonexistent = tmp_path / "does_not_exist"

    assert is_bag(nonexistent) is False


def test_is_bag_with_empty_directory(tmp_path):
    """Test that is_bag returns False for an empty directory."""
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()

    assert is_bag(empty_dir) is False


def test_is_bag_with_bagit_as_directory(tmp_path):
    """Test that is_bag returns False when bagit.txt is a directory, not a file."""
    bag_dir = tmp_path / "test_bag.zip"
    bag_dir.mkdir()

    assert is_bag(bag_dir) is False


def test_read_sip_schema_from_package_reads_json():
    "Test reading the embedded JSON schema from the package."
    schema_dict = read_sip_schema_from_package(CURRENT_SIP_JSON_SCHEMA_URL)
    # and now read it directly from the file to compare
    local_schema_path = (
        Path(commons.__file__).parent
        / "resources"
        / CURRENT_SIP_JSON_SCHEMA_URL.rsplit("/", maxsplit=1)[-1]
    )
    schema_file = local_schema_path
    schema_content = json.loads(schema_file.read_text(encoding="utf-8"))
    assert isinstance(schema_dict, dict)
    assert schema_dict == schema_content


def test_read_sip_schema_from_package_returns_none_if_not_found():
    "Test if validator detects missing sip.json file."
    assert read_sip_schema_from_package("http://example.com/nonexistent.json") is None


def test_read_sip_schema_from_package_raises_on_invalid_json(monkeypatch, tmp_path):
    "Test if validator detects sip.json file has invalid JSON content."
    # Arrange: create invalid JSON in sip.json
    resources_dir = tmp_path / "resources"
    resources_dir.mkdir()
    schema_name = CURRENT_SIP_JSON_SCHEMA_URL.rsplit("/", maxsplit=1)[-1]
    schema_path = resources_dir / schema_name
    schema_path.write_text("{invalid json}")

    monkeypatch.setattr("gamslib.sip.commons.RESOURCE_PATH", schema_path.parent)

    with pytest.raises(json.JSONDecodeError):
        read_sip_schema_from_package(CURRENT_SIP_JSON_SCHEMA_URL)


def test_fetch_json_schema_embedded(monkeypatch):
    "Test fetching the embedded JSON schema from the package."
    # Patch read_sip_schema_from_package to return a known dict
    expected_schema = {"type": "object"}
    monkeypatch.setattr(
        "gamslib.sip.commons.read_sip_schema_from_package", lambda x: expected_schema
    )
    result = fetch_json_schema(CURRENT_SIP_JSON_SCHEMA_URL)
    assert result == expected_schema


@patch("gamslib.sip.commons.requests.get")
def test_fetch_json_schema_success(mock_get):
    "Test fetching a JSON schema successfully from a URL."
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.return_value = {"foo": "bar"}
    mock_get.return_value = mock_response
    url = "http://example.com/schema.json"
    result = fetch_json_schema(url)
    assert result == {"foo": "bar"}
    mock_get.assert_called_once_with(url, timeout=20)


@patch("gamslib.sip.commons.requests.get")
def test_fetch_json_schema_http_error(mock_get):
    "Test fetching a JSON schema that results in an HTTP error."
    mock_response = MagicMock()
    mock_response.ok = False
    mock_response.status_code = 404
    mock_get.return_value = mock_response
    url = "http://example.com/notfound.json"
    with pytest.raises(BagValidationError) as excinfo:
        fetch_json_schema(url)
    assert "HTTP status code 404" in str(excinfo.value)



@patch("gamslib.sip.commons.requests.get")
def test_fetch_json_schema_request_exception(mock_get):
    "Test fetching a JSON schema that raises a request exception."
    mock_get.side_effect = requests.RequestException("Connection error")
    url = "http://example.com/error.json"
    with pytest.raises(BagValidationError) as excinfo:
        fetch_json_schema(url)
    assert "Failed to fetch JSON schema" in str(excinfo.value)


@patch("gamslib.sip.commons.requests.get")
def test_fetch_json_schema_invalid_json(mock_get):
    "Test fetching a JSON schema that returns invalid JSON."
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.side_effect = requests.exceptions.InvalidJSONError(
        "Invalid JSON"
    )
    mock_get.return_value = mock_response
    url = "http://example.com/invalid.json"
    with pytest.raises(BagValidationError) as excinfo:
        fetch_json_schema(url)
    assert "not a valid JSON document" in str(excinfo.value)


@patch("gamslib.sip.commons.requests.get")
def test_fetch_json_schema_json_decode_error(mock_get):
    "Test fetching a JSON schema that returns invalid JSON (decode error)."
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.side_effect = requests.JSONDecodeError("Expecting value", "", 0)
    mock_get.return_value = mock_response
    url = "http://example.com/invalid.json"
    with pytest.raises(BagValidationError) as excinfo:
        fetch_json_schema(url)
    assert "not a valid JSON document" in str(excinfo.value)



@patch("gamslib.sip.commons.requests.get")
def test_fetch_json_schema_json_type_error(mock_get):
    "Test fetching a JSON schema that returns invalid JSON (type error)."
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.side_effect = TypeError("Type error")
    mock_get.return_value = mock_response
    url = "http://example.com/invalid.json"
    with pytest.raises(BagValidationError) as excinfo:
        fetch_json_schema(url)
    assert "not a valid JSON document" in str(excinfo.value)


def test_read_from_bag_reads_directory_and_zip(valid_sip_dir, valid_sip_zip):
    "Test that read_from_bag can read from both a directory and a zip file."
    directory_payload = read_from_bag(valid_sip_dir, "data/meta/sip.json")
    zip_payload = read_from_bag(valid_sip_zip, "data/meta/sip.json")

    assert json.loads(directory_payload.decode("utf-8"))["recid"] == "123"
    assert json.loads(zip_payload.decode("utf-8"))["recid"] == "123"


def test_read_from_bag_raises_for_missing_file_or_missing_bag(valid_sip_dir):
    "Test that read_from_bag raises ValueError for missing files or missing bags."
    with pytest.raises(ValueError):
        read_from_bag(Path("/definitely/missing/path"), "data/meta/sip.json")

    with pytest.raises(ValueError):
        read_from_bag(valid_sip_dir, "data/meta/does-not-exist.json")
