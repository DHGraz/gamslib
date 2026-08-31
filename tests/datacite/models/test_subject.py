import pytest

from gamslib.datacite.models import Subject


def test_subject_requires_subject_or_subject_id():
    with pytest.raises(ValueError, match="At least one of id or subject"):
        Subject()


def test_subject_rejects_both_fields():
    with pytest.raises(ValueError, match="Only one of subject_id or subject can be provided"):
        Subject(subject_id="123", subject="Example subject")


def test_subject_as_dict():
    subject = Subject(subject="History")

    assert subject.as_dict() == {"id": None, "subject": "History"}
