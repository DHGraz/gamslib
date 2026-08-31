import pytest

from gamslib.datacite.models import Language


def test_language_from_bcp47_accepts_valid_tag():
    language = Language.from_bcp47("de-DE")

    assert language.language_id == "deu"


def test_language_from_bcp47_rejects_invalid_tag():
    with pytest.raises(ValueError, match="Invalid BCP 47 code"):
        Language.from_bcp47("not-a-language")
