"""Tests for the models.Date class."""

import pytest

from gamslib.datacite.models import DATACITE_NS, Date, LocalizedString


def test_init():
    """Test the initialization of the Date class."""

    date = Date(date="2023-01-01", date_type="Created")
    assert date.date_type == "Created"
    assert date.date == "2023-01-01"
    assert date.date_type_title == LocalizedString(lang="en", value="Created")
    assert date.date_information is None


def test_init_with_all_params():
    """Test the initialization of the Date class with all parameters."""

    date = Date(
        date="2023-01-01",
        date_type="Created",
        date_type_title=LocalizedString(lang="en", value="Created"),
        date_information="Some info",
    )
    assert date.date_type == "Created"
    assert date.date == "2023-01-01"
    assert date.date_type_title == LocalizedString(lang="en", value="Created")
    assert date.date_information == "Some info"


def test_init_invalid_date_type():
    """Test the initialization of the Date class with an invalid date_type."""
    with pytest.raises(ValueError):
        Date(date="2023-01-01", date_type="InvalidType")


def test_as_invenio_dict():
    """Test the as_invenio_dict method of the Date class."""

    date = Date(
        date="2023-01-01",
        date_type="Created",
        date_type_title=LocalizedString(lang="en", value="Created"),
        date_information="Some info",
    )
    dict_repr = date.as_invenio_dict()
    assert dict_repr["date"] == "2023-01-01"
    assert dict_repr["type"]["id"] == "created"
    assert dict_repr["type"]["title"] == {"en": "created"}
    assert dict_repr["description"] == "Some info"

def test_as_invenio_dict_without_optional_fields():
    """Test the as_invenio_dict method of the Date class without optional fields."""

    date = Date(date="2023-01-01", date_type="Created")
    dict_repr = date.as_invenio_dict()
    assert dict_repr["date"] == "2023-01-01"
    assert dict_repr["type"]["id"] == "created"
    assert dict_repr["type"]["title"] == {"en": "created"}
    assert dict_repr["description"] is None    


def test_as_dict():
    """Test the as_dict method of the Date class."""

    date = Date(
        date="2023-01-01",
        date_type="Created",
        date_type_title=LocalizedString(lang="en", value="Created"),
        date_information="Some info",
    )
    dict_repr = date.as_dict()
    assert dict_repr["date"] == "2023-01-01"
    assert dict_repr["dateType"] == "Created"
    assert dict_repr["dateInformation"] == "Some info"    


def test_as_dict_without_optional_fields():
    """Test the as_dict method of the Date class without optional fields."""

    date = Date(date="2023-01-01", date_type="Created")
    dict_repr = date.as_dict()
    assert dict_repr["date"] == "2023-01-01"
    assert dict_repr["dateType"] == "Created"
    assert dict_repr.get("dateInformation") is None    


def test_as_xml():
    """Test the as_xml method of the Date class."""

    date = Date(
        date="2023-01-01",
        date_type="Created",
        date_type_title=LocalizedString(lang="en", value="Created"),
        date_information="Some info",
    )
    xml_elem = date.as_xml()
    assert xml_elem.tag == f"{{{DATACITE_NS}}}date"
    assert xml_elem.attrib["dateType"] == "Created"
    assert xml_elem.attrib["dateInformation"] == "Some info"
    assert xml_elem.text == "2023-01-01" 


def test_as_xml_without_optional_fields():
    """Test the as_xml method of the Date class without optional fields."""

    date = Date(date="2023-01-01", date_type="Created")
    xml_elem = date.as_xml()
    assert xml_elem.tag == f"{{{DATACITE_NS}}}date"
    assert xml_elem.attrib["dateType"] == "Created"
    assert "dateInformation" not in xml_elem.attrib
    assert xml_elem.text == "2023-01-01" 
