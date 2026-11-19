"Tests for the InvenioAIP class."

import json
from pathlib import Path

import pytest

from gamslib.aip.invenio_aip import InvenioAIP
from gamslib.aip.aip_validator import (
    AIPValidator,
    BagitProfileCache,
    BagitProfileValidator,
    BaseValidator,
    QuickFormatValidator,
    ValidationReport,
)
from gamslib.datacite.models import DataCite


def test_invenio_aip_zip_path_adds_suffix(tmp_path):
    "Test that the InvenioAIP constructor adds a .zip suffix to the path when the format is zip."
    # we avoid the context manager here to test the constructor behavior directly
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="zip")
    assert aip.package_path == tmp_path / "bundle.zip"
    assert aip.package_format == "zip"
    aip.close()  # cleanup


def test_invenio_aip_rejects_unknown_format(tmp_path):
    "Test that the InvenioAIP constructor raises a ValueError for an unknown format."
    with pytest.raises(ValueError, match="Invalid format"):
        InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="tar")


def test_invenio_aip_as_zip_supports_context_manager(tmp_path):
    "Test that the zip archive is closed after leaving the context manager."
    with InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="zip") as aip:
        aip.add_content("example.txt", b"hello world")
        assert aip.get_content("example.txt") == b"hello world"
        assert aip.zipfile is not None
    assert aip.zipfile is None


def test_invenio_aip_as_dir_supports_context_manager(tmp_path):
    "Test that the zip archive is closed after leaving the context manager."
    with InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir") as aip:
        aip.add_content("example.txt", b"hello world")
        assert aip.get_content("example.txt") == b"hello world"
        assert aip.zipfile is None
    assert aip.zipfile is None


def test_invenio_aip_as_dir_add_and_get_content_roundtrip(tmp_path):
    "Test that adding a file to a directory InvenioAIP and then retrieving it works correctly."
    package_dir = tmp_path / "bundle"
    aip = InvenioAIP("hdl:12345", "1.1", package_dir, package_format="dir")
    aip.add_content(Path("example.txt"), b"hello from dir")
    assert aip.get_content(Path("example.txt")) == b"hello from dir"


def test_invenio_aip_get_data_files_returns_recursive_paths_and_sizes(tmp_path):
    "Test that data files are listed recursively with relative paths and sizes."
    with InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="zip") as aip:
        aip.add_content("data/dir/example.txt", b"hello world")
        aip.add_content("data/root.txt", b"hi")

        files = aip.get_content_files()

    assert {file_info.path.as_posix(): file_info.size for file_info in files} == {
        "data/dir/example.txt": 11,
        "data/root.txt": 2,
    }


def test_invenio_aip_get_metadata_files_returns_recursive_paths_and_sizes(tmp_path):
    "Test that data files are listed recursively with relative paths and sizes."
    with InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="zip") as aip:
        aip.add_metadata("metadata/profile/profile.json", b'{"key": "value"}')
        aip.add_metadata("metadata/datacite.xml", b"<foo>bar</foo>")

        files = aip.get_metadata_files()

    assert {file_info.path.as_posix(): file_info.size for file_info in files} == {
        "metadata/profile/profile.json": 16,
        "metadata/datacite.xml": 14,
    }


def test_invenio_aip_metadata_roundtrip(tmp_path):
    "Test that adding a metadata file to an InvenioAIP and then retrieving it works correctly."
    package_dir = tmp_path / "bundle"
    aip = InvenioAIP("hdl:12345", "1.1", package_dir, package_format="dir")
    aip.add_metadata(Path("metadata.json"), b'{"key": "value"}')
    assert aip.get_metadata(Path("metadata.json")) == b'{"key": "value"}'


def test_invenio_aip_get_data_files_on_dir_package(tmp_path):
    "Test that directory-backed AIPs also expose recursive file metadata."
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir")
    aip.add_content(Path("example.txt"), b"hello from dir")
    aip.add_content(Path("DC.xml"), b"hello from dir")
    aip.add_content(Path("foo.jpg"), b"hdfjkdsal")

    files = aip.get_content_files()
    assert len(files) == len(("DC.xml", "example.txt", "foo.jpg"))
    assert files[0].path.as_posix() == "DC.xml"
    assert files[0].size == len(b"hello from dir")
    assert files[1].path.as_posix() == "example.txt"
    assert files[1].size == len(b"hello from dir")
    assert files[2].path.as_posix() == "foo.jpg"
    assert files[2].size == len(b"hdfjkdsal")


