"Tests for the ObjectCSVManager class in objectcsvmanager.py."

import copy
import csv
import dataclasses
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from gamslib.objectcsv.dsdata import DSData
from gamslib.objectcsv.objectcsvmanager import (
    DS_CSV_FILENAME,
    OBJ_CSV_FILENAME,
    DATASTREAM_FILES_TO_IGNORE,
    ObjectCSVManager,
    InvalidCSVFileError,
)
from gamslib.objectcsv.objectdata import ObjectData
from gamslib.projectconfiguration import MissingConfigurationException


# pylint: disable=protected-access

def test_init_empty_objdir(tmp_path):
    """Test initialization with an empty object directory."""
    manager = ObjectCSVManager(tmp_path)
    assert manager.obj_dir == tmp_path
    assert manager.object_id == tmp_path.name
    # Initially, no object data or datastreams should be set
    assert manager._object_data is None
    assert manager.get_object() is None
    assert manager._datastream_data == []
    assert not list(manager.get_datastreamdata())



def test_init_with_nonexistent_objdir(tmp_path):
    """Test initialization with a non-existent object directory."""
    non_existing_dir = tmp_path / "non_existent_directory"

    with pytest.raises(FileNotFoundError):
        ObjectCSVManager(non_existing_dir)


def test_init_with_existing_csvs(tmp_path, objdata, dsdata):
    """Test initialization with existing object.csv and datastreams.csv files."""
    obj_csv_file = tmp_path / "object.csv"
    ds_csv_file = tmp_path / "datastreams.csv"

    # Create object.csv
    with open(obj_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=objdata.fieldnames())
        writer.writeheader()
        writer.writerow(dataclasses.asdict(objdata))

    # Create datastreams.csv
    with open(ds_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=DSData.fieldnames())
        writer.writeheader()
        writer.writerow(dataclasses.asdict(dsdata))

    manager = ObjectCSVManager(tmp_path)
    assert manager.get_object() == objdata
    assert manager._datastream_data == [dsdata]


def test_set_object(tmp_path, objdata):
    """Test setting the object data."""
    manager = ObjectCSVManager(tmp_path)
    manager.set_object(objdata)
    assert manager.get_object() == objdata

    # objdata can only be set once
    with pytest.raises(ValueError):
        manager.set_object(objdata)


def test_merge_object(tmp_path, objdata):
    """Test merging object data."""
    manager = ObjectCSVManager(tmp_path)
    manager.merge_object(objdata)
    assert manager.get_object() == objdata

    new_obj_data = copy.deepcopy(objdata)
    new_obj_data.title = "New title"
    manager.merge_object(new_obj_data)
    assert manager.get_object() == new_obj_data


def test_get_object(tmp_path):
    """Test getting the object data."""
    manager = ObjectCSVManager(tmp_path)
    assert manager.get_object() is None


def test_add_datastream(tmp_path, dsdata):
    """Test adding a datastream."""
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(dsdata)
    assert len(manager._datastream_data) == 1
    datastreams = list(manager.get_datastreamdata())
    assert len(datastreams) == 1
    assert datastreams[0] == dsdata

    with pytest.raises(ValueError):
        manager.add_datastream(dsdata)


@pytest.mark.parametrize(
    "filename",
    [
        "object.csv",
        "datastreams.csv",
        ".DS_Store",
        "Thumbs.db",
    ],
)
def test_add_datastream_with_ignored_filename(tmp_path, dsdata, filename):
    """Test that add_datastream raises ValueError for files which should never be added."""
    manager = ObjectCSVManager(tmp_path)
    dsdata.dsid = filename
    with pytest.raises(ValueError, match="not allowed"):
        manager.add_datastream(dsdata)


