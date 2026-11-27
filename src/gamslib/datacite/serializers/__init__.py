"""Format-specific serializers for DataCite payloads.

The model layer remains format-agnostic; each serializer here knows how to emit
one concrete representation for a DataCite record or metadata object.
"""

from __future__ import annotations

from typing import Any

from lxml import etree as ET

from gamslib.datacite.models import DataCite, Metadata


# pylint: disable=too-few-public-methods
class MetadataJsonSerializer:
    """Serialize a metadata object to DataCite JSON-compatible payloads."""

    @staticmethod
    def serialize(metadata: Metadata) -> dict[str, Any]:
        """Serialize a metadata object to a JSON-compatible dictionary."""
        return metadata.as_dict()


class MetadataInvenioSerializer:
    """Serialize a metadata object to the Invenio RDM JSON shape."""

    @staticmethod
    def serialize(metadata: Metadata) -> dict[str, Any]:
        """Serialize a metadata object to the Invenio RDM JSON shape."""
        return metadata.as_invenio_dict()


class MetadataXmlSerializer:
    """Serialize a metadata object to DataCite XML."""

    @staticmethod
    def serialize(metadata: Metadata, parent: ET.Element | None = None) -> ET.Element:
        """Serialize a metadata object to an XML element."""
        return metadata.as_xml(parent)


class DataCiteJsonSerializer:
    """Serialize a DataCite record to the DataCite JSON schema."""

    @staticmethod
    def serialize(record: DataCite) -> dict[str, Any]:
        """Serialize a DataCite record to the DataCite JSON schema."""
        return record.as_dict()


class InvenioJsonSerializer:
    """Serialize a DataCite record to the Invenio RDM JSON schema."""

    @staticmethod
    def serialize(record: DataCite) -> dict[str, Any]:
        """Serialize a DataCite record to the Invenio RDM JSON schema."""
        return record.as_invenio_dict()


class DataCiteXmlSerializer:
    """Serialize a DataCite record to XML."""

    @staticmethod
    def serialize(record: DataCite, parent: ET.Element | None = None) -> ET.Element:
        """Serialize a DataCite record to an XML element."""
        return record.as_xml(parent)

    @staticmethod
    def serialize_bytes(record: DataCite) -> bytes:
        """Serialize a DataCite record to XML bytes."""
        return record.as_xml_bytes()

    @staticmethod
    def serialize_str(record: DataCite) -> str:
        """Serialize a DataCite record to an XML string."""
        return record.as_xml_str()


__all__ = [
    "DataCiteJsonSerializer",
    "DataCiteXmlSerializer",
    "InvenioJsonSerializer",
    "MetadataInvenioSerializer",
    "MetadataJsonSerializer",
    "MetadataXmlSerializer",
]
