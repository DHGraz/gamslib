"""DataCite common element types.

Defines the common DataCite element types used in the DataCite model.
This module defines the common DataCite element types used in the DataCite model:

- AbstractDataCiteElement: The abstract base class for all DataCite elements.
- LocalizedString: A class representing a localized string with an optional language code.
- Date: A class representing a date with a required type and an optional date string.
- Title: A class representing a title with a required language code and an optional type.

It also defines some module-level constants:
- DATACITE_NS: The XML namespace for DataCite elements.
- XML_NS: The XML namespace for XML elements.
- XSI_NS: The XML namespace for XML Schema Instance elements.
- NSMAP: A dictionary mapping namespace prefixes to namespace URIs.
- DATACITE_SCHEMA_URL: The URL of the DataCite schema.

"""

from __future__ import annotations

import re
import warnings
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from langcodes import Language as LangCode
from lxml import etree as ET

DEFAULT_PUBLISHER = "GAMS - Geisteswissenschaftliches Asset Management System"

DATACITE_NS = "http://datacite.org/schema/kernel-4"
XML_NS = "http://www.w3.org/XML/1998/namespace"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"

NSMAP = {
    None: DATACITE_NS,
    "xsi": XSI_NS,
    "xml": XML_NS,
}

DATACITE_SCHEMA_URL = "https://schema.datacite.org/meta/kernel-4/metadata.xsd"


class AbstractDataCiteElement(ABC):
    """Abstract base class for DataCite elements."""

    @abstractmethod
    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation of the element as expected by the invenio API."""

    @abstractmethod
    def as_dict(self) -> dict:
        """Return a dictionary representation of the element as expected in DataCite JSON."""
        raise NotImplementedError("as_dict() is not implemented for this element.")

    @abstractmethod
    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the element."""
        raise NotImplementedError("as_xml() is not implemented for this element.")

    def normalize_whitespace(self, text: str | None) -> str | None:
        """Normalize whitespace in a string.

        Args:
            text (str): The input string.

        Returns:
            str: The input string with normalized whitespace.
        """
        if text is None:
            return None
        if isinstance(text, str):
            return re.sub(r"\s+", " ", text).strip()
        warning_msg = (
            f"Expected a string, but got {type(text).__name__}. "
            "Returning the input as is."
        )
        warnings.warn(warning_msg, UserWarning)
        return text


