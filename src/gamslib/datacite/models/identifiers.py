"""Identifier-related DataCite models.

Defines the following classes:
- IdentifierScheme: Represents an identifier scheme (e.g., DOI, ORCID, ROR, etc.).
- Funder: Represents a funder of research.
- Award: Represents an award associated with research funding.
- Funding: Represents a funding reference, which includes a funder and an optional award.
- Identifier: Represents a document identifier (e.g., DOI, Handle, etc.).
- ResourceType: Represents the type of a resource (e.g., Dataset, Image, Text, etc.).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import ClassVar

from lxml import etree as ET

from gamslib.datacite.models.common import (
    AbstractDataCiteElement,
    DATACITE_NS,
    NSMAP,
    LocalizedString,
)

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

    def as_dict(self, tagname: str="identifier") -> dict:
        """Return a DataCite dictionary representation of the identifier.

        Args:
            tagname (str): The tag name to use for the identifier in the dictionary.
                We need this as there are different kinds of identifiers, which use different 
                names, even though they are all identifiers. For example, 
                the "relatedIdentifier" uses "relatedIdentifier" as the key, while 
                the "identifier" uses "identifier" as the key.
        Returns:
            dict: A dictionary representation of the identifier in DataCite format.
        """
        schema = "other" if self.scheme is None else self.scheme
        # I found out lately, that the format of the various identifiers differ.
        # The best sulution would be to have specific classes for identifier
        # and alternateIdentifier (and possible even relatedIdentifier, if
        # we ever need it), but for now we will just use the tagname to
        # the output
        if tagname == "identifier":
            return {schema: self.identifier}
        return {
            f"{tagname}Type": schema,
            tagname: self.identifier
            }

    def as_xml(
        self, parent: ET.Element | None = None, tagname="identifier"
    ) -> ET.Element:
        """Return an XML representation of the IdentifierScheme object.
        Args:
            parent (ET.Element | None): The parent XML element to which the identifier
                will be added. If None, a new element will be created.
        Returns:
            ET.Element: An XML element representing the IdentifierScheme object.
        """
        el = (
            ET.Element(f"{{{DATACITE_NS}}}{tagname}", nsmap=NSMAP)
            if parent is None
            else ET.SubElement(parent, f"{{{DATACITE_NS}}}{tagname}", nsmap=NSMAP)
        )
        # unsure if this works for all occurences of identifier, but let's
        # Its a litlle stupid that the use different attribute names for the same thing, but we will follow the datacite schema.
        type_attribute_name = f"{tagname}Type"
        type_attribute_value = "other" if self.scheme is None else self.scheme
        el.set(type_attribute_name, type_attribute_value)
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

__all__ = ["Award", "Funder", "Funding", "Identifier", "IdentifierScheme", "ResourceType"]