def test_datastream_csv_with_missing_column(tmp_path):
    """Creation of ObjectCSVManager should fail if in datastreams.csv a column is missing."""
    # make dicts with all fields as keys and <fieldname>_value as values
    dsdata = {name: f"name: {name}_value" for name in DSData.fieldnames()}
    # archivalPolicy only allows defined values
    objdata = {name: f"name: {name}_value" for name in ObjectData.fieldnames() if name != "archivalPolicy"}
    objdata["archivalPolicy"] = "DEFAULT"
    # remove one column from the dcsv file
    del dsdata["mimetype"]
    obj_ds_file = tmp_path / "object.csv"
    ds_csv_files = tmp_path / "datastreams.csv"
    # write the invalid datastreams.csv file
    ds_csv_files_content = [
        ",".join(DSData.fieldnames()),
        ",".join(dsdata.values()),
    ]
    ds_csv_files.write_text("\n".join(ds_csv_files_content) + "\n")
    # write the valid object.csv file
    obj_ds_file_content = [
        ",".join(ObjectData.fieldnames()),
        ",".join(objdata.values()),
    ]
    obj_ds_file.write_text("\n".join(obj_ds_file_content) + "\n")

    with pytest.raises(InvalidCSVFileError, match=r"Missing comma in line 2."):
        ObjectCSVManager(tmp_path)

def test_datastream_csv_with_extra_column(tmp_path):
    """Creation of ObjectCSVManager should fail if in datastreams.csv has an extra column."""
    # make dicts with all fields as keys and <fieldname>_value as values
    dsdata = {name: f"name: {name}_value" for name in DSData.fieldnames()}
    dsdata["extra_column"] = "extra_value"
    objdata = {name: f"name: {name}_value" for name in ObjectData.fieldnames()}
    objdata["archivalPolicy"] = "DEFAULT"
    # add one column to the ds.csv file
    dsdata["extra_column"] = "extra_value"
    obj_ds_file = tmp_path / "object.csv"
    ds_csv_files = tmp_path / "datastreams.csv"
    # write the invalid datastreams.csv file
    ds_csv_files_content = [
        ",".join(DSData.fieldnames()),
        ",".join(dsdata.values()),
    ]
    ds_csv_files.write_text("\n".join(ds_csv_files_content) + "\n")
    # write the valid object.csv file
    obj_ds_file_content = [
        ",".join(ObjectData.fieldnames()),
        ",".join(objdata.values()),
    ]
    obj_ds_file.write_text("\n".join(obj_ds_file_content) + "\n")

    with pytest.raises(InvalidCSVFileError, match=r"Extra comma in line 2."):
        ObjectCSVManager(tmp_path)

def test_object_csv_with_missing_column(tmp_path):
    """Creation of ObjectCSVManager should fail if in object.csv a column is missing."""
    # make dicts with all fields as keys and <fieldname>_value as values
    dsdata = {name: f"name: {name}_value" for name in DSData.fieldnames()}
    objdata = {name: f"name: {name}_value" for name in ObjectData.fieldnames()}
    # remove one column from the object.csv file
    del objdata["source"]
    obj_ds_file = tmp_path / "object.csv"
    ds_csv_files = tmp_path / "datastreams.csv"
    # write the invalid csv files
    ds_csv_files_content = [
        ",".join(DSData.fieldnames()),
        ",".join(dsdata.values()),
    ]
    ds_csv_files.write_text("\n".join(ds_csv_files_content) + "\n")
    # write the valid object.csv file
    obj_ds_file_content = [
        ",".join(ObjectData.fieldnames()),
        ",".join(objdata.values()),
    ]
    obj_ds_file.write_text("\n".join(obj_ds_file_content) + "\n")

    with pytest.raises(InvalidCSVFileError, match=r"Missing comma in line 2."):
        ObjectCSVManager(tmp_path)

