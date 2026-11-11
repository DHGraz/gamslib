"Tests for the invenioaip.BagInfo class."

from gamslib.aip.invenio_aip import BagInfo


def test_init_with_valid_bagit_info():
    """Test that BagInfo initializes correctly with valid bagit-info.txt content."""
    data = {
        "Bagging-Date": "2025-07-07",
        "Bagging-Time": "09:18:10 UTC",
        "Payload-Oxum": "150915027.72",
        "Contact-Email": "dh@uni-graz.at",
        "External-Description": ("Diary, Digital Edition of the diary of "
                                 "Emperor Maximilian of Mexico summer 1863"),
    }
    bagit_info_content = "\n".join(f"{k}: {v}" for k, v in data.items()) + "\n"
    bag_info = BagInfo(bagit_info_content)
    assert bag_info.get("Bagging-Date") == "2025-07-07"
    assert bag_info.get("Bagging-Time") == "09:18:10 UTC"
    assert bag_info.get("Payload-Oxum") == "150915027.72"
    assert bag_info.get("Contact-Email") == "dh@uni-graz.at"
    assert (
        bag_info.get("External-Description")
        == "Diary, Digital Edition of the diary of Emperor Maximilian of Mexico summer 1863"
    )


def test_init_with_empty_bagit_info():
    """Test that BagInfo initializes correctly with empty bagit-info.txt content."""
    bag_info = BagInfo("")
    assert bag_info.get("Bagging-Date") is None
    assert bag_info.get("Bagging-Time") is None
    assert bag_info.get("Payload-Oxum") is None
    assert bag_info.get("Contact-Email") is None
    assert bag_info.get("External-Description") is None


def test_as_string_method():
    """Test that BagInfo.as_text() returns the correct string representation."""
    content = (
        "Bagging-Date: 2025-07-07\n"
        "Bagging-Time: 09:18:10 UTC\n"
        "Payload-Oxum: 150915027.72\n"
        "Contact-Email: dh@uni-graz.at\n"
        "External-Description: Diary, Digital Edition of the diary of Emperor "
         "Maximilian of Mexico summer 1863\n"
    )
    bag_info = BagInfo(content)
    assert bag_info.as_string() == content


def test_the_in_operator():
    """Test that the 'in' operator works correctly with BagInfo."""
    content = (
        "Bagging-Date: 2025-07-07\n"
        "Bagging-Time: 09:18:10 UTC\n"
        "Payload-Oxum: 150915027.72\n"
    )
    bag_info = BagInfo(content)
    assert "Bagging-Date" in bag_info
    assert "Bagging-Time" in bag_info
    assert "Payload-Oxum" in bag_info
    assert "Contact-Email" not in bag_info


def test_can_iterate_keys_without_none_check():
    """BagInfo should behave like a mapping even when it is empty."""
    empty_bag_info = BagInfo(None)
    assert not empty_bag_info
    assert not list(empty_bag_info.keys())

    content = "Bagging-Date: 2025-07-07\nPayload-Oxum: 150915027.72\n"
    bag_info = BagInfo(content)
    assert list(bag_info) == ["Bagging-Date", "Payload-Oxum"]
    assert list(bag_info.keys()) == ["Bagging-Date", "Payload-Oxum"]
    assert list(bag_info.items()) == [
        ("Bagging-Date", "2025-07-07"),
        ("Payload-Oxum", "150915027.72"),
    ]
    assert "Bagging-Date" in bag_info
