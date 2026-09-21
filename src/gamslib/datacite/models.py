"""
Models for creating, managing and validating DataCite record elements.

All elements have a as_dict() method to return a dictionary representation
suitable for the DataCite API.
"""

from dataclasses import dataclass, field
import datetime
import re
from typing import ClassVar

import pycountry
from langcodes import Language as LangCode


@dataclass
class IdentifierScheme:
    "A class representing an identifier scheme."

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

    def as_dict(self) -> dict:
        "Return a dictionary representation of the IdentifierScheme object."
        return {
            "identifier": self.identifier,
            "scheme": self.scheme,
        }


@dataclass
class Funder:
    "A class representing a funder."

    id: str | None = None
    name: str | None = None

    def __post_init__(self):
        "Validate the Funder object after initialization."
        if not self.id and not self.name:
            raise ValueError("At least one of id or name must be provided.")

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Funder object."
        data = {
            "id": self.id,
            "name": self.name,
        }
        return data


@dataclass
class Award:
    "A class representing an award."

    id: str | None = None
    title: str | None = None
    number: str | None = None
    identifiers: list[IdentifierScheme] = field(default_factory=list)

    def __post_init__(self):
        "Validate the Award object after initialization."
        if not self.id or (not self.title and not self.number):
            raise ValueError("At least one of id or title and number must be provided.")

        # TODO: More validation:
        # The award subfield is intended to be either linked to a customizable vocabulary
        # sourced from the OpenAIRE grant database, or specified explicitly to allow
        # linking to grants not provided by the grant database.

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Award object."
        data = {
            "id": self.id,
            "title": self.title,
            "number": self.number,
            "identifiers": [identifier.as_dict() for identifier in self.identifiers],
        }
        return data


@dataclass
class Funding:
    "A class representing a funding reference."

    funder: Funder
    award: Award | None = None

    # TODO: Add validation
    # The funder subfield is intended to be linked to a customizable vocabulary
    # from Open Funder Registry or ROR.

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Funding object."
        data = {
            "funder": self.funder.as_dict(),
            "award": self.award.as_dict() if self.award else None,
        }
        return data


@dataclass
class PersonOrOrg:
    "A class representing a person or an organization, with methods to parse names and identifiers."

    entity_type: str | None = None
    given_name: str | None = None
    family_name: str | None = None
    name: str | None = None
    identifiers: list[tuple[str, str]] = field(default_factory=list)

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
        if self.entity_type not in ["personal", "organizational"]:
            raise ValueError(
                f"Invalid entity_type: {self.entity_type}. Must be 'personal' or 'organizational'."
            )
        if self.entity_type == "personal":
            if not self.given_name or not self.family_name:
                raise ValueError("Personal type must have given_name and family_name.")
            if self.name is None:
                self.name = f"{self.family_name}, {self.given_name}"
        else:
            if not self.name:
                raise ValueError("Organizational type must have name.")
            if self.given_name or self.family_name:
                raise ValueError(
                    "Organizational type must not have given_name or family_name."
                )

    def as_dict(self) -> dict:
        "Return a dictionary representation of the PersonOrOrg object."
        data = {
            "type": self.entity_type,
            "given_name": self.given_name,
            "family_name": self.family_name,
            "name": self.name,
        }
        if self.identifiers:
            data["identifiers"] = [
                {"scheme": scheme, "value": value} for scheme, value in self.identifiers
            ]
        return data

    def add_identifier(self, identifier_type: str, identifier_value: str):
        """Add an identifier to the PersonOrOrg object.

        Args:
            identifier_type (str): The type of the identifier (e.g., "ORCID", "GND", "ROR").
            identifier_value (str): The value of the identifier.
        Raises:
            ValueError: If the identifier type is not allowed for the entity type.
        """
        if (
            self.entity_type == "personal"
            and identifier_type not in self.PERSONAL_ALLOWED
        ):
            raise ValueError(
                f"Invalid identifier type for personal: {identifier_type}. "
                f"Must be one of {self.PERSONAL_ALLOWED} ."
            )
        if (
            self.entity_type == "organizational"
            and identifier_type not in self.ORGANIZATIONAL_ALLOWED
        ):
            raise ValueError(
                f"Invalid identifier type for organizational: {identifier_type}. "
                f"Must be one of {self.ORGANIZATIONAL_ALLOWED} ."
            )
        self.identifiers.append((identifier_type, identifier_value))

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
class Creator:
    "A class representing a creator."

    person_or_org: PersonOrOrg
    role: str | None = None
    affiliations: list = field(default_factory=list)

    def add_affiliation(self, affiliation_id: str = "", name: str = ""):
        "Add an affiliation to the Creator object."
        if not affiliation_id and not name:
            raise ValueError("At least one of affiliation_id or name must be provided.")
        self.affiliations.append((affiliation_id, name))

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Creator object."
        data = {
            "person_or_org": self.person_or_org.as_dict(),
            "role": self.role,
            "affiliations": [],
        }
        for affiliation_id, aff_name in self.affiliations:
            if affiliation_id or aff_name:
                data["affiliations"].append({"id": affiliation_id, "name": aff_name})
        return data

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
            creator.add_affiliation(
                affiliation_id=affiliation.get("id", ""),
                name=affiliation.get("name", ""),
            )
        return creator