def test_invenio_aip_get_data_files_on_zip_package(tmp_path):
    "Test that directory-backed AIPs also expose recursive file metadata."
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="zip")
    aip.add_content(Path("example.txt"), b"hello from zip")
    aip.add_content(Path("DC.xml"), b"hello from zip")
    aip.add_content(Path("foo.jpg"), b"hdfjkdsal")
    aip.write_bagit_files()

    files = aip.get_content_files()
    assert len(files) == len(("DC.xml", "example.txt", "foo.jpg"))
    assert files[0].path.as_posix() == "DC.xml"
    assert files[0].size == len(b"hello from zip")
    assert files[1].path.as_posix() == "example.txt"
    assert files[1].size == len(b"hello from zip")
    assert files[2].path.as_posix() == "foo.jpg"
    assert files[2].size == len(b"hdfjkdsal")


def test_bagit_profile_validator_accepts_valid_directory_aip(tmp_path):
    "BagIt profile validation should accept a directory AIP after writing the standard bag files."
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir")
    aip.add_content("example.txt", b"hello world")
    aip.add_metadata("datacite.xml", b"<datacite />")
    aip.write_bagit_files()

    report = ValidationReport()
    BagitProfileValidator().validate(aip.package_path, report)

    assert report.is_valid
    assert not report.issues


def test_bagit_profile_validator_reports_missing_bagit_file(tmp_path):
    "BagIt profile validation should fail when the package is missing required bag metadata."
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir")
    report = ValidationReport()

    BagitProfileValidator().validate(aip.package_path, report)

    assert not report.is_valid
    assert any(issue.validator == "bagit_profile" for issue in report.issues)


def test_aip_validator_runs_validators_for_directory_package(tmp_path):
    """The AIPValidator should run validators on a directory-backed package."""

    class DummyValidator(BaseValidator):
        name = "dummy"

        def validate(self, package_root, report):
            report.add_issue(self.name, "dummy failure")

    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir")
    aip.add_content("example.txt", b"hello")
    aip.write_bagit_files()

    report = AIPValidator(validators=[DummyValidator()], raise_on_error=False).validate(aip)

    assert not report.is_valid
    assert any(issue.validator == "dummy" for issue in report.issues)


def test_aip_validator_extracts_zip_package_before_validation(tmp_path):
    """Zip-backed AIPs should be extracted to a temp directory for validation."""
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="zip")
    aip.add_content("example.txt", b"hello")
    aip.write_bagit_files()
    aip.close()

    report = AIPValidator(validators=[]).validate(aip)

    assert report.is_valid
    assert report.issues == []


def test_write_file_inventory_raises_without_datacite(tmp_path):
    """Writing a file inventory requires DataCite metadata to be attached first."""
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir")

    with pytest.raises(ValueError, match="DataCite metadata is not set"):
        aip.write_file_inventory()


def test_write_file_inventory_writes_expected_inventory(tmp_path):
    """The written inventory should reflect the datacite file entries and metadata."""
    aip = InvenioAIP("hdl:12345", "1.1", tmp_path / "bundle", package_format="dir")
    sip_json = {
        "title": "Sample title",
        "description": "A sample description",
        "creator": "Doe, Jane; Smith, John",
        "rights": "CC BY; Apache 2.0",
        "lang": ["en", "de"],
        "mainResource": "doc-1",
        "contentFiles": [
            {
                "dsid": "doc-1",
                "bagpath": "data/content/report.txt",
                "mimetype": "text/plain",
                "size": 12,
                "checksums": ["md5 1234567890abcdef"],
                "puid": "x-fmt/111",
                "lang": ["en", "de"],
            },
            {
                "dsid": "image-2",
                "bagpath": "data/content/image.png",
                "mimetype": "image/png",
                "size": 25,
                "checksums": ["md5 fedcba0987654321"],
                "puid": "fmt/11",
                "lang": ["en"],
            },
        ],
    }
    aip.datacite = DataCite.from_sip("hdl:12345", sip_json)

    aip.write_file_inventory()

    inventory_path = aip.package_path / "metadata" / "file-inventory.json"
    assert inventory_path.is_file()
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))

    assert set(inventory) == {"doc-1", "image-2"}
    assert inventory["doc-1"]["key"] == "data/content/report.txt"
    assert inventory["doc-1"]["mimetype"] == "text/plain"
    assert inventory["doc-1"]["puid"] == "x-fmt/111"
    assert inventory["doc-1"]["languages"] == ["en", "de"]
    assert inventory["image-2"]["checksum"].startswith("md5:")