@dataclass
class LocalizedString(AbstractDataCiteElement):
    """A class representing a localized string with an optional language code.

    Args:
       lang (str): The language code of the string, e.g., "en" for English.
       value (str): The string value.
    """

    lang: str
    value: str

    def __post_init__(self):
        """Validate the LocalizedString object after initialization."""
        if self.lang is None:
            raise ValueError("lang must not be None.")
        if self.value is None:
            raise ValueError("value must not be None.")

        self.lang = self.lang.strip()
        self.value = self.normalize_whitespace(self.value)
        if not self.lang:
            raise ValueError("lang must not be empty.")
        if not self.value:
            raise ValueError("value must not be empty.")
        # validate the language code using langcodes
        try:
            LangCode.get(self.lang)
        except Exception as e:
            raise ValueError(f"Invalid language code: {self.lang}. Error: {e}") from e

    def as_invenio_dict(self) -> dict:
        """Return a DataCite like dictionary as expected by the Invenio RDM API.

        Returns:
            dict: A dictionary representation of the LocalizedString object as
                expected by the Invenio RDM API.
        """
        return {
            self.lang: self.value,
        }

    def as_dict(self) -> dict:
        """Return a dictionary representation in DataCite JSON format.

        Note: This method is not implemented for LocalizedString, because the DataCite JSON
        representation of a LocalizedString is context-dependent. Use the Object members
        (value and lang) directly to construct the DataCite JSON representation in the
        context of the parent object.

        Raises:
            NotImplementedError: This method is not implemented for LocalizedString,
                because the DataCite JSON representation of a LocalizedString is
                context-dependent. Use the Object members (value and lang) directly
                to construct the DataCite JSON representation in the context of the
                parent object.
        """
        raise NotImplementedError(
            "as_dict() is not implemented for LocalizedString, because the DataCite JSON "
            "representation of a LocalizedString is context-dependent. "
            "Use the Object members (value and lang) directly to construct the DataCite "
            "JSON representation in the context of the parent object."
        )

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the LocalizedString object.

        Note: This method is not implemented for LocalizedString, because the DataCite XML
        representation of a LocalizedString is context-dependent. Use the Object members
        (value and lang) directly to construct the DataCite XML representation in the
        context of the parent object.

        Raises:
            NotImplementedError: This method is not implemented for LocalizedString,
                because the DataCite XML representation of a LocalizedString is
                context-dependent. Use the Object members (value and lang) directly
                to construct the DataCite XML representation in the context of the
                parent object.
        """
        raise NotImplementedError(
            "as_xml() is not implemented for LocalizedString, because the DataCite XML "
            "representation of a LocalizedString is context-dependent. "
            "Use the Object members (value and lang) directly to construct the DataCite "
            "XML representation in the context of the parent object."
        )


@dataclass
class Date(AbstractDataCiteElement):
    """A class representing a date with a required type and an optional date string.

    Args:
        date (str): The date string, preferably in ISO 8601 format (YYYY-MM-DD).
        date_type (str): The type of the date (e.g., "Accepted", "Available", "Copyrighted", etc.).
        date_type_title (LocalizedString | None): An optional localized title for the date type.
                Will be derived from date_type if not provided.
        date_information (str | None): An optional description of the date.
    """

    date: str
    date_type: str
    # this is normaly derived from datetype, but we allow it to be set explicitly for flexibility
    date_type_title: LocalizedString | None = None
    date_information: str | None = None

    ALLOWED_DATE_TYPES: ClassVar[list[str]] = [
        "Accepted",
        "Available",
        "Copyrighted",
        "Collected",
        "Coverage",
        "Created",
        "Issued",
        "Submitted",
        "Updated",
        "Valid",
        "Withdrawn",
        "Other",
    ]

    def __post_init__(self):
        """Validate the Date object after initialization."""
        if self.date is None or not self.date.strip():
            raise ValueError("date must not be None or empty.")
        if self.date_type is None or not self.date_type.strip():
            raise ValueError("date_type must not be None or empty.")
        if self.date_type not in self.ALLOWED_DATE_TYPES:
            raise ValueError(f"date_type must be one of {self.ALLOWED_DATE_TYPES}.")

        if self.date_type_title is not None and not isinstance(
            self.date_type_title, LocalizedString
        ):
            raise ValueError("date_type_title must be a LocalizedString.")
        if self.date_type_title is None:
            # set a default date_type_title based on the date_type
            self.date_type_title = LocalizedString(lang="en", value=self.date_type)

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation of the Date object as expected by the invenio API.

        Returns:
            dict: A dictionary representation of the Date object as expected by the invenio API.
        """
        # invenio requires both the id and a title
        data = {
            "date": self.date,
            "type": {
                "id": self.date_type.lower(),
                "title": self.date_type_title.as_invenio_dict(),
            },
            "description": self.date_information,
        }
        # invenio expects the type title in lower case
        for key, value in data["type"]["title"].items():
            data["type"]["title"][key] = value.lower()
        return data

    def as_dict(self) -> dict:
        """Return a dictionary representation of the Date object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Date object as expected in DataCite JSON.
        """
        data = {
            "date": self.date,
            "dateType": self.date_type,
        }
        if self.date_information is not None:
            data["dateInformation"] = self.date_information
        return data

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Date object.

        Args:
            parent (ET.Element | None): The parent element to which the XML element
                will be added. If None, a new element will be created.

        Returns:
            ET.Element: An XML element (lxml) representing the Date object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}date", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}date")
        )
        el.set("dateType", self.date_type)
        # WHERE DOES THIS COME FROM? Maybe s shortcut with a different kind of date?
        # if self.date_type_title is not None:
        #     el.set(f"{{{XML_NS}}}lang", self.date_type_title.lang)
        if self.date_information is not None:
            # this seems a bit hassardious, as description can contain arbitrary text,
            # but it will do it for now
            el.set("dateInformation", self.date_information)
        el.text = self.date
        return el


@dataclass
class Title(AbstractDataCiteElement):
    """A class representing a title with a required language code and an optional type.

    Args:
        title (LocalizedString): The localized string representing the title.
        title_type (str | None): The type of the title.
            Allowed values are "AlternativeTitle", "Subtitle", "TranslatedTitle", and "Other".
    """

    title: LocalizedString
    title_type: str | None = None

    ALLOWED_TITLE_TYPES: ClassVar[list[str]] = [
        "AlternativeTitle",
        "Subtitle",
        "TranslatedTitle",
        "Other",
    ]

    def __post_init__(self):
        """Validate the Title object after initialization."""
        if not isinstance(self.title, LocalizedString):
            raise ValueError("title must be a LocalizedString.")
        if (
            self.title_type is not None
            and self.title_type not in self.ALLOWED_TITLE_TYPES
        ):
            raise ValueError(f"title_type must be one of {self.ALLOWED_TITLE_TYPES}.")

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation of the Title object as expected by the invenio API.


        Returns:
            dict: A dictionary representation of the Title object as expected by the invenio API.
        """
        return self.title.as_invenio_dict()

    def as_dict(self) -> dict:
        """Return a dictionary representation of the Title object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Title object as expected in DataCite JSON.
        """
        data = {
            "lang": self.title.lang,
            "title": self.title.value,
        }
        if self.title_type is not None:
            data["titleType"] = self.title_type
        return data

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Title object.

        Args:
            parent (ET.Element | None): The parent element to which the XML element will be added.
        Returns:
            ET.Element: An XML element (lxml) representing the Title object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}title", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}title", nsmap=NSMAP)
        )
        el.set(f"{{{XML_NS}}}lang", self.title.lang)
        if self.title_type is not None:
            el.set("titleType", self.title_type)
        el.text = self.title.value
        return el


__all__ = ["AbstractDataCiteElement", "Date", "LocalizedString", "Title"]
