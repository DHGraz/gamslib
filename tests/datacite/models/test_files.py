import pytest

from gamslib.datacite.models import Files


@pytest.fixture(name="make_contentfiles")
def make_content_files_func():
    """Create a list of content file dictionaries for testing purposes."""

    def _make_content_files(num_files: int) -> list[dict]:
        """Create a list of content file dictionaries for testing purposes."""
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
    main_resource_id = content_files[0]["bagpath"].replace("data/content/", "data/")
    files_obj = Files.from_sip(content_files, main_resource_id=main_resource_id)
    assert isinstance(files_obj, Files)
    #bagpath = content_files[0]["bagpath"]

    assert files_obj.default_preview_id == main_resource_id
    assert len(files_obj.entries) == len(content_files)
    assert files_obj.enabled

    file_entry = files_obj.entries[main_resource_id]
    assert file_entry.bucket_id == "file_0.xml"
    assert file_entry.mimetype == "text/turtle"
    assert file_entry.key == "data/file_0.xml"
    assert file_entry.metadata["title"] == "The title 0"
    assert file_entry.metadata["description"] == "The description 0"
    assert file_entry.metadata["creator"] == "Creator 0"
    assert file_entry.metadata["rights"] == "Rights 0"
    assert file_entry.metadata["languages"] == "en;de"


def test_enabled_property(make_contentfiles):
    "Check if the enabled property works as expected."
    files = Files(entries={})
    assert not files.enabled

    content_files = make_contentfiles(1)
    files = Files.from_sip(content_files)
    assert files.enabled


def test_default_preview_property(make_contentfiles):
    "Check if the default_preview property works as expected."
    # no fileEntries in files but default_preview set should be None
    files = Files.from_sip({}, "foo")
    # make sure the files object is initialized correctly
    assert files.default_preview_id == "foo"
    assert not files.entries
    # do the real test
    assert files.default_preview is None

    # We have entries, but files has no default_preview_id set
    content_files = make_contentfiles(2)
    files = Files.from_sip(content_files)
    # make sure the files object is initialized correctly
    assert files.default_preview_id is None
    assert files.entries
    # do the real test
    assert files.default_preview is None

    # No explicit default preview, should be None
    content_files = make_contentfiles(2)
    main_resource_id = content_files[1]["bagpath"].replace("data/content/", "data/")
    files = Files.from_sip(content_files, main_resource_id=main_resource_id)
    # make sure the files object is initialized correctly
    assert files.entries
    assert files.default_preview == main_resource_id


def test_remove(make_contentfiles):
    "A test to ensure that the Files.remove() method correctly removes a file entry."
    content_files = make_contentfiles(3)
    main_resource_id = content_files[0]["bagpath"].replace("data/content/", "data/")
    files = Files.from_sip(content_files, main_resource_id=main_resource_id)
    assert len(files.entries) == 3

    # # Now e remove the first file and check that it is removed
    files.remove(main_resource_id)
    assert len(files.entries) == 2
    # if the default preview was the removed file, it should be None now
    assert files.default_preview is None

    # remove the other two files and make sure enabled is False
    file1_key = content_files[1]["bagpath"].replace("data/content/", "data/")
    file2_key = content_files[2]["bagpath"].replace("data/content/", "data/")
    files.remove(file1_key)
    files.remove(file2_key)
    assert len(files.entries) == 0
    assert not files.enabled


def test_files_as_invenio_dict(make_contentfiles):
    "A test to ensure that the Files.as_invenio_dict() method returns the correct dictionary representation."
    content_files = make_contentfiles(2)
    main_resource_id = content_files[0]["bagpath"].replace("data/content/", "data/")
    files = Files.from_sip(content_files, main_resource_id=main_resource_id)

    bag_dict = files.as_invenio_dict()
    assert bag_dict["enabled"] is True
    assert bag_dict["default_preview"] == content_files[0]["bagpath"].replace("data/content/", "data/")
    # The entries should not be included in the invenio dict representation
    assert "entries" not in bag_dict
