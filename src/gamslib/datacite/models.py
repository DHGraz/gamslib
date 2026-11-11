"""
Models for creating, managing and validating DataCite record elements.

All classes here represent a subset of the DataCite metadata schema
(not fully covered, only the parts we need for GAMS), and are intended
to be used for creating and managing DataCite records in the context of GAMS.

Each class is derived from AbstractDataCiteElement, which defines the interface
for DataCite elements. So these methods are available for all elements:eprentation:

  - as_dict(): returns a DataCite JSON dictionary representation of the element.
  - as_xml(): returns an DataCite XML representation of the element.
  - as_invenio_dict(): returns a dictionary representation (lxml.etree.Element) of
    the element as expected by the invenio API.


The main class is DataCite, which represents a complete DataCite record and contains
all the necessary elements to create a valid DataCite record.

The preferred way to create a DataCite record is to use the from_sip() class method of the
DataCite class, which takes a SIP JSON dictionary as input and returns a DataCite object.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import datetime
import re
from typing import ClassVar

import pycountry
from langcodes import Language as LangCode

from lxml import etree as ET

DEFAULT_PUBLISHER = "GAMS - Geisteswissenschaftliches Asset Management System"

DATACITE_NS = "http://datacite.org/schema/kernel-4"
XML_NS = "http://www.w3.org/XML/1998/namespace"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"

# we need this for proper serialization of the XML
NSMAP = {
    None: DATACITE_NS,  # Default namespace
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
        self.value = self.value.strip()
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
            Parent (ET.Element | None): The parent element to which the XML element will be added.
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


@dataclass
class Affiliation(AbstractDataCiteElement):
    """A class representing an affiliation of a person or organization.

    Args:
        name (str | None): The name of the affiliation (e.g., "Institute for Advanced Study").
        identifier (str | None): The identifier of the affiliation
            (e.g., "https://ror.org/03efmqc40").
        identifier_scheme (str | None): The scheme of the identifier (e.g., "ROR").
        scheme_uri (str | None): The URI of the scheme (e.g., "https://ror.org/").
    """

    name: str | None = None  # "Institute for Advanced Study"
    identifier: str | None = None  # "https://ror.org/03efmqc40"
    identifier_scheme: str | None = None  # ROR
    scheme_uri: str | None = None  # "https://ror.org/"

    # affiliation_id: str | None = None

    ALLOWED_SCHEMES: ClassVar[dict[str, str]] = {
        "ROR": "https://ror.org/",
        "ISNI": "https://isni.org/",
    }

    def __post_init__(self):
        """Validate the Affiliation object after initialization."""
        # people may provide the affiliation_identifier_scheme in lowercase,
        # so we normalize it to uppercase
        if (
            self.identifier_scheme is not None
            and self.identifier_scheme.upper() in self.ALLOWED_SCHEMES
        ):
            self.identifier_scheme = self.identifier_scheme.upper()

        if self.identifier is None and self.name is None:
            raise ValueError("At least one of identifier or name must be provided.")

        # set missing values, if possible
        if self.identifier_scheme and not self.scheme_uri:
            self.scheme_uri = self.ALLOWED_SCHEMES.get(self.identifier_scheme)
        if self.scheme_uri and not self.identifier_scheme:
            for scheme, uri in self.ALLOWED_SCHEMES.items():
                if uri == self.scheme_uri:
                    self.identifier_scheme = scheme
                    break

        if self.identifier and not self.identifier_scheme:
            raise ValueError(
                "identifier_scheme must be provided if identifier is provided."
            )
        if (
            self.identifier_scheme
            and self.identifier_scheme not in self.ALLOWED_SCHEMES
        ):
            raise ValueError("identifier_scheme must be one of the allowed schemes.")

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation of the Affiliation object.

        Returns:
            dict: A dictionary representation of the Affiliation object.
        """
        return {
            "id": self.identifier,
            "name": self.name,
        }

    def as_dict(self) -> dict:
        """Return a dictionary as expected in DataCite JSON.

        Returns:
            dict: A dictionary as expected in DataCite JSON.
        """
        return {
            "affiliationIdentifier": self.identifier,
            "affiliationIdentifierScheme": self.identifier_scheme,
            "name": self.name,
            "schemeURI": self.scheme_uri,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Affiliation object.

        Args:
            parent (ET.Element | None): The parent element to which the XML element
                will be added. If None, a new element will be created.
        Returns:
            ET.Element: An XML element (lxml) representing the Affiliation object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}affiliation", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}affiliation", nsmap=NSMAP)
        )
        if self.identifier:
            el.set("affiliationIdentifier", self.identifier)
        if self.identifier_scheme:
            el.set("affiliationIdentifierScheme", self.identifier_scheme)
        if self.scheme_uri:
            el.set("schemeURI", self.scheme_uri)
        if self.name:
            el.text = self.name
        return el


@dataclass
class IdentifierScheme(AbstractDataCiteElement):
    """A class representing an identifier scheme.

    An identifier scheme is a controlled vocabulary that defines the type of an
    identifier (e.g., DOI, ORCID, ROR, etc.).

    Args:
        identifier (str): The identifier value (e.g., "10.1234/abcd").
        scheme (str): The scheme of the identifier (e.g., "DOI", "ORCID", "ROR", etc.).
    """

    identifier: str
    scheme: str = "other"

    ALLOWED_SCHEMES: ClassVar[dict[str, str]] = {
        "ark": "ARK",
        "arxiv": "arXiv",
        "ads": "Bibcode",
        "crossreffunderid": "Crossref Funder ID",
        "doi": "DOI",
        "ean13": "EAN13",
        "eissn": "EISSN",
        "grid": "GRID",
        "handle": "Handle",
        "igsn": "IGSN",
        "isbn": "ISBN",
        "isni": "ISNI",
        "issn": "ISSN",
        "istc": "ISTC",
        "lissn": "LISSN",
        "lsid": "LSID",
        "pmid": "PMID",
        "purl": "PURL",
        "upc": "UPC",
        "url": "URL",
        "urn": "URN",
        "w3id": "W3ID",
        "other": "Other",
    }

    def __post_init__(self):
        "Validate the IdentifierScheme object after initialization."
        scheme_lower = self.scheme.lower()
        for key, value in self.ALLOWED_SCHEMES.items():
            if scheme_lower == key.lower() or scheme_lower == value.lower():
                self.scheme = key.lower()
                break
        else:
            raise ValueError(
                f"Invalid scheme: {self.scheme}. "
                f"Must be one of {list(self.ALLOWED_SCHEMES.keys())}."
            )

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation as expected by the invenio API.

        Returns:
            dict: A dictionary representation of the IdentifierScheme object
                as expected by the invenio API.
        """
        return {
            "identifier": self.identifier,
            "scheme": self.scheme,
        }

    def as_dict(self) -> dict:
        """Return a dictionary representation as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the IdentifierScheme object
                as expected in DataCite JSON.
        """
        return {
            self.scheme: self.identifier,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the IdentifierScheme object.

        Args:
            parent (ET.Element | None): The parent element to which the XML element will be added
                If None, a new element will be created.

        Returns:
            ET.Element: An XML element (lxml) representing the IdentifierScheme object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}identifier", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}identifier", nsmap=NSMAP)
        )
        el.set("identifierType", self.scheme)
        el.text = self.identifier
        return el


@dataclass
class Funder(AbstractDataCiteElement):
    """A class representing a funder.

    A funder can be identified by an identifier (e.g., a ROR ID) and/or by a name.
    At least one of these (name or identifier) must be provided.
    If an identifier is provided, a identifier_type must also be provided to
    indicate the type of the identifier (e.g., "ror").

    Args:
        name (str | None): The name of the funder (e.g., "National Science Foundation").
        identifier (str | None): The identifier of the funder (e.g., "https://ror.org/03efmqc40").
        identifier_type (str | None): The type of the identifier (e.g., "ROR", "ISNI", etc.).
            Must be provided if identifier is provided. Allowed values are
            "Crossref Funder ID", "GRID", "ISNI", "ROR", and "Other".
    """

    name: str | None = None
    identifier: str | None = None
    identifier_type: str | None = None

    ALLOWED_ID_TYPES: ClassVar[list[str]] = [
        "Crossref Funder ID",
        "GRID",
        "ISNI",
        "ROR",
        "Other",
    ]

    @classmethod
    def normalize_identifier_type(cls, identifier_type: str) -> str:
        """Fix the identifier_type to match the allowed types.

        Args:
            identifier_type (str): The identifier type to fix.

        Returns:
            str: The fixed identifier type.
        """
        if "crossref" in identifier_type.lower():
            return "Crossref Funder ID"
        if "grid" in identifier_type.lower():
            return "GRID"
        if "isni" in identifier_type.lower():
            return "ISNI"
        if "ror" in identifier_type.lower():
            return "ROR"
        return "other"

    def __post_init__(self):
        "Validate the Funder object after initialization."
        if not self.identifier and not self.name:
            raise ValueError("At least one of id or name must be provided.")
        if self.identifier:
            if not self.identifier_type:
                raise ValueError(
                    "identifier_type must be provided if identifier is provided."
                )
            id_type = self.normalize_identifier_type(self.identifier_type)
            if id_type not in self.ALLOWED_ID_TYPES:
                raise ValueError(
                    f"Invalid identifier_type: {self.identifier_type}. "
                    f"Must be one of {self.ALLOWED_ID_TYPES}."
                )
            self.identifier_type = id_type

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation s expected by the invenio API.

        Returns:
            dict: A dictionary representation of the Funder object as expected by the invenio API.
        """
        data = {
            "name": self.name,
            "id": self.identifier,
        }
        return data

    def as_dict(self) -> dict:
        """Return a dictionary representation as expected in DataCite JSON.

        As the funder is not a entity in DataCite JSON, but part of the FundingReference object,
        this method is not implemented.

        Raises:
            NotImplementedError: This method is not implemented for Funder.
            Use Funding instead which will include the funder information.
        """
        raise NotImplementedError(
            "as_dict() is not implemented for Funder. "
            "Use Funding instead which will include the funder information."
        )

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Funder object.

        As the funder is not a entity in DataCite JSON, but part of the Funding object,
        this method is not implemented.

        Raises:
            NotImplementedError: This method is not implemented for Funder.
                Use FundingReference instead which will include the funder information.
        """
        raise NotImplementedError(
            "as_xml() is not implemented for Funder. "
            "Use FundingReference instead which will include the funder information."
        )


@dataclass
class Award(AbstractDataCiteElement):
    """A class representing an award.

    An award can be identified by an id from a controlled vocabulary, or by a title and number.

    Args:
        id (str | None): The award id from the controlled vocabulary.
            Something like `00k4n6c32::246686`
        title (LocalizedString | None): The localized title of the award.
        number (str | None): The code assigned by the funder to a sponsored award (grant).
            Something like `EP-123456`
        identifiers (list[IdentifierScheme]): A list of identifiers for the award.
    """

    id: str | None = None  # the award id from the cotrolled vocabulary
    title: LocalizedString | None = None  # The localized title of the award
    number: str | None = (
        None  # The code assigned by the funder to a sponsored award (grant).
    )
    identifiers: list[IdentifierScheme] = field(
        default_factory=list
    )  # identifiers for the award

    def __post_init__(self):
        "Validate the Award object after initialization."
        # either id must be providesd, or both title and number must be provided
        if self.title is not None and not isinstance(self.title, LocalizedString):
            raise ValueError("title must be a LocalizedString.")
        if self.number is not None and not isinstance(self.number, str):
            raise ValueError("number must be a string.")
        if self.id is None and (self.title is None or self.number is None):
            raise ValueError("At least one of id or title and number must be provided.")

        # TODO: More validation:
        # The award subfield is intended to be either linked to a customizable vocabulary
        # sourced from the OpenAIRE grant database, or specified explicitly to allow
        # linking to grants not provided by the grant database.

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation of the Award object.

        Returns:
            dict: A dictionary representation of the Award object.
        """
        data = {
            "id": self.id,
            "title": self.title.as_invenio_dict() if self.title else None,
            "number": self.number,
            "identifiers": [
                identifier.as_invenio_dict() for identifier in self.identifiers
            ],
        }
        return data

    def as_dict(self) -> dict:
        """
        Returns:
            dict: A dictionary representation of the Award object as expected in DataCite JSON.
        """
        raise NotImplementedError(
            "as_dict() is not implemented for Award. "
            "Use Funding instead which will include the award information."
        )

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Award object."""
        raise NotImplementedError(
            "as_xml() is not implemented for Award. "
            "Use Funding instead which will include the award information."
        )


@dataclass
class Funding(AbstractDataCiteElement):
    """A class representing a funding reference.

    Args:
        funder (Funder): The funder of the research.
        award (Award | None): The award associated with the funding, if any.
    """

    funder: Funder
    award: Award | None = None

    # TODO: Add validation
    # The funder subfield is intended to be linked to a customizable vocabulary
    # from Open Funder Registry or ROR.

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the Funding object in Invenio RDM format.
        """
        data = {
            "funder": self.funder.as_invenio_dict(),
            "award": self.award.as_invenio_dict() if self.award else None,
        }
        return data

    def as_dict(self) -> dict:
        """Return a dictionary representation of the Funding object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Funding object as expected in DataCite JSON.
        """
        data = {
            "awardTitle": self.award.title.value if self.award else None,
            "awardNumber": self.award.number if self.award else None,
            "funderName": self.funder.name,
            "funderIdentifier": self.funder.identifier,
            "funderIdentifierType": self.funder.identifier_type,
        }
        if self.award and self.award.identifiers:
            data["awardUri"] = self.award.identifiers[0].identifier
        return data

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Funding object.

        Args:
            parent (ET.Element | None): The parent element to which the XML element
                will be added. If None, a new element will be created.

        Returns:
            ET.Element: An XML element representing the Funding object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}fundingReference", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(
                parent, f"{{{DATACITE_NS}}}fundingReference", nsmap=NSMAP
            )
        )
        funder_el = ET.SubElement(el, f"{{{DATACITE_NS}}}funderName")
        funder_el.text = self.funder.name
        funder_id_el = ET.SubElement(el, f"{{{DATACITE_NS}}}funderIdentifier")
        funder_id_el.set("funderIdentifierType", self.funder.identifier_type)
        funder_id_el.text = self.funder.identifier
        award_number_el = ET.SubElement(el, f"{{{DATACITE_NS}}}awardNumber")
        if self.award and self.award.identifiers:
            award_number_el.set("awardURI", self.award.identifiers[0].identifier)
        award_number_el.text = self.award.number if self.award else None
        award_title_el = ET.SubElement(el, f"{{{DATACITE_NS}}}awardTitle")
        award_title_el.text = self.award.title.value if self.award else None
        return el


