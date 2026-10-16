"""
Tests for the File model.
"""

from gamslib.datacite.models import File


def test_file_get_preferred_checksum_prefers_md5():
    "A test to ensure that the File._get_preferred_checksum() method prefers md5 over sha512."
    checksums = [
        "sha512 0123456789abcdef0123456789abcdef0123456789abcdef",
        "md5 0123456789abcdef0123456789abcdef",
    ]

    # ruff: noqa: PLR2004; pylint: disable=protected-access
    assert (
        File._get_preferred_checksum(checksums)
        == "md5:0123456789abcdef0123456789abcdef"
    )


def test_file_get_preferred_checksum_prefers_sha512_when_no_md5():
    "A test to ensure that the File._get_preferred_checksum() method prefers sha512 when no md5 is present."
    checksums = [
        "sha512 0123456789abcdef0123456789abcdef0123456789abcdef",
    ]

    # ruff: noqa: PLR2004; pylint: disable=protected-access
    assert (
        File._get_preferred_checksum(checksums)
        == "sha512:0123456789abcdef0123456789abcdef0123456789abcdef"
    )


def test_file_from_sip_entry_maps_metadata_and_checksum():
    "A test to ensure that the File.from_sip_entry() method correctly maps metadata and checksum."
    sip_data = {
        "dsid": "main.pdf",
        "mimetype": "application/pdf",
        "size": 42,
        "bagpath": "data/content/main.pdf",
        "title": "Main document",
        "description": "The main document",
        "creator": "Doe, Jane",
        "rights": "CC-BY-4.0",
        "lang": ["en", "de"],
        "checksums": [
            "md5 0123456789abcdef0123456789abcdef",
            "sha512 0123456789abcdef0123456789abcdef0123456789abcdef",
        ],
    }

    file_entry = File.from_sip_entry(sip_data)

    assert file_entry.bucket_id == "main.pdf"
    assert file_entry.mimetype == "application/pdf"
    assert file_entry.key == "data/content/main.pdf"
    assert file_entry.checksum == "md5:0123456789abcdef0123456789abcdef"
    assert file_entry.metadata["title"] == "Main document"
    assert file_entry.metadata["description"] == "The main document"
    assert file_entry.metadata["languages"] == "en;de"



def test_file_as_invenio_dict():
    "A test to ensure that the File.as_invenio_dict() method returns the correct dictionary representation."
    file_entry = File(
        bucket_id="main.pdf",
        mimetype="application/pdf",
        size=42,
        key="data/content/main.pdf",
        checksum="md5:0123456789abcdef0123456789abcdef",
        metadata={
            "title": "Main document",
            "description": "The main document",
            "creator": "Doe, Jane",
            "rights": "CC-BY-4.0",
            "languages": "en;de",
        },
    )

    file_dict = file_entry.as_invenio_dict()

    assert file_dict["bucket_id"] == "main.pdf"
    assert file_dict["mimetype"] == "application/pdf"
    assert file_dict["size"] == file_entry.size
    assert file_dict["key"] == "data/content/main.pdf"
    assert file_dict["checksum"] == "md5:0123456789abcdef0123456789abcdef"
    assert file_dict["metadata"]["title"] == "Main document"
    assert file_dict["metadata"]["description"] == "The main document"
    assert file_dict["metadata"]["creator"] == "Doe, Jane"
    assert file_dict["metadata"]["rights"] == "CC-BY-4.0"
    assert file_dict["metadata"]["languages"] == "en;de"
