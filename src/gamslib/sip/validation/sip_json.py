"""Validation functions for the sip.json file in GAMS Bagit directories.

This module provides functions to validate the `sip.json` file in a GAMS packaging context,
ensuring that it is present, valid, and conforms to its declared JSON schema.

Features:
    - Checks for existence and validity of sip.json.
    - Validates JSON structure and schema compliance.
    - Ensures the mainResource is listed in contentFiles.
    - Raises BagValidationError for any validation failures.

Usage:
    Call `validate_sip_json(bag_dir)` to validate the sip.json file in a Bagit directory.
"""

import json
from pathlib import Path
import re
import warnings

import jsonschema
from langcodes import Language
import referencing

from gamslib.sip import CURRENT_SIP_JSON_SCHEMA_URL as GAMS_SIP_SCHEMA_URL
from gamslib.sip.commons import fetch_json_schema

from .. import DEPRECATED_SIP_JSON_SCHEMA_URLS, BagValidationError

MAX_TAG_LENGTH = 50
MIN_TAG_LENGTH = 3


def validate_main_resource(data: dict) -> None:
    """
    Ensure the object main resource id is listed in the contentFiles.

    Args:
        data (dict): Parsed JSON data from sip.json.

    Raises:
        BagValidationError: If the mainResource is not listed in contentFiles.
    """
    mainresource = data.get("mainResource", "")
    known_ds_ids = [content_file["dsid"] for content_file in data["contentFiles"]]
    if mainresource and mainresource not in known_ds_ids:
        raise BagValidationError(
            f"mainResource '{data['mainResource']}' is not listed in contentFiles"
        )


def validate_tag(tag: str) -> None:
    """Validate a single tag value.

    Raises Value error for invalid tag.
    """
    stripped_tag = tag.strip()
    if not stripped_tag:
        raise ValueError(f"Tag '{tag}'must not be empty")
    m = re.match(r"^[a-zA-Z0-9\-._~]+$", stripped_tag)
    if not m:
        raise ValueError(
            f"Tag '{stripped_tag}' contains invalid characters: "
            "only letters, digits, and - . _ ~ are allowed"
        )
    if len(stripped_tag) > MAX_TAG_LENGTH:
        raise ValueError(
            f"Tag '{tag}' exceeds maximum length of {MAX_TAG_LENGTH} characters"
        )
    if len(stripped_tag) < MIN_TAG_LENGTH:
        raise ValueError(
            f"Tag '{tag}' is too short, minimum length is {MIN_TAG_LENGTH} characters"
        )


def is_allowed_schema_url(url: str) -> bool:
    """Check if the given URL is an allowed SIP JSON schema URL."""
    if url == GAMS_SIP_SCHEMA_URL:
        return True
    if url in DEPRECATED_SIP_JSON_SCHEMA_URLS:
        warnings.warn(
            f"Schema URL {url} is deprecated and should not be used for new SIPs"
        )
        return True
    return False


def validate_languages(languages: list) -> None:
    """
    Validate the languages field in the sip.json.

    Args:
        languages (list): List of language entries.

    Raises:
        BagValidationError: If any language entry is invalid.
    """
    for lang in languages:
        if not isinstance(lang, str):
            raise BagValidationError(f"Language entry '{lang}' is not a string")
        stripped_lang = lang.strip()
        try:
            if not Language.get(
                stripped_lang
            ).is_valid():  # This will raise ValueError if invalid
                raise BagValidationError(f"Invalid language entry '{stripped_lang}'")
        except Exception as e:
            raise BagValidationError(
                f"Invalid language entry '{stripped_lang}': {e}"
            ) from e


def validate_sip_json(bag_dir: Path) -> None:
    """
    Validate the sip.json file in a Bagit directory.

    Args:
        bag_dir (Path): Path to the Bagit directory.

    Raises:
        BagValidationError: If the sip.json file is missing, contains invalid JSON,
            is missing a $schema, fails schema validation, or has an invalid mainResource.

    Notes:
        - Checks for the existence of sip.json in data/meta.
        - Validates the JSON structure and schema compliance.
        - Ensures the mainResource is listed in contentFiles.
    """
    sip_json_file = bag_dir / "data" / "meta" / "sip.json"
    if not sip_json_file.is_file():
        raise BagValidationError(f"{bag_dir}: sip.json file does not exist")
    try:
        data = json.load(sip_json_file.open(encoding="utf-8", newline=""))
    except json.JSONDecodeError as e:
        raise BagValidationError(f"Invalid JSON in sip.json: {e}") from e

    if "$schema" not in data:
        raise BagValidationError(f"{bag_dir}: Missing '$schema' in sip.json")
    if not is_allowed_schema_url(data["$schema"]):
        raise BagValidationError(
            f"{bag_dir}: Unsupported JSON schema in sip.json: {data['$schema']}"
        )

    # schema = utils.fetch_json_schema(data["$schema"])
    schema = fetch_json_schema(data["$schema"])

    # do the real validation
    try:
        jsonschema.validate(data, schema)
        validate_main_resource(data)
    except jsonschema.ValidationError as e:
        raise BagValidationError(f"Invalid JSON in sip.json: {e}") from e
    except jsonschema.SchemaError as e:
        raise BagValidationError(
            f"{bag_dir}: The JSON Schema referenced in 'sip.json' is not valid: {e}"
        ) from e
    except referencing.exceptions.Unresolvable as e:
        raise BagValidationError(
            f"Failed to resolve a reference in the JSON Schema: {e}"
        ) from e

    # We found, that people seem to forget about delimiters in languages
    validate_languages(data.get("lang", []))