@dataclass
class NameIdentifier:
    """A class representing a name identifier for a person or organization.

    Args:
        identifier (str): The identifier value (e.g., "https://orcid.org/0000-0002-1825-0097").
        identifier_scheme (str): The scheme of the identifier (e.g., "ORCID", "GND", "ISNI", "ROR").
        scheme_uri (str | None): The URI of the scheme (e.g., "https://orcid.org/").
            Optional, but recommended for clarity.
    """

    identifier: str
    identifier_scheme: str
    scheme_uri: str | None = None

    ALLOWED_SCHEMES: ClassVar[dict[str, str]] = {
        "ORCID": "https://orcid.org/",
        "GND": "https://d-nb.info/gnd/",
        "ISNI": "https://isni.org/",
        "ROR": "https://ror.org/",
        # "GRID": "https://www.grid.ac/"
    }

    def __post_init__(self):
        "Validate the NameIdentifier object after initialization."
        if self.identifier_scheme.upper() in self.ALLOWED_SCHEMES:
            self.identifier_scheme = self.identifier_scheme.upper()
        # we need a normalized scheme_uri
        if self.scheme_uri is not None and self.scheme_uri[-1] != "/":
            self.scheme_uri = self.scheme_uri + "/"
        if self.identifier_scheme not in self.ALLOWED_SCHEMES:
            raise ValueError(
                f"Invalid identifier_scheme: {self.identifier_scheme}. "
                f"Must be one of {list(self.ALLOWED_SCHEMES.keys())}."
            )
        if self.identifier_scheme and self.scheme_uri is None:
            self.scheme_uri = self.ALLOWED_SCHEMES[self.identifier_scheme]
        if self.scheme_uri not in self.ALLOWED_SCHEMES.values():
            raise ValueError(
                f"Invalid scheme_uri: {self.scheme_uri}. "
                f"Must be one of {list(self.ALLOWED_SCHEMES.values())}."
            )

    def as_invenio_dict(self) -> dict:
        """Return a dictionary representation of the NameIdentifier object for Invenio.

        Returns:
            dict: A dictionary representation of the NameIdentifier object.
        """
        return {
            "identifier": self.identifier,
            "scheme": self.identifier_scheme,
        }

    def as_dict(self) -> dict:
        """Return a dictionary representation of the NameIdentifier object.

        This is the JSON-like format as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the NameIdentifier object
                  as expected in DataCite JSON.
        """
        return {
            "nameIdentifier": self.identifier,
            "nameIdentifierScheme": self.identifier_scheme,
            "schemeURI": self.scheme_uri,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the NameIdentifier object.

        Args:
            parent (ET.Element | None): An optional parent XML element to
                which the NameIdentifier element will be added.
        Returns:
            ET.Element: An XML element representing the NameIdentifier object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}nameIdentifier", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}nameIdentifier", nsmap=NSMAP)
        )
        el.set("nameIdentifierScheme", self.identifier_scheme)
        if self.scheme_uri:
            el.set("schemeURI", self.scheme_uri)
        el.text = self.identifier
        return el


