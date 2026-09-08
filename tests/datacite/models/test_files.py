import pytest

from gamslib.datacite.models import Files


@pytest.fixture(name="make_contentfiles")
def make_content_files_func():
    """Create a list of content file dictionaries for testing purposes."""

    def _make_content_files(num_files: int):
        """Create a list of content file dictionaries for testing purposes.
        """
        content_files = []
        for i in range(num_files):
            content_file = {
                "size": 13000 + i,
                "bagpath": f"data/content/file_{i}.xml",
                "dsid": f"file_{i}.xml",
                "mimetype": "text/turtle",
                "title": f"The title {i}",
                "description": f"The description {i}",
                "creator": f"Creator {i}",
                "rights": f"Rights {i}",
                "tags": [f"tag1_{i}", f"tag2_{i}"],
                "lang": ["en", "de"],
                "archivalPolicy": "DEFAULT",
                "contentRestrictions": [],
            }
            content_files.append(content_file)
        return content_files
    return _make_content_files


def test_files_from_sip(make_contentfiles):
    "A test to ensure that the Files.from_sip() method correctly maps content files."
    content_files = make_contentfiles(3)
    files = Files.from_sip(content_files, main_resource_id=content_files[0]["dsid"])
    assert isinstance(files, Files)
    assert files.default_preview == content_files[0]["dsid"]
    assert len(files.entries) == len(content_files)
    assert files.enabled

    file_entry = files.entries['file_0.xml']
    assert file_entry["bucket_id"] == "file_0.xml"
    assert file_entry["mimetype"] == "text/turtle"
    assert file_entry["key"] == "data/content/file_0.xml"
    assert file_entry["metadata"]["title"] == "The title 0"
    assert file_entry["metadata"]["description"] == "The description 0"
    assert file_entry["metadata"]["creator"] == "Creator 0"
    assert file_entry["metadata"]["rights"] == "Rights 0"
    assert file_entry["metadata"]["languages"] == "en;de"



def test_enabled_property(make_contentfiles):
    "Check if the enabled property works as expected."
    files = Files(entries={})
    assert not files.enabled

    content_files = make_contentfiles(1)
    files = Files.from_sip(content_files)
    assert files.enabled

def test_default_preview_property(make_contentfiles):
    "Check if the default_preview property works as expected."
    # no files but default_preview set should be None
    files = Files.from_sip({}, 'foo')
    assert files.default_preview is None

    # We have files and a default preview
    content_files = make_contentfiles(2)
    files_no_preview = Files.from_sip(content_files)
    assert files_no_preview.default_preview is None

    # No explicit default preview, should be None
    files = Files.from_sip(content_files, main_resource_id=content_files[1]["dsid"])
    assert files.default_preview == content_files[1]["dsid"]



def test_remove(make_contentfiles):
    "A test to ensure that the Files.remove() method correctly removes a file entry."
    content_files = make_contentfiles(3)
    files = Files.from_sip(content_files, main_resource_id=content_files[0]["dsid"])
    assert len(files.entries) == 3

    # # Now e remove the first file and check that it is removed
    files.remove(content_files[0]["dsid"])
    assert len(files.entries) == 2
    # if the default preview was the removed file, it should be None now
    assert files.default_preview is None

    # remove the other two files and make sure enabled is False
    files.remove(content_files[1]["dsid"])
    files.remove(content_files[2]["dsid"])
    assert len(files.entries) == 0
    assert not files.enabled



def test_files_as_bag_dict(make_contentfiles):
    "A test to ensure that the Files.as_invenio_dict() method returns the correct dictionary representation."
    content_files = make_contentfiles(2)
    files = Files.from_sip(content_files, main_resource_id=content_files[0]["dsid"])

    bag_dict = files.as_bag_dict()
    assert bag_dict["enabled"] is True
    assert bag_dict["default_preview"] == content_files[0]["dsid"]
    # The entries should not be included in the invenio dict representation
    assert "entries" not in bag_dict

def test_files_as_dict(make_contentfiles):
    """Return a dict representation of the Files object containing the files.

    This is what should be used to ingests the contentFiles separately into the DataCite record.
    """
    content_files = make_contentfiles(2)
    files = Files.from_sip(content_files, main_resource_id=content_files[0]["dsid"])

    files_dict = files.as_dict()
    assert files_dict["enabled"] is True
    assert files_dict["default_preview"] == content_files[0]["dsid"]

    first_file = files_dict["entries"][content_files[0]["dsid"]]
    assert first_file["bucket_id"] == content_files[0]["dsid"]
    assert first_file["mimetype"] == content_files[0]["mimetype"]
    assert first_file["key"] == content_files[0]["bagpath"]
    assert first_file["metadata"]["title"] == content_files[0]["title"]
    assert first_file["metadata"]["description"] == content_files[0]["description"]
    assert first_file["metadata"]["creator"] == content_files[0]["creator"]
    assert first_file["metadata"]["rights"] == content_files[0]["rights"]
    assert first_file["metadata"]["languages"] == ";".join(content_files[0]["lang"])

