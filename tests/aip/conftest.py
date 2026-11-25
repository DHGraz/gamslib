import hashlib
import json
import shutil

from click import Path
import pytest
import datetime

from gamslib.sip.commons import count_bytes, count_files


MINIMAL_JPEG_BYTES = b"\xff\xd8\xff\xe0" + b"\x00" * 100  # Minimal JPEG header + padding

def create_baginfo(
    bag_dir: Path,
    bagging_date: str = "2024-06-01",
    bagging_time: str = "09:18:10",
    contact_email: str = "test@example.com",
):
    """Create a bag-info.txt file in the specified bag directory.
    
    This is a helper function for creating test sips.
    """
    data_dir = bag_dir / "data" 
    lines = [
        f"Bagging-Date: {bagging_date}",
        f"Bagging-Time: {bagging_time}",
        f"Payload-Oxum: {count_bytes(data_dir)}.{count_files(data_dir)}",
        f"Contact-Email: {contact_email}",
        "External-Description: Test Bag",
    ]
    bag_info_path = bag_dir / "bag-info.txt"
    bag_info_path.write_text("\n".join(lines) + "\n")


def create_manifest_files(bag_dir: Path, content_files: list[dict]):
    """Create manifest-sha256.txt and manifest-sha512.txt files in the specified bag directory.
    
    This is a helper function for creating test sips.
    """
    manifest_sha256_path = bag_dir / "manifest-sha256.txt"
    manifest_sha512_path = bag_dir / "manifest-sha512.txt"

    with manifest_sha256_path.open("w") as sha256_file, manifest_sha512_path.open(
        "w"
    ) as sha512_file:
        for content_file in content_files:
            file_path = bag_dir / content_file["bagpath"]
            sha256_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()
            sha512_hash = hashlib.sha512(file_path.read_bytes()).hexdigest()
            sha256_file.write(f"{sha256_hash}  {content_file['bagpath']}\n")
            sha512_file.write(f"{sha512_hash}  {content_file['bagpath']}\n")
        sip_json_path = bag_dir / "data" / "meta" / "sip.json"
        sha256_file.write(f"{hashlib.sha256(sip_json_path.read_bytes()).hexdigest()}  data/meta/sip.json\n")
        sha512_file.write(f"{hashlib.sha512(sip_json_path.read_bytes()).hexdigest()}  data/meta/sip.json\n")