@dataclass
class PersonOrOrg(AbstractDataCiteElement):
    """A person or an organization.

    Args:
        entity_type (str | None): The type of the entity, either "Personal" or "Organizational".
        name (str | None): The name of the person or organization.
            For a person, this is usually the full name in "Family, Given" format.
        given_name (str | None): The given name of the person.
        family_name (str | None): The family name of the person.
        name_identifiers (list[NameIdentifier]): A list of name identifiers for the
            person or organization. Eg. An ORCID entry
    """

    entity_type: str | None = None
    name: str | None = None
    given_name: str | None = None
    family_name: str | None = None
    name_identifiers: list[NameIdentifier] = field(default_factory=list)

    PERSONAL_ALLOWED: ClassVar[tuple[str]] = ("ORCID", "GND", "ISNI", "ROR", "GRID")
    ORGANIZATIONAL_ALLOWED: ClassVar[tuple[str]] = ("ROR", "ISNI", "GRID")
    ORG_MARKERS: ClassVar[tuple[str]] = (
        "university",
        "universität",
        "institute",
        "institut",
        "projekt",
        "project",
        "center",
        "zentrum",
        "foundation",
        "stiftung",
        "museum",
        "library",
        "bibliothek",
        "department",
    )

    def __post_init__(self):
        "Validate the PersonOrOrg object after initialization."
        self.entity_type = self.entity_type.capitalize() if self.entity_type else None
        if self.entity_type not in ["Personal", "Organizational"]:
            raise ValueError(
                f"Invalid entity_type: {self.entity_type}. Must be 'Personal' or 'Organizational'."
            )
        if self.entity_type == "Personal":
            if not self.given_name or not self.family_name:
                raise ValueError(
                    "'Personal' type must have given_name and family_name."
                )
            if self.name is None:
                self.name = f"{self.family_name}, {self.given_name}"
        else:
            if not self.name:
                raise ValueError("'Organizational' type must have name.")
            if self.given_name or self.family_name:
                raise ValueError(
                    "'Organizational' type must not have given_name or family_name."
                )

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation object as expected by the invenio API.

        Returns:
            dict: A dictionary representation of the PersonOrOrg object.
        """
        data = {
            # for some reason in the datacite examples this is lower case
            "type": self.entity_type.lower(),
            "given_name": self.given_name,
            "family_name": self.family_name,
            "name": self.name,
            "identifiers": [],
        }
        for identifier in self.name_identifiers:
            data["identifiers"].append(identifier.as_invenio_dict())
        return data

    def as_dict(self) -> dict:
        """Return a dictionary representation as expected for DataCite JSON.

        This method is not implemented for PersonOrOrg, as it depends on the context
            of the parent element
        (e.g., Creator, Contributor) in which it is used. Use the parent elements'
            as_dict method instead.

        Raises:
            NotImplementedError: If the method is not implemented.
        """
        raise NotImplementedError(
            "as_dict() is not implemented for PersonOrOrg. "
            "Use the parent elements (e.g., Creator) as_dict method instead."
        )

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the PersonOrOrg object.

        This method is not implemented for PersonOrOrg, as it depends on the
            context of the parent element
        (e.g., Creator, Contributor) in which it is used. Use the parent elements'
            as_xml method instead.

        Raises:
            NotImplementedError: If the method is not implemented.
        """
        raise NotImplementedError(
            "as_xml() is not implemented for PersonOrOrg. "
            "Use the parent elements (e.g., Creator) as_xml method instead."
        )

    def add_identifier(
        self,
        identifier_scheme: str,
        identifier_value: str,
        scheme_uri: str | None = None,
    ):
        """Add a Name Identifier to the PersonOrOrg object.

        Args:
            identifier_type (str): The type of the identifier (e.g., "ORCID", "GND", "ROR").
            identifier_value (str): The value of the identifier.
        Raises:
            ValueError: If the identifier type is not allowed for the entity type.
        """
        if (
            self.entity_type == "personal"
            and identifier_scheme not in self.PERSONAL_ALLOWED
        ):
            raise ValueError(
                f"Invalid identifier type for personal: {identifier_scheme}. "
                f"Must be one of {self.PERSONAL_ALLOWED} ."
            )
        if (
            self.entity_type == "organizational"
            and identifier_scheme not in self.ORGANIZATIONAL_ALLOWED
        ):
            raise ValueError(
                f"Invalid identifier type for organizational: {identifier_scheme}. "
                f"Must be one of {self.ORGANIZATIONAL_ALLOWED} ."
            )
        self.name_identifiers.append(
            NameIdentifier(
                identifier_scheme=identifier_scheme,
                identifier=identifier_value,
                scheme_uri=scheme_uri,
            )
        )

    @classmethod
    def looks_like_a_person_name(cls, name: str) -> bool:
        "Return True if the name looks like a personal name, False otherwise."
        if not name or not name.strip():
            return False

        s = name.strip()
        if any(marker in s.lower() for marker in cls.ORG_MARKERS):
            return False

        if "," in s:
            return True

        parts = s.split()
        return len(parts) >= 2 and all(  # noqa: PLR2004
            part.isalpha() or part.replace("-", "").isalpha() for part in parts
        )

    @classmethod
    def split_person_name(cls, name: str) -> tuple[str, str]:
        "Split a name string into given_name and family_name."
        s = name.strip()

        if "," in s:
            family, given = s.split(",", 1)
            return given.strip(), family.strip()

        parts = s.split()
        if len(parts) >= 2:  # noqa: PLR2004
            return parts[0].strip(), " ".join(parts[1:]).strip()

        raise ValueError(
            f"Cannot split name: {name}. Expected a personal name like 'Doe, John' or 'John Doe'."
        )

    @classmethod
    def from_name(cls, name: str):
        """Create a PersonOrOrg object from a name string as contained in the SIP.

        Args:
            name (str): The name string to parse. Typicall something like
                "Doe, John (ORCID: 0000-0001-2345-6789; GND: 123456789)" or
                "My Organization".
        """
        identifiers = []
        # split name into name part and identifier part
        m = re.match(r"^(.*?)(?:\s*\((.*)\))?$", name)
        if m:
            name_part, identifier_part = m.groups()
            if identifier_part:
                for part in identifier_part.split(";"):
                    stripped_part = part.strip()
                    if ":" in stripped_part:
                        identifier_type, identifier_value = stripped_part.split(":", 1)
                        identifiers.append(
                            (identifier_type.strip(), identifier_value.strip())
                        )
        else:
            name_part = name.strip()
        if cls.looks_like_a_person_name(name_part):
            given_name, family_name = cls.split_person_name(name_part)
            retval = cls(
                entity_type="personal",
                given_name=given_name.strip(),
                family_name=family_name.strip(),
                name=name_part,
            )
        else:
            retval = cls(entity_type="organizational", name=name_part)
        for identifier_type, identifier_value in identifiers:
            retval.add_identifier(identifier_type, identifier_value)
        return retval


@dataclass
class Creator(AbstractDataCiteElement):
    """A class representing a creator.

    Args:
        person_or_org (PersonOrOrg): The person or organization that is the creator.
        role (str | None): The role of the creator (e.g., "Author", "Editor"). Optional.
        affiliations (list[Affiliation]): A list of affiliations for the creator. Optional.
        name_identifiers (list[IdentifierScheme]): A list of name identifiers for
            the creator. Optional.
    """

    person_or_org: PersonOrOrg
    role: str | None = None
    affiliations: list[Affiliation] = field(default_factory=list)
    name_identifiers: list[IdentifierScheme] = field(default_factory=list)

    def add_affiliation(self, affiliation: Affiliation):
        "Add an affiliation to the Creator object."
        self.affiliations.append(affiliation)

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Creator object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the Creator object in Invenio RDM format.
        """
        data = {
            "person_or_org": self.person_or_org.as_invenio_dict(),
            "role": self.role,
            "affiliations": [],
        }
        for affiliation in self.affiliations:
            data["affiliations"].append(affiliation.as_invenio_dict())
        return data

    def as_dict(self) -> dict:
        """Return a dictionary representation of the Creator object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Creator object as expected in DataCite JSON.
        """
        data = {
            "name": self.person_or_org.name,
            "nameType": self.person_or_org.entity_type,
            "affiliation": [],
            "nameIdentifiers": [],
        }
        if self.person_or_org.entity_type == "Personal":
            data["givenName"] = self.person_or_org.given_name
            data["familyName"] = self.person_or_org.family_name
        for affiliation in self.affiliations:
            data["affiliation"].append(affiliation.as_dict())
        for name_identifier in self.person_or_org.name_identifiers:
            data["nameIdentifiers"].append(name_identifier.as_dict())
        return data

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Creator object.

        Args:
            parent (ET.Element | None): The parent XML element to which the
                creator will be added. If None, a new element will be created.

        Returns:
            ET.Element: An XML element representing the Creator object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}creator", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}creator", nsmap=NSMAP)
        )
        creator_name_el = ET.SubElement(el, f"{{{DATACITE_NS}}}creatorName")
        creator_name_el.set("nameType", self.person_or_org.entity_type)
        creator_name_el.text = self.person_or_org.name
        if self.person_or_org.entity_type == "Personal":
            given_name_el = ET.SubElement(el, f"{{{DATACITE_NS}}}givenName")
            given_name_el.text = self.person_or_org.given_name
            family_name_el = ET.SubElement(el, f"{{{DATACITE_NS}}}familyName")
            family_name_el.text = self.person_or_org.family_name
        if self.affiliations:
            self.affiliations[0].as_xml(el)
        return el

    @classmethod
    def from_sip_entry(cls, sip_creator: str):
        """Create a Creator object from a SIP creator entry.

        Args:
            sip_creator (str): The SIP creator entry, which can be something like
            "John Doe", "Doe, John (ORCID: 0000-0001-2345-6789; GND: 123456789)" or
            "Example University".
        """
        person_or_org = PersonOrOrg.from_name(sip_creator)
        # currently we have no way to set a role in sip.json
        role = None
        # currently we have no way to set affiliations in sip.json
        affiliations = []
        creator = cls(person_or_org=person_or_org, role=role)
        for affiliation in affiliations:
            affiliation_obj = Affiliation(
                name=affiliation.get("name", ""),
                identifier=affiliation.get("affiliationIdentifier", ""),
                identifier_scheme=affiliation.get("affiliationIdentifierScheme", ""),
                scheme_uri=affiliation.get("schemeURI", ""),
            )
            creator.add_affiliation(affiliation_obj)
        return creator


@dataclass
class Rights(AbstractDataCiteElement):
    """A class representing rights information.

    Args:
        rights_id (str | None): The identifier for the rights (e.g., "CC-BY-4.0").
            Optional if title or description is provided.
        title (LocalizedString | None): The localized title of the rights.
            Optional if rights_id or description is provided.
        description (LocalizedString | None): The localized description of the rights.
            Optional if rights_id or title is provided.
        link (str | None): A link to the rights information
            (e.g., "https://creativecommons.org/licenses/by/4.0/"). Optional.
    """

    rights_id: str | None = None
    title: LocalizedString | None = None
    description: LocalizedString | None = None
    link: str | None = None

    def __post_init__(self):
        "Validate the Rights object after initialization."
        if (
            not self.rights_id
            and not self.title
            and not self.description
            and not self.link
        ):
            raise ValueError(
                "At least one of rights_id, title, description, or link must be provided."
            )
        if self.title is not None and not isinstance(self.title, LocalizedString):
            raise ValueError("title must be a LocalizedString.")
        if self.description is not None and not isinstance(
            self.description, LocalizedString
        ):
            raise ValueError("description must be a LocalizedString.")

        if self.title is None:
            self._guess_title()

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Rights object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the Rights object in Invenio RDM format.
        """
        data = {
            "id": self.rights_id,
            "title": {self.title.lang: self.title.value} if self.title else None,
            "description": {self.description.lang: self.description.value}
            if self.description
            else None,
            "link": self.link,
        }
        return data

    def as_dict(self) -> dict:
        """Get a dictionary representation of the Rights object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Rights object as expected in DataCite JSON.
        """
        data = {
            "rights": self.title.value if self.title else None,
            "rightsUri": self.link,
            "rightsIdentifier": self.rights_id,
            "lang": self.title.lang if self.title else None,
        }
        return data

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Rights object.

        Args:
            parent (ET.Element | None): The parent XML element to which
                the rights will be added. If None, a new element will be created.

        Returns:
            ET.Element: An XML element representing the Rights object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}rights", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}rights", nsmap=NSMAP)
        )
        if self.title:
            el.set(f"{{{XML_NS}}}lang", self.title.lang)
            el.text = self.title.value
        if self.rights_id:
            el.set("rightsIdentifier", self.rights_id)

        if self.link:
            el.set("rightsURI", self.link)
        return el

    @classmethod
    def from_sip_entry(cls, sip_rights: str):
        """Create a Rights object from a SIP rights entry.

        Args:
            sip_rights (str): The SIP rights entry, which can be something like
            "CC-BY-4.0" or "https://creativecommons.org/licenses/by/4.0/".
        """
        m = re.match(r"^(.*?)\((.*)\)$", sip_rights)
        if m:
            rights_id, link = m.groups()
            return cls(rights_id=rights_id.strip(), link=link.strip())
        return cls(rights_id=sip_rights.strip())

    def _guess_title(self):
        """Guess the title of the rights from the rights_id or link."""
        match self.rights_id:
            case "CC-BY-4.0":
                self.title = LocalizedString(
                    lang="en",
                    value="Creative Commons Attribution 4.0 International License",
                )
            case "CC-BY-SA-4.0":
                self.title = LocalizedString(
                    lang="en",
                    value="Creative Commons Attribution-ShareAlike 4.0 International License",
                )
            case "CC-BY-NC-4.0":
                self.title = LocalizedString(
                    lang="en",
                    value="Creative Commons Attribution-NonCommercial 4.0 International License",
                )
            case "CC-BY-ND-4.0":
                self.title = LocalizedString(
                    lang="en",
                    value="Creative Commons Attribution-NoDerivatives 4.0 International License",
                )
            case "CC-BY-NC-SA-4.0":
                self.title = LocalizedString(
                    lang="en",
                    value=(
                        "Creative Commons Attribution-NonCommercial-ShareAlike 4.0 "
                        "International License"
                    ),
                )
            case "CC-BY-NC-ND-4.0":
                self.title = LocalizedString(
                    lang="en",
                    value=(
                        "Creative Commons Attribution-NonCommercial-NoDerivatives "
                        "4.0 International License"
                    ),
                )
            case "CC0-1.0":
                self.title = LocalizedString(
                    lang="en",
                    value="Creative Commons CC0 1.0 Universal Public Domain Dedication",
                )
            case _:
                if self.rights_id:
                    self.title = LocalizedString(lang="en", value=self.rights_id)
                elif self.link:
                    self.title = LocalizedString(lang="en", value=self.link)
                else:
                    self.title = LocalizedString(lang="en", value="Unknown Rights")


