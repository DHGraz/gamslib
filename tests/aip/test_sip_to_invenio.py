"Test for the sip_to_invenio module."
from gamslib.aip.sip_to_invenio import ArchivalPolicyResolver, sip_to_invenio_aip


def test_archival_policy_resolver():
     """Test the ArchivalPolicyResolver class."""
     resolver = ArchivalPolicyResolver()
     assert resolver.resolve({"archivalPolicy": "FORCE_ARCHIVE"}) == "FORCE_ARCHIVE"
     assert resolver.resolve({"archivalPolicy": "FORCE_EXCLUDE"}) == "FORCE_EXCLUDE"
     # TODO: Add real tests for the DEFAULT case, which should be determined by the content file's properties.
     # Currently, the resolver defaults to FORCE_ARCHIVE for DEFAULT policies, but this will change.
     assert resolver.resolve({"archivalPolicy": "DEFAULT"}) == "FORCE_ARCHIVE"  # Default behavior when policy is DEFAULT
     assert resolver.resolve({}) == "FORCE_ARCHIVE"  # Default behavior when no policy is specified




def test_sip_to_invenio_aip_with_valid_sip_dir(valid_sip_dir, tmp_path):
    """Test the conversion of a SIP to an InvenioAIP."""
    aip_path = tmp_path / "invenio_aip"
    result_path = sip_to_invenio_aip(valid_sip_dir, aip_path, aip_format="dir")
    assert result_path.exists()
    # Additional checks can be added here to validate the contents of the AIP