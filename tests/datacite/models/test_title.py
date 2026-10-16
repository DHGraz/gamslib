"""Tests for the models.Title class."""

import pytest

from gamslib.datacite.models import DATACITE_NS, Title

def test_init():
    """Test the initialization of the Title class."""

    title = Title("Example Title", "eng")
    assert title.title.value == "Example Title"
    assert title.title.lang == "eng"    
    assert title.title_type is None

    title = Title("Example Title", "eng", title_type="Subtitle")
    assert title.title.value == "Example Title"
    assert title.title.lang == "eng"    
    assert title.title_type == "Subtitle"

def test_init_with_missing_title():
    """Test the initialization of the Title class with a missing title."""
    with pytest.raises(ValueError, match=r"title must not be None."):
        Title(None, "eng")

def test_init_with_missing_lang():
    """Test the initialization of the Title class with a missing language code."""
    with pytest.raises(ValueError, match=r"lang must not be None."):
        Title("Example Title", None)        

def test_init_with_invalid_title_type():    
    """Test the initialization of the Title class with an invalid title type."""
    with pytest.raises(ValueError, match=r"title_type must be one of"):
        Title("Example Title", "eng", title_type="InvalidType")

def test_title_and_lang_properties():
    """Test the title and lang properties of the Title class."""
    title = Title("Example Title", "eng")
    assert title.title == "Example Title"
    assert title.lang == "eng"

def test_as_invenio_dict():
    """Test the as_invenio_dict method of the Title class."""
    title = Title("Example Title", "eng")

    expected_dict = {"eng": "Example Title"}
    assert title.as_invenio_dict() == expected_dict

    title = Title("Example Title", "eng", title_type="Subtitle")
    expected_dict = {"eng": "Example Title"}
    assert title.as_invenio_dict() == expected_dict      

def test_as_dict():
    """Test the as_dict method of the Title class."""
    title = Title("Example Title", "eng")

    expected_dict = {"title": "Example Title", "lang": "eng"}
    assert title.as_dict() == expected_dict

    title = Title("Example Title", "eng", title_type="Subtitle")
    expected_dict = {"title": "Example Title", "lang": "eng", "titleType": "Subtitle"}
    assert title.as_dict() == expected_dict     

def test_as_xml():
    """Test the as_xml method of the Title class."""
    title = Title("Example Title", "eng")

    xml_element = title.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}title"
    assert xml_element.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == "eng"
    assert xml_element.text == "Example Title"

    title = Title("Example Title", "eng", title_type="Subtitle")
    xml_element = title.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}title"
    assert xml_element.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == "eng"
    assert xml_element.attrib["titleType"] == "Subtitle"
    assert xml_element.text == "Example Title"     