@dataclass
class Subject(AbstractDataCiteElement):
    """A class representing a subject.

    Args:
        subject_id (str | None): The identifier for the subject. typically an URI or a
            controlled vocabulary term. Optional. Either subject_id or subject must be provided.
        subject (str | None): The subject term. Optional. Either subject_id or subject
            must be provided.
        subject_scheme (str | None): The name of the subject scheme or classification
            code or authority if one is used. Optional.
        scheme_uri (str | None): The URI of the subject scheme. Optional.
        classification_code (str | None): The classification code used for the subject
            term in the subject scheme. Optional.
        lang (str | None): The language of the subject term, if applicable. This is typically
            a BCP 47 language code. Optional.
    """

    # Subject is optional. Invenio only supports subject_id and/or subject.
    # DataCite additionally supports subjectScheme, schemeURI, classificationCode, and valueURI,
    # this is why I've included them here, even if i doubt they will be used in practice.

    # The identifier for the subject. typically an URI or a controlled vocabulary term.
    subject_id: str | None = None
    subject: str | None = None
    # The name of the subject scheme or classification code or authority if one is used.
    # something like Library of Congress Subject Headings (LCSH)
    subject_scheme: str | None = None
    # Something like  https://id.loc.gov/authorities/subjects.html
    scheme_uri: str | None = None
    # The classification code used for the subject term in the subject scheme.
    classification_code: str | None = None
    # The language of the subject term, if applicable. This is typically a BCP 47 language code.
    lang: str | None = None

    def __post_init__(self):
        # this is very invenio specific, but we need to have at least
        # one of subject_id or subject for invenio to work. DataCite allows
        # for more flexibility, but we will stick to the invenio requirements here.
        if not self.subject_id and not self.subject:
            raise ValueError("At least one of id or subject must be provided.")

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Subjects object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the Subjects object in Invenio RDM format.
        """
        data = {
            "id": self.subject_id,
            "subject": self.subject,
        }
        return data

    def as_dict(self) -> dict:
        """Return a dictionary representation of the Subject object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Subject object as expected in DataCite JSON.
        """
        return {
            "subject": self.subject,
            "subjectScheme": self.subject_scheme,
            "schemeURI": self.scheme_uri,
            "valueURI": self.subject_id,
            "lang": self.lang,
            "classificationCode": self.classification_code,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Subject object.

        Args:
            parent (ET.Element | None): The parent XML element to which the
                subject will be added. If None, a new element will be created.

        Returns:
            ET.Element: An XML element representing the Subject object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}subject", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}subject", nsmap=NSMAP)
        )
        if self.subject_id:
            el.set("valueURI", self.subject_id)
        if self.subject_scheme:
            el.set("subjectScheme", self.subject_scheme)
        if self.scheme_uri:
            el.set("schemeURI", self.scheme_uri)
        if self.classification_code:
            el.set("classificationCode", self.classification_code)
        if self.lang:
            el.set(f"{{{XML_NS}}}lang", self.lang)
        el.text = self.subject
        return el


@dataclass
class Language(AbstractDataCiteElement):
    """A representing a language with methods to generate different language representations.

    Args:
        language_id (str | None): The ISO 639-3 code for the language.
    """

    language_id: str | None = None

    def __post_init__(self):
        "Validate the Language object after initialization."
        if self.language_id is not None:
            code = pycountry.languages.get(alpha_3=self.language_id)
            if code is None:
                raise ValueError(f"Invalid ISO 639-3 code: {self.language_id}")

    def as_bcp47(self) -> str:
        "Return the BCP 47 language code for the stored ISO 639-3 value."
        if self.language_id is None:
            raise ValueError("language_id must not be None.")

        code = pycountry.languages.get(alpha_3=self.language_id)
        if code is None:
            code = pycountry.languages.get(alpha_2=self.language_id)
        if code is None:
            return self.language_id

        return getattr(code, "alpha_2", None) or self.language_id

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation in Invenio RDM.

        Returns:
            dict: A dictionary representation of the Language object in Invenio RDM format.
        """
        data = {
            "id": self.language_id,
        }
        return data

    def as_dict(self) -> dict:
        """Get a dictionary representation of the Language object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Language object as expected in DataCite JSON.
        """
        return {
            "language": self.language_id,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Get an XML representation of the Language object.

        Args:
            parent (ET.Element | None): The parent XML element to which the
                language will be added. If None, a new element will be created.

        Returns:
            ET.Element: An XML element representing the Language object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}language", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}language", nsmap=NSMAP)
        )
        el.text = self.language_id
        return el

    @classmethod
    def from_bcp47(cls, bcp47_code: str):
        """Create a Language object from a BCP47 language code.

        Args:
            bcp47_code (str): The BCP47 language code.
        """
        iso_code = cls._bcp47_to_iso639_3(bcp47_code)
        if iso_code is None:
            raise ValueError(f"Invalid BCP 47 code: {bcp47_code}")
        return cls(language_id=iso_code)

    @staticmethod
    def _is_valid_bcp47(code: str) -> bool:
        """Return True for the language/script/region/variant forms we support."""
        code = (code or "").strip()
        if not code or any(ch.isspace() for ch in code):
            return False

        pattern = re.compile(
            r"^(?:[A-Za-z]{2,3}"
            r"(?:-[A-Za-z]{4})?"
            r"(?:-(?:[A-Za-z]{2}|\d{3}))?"
            r"(?:-(?:[A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3}))*"
            r")$"
        )
        return bool(pattern.fullmatch(code))

    @classmethod
    def _bcp47_to_iso639_3(cls, code: str) -> str | None:
        """Convert a BCP 47 language code to an ISO 639-3 code."""
        code = (code or "").strip()
        if not code or not cls._is_valid_bcp47(code):
            raise ValueError(f"Invalid BCP 47 code: {code}")

        try:
            lang = LangCode.get(code)
        except Exception as exp:
            raise ValueError(f"Invalid BCP 47 code: {code}") from exp

        base = getattr(lang, "language", None) or code.split("-")[0].lower()
        if not base:
            return None

        entry = pycountry.languages.get(
            alpha_2=base.lower()
        ) or pycountry.languages.get(alpha_3=base.lower())
        if entry is None:
            return None

        return getattr(entry, "alpha_3", None) or getattr(entry, "alpha_2", None)


