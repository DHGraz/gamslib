"A test for the models.ResourceType class."

import pytest

from gamslib.datacite.models import DATACITE_NS, ResourceType


def test_init():
    """Test the initialization of the ResourceType class."""
    resource_type = ResourceType(resource_type_id="Dataset")
    assert resource_type.resource_type_id == "Dataset"
    assert resource_type.resource_type_general == "Dataset"

    resource_type = ResourceType(resource_type_id="Datasubset", resource_type_general="Dataset")
    assert resource_type.resource_type_id == "Datasubset"
    assert resource_type.resource_type_general == "Dataset"


def test_init_with_invalid_resource_type_id():
    """Test that initializing with an invalid resource_type_id raises a ValueError.
    
    This only should happen if no resource_type_general is provided, because if a valid 
    resource_type_general is provided, the resource_type_id will be validated against that.
    """
    with pytest.raises(ValueError, match="Invalid resource_type_id"):
        ResourceType(resource_type_id="InvalidType")

    ResourceType(resource_type_id="InvalidType", resource_type_general="Dataset")  # Should not raise

def test_init_with_invalid_resource_type_general():
    """Test that initializing with an invalid resource_type_general raises a ValueError."""
    with pytest.raises(ValueError, match="Invalid resource_type_general"):
        ResourceType(resource_type_id="Dataset", resource_type_general="InvalidType")    


def test_as_invenio_dict_id_only():
    """Test the as_invenio_dict method of the ResourceType class if only id is set."""
    resource_type = ResourceType(resource_type_id="Dataset")
    expected_dict = {
        "id": "Dataset",
    }
    assert resource_type.as_invenio_dict() == expected_dict        

def test_as_invenio_dict_id_in_allowed():
    """Test the as_invenio_dict method of the ResourceType class both values are set and id is an allowed value."""
    resource_type = ResourceType(resource_type_id="Dataset", resource_type_general="Collection")
    expected_dict = {
        "id": "Collection",
    }
    assert resource_type.as_invenio_dict() == expected_dict        

def test_as_invenio_dict_id_not_in_allowed():
    """Test as_invenio_dict with both values are set and id is not an allowed value."""
    # in this case the general type should be used instead of the id, 
    # because the id is not in the allowed list
    resource_type = ResourceType(resource_type_id="DataSubset", resource_type_general="Dataset")
    expected_dict = {
        "id": "Dataset",
    }
    assert resource_type.as_invenio_dict() == expected_dict      


def test_as_dict():
    """Test the as_dict method of the ResourceType class."""
    resource_type = ResourceType(resource_type_id="Dataset", resource_type_general="Collection")
    expected_dict = {
        "resourceType": "Dataset",
        "resourceTypeGeneral": "Collection",
    }
    assert resource_type.as_dict() == expected_dict  

def test_as_dict_id_only():
    """Test the as_dict method of the ResourceType class."""
    resource_type = ResourceType(resource_type_id="Dataset")
    expected_dict = {
        "resourceType": "Dataset",
        "resourceTypeGeneral": "Dataset", 
    }
    assert resource_type.as_dict() == expected_dict  


def test_as_xml():
    """Test the as_xml method of the ResourceType class."""
    resource_type = ResourceType(resource_type_id="Dataset", resource_type_general="Collection")
    el = resource_type.as_xml()
    assert el.tag == f"{{{DATACITE_NS}}}resourceType"
    assert el.text == "Dataset"
    assert el.attrib["resourceTypeGeneral"] == "Collection"