"""Utility functions for the GAMS SIP package creation and validation.

Provides helpers for validating object directories, extracting IDs, calculating hashes,
counting files and bytes, and fetching JSON schemas for validation.

Features:
    - Validates object directory structure and required files.
    - Extracts and validates object and datastream IDs.
    - Calculates MD5, SHA512 hashes for files.
    - Counts files and bytes in a directory tree.

Usage:
    Use `validate_object_dir(object_path)` to check an object directory.
    Use `extract_id(path)` to extract and validate an object or datastream ID.
    Use `sha512hash(file)`, or `sha256hash(file)` for file checksums.
    Use `count_bytes(root_dir)` or `count_files(root_dir)` for directory statistics.
"""

from functools import lru_cache
import hashlib

import json
import logging

from pathlib import Path
import zipfile

import requests

from gamslib.sip import RESOURCE_PATH, BagValidationError

logger = logging.getLogger(__name__)

# These files might exist in a sip, but are not part of the sip.
FILES_TO_IGNORE = [
    ".DS_Store",
    "Thumbs.db",
]

def sha256hash(file: Path) -> str:
    """
    Calculate the SHA256 hash of a file.

    Args:
        file (Path): Path to the file.
    """
    return hashlib.sha256(file.read_bytes()).hexdigest()


def sha512hash(file: Path) -> str:
    """
    Calculate the SHA512 hash of a file.

    Args:
        file (Path): Path to the file.

    Returns:
        str: SHA512 hash as a hexadecimal string.
    """
    return hashlib.sha512(file.read_bytes()).hexdigest()


def count_bytes(root_dir: Path) -> int:
    """
    Count the number of bytes of all files below root_dir.

    Args:
        root_dir (Path): Directory to count bytes in.

    Returns:
        int: Total number of bytes in all files.
    """
    total_bytes = 0
    for file in root_dir.rglob("*"):
        if file.is_file():
            total_bytes += file.stat().st_size
    return total_bytes


def count_files(root_dir: Path) -> int:
    """
    Count the number of all files below root_dir.

    Args:
        root_dir (Path): Directory to count files in.

    Returns:
        int: Total number of files.
    """
    total_files = 0
    for file in root_dir.rglob("*"):
        if file.is_file():
            total_files += 1
    return total_files


def is_bag(bag_path: Path) -> bool:
    """Check if the given path points to a Bag.

    It does not check the validity of the Bag, only if the structure indicates
    that it looks like a Bag.

    bag_path can be either a directory or a file (zip).

    Args:
        bag_path (Path): The path to the directory to check.

    Returns:
        bool: True if the path points to a Bag, False otherwise.
    """
    expected_files = {
        "bagit.txt",
        "manifest-sha256.txt",
        "manifest-sha512.txt",
        "data/meta/sip.json",
    }
    try:
        for file in expected_files:
            read_from_bag(bag_path, file)
        return True
    except Exception:  # pylint: disable=broad-except
        logger.error("Path %s is missing expected Bag file: %s", bag_path, file)
        return False


def read_sip_schema_from_package(schema_uri: str) -> dict | None:
    """
    Read the SIP JSON schema from the package data.

    The schema file is located in the sip subpackage under the resources directory.

    Returns:
        dict: Parsed JSON schema.
    """
    data = None
    schema_filename = schema_uri.rsplit("/", maxsplit=1)[-1]
    local_schema_path = RESOURCE_PATH / schema_filename
    if local_schema_path.is_file():
        with local_schema_path.open() as f:
            data = json.load(f)
    return data


@lru_cache()
def fetch_json_schema(url: str) -> dict:
    """
    Fetch a JSON schema from a URL.

    Args:
        url (str): URL to fetch the JSON schema from.

    Returns:
        dict: Parsed JSON schema.

    Raises:
        BagValidationError: If the schema cannot be fetched or is not valid JSON.
    """
    # Try to load the schema from the package
    json_schema = read_sip_schema_from_package(url)
    if json_schema is not None:
        return json_schema
    # if package is not in the package, try to fetch it from the URL
    try:
        logger.debug("Fetching JSON schema from %s", url)
        response = requests.get(url, timeout=20)
        if not response.ok:
            raise BagValidationError(
                f"Failed to fetch JSON schema from '{url}': HTTP status code {response.status_code}"
            )
    except requests.RequestException as e:
        raise BagValidationError(
            f"Failed to fetch JSON schema from '{url}': {e}"
        ) from e

    try:
        return response.json()
    except (
        requests.JSONDecodeError,
        requests.exceptions.InvalidJSONError,
        TypeError,
    ) as e:
        raise BagValidationError(
            f"Schema referenced in 'sip.json' is not a valid JSON document: {e}"
        ) from e


def _read_file_fromzip(zip_file: str, member_path: str) -> bytes:
    """Return the content of a file from a zipped bag file.

    This is a utility function only used by read_from_bag() and should not be called directly.

    Args:
        zip_file (str): The path to the zipped bag file.
        member_path (str): The path to the member file within the zip archive.
    Returns:
        bytes: The content of the member file.
    Raises:
        ValueError: If the member file does not exist in the bag or the zipfile
            is not a valid zip file.
    """
    try:
        with zipfile.ZipFile(zip_file) as zf, zf.open(member_path, "r") as f:
            return f.read()
    except Exception as e:
        raise ValueError(f"{e}") from e


def _read_from_bag_dir(bag_path: Path, member_path: str) -> bytes:
    """Return the content of a file from a bag directory.

    This is a utility function only used by read_from_bag() and should not be called directly.

    Args:
        bag_path (Path): The path to the bag directory.
        member_path (str): The path to the member file within the bag directory.
    Returns:
        bytes: The content of the member file.
    Raises:
        ValueError: If the member file does not exist in the bag.
    """
    try:
        with open(f"{bag_path}/{member_path}", "rb") as f:
            return f.read()
    except FileNotFoundError as e:
        raise ValueError(f"Member file does not exist in the bag: {member_path}") from e


def read_from_bag(bag_path: Path | str, member_path: str) -> bytes:
    """Return the content of a file from a bag directory or zipped bag file.

    Args:
        bag_path (Path): The path to the bag directory or zipped bag file.
        member_path (str): The path to the member file within the bag.
    Returns:
        bytes: The content of the member file.
    Raises:
        ValueError: If somethin does wrong (missing fir/Dir, missing file in bag,
            invalid zip file, etc)
    """
    bag_path = Path(bag_path)
    if not bag_path.exists():
        raise ValueError(f"Bag path does not exist: {bag_path}")
    if bag_path.is_dir():
        return _read_from_bag_dir(bag_path, member_path)
    if bag_path.suffix == ".zip":
        return _read_file_fromzip(bag_path, member_path)
    else:
        raise ValueError(f"Bag path is not a directory or a zip file: {bag_path}")


def remove_non_bagit_files(bag_path: Path) -> None:
    """Remove non-BagIt files from a bag directory.

    This function removes files that are not part of the BagIt specification,
    such as .DS_Store and Thumbs.db files.

    Args:
        bag_path (Path): The path to the bag directory.
    """
    for file in bag_path.rglob("*"):
        if file.is_file() and file.name in FILES_TO_IGNORE:
            logger.debug("Removing non-BagIt file: %s", file)
            file.unlink()    

__all__ = [
    "count_bytes",
    "count_files",
    "fetch_json_schema",
    "is_bag",
    "read_from_bag",
    "remove_non_bagit_files",
    "sha256hash",
    "sha512hash",
]