def test_object_csv_with_extra_column(tmp_path):
    """Creation of ObjectCSVManager should fail if in object.csv has an extra column."""
    # make dicts with all fields as keys and <fieldname>_value as values
    dsdata = {name: f"name: {name}_value" for name in DSData.fieldnames()}
    objdata = {name: f"name: {name}_value" for name in ObjectData.fieldnames()}
    # add one column to the object.csv file
    objdata["extra_column"] = "extra_value"
    obj_ds_file = tmp_path / "object.csv"
    ds_csv_files = tmp_path / "datastreams.csv"
    # write the invalid csv files
    ds_csv_files_content = [
        ",".join(DSData.fieldnames()),
        ",".join(dsdata.values()),
    ]
    ds_csv_files.write_text("\n".join(ds_csv_files_content) + "\n")
    # write the valid object.csv file
    obj_ds_file_content = [
        ",".join(ObjectData.fieldnames()),
        ",".join(objdata.values()),
    ]
    obj_ds_file.write_text("\n".join(obj_ds_file_content) + "\n")

    with pytest.raises(InvalidCSVFileError, match=r"Extra comma in line 2."):
        ObjectCSVManager(tmp_path)


def test_add_datastream_replace_false_raises_on_duplicate(tmp_path, dsdata):
    """Test that add_datastream raises ValueError when duplicate exists and replace is False."""
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(dsdata)
    with pytest.raises(ValueError, match="already exists"):
        manager.add_datastream(dsdata, replace=False)


def test_add_datastream_replace_true_replaces_duplicate(tmp_path, dsdata):
    """Test that add_datastream replaces existing datastream when replace is True."""
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(dsdata)

    new_dsdata = copy.deepcopy(dsdata)
    new_dsdata.title = "Updated title"
    manager.add_datastream(new_dsdata, replace=True)

    assert manager.count_datastreams() == 1
    assert manager._datastream_data[0].title == "Updated title"  # pylint: disable=protected-access


def test_add_datastream_multiple_different_ids(tmp_path, dsdata):
    """Test adding multiple datastreams with different IDs."""
    manager = ObjectCSVManager(tmp_path)
    ds1 = copy.deepcopy(dsdata)
    ds1.dsid = "DS1"

    ds2 = copy.deepcopy(dsdata)
    ds2.dsid = "DS2"

    manager.add_datastream(ds1)
    manager.add_datastream(ds2)

    assert manager.count_datastreams() == 2
    assert manager._datastream_data[0].dsid == "DS1"
    assert manager._datastream_data[1].dsid == "DS2"


def test_merge_datastream(tmp_path, dsdata):
    """Test merging datastream data."""
    manager = ObjectCSVManager(tmp_path)
    manager.merge_datastream(dsdata)
    assert len(manager._datastream_data) == 1
    assert manager._datastream_data[0] == dsdata

    new_ds_data = copy.deepcopy(dsdata)
    new_ds_data.title = "New title"
    manager.merge_datastream(new_ds_data)
    assert len(manager._datastream_data) == 1
    assert manager._datastream_data[0].dspath == dsdata.dspath
    assert manager._datastream_data[0].title == new_ds_data.title


def test_is_empty_when_empty(tmp_path):
    """Test if the manager is empty with no existing csv files."""
    manager = ObjectCSVManager(tmp_path)
    assert manager.is_empty()


def test_is_empty_when_not_empty(tmp_path, objdata, dsdata):
    """Test if the manager is not empty with existing csv files."""
    obj_csv_file = tmp_path / "object.csv"
    ds_csv_file = tmp_path / "datastreams.csv"

    # Create object.csv
    with open(obj_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=objdata.fieldnames())
        writer.writeheader()
        writer.writerow(dataclasses.asdict(objdata))

    # Create datastreams.csv
    with open(ds_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=DSData.fieldnames())
        writer.writeheader()
        writer.writerow(dataclasses.asdict(dsdata))

    manager = ObjectCSVManager(tmp_path)
    assert manager.is_empty() is False


