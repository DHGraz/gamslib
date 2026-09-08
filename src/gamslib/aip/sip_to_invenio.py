"""
AIP ulility functions for converting a SIP to an InvenioAIP.

This module provides a function to convert a 
SIP (Submission Information Package) to an 
InvenioAIP (Invenio Archival Information Package).
"""
from pathlib import Path

from gamslib.datacite.models import DataCite

from .invenio_aip import InvenioAIP
from ..sip.utils import read_from_bag


def sip_to_invenio_aip(sip_path: Path, aip_path: Path, aip_format: str = "zip") -> Path:
    """Convert a SIP to an InvenioAIP.

    Args:
        sip_path (Path): Path to the SIP directory or zip file.
        bag_path (Path): Path where the InvenioAIP will be created.
        bag_format (str): Format of the InvenioAIP, either "zip" or "dir". Default is "zip".

    Returns:
        Path: The path to the created InvenioAIP.
    """
    with InvenioAIP(aip_path, aip_format) as aip:
        # Read the sip.json from the SIP bag
        sip_json = read_from_bag(sip_path, "data/metadata/sip.json")
        # Create a DataCite object from the sip.json
        datacite = DataCite.from_sip(sip_json)
        # Set the DataCite metadata in the InvenioAIP
        aip.set_datacite(datacite)
        real_path = aip.package_path
        try:
            aip.validate()
        except ValueError as e:
            raise ValueError(f"Validation of the InvenioAIP failed: {e}") from e

    return real_path
