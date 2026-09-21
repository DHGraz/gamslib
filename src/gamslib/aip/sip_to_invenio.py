"""
AIP ulility functions for converting a SIP to an InvenioAIP.

This module provides a function to convert a 
SIP (Submission Information Package) to an 
InvenioAIP (Invenio Archival Information Package).
"""
import json
from pathlib import Path

from gamslib.datacite.models import DataCite

from .invenio_aip import InvenioAIP
from ..sip.utils import read_from_bag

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
        else:
            return policy

def sip_to_invenio_aip(sip_path: Path, aip_path: Path, aip_format: str = "zip") -> Path:
    """Convert a SIP to an InvenioAIP.

    Args:
        sip_path (Path): Path to the SIP directory or zip file.
        bag_path (Path): Path where the InvenioAIP will be created.
        bag_format (str): Format of the InvenioAIP, either "zip" or "dir". Default is "zip".

    Returns:
        Path: The path to the created InvenioAIP.
    """
    try:
        sip.validate()
    with InvenioAIP(aip_path, aip_format) as aip:
        # TODO: validate the SIP to be processed
        # Read the sip.json from the SIP bag
        sip_json = json.loads(read_from_bag(sip_path, "data/metadata/sip.json"))
        # Decide if datastreams with archivalPolicy=DEFAULT should be included in the AIP or not.
        files_to_include = []
        for content_file in sip_json.get("contentFiles", []):
            # TODO: Adjust to the final implementation of the ArchivalPolicyResolver.
            content_file["archivalPolicy"] = ArchivalPolicyResolver().resolve(content_file)
            if content_file["archivalPolicy"] == "FORCE_ARCHIVE":
                files_to_include.append(content_file["dspath"])
        # Create a DataCite object from the sip.json
        datacite = DataCite.from_sip(sip_json)

        # TODO: what about the files?!?!?

        # Set the DataCite metadata in the InvenioAIP
        aip.set_datacite(datacite)
        real_path = aip.package_path
        try:
            aip.validate()
        except ValueError as e:
            raise ValueError(f"Validation of the InvenioAIP failed: {e}") from e

    return real_path
