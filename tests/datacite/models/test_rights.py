import pytest

from gamslib.datacite.models import DATACITE_NS, LocalizedString, Rights


@pytest.fixture(name="minimal_rights")
def fixture_minimal_rights():
    """Fixture for a minimal Rights object."""
    return Rights(
        rights_id="CC-BY-4.0", link="https://creativecommons.org/licenses/by/4.0/"
    )


@pytest.fixture(name="full_rights")
def fixture_full_rights():
    """Fixture for a full Rights object."""
    return Rights(
        rights_id="CC-BY-4.0",
        title=LocalizedString(
            value="Creatice Commons Attribution 4.0 International License", lang="en"
        ),
        description=LocalizedString(
            value="The licency description for CC-BY-4.0", lang="en"
        ),
        link="https://creativecommons.org/licenses/by/4.0/",
    )


def test_right_init_with_all_values():
    """Test that a Rights object can be initialized with all values."""
    rights = Rights(
        rights_id="CC-BY-4.0",
        title=LocalizedString(
            value="Creative Commons Attribution 4.0 International License", lang="en"
        ),
        description=LocalizedString(
            value="The licency description for CC-BY-4.0", lang="en"
        ),
        link="https://creativecommons.org/licenses/by/4.0/",
    )

    assert rights.rights_id == "CC-BY-4.0"
    assert (
        rights.title.value == "Creative Commons Attribution 4.0 International License"
    )
    assert rights.description.value == "The licency description for CC-BY-4.0"
    assert rights.link == "https://creativecommons.org/licenses/by/4.0/"


def test_rights_from_sip_entry_accepts_title_and_link():
    """Test that Rights.from_sip_entry can parse a string with title and link."""
    rights = Rights.from_sip_entry(
        "CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/)"
    )

    assert rights.rights_id == "CC-BY-4.0"
    assert (
        rights.title.value == "Creative Commons Attribution 4.0 International License"
    )
    assert rights.link == "https://creativecommons.org/licenses/by/4.0/"
    assert rights.description is None


def test_rights_requires_at_least_one_value():
    """Test that a Rights object requires at least one of rights_id, title, description, or link."""
    with pytest.raises(
        ValueError, match=r"At least one of rights_id, title, description, or link"
    ):
        Rights()


def test_title_is_not_localized_string():
    """Test that a ValueError is raised if title is not a LocalizedString."""
    with pytest.raises(ValueError, match=r"title must be a LocalizedString."):
        Rights(title="Some title")


def test_description_is_not_localized_string():
    """Test that a ValueError is raised if description is not a LocalizedString."""
    with pytest.raises(ValueError, match=r"description must be a LocalizedString."):
        Rights(description="Some description")


def test_minimal_rights_as_invenio_dict(minimal_rights):
    """Test that the as_invenio_dict method returns the expected dictionary."""
    invenio_dict = minimal_rights.as_invenio_dict()
    assert invenio_dict["id"] == minimal_rights.rights_id
    assert invenio_dict["title"] == {"en": minimal_rights.title.value}
    assert invenio_dict["description"] is None
    assert invenio_dict["link"] == minimal_rights.link


def test_full_rights_as_invenio_dict(full_rights):
    """Test that the as_invenio_dict method returns the expected dictionary if all fields are provided."""
    expected_dict = {
        "id": full_rights.rights_id,
        "title": {full_rights.title.lang: full_rights.title.value},
        "description": {full_rights.description.lang: full_rights.description.value},
        "link": full_rights.link,
    }
    rights_dict = full_rights.as_invenio_dict()
    assert rights_dict["id"] == expected_dict["id"]
    assert rights_dict["title"] == expected_dict["title"]
    assert rights_dict["description"] == expected_dict["description"]
    assert rights_dict["link"] == expected_dict["link"]


def test_minimal_rights_as_dict(minimal_rights):
    """Test that the as_dict method returns the expected dictionary for a minimal Rights object."""
    expected_dict = {
        "rightsIdentifier": minimal_rights.rights_id,
        "rightsUri": minimal_rights.link,
        "rights": "Creative Commons Attribution 4.0 International License",
        "lang": None,
    }
    datacite_dict = minimal_rights.as_dict()
    assert datacite_dict["rightsIdentifier"] == minimal_rights.rights_id
    assert datacite_dict["rightsUri"] == minimal_rights.link
    assert (
        datacite_dict["rights"]
        == "Creative Commons Attribution 4.0 International License"
    )
    assert datacite_dict["lang"] == "en"


def test_full_rights_as_dict(full_rights):
    """Test that the as_dict method returns the expected dictionary for a full Rights object."""
    expected_dict = {
        "rightsIdentifier": full_rights.rights_id,
        "rightsUri": full_rights.link,
        "rights": full_rights.title.value,
        "lang": full_rights.title.lang,
    }
    assert full_rights.as_dict() == expected_dict


def test_minimal_rights_as_xml(minimal_rights):
    """Test that the as_xml method returns an XML element with the expected structure for a minimal Rights object."""
    xml_element = minimal_rights.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}rights"
    assert (
        xml_element.attrib.get("{http://www.w3.org/XML/1998/namespace}lang")
        == minimal_rights.title.lang
    )
    assert xml_element.attrib.get("rightsIdentifier") == minimal_rights.rights_id
    assert xml_element.attrib.get("rightsURI") == minimal_rights.link
    assert xml_element.text == minimal_rights.title.value


def test_full_rights_as_xml(full_rights):
    """Test that the as_xml method returns an XML element with the expected structure for a full Rights object."""
    xml_element = full_rights.as_xml()
    assert xml_element.tag == f"{{{DATACITE_NS}}}rights"
    assert (
        xml_element.attrib.get("{http://www.w3.org/XML/1998/namespace}lang")
        == full_rights.title.lang
    )
    assert xml_element.attrib.get("rightsIdentifier") == full_rights.rights_id
    assert xml_element.attrib.get("rightsURI") == full_rights.link
    assert xml_element.text == full_rights.title.value