@dataclass
class Identifier(AbstractDataCiteElement):
    """A class representing a document identifier.

    It seems, that DataCity only allows 'DOI' as scheme. This class is more flexible
    and allows 'hdl' and 'other/None' as well. But this might result in invalid DataCite records.

    Args:
        identifier (str): The identifier value (e.g., "10.1234/abcd").
        scheme (str | None): The scheme of the identifier (e.g., "hdl", "doi", "other"). Optional.
            If not provided, the scheme will be guessed from the identifier
    """

    # to be datacite compatible, we need to have a scheme and an identifier.
    # The scheme is optional, but if not provided, we will try to
    #  guess it from the identifier.
    identifier: str
    scheme: str | None = None  # currently supported: "handle", "doi", "other"

    def __post_init__(self):
        "Validate the Identifier object after initialization and set scheme if necessary."
        # try to detect the scheme from the identifier if not provided.
        # We support "hdl" and "doi" schemes.
        if self.scheme is None:
            parts = self.identifier.split(":", 1)
            if len(parts) == 2:  # noqa: PLR2004
                self.identifier = parts[1].strip()
                if parts[0].strip().lower() in ("hdl", "handle"):
                    self.scheme = "hdl"
                    self.identifier = parts[1].strip()
                elif parts[0].strip().lower() in ("doi", "digital object identifier"):
                    self.scheme = "DOI"
                elif parts[0].strip().lower() in ("other",):
                    self.scheme = "other"
            else:
                self.scheme = "other"
        elif self.scheme.lower() in ("hdl", "handle"):
            self.scheme = "hdl"
        elif self.scheme.lower() in ("doi", "DOI", "digital object identifier"):
            self.scheme = "DOI"
        if self.scheme not in ("hdl", "DOI", "other"):
            raise ValueError(
                f"Invalid identifier scheme: {self.scheme}. "
                "Supported schemes are 'hdl', 'doi' or None."
            )

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation in Invenio RDM datacite format.

        Return:
            dict: A dictionary representation of the IdentifierScheme object
                in Invenio RDM datacite format.
        """
        return {"identifier": self.identifier, "scheme": self.scheme}

    def as_dict(self) -> dict:
        """Return a DataCite dictionary representation of the identifier.
        Returns:
            dict: A dictionary representation of the identifier in DataCite format.
        """
        return {self.scheme: self.identifier}

    def as_xml(
        self, parent: ET.Element | None = None, tagename="identifier"
    ) -> ET.Element:
        """Return an XML representation of the IdentifierScheme object.
        Args:
            parent (ET.Element | None): The parent XML element to which the identifier
                will be added. If None, a new element will be created.
        Returns:
            ET.Element: An XML element representing the IdentifierScheme object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}{tagename}", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}{tagename}", nsmap=NSMAP)
        )
        if self.scheme in ("hdl", "DOI"):
            el.set("identifierType", self.scheme)
        el.text = self.identifier
        return el


@dataclass
class ResourceType(AbstractDataCiteElement):
    """A class representing the type of a resource (i.e. a record).

    Args:
        resource_type_id (str): The specific resource type (e.g., "Dataset", "Image", "Text").
        resource_type_general (str | None): The general resource type
            (e.g., "Dataset", "Image", "Text"). Optional.
    """

    resource_type_id: str
    resource_type_general: str | None = None

    ALLOWED_GENERAL_RESOURCE_TYPES: ClassVar[tuple[str]] = (
        "Audiovisual",
        "Award",
        "Book",
        "BookChapter",
        "Collection",
        "ComputationalNotebook",
        "ConferencePaper",
        "ConferenceProceeding",
        "DataPaper",
        "Dataset",
        "Dissertation",
        "Event",
        "Image",
        "InteractiveResource",
        "Instrument",
        "Journal",
        "JournalArticle",
        "Model",
        "OutputManagementPlan",
        "PeerReview",
        "PhysicalObject",
        "Poster",
        "Preprint",
        "Presentation",
        "Project",
        "Report",
        "Service",
        "Software",
        "Sound",
        "Standard",
        "StudyRegistration",
        "Text",
        "Workflow",
        "Other",
    )

    def __post_init__(self):
        "Validate the ResourceType object after initialization."
        # check for allowd values. In case the general type was not set explicitly,
        # we will set it to the _id value, because datacite expects both.
        if self.resource_type_general is None:
            self.resource_type_general = self.resource_type_id
            if self.resource_type_id not in self.ALLOWED_GENERAL_RESOURCE_TYPES:
                raise ValueError(
                    f"Invalid resource_type_id: {self.resource_type_id}. "
                    f"Must be one of {self.ALLOWED_GENERAL_RESOURCE_TYPES}."
                )
        elif self.resource_type_general not in self.ALLOWED_GENERAL_RESOURCE_TYPES:
            raise ValueError(
                f"Invalid resource_type_general: {self.resource_type_general}. "
                f"Must be one of {self.ALLOWED_GENERAL_RESOURCE_TYPES}."
            )

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation in Invenio RDM datacite format.

        Returns:
            dict: A dictionary representation of the ResourceType object
                in Invenio RDM datacite format.
        """
        return {
            "id": self.resource_type_general,
        }

    def as_dict(self) -> dict:
        """Get a dictionary representation as a DataCite JSON."

        Returns:
            dict: A dictionary representation of the ResourceType object as
                expected in DataCite JSON.
        """
        return {
            "resourceType": self.resource_type_id,
            "resourceTypeGeneral": self.resource_type_general,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Get an XML representation of the ResourceType object.

        Args:
            parent (ET.Element | None): The parent XML element to which the resourceType
                will be added. If None, a new element will be created.
        Returns:
            ET.Element: An XML element representing the ResourceType object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}resourceType", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}resourceType", nsmap=NSMAP)
        )
        if self.resource_type_general:
            el.set("resourceTypeGeneral", self.resource_type_general)
        el.text = self.resource_type_id
        return el


@dataclass
class Description(AbstractDataCiteElement):
    """A description of a resource (record).

    Description is optional. Invenio only supports description and descriptionType.

    Args:
        description (LocalizedString): The description text.
        description_type (str): The type of the description. Must be one of the allowed types.
            If not set, defaults to "Other".
            Allowed types are: "Abstract", "Methods", "SeriesInformation", "TableOfContents",
                "TechnicalInfo", "Other".
    """

    description: LocalizedString
    description_type: str = "Other"

    ALLOWED_DESCRIPTION_TYPES: ClassVar[tuple[str]] = (
        "Abstract",
        "Methods",
        "SeriesInformation",
        "TableOfContents",
        "TechnicalInfo",
        "Other",
    )

    def __post_init__(self):
        "Validate the Description object after initialization."
        if self.description_type not in self.ALLOWED_DESCRIPTION_TYPES:
            raise ValueError(
                f"Invalid description_type: {self.description_type}. "
                f"Must be one of {self.ALLOWED_DESCRIPTION_TYPES}."
            )

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Description object in Invenio RDM datacite format.

        Returns:
            dict: A dictionary representation of the Description object in
                Invenio RDM datacite format.
        """
        return self.description.value

    def as_dict(self) -> dict:
        """Get a dictionary as expected by the DataCite JSON format.

        Returns:
            dict: A dictionary representation of the Description object in DataCite JSON format.
        """
        return {
            "lang": self.description.lang,
            "description": self.description.value,
            "descriptionType": self.description_type,
        }

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Get an XML representation of the Description object.

        Args:
            parent (ET.Element | None): The parent XML element to which the
                description will be added. If None, a new element will be created.
        Returns:
            ET.Element: An XML element representing the Description object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}description", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}description", nsmap=NSMAP)
        )
        el.set(f"{{{XML_NS}}}lang", self.description.lang)
        if self.description_type:
            el.set("descriptionType", self.description_type)
        el.text = self.description.value
        return el


