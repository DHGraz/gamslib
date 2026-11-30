"""
AIP (Archival Information Package) for Invenio.

This module provides a class to represent an AIP and Metadata as expected by Invenio.

The format of the Package implements the 'Research Data Repository
Interoperability WG Final Recommendations' specification, which is a
subset of the BagIt specification. See
https://zenodo.org/records/2657354/files/Research%20Data%20Repository%20Interoperability.pdf
"""

import contextlib
import datetime
import hashlib
import io
import json
import logging
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import ClassVar

from PIL import Image

from gamslib import formatdetect, sip
from gamslib.datacite.models import DataCite

logger = logging.getLogger(__name__)

PROFILE_URL = (
    "https://raw.githubusercontent.com/RDAResearchDataRepository"
    "InteropWG/bagit-profiles/master/generic/0.1/profile.json"
)


@dataclass(frozen=True)
class DataFileInfo:
    """Metadata for one file stored under the AIP data directory."""

    path: PurePosixPath
    size: int

    def __fspath__(self) -> str:
        return str(self.path)


class BagInfo:
    """Class to represent the bag-info.txt file of a SIP or AIP.

    This class can be used to read and write the bag-info.txt file, which is
    required by the RDA bagit specification. It can also be used to extract
    information from the bag-info.txt file, such as the Payload-Oxum and
    Bag-Size values.
    """

    def __init__(self, bagit_info_content: str | None = None):
        """Initialize a BagInfo object from the content of a bag-info.txt file."""
        self.info = {}
        if not bagit_info_content:
            return
        for line in bagit_info_content.splitlines():
            if line.strip() and ":" in line:
                key, value = line.split(":", 1)
                self.info[key.strip()] = value.strip()

    def __iter__(self):
        """Iterate over the bag-info keys."""
        return iter(self.info)

    def __len__(self):
        """Return the number of bag-info entries."""
        return len(self.info)

    def __bool__(self):
        """Return False for empty bag-info metadata."""
        return bool(self.info)

    def __contains__(self, key):
        """Check whether a bag-info key exists."""
        return key in self.info

    def keys(self):
        """Return the bag-info keys."""
        return self.info.keys()

    def values(self):
        """Return the bag-info values."""
        return self.info.values()

    def items(self):
        """Return the bag-info entries."""
        return self.info.items()

    def get(self, key: str, default=None):
        """Get a value from the bag-info.txt file."""
        return self.info.get(key, default)

    def set(self, key: str, value: str):
        """Set a value in the bag-info.txt file."""
        self.info[key] = value

    def as_string(self) -> str:
        """Return the bag-info.txt content as a string."""
        return "\n".join(f"{key}: {value}" for key, value in self.info.items()) + "\n"


