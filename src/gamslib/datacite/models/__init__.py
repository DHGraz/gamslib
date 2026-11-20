"""Public DataCite model exports.

The domain-specific modules are the canonical implementation. This package keeps
an explicit public import surface for the DataCite model types.

The important classes are:
- DataCite: The root element of the DataCite XML document. This is, what you normally want 
  to use to create a DataCite record.
- Metadata: The root element of the DataCite JSON document.

The module also exports some Module-level constants.
"""

from gamslib.datacite.models.common import (
    AbstractDataCiteElement,
    DATACITE_NS,
    DATACITE_SCHEMA_URL,
    DEFAULT_PUBLISHER,
    Date,
    LocalizedString,
    NSMAP,
    Title,
    XML_NS,
    XSI_NS,
)
from gamslib.datacite.models.identifiers import (
    Award,
    Funder,
    Funding,
    Identifier,
    IdentifierScheme,
    ResourceType,
)
from gamslib.datacite.models.people import (
    Affiliation,
    Contributor,
    Creator,
    NameIdentifier,
    PersonOrOrg,
)
from gamslib.datacite.models.record import (
    Access,
    AccessEmbargo,
    DataCite,
    FileEntry,
    Files,
    Metadata,
)
from gamslib.datacite.models.descriptive import (
    Description,
    Language,
    Rights,
    Subject,
)

__all__ = [
    "DATACITE_NS",
    "DATACITE_SCHEMA_URL",
    "DEFAULT_PUBLISHER",
    "NSMAP",
    "XML_NS",
    "XSI_NS",
    "AbstractDataCiteElement",
    "Access",
    "AccessEmbargo",
    "Affiliation",
    "Award",
    "Contributor",
    "Creator",
    "DataCite",
    "Date",
    "Description",
    "FileEntry",
    "Files",
    "Funder",
    "Funding",
    "Identifier",
    "IdentifierScheme",
    "Language",
    "LocalizedString",
    "Metadata",
    "NameIdentifier",
    "PersonOrOrg",
    "ResourceType",
    "Rights",
    "Subject",
    "Title",
]
