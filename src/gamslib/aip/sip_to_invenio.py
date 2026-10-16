"""
AIP ulility functions for converting a SIP to an InvenioAIP.

This module provides a function to convert a 
SIP (Submission Information Package) to an 
InvenioAIP (Invenio Archival Information Package).
"""
import json
from pathlib import Path

#from gamslib import sip
from gamslib.datacite.models import DataCite

from .invenio_aip import InvenioAIP
from ..sip  import validation as sipvalidation
from ..sip import utils as siputils
#from ..sip.utils import read_from_bag as read_from_sip
#gamslib.sip.validation.validate_bag(tmp_bag_dir)
class ArchivalPolicyResolver:
    """A class to resolve archival policies for content files in a SIP."""

    def resolve(self, content_file_json: dict) -> str:
        """Return the resolved archival policy for a content file based on its JSON representation.
        
        This method always returns "FORCE_ARCHIVE" or "FORCE_EXCLUDE".
        """
        policy = content_file_json.get("archivalPolicy")
        if policy is None or policy == "DEFAULT":
            # TODO: Implement logic to determine if the content file should be archived or excluded based on its properties.
            return "FORCE_ARCHIVE" # TODO
        return policy

def sip_to_invenio_aip(sip_path: Path, aip_path: Path, aip_format: str = "zip") -> Path:
    """Convert a SIP to an InvenioAIP.

    Args:
        sip_path (Path): Path to the SIP directory or zip file.
        aip_path (Path): Path where the InvenioAIP will be created.
        aip_format (str): Format of the InvenioAIP, either "zip" or "dir". Default is "zip".

    Returns:
        Path: The path to the created InvenioAIP.
    """
    try:
        sipvalidation.validate_bag(sip_path)
    except ValueError as e:
        raise ValueError(f"Validation of the SIP failed: {e}") from e
    with InvenioAIP(aip_path, aip_format) as aip:
        # Read the sip.json from the SIP bag
        sip_json = json.loads(siputils.read_from_bag(sip_path, "data/meta/sip.json"))
        # Decide if datastreams with archivalPolicy=DEFAULT should be included in the AIP or not.
        aip_content_files = []
        for content_file in sip_json.get("contentFiles", []):
            # TODO: Adjust to the final implementation of the ArchivalPolicyResolver.
            content_file["archivalPolicy"] = ArchivalPolicyResolver().resolve(content_file)
            if content_file["archivalPolicy"] == "FORCE_ARCHIVE":
                aip_content_files.append(content_file)
                content = siputils.read_from_bag(sip_path, content_file["bagpath"])
                aip.add_file(content_file["bagpath"], content)
        sip_json["contentFiles"] = aip_content_files
        # Create a DataCite object from the sip.json
        datacite = DataCite.from_sip(sip_json)
        # Set the DataCite metadata in the InvenioAIP
        aip.set_datacite(datacite)
        real_path = aip.package_path
        # TODO: implement the AIP validation
        try:
            aip.validate()
        except ValueError as e:
            raise ValueError(f"Validation of the InvenioAIP failed: {e}") from e

    return real_path
