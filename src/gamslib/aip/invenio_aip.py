"""
AIP (Archival Information Package) for Invenio.
"""

import contextlib
import json
import logging
import zipfile
from pathlib import Path
from typing import ClassVar

from gamslib import sip
from gamslib.datacite.models import DataCite

logger = logging.getLogger(__name__)


class InvenioAIP:
    """Represent an Archival Information Package (AIP) for our invenio instance.

    The InvenioAIP contains the metadata and content files of a GAMS object, and can be stored
    as a zip file or a directory.
    """

    ALLOWED_FORMATS: ClassVar[set[str]] = {"zip", "dir"}

    def __init__(
        self,
        package_path: Path,  # location where the AIP recides on disk
        package_format: str = "zip",
    ):
        if package_format.lower() not in self.ALLOWED_FORMATS:
            raise ValueError(
                f"Invalid format. Allowed formats are: {self.ALLOWED_FORMATS}"
            )
        self.package_format: str = package_format.lower()
        self.package_path: Path = self._clean_bag_path(package_path)
        self.datacite = None
        if self.package_format == "zip":
            self.zipfile = zipfile.ZipFile(
                self.package_path, "w", compression=zipfile.ZIP_DEFLATED
            )
        else:
            self.package_path.mkdir(parents=True, exist_ok=True)
            self.zipfile = None

    def _clean_bag_path(self, bag_path: Path) -> Path:
        """Return a cleaned version of the bag path.

        E.g. by adding a .zip extension if the format is zip and the path does not have it.
        """
        if self.package_format == "zip":
            if bag_path.suffix != ".zip":
                return bag_path.with_suffix(".zip")
            return bag_path
        return bag_path

    def close(self):
        """Close any underlying archive handle."""
        if self.zipfile is not None:
            self.zipfile.close()
            self.zipfile = None

    def __enter__(self):
        """Return the AIP instance so it can be used as a context manager."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Ensure the underlying archive is closed when leaving the context."""
        self.close()
        return False

    def __del__(self):
        """Best-effort cleanup for long-lived AIP objects."""
        with contextlib.suppress(Exception):
            self.close()  # pragma: no cover - destructor should not raise:
        # try:
        #     self.close()
        # except Exception:  # pragma: no cover - destructor should not raise
        #     pass

    def add_file(self, content_path: str | Path, content_bytes: bytes):
        """Add a content file to the AIP."""
        archive_path = str(content_path)
        if self.package_format == "zip":
            if self.zipfile is None:
                raise ValueError("Zip archive is closed.")
            self.zipfile.writestr(archive_path, content_bytes)
        else:
            file_path = Path(self.package_path) / archive_path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with file_path.open("wb") as f:
                f.write(content_bytes)

    def get_file(self, content_path: str | Path) -> bytes:
        """Get a content file from the AIP."""
        archive_path = str(content_path)
        if self.package_format == "zip":
            if self.zipfile is None:
                raise ValueError("Zip archive is closed.")
            with self.zipfile.open(archive_path, "r") as f:
                return f.read()
        else:
            file_path = Path(self.package_path) / archive_path
            with file_path.open("rb") as f:
                return f.read()

    def validate(self) -> bool:
        """Validate the AIP.

        Check that all required files are present and that the DataCite metadata is valid.

        Returns:
            bool: True if the AIP is valid, False otherwise.
        """
        # TODO: add more validation steps!
        if not self.datacite:
            raise ValueError("DataCite metadata is not set.")
        return self.datacite.validate()

    def set_datacite(self, datacite: DataCite):
        """Set the DataCite metadata for the AIP."""
        self.datacite = datacite
        # TODO: Maybe this should be XML?
        datacite_json = json.dumps(datacite.as_dict(), indent=4)
        self.add_file("data/metadata/datacite.json", datacite_json.encode("utf-8"))

    def get_datacite(self) -> DataCite:
        """Get the DataCite metadata for the AIP."""
        if not self.datacite:
            datacite_json = self.get_file("data/metadata/datacite.json")
            self.datacite = DataCite.from_sip(datacite_json.decode("utf-8"))
        return self.datacite

    @classmethod
    def from_sip(
        cls, sip_path: Path, aip_path: Path, aip_format: str = "zip"
    ) -> "InvenioAIP":
        """
        Create an InvenioAIP object from a SIP bag.

        Args:
            sip_path: The path to the SIP bag (directory or zip file) to convert.
            aip_path: The path where the InvenioAIP will be created.
            aip_format: The format of the InvenioAIP, either "zip" or "dir".
                Default is "zip".

        :return: An InvenioAIP object.
        """
        sip_json = sip.utils.read_from_bag(sip_path, "data/metadata/sip.json")
        aip = cls(aip_path, aip_format)
        datacite = DataCite.from_sip(sip_json)

        for dsid, content_file in datacite.files.entries.items():
            if content_file.get("archivalPolicy", "DEFAULT").upper() == "DEFAULT":
                content = sip.utils.read_from_bag(sip_path, content_file["bagpath"])
                aip.add_file(content_file["bagpath"], content)
            else:
                aip.datacite.remove_content_file(dsid)
        aip.set_datacite(datacite)

        return aip