def test_quick_format_validator_accepts_allowed_formats(tmp_path):
    """Allowed content files should pass the quick format validation."""
    package_root = tmp_path / "bundle"
    metadata_dir = package_root / "metadata"
    metadata_dir.mkdir(parents=True)
    (metadata_dir / "file-inventory.json").write_text(
        json.dumps(
            {
                "f1": {
                    "key": "data/content/example.txt",
                    "puid": "x-fmt/111",
                    "mimetype": "text/plain",
                },
                "f2": {
                    "key": "data/content/image.png",
                    "puid": "fmt/11",
                    "mimetype": "image/png",
                },
            }
        ),
        encoding="utf-8",
    )

    report = ValidationReport()
    QuickFormatValidator().validate(package_root, report)

    assert report.is_valid
    assert report.issues == []


def test_quick_format_validator_accepts_allowed_format_by_mimetype(tmp_path):
    """Allowed content files should also validate when they match by MIME type."""
    package_root = tmp_path / "bundle"
    metadata_dir = package_root / "metadata"
    metadata_dir.mkdir(parents=True)
    (metadata_dir / "file-inventory.json").write_text(
        json.dumps(
            {
                "f1": {
                    "key": "data/content/document.pdf",
                    "puid": "unknown",
                    "mimetype": "application/pdf",
                }
            }
        ),
        encoding="utf-8",
    )

    report = ValidationReport()
    QuickFormatValidator().validate(package_root, report)

    assert report.is_valid
    assert report.issues == []


def test_quick_format_validator_accepts_allowed_format_by_extension(tmp_path):
    """Allowed content files should also validate when they match by file extension."""
    package_root = tmp_path / "bundle"
    metadata_dir = package_root / "metadata"
    metadata_dir.mkdir(parents=True)
    (metadata_dir / "file-inventory.json").write_text(
        json.dumps(
            {
                "f1": {
                    "key": "data/content/report.csv",
                    "puid": "unknown",
                    "mimetype": "application/octet-stream",
                }
            }
        ),
        encoding="utf-8",
    )

    report = ValidationReport()
    QuickFormatValidator().validate(package_root, report)

    assert report.is_valid
    assert report.issues == []


def test_quick_format_validator_rejects_not_allowed_formats(tmp_path):
    """Disallowed content files should produce a validation error."""
    package_root = tmp_path / "bundle"
    metadata_dir = package_root / "metadata"
    metadata_dir.mkdir(parents=True)
    (metadata_dir / "file-inventory.json").write_text(
        json.dumps(
            {
                "f1": {
                    "key": "data/content/forbidden.exe",
                    "puid": "application/x-msdownload",
                    "mimetype": "application/octet-stream",
                }
            }
        ),
        encoding="utf-8",
    )

    report = ValidationReport()
    QuickFormatValidator().validate(package_root, report)

    assert not report.is_valid
    assert any(issue.validator == "quick_format_check" for issue in report.issues)
    assert any("not an allowed format" in issue.message for issue in report.issues)


def test_bagit_profile_cache_uses_url_key_for_remote_profiles(monkeypatch, tmp_path):
    """The cache should keep a profile per URL and reuse it for subsequent requests."""
    calls = []

    def fake_get(url, timeout=None):
        calls.append(url)

        class FakeResponse:
            def json(self):
                return {"id": url}

        return FakeResponse()

    monkeypatch.setattr("requests.get", fake_get)

    cache = BagitProfileCache()
    first = cache.get_profile("https://example.com/profile.json")
    second = cache.get_profile("https://example.com/profile.json")

    assert first == {"id": "https://example.com/profile.json"}
    assert second == first
    assert calls == ["https://example.com/profile.json"]