@dataclass
class Rights:
    "A class representing rights information."

    rights_id: str | None = None
    title: str | None = None
    description: str | None = None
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

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Rights object."
        data = {
            "id": self.rights_id,
            "title": self.title,
            "description": self.description,
            "link": self.link,
        }
        return data

    @classmethod
    def from_sip_entry(cls, sip_rights: str):
        """Create a Rights object from a SIP rights entry.

        Args:
            sip_rights (str): The SIP rights entry, which can be something like
            "CC-BY-4.0" or "https://creativecommons.org/licenses/by/4.0/".
        """
        m = re.match(r"^(.*?)\((.*)\)$", sip_rights)
        if m:
            title, link = m.groups()
            return cls(title=title.strip(), link=link.strip())
        return cls(title=sip_rights.strip())


@dataclass
class Subject:
    "A class representing a subject."

    subject_id: str | None = None
    subject: str | None = None

    def __post_init__(self):
        if not self.subject_id and not self.subject:
            raise ValueError("At least one of id or subject must be provided.")
        if self.subject_id is not None and self.subject is not None:
            raise ValueError("Only one of subject_id or subject can be provided.")

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Subjects object."
        data = {
            "id": self.subject_id,
            "subject": self.subject,
        }
        return data


@dataclass
class Language:
    "A class representing a language."

    language_id: str | None = None

    def __post_init__(self):
        "Validate the Language object after initialization."
        if self.language_id is not None:
            code = pycountry.languages.get(alpha_3=self.language_id)
            if code is None:
                raise ValueError(f"Invalid ISO 639-3 code: {self.language_id}")

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Language object."
        data = {
            "id": self.language_id,
        }
        return data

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
class Metadata:
    "A class representing the subset of metadata for a DataCite record, we can provide."

    # required
    resource_type_id: str
    title: str
    publication_date: str | None = None
    creators: list = field(default_factory=list)
    # optional
    publisher: str = "GAMS - Geisteswissenschaftliches Asset Management System"
    description: str = ""
    rights: list[Rights] = field(default_factory=list)
    contributors: list = field(default_factory=list)
    subjects: list[Subject] = field(default_factory=list)
    languages: list = field(default_factory=list)
    alternative_identifiers: list[dict[str, str]] = field(default_factory=list)
    fundings: list[Funding] = field(default_factory=list)

    def __post_init__(self):
        self.title = self.title.strip()
        if self.title == "":
            raise ValueError("Title must not be empty.")
        if self.publication_date is None:
            self.publication_date = datetime.datetime.now(tz=datetime.UTC).strftime(
                "%Y-%m-%d"
            )

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Metadata object."
        # At least one contributor is required by DataCite, but we normally set
        # contributors after initialization so we cannot validate in __post_init__.
        # This is why we do it here.
        if not self.creators:
            raise ValueError("At least one creator is required.")
        data = {
            "resource_type_id": {"id": self.resource_type_id},
            "title": self.title,
            "publication_date": self.publication_date,
            "creators": [creator.as_dict() for creator in self.creators],
            "description": self.description,
            "publisher": self.publisher,
            "rights": [right.as_dict() for right in self.rights],
            "contributors": [
                contributor.as_dict() for contributor in self.contributors
            ],
            "subjects": [subject.as_dict() for subject in self.subjects],
            "languages": [language.as_dict() for language in self.languages],
            # It seems that in the API format this is called 'pids' instead of
            # 'alternative_identifiers'.
            # https://inveniordm.docs.cern.ch/reference/rest_api_drafts_records/#providing-your-own-pid
            "pids": self._alternative_identifiers_as_pids(),
            "fundings": [funding.as_dict() for funding in self.fundings],
        }

        return data

    def add_creators(self, all_creators: str):
        "Add creators to the metadata."
        creators = [c.strip() for c in all_creators.split(";") if c.strip()]
        for creator in creators:
            self.creators.append(Creator.from_sip_entry(creator))

    def add_subject(self, subject_id: str | None = None, subject: str | None = None):
        """Add a subject to the metadata.

        Either a subject_id or a subject must be provided.

        Args:
            subject_id (str): The identifier for the subject. typically an
                URI or a controlled vocabulary term.
            subject (str): A custom keyword.
        Raises:
            ValueError: If neither subject_id nor subject is provided, or if
                both are provided.
        """
        self.subjects.append(Subject(subject_id=subject_id, subject=subject))

    def set_rights(self, rights: str):
        "Set the rights for the metadata."
        for entry in rights.split(";"):
            self.rights.append(Rights.from_sip_entry(entry.strip()))

    def set_languages(self, languages: str):
        "Set the languages for the metadata."
        if not languages:
            return

        for lang in languages.split(";"):
            stripped_lang = lang.strip()
            if not stripped_lang:
                continue
            self.languages.append(Language.from_bcp47(stripped_lang))

    def add_alternative_identifier(self, identifier: str, scheme: str):
        "Add an alternative identifier to the metadata."
        self.alternative_identifiers.append(
            IdentifierScheme(identifier=identifier, scheme=scheme)
        )

    def add_funding(self, funder: Funder, award: Award | None = None):
        "Add a funding reference to the metadata."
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
class AccessEmbargo:
    "A class representing an embargo on access."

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

    def as_dict(self) -> dict:
        "Return a dictionary representation of the AccessEmbargo object."
        data = {
            "active": self.active,
            "until": self.until,
            "reason": self.reason,
        }
        return data