@dataclass
class Contributor(AbstractDataCiteElement):
    """A class representing a contributor.

    A contributor is an entity that has contributed to the creation or maintenance of a resource.

    Args:
        contributor_type (str): The type of the contributor (e.g., "DataCurator", "ProjectLeader").
            Must be one of the allowed types:
            "ContactPerson", "DataCollector", "DataCurator", "DataManager", "Distributor", "Editor",
            "HostingInstitution", "Producer", "ProjectLeader", "ProjectManager", "ProjectMember",
            "RegistrationAgency", "RegistrationAuthority", "RelatedPerson", "Researcher",
            "ResearchGroup", "RightsHolder", "Sponsor", "Supervisor", "Translator",
            "WorkPackageLeader", "Other".
        person_or_org (PersonOrOrg): The person or organization that is the contributor.
        affiliations (list[Affiliation]): A list of affiliations for the contributor. Optional.
        name_identifiers (list[IdentifierScheme]): A list of name identifiers for the contributor.
            Optional.
        lang (str | None): The language of the contributor name. Optional.
            This is typically a BCP 47 language code.
    """

    contributor_type: str
    person_or_org: PersonOrOrg
    affiliations: list[Affiliation] = field(default_factory=list)
    name_identifiers: list[IdentifierScheme] = field(default_factory=list)
    lang: str | None = None  # The language of the contributor name.

    ALLOWED_CONTRIBUTOR_TYPES: ClassVar[tuple[str]] = (
        "ContactPerson",
        "DataCollector",
        "DataCurator",
        "DataManager",
        "Distributor",
        "Editor",
        "HostingInstitution",
        "Producer",
        "ProjectLeader",
        "ProjectManager",
        "ProjectMember",
        "RegistrationAgency",
        "RegistrationAuthority",
        "RelatedPerson",
        "Researcher",
        "ResearchGroup",
        "RightsHolder",
        "Sponsor",
        "Supervisor",
        "Translator",
        "WorkPackageLeader",
        "Other",
    )

    def __post_init__(self):
        "Validate the Contributor object after initialization."
        # ContriburorType is mandatory

        if (
            self.contributor_type is not None
            and self.contributor_type not in self.ALLOWED_CONTRIBUTOR_TYPES
        ):
            raise ValueError(
                f"Invalid contributor_type: {self.contributor_type}. "
                f"Must be one of {self.ALLOWED_CONTRIBUTOR_TYPES}."
            )

    def add_affiliation(self, affiliation: Affiliation):
        """Add an affiliation to the Contributor object.

        Args:
            affiliation (Affiliation): The affiliation to add.
        """
        self.affiliations.append(affiliation)

    def add_name_identifier(self, name_identifier: IdentifierScheme):
        """Add a name identifier to the Contributor object.

        Args:
            name_identifier (IdentifierScheme): The name identifier to add.
        """
        self.name_identifiers.append(name_identifier)

    def as_invenio_dict(self) -> dict:
        """Get a dictionary as expected by the Invenio RDM format.

        Returns:
            dict: A dictionary representation of the Contributor object in
                Invenio RDM datacite format.
        """
        data = {
            "person_or_org": self.person_or_org.as_invenio_dict(),
            "role": {"id": self.contributor_type},
            "affiliations": [],
        }
        for affiliation in self.affiliations:
            data["affiliations"].append(affiliation.as_invenio_dict())
        # There seems to be a mismatch between the Contributor and PersonOrOrg classes
        # regarding name identifiers. The Contributor class has a list of
        # name_identifiers, but the PersonOrOrg class also has a list of name_identifiers.
        # Depending on the intended design, you might want to clarify where the name
        # identifiers should be stored.
        # For now, I will include both in the invenio dict representation.
        for name_identifier in self.name_identifiers:
            data["person_or_org"]["identifiers"].append(
                name_identifier.as_invenio_dict()
            )
        return data

    def as_dict(self) -> dict:
        """Return the Contributor object as a dict expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Contributor object in DataCite JSON format.
        """
        data = {
            "name": self.person_or_org.name,
            "nameType": self.person_or_org.entity_type,
            "affiliation": [],
            "nameIdentifiers": [],
            "contributorType": self.contributor_type,
        }
        if self.lang:
            data["lang"] = self.lang
        if self.person_or_org.entity_type == "Personal":
            data["givenName"] = self.person_or_org.given_name
            data["familyName"] = self.person_or_org.family_name
        for affiliation in self.affiliations:
            data["affiliation"].append(affiliation.as_dict())
        for name_identifier in self.person_or_org.name_identifiers:
            data["nameIdentifiers"].append(name_identifier.as_dict())
        return data

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Return an XML representation of the Contributor object.

        Args:
            parent (ET.Element | None): The parent element to which the 
                contributor element will be added.

        Returns:
            ET.Element: The XML element representing the Contributor object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}contributor", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}contributor", nsmap=NSMAP)
        )
        el.set("contributorType", self.contributor_type)

        # Add the contributor name
        contributor_name_el = ET.SubElement(
            el, f"{{{DATACITE_NS}}}contributorName", nsmap=NSMAP
        )
        contributor_name_el.set("nameType", self.person_or_org.entity_type)
        contributor_name_el.text = self.person_or_org.name
        if self.lang:
            contributor_name_el.set(f"{{{XML_NS}}}lang", self.lang or "en")

        if self.person_or_org.entity_type == "Personal":
            given_name_el = ET.SubElement(
                el, f"{{{DATACITE_NS}}}givenName", nsmap=NSMAP
            )
            given_name_el.text = self.person_or_org.given_name
            family_name_el = ET.SubElement(
                el, f"{{{DATACITE_NS}}}familyName", nsmap=NSMAP
            )
            family_name_el.text = self.person_or_org.family_name

        for identifier in self.person_or_org.name_identifiers:
            name_identifiers_el = ET.SubElement(
                el, f"{{{DATACITE_NS}}}nameIdentifier", nsmap=NSMAP
            )
            name_identifiers_el.set(
                "nameIdentifierScheme", identifier.identifier_scheme
            )
            name_identifiers_el.set("schemeURI", identifier.scheme_uri)
            name_identifiers_el.text = identifier.identifier

        for affiliation in self.affiliations:
            affiliation_el = ET.SubElement(
                el, f"{{{DATACITE_NS}}}affiliation", nsmap=NSMAP
            )
            affiliation_el.set("affiliationIdentifier", affiliation.identifier)
            affiliation_el.set(
                "affiliationIdentifierScheme", affiliation.identifier_scheme
            )
            affiliation_el.set("schemeURI", affiliation.scheme_uri)
            affiliation_el.text = affiliation.name
        return el


