import pytest

from gamslib.datacite.models import Subject, DATACITE_NS

@pytest.fixture(name="subject")
def fixture_subject():
    """Fixture for a Subject object."""
    return Subject(
        subject_id="12345",
        subject="History",
        subject_scheme="LCSH",
        scheme_uri="http://id.loc.gov/authorities/subjects",
        classification_code="123.456",
        lang="en",
    )

def test_invenio_like_init():
    """Test that a Subject object can be initialized with all values."""
    # ubject_id only
    subject = Subject(subject_id="12345")

    assert subject.subject_id == "12345"
    assert subject.subject is None

    # subject only
    subject = Subject(subject="History")

    assert subject.subject_id is None
    assert subject.subject == "History"

    # both
    subject = Subject(subject_id="12345", subject="History")

    assert subject.subject_id == "12345"
    assert subject.subject == "History"


def test_full_init(subject):
    """Test that a Subject object can be initialized with all values."""

    assert subject.subject_id == "12345"
    assert subject.subject == "History"
    assert subject.subject_scheme == "LCSH"
    assert subject.scheme_uri == "http://id.loc.gov/authorities/subjects"
    assert subject.classification_code == "123.456"
    assert subject.lang == "en"


def test_subject_requires_subject_or_subject_id():
    "At least one of subject_id or subject must be provided."
    with pytest.raises(ValueError, match="At least one of id or subject"):
        Subject()



def test_subject_as_invenio_dict():
    "Test that the as_invenio_dict method returns the expected dictionary."
    subject = Subject(subject="History")
    assert subject.as_invenio_dict() == {"id": None, "subject": "History"}

    subject = Subject(subject_id="12345")
    assert subject.as_invenio_dict() == {"id": "12345", "subject": None}

    subject = Subject(subject="History", subject_id="12345")
    assert subject.as_invenio_dict() == {"id": "12345", "subject": "History"}


def test_as_dict(subject):
    "Test that the as_dict method returns the expected dictionary."
    result = subject.as_dict()
    assert result["subject"] == subject.subject
    assert result["subjectScheme"] == subject.subject_scheme
    assert result["schemeURI"] == subject.scheme_uri
    assert result["valueURI"] == subject.subject_id
    assert result["lang"] == subject.lang
    assert result["classificationCode"] == subject.classification_code


def test_as_xml(subject):
    result = subject.as_xml()
    assert result.tag == f"{{{DATACITE_NS}}}subject"
    assert result.attrib["subjectScheme"] == subject.subject_scheme
    assert result.attrib["schemeURI"] == subject.scheme_uri
    assert result.attrib["valueURI"] == subject.subject_id
    assert result.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == subject.lang
    assert result.text == subject.subject
