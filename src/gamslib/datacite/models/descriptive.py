"""Rights, description, subject, and language models.

Defines the following classes:
- Rights: Represents rights information.
- Subject: Represents a subject.
- Description: Represents a description.
- Language: Represents a language.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import ClassVar
import re

import pycountry
from langcodes import Language as LangCode

from lxml import etree as ET

from gamslib.datacite.models.common import (
    AbstractDataCiteElement,
    DATACITE_NS,
    NSMAP,
    XML_NS,
    LocalizedString,
)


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

        self.subject = self.normalize_whitespace(self.subject) if self.subject else None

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


__all__ = ["Description", "Language", "Rights", "Subject"]
