# The datacite sub package

This module provides classes to represent a DataCite record with all sub elements.

Normally you might only be interested in the 
`DataCite.from_sip(persistent_identifier, sip_data)` 
class method, which will return a DataCite Object containing all 
metadata derived from sip.json and some defaults.

  - `persistent_identifier` is required and should be a handle or DOI
          identifier.
  - `sip_data` is the dict representation of sip.json 

The DataCite class (and all other model classes) provide three methods
to serialize the data:

   - `as_invenio_dict`: Returns the datacite data in a form as exptect by the
     Invenio RDM API
   - `as_dict`: Returns JSON like data as definied in the DataCite schema
   - `as_xml`: Returns the DataCite data as lxml ElementTree node. The DataCite
     class provides an additional method `as_xml_str()`, which return the XML
     as string.  