def test_is_empty_on_empty_obj_csv(tmp_path, dsdata):
    """Test the is_empty method if object.csv only contains the header."""
    obj_csv_file = tmp_path / "object.csv"
    ds_csv_file = tmp_path / "datastreams.csv"

    obj_csv_file = tmp_path / "object.csv"
    ds_csv_file = tmp_path / "datastreams.csv"

    # Create object.csv
    with open(obj_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ObjectData.fieldnames())
        writer.writeheader()

    # Create datastreams.csv
    with open(ds_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=DSData.fieldnames())
        writer.writeheader()
        writer.writerow(dataclasses.asdict(dsdata))

    manager = ObjectCSVManager(tmp_path)
    assert manager.is_empty() is True


def test_is_empty_on_empty_ds_csv(tmp_path, objdata):
    """Test the is_empty method if datastreams.csv only contains the header."""
    obj_csv_file = tmp_path / "object.csv"
    ds_csv_file = tmp_path / "datastreams.csv"

    # Create object.csv
    with open(obj_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=objdata.fieldnames())
        writer.writeheader()
        writer.writerow(dataclasses.asdict(objdata))

    # Create datastreams.csv
    with open(ds_csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=DSData.fieldnames())
        writer.writeheader()

    manager = ObjectCSVManager(tmp_path)
    assert manager.is_empty() is True


