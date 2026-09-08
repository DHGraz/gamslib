"Tests for the InvenioAIP class."
from pathlib import Path

import pytest

from gamslib.aip.invenio_aip import InvenioAIP


def test_invenio_aip_zip_path_adds_suffix(tmp_path):
    "Test that the InvenioAIP constructor adds a .zip suffix to the path when the format is zip."
    aip = InvenioAIP(tmp_path / "bundle", package_format="zip")

    assert aip.package_path == tmp_path / "bundle.zip"
    assert aip.package_format == "zip"
    aip.close()


def test_invenio_aip_rejects_unknown_format(tmp_path):
    "Test that the InvenioAIP constructor raises a ValueError for an unknown format."
    with pytest.raises(ValueError, match="Invalid format"):
        InvenioAIP(tmp_path / "bundle", package_format="tar")


def test_invenio_aip_supports_context_manager(tmp_path):
    "Test that the zip archive is closed after leaving the context manager."
    with InvenioAIP(tmp_path / "bundle", package_format="zip") as aip:
        aip.add_file("data/content/example.txt", b"hello world")
        assert aip.get_file("data/content/example.txt") == b"hello world"
        assert aip.zipfile is not None

    assert aip.zipfile is None


def test_invenio_aip_dir_add_and_get_file_round_trip(tmp_path):
    "Test that adding a file to a directory InvenioAIP and then retrieving it works correctly."
    aip = InvenioAIP(tmp_path / "bundle", package_format="dir")

    aip.add_file(Path("nested/dir/example.txt"), b"hello from dir")

    assert aip.get_file(Path("nested/dir/example.txt")) == b"hello from dir"
    assert (tmp_path / "bundle" / "nested" / "dir" / "example.txt").read_bytes() == b"hello from dir"
