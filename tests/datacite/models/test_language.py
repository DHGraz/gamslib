"Tests for the Language class in gamslib.datacite.models."
import pytest

from gamslib.datacite.models import Language, DATACITE_NS


def test_language_from_bcp47_accepts_valid_tag():
    "Test that Language.from_bcp47 can parse a valid BCP 47 language tag."
    language = Language.from_bcp47("de-DE")

    assert language.language_id == "deu"


def test_language_from_bcp47_rejects_invalid_tag():
    "Test that Language.from_bcp47 raises a ValueError for an invalid BCP 47 language tag."
    with pytest.raises(ValueError, match="Invalid BCP 47 code"):
        Language.from_bcp47("not-a-language")


def test_as_invenio_dict():
    "Test that the as_invenio_dict method returns the expected dictionary."
    language = Language(language_id="deu")
    assert language.as_invenio_dict() == {"id": "deu"}


def test_as_dict():
    "Test that the as_dict method returns the expected dictionary."
    language = Language(language_id="deu")
    assert language.as_dict() == {"language": "deu"}


def test_as_xml():
    "Test that the as_xml method returns an XML element with the expected structure."
    language = Language(language_id="deu")
    xml_element = language.as_xml()

    assert xml_element.tag == f"{{{DATACITE_NS}}}language"
    assert xml_element.text == "deu"  