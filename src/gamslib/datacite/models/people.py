"""Person and organization DataCite models.

Defines the following classes:
- Affiliation: Represents an affiliation of a person or organization.
- NameIdentifier: Represents a name identifier for a person or organization.
- PersonOrOrg: Represents a person or an organization.
- Creator: Represents a creator of a resource.
- Contributor: Represents a contributor to a resource.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import ClassVar
import re


from lxml import etree as ET

from gamslib.datacite.models.common import (
    AbstractDataCiteElement,
    DATACITE_NS,
    NSMAP,
    XML_NS,
)
from gamslib.datacite.models.identifiers import IdentifierScheme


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
        self.name = self.normalize_whitespace(self.name)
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

        self.name = self.normalize_whitespace(self.name)
        self.given_name = self.normalize_whitespace(self.given_name)
        self.family_name = self.normalize_whitespace(self.family_name)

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
            identifier_scheme (str): The type of the identifier (e.g., "ORCID", "GND", "ROR").
            identifier_value (str): The value of the identifier.
            scheme_uri (str | None): The URI of the scheme (e.g., "https://orcid.org/").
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


__all__ = ["Affiliation", "Contributor", "Creator", "NameIdentifier", "PersonOrOrg"]
