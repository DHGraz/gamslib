# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.10.0] - 2026-11-26

## Changed

  - Remove formatdetect.magikadector (breaking)
  - Update all dependencies
  - Support Python 3.14. and 3.15

## [0.9.0] - 2026-11-26

## Changed

  - Add aip sub package
  - Refactor datacite sub package
  - Possibly breaking: rename sip.utils to sip.commons
  - Minor improvements to existing code
    
## [0.8.7] - 2026-08-31

## Changed

   - Add utils.read_from_bag
   - Total rewrite of the datacite subpackage
    
## [0.8.6] - 2026-06-05

## Changed
  - Add the datacite sub package
   
## [0.8.4] - 2026-05-12

## Changed
  - Proper handling of the optional Magika dependency.
  - Improved CI setup 


## [0.8.0] - 2026-05-06

## Changed

  - Add the validation sub package (currently only supports XML)
  - Used the new gams-xml-catalog to load XML resources (schemas)
  - formatdetect now provide PRONOM IDs
  - Rename project.toml to gamsproject.toml
  - Reorganize documentation
    - HTML-documentation no longer is part of the repo, but is created a Github Pages
    - Switched to zensical as documentation generator
  - Extend sip.json
    - Add puid (PRONOM ID) for each contentFile
    - Add checksums Array for each contentFile
    - Switch from CERN json-schema to a custom gams json schema with more strict 
      validation rules  

## [0.7.13] - 2026-04-13

### Changed

  - Breaking change: DSData now validates on every field assignment, not only on explicit validate() calls.
  - DSData assignments are now atomic: invalid updates raise ValueError and keep the previous value unchanged.
  - dspath security checks (relative path only, no traversal, no home shortcut) now also run immediately on assignment.

## [0.7.12]

# Changed

  - Final switch to Siegfried als default detector
   
## [0.7.11]

### Changed

   - Add the SiegfriedDetector class to formatdetect. This should be the default detector now.
   - Add a new field 'pronom_id' to FormatInfo

## [0.7.10]

### Changed

  - ObjectCSVManager now checks for missing and extra columns in object.csv and datastream.csv

## [0.7.9] - 2025-12-02

## Changed

  - Adding datastreams to CSVManager now leads to a Value Error if they are in the list of ids 
    to be ignored. This is a more generic way to avoid unwanted data streams, which also works, 
    if the forbidden ids are included in the datastreams.csv file by accident.
  - The list of illegal datastream ids can be extended via confuguration.

## [0.7.8] - 2025-12-02

### Changed
  
  * Update reference documentation
    Refactor objectcsv and objectdir modules:

    - dublincore.py: dc:creator is no longer a required element, as sometimes we do not know the creator
    - Change log level from warning to debug for non-object folder messages in find_object_folders()
    - clean up comments, improve formatting, and update function signatures for clarity.
    - Remove potential circular import (not very likely, that somewone imports gamslib that way, but still ...)
    
## [0.7.7] - 2025-12-01

### Changed

  * Refactor: New objectdir module now contains all objectdir related code
  * Add validation for objectdirs:
    * Check structure
    * Check if object dir name matches IDs in TEI and LIDO Files
    * Check if object dir name matches identifier in DC.xml
  * Underscores now are valid in datastream IDs
  * ObjectCSVManager now has a get_mainresource method 
  * Code cleanup  
  

## [0.7.6] - 2025-11-21

### Changed
   * Support for use_subjects_as_tags: create_csv, update_csv and create_csv_files have this new parameter
  
## [0.7.5] - 2025-11-21

### Changed

  * Add tags to object.csv
  
## [0.7.4] - 2025-11-19

### Changed

 * Add extract_id_from_tei() to objectcsv.utils
 * Add extract_id_from_lido() to objectcsv.utils
 * Add check_if_object_dir_matches_object_id() to objectcsv.utils

## [0.7.3] - 2025-11-19

### Changed

  * Allow uppercase letters in datastream ids
   
## [0.7.2] - 2025-11-11

  * Add sip.utils.is_bag function
  * Bump magika to 1.0.1
  * Improve tests
  * Fix .gitlab-ci.yml
   
## [0.7.1] - 2025-11-10

### Changed

  * Add more file names, which should not be treated as datastreams.

## [0.7.0] - 2025-10-16

### Changed
  * Add sip submodule 
  * Add Makefile
  * Add reference (API documentation)
    
## [0.6.1] - 2025-07-23

### Changed

  * Code cleanup
  * line in datastreams.csv are again saved sorted by dsid

## [0.6.0] - 2025-07-18

### Changed

  * Massively refactored. 
  * CSV handling was heavily rewritten: objectcsv was replaced by two new 
    classes: ObjectCSVManager and ObjectCollector
  * mainResource is set automatically for XML files
  * title for datastreams now contains the Type and Subtype. This was request from the
    front end people


## [0.5.0] - 2025-02-28

### Changed

   * Breaking change: The subtype property of FormatInfo classes 
     is no longer a string, but a formatinfo.SubType enum value.
     This gives more control about supported subtypes and avoids
     mistakes.


## [0.4.3] - 2025-02-20

### Changed

   * get_languages() in create_csv.py no longer supports data from DC.xml,
     because 'language' of the object does not say anything about the language
     of a data stream. 

## [0.4.2] - 2025-02-20

### Added

* Add a detect_languages to create_csv.py
  * Currently language(s) are taken from DC.xml
  * NLP based detection can be added later

## Removed

* Remove the 'funder' field from datastreams.csv, which was introduced 
  in 0.4.1, because it was highly redundant. 'funder' now is only
  supported in object.csv


## [0.4.1] - 2025-02-20

### Changed
* Add a 'funder' field to object.csv and datastreams.csv

## [0.4.0] - 2025-01-30

### Added

* A new subpackage formatdetect for file format identification 

### Changed

* project.toml has 2 new fields in the general table: format_detector and format_detector_url
* Add tags column to datastreams.csv
* Improve auto-detection for some csv columns
* The Configuration object in submodule projectconfiguration now must be obtained by calling
  the (cached) get_configuration() function

## [0.3.1] - 2025-01-09

### Changed

* Additional filename pattterns for autogenerating values  title and description are
    autogenerated 
* Default titles for media files (images, audio, video): 'Image|Audio|Video: DS ID'



## [0.3.0] - 2024-12-13

### Changed

- manage_csv.py: The collected csv files are now by default created 
   and expected in the current working directory and no longer in object_root
- collect_csv_data() output_dir ist now a required parameter: 
- Unify/simplify API
- manage_csv.collect_csv_data() now requires the output_dir parameter 
- When creating the csv files, some fields like title and description are
  autogenerated


## [0.2.6] - 2024-12-06

### Added

- CHANGELOG.md
- More tests

### Changed

- Extend pyproject.toml
  