class InvenioAIP:
    """Represent an Archival Information Package (AIP) for our invenio instance.

    The InvenioAIP contains the metadata and content files of a GAMS object.

    The class is an abstraction over the underlying storage format, allowing users
    to add and retrieve files without worrying about whether the AIP is stored as
    a zip file or a directory, depending on the specified package_format, which
    currently is either "zip" or "dir", where `zip` is the default format.

    The AIP can be created from a SIP bag, and it can also be validated to ensure that
    all required files are present and that the DataCite metadata is valid.
    """

    ALLOWED_FORMATS: ClassVar[set[str]] = {"zip", "dir"}

    def __init__(
        self,
        pid: str,
        version: str,
        package_path: Path,  # location where the AIP recides on disk
        package_format: str,
        bag_info: BagInfo | None = None,  # optional bag-info.txt content
    ):
        """Initialize an InvenioAIP object.

        Args:
            pid: The persistent identifier of the GAMS object (the handle).
            package_path: The path where the InvenioAIP will be created.
            package_format: The format of the InvenioAIP, either "zip" or "dir". Default is "zip".
        """
        self.pid = pid
        self.version = version
        # TODO: validate the scheme and format of the pid? Currently is is validated
        # in the DataCite.from_sip() method, but maybe we should validate it here as well.
        if package_format.lower() not in self.ALLOWED_FORMATS:
            raise ValueError(
                f"Invalid format. Allowed formats are: {self.ALLOWED_FORMATS}"
            )
        self.package_format: str = package_format.lower()
        self.package_path: Path = self._clean_bag_path(package_path)
        self.datacite = None
        self.bag_info = BagInfo("") if bag_info is None else bag_info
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

    def add_content(self, content_path: str | Path, content_bytes: bytes):
        """Add a content file to the AIP."""
        self._add_file(Path("data") / content_path, content_bytes)

    def add_metadata(self, metadata_path: str | Path, metadata_bytes: bytes):
        """Add a metadata file to the AIP."""
        self._add_file(Path("metadata") / metadata_path, metadata_bytes)

    def get_content(self, content_path: str | Path) -> bytes:
        """Get a content file from the AIP."""
        return self._get_file(Path("data") / content_path)

    def get_metadata(self, metadata_path: str | Path) -> bytes:
        """Get a metadata file from the AIP."""
        return self._get_file(Path("metadata") / metadata_path)

    def _add_file(self, content_path: str | Path, content_bytes: bytes):
        """Add a file to the AIP using a relative path inside the archive."""
        archive_path = Path(content_path)
        if self.package_format == "zip":
            if self.zipfile is None:
                raise ValueError("Zip archive is closed.")
            archive_name = str(archive_path.as_posix())
            self.zipfile.writestr(archive_name, content_bytes)
        else:
            file_path = Path(self.package_path) / archive_path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with file_path.open("wb") as f:
                f.write(content_bytes)

    def _get_file(self, file_path: str | Path) -> bytes:
        """Read a file from the AIP using a relative archive path."""
        archive_path = Path(file_path)
        if self.package_format == "zip":
            if self.zipfile is None:
                raise ValueError("Zip archive is closed.")
            archive_name = str(archive_path.as_posix())
            with self.zipfile.open(archive_name, "r") as f:
                return f.read()
        else:
            file_path = Path(self.package_path) / archive_path
            with file_path.open("rb") as f:
                return f.read()

    def _insert_image_sizes(self):
        """Insert image size metadata for all image files in the AIP.

        This method reads all content files in the AIP, and if a file is an image,
        it will add the width and height metadata to the corresponding DataCite file entry.
        """
        if not self.datacite:
            raise ValueError(
                "DataCite metadata is not set. Run InvenioAPI_from_sip() first."
            )
        for aip_path, file_entry in self.datacite.files.entries.items():
            if "image" in file_entry.mimetype:
                img_data = self.get_content(self.package_path / aip_path)
                try:
                    img = Image.open(io.BytesIO(img_data))
                    file_entry.metadata["width"] = img.width
                    file_entry.metadata["height"] = img.height
                except Exception:  # pylint: disable=broad-except
                    # if we cannot open the image, we just skip the image metadata and continue
                    pass

    def set_datacite(self, datacite: DataCite):
        """Set the DataCite metadata for the AIP."""
        self.datacite = datacite
        self._insert_image_sizes()
        datacite_json = json.dumps(datacite.as_dict(), indent=4)
        self.add_metadata("datacite.json", datacite_json.encode("utf-8"))
        datacite_xml = datacite.as_xml_bytes()
        self.add_metadata("datacite.xml", datacite_xml)

    def get_invenio_datacite(self) -> dict:
        """Get the DataCite JSON as expected by Invenio."""
        if not self.datacite:
            raise ValueError(
                "DataCite metadata is not set. Run InvenioAPI_from_sip() first."
            )
        return self.datacite.as_invenio_dict()

    @property
    def payload_oxum(self) -> str:
        """Return the Payload-Oxum value for the AIP.

        The Payload-Oxum is a string of the form "<total_bytes>.<num_files>".
        It is used in the bag-info.txt file to indicate the total size and number of files
        in the payload (data) directory of the AIP.
        """
        num_of_files = 0
        total_size = 0
        for file_info in self.get_content_files():
            num_of_files += 1
            total_size += file_info.size
        return f"{total_size}.{num_of_files}"

    @property
    def bag_size(self) -> str:
        """Return the approximate size of the AIP in Megabytes.

        This is not the exact size of the AIP, but an approximate value
        as required by the RDA bagit specification.
        """
        total_size = sum(file_info.size for file_info in self.get_content_files())
        return f"{total_size / (1024 * 1024):.2f} MB"

    def write_bagit_files(self):
        """Write the metadata files as required by the RDA bagit format.

        This method writes the bagit.txt, bag-info.txt, manifest-*.txt and tagmanifest-*.txt files
        to the AIP. It should be called after all content and metadata files have been added.
        """
        self._write_bagit_txt()
        self._write_bag_info_txt()
        self._write_manifest_txt()
        self._write_tagmanifest_txt()

    def write_file_inventory(self):
        """Write the file inventory to the AIP.

        The file inventory is a JSON file that contains information about all content files
        in the AIP. We us this as there is this information would get lost when we convert
        the SIP to an InvenioAIP, as the DataCite metadata does not contain information
        about the files in the bag.
        """
        if not self.datacite:
            raise ValueError(
                "DataCite metadata is not set. Run InvenioAPI_from_sip() first."
            )
        file_inventory = {}
        for file_entry_key, file_entry in self.datacite.files.entries.items():
            # add image size metadata if the file is an image
            file_inventory[file_entry_key] = {
                "bucket_id": file_entry.bucket_id,
                "title": file_entry.metadata.get("title", ""),
                "description": file_entry.metadata.get("description", ""),
                "creator": file_entry.metadata.get("creator", ""),
                "rights": file_entry.metadata.get("rights", ""),
                "languages": [
                    lang.strip()
                    for lang in file_entry.metadata.get("languages", "").split(";")
                    if lang.strip()
                ],
                "size": file_entry.size,
                "checksum": file_entry.checksum,
                "mimetype": file_entry.mimetype,
                "puid": file_entry.metadata.get("puid", ""),
            }
            if "width" in file_entry.metadata and "height" in file_entry.metadata:
                file_inventory[file_entry_key].update(
                    {
                        "width": file_entry.metadata.get("width", ""),
                        "height": file_entry.metadata.get("height", ""),
                    }
                )
            # content directly created in the CMS lacks the puid, so we will try to add it here.
            if not file_inventory[file_entry_key].get("puid"):
                file_info = formatdetect.detect_format(
                    self.package_path / file_entry_key
                )
                if file_info:
                    file_inventory[file_entry_key]["puid"] = file_info.pronom_id
        self.add_metadata(
            "file-inventory.json", json.dumps(file_inventory, indent=4).encode("utf-8")
        )

    def _write_bagit_txt(self):
        """Write the bagit.txt file to the AIP."""
        bagit_txt = "BagIt-Version: 0.97\nTag-File-Character-Encoding: UTF-8\n"
        self._add_file(Path("bagit.txt"), bagit_txt.encode("utf-8"))

    def _write_bag_info_txt(self):
        """Write the bag-info.txt file to the AIP."""

        # construct a bew bagInfo object, partly based on the sip baginfo
        baginfo = BagInfo()
        baginfo.set("Bag-Software-Agent", "GAMS InvenioAIP")
        baginfo.set("BagIt-Profile-Identifier", PROFILE_URL)
        baginfo.set("Bagging-Date", datetime.datetime.now().strftime("%Y-%m-%d"))
        baginfo.set("Payload-Oxum", self.payload_oxum)
        baginfo.set("Bag-Size", self.bag_size)
        baginfo.set("External-Identifier", self.pid)

        # if sip does not have an External-Description, we use the title from the datacite metadata
        if self.bag_info.get("External-Description") is None:
            external_description = (
                self.datacite.metadata.titles[0].title.value
                if self.datacite and self.datacite.metadata.titles
                else ""
            )
        else:
            external_description = self.bag_info.get("External-Description")
        baginfo.set("External-Description", external_description)

        # set the source organization and contact email
        baginfo.set(
            "Source-Organization", self.bag_info.get("Source-Organization", "GAMS")
        )
        baginfo.set("Contact-Email", self.bag_info.get("Contact-Email"))

        # Add additional fields from the sip package
        for key, value in self.bag_info.items():
            if key not in baginfo:
                baginfo.set(key, value)

        # write the bag-info.txt file
        self._add_file(Path("bag-info.txt"), baginfo.as_string().encode("utf-8"))

    def _write_manifest_txt(self):
        """Write the manifest-sha256.txt file to the AIP."""
        data = []
        for file_info in self.get_content_files():
            content_bytes = self.get_content(file_info.path)
            hash_value = hashlib.sha256(content_bytes).hexdigest()
            full_path = Path("data") / file_info.path
            data.append(f"{hash_value}  {full_path.as_posix()}")
        manifest_content = "\n".join(data) + "\n"
        self._add_file(Path("manifest-sha256.txt"), manifest_content.encode("utf-8"))

    def _write_tagmanifest_txt(self):
        """Write the tagmanifest-sha256.txt file to the AIP."""
        data = []
        for file_info in self.get_metadata_files():
            content_bytes = self.get_metadata(file_info.path)
            hash_value = hashlib.sha256(content_bytes).hexdigest()
            full_path = Path("metadata") / file_info.path
            data.append(f"{hash_value}  {full_path.as_posix()}")
        manifest_content = "\n".join(data) + "\n"
        self._add_file(Path("tagmanifest-sha256.txt"), manifest_content.encode("utf-8"))

    def get_content_files(self) -> list[DataFileInfo]:
        """Return a list of all content files in the AIP."""
        return self._get_files("data")

    def get_metadata_files(self) -> list[DataFileInfo]:
        """Return a list of all metadata files in the AIP."""
        return self._get_files("metadata")

    def _get_files(self, root_dir: str | Path) -> list[DataFileInfo]:
        """Return all files stored under root_dir.

        Each result carries a path-like relative path and its byte size. The
        returned paths are normalized to POSIX form so the same abstraction works
        both for directory-backed AIPs and zip-backed AIPs.

        Args:
            root_dir: The root directory where to start collecting files. This is typically
                'data' for content files and 'metadata' for metadata files.

        """
        root_dir = Path(root_dir)
        if self.package_format == "zip":
            files: list[DataFileInfo] = []
            for info in sorted(self.zipfile.infolist(), key=lambda item: item.filename):
                if info.is_dir() or not info.filename.startswith(f"{root_dir}/"):
                    continue
                relative_path = PurePosixPath(info.filename).relative_to(f"{root_dir}")
                files.append(DataFileInfo(path=relative_path, size=info.file_size))
            return files

        data_root = Path(self.package_path) / root_dir
        if not data_root.exists():
            return []

        files = []
        for file_path in sorted(data_root.rglob("*")):
            if file_path.is_file():
                relative_path = PurePosixPath(*file_path.relative_to(data_root).parts)
                files.append(
                    DataFileInfo(path=relative_path, size=file_path.stat().st_size)
                )
        return files

    @classmethod
    def from_sip(
        cls,
        pid: str,
        version: str,
        sip_path: Path,
        aip_path: Path,
        aip_format: str = "zip",
    ) -> "InvenioAIP":
        """
        Create an InvenioAIP object from a SIP bag.

        Args:
            pid: The persistent identifier of the GAMS object (the handle).
            version: The version number of the resource. e.g. "1.0", "2.1", etc.
            sip_path: The path to the SIP bag (directory or zip file) to convert.
            aip_path: The path where the InvenioAIP will be created.
            aip_format: The format of the InvenioAIP, either "zip" or "dir".
                Default is "zip".

        :return: An InvenioAIP object.
        """
        sip_json = sip.commons.read_from_bag(sip_path, "data/metadata/sip.json")
        bag_info = BagInfo(sip.commons.read_from_bag(sip_path, "bag-info.txt"))
        aip = cls(pid, version, aip_path, aip_format, bag_info=bag_info)
        new_sip_content_files = []
        try:
            datacite = DataCite.from_sip(pid, sip_json)

            for dsid, content_file in datacite.files.entries.items():
                if content_file.get("archivalPolicy", "DEFAULT").upper() == "DEFAULT":
                    content = sip.commons.read_from_bag(
                        sip_path, content_file["bagpath"]
                    )
                    aip.add_content(content_file["bagpath"], content)
                    new_sip_content_files.append(content_file["bagpath"])
                else:
                    datacite.remove_content_file(dsid)
            sip_json["contentFiles"] = new_sip_content_files
            aip.add_metadata("sip.json", json.dumps(sip_json).encode("utf-8"))
            aip.write_bagit_files()
            return aip
        except Exception as e:
            aip.close()  # make sure to close the AIP if an error occurs during creation
            raise e