@pytest.fixture(name="valid_sip_dir")
def valid_sip_fixture(tmp_path):
    """Fixture that creates a valid SIP for testing.


    Returns path to the valid SIP directory.
    """
    # Create a temporary directory for the SIP
    sip_dir = tmp_path / "valid_sip"
    sip_dir.mkdir()
    content_dir = sip_dir / "data" / "content"
    content_dir.mkdir(parents=True)
    metadata_dir = sip_dir / "data" / "meta"
    metadata_dir.mkdir(parents=True)
    # Create sample content files
    dc_file = content_dir / "DC.xml"
    dc_file.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<dc:dc xmlns:dc="http://purl.org/dc/elements/1.1/">\n  <dc:title>Sample DC Metadata</dc:title>\n</dc:dc>'
    )
    sample_content_file_1 = content_dir / "sample.xml"
    sample_content_file_1.write_text("<root><item>Sample content</item></root>")
    sample_content_file_2 = content_dir / "img1.jpg"
    sample_content_file_2.write_bytes(MINIMAL_JPEG_BYTES)  # Minimal JPEG header + padding
    sample_content_file_3 = content_dir / "foo.rdf"
    sample_content_file_3.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n  <rdf:Description about="foo.rdf">\n    <title>Foo</title>\n  </rdf:Description>\n</rdf:RDF>'
    )
    # Create a sample sip.json
    sip_json = {
        "$schema": "https://gams.uni-graz.at/pub/gams/static/schemas/sip-schema-gams-v1.0.json",
        "recid": "test-recid-001",
        "title": "Test Title",
        "project": "TestProject",
        "creator": "Test Creator",
        "rights": "Test Rights",
        "publisher": "Test Publisher",
        "source": "Test Source",
        "objectType": "Test Object Type",
        "sip_creation_timestamp": datetime.datetime.fromisoformat(
            "2024-06-01T12:00:00Z"
        ).timestamp(),
        "contentFiles": [
            {
                "bagpath": "data/content/DC.xml",
                "dsid": "DC.xml",
                "mimetype": "application/xml",
                "creator": "Test Creator",
                "size": dc_file.stat().st_size,
                "checksums": [
                    f"sha256 {hashlib.sha256(dc_file.read_bytes()).hexdigest()}",
                    f"sha512 {hashlib.sha512(dc_file.read_bytes()).hexdigest()}",
                ],
                "archivalPolicy": "FORCE_ARCHIVE",
                "contentRestrictions": [],
            },
            {
                "bagpath": "data/content/sample.xml",
                "dsid": "sample.xml",
                "mimetype": "application/xml",
                "creator": "Test Creator",
                "size": sample_content_file_1.stat().st_size,
                "checksums": [
                    f"sha256 {hashlib.sha256(sample_content_file_1.read_bytes()).hexdigest()}",
                    f"sha512 {hashlib.sha512(sample_content_file_1.read_bytes()).hexdigest()}",
                ],
                "archivalPolicy": "FORCE_ARCHIVE",
                "contentRestrictions": [],
            },
            {
                "bagpath": "data/content/img1.jpg",
                "dsid": "img1.jpg",
                "mimetype": "image/jpeg",
                "creator": "Test Creator",
                "size": sample_content_file_2.stat().st_size,
                "checksums": [
                    f"sha256 {hashlib.sha256(sample_content_file_2.read_bytes()).hexdigest()}",
                    f"sha512 {hashlib.sha512(sample_content_file_2.read_bytes()).hexdigest()}",
                ],
                "archivalPolicy": "DEFAULT",
                "contentRestrictions": [],
            },
            {
                "bagpath": "data/content/foo.rdf",
                "dsid": "foo.rdf",
                "mimetype": "application/rdf+xml",
                "creator": "Test Creator",
                "size": sample_content_file_3.stat().st_size,
                "checksums": [
                    f"sha256 {hashlib.sha256(sample_content_file_3.read_bytes()).hexdigest()}",
                    f"sha512 {hashlib.sha512(sample_content_file_3.read_bytes()).hexdigest()}",
                ],
                "archivalPolicy": "FORCE_EXCLUDE",
                "contentRestrictions": [],
            },
        ],
    }
    sip_json_path = metadata_dir / "sip.json"
    sip_json_path.write_text(json.dumps(sip_json, indent=4))
    bag_it_path = sip_dir / "bagit.txt"
    bag_it_path.write_text("BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n")

    create_manifest_files(sip_dir, sip_json['contentFiles'])
    create_baginfo(sip_dir)

    return sip_dir


@pytest.fixture(name="valid_sip_zip")
def valid_sip_zip_fixture(valid_sip_dir, tmp_path):
    """Fixture that creates a valid SIP zip file for testing.

    Returns path to the valid SIP zip file.
    """
    sip_zip_path = tmp_path / "valid_sip.zip"
    # Create a zip file from the valid SIP directory
    shutil.make_archive(
        str(sip_zip_path.with_suffix("")), "zip", root_dir=valid_sip_dir
    )
    return sip_zip_path


@pytest.fixture(name="invalid_sip_dir")
def invalid_sip_fixture(tmp_path, valid_sip_dir):
    """Fixture that creates an invalid SIP for testing.

    Returns path to the invalid SIP directory.
    """
    # Create a temporary directory for the SIP
    sip_dir = tmp_path / "invalid_sip"
    shutil.copytree(valid_sip_dir, sip_dir)
    xml_file = sip_dir / "data" / "content" / "sample.xml"
    xml_file.write_text("<root><item>Modified content</item></root>")
    return sip_dir


@pytest.fixture(name="invalid_sip_zip")
def invalid_sip_zip_fixture(invalid_sip_dir, tmp_path):
    """Fixture that creates an invalid SIP zip file for testing.

    Returns path to the invalid SIP zip file.
    """
    sip_zip_path = tmp_path / "invalid_sip.zip"
    # Create a zip file from the invalid SIP directory
    shutil.make_archive(
        str(sip_zip_path.with_suffix("")), "zip", root_dir=invalid_sip_dir
    )
    return sip_zip_path
