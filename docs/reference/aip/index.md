# The aip sub package

This sub package is used to transform SIP packages to AIP packages 
for the GAMS repository.


The core module is [`sip_to_invenio.py`](sip_to_invenio.md), 
which provides the `sip_to_invenio` function, which will 
transform a SIP to a GAMS specific AIP.

[`invenio_aip.py`](invenio_aip.md) contains InvenioAIP class with some helper classes. 

[`aip_validator.py`](aip_validator.md) provides the code for AIP validation.

[`allowed_formats.py`](allowed_formats.md) provides a list of allowed formats and 
    functions to check if a format is allowed in GAMS.

For quick testing, the sup package contains a `cli.py` which 
can be used to generate an AIP package manually. 
This should not be used in for normal work, as the AIP creation
only makes sense in the context of an ingesting tool, which 
uses this package.