@dataclass
class Metadata(AbstractDataCiteElement):
    """A subset of metadata for a DataCite record.

    Does not include all possible fields, but includes the most commonly used 
    ones and all we use in GAMS.

    Args:
        persistent_identifier (Identifier): The persistent identifier for the 
            resource (e.g. a handle or DOI).
        resource_type_id (ResourceType): The type of the resource 
            (e.g. "Dataset", "Image", "Text").
        title (Title): The main title of the resource.
        publication_date (str | None): The publication date of the resource 
            in "YYYY-MM-DD" format. Optional.
            If not provided, defaults to the current date.
        creators (list[Creator]): A list of creators of the resource.
        titles (list[Title]): A list of all titles of the resource, including
            the main title and any alternative titles.
        publisher (str): The publisher of the resource. Optional. 
            Defaults to "GAMS".
        descriptions (list[Description]): A list of descriptions of the resource. 
            Optional.
        format (str): The format of the resource (default: "application/zip").
        version (str): The version number of the resource. Optional.
            Suggested to be a string like "1.0", "2.1", etc.
        rights (list[Rights]): A list of rights information for the resource. 
            Optional.
        contributors (list[PersonOrOrg]): A list of contributors to the resource. 
            Optional.
        subjects (list[Subject]): A list of subjects associated with the resource. 
            Optional.
        languages (list[Language]): A list of languages associated with the resource. 
            Optional.
        alternative_identifiers (list[Identifier]): A list of alternative identifiers 
            for the resource. Optional.
        fundings (list[Funding]): A list of funding information for the resource. 
            Optional.
        dates (list[Date]): A list of dates associated with the resource. Optional.
    """

    # required
    persistent_identifier: Identifier
    resource_type_id: ResourceType
    title: Title
    publication_date: str | None = None
    creators: list[Creator] = field(default_factory=list)
    titles: list[Title] = field(
        default_factory=list
    )  # all titles: main title + alternative titles
    # optional
    publisher: str = DEFAULT_PUBLISHER
    descriptions: list[Description] = field(default_factory=list)
    format: str = "application/zip" 
    version: str = ""
    rights: list[Rights] = field(default_factory=list)
    contributors: list[PersonOrOrg] = field(default_factory=list)
    subjects: list[Subject] = field(default_factory=list)
    languages: list[Language] = field(default_factory=list)
    alternative_identifiers: list[Identifier] = field(default_factory=list)
    fundings: list[Funding] = field(default_factory=list)
    dates: list[Date] = field(default_factory=list)

    def __post_init__(self):
        if not isinstance(self.resource_type_id, ResourceType):
            raise ValueError("resource_type_id must be a ResourceType object.")
        if not isinstance(self.title, Title):
            raise ValueError("title must be a Title object.")
        if (
            not isinstance(self.publication_date, str)
            and self.publication_date is not None
        ):
            raise ValueError("publication_date must be a string or None.")
        if self.publication_date is None:
            self.publication_date = datetime.datetime.now(tz=datetime.UTC).strftime(
                "%Y-%m-%d"
            )
        self.titles.append(self.title)

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Metadata object as expected in Invenio.

        Returns:
            dict: A dictionary representation of the Metadata object as expected in Invenio.
        """
        data = {
            "resource_type": self.resource_type_id.as_invenio_dict(),
            "title": self.title.as_invenio_dict(),
            "publication_date": self.publication_date,
            "creators": [creator.as_invenio_dict() for creator in self.creators],
            "description": self.descriptions[0].as_invenio_dict()
            if self.descriptions
            else "",
            "publisher": self.publisher,
            "version": self.version,
            "rights": [right.as_invenio_dict() for right in self.rights],
            "contributors": [
                contributor.as_invenio_dict() for contributor in self.contributors
            ],
            "subjects": [subject.as_invenio_dict() for subject in self.subjects],
            "languages": [language.as_invenio_dict() for language in self.languages],
            # "pids" is the place to put externally created identifiers, like DOI or Handle.
            # https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#providing-your-own-pid
            "pids": [self.persistent_identifier.as_dict()],
            "alternative_identifiers": [
                alt_id.as_invenio_dict() for alt_id in self.alternative_identifiers
            ],
            "fundings": [funding.as_invenio_dict() for funding in self.fundings],
            "dates": [date.as_invenio_dict() for date in self.dates],
        }

        return data

    def as_dict(self) -> dict:
        """Get a dictionary representation of the Metadata object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the Metadata object as expected in DataCite JSON.
        """
        data = {
            "identifier": self.persistent_identifier.as_dict(),
            "creators": [creator.as_dict() for creator in self.creators],
            "resourceType": self.resource_type_id.as_dict(),
            "title": [title.as_dict() for title in self.titles],
            "format": self.format,
            "version": self.version,
            "publicationYear": self.publication_date.split("-")[0],
            "descriptions": [description.as_dict() for description in self.descriptions]
            if self.descriptions
            else [],
            "publisher": self.publisher,
            "rightsList": [right.as_dict() for right in self.rights],
            "subjects": [subject.as_dict() for subject in self.subjects],
            "language": self.languages[0].language_id if self.languages else None,
            "contributors": [
                contributor.as_dict() for contributor in self.contributors
            ],
            "alternateIdentifier": [
                {
                    "alternateIdentifier": alt_id.identifier,
                    "alternateIdentifierType": alt_id.scheme,
                }
                for alt_id in self.alternative_identifiers
            ],
            "fundingReferences": [funding.as_dict() for funding in self.fundings],
            "dates": [date.as_dict() for date in self.dates],
        }
        return data

    # ruff: noqa: PLR0912
    # pylint: disable=too-many-branches, too-many-statements, too-many-locals
    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Get an XML representation of the Metadata object as expected in DataCite XML.

        Args:
            parent (ET.Element | None): The parent element to which the 
                XML element will be added. Optional.

        Returns:
            ET.Element: An XML element representing the Metadata object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}resource", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}resource")
        )
        el.set(f"{{{XSI_NS}}}schemaLocation", f"{DATACITE_NS} {DATACITE_SCHEMA_URL}")
        self.resource_type_id.as_xml(el)
        self.persistent_identifier.as_xml(el)
        if self.creators:
            creators_el = ET.SubElement(el, f"{{{DATACITE_NS}}}creators")
            for creator in self.creators:
                creator.as_xml(creators_el)
        for contributor in self.contributors:
            contributor.as_xml(el)
        titles = ET.SubElement(el, f"{{{DATACITE_NS}}}titles")
        for title in self.titles:
            title.as_xml(titles)
        if self.publication_date:
            pub_date_el = ET.SubElement(el, f"{{{DATACITE_NS}}}publicationYear")
            pub_date_el.text = self.publication_date.split("-")[0]
        if self.version:
            version = ET.SubElement(el, f"{{{DATACITE_NS}}}version")
            version.text = self.version
        if self.format:
            resource_format = ET.SubElement(el, f"{{{DATACITE_NS}}}format")
            resource_format.text = self.format
        if self.contributors:
            contributors_el = ET.SubElement(el, f"{{{DATACITE_NS}}}contributors")
            for contributor in self.contributors:
                contributor.as_xml(contributors_el)
        for description in self.descriptions:
            description.as_xml(el)
        if self.dates:
            dates_el = ET.SubElement(el, f"{{{DATACITE_NS}}}dates")
            for date in self.dates:
                date.as_xml(dates_el)
        if self.languages:
            lang_el = ET.SubElement(el, f"{{{DATACITE_NS}}}language")
            lang_el.text = self.languages[0].as_bcp47()
        if self.rights:
            rights_list_el = ET.SubElement(el, f"{{{DATACITE_NS}}}rightsList")
            for right in self.rights:
                right.as_xml(rights_list_el)
        if self.subjects:
            subjects_el = ET.SubElement(el, f"{{{DATACITE_NS}}}subjects")
            for subject in self.subjects:
                subject.as_xml(subjects_el)
        if self.fundings:
            fundings_el = ET.SubElement(el, f"{{{DATACITE_NS}}}fundingReferences")
            for funding in self.fundings:
                funding.as_xml(fundings_el)
        if self.alternative_identifiers:
            alt_ids_el = ET.SubElement(el, f"{{{DATACITE_NS}}}alternateIdentifiers")
            for alt_id in self.alternative_identifiers:
                alt_id.as_xml(alt_ids_el, "alternateIdentifier")
        return el

    def add_creators_from_sip_entry(self, all_creators: str):
        """Add creators to the metadata as specified in the SIP json entry.

        Args:
            all_creators (str): A semicolon-separated string of creator entries.
        """
        creators = [c.strip() for c in all_creators.split(";") if c.strip()]
        for creator in creators:
            self.add_creator(Creator.from_sip_entry(creator))

    def add_creator(self, creator: Creator):
        """Add a single creator to the metadata.

        Args:
            creator (Creator): The creator to add.
        """
        self.creators.append(creator)

    def add_description(
        self, description: str, lang: str = "eng", description_type: str = "Other"
    ):
        """Add a description to the metadata.

        Args:
            description (str): The description text.
            lang (str): The language code for the description. Defaults to "eng".
            description_type (str): The type of the description. Defaults to "Other". Allowed
                types are: "Abstract", "Methods", "SeriesInformation", "TableOfContents",
                "TechnicalInfo", "Other".
        """
        self.descriptions.append(
            Description(LocalizedString(value=description, lang=lang), description_type)
        )

    def add_subject(self, subject: Subject):
        """Add a subject to the metadata."""
        self.subjects.append(subject)

    def set_rights_from_sip_entry(self, rights: str):
        """Set the rights for the metadata.

        Args:
            rights (str): A semicolon-separated string of rights entries.
        """
        for entry in rights.split(";"):
            self.rights.append(Rights.from_sip_entry(entry.strip()))

    def set_languages_from_sip_entry(self, languages: str):
        """Set the languages for the metadata.

        Args:
            languages (str): A semicolon-separated string of language entries.
        """
        if languages:
            for lang in languages.split(";"):
                stripped_lang = lang.strip()
                if not stripped_lang:
                    continue
                self.languages.append(Language.from_bcp47(stripped_lang))

    def add_date(
        self,
        date: str,
        date_type: str,
        date_type_title: str | None = None,
        date_information: str | None = None,
    ):
        """Add a date to the metadata.

        Args:
            date (str): The date. Preferably in YYYY-MM-DD format. But eg. 
                years or intervals are also allowed.
            date_type (str): The type of the date. Must be one of the
                allowed types.
            date_type_title (str | None): The title of the date type. 
                Optional. Only used by Invenio
            date_information (str | None): Additional information about the
                date. Optional. Eg the date in original format.
        """
        self.dates.append(
            Date(
                date=date,
                date_type=date_type,
                date_type_title=date_type_title,
                date_information=date_information,
            )
        )

    def add_title(self, title: str, lang: str = "eng", title_type: str | None = None):
        """Set the title for the metadata.

        Args:
            title (str): The title of the resource.
            lang (str): The language code for the title. Defaults to "eng".
            title_type (str | None): The type of the title. Defaults to None.
        """
        self.titles.append(Title(LocalizedString(value=title, lang=lang), title_type))

    def add_alternative_identifier(self, identifier: str, scheme: str):
        """Add an alternative identifier to the metadata.


        Args:
            identifier (str): The identifier.
            scheme (str): The scheme for the identifier.
        """
        id_obj = Identifier(identifier=identifier, scheme=scheme)
        if id_obj not in self.alternative_identifiers:
            self.alternative_identifiers.append(id_obj)

    def add_funding(self, funder: Funder, award: Award | None = None):
        """Add a funding reference to the metadata.

        Args:
            funder (Funder): The funder information.
            award (Award | None): The award information. Optional.
        """
        self.fundings.append(Funding(funder=funder, award=award))

    def _alternative_identifiers_as_pids(self) -> dict[str, dict[str, str]]:
        "Return the alternative identifiers as a dictionary suitable for the DataCite API."
        pids = {}
        for alt_id in self.alternative_identifiers:
            pids[alt_id.scheme] = {
                "identifier": alt_id.identifier,
                "provider": "external",
            }
        return pids


@dataclass
class AccessEmbargo(AbstractDataCiteElement):
    """An embargo on access.

    Args:
        active (bool): Whether the embargo is active.
        until (str | None): The date until which the embargo is active, 
            in "YYYY-MM-DD" format. Optional. If not provided, the 
            embargo is considered indefinite.
        reason (str | None): The reason for the embargo. Optional.
    """

    active: bool
    until: str | None = None
    reason: str | None = None

    def __post_init__(self):
        "Validate the AccessEmbargo object after initialization."
        if self.until is not None:
            try:
                datetime.datetime.strptime(self.until, "%Y-%m-%d").replace(
                    tzinfo=datetime.UTC
                )
            except ValueError as exp:
                raise ValueError(
                    f"Invalid 'until' date format: {self.until}. Expected YYYY-MM-DD."
                ) from exp

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the AccessEmbargo object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the AccessEmbargo object in Invenio RDM format.
        """
        data = {
            "active": self.active,
            "until": self.until,
            "reason": self.reason,
        }
        return data

    def as_dict(self) -> dict:
        """Not implemented for AccessEmbargo.
        
        This is not implemented, because AccessEmbargo is not part of the DataCite schema.

        Raises:
            NotImplementedError: This method is not implemented for AccessEmbargo,
            because AccessEmbargo is not part of the DataCite schema.
        """
        raise NotImplementedError("as_dict() is not implemented for AccessEmbargo.")

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Not implemented for AccessEmbargo.
        
        This is not implemented, because AccessEmbargo is not part of the DataCite schema.
        Raises:
            NotImplementedError: This method is not implemented for AccessEmbargo,
            because AccessEmbargo is not part of the DataCite schema.
        """
        raise NotImplementedError("as_xml() is not implemented for AccessEmbargo.")


@dataclass
class Access(AbstractDataCiteElement):
    """A class representing access information.

    As default access to everything is public. This can be
    changed by changing values to "restricted".

    Args:
        record (str): The access level for the record. Must be "public" or "restricted".
            Defaults to "public".
        files (str): The access level for the files. Must be "public" or "restricted".
            Defaults to "public".
        embargo (AccessEmbargo | None): An optional embargo on access. Defaults to None.
    """

    record: str = "public"
    files: str = "public"
    embargo: AccessEmbargo | None = None

    def __post_init__(self):
        "Validate the Access object after initialization."
        if not self.record in ["public", "restricted"]:
            raise ValueError(
                f"Invalid record: {self.record}. Must be 'public' or 'restricted'."
            )
        if not self.files in ["public", "restricted"]:
            raise ValueError(
                f"Invalid files: {self.files}. Must be 'public' or 'restricted'."
            )

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Access object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the Access object in Invenio RDM format.
        """
        data = {
            "record": self.record,
            "files": self.files,
            "embargo": self.embargo.as_invenio_dict() if self.embargo else None,
        }
        return data

    def as_dict(self) -> dict:
        """Not implemented for Access, because Access is not part of the DataCite schema.


        Raises:
            NotImplementedError: This method is not implemented for Access,
            because Access is not part of the DataCite schema.
        """
        raise NotImplementedError("as_dict() is not implemented for Access.")

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Not implemented for Access, because Access is not part of the DataCite schema.

        Raises:
            NotImplementedError: This method is not implemented for Access, because
            Access is not part of the DataCite schema.
        """
        raise NotImplementedError("as_xml() is not implemented for Access.")


@dataclass
class File(AbstractDataCiteElement):
    """A class representing a single file in a DataCite record.

    Args:
        bucket_id (str): The bucket identifier.
        mimetype (str): The mimetype of the file.
        size (int): The size in bytes of the file.
        key (str): The filepath of the file.
        checksum (str): The checksum of the file in the form <algorithm>:<value>.
        metadata (dict[str, str]): A dictionary of metadata for the file. Optional.
    """

    bucket_id: str  # (1) 	The bucket identifier.
    mimetype: str  # (1) 	The mimetype of the file.
    size: int  # (1) 	The size in bytes of the file.
    key: str  # (1) 	The filepath of the file.
    checksum: str  # (1) 	The checksum of the file in the form <algorithm>:<value>.

    # metadata is only described as dict without any restrictions. We will use this
    # to store the title, description, creator, rights and languages.
    metadata: dict[str, str] = field(default_factory=dict)

    @classmethod
    def _get_preferred_checksum(cls, checksums: list[str] | None) -> str | None:
        """Return the md5 checksum of the file in the form <algorithm>:<value>.

        If no md5 checksum is found, return the first checksum in the list.
        """
        if checksums is None:
            return None
        checksum = None
        for checksum_entry in checksums:
            algorithm, value = checksum_entry.split(None, 1)
            if algorithm == "md5":  # prefered
                checksum = f"{algorithm}:{value}"
                break
        if checksum is None and checksums:
            # If no md5 checksum was found, take the first one
            algorithm, value = checksums[0].split(None, 1)
            checksum = f"{algorithm}:{value}"
        return checksum

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the File object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the File object in Invenio RDM format.
        """
        data = {
            "bucket_id": self.bucket_id,
            "mimetype": self.mimetype,
            "size": self.size,
            "key": self.key,
            "checksum": self.checksum,
            "metadata": self.metadata,
        }
        return data

    def as_dict(self) -> dict:
        """Not implemented for File.

        This is not implemented, because File is not part of the DataCite schema.

        Raises:
            NotImplementedError: This method is not implemented for File, because 
                File is not part of the DataCite schema.
        """
        raise NotImplementedError(
            "as_dict() is not implemented for File, because File is not part "
            "of the DataCite schema."
        )

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Not implemented for File, because File is not part of the DataCite schema.

        Raises:
            NotImplementedError: This method is not implemented for File, 
                because File is not part of the DataCite schema.
        """
        raise NotImplementedError(
            "as_xml() is not implemented for File, because File is not part "
            "of the DataCite schema."
        )

    @classmethod
    def from_sip_entry(cls, sip_data: dict):
        """Create a File object from a SIP file entry.

        Args:
            sip_file (dict): The SIP file entry
        """
        metadata = {
            "title": sip_data.get("title", ""),
            "description": sip_data.get("description", ""),
            "creator": sip_data.get("creator", ""),
            "rights": sip_data.get("rights", ""),
            "languages": ";".join(sip_data.get("lang", [])),
            "puid": sip_data.get("puid"),
        }
        data = cls(
            bucket_id=sip_data["dsid"],
            mimetype=sip_data["mimetype"],
            size=sip_data["size"],
            key=sip_data["bagpath"],
            checksum=cls._get_preferred_checksum(sip_data.get("checksums")),
            metadata=metadata,
        )
        return data


@dataclass
class Files(AbstractDataCiteElement):
    """A class representing files in a DataCite record.

    Args:
        entries (dict[str, dict]): A dictionary of files, where the key is the
            bucket_id and the value is a dictionary representing the file.
        default_preview_id (str | None): The bucket_id of the default preview
            file. Optional. If not provided, there is no default preview
    """

    # enabled: bool = False
    entries: dict[str, dict] = field(default_factory=dict)
    default_preview_id: str | None = None

    @property
    def enabled(self) -> bool:
        "True if there are any files in the Files object."
        return bool(self.entries)

    @property
    def default_preview(self) -> str | None:
        "The bucket_id of the default preview file, or None if there is no default preview."
        if (
            self.default_preview_id is not None
            and self.default_preview_id in self.entries
        ):
            return self.default_preview_id
        return None

    def remove(self, dsid: str):
        """Remove a content file from the Files object.

        Args:
            dsid (str): The bucket_id of the file to remove.
        Raises:
            ValueError: If the file with the given dsid is not found in the Files object
        """
        if dsid in self.entries:
            self.entries.pop(dsid)
        else:
            raise ValueError(
                f"Content file with dsid '{dsid}' not found in Files object."
            )

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the Files object in Invenio RDM format.

        This is, because for ingest we ingest the zipped bag and not the individual files.
        So we do not need to provide the individual files in the DataCite record.

        Returns:
            dict: A dictionary representation of the Files object in Invenio RDM format.
        """
        data = {
            "enabled": self.enabled,
            "default_preview": self.default_preview,
        }
        return data

    def as_dict(self) -> dict:
        """Not implemented for Files, as Files are not part of the DataCite schema.

        Raises:
            NotImplementedError: This method is not implemented for Files, as
            Files are not part of the DataCite schema.
        """
        raise NotImplementedError("as_dict() is not implemented for Files.")

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """
        Not implemented for Files, as Files are not part of the DataCite schema.

        Raises:
            NotImplementedError: This method is not implemented for Files, 
                as Files are not part of the DataCite schema.
        """
        raise NotImplementedError("as_xml() is not implemented for Files.")

    @classmethod
    def from_sip(cls, content_files: list[dict], main_resource_id: str | None = None):
        """Create a Files object from a SIP contentFiles list.

        Args:
            content_files (list[dict]): The list of content files from the SIP (the
                value 'contentFiles).
            main_resource_id (str): The id of the main resource. This is the
                value of 'mainResource' in the sip.json.
        """
        files = cls(default_preview_id=main_resource_id)

        for content_file in content_files:
            file_obj = File.from_sip_entry(content_file)
            files.entries[file_obj.bucket_id] = file_obj.as_invenio_dict()
        return files


