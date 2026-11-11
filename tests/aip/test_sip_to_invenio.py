"Test for the sip_to_invenio module."

from gamslib.aip.sip_to_invenio import ArchivalPolicyResolver, sip_to_invenio_aip


def test_archival_policy_resolver():
    """Test the ArchivalPolicyResolver class."""
    resolver = ArchivalPolicyResolver()
    assert resolver.resolve({"archivalPolicy": "FORCE_ARCHIVE"}) == "FORCE_ARCHIVE"
    assert resolver.resolve({"archivalPolicy": "FORCE_EXCLUDE"}) == "FORCE_EXCLUDE"
    # TODO: Add real tests for the DEFAULT case, which should be determined by
    # the content file's properties. Currently, the resolver defaults to
    # FORCE_ARCHIVE for DEFAULT policies, but this will change.
    assert (
        resolver.resolve({"archivalPolicy": "DEFAULT"}) == "FORCE_ARCHIVE"
    )  # Default behavior when policy is DEFAULT
    assert (
        resolver.resolve({}) == "FORCE_ARCHIVE"
    )  # Default behavior when no policy is specified


def test_sip_to_invenio_aip_with_valid_sip_dir(valid_sip_dir, tmp_path):
    """Test the conversion of a SIP to an InvenioAIP."""
    aip_path = tmp_path / "invenio_aip"
    aip = sip_to_invenio_aip(
        "hdl:12345/67890", valid_sip_dir, aip_path, aip_format="dir"
    )
    assert aip_path == aip.package_path
    assert aip.package_path.exists()
    assert aip.package_format == "dir"

    # check if data files are present
    assert (aip_path / "data" / "DC.xml").is_file()
    assert (aip_path / "data" / "img1.jpg").is_file()
    assert (aip_path / "data" / "sample.xml").is_file()
    assert (aip_path / "data" / "sample.xml").is_file()

    # check if metadata files are present
    assert (aip_path / "metadata" / "datacite.json").is_file()
    assert (aip_path / "metadata" / "datacite.xml").is_file()
    assert (aip_path / "metadata" / "sip.json").is_file()

    # assert bag specific files are present
    assert (aip_path / "bagit-info.txt").is_file()
    assert (aip_path / "manifest-sha256.txt").is_file()
    assert (aip_path / "tagmanifest-sha256.txt").is_file()
# TODO: Das Profile erzeugen und auf einem Server ablegen
# TODO: evtl. das Profile in jedes AIP dazupacken