def test_save_object_csv(tmp_path, objdata, dsdata):
    """Test saving object data to CSV."""
    manager = ObjectCSVManager(tmp_path)
    manager.set_object(objdata)
    manager.add_datastream(dsdata)
    manager.save()

    # Check if the file was created
    assert (tmp_path / OBJ_CSV_FILENAME).is_file()
    assert (tmp_path / DS_CSV_FILENAME).is_file()

    # Read back the data
    with open(tmp_path / OBJ_CSV_FILENAME, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        row = next(reader)
        assert row == dataclasses.asdict(objdata)
    with open(tmp_path / DS_CSV_FILENAME, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        row = next(reader)
        assert row == dataclasses.asdict(dsdata)


def test_validate(tmp_path, objdata, dsdata):
    """Test validation of object and datastream data."""
    manager = ObjectCSVManager(tmp_path)
    manager.set_object(objdata)
    manager.add_datastream(dsdata)

    assert manager.validate() is None  # Should not raise an exception


def test_validate_empty(tmp_path):
    """Test validation of empty object manager."""
    manager = ObjectCSVManager(tmp_path)
    with pytest.raises(ValueError, match="missing or empty"):
        manager.validate()


def test_validate_double_ds_id(tmp_path, objdata: ObjectData, dsdata: DSData):
    """Test if validation detects if a ds is not unique."""
    manager = ObjectCSVManager(tmp_path)
    manager.set_object(objdata)
    manager.add_datastream(dsdata)
    # as this is already handled in add_datastream, we have to cirumvent
    # the add_datastream validation
    new_dsdata = copy.deepcopy(dsdata)
    new_dsdata.dsid = "TEI2.xml"
    manager.add_datastream(new_dsdata)
    # change dsid in exsisting datastream
    manager._datastream_data[1].dsid = "TEI.xml"  # pylint: disable=protected-access

    with pytest.raises(ValueError, match="must be unique"):
        manager.validate()


def test_validate_invalid_object(tmp_path, objdata):
    """Test validation of invalid object data."""
    objdata.recid = ""  # Invalid recid

    manager = ObjectCSVManager(tmp_path)

    with pytest.raises(ValueError, match="missing or empty"):
        manager.validate()


def test_validate_invalid_datastream(dsdata):
    """Invalid datastream values should fail immediately on assignment."""
    with pytest.raises(ValueError, match="must not be empty"):
        dsdata.dsid = ""  # Invalid dsid


def test_fix_for_mainresource(tmp_path):
    """mainresource was renamed to mainResource.

    Wee added code which still works with the old name, but uses the new name.
    This test makes sure that it works like expected.
    """
    obj_dict = {
        "recid": "obj1",
        "title": "The title",
        "project": "The project",
        "description": "The description with ÄÖÜ",
        "creator": "The creator",
        "rights": "The rights",
        "publisher": "The publisher",
        "source": "The source",
        "objectType": "The objectType",
        "mainresource": "TEI.xml",
    }
    # write test data to file
    csv_file = tmp_path / "object.csv"
    with open(csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(obj_dict.keys()))
        writer.writeheader()
        writer.writerow(obj_dict)
    mgr = ObjectCSVManager(tmp_path)
    # read the object data
    data = mgr._read_object_csv()
    assert data.mainResource == "TEI.xml"


def test_guess_mainresource_single_xml(
    objcsvfile: Path, dsdata: DSData
):
    """Test the guess_mainresource method with a single XML file."""
    # Create an ObjectCSV instance
    oc = ObjectCSVManager(objcsvfile.parent)

    # Clear existing datastreams and add a single XML file
    oc.clear()

    # Add a DC.xml file which should be ignored
    dc_ds = copy.deepcopy(dsdata)
    dc_ds.dspath = "DC.xml"
    dc_ds.dsid = "DC.xml"
    dc_ds.mimetype = "application/xml"
    oc.add_datastream(dc_ds)

    # Add a TEI XML file which should be detected as main resource
    tei_ds = copy.deepcopy(dsdata)
    tei_ds.dspath = "TEI.xml"
    tei_ds.dsid = "TEI.xml"
    tei_ds.mimetype = "application/tei+xml"
    oc.add_datastream(tei_ds)

    # Add object data
    obj = ObjectData(recid=oc.object_id)
    oc.set_object(obj)

    # Test guessing the main resource
    oc.guess_mainresource()

    # Verify the object data was updated
    assert oc.get_object().mainResource == "TEI.xml"


def test_guess_mainresource_multiple_xml(
    objcsvfile: Path, dsdata: DSData
):
    """Test the guess_mainresource method with multiple XML files."""
    # Create an ObjectCSV instance
    oc = ObjectCSVManager(objcsvfile.parent)

    # Clear existing datastreams and add multiple XML files
    oc.clear()

    # Add an object data record
    obj = ObjectData(recid=oc.object_id)
    oc.set_object(obj)

    # Add several XML files
    xml_ds1 = copy.deepcopy(dsdata)
    xml_ds1.dspath = "file1.xml"
    xml_ds1.dsid = "FILE1"
    xml_ds1.mimetype = "application/xml"
    oc.add_datastream(xml_ds1)

    xml_ds2 = copy.deepcopy(dsdata)
    xml_ds2.dspath = "file2.xml"
    xml_ds2.dsid = "FILE2"
    xml_ds2.mimetype = "text/xml"
    oc.add_datastream(xml_ds2)

    # Test guessing the main resource - should return empty string for multiple XML files
    oc.guess_mainresource()

    # Verify object data mainResource was not set
    assert not oc.get_object().mainResource  # Should be empty


def test_guess_mainresource_no_xml(objcsvfile: Path, dsdata: DSData):
    """Test the guess_mainresource method with no XML files."""
    # Create an ObjectCSV instance
    oc = ObjectCSVManager(objcsvfile.parent)

    # Clear existing datastreams
    oc.clear()

    # Add an object data record
    obj = ObjectData(recid=oc.object_id)
    oc.set_object(obj)

    # Add a non-XML file
    non_xml_ds = copy.deepcopy(dsdata)
    non_xml_ds.dspath = "image.jpg"
    non_xml_ds.dsid = "IMG"
    non_xml_ds.mimetype = "image/jpeg"
    oc.add_datastream(non_xml_ds)

    # Test guessing the main resource - should return empty string for no XML files
    oc.guess_mainresource()

    # Verify object data mainResource was not set
    assert not oc.get_object().mainResource  # Should be empty


def test_count_datastreams_empty(tmp_path):
    """Test count_datastreams returns 0 when no datastreams are present."""
    manager = ObjectCSVManager(tmp_path)
    assert manager.count_datastreams() == 0


def test_count_datastreams_single(tmp_path, dsdata):
    """Test count_datastreams returns 1 after adding one datastream."""
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(dsdata)
    assert manager.count_datastreams() == 1


def test_count_datastreams_multiple(tmp_path, dsdata):
    """Test count_datastreams returns correct count after adding multiple datastreams."""
    manager = ObjectCSVManager(tmp_path)
    ds1 = copy.deepcopy(dsdata)
    ds2 = copy.deepcopy(dsdata)
    ds2.dsid = "DS2"
    ds2.dspath = "DS2.xml"
    manager.add_datastream(ds1)
    manager.add_datastream(ds2)
    assert manager.count_datastreams() == 2


def test_count_datastreams_after_clear(tmp_path, dsdata):
    """Test count_datastreams returns 0 after clearing datastreams."""
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(dsdata)
    manager.clear()
    assert manager.count_datastreams() == 0


def test_get_languages_empty(tmp_path):
    """Test get_languages returns empty list when there are no datastreams."""
    manager = ObjectCSVManager(tmp_path)
    assert manager.get_languages() == []


def test_get_languages_single_language(tmp_path, dsdata, monkeypatch):
    """Test get_languages returns the correct language for a single datastream."""
    # Patch utils.split_entry to just split on ';'
    monkeypatch.setattr("gamslib.objectcsv.utils.split_entry", lambda x: x.split(";"))
    ds = copy.deepcopy(dsdata)
    ds.lang = "deu"
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(ds)
    assert manager.get_languages() == ["deu"]


def test_get_languages_multiple_languages_single_ds(tmp_path, dsdata, monkeypatch):
    """Test get_languages returns all languages from a single datastream with multiple languages."""
    monkeypatch.setattr("gamslib.objectcsv.utils.split_entry", lambda x: x.split(";"))
    ds = copy.deepcopy(dsdata)
    ds.lang = "deu;eng"
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(ds)
    # Both languages should be present, order doesn't matter for single count
    langs = manager.get_languages()
    assert set(langs) == {"deu", "eng"}
    assert langs[0] in {"deu", "eng"}


def test_get_languages_multiple_datastreams(tmp_path, dsdata, monkeypatch):
    """Test get_languages returns languages ordered by frequency across datastreams."""
    monkeypatch.setattr("gamslib.objectcsv.utils.split_entry", lambda x: x.split(";"))
    ds1 = copy.deepcopy(dsdata)
    ds1.lang = "deu"
    ds2 = copy.deepcopy(dsdata)
    ds2.dsid = "DS2"
    ds2.dspath = "DS2.xml"
    ds2.lang = "eng"
    ds3 = copy.deepcopy(dsdata)
    ds3.dsid = "DS3"
    ds3.dspath = "DS3.xml"
    ds3.lang = "deu"
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(ds1)
    manager.add_datastream(ds2)
    manager.add_datastream(ds3)
    # "deu" appears twice, "eng" once, so "deu" should come first
    assert manager.get_languages() == ["deu", "eng"]


def test_get_languages_ignores_empty_lang(tmp_path, dsdata, monkeypatch):
    """Test get_languages ignores datastreams with empty lang."""
    monkeypatch.setattr("gamslib.objectcsv.utils.split_entry", lambda x: x.split(";"))
    ds1 = copy.deepcopy(dsdata)
    ds1.lang = ""
    ds2 = copy.deepcopy(dsdata)
    ds2.dsid = "DS2"
    ds2.dspath = "DS2.xml"
    ds2.lang = "eng"
    manager = ObjectCSVManager(tmp_path)
    manager.add_datastream(ds1)
    manager.add_datastream(ds2)
    assert manager.get_languages() == ["eng"]


def test_write_object_csv_creates_file(tmp_path, objdata):
    """Test that _write_object_csv creates object.csv with correct content."""
    manager = ObjectCSVManager(tmp_path)
    manager.set_object(objdata)
    manager._write_object_csv()
    csv_file = tmp_path / OBJ_CSV_FILENAME
    assert csv_file.is_file()
    with csv_file.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == dataclasses.asdict(objdata)


def test_write_object_csv_raises_if_exists(tmp_path, objdata):
    """Test that _write_object_csv raises FileExistsError if file exists and not ignoring."""
    manager = ObjectCSVManager(tmp_path)
    manager.set_object(objdata)
    # Create file first
    (tmp_path / OBJ_CSV_FILENAME).write_text("dummy", encoding="utf-8")
    with pytest.raises(FileExistsError):
        manager._write_object_csv()


def test_write_object_csv_overwrites_if_ignore_flag(tmp_path, objdata):
    """Test that _write_object_csv overwrites file if ignore_existing_csv_files is True."""
    manager = ObjectCSVManager(tmp_path, ignore_existing_csv_files=True)
    manager.set_object(objdata)
    csv_file = tmp_path / OBJ_CSV_FILENAME
    csv_file.write_text("dummy", encoding="utf-8")
    # Should not raise
    manager._write_object_csv()
    with csv_file.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0] == dataclasses.asdict(objdata)


def test_get_mainresource(objcsvfile: Path, dscsvfile: Path):
    """Test the get_mainresource method."""
    # we need dscsvfile fixture because the datastream files must exist
    assert dscsvfile.is_file()  # Ensure datastreams.csv exists
    obj_dir = objcsvfile.parent

    # Create an ObjectCSVManager instance
    obj_mgr = ObjectCSVManager(obj_dir)

    # Get the main resource
    main_resource = obj_mgr.get_mainresource()
    assert main_resource.dspath == "TEI.xml"


def test_get_mainresource_no_mainresource(objcsvfile: Path):
    """Test the get_mainresource method if no mainresource is set."""
    # we need dscsvfile fixture because the datastream files must exist

    obj_dir = objcsvfile.parent

    # Create an ObjectCSVManager instance
    obj_mgr = ObjectCSVManager(obj_dir)
    obj_mgr.get_object().mainResource = ""

    # Get the main resource
    main_resource = obj_mgr.get_mainresource()
    assert main_resource is None


def test_get_ds_ignore_list_nothing_from_config(tmp_path):
    """Test the get_ignore_list method with no values from configuration."""
    mgr = ObjectCSVManager(tmp_path)
    assert mgr._get_ds_ignore_list() == DATASTREAM_FILES_TO_IGNORE  #  pylint: disable=protected-access


def test_get_ds_ignore_list_from_config(tmp_path, monkeypatch):
    """Test the get_ignore_list method with values from configuration."""
    def get_configuration_mock_cfg():
        cfg_mock = MagicMock()
        cfg_mock.general.ds_ignore_files = ["foo.bar", "bar.foo"]
        return cfg_mock

    mgr = ObjectCSVManager(tmp_path)
    monkeypatch.setattr(
        "gamslib.objectcsv.objectcsvmanager.get_configuration",
        get_configuration_mock_cfg,
    )
    ignorelist = mgr._get_ds_ignore_list()  # pylint: disable=protected-access
    assert ignorelist == DATASTREAM_FILES_TO_IGNORE.union({"foo.bar", "bar.foo"})


def test_get_ds_ignore_list_with_missing_no_config_error(tmp_path, monkeypatch):
    "Test if get_ignore_list raises MissingConfigurationException if no configuration is available."

    def get_configuration_raises():
        raise MissingConfigurationException()

    mgr = ObjectCSVManager(tmp_path)
    monkeypatch.setattr(
        "gamslib.objectcsv.objectcsvmanager.get_configuration", get_configuration_raises
    )
    assert mgr._get_ds_ignore_list() == DATASTREAM_FILES_TO_IGNORE  #  pylint: disable=protected-access
