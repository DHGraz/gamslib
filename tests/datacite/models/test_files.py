from gamslib.datacite.models import Files


def test_files_from_sip_enables_when_content_files_present():
    files = Files.from_sip([{"name": "example.txt"}], main_resource_id="main-resource")

    assert files.enabled is True
    assert files.default_preview == "main-resource"


def test_files_as_dict():
    files = Files(enabled=True, default_preview="main-resource")

    assert files.as_dict() == {
        "enabled": True,
        "default_preview": "main-resource",
    }