@dataclass
class DataCite(AbstractDataCiteElement):
    """A class representing a DataCite record.

    Args:
        access (Access): The access information for the record.
        metadata (Metadata): The metadata for the record.
        files (Files | None): The files associated with the record. Optional. Defaults to None.
        gams_id (str | None): The GAMS ID associated with the record. Optional. Defaults to None.
    """

    access: Access
    metadata: Metadata
    files: Files = None

    gams_id: str | None = None

    @classmethod
    def from_sip(cls, persistent_identifier: str, sip_json: dict) -> "DataCite":
        """Create a DataCite object from a SIP JSON dictionary.

        Args:
            persistent_identifier (str): The persistent identifier for the 
                record (e.g., DOI or Handle).
            sip_json (dict): The SIP JSON dictionary containing the metadata 
                and file information.

        Returns:
            DataCite: A DataCite object populated with the information from the SIP JSON.
        """

        # Currently we set all access to public. If needed, this should be changed here
        access = Access("public", "public")
        identifier = Identifier(persistent_identifier)
        metadata = Metadata(
            persistent_identifier=identifier,
            # all of our data is 'Dataset' if not specified otherwise. This is a simplification,
            # but we do not have the information to set this correctly.
            resource_type_id=ResourceType("Dataset"),
            title=Title(LocalizedString(value=sip_json.get("title"), lang="eng")),
            descriptions=[],
        )

        description_value = sip_json.get("description", "").strip()
        if description_value:
            metadata.add_description(
                description_value, lang="eng", description_type="Other"
            )

        metadata.add_creators_from_sip_entry(sip_json.get("creator", ""))
        metadata.set_rights_from_sip_entry(sip_json.get("rights"))
        metadata.set_languages_from_sip_entry(sip_json.get("lang"))
        gams_id = sip_json.get("recid")
        if gams_id is not None:
            metadata.add_alternative_identifier(identifier=gams_id, scheme="other")
        # TODO: should be add funding references by extratcting data from DC.xml?
        # TODO: We currently ommit subjects. We might extract subjects from DC.xml, but
        # as this contains a lot of nonsense, we decided not to use it for now.
        # but we could use something like this:
        # for subject in sip_json.get("subjects", []):
        #    metadata.add_subject(Subject(subject=subject))

        # TODO: If we do not use deposit SIP bag, we need to extract the files from
        # the sip and provide this information for ingest. Best solution for this might
        # be to create an addtional file for each record
        files = Files.from_sip(
            sip_json.get("contentFiles", []),
            main_resource_id=sip_json.get("mainResource"),
        )
        return cls(access=access, metadata=metadata, files=files, gams_id=gams_id)

    def remove_content_file(self, dsid: str) -> None:
        "Remove a content file from the DataCite record."
        self.files.remove(dsid)

    def as_invenio_dict(self) -> dict:
        """Get the dictionary representation of object in Invenio RDM format.


        Returns:
            dict: A dictionary representation of the Invenio representation of the DataCite object.
        """
        data = {
            "access": self.access.as_invenio_dict(),
            "metadata": self.metadata.as_invenio_dict(),
            "files": self.files.as_invenio_dict(),
            "pids": {},
        }
        data["pids"][self.metadata.persistent_identifier.scheme] = {
            "identifier": self.metadata.persistent_identifier.identifier,
            "provider": "external",
        }
        return data

    def as_dict(self) -> dict:
        """
        Get the dictionary representation of the DataCite object as expected in DataCite JSON.

        Returns:
            dict: A dictionary representation of the DataCite object as expected in DataCite JSON.
        """
        return self.metadata.as_dict()

    def as_xml(self, parent: ET.Element | None = None) -> ET.Element:
        """Get an XML representation of the DataCite object.

        Returns:
            lxml.etree.Element: The XML representation of the DataCite object.

        Args:
            parent (lxml.etree.Element | None): The parent element to which the XML should be added.
                If None, a new root element will be created.

        Returns:
            lxml.etree.Element: The XML representation of the DataCite object.
        """
        if parent is None:
            return self.metadata.as_xml()
        return self.metadata.as_xml(parent)

    def as_xml_bytes(self) -> bytes:
        """Get an XML byte representation of the DataCite object.

        Returns:
            bytes: The XML byte representation of the DataCite object.
        """
        xml_element = self.as_xml()
        return ET.tostring(
            xml_element, pretty_print=True, encoding="UTF-8", xml_declaration=True
        )

    def as_xml_str(self) -> str:
        """Get an XML string representation of the DataCite object.

        Returns:
            str: The XML string representation of the DataCite object.
        """
        # xml_element = self.as_xml()
        # return ET.tostring(
        #    xml_element, pretty_print=True, encoding="UTF-8", xml_declaration=True
        return self.as_xml_bytes().decode("utf-8")


# TODO: does a validate method make sense here?
# We could validate the whole DataCite record before sending it to the API.
# This would be a good idea, but we would need to implement a lot of validation
# logic for this.
# Possibly the validation should use the XML schema provided by DataCite.
