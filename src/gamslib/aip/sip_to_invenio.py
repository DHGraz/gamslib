"""
AIP ulility functions for converting a SIP to an InvenioAIP.

This module provides a function to convert a
SIP (Submission Information Package) to an
InvenioAIP (Invenio Archival Information Package).
"""

import json
from pathlib import Path

# from gamslib import sip
from gamslib.aip.aip_validator import (
    AIPValidator,
    ValidatorFactory as AIPValidatorFactory,
    ValidatorRegistry,
)
from gamslib.datacite.models import DataCite

from .invenio_aip import InvenioAIP
from ..sip import validation as sipvalidation
from ..sip import commons as sipcommons


# from ..sip.utils import read_from_bag as read_from_sip
# gamslib.sip.validation.validate_bag(tmp_bag_dir)
class ArchivalPolicyResolver:
    """A class to resolve archival policies for content files in a SIP."""

    def resolve(self, content_file_json: dict) -> str:
        """Return the resolved archival policy for a content file based on its JSON representation.

        This method always returns "FORCE_ARCHIVE" or "FORCE_EXCLUDE".
        """
        policy = content_file_json.get("archivalPolicy")
        if policy is None or policy == "DEFAULT":
            # TODO: Implement logic to determine if the content file should be archived
            # or excluded based on its properties.
            return "FORCE_ARCHIVE"  # TODO
        return policy


def sip_to_invenio_aip(
    pid: str,
    version: str,
    sip_path: Path,
    aip_path: Path,
    aip_format: str = "zip",
    fast_mode: bool = False,
) -> InvenioAIP:
    """Convert a SIP to an InvenioAIP.

    This function converts (and validates) a SIP to an InvenioAIP.
    It returns a InvenioAIP object representing the converted SIP.

    The `.package_path` property of the InvenioAIP object will point to the path
    where the InvenioAIP was created.

    Use `.get_invenio_datacite()` to get the DataCite JSON as expected by
    Invenio RDM for ingestion.

    Args:
        pid (str): The persistent identifier of the GAMS object (the handle).
        version (str): The version number of the resource. e.g. "1.0", "2.1", etc.
        sip_path (Path): Path to the SIP directory or zip file.
        aip_path (Path): Path where the InvenioAIP will be created.
        aip_format (str): Format of the InvenioAIP, either "zip" or "dir". Default is "zip".

    Returns:
        AIP: An InvenioAIP object representing the converted SIP.
    """
    # we also have fast, which does not validate and relies on the SIP format detection.
    validation_mode = "default" if not fast_mode else "fast"

    try:
        sipvalidation.validate_bag(sip_path)
    except ValueError as e:
        raise ValueError(f"Validation of the SIP failed: {e}") from e
    with InvenioAIP(pid, version, aip_path, aip_format) as aip:
        # Read the sip.json from the SIP bag
        sip_json = json.loads(sipcommons.read_from_bag(sip_path, "data/meta/sip.json"))
        # Decide if datastreams with archivalPolicy=DEFAULT should be included in the AIP or not.
        aip_content_files = []
        for content_file in sip_json.get("contentFiles", []):
            # TODO: Adjust to the final implementation of the ArchivalPolicyResolver.
            content_file["archivalPolicy"] = ArchivalPolicyResolver().resolve(
                content_file
            )
            if content_file["archivalPolicy"] == "FORCE_ARCHIVE":
                aip_content_files.append(content_file)
                content = sipcommons.read_from_bag(sip_path, content_file["bagpath"])
                # remove /data/content prefix from bagpath to get the relative path inside the AIP
                relative_path = Path(content_file["bagpath"]).relative_to(
                    "data/content"
                )
                aip.add_content(relative_path, content)
        # as we want to preserve the original sip.json, we will create a new one with only the
        # content files that are included in the AIP.
        sip_json["contentFiles"] = aip_content_files
        # aip.add_metadata(
        #    "sip.json",
        #    json.dumps(sip_json, indent=2, ensure_ascii=False).encode("utf-8"),
        # )
        # Create a DataCite object from the sip.json
        datacite = DataCite.from_sip(pid, sip_json)
        # Set the DataCite metadata in the InvenioAIP
        aip.set_datacite(datacite)
        aip.write_file_inventory()
        aip.write_bagit_files()
        if aip_format == "dir":
            # MacOS adds .DS_Store files to directories, which should not be included in the AIP. We will remove them.
            sipcommons.remove_non_bagit_files(aip_path)
        try:
            validator = AIPValidatorFactory.create(validation_mode)
            validator.validate(aip)
        except ValueError as e:
            raise ValueError(f"Validation of the InvenioAIP failed: {e}") from e
        return aip

    # return real_path
