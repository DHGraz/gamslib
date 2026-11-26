# The `datacite.models` module

These are the models used to represent Datacite Metadata. 
They do not fully implement the Datacite standard, but only
parts we use in GAMS. The only class you will normally have to 
deal with is `DataCite`.

```python
from gamslib.datacite.models import DataCite 

datacite = DataCite.from_sip("obj_persistentidentifier", sip_json)
```

::: gamslib.datacite.models.DataCite

::: gamslib.datacite.models.AbstractDataCiteElement
::: gamslib.datacite.models.Access
::: gamslib.datacite.models.AccessEmbargo
::: gamslib.datacite.models.Affiliation
::: gamslib.datacite.models.Award
::: gamslib.datacite.models.Contributor
::: gamslib.datacite.models.Creator
::: gamslib.datacite.models.Date
::: gamslib.datacite.models.Description
::: gamslib.datacite.models.FileEntry
::: gamslib.datacite.models.Files
::: gamslib.datacite.models.Funder
::: gamslib.datacite.models.Funding
::: gamslib.datacite.models.Identifier
::: gamslib.datacite.models.IdentifierScheme
::: gamslib.datacite.models.Language
::: gamslib.datacite.models.LocalizedString
::: gamslib.datacite.models.Metadata
::: gamslib.datacite.models.NameIdentifier
::: gamslib.datacite.models.PersonOrOrg
::: gamslib.datacite.models.Rights
::: gamslib.datacite.models.ResourceType
::: gamslib.datacite.models.Subject
::: gamslib.datacite.models.Title