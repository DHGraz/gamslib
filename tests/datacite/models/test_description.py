"""Tests for the models.Description class."""

import pytest
from gamslib.datacite.models import DATACITE_NS, Description, LocalizedString


@pytest.fixture(name="description")
def fixture_description_obj():
    """Fixture for a Description object."""
    return Description(
        description=LocalizedString(value="This is a test description", lang="eng"),
        description_type="Abstract",
    )


def test_init(description):
    """Test the initialization of the Description class."""
    assert description.description.value == "This is a test description"
    assert description.description.lang == "eng"
    assert description.description_type == "Abstract"


def test_init_with_invalid_description_type():
    """Test that initializing with an invalid description_type raises a ValueError."""
    with pytest.raises(ValueError, match=r"Invalid description_type"):
        Description(
            description=LocalizedString(value="This is a test description", lang="eng"),
            description_type="InvalidType",
        ) 

def test_as_invenio_dict(description):
    """Test the as_invenio_dict method of the Description class."""
    assert description.as_invenio_dict() == "This is a test description"



def test_as_dict(description):
    """Test the as_dict method of the Description class."""
    expected_dict = {
        "lang": "eng",
        "description": "This is a test description",
        "descriptionType": "Abstract",
    }
    assert description.as_dict() == expected_dict     


def test_as_xml(description):
    """Test the as_xml method of the Description class."""
    xml_element = description.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}description"
    assert xml_element.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == "eng"
    assert xml_element.attrib["descriptionType"] == "Abstract"
    assert xml_element.text == "This is a test description"    