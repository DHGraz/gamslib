# AIP format

The AIP format we use for GAMS is an implementation of the 
[Research Data Repository Interoperability WG Final Recommendations](https://zenodo.org/records/2657354).

The directory layout:

```
|-- bag-info.txt
|-- bagit.txt
|-- manifest-sha256.txt
|-- tagmanifest-sha256.txt
|-- data
│   |-- DC.xml
│   |-- [other content files]
|-- metadata
    |-- datacite.json
    |-- datacite.xml
    |-- file-inventory.json
```

The only difference to the RDR specification is `metadata/file-inventory.jsaon`, which 
contains  metadatadata about all content files in the package.


```
{
    "data/DC.xml": {
        "bucket_id": "DC.xml",
        "title": "Dublin Core Metadata",
        "description": "Dublin Core meta data in XML format for this object.",
        "creator": "Ofenauer, Johanna",
        "rights": "Creative Commons BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0)",
        "languages": [
            "de",
            "en"
        ],
        "size": 1417,
        "checksum": "sha256:6717ff3a19219414ba2830252db1774ad843a8e27c192a25b882ad7de8ec57a5",
        "mimetype": "text/xml",
        "puid": "fmt/101"
    },
    ...
}
```             