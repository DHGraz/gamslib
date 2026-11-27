"""Factory layer for constructing DataCite records from SIP data."""

from __future__ import annotations

from typing import Any

from gamslib.datacite.models import (
    Access,
    DataCite,
    Files,
    Identifier,
    LocalizedString,
    Metadata,
    ResourceType,
    Title,
)

# pylint: disable=too-few-public-methods


class MetadataFactory:
    """Build a DataCite metadata object from a SIP payload."""

    @staticmethod
    def from_sip(persistent_identifier: str, sip_json: dict[str, Any]) -> Metadata:
        """Create the metadata section for a DataCite record from a SIP JSON dictionary."""
        title = sip_json.get("title", "").strip()
        metadata = Metadata(
            persistent_identifier=Identifier(persistent_identifier),
            resource_type_id=ResourceType("Dataset"),
            title=Title(LocalizedString(value=title, lang="eng")),
            descriptions=[],
        )

        description_value = (sip_json.get("description") or "").strip()
        if description_value:
            metadata.add_description(
                description_value,
                lang="eng",
                description_type="Other",
            )

        metadata.add_creators_from_sip_entry(sip_json.get("creator", ""))
        metadata.set_rights_from_sip_entry(sip_json.get("rights", ""))
        metadata.set_languages_from_sip_entry(sip_json.get("lang", ""))

        gams_id = sip_json.get("recid")
        if gams_id is not None:
            metadata.add_alternative_identifier(identifier=str(gams_id), scheme="other")

        return metadata


class DataCiteFactory:
    """Build a full DataCite record from a SIP payload."""

    @staticmethod
    def from_sip(persistent_identifier: str, sip_json: dict[str, Any]) -> DataCite:
        """Create a DataCite record from a SIP dictionary."""
        access = Access("public", "public")
        metadata = MetadataFactory.from_sip(persistent_identifier, sip_json)
        files = Files.from_sip(
            sip_json.get("contentFiles", []),
            main_resource_id=sip_json.get("mainResource"),
        )
        return DataCite(
            access=access,
            metadata=metadata,
            files=files,
            gams_id=sip_json.get("recid"),
        )


__all__ = ["DataCiteFactory", "MetadataFactory"]
