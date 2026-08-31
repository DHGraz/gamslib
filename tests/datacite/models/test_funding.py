from gamslib.datacite.models import Award, Funder, Funding


def test_funding_as_dict():
    funder = Funder(id="https://ror.org/123", name="Example Foundation")
    award = Award(id="grant-1", title="Example Grant", number="ABC-123")

    funding = Funding(funder=funder, award=award)

    assert funding.as_dict() == {
        "funder": {"id": "https://ror.org/123", "name": "Example Foundation"},
        "award": {
            "id": "grant-1",
            "title": "Example Grant",
            "number": "ABC-123",
            "identifiers": [],
        },
    }
