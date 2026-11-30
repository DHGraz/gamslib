"""Record-level DataCite model classes.

Defines the following classes:
- Metadata: Represents the metadata for a DataCite record.
- AccessEmbargo: Represents an embargo on access to a DataCite record.
- Access: Represents access information for a DataCite record, including the
    access level for the record and its files, as well as an optional embargo.
- File: Represents a file associated with a DataCite record.
- Files: Represents a collection of files associated with a DataCite record.
- DataCite: Represents a DataCite record, including its metadata and access information.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field

from lxml import etree as ET

from gamslib.datacite.models.common import (
    DATACITE_NS,
    DATACITE_SCHEMA_URL,
    DEFAULT_PUBLISHER,
    NSMAP,
    XSI_NS,
    AbstractDataCiteElement,
    Date,
    LocalizedString,
    Title,
)
from gamslib.datacite.models.descriptive import (
    Description,
    Language,
    Rights,
    Subject,
)
from gamslib.datacite.models.identifiers import (
    Award,
    Funder,
    Funding,
    Identifier,
    ResourceType,
)
from gamslib.datacite.models.people import (
    Creator,
    PersonOrOrg,
)


# pylint: disable=too-many-instance-attributes, too-many-public-methods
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
            "formats": [self.format],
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
                    "alternateIdentifier": "other"
                    if alt_id.scheme is None
                    else alt_id.identifier,
                    "alternateIdentifierType": alt_id.scheme,
                }
                for alt_id in self.alternative_identifiers
            ],
            "fundingReferences": [funding.as_dict() for funding in self.fundings],
            "dates": [date.as_dict() for date in self.dates],
            # We do not have relatedIdentifiers in our metadata, but we will add the element
            # to the JSON anyway, so that it is valid.
            "relatedIdentifiers": [],
            # We do not have geoLocations in our metadata, but we will add the element to the
            # JSON anyway, so that it is valid.
            "geoLocations": [],
            # We do not have relatedItems in our metadata, but we will add the element to the
            # JSON anyway, so that it is valid.
            "relatedItems": [],
            # We do not have sizes in our metadata, but we will add the element to the JSON
            # anyway, so that it is valid.
            "sizes": [],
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
        version = ET.SubElement(el, f"{{{DATACITE_NS}}}version")
        version.text = self.version
        formats_el = ET.SubElement(el, f"{{{DATACITE_NS}}}formats")
        resource_format = ET.SubElement(formats_el, f"{{{DATACITE_NS}}}format")
        resource_format.text = self.format
        contributors_el = ET.SubElement(el, f"{{{DATACITE_NS}}}contributors")
        for contributor in self.contributors:
            contributor.as_xml(contributors_el)
        for description in self.descriptions:
            description.as_xml(el)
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
        subjects_el = ET.SubElement(el, f"{{{DATACITE_NS}}}subjects")
        for subject in self.subjects:
            subject.as_xml(subjects_el)
        fundings_el = ET.SubElement(el, f"{{{DATACITE_NS}}}fundingReferences")
        for funding in self.fundings:
            funding.as_xml(fundings_el)
        alt_ids_el = ET.SubElement(el, f"{{{DATACITE_NS}}}alternateIdentifiers")
        for alt_id in self.alternative_identifiers:
            alt_id.as_xml(alt_ids_el, "alternateIdentifier")
            if not alt_id.scheme:
                purl_el = ET.SubElement(el, f"{{{DATACITE_NS}}}purl")
                purl_el.text = alt_id.identifier
        # We do not have relatedItems in our metadata, but we will add the element
        # to the XML anyway, so that it is valid.
        ET.SubElement(el, f"{{{DATACITE_NS}}}relatedItems")
        # We do not have geoLocations in our metadata, but we will add the element
        # to the XML anyway, so that it is valid.
        ET.SubElement(el, f"{{{DATACITE_NS}}}geoLocations")
        # We do not have sizes in our metadata, but we will add the element
        # to the XML anyway, so that it is valid.
        ET.SubElement(el, f"{{{DATACITE_NS}}}sizes")
        # We do not have relatedIdentifiers in our metadata, but we will add the element
        # to the XML anyway, so that it is valid.
        ET.SubElement(el, f"{{{DATACITE_NS}}}relatedIdentifiers")
        publisher_el = ET.SubElement(el, f"{{{DATACITE_NS}}}publisher")
        publisher_el.text = self.publisher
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
            if isinstance(languages, list):
                for lang in languages:
                    stripped_lang = lang.strip()
                    if not stripped_lang:
                        continue
                    self.languages.append(Language.from_bcp47(stripped_lang))
            else:  # we assume it's a string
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
        if not scheme:
            scheme = "other"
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
        self.reason = self.normalize_whitespace(self.reason)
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
class FileEntry(AbstractDataCiteElement):
    """A class representing a single file in a DataCite record.

    Args:
        bucket_id (str): The bucket identifier.
        checksum (str): The checksum of the file in the
            form <algorithm>:<value>. Currently e use sha256
        key (str): The filepath of the file.
        mimetype (str): The mimetype of the file.
        size (int): The size in bytes of the file.
        metadata (dict[str, str]): A dictionary of additional metadata for
            the file.  We will use this to store
            puid, title, description, creator, rights and languages. Might also
            be used to store things like width and height.
    """

    bucket_id: str  # (1) 	The bucket identifier.
    checksum: str  # (1) 	The checksum of the file in the form <algorithm>:<value>.
    key: str  # (1) 	The filepath of the file.
    mimetype: str  # (1) 	The mimetype of the file.
    size: int  # (1) 	The size in bytes of the file.
    metadata: dict[str, str]  # (1) 	A dictionary of metadata for the file. Optional.

    # these are in the Invenio schema, but I'm rather sure they a invenio
    # specific and do not make sense in general. I leave them here for
    # documentation purposes, but they are not used in the code.
    # created: str  # (1)
    # file_id: str  # (1) 	The file identifier.
    # links: dict  # (1) 	The link to the file. ????
    # status: str  # (1) 	The status of the file. (completed|pending)
    # storage_class: str  # (1)  The storage class of the file.
    #                            (STANDARD|STANDARD_IA|GLACIER|DEEP_ARCHIVE)
    # updated: str  # (1) 	The last updated date of the file.
    # version_id: str  # (1) 	The version identifier of the file.

    @classmethod
    def _get_preferred_checksum(cls, checksums: list[str] | None) -> str | None:
        """Return the preferred checksum (currently sha256) in the form <algorithm>:<value>.

        If no sha256 checksum is found, return the first checksum in the list of checksums
        contained in the original sip.json.
        """
        preferred_order = ["sha256", "sha512", "md5", "sha1"]
        checksum_dict = {}
        for key, value in (checksum.split(None, 1) for checksum in checksums or []):
            checksum_dict[key] = value
        for algorithm in preferred_order:
            if algorithm in checksum_dict:
                return f"{algorithm}:{checksum_dict[algorithm]}"
        return None

    def as_invenio_dict(self) -> dict:
        """Get a dictionary representation of the File object in Invenio RDM format.

        Returns:
            dict: A dictionary representation of the File object in Invenio RDM format.
        """
        data = {
            "bucket_id": self.bucket_id,
            "checksum": self.checksum,
            "mimetype": self.mimetype,
            "size": self.size,
            "key": self.key,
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
            sip_data (dict): The SIP file entry
        """
        metadata = {
            "title": sip_data.get("title", ""),
            "description": sip_data.get("description", ""),
            "creator": sip_data.get("creator", ""),
            "rights": sip_data.get("rights", ""),
            "languages": ";".join(sip_data.get("lang", [])),
            "puid": sip_data.get("puid"),
        }
        key = sip_data["bagpath"]
        if key.startswith("data/content/"):
            key = key.replace("data/content/", "data/")
        data = cls(
            bucket_id=sip_data["dsid"],
            mimetype=sip_data["mimetype"],
            size=sip_data["size"],
            key=key,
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

    # entries is a little tricky: It is an optional element
    # of the Invenio format, but it is not part of the DataCite schema.
    # It is important for non-zipped buckets, but as
    # we use zipped bags, this field might be problematic when
    # ingesting, so we do not include it currently in the as_invenio_dict()
    # method.
    # Nevertheless, we will keep it for now, as it is a nice place
    # to keep metadata about the files, and it might become useful
    # for future invenio versions.
    # entries: list[FileEntry] = field(default_factory=list)
    entries: dict[str, FileEntry] = field(default_factory=dict)

    @property
    def enabled(self) -> bool:
        "True if there are any files in the Files object."
        return bool(self.entries)

    @property
    def default_preview(self) -> str | None:
        "Return the key of the preferred preview file, if any. Otherwise return None."
        # file_keys = [Path(entry.key).name for entry in self.entries]
        if (
            self.default_preview_id is not None
            and self.default_preview_id in self.entries
        ):
            return self.default_preview_id.replace("data/content/", "data/")
        return None

    def remove(self, key: str):
        """Remove a content file from the Files object.

        Args:
            key (str): The key (=path in bag) of the file to remove.
        Raises:
            ValueError: If the file with the given key is not found in the Files object
        """
        if key in self.entries:
            self.entries.pop(key)
        else:
            raise ValueError(
                f"Content file with key '{key}' not found in Files object."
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
            file_obj = FileEntry.from_sip_entry(content_file)
            files.entries[file_obj.key] = file_obj
            # files.entries[file_obj.bucket_id] = file_obj.as_invenio_dict()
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


__all__ = ["Access", "AccessEmbargo", "DataCite", "FileEntry", "Files", "Metadata"]