@dataclass
class Access:
    """A class representing access information.


    As default access to everything is public. This can be
    changed by changing values to "restricted".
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

    def as_dict(self) -> dict:
        "Return a dictionary representation of the Access object."
        data = {
            "record": self.record,
            "files": self.files,
            "embargo": self.embargo.as_dict() if self.embargo else None,
        }
        return data


@dataclass
class File:
    "A class representing a single file in a DataCite record."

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

    def as_dict(self) -> dict:
        "Return a dictionary representation of the File object."
        data = {
            "bucket_id": self.bucket_id,
            "mimetype": self.mimetype,
            "size": self.size,
            "key": self.key,
            "checksum": self.checksum,
            "metadata": self.metadata,
        }
        return data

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
class Files:
    "A class representing files in a DataCite record."

    # enabled: bool = False
    entries: dict[str, dict] = field(default_factory=dict)
    default_preview_id: str | None = None

    @property
    def enabled(self) -> bool:
        "Return True if there are any files in the Files object."
        return bool(self.entries)

    @property
    def default_preview(self) -> str | None:
        "Return the bucket_id of the default preview file, or None if there is no default preview."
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

    def as_bag_dict(self) -> dict:
        """Return a dictionary representation of the Files object in the format we use for Invenio

        This is, because for ingest we ingest the zipped bag and not the individual files.
        So we do not need to provide the individual files in the DataCite record.
        """
        data = {
            "enabled": self.enabled,
            "default_preview": self.default_preview,
        }
        return data

    def as_dict(self) -> dict:
        """Return a dict representation of the Files object containing the files.

        This is what should be used to ingests the contentFiles separately into the DataCite record.
        """
        data = {
            "enabled": self.enabled,
            "default_preview": self.default_preview,
            "entries": self.entries,
        }
        return data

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
            files.entries[file_obj.bucket_id] = file_obj.as_dict()
        return files


@dataclass
class DataCite:
    "A class representing a DataCite record."

    access: Access
    metadata: Metadata
    files: Files = None
    # files: dict = field(default_factory=dict)

    gams_id: str | None = None

    @classmethod
    def from_sip(cls, sip_json: dict):
        "Create a DataCite object from a SIP JSON dictionary."

        # Currently we set all access to public. If needed, this should be changed here
        access = Access("public", "public")
        metadata = Metadata(
            resource_type_id="Dataset",
            title=sip_json.get("title"),
            description=sip_json.get("description", ""),
        )
        metadata.add_creators(sip_json.get("creator", ""))
        metadata.set_rights(sip_json.get("rights"))
        metadata.set_languages(sip_json.get("lang"))
        gams_id = sip_json.get("recid")
        if gams_id is not None:
            metadata.add_alternative_identifier(identifier=gams_id, scheme="other")
        # TODO: should be add funding references by extratcting data from DC.xml?
        # TODO: We currently ommit subjects. We might extract subjects from DC.xml, but
        # as this contains a lot of nonsense, we decided not to use it for now.
        # metadata.add_subjects(subject=dc.get_subjects())

        # TODO: If we do not use deposit SIP bag, we need to extract the files from
        # the sip and provide this information for ingest. Best solution for this might
        # be to create an addtional file for each record
        files = Files.from_sip(
            sip_json.get("contentFiles", []),
            main_resource_id=sip_json.get("mainResource"),
        )
        return cls(access=access, metadata=metadata, files=files, gams_id=gams_id)

    def remove_content_file(self, dsid: str):
        "Remove a content file from the DataCite record."
        self.files.remove(dsid)

    def as_dict(self) -> dict:
        "Return a dictionary representation of the DataCite object."
        data = {
            "access": self.access.as_dict(),
            "metadata": self.metadata.as_dict(),
            "files": self.files.as_dict(),
        }
        